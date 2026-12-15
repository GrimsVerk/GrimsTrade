"""openhost-errors-1: the open hosts' failures describe an answer, they do not quote it.

The daily run's problem lines and its Actions log are public, and an open host's answer (an
error field, a cell that is not a number, an HTTP reason phrase, a status line) could carry any
text, a private source's name included. log-guard-1 (#522) made the bill-rate parsers describe
an unreadable answer; these tests cover every other open-host path the same way, with made-up
inputs (no registry needed, so they run on CI too). Each case checks that the planted text is
not in the error, that the exception type is the one Python raised before, and (where the
answer is good) that the values read are unchanged.
"""

import http.client
import io
import json
import urllib.error
import urllib.request
import zipfile
from datetime import UTC, date, datetime
from email.message import Message
from pathlib import Path
from typing import Any

import pytest

from grimstrade import intraday, rates, sources

PLANT = "Acme Private Feed at acme-private.example"  # stands in for any name an answer carries
SINCE = date(2026, 11, 2)
SINCE_DT = datetime(2026, 11, 2, tzinfo=UTC)
TS = int(SINCE_DT.timestamp())


def answer(obj: Any) -> sources.Get:
    def get(url: str) -> bytes:
        return json.dumps(obj).encode()

    return get


def failure(call: Any, kind: type[BaseException] = ValueError) -> str:
    """The text of the error `call()` raises; it must be of type `kind` exactly."""
    with pytest.raises(kind) as e:
        call()
    assert type(e.value) is kind
    assert e.value.__cause__ is None
    text = f"{e.value} {e.value!r}"
    assert PLANT not in text, text
    return str(e.value)


# --- the helpers ---


def test_shown_gives_kind_and_size_only() -> None:
    assert sources.shown(PLANT) == f"a text of {len(PLANT)} characters"
    assert sources.shown("x") == "a text of 1 character"
    assert sources.shown([PLANT]) == "a list of 1 item"
    assert sources.shown({"code": PLANT, "description": PLANT}) == "an object with 2 keys"
    assert sources.shown(None) == "the value None"
    assert sources.shown(4.5) == "a number"


def test_read_converts_as_before_and_hides_the_cell_on_failure() -> None:
    assert sources.read("4.03", float, "x") == 4.03
    assert sources.read(7, float, "x") == 7.0
    text = failure(lambda: sources.read(PLANT, float, "kraken: a bar's value"))
    assert text == (
        f"kraken: a bar's value could not be read (a text of {len(PLANT)} characters; "
        "its text not shown)"
    )
    with pytest.raises(ValueError) as e:  # the original error is not chained (a traceback
        sources.read(PLANT, float, "x")  # would print it)
    assert e.value.__suppress_context__ and e.value.__cause__ is None
    # A TypeError names types only: it passes unchanged.
    with pytest.raises(TypeError, match="NoneType"):
        sources.read(None, float, "x")


# --- the exchanges and the chart API (sources.py) ---


def test_kraken_error_field_is_described() -> None:
    get = answer({"error": [f"EGeneral:{PLANT}"], "result": {}})
    text = failure(lambda: sources.kraken("XBTUSD", SINCE, get))
    assert text == "kraken error (a list of 1 item; its text not shown)"


def test_kraken_and_coinbase_cells_are_described_and_good_rows_read_as_before() -> None:
    good = [TS, "100", "101", "99", "100.5", "0", "10", 1]
    rows = sources.kraken("XBTUSD", SINCE, answer({"error": [], "result": {"P": [good]}}))
    assert [(b.open, b.high, b.low, b.close, b.volume) for b in rows] == [
        (100.0, 101.0, 99.0, 100.5, 10.0)
    ]
    for i in (1, 2, 3, 4, 6):
        bad = list(good)
        bad[i] = PLANT
        get = answer({"error": [], "result": {"P": [bad]}})
        assert "kraken: a bar's value could not be read" in failure(
            lambda get=get: sources.kraken("XBTUSD", SINCE, get)
        )
    cb = [TS, 99, 101, 100, 100.5, 10]  # [time, low, high, open, close, volume]
    assert [(b.open, b.high, b.low, b.close, b.volume) for b in sources.coinbase(
        "BTC-USD", SINCE, answer([cb]))] == [(100.0, 101.0, 99.0, 100.5, 10.0)]  # fmt: skip
    for i in (1, 2, 3, 4, 5):
        bad = list(cb)
        bad[i] = PLANT
        assert "coinbase: a bar's value could not be read" in failure(
            lambda bad=bad: sources.coinbase("BTC-USD", SINCE, answer([bad]))
        )


