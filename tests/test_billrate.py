"""The cash rate's sources: the US Treasury's daily bill rates first, the Fed's H.15 for sessions
the Treasury lacks; never Yahoo (DECISIONS, 2026-12-07, bill rate from the Treasury and the Fed).
Offline tests with real fixture files."""

import io
import json
import zipfile
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

import pytest

from grimstrade import data, rates, run_daily, sources

FIX = Path(__file__).parent / "fixtures"
TREASURY_CSV = (FIX / "treasury_bill_rates.csv").read_bytes()  # 2026-11-02 .. 2026-11-13, real
# Cut from the Fed's release zip of 2026-12-04: the series before, RIFSGFSM03_N.B and the one
# after, observations 2026-11-02 .. 2026-11-13 only (2026-11-11 "ND", Veterans Day). Real values.
H15_ZIP = (FIX / "h15_bill_rates.zip").read_bytes()
MON = date(2026, 11, 2)


def at(d: date, hh: int = 22, mm: int = 30) -> datetime:
    return datetime.combine(d, time(hh, mm), tzinfo=UTC)


def without_days(csv_body: bytes, days: frozenset[date]) -> bytes:
    lines = csv_body.decode().splitlines(keepends=True)
    gone = {d.strftime("%m/%d/%Y") for d in days}
    return "".join(x for x in lines if x.split(",")[0] not in gone).encode()


def market(
    treasury_ok: bool = True,
    h15_ok: bool = True,
    treasury_skips: frozenset[date] = frozenset(),
    asked: list[str] | None = None,
) -> sources.Get:
    """Kraken for crypto; the Treasury fixture without `treasury_skips` (if up); the H.15 fixture
    (if up); everything else down, Yahoo included. Records the URLs asked in `asked`."""

    def get(url: str) -> bytes:
        if asked is not None:
            asked.append(url)
        days = [date(2026, 10, 1) + timedelta(days=i) for i in range(60)]
        if "kraken" in url:
            ts = [int(datetime(d.year, d.month, d.day, tzinfo=UTC).timestamp()) for d in days]
            rows = [[t, "100", "100", "100", "100", "0", "10", 1] for t in ts]
            return json.dumps({"error": [], "result": {"PAIR": rows, "last": ts[-1]}}).encode()
        if treasury_ok and url.startswith("https://home.treasury.gov/") and "/2026/" in url:
            return without_days(TREASURY_CSV, treasury_skips)
        if h15_ok and url == rates.H15_URL:
            return H15_ZIP
        raise OSError("blocked")

    return get


def only_official(asked: list[str]) -> bool:
    """Every URL `rates.fetch` asked is the Treasury's or the Fed's: no Yahoo, no third source."""
    return all(u.startswith("https://home.treasury.gov/") or u == rates.H15_URL for u in asked)


# --- parsing the Treasury's CSV ---


def test_the_13_week_bank_discount_column_is_read_by_name() -> None:
    days = rates.parse_treasury(TREASURY_CSV)
    assert days[MON] == 4.03  # 13 WEEKS BANK DISCOUNT, not the 4.13 coupon equivalent beside it
    assert days[date(2026, 11, 13)] == 4.13
    assert date(2026, 11, 11) not in days  # Veterans Day: the bond market is closed
    assert len(days) == 9
    # Older years have other maturities (no 6-week bill before 2025); a blank cell is no rate.
    older = (
        b'Date,"4 WEEKS BANK DISCOUNT","4 WEEKS COUPON EQUIVALENT","13 WEEKS BANK DISCOUNT",'
        b'"13 WEEKS COUPON EQUIVALENT"\n01/03/2024,5.28,5.39,5.22,5.38\n01/02/2024,5.28,5.39,,'
    )
    assert rates.parse_treasury(older) == {date(2024, 1, 3): 5.22}


