"""data-exit-1: private data source P2 behind MARKETDATA_API_KEY, offline (synthetic answers from a
placeholder host; the real endpoints live only in the private registry)."""

import json
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from test_run_daily import DAY0, fake_market

from grimstrade import data, intraday, ledger, marketdata, rates, run_daily, sources

FIXTURES = Path(__file__).parent / "fixtures"
SECRET = "KEYID123:SECRETXYZ"
HOST = "p2.example.invalid"
CONFIG = {
    "daily": f"https://{HOST}/bars/{{symbol}}?tf=day&start={{start}}&end={{end}}",
    "hourly": f"https://{HOST}/bars/{{symbol}}?tf=hour&start={{start}}&end={{end}}",
    "dividends": f"https://{HOST}/distributions?symbol={{symbol}}&start={{start}}&end={{end}}",
    "key_header": "X-Key-Id",
    "secret_header": "X-Secret-Key",
    "dividends_field": "items",
}


@pytest.fixture(autouse=True)
def no_headers(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """`authorize` registers headers module-wide: never let them leak into other tests. The
    endpoints point at a placeholder host."""
    monkeypatch.setenv(marketdata.CONFIG, json.dumps(CONFIG))
    monkeypatch.setattr(marketdata, "MIN_INTERVAL", 0.0)
    saved = dict(sources.HEADERS)
    yield
    sources.HEADERS.clear()
    sources.HEADERS.update(saved)


def fixture(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def test_the_switch_is_off_without_the_secret() -> None:
    assert marketdata.key({}) is None
    assert marketdata.key({"MARKETDATA_API_KEY": ""}) is None  # how Actions passes an unset one
    assert marketdata.key({"MARKETDATA_API_KEY": f" {SECRET}\n"}) == SECRET


def test_credentials_go_in_headers_for_the_configured_host_only() -> None:
    marketdata.authorize(SECRET)
    assert sources.HEADERS == {HOST: {"X-Key-Id": "KEYID123", "X-Secret-Key": "SECRETXYZ"}}
    with pytest.raises(ValueError, match="not shown") as bad:
        marketdata.authorize("onlyonepart")
    assert "onlyonepart" not in str(bad.value)


@pytest.mark.parametrize(
    "config",
    ["", "not json", "[]", json.dumps({**CONFIG, "daily": "http://p2.example.invalid/{symbol}"}),
     json.dumps({**CONFIG, "dividends": "https://other.example.invalid/{symbol}{start}{end}"}),
     json.dumps({k: v for k, v in CONFIG.items() if k != "secret_header"})],
)  # fmt: skip
def test_a_key_without_a_whole_config_stops_without_showing_it(config: str) -> None:
    with pytest.raises(ValueError, match="not shown") as bad:
        marketdata.authorize(SECRET, {marketdata.CONFIG: config})
    assert "example" not in str(bad.value) and "SECRET" not in str(bad.value)
    assert sources.HEADERS == {}


def test_daily_bars_are_consolidated_split_adjusted_and_dated_by_session() -> None:
    urls: list[str] = []

    def get(url: str) -> bytes:
        urls.append(url)
        return fixture("p2_bars_1day.json")

    now = datetime(2026, 12, 7, 3, 40, tzinfo=UTC)
    bars = marketdata.daily("SPY", date(2026, 12, 3), get, now)
    assert [b.date for b in bars] == [date(2026, 12, 3), date(2026, 12, 4)]
    assert bars[-1] == data.Bar(date(2026, 12, 4), 102.0, 104.0, 101.5, 103.0, 1200.0)
    (url,) = urls
    assert url == f"https://{HOST}/bars/SPY?tf=day&start=2026-12-03&end=2026-12-07T03:20:00Z"
    assert "KEYID" not in url and "SECRET" not in url


def test_pages_are_followed() -> None:
    page1 = {"bars": [{"t": "2026-12-03T05:00:00Z", "o": 1, "h": 1, "l": 1, "c": 1, "v": 1}],
             "next_page_token": "abc"}  # fmt: skip
    page2 = {"bars": [{"t": "2026-12-04T05:00:00Z", "o": 2, "h": 2, "l": 2, "c": 2, "v": 1}],
             "next_page_token": None}  # fmt: skip

    def get(url: str) -> bytes:
        return json.dumps(page2 if "page_token=abc" in url else page1).encode()

    assert len(marketdata.daily("SPY", date(2026, 12, 1), get)) == 2


def test_an_error_answer_or_a_refused_request_fails_the_source() -> None:
    def refused(url: str) -> bytes:
        return b'{"message": "VendorCo: subscription does not permit; see docs.vendor.invalid"}'

    # The vendor's own text is not echoed (review-444): it may name the vendor or its site, and
    # the error becomes a public problem line.
    with pytest.raises(ValueError, match="answered with an error") as e:
        marketdata.daily("SPY", date(2026, 12, 1), refused)
    assert "Vendor" not in str(e.value) and "vendor.invalid" not in str(e.value)


def test_no_text_from_the_source_side_reaches_a_failure() -> None:
    """review-444 (second look): a failed request's reason phrase or a certificate's host name,
    and a malformed row's value, came from P2's side and were echoed into the public problem
    line. Now only the HTTP status or the error's kind."""
    import ssl
    import urllib.error

    def phrase(url: str) -> bytes:
        raise urllib.error.HTTPError(url, 403, "VendorCo says no", {}, None)  # type: ignore[arg-type]

    def cert(url: str) -> bytes:
        why = "certificate is not valid for 'api.vendorco.invalid'"
        raise urllib.error.URLError(ssl.SSLCertVerificationError(1, why))

    def row(field: str, value: str) -> Any:
        bar = {"t": "2026-12-01T05:00:00Z", "o": 1, "h": 1, "l": 1, "c": 1, field: value}
        return lambda url: json.dumps({"bars": [bar]}).encode()

    def payout(url: str) -> bytes:
        item = {"symbol": "SPY", "ex_date": "see vendorco.invalid/notice", "rate": 1}
        return json.dumps({"items": [item]}).encode()

    seen = []
    for get in (phrase, cert, row("c", "see vendorco.invalid"), row("t", "vendorco.i")):
        with pytest.raises((OSError, ValueError)) as e:
            marketdata.daily("SPY", date(2026, 12, 1), get)
        seen.append(str(e.value))
    with pytest.raises(ValueError) as e:
        marketdata.dividends("SPY", date(2026, 11, 1), payout, datetime(2026, 12, 2, tzinfo=UTC))
    seen.append(str(e.value))
    assert seen[0] == "p2: the request failed (HTTP 403; its text not shown)"
    assert seen[1] == "p2: the request failed (URLError; its text not shown)"
    assert all("vendorco" not in s.lower() and "invalid" not in s for s in seen), seen


def test_dividends_are_per_unit_on_the_ex_date_and_none_from_the_future() -> None:
    def get(url: str) -> bytes:
        assert url.startswith(f"https://{HOST}/distributions?symbol=TLT&start=2026-10-01")
        return fixture("p2_distributions.json")

    now = datetime(2026, 12, 7, 3, 40, tzinfo=UTC)
    divs = marketdata.dividends("TLT", date(2026, 10, 1), get, now)
    # The 2026-12-31 ex-date is announced but has not happened; the other symbol is ignored.
    assert divs == [
        data.Dividend(date(2026, 11, 2), 0.25),
        data.Dividend(date(2026, 12, 1), 0.26),
    ]


def test_licensed_sources_ask_no_yahoo_and_no_p9() -> None:
    table = sources.licensed_sources(marketdata.daily_source(SECRET))
    assert set(table) == set(sources.SOURCES)
    names = {s.__name__ for choices in table.values() for s, _ in choices}
    assert names == {"kraken", "coinbase", marketdata.NAME}
    assert table["SPY"] == [(table["QQQ"][0][0], "SPY")]


# --- the daily run with the secret set ---


def p2_market(url: str) -> bytes:
    """P2 for ETFs (synthetic daily bars, one TLT payout), the Treasury for
    the bill rate, Kraken for crypto (from `fake_market`); every Yahoo call fails the
    test."""
    assert "yahoo" not in url, url  # P9 has no code path left (DECISIONS, 2026-12-07)
    days = [DAY0 + timedelta(days=i) for i in range(60)]
    if url.startswith(f"https://{HOST}/bars/"):
        bars = [{"t": f"{d}T05:00:00Z", "o": 50 + i, "h": 51 + i, "l": 49 + i, "c": 50.5 + i,
                 "v": 1000} for i, d in enumerate(days) if d.weekday() < 5]  # fmt: skip
        return json.dumps({"bars": bars, "next_page_token": None}).encode()
    if url.startswith(f"https://{HOST}/distributions"):
        sym = url.split("symbol=")[1].split("&")[0]
        pay = [{"symbol": sym, "rate": 0.25, "ex_date": "2026-10-28"}] if sym == "TLT" else []
        return json.dumps({"items": {"cash": pay}}).encode()
    if "home.treasury.gov" in url:
        rows = [f"{d:%m/%d/%Y},3.90,3.95" for d in reversed(days) if d.weekday() < 5]
        return (
            "Date,13 WEEKS BANK DISCOUNT,13 WEEKS COUPON EQUIVALENT\n" + "\n".join(rows)
        ).encode()
    return fake_market(url)


def test_a_licensed_run_takes_no_yahoo_and_publishes_no_closes(tmp_path: Path) -> None:
    first = datetime(2026, 11, 2, 22, 30, tzinfo=UTC)
    problems = run_daily.run(tmp_path, first, p2_market, tmp_path, key=SECRET, salt="ab" * 32)
    assert problems == []
    assert data.load(tmp_path, "SPY")[-1].close == pytest.approx(50.5 + (first.date() - DAY0).days)
    sources_log = [json.loads(x) for x in (tmp_path / data.SOURCES_LOG).read_text().splitlines()]
    by_symbol = {e["symbol"]: e["source"] for e in sources_log}
    assert by_symbol["SPY"] == marketdata.NAME and by_symbol["BTC"] == "kraken"
    assert by_symbol[rates.SYMBOL] == rates.TREASURY
    assert data.load_dividends(tmp_path)["TLT"] == [data.Dividend(date(2026, 10, 28), 0.25)]
    rows = ledger.decisions(tmp_path)
    assert rows and all("prices" not in r and r["data_through"] for r in rows)


def test_without_the_secret_the_run_is_as_before(tmp_path: Path) -> None:
    first = datetime(2026, 11, 2, 22, 30, tzinfo=UTC)
    assert run_daily.run(tmp_path, first, fake_market, tmp_path) == []
    assert all("prices" in r for r in ledger.decisions(tmp_path))
    assert sources.HEADERS == {}


def test_private_mode_collects_no_etf_hours(tmp_path: Path) -> None:
    """P2 rows may not be kept in an Actions cache nor feed the RL work (data-exit-2): with the
    secret set the hourly step asks neither P2 nor Yahoo for ETF hours."""
    asked: list[str] = []

    def get(url: str) -> bytes:
        asked.append(url)
        raise OSError("blocked")

    out = intraday.collect(tmp_path, datetime(2026, 12, 5, 3, 0, tzinfo=UTC), get, etf_hours=False)
    assert not any(k.startswith("etf-1h") for k in out)
    assert not any(HOST in u or "yahoo" in u for u in asked)


def test_p2_requests_keep_to_the_rate_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    """At most one request every MIN_INTERVAL seconds (the free tier allows 200 a minute)."""
    clock = [100.0]
    slept: list[float] = []

    def sleep(s: float) -> None:
        slept.append(s)
        clock[0] += s

    monkeypatch.setattr("grimstrade.marketdata.time.monotonic", lambda: clock[0])
    monkeypatch.setattr("grimstrade.marketdata.time.sleep", sleep)
    monkeypatch.setattr(marketdata, "_last", [float("-inf")])
    monkeypatch.setattr(marketdata, "MIN_INTERVAL", 0.35)
    for _ in range(3):
        marketdata._get(lambda url: b"{}", "u")
    assert slept == [pytest.approx(marketdata.MIN_INTERVAL)] * 2
    assert 60 / marketdata.MIN_INTERVAL < 200


def test_credentials_are_not_carried_onto_a_redirect(monkeypatch: pytest.MonkeyPatch) -> None:
    """urllib copies ordinary request headers onto a redirect to any host; the vendor's
    credentials must reach the vendor's host only (loopback servers, no outside network)."""
    import http.server
    import threading

    seen: list[Any] = []  # the received headers (case-insensitive lookups)

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            seen.append(self.headers)
            if self.path == "/start":
                self.send_response(302)
                self.send_header("Location", f"http://localhost:{port}/landed")
                self.end_headers()
            else:
                self.send_response(200)
                self.send_header("Content-Length", "2")
                self.end_headers()
                self.wfile.write(b"ok")

        def log_message(self, *args: object) -> None:
            pass

    server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        monkeypatch.setitem(sources.HEADERS, "127.0.0.1", {"X-Secret-Key": "SECRETXYZ"})
        monkeypatch.setenv("no_proxy", "*")
        assert sources.http_get(f"http://127.0.0.1:{port}/start") == b"ok"
    finally:
        server.shutdown()
        server.server_close()
    assert len(seen) == 2
    assert seen[0].get("X-Secret-Key") == "SECRETXYZ"  # the registered host gets them
    assert seen[1].get("X-Secret-Key") is None  # the redirect target does not