def chart(error: Any = None, **result: Any) -> sources.Get:
    return answer({"chart": {"error": error, "result": [result] if result else None}})


def test_the_chart_apis_error_object_is_described_in_both_places() -> None:
    bad = chart({"code": "Not Found", "description": PLANT})
    for call in (sources.yahoo, sources.yahoo_dividends):
        text = failure(lambda call=call: call("SPY", SINCE, bad))
        assert text == "yahoo error (an object with 2 keys; its text not shown)"


def test_the_chart_apis_cells_are_described() -> None:
    def bars(**cells: Any) -> sources.Get:
        q = {"open": [1.0], "high": [1.0], "low": [1.0], "close": [1.0], "volume": [5]} | cells
        return chart(timestamp=[TS], indicators={"quote": [q]})

    assert sources.yahoo("SPY", SINCE, bars())[0].volume == 5.0
    assert "yahoo: a price could not be read" in failure(
        lambda: sources.yahoo("SPY", SINCE, bars(close=[PLANT]))
    )
    assert "yahoo: a volume could not be read" in failure(
        lambda: sources.yahoo("SPY", SINCE, bars(volume=[PLANT]))
    )


def test_a_dividend_amount_is_described_or_shown_as_the_number_it_is() -> None:
    def divs(amount: Any) -> sources.Get:
        return chart(events={"dividends": {"1": {"amount": amount, "date": TS}}})

    assert sources.yahoo_dividends("SPY", SINCE, divs("0.5"))[0].amount == 0.5
    text = failure(lambda: sources.yahoo_dividends("SPY", SINCE, divs(PLANT)))
    assert text.startswith("yahoo: a dividend amount could not be read (a text of")
    # A number that is not a positive amount: still refused, the number itself shown.
    text = failure(lambda: sources.yahoo_dividends("SPY", SINCE, divs("-0.5")))
    assert text == "yahoo: dividend amount -0.5 is not a positive number"


def test_fetch_from_prints_no_answer_text(capsys: pytest.CaptureFixture[str]) -> None:
    get = answer({"error": [PLANT], "chart": {"error": {"description": PLANT}}})
    for sym in ("BTC", "SPY"):
        with pytest.raises(RuntimeError) as e:
            sources.fetch_from(sym, SINCE, datetime(2026, 11, 4, tzinfo=UTC), get)
        assert PLANT not in str(e.value)
    assert PLANT not in capsys.readouterr().err


# --- the bill-rate parsers (rates.py) ---


def test_bill_rate_cells_are_described_and_read_as_before() -> None:
    head = b'Date,"13 WEEKS BANK DISCOUNT"\n'
    assert rates.parse_treasury(head + b"11/02/2026,4.03\n") == {SINCE: 4.03}
    text = failure(lambda: rates.parse_treasury(head + f"11/02/2026,{PLANT}\n".encode()))
    assert text.startswith("treasury bill rates: a rate could not be read")
    text = failure(lambda: rates.parse_treasury(head + f"{PLANT},4.03\n".encode()))
    assert text.startswith("treasury bill rates: a date could not be read")


def h15_zip(
    name: str, value: str = "4.03", period: str = "2026-11-02", series: str = rates.H15_SERIES
) -> bytes:
    xml = (
        f'<m xmlns:kf="k"><kf:Series SERIES_NAME="{series}">'
        f'<Obs OBS_STATUS="A" OBS_VALUE="{value}" TIME_PERIOD="{period}"/></kf:Series></m>'
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name, xml)
    return buf.getvalue()


def test_h15_cells_and_member_names_are_described() -> None:
    assert rates.parse_h15(h15_zip("H15_data.xml")) == {SINCE: 4.03}
    text = failure(lambda: rates.parse_h15(h15_zip("H15_data.xml", value=PLANT)))
    assert text.startswith("h15: a rate could not be read")
    text = failure(lambda: rates.parse_h15(h15_zip("H15_data.xml", period=PLANT)))
    assert text.startswith("h15: a date could not be read")
    text = failure(lambda: rates.parse_h15(h15_zip(f"{PLANT}.txt")))
    assert text == "h15: no *_data.xml in the zip (its member list: a list of 1 item)"
    other = h15_zip(f"{PLANT}_data.xml", series="OTHER_SERIES")
    text = failure(lambda: rates.parse_h15(other))
    assert text == f"h15: no series {rates.H15_SERIES} in the zip's data file"
    # A damaged member: zipfile's own text names it ("Bad CRC-32 for file '...'").
    damaged = h15_zip(f"{PLANT}_data.xml").replace(b'"4.03"', b'"4.04"')
    text = failure(lambda: rates.parse_h15(damaged), zipfile.BadZipFile)
    assert text.startswith("h15: the zip's data file is damaged (the answer is")