def test_a_csv_without_the_column_is_an_error() -> None:
    with pytest.raises(ValueError, match="13 WEEKS BANK DISCOUNT"):
        rates.parse_treasury(b"Date,1 Mo,3 Mo\n11/02/2026,4.1,4.2\n")
    with pytest.raises(ValueError) as e:
        rates.parse_treasury(b"<html>maintenance</html>")
    # The answer is described, never quoted (log-guard-1; needs no private registry).
    assert "web page of 24 bytes" in str(e.value) and "maintenance" not in str(e.value)


def zip_of(name: str, xml: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name, xml)
    return buf.getvalue()


# --- parsing the Fed's H.15 release zip ---


def test_h15_reads_the_3_month_discount_series_by_name_and_skips_no_data_days() -> None:
    days = rates.parse_h15(H15_ZIP)
    # The series before it (4-week) and after it (3-month weekly) are in the file: not read.
    assert len(days) == 9 and date(2026, 11, 11) not in days  # "ND": the bond market closed
    assert days[MON] == 4.03 and days[date(2026, 11, 13)] == 4.13


def test_h15_and_the_treasury_publish_the_same_quote_in_the_same_convention() -> None:
    """The convention ^IRX quoted: the 13-week bill's bank discount rate, in percent. H.15's
    3-month discount series and the Treasury's "13 WEEKS BANK DISCOUNT" are the same numbers
    (not the coupon-equivalent column, which is about 0.1 point higher)."""
    assert rates.parse_h15(H15_ZIP) == rates.parse_treasury(TREASURY_CSV)


def test_an_h15_answer_that_is_not_the_release_zip_is_an_error() -> None:
    with pytest.raises(ValueError, match="not a zip") as e:
        rates.parse_h15(b"<html>maintenance</html>")
    assert "web page of 24 bytes" in str(e.value) and "maintenance" not in str(e.value)
    with pytest.raises(ValueError, match="no \\*_data.xml"):
        rates.parse_h15(zip_of("readme.txt", "x"))
    other = '<m xmlns:kf="k"><kf:Series SERIES_NAME="RIFLGFCM03_N.B"><Obs OBS_STATUS="A" ' \
        'OBS_VALUE="4.3" TIME_PERIOD="2026-11-02"/></kf:Series></m>'  # fmt: skip
    with pytest.raises(ValueError, match="RIFSGFSM03_N.B"):
        rates.parse_h15(zip_of("H15_data.xml", other))


# --- which source gives which day ---


def test_the_treasury_is_primary_and_h15_is_not_asked_when_it_has_every_session() -> None:
    asked: list[str] = []
    found, failed, answered = rates.fetch(MON, at(MON + timedelta(days=4)), market(asked=asked))
    assert answered and not failed
    assert {src for src, _ in found} == {rates.TREASURY} and len(found) == 5
    assert [r.rate for _, r in found] == [4.03, 4.03, 4.03, 4.00, 4.01]  # stored as published
    assert not any(u == rates.H15_URL for u in asked) and only_official(asked)


def test_h15_fills_a_session_the_treasury_lacks_and_the_treasury_wins_where_both_have_one() -> None:
    gap = MON + timedelta(days=2)
    asked: list[str] = []
    get = market(treasury_skips=frozenset({gap}), asked=asked)
    found, failed, answered = rates.fetch(MON, at(MON + timedelta(days=4)), get)
    assert answered and not failed
    by_day = {r.date: src for src, r in found}
    assert by_day[gap] == rates.H15
    assert all(src == rates.TREASURY for d, src in by_day.items() if d != gap) and len(by_day) == 5
    assert only_official(asked)


def test_the_treasury_down_means_every_day_from_h15_and_only_settled_sessions() -> None:
    fri = date(2026, 11, 13)
    now = at(fri, 21, 10)  # Friday's session closed 10 minutes ago: not settled yet
    found, failed, answered = rates.fetch(MON, now, market(treasury_ok=False))
    assert answered and len(failed) == 1 and failed[0].startswith("treasury")
    assert {src for src, _ in found} == {rates.H15}
    assert [r.date for _, r in found][-1] == fri - timedelta(days=1)
    assert all(r.seen == now for _, r in found)


def test_both_down_is_no_answer() -> None:
    asked: list[str] = []
    found, failed, answered = rates.fetch(
        MON, at(MON + timedelta(days=4)), market(treasury_ok=False, h15_ok=False, asked=asked)
    )
    assert not found and not answered and len(failed) == 2
    assert only_official(asked)  # no third source behind the two


def test_a_new_year_with_nothing_published_yet_still_fills_the_old_years_days() -> None:
    """The Treasury answers 200 with an empty body for a year with no rates yet (live, 2027)."""
    asked: list[str] = []

    def get(url: str) -> bytes:
        asked.append(url)
        if url == rates.H15_URL:
            raise OSError("blocked")
        return TREASURY_CSV if "/2026/" in url else b""

    now = at(date(2027, 1, 1), 10, 0)
    found, failed, answered = rates.fetch(MON, now, get)
    # Days after 11-13 are lacking, so H.15 is asked; its failure is said, nothing more.
    assert answered and failed == ["h15: blocked"]
    assert any("/2027/" in u for u in asked)
    assert [r.date for _, r in found][-1] == date(2026, 11, 13) and len(found) == 9
    assert rates.parse_treasury(b"") == {} and rates.parse_treasury(b"\r\n") == {}


# --- the daily run ---


def sources_lines(root: Path) -> list[dict[str, object]]:
    lines = (root / data.SOURCES_LOG).read_text().splitlines()
    return [e for e in map(json.loads, lines) if e["symbol"] == rates.SYMBOL]


def test_the_daily_run_falls_back_to_h15_and_logs_each_rows_source(tmp_path: Path) -> None:
    tue = date(2026, 11, 10)
    asked: list[str] = []
    problems = run_daily.run(tmp_path, at(tue), market(treasury_ok=False, asked=asked), tmp_path)
    assert all("rate" not in p for p in problems)  # a fallback that answered is no problem
    assert not any("IRX" in u.upper() for u in asked)  # Yahoo is asked for ETF bars only
    stored = rates.load(tmp_path)
    assert stored[0].date == MON and stored[-1].date == tue and stored[0].rate == 4.03
    assert sources_lines(tmp_path) == [
        {"first": "2026-11-02", "last": "2026-11-10", "rows": 7, "seen": "2026-11-10T22:30:00Z",
         "source": "h15", "symbol": "rates"}
    ]  # fmt: skip
    # The Treasury back: its rows are appended after H.15's, which stay as stored. (11-11 is
    # Veterans Day: neither source has it.)
    before = (tmp_path / rates.RATES).read_text()
    run_daily.run(tmp_path, at(tue + timedelta(days=2)), market(), tmp_path)
    text = (tmp_path / rates.RATES).read_text()
    assert text.startswith(before)
    assert [r.date for r in rates.load(tmp_path)][-1] == tue + timedelta(days=2)
    last = sources_lines(tmp_path)[-1]
    assert (last["source"], last["first"], last["rows"]) == ("treasury", "2026-11-12", 1)


def test_both_sources_down_is_a_problem_and_the_last_rate_carries_forward(
    tmp_path: Path,
) -> None:
    tue = date(2026, 11, 10)
    run_daily.run(tmp_path, at(tue), market(), tmp_path)
    before = (tmp_path / rates.RATES).read_text()
    log_before = (tmp_path / data.SOURCES_LOG).read_text()
    down = market(treasury_ok=False, h15_ok=False)
    problems = run_daily.run(tmp_path, at(tue + timedelta(days=1)), down, tmp_path)
    [p] = [p for p in problems if p.startswith("rates not fetched")]
    assert "treasury" in p and "h15" in p and "yahoo" not in p
    assert (tmp_path / rates.RATES).read_text() == before
    assert sources_lines(tmp_path) == [
        e for e in map(json.loads, log_before.splitlines()) if e["symbol"] == rates.SYMBOL
    ]