# --- the intraday step ---


def test_intraday_cells_are_described(tmp_path: Path) -> None:
    now = datetime(2026, 11, 3, tzinfo=UTC)
    funding = {"timestamp": "2026-11-02T00:00:00Z", "fundingRate": "0.1",
               "relativeFundingRate": "0.0001"}  # fmt: skip
    assert (
        intraday.kraken_funding("PF_XBTUSD", answer({"rates": [funding]}))[0]["funding_rate"]
        == "0.1"
    )
    for key in funding:
        bad = funding | {key: PLANT}
        failure(lambda bad=bad: intraday.kraken_funding("PF_XBTUSD", answer({"rates": [bad]})))
    oi = {"result": {"timestamp": [TS], "data": [["1", "2", PLANT, "1"]], "more": False}}
    failure(lambda: intraday.kraken_open_interest("PF_XBTUSD", SINCE_DT, now, answer(oi)))
    cb = [[TS, 99, 101, 100, PLANT, 10]]
    failure(lambda: intraday.coinbase_1h("BTC-USD", SINCE_DT, now, answer(cb)))

    def everything(url: str) -> bytes:  # one bad cell in every answer the step asks for
        if "coinbase" in url:
            return json.dumps(cb).encode()
        if "historicalfundingrates" in url:
            return json.dumps({"rates": [funding | {"fundingRate": PLANT}]}).encode()
        if "open-interest" in url:
            return json.dumps(oi).encode()
        q = {"open": [PLANT], "high": [1], "low": [1], "close": [1], "volume": [1]}
        result = {"timestamp": [TS], "indicators": {"quote": [q]}}
        return json.dumps({"chart": {"result": [result]}}).encode()

    report = intraday.collect(tmp_path, now, everything)
    assert report and all(v.startswith("error: ValueError(") for v in report.values()), report
    assert PLANT not in json.dumps(report)


# --- HTTP failures (sources.http_get) ---


def raising(exc: BaseException) -> Any:
    def urlopen(req: Any, timeout: float) -> Any:
        raise exc

    return urlopen


def test_an_http_errors_reason_phrase_is_the_standard_one(monkeypatch: pytest.MonkeyPatch) -> None:
    for code, phrase in ((404, "Not Found"), (503, "Service Unavailable")):
        e = urllib.error.HTTPError("https://x.test/", code, PLANT, Message(), None)
        monkeypatch.setattr(urllib.request, "urlopen", raising(e))
        text = failure(lambda: sources.http_get("https://x.test/"), urllib.error.HTTPError)
        assert text == f"HTTP Error {code}: {phrase}"
        assert e.code == code and e.reason == phrase
    e = urllib.error.HTTPError("https://x.test/", 599, PLANT, Message(), None)
    monkeypatch.setattr(urllib.request, "urlopen", raising(e))
    text = failure(lambda: sources.runner_get("https://x.test/"), urllib.error.HTTPError)
    assert text == "HTTP Error 599: a status without a standard phrase; its text not shown"
    loop = urllib.request.HTTPRedirectHandler.inf_msg + PLANT
    e = urllib.error.HTTPError("https://x.test/", 302, loop, Message(), None)
    monkeypatch.setattr(urllib.request, "urlopen", raising(e))
    text = failure(lambda: sources.http_get("https://x.test/"), urllib.error.HTTPError)
    assert text.startswith("HTTP Error 302: The HTTP server returned a redirect error")
    assert text.endswith("Found")


def test_a_malformed_status_line_is_described(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(urllib.request, "urlopen", raising(http.client.BadStatusLine(PLANT)))
    text = failure(lambda: sources.http_get("https://x.test/"), http.client.BadStatusLine)
    assert text == f"a status line of {len(PLANT)} characters; its text not shown"
    bad = http.client.UnknownProtocol(f"HTTP/9 {PLANT}")
    monkeypatch.setattr(urllib.request, "urlopen", raising(bad))
    failure(lambda: sources.http_get("https://x.test/"), http.client.UnknownProtocol)
    # Our library's own words stay as they are.
    gone = http.client.RemoteDisconnected("Remote end closed connection without response")
    monkeypatch.setattr(urllib.request, "urlopen", raising(gone))
    text = failure(lambda: sources.http_get("https://x.test/"), http.client.RemoteDisconnected)
    assert text == "Remote end closed connection without response"
    refused = urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
    monkeypatch.setattr(urllib.request, "urlopen", raising(refused))
    text = failure(lambda: sources.http_get("https://x.test/"), urllib.error.URLError)
    assert text == "<urlopen error [Errno 111] Connection refused>"
