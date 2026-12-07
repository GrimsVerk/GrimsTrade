"""The offline check for missing ETF distributions (eng-divcheck-1,
`scripts/check-distributions.py`).

Small synthetic records: every weekday is a session; a monthly payer goes ex on the first session
of each month but January, a quarterly one on the 15th session of Mar/Jun/Sep/Dec.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from grimstrade.data import Dividend

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check-distributions.py"


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_distributions", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # its dataclasses look the module up while it loads
    spec.loader.exec_module(mod)
    return mod


cd = _script()


def weekdays(start: date, end: date) -> list[date]:
    out, d = [], start
    while d <= end:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


SESSIONS = weekdays(date(2023, 1, 2), date(2025, 6, 30))


def nth_session(year: int, month: int, n: int, sessions: list[date] = SESSIONS) -> date:
    return [d for d in sessions if (d.year, d.month) == (year, month)][n - 1]


def monthly(sessions: list[date] = SESSIONS) -> list[Dividend]:
    months = sorted({(d.year, d.month) for d in sessions})
    return [Dividend(nth_session(y, m, 1, sessions), 0.3) for y, m in months if m != 1]


def quarterly(sessions: list[date] = SESSIONS) -> list[Dividend]:
    months = sorted({(d.year, d.month) for d in sessions})
    return [Dividend(nth_session(y, m, 15, sessions), 1.8) for y, m in months if m % 3 == 0]


def statuses(r: Any) -> dict[tuple[int, int], str]:
    return {f.month: f.status for f in r.findings}


def test_monthly_complete_record_has_nothing_missing() -> None:
    r = cd.check("TLT", SESSIONS, monthly())
    assert r.learned and not r.missing
    assert "monthly" in r.summary and "none learned for Jan" in r.summary
    assert (2024, 1) not in statuses(r)  # a learned skip is not expected
    assert set(statuses(r).values()) == {"present"}


def test_quarterly_learns_its_months_and_window() -> None:
    r = cd.check("SPY", SESSIONS, quarterly())
    assert r.learned and not r.missing
    assert "quarterly (Mar Jun Sep Dec)" in r.summary and "session 15" in r.summary
    assert sorted(m for _, m in statuses(r)) == [3, 3, 3, 6, 6, 6, 9, 9, 12, 12]


def test_gap_in_the_middle_is_flagged() -> None:
    divs = [d for d in monthly() if d.ex_date != nth_session(2024, 5, 1)]
    r = cd.check("TLT", SESSIONS, divs)
    assert [f.month for f in r.missing] == [(2024, 5)]
    assert "2024-05-01" in r.missing[0].note


def test_latest_month_flagged_only_after_the_grace() -> None:
    sessions = weekdays(date(2023, 1, 2), date(2025, 6, 5))  # June: sessions 1-4
    divs = [d for d in monthly(sessions) if d.ex_date < date(2025, 6, 1)]
    r = cd.check("TLT", sessions, divs)
    assert [f.month for f in r.missing] == [(2025, 6)]  # window session 1 + 3 sessions grace
    early = cd.check("TLT", sessions[:-1], divs)  # only 2 sessions after the window
    assert not early.missing and statuses(early)[(2025, 6)] == "pending"
    assert not cd.check("TLT", sessions, divs, grace=4).missing


def test_late_but_present_is_not_missing() -> None:
    late = nth_session(2024, 9, 5)
    divs = [d for d in monthly() if d.ex_date != nth_session(2024, 9, 1)] + [Dividend(late, 0.3)]
    r = cd.check("TLT", SESSIONS, divs)
    assert not r.missing
    sept = next(f for f in r.findings if f.month == (2024, 9))
    assert sept.status == "present" and sept.note.startswith("late")


def test_irregular_ticker_is_not_checked() -> None:
    days = [(2023, 2, 7), (2023, 3, 1), (2023, 7, 19), (2023, 8, 2), (2024, 1, 10), (2024, 9, 4)]
    divs = [Dividend(date(*t), 0.5) for t in days]
    r = cd.check("QQQ", SESSIONS, divs)
    assert not r.learned and not r.findings and "irregular" in r.summary


def test_too_little_history_and_no_distributions_are_not_checked() -> None:
    few = cd.check("SPY", SESSIONS, quarterly()[:3])
    assert not few.learned and "too little history" in few.summary
    none = cd.check("GLD", SESSIONS, [])
    assert not none.learned and "nothing expected" in none.summary


def _write_root(root: Path, tlt: list[Dividend]) -> None:
    bars = root / "data" / "bars"
    bars.mkdir(parents=True)
    rows = "".join(f"{d},90,91,89,90,1000\n" for d in SESSIONS)
    for sym in ("SPY", "TLT"):
        (bars / f"{sym}.csv").write_text("date,open,high,low,close,volume\n" + rows)
    lines = [f"SPY,{d.ex_date},{d.amount}" for d in quarterly()]
    lines += [f"TLT,{d.ex_date},{d.amount}" for d in tlt]
    (root / "data" / "dividends.csv").write_text(
        "symbol,ex_date,amount\n" + "\n".join(lines) + "\n"
    )


def test_main_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    good, bad = tmp_path / "good", tmp_path / "bad"
    _write_root(good, monthly())
    assert cd.main(["--root", str(good)]) == 0
    assert "Result: no missing distribution." in capsys.readouterr().out
    _write_root(bad, [d for d in monthly() if d.ex_date != nth_session(2025, 6, 1)])
    assert cd.main(["--root", str(bad)]) == 1
    out = capsys.readouterr().out
    assert "MISSING 2025-06" in out and "TLT 2025-06" in out
    (bad / "data" / "dividends.csv").write_text("symbol,ex_date,amount\nTLT,2025-06-02\n")
    assert cd.main(["--root", str(bad)]) == 2


def test_a_skip_needs_two_fully_stored_years() -> None:
    sessions = weekdays(date(2023, 1, 2), date(2024, 6, 28))  # one full January (2024)
    r = cd.check("TLT", sessions, monthly(sessions))
    assert "none learned for Jan" not in r.summary
    assert [f.month for f in r.missing] == [(2024, 1)]


def test_sessions_are_the_stored_bars_not_weekdays() -> None:
    sessions = [d for d in weekdays(date(2023, 1, 2), date(2025, 6, 5)) if d != date(2025, 6, 3)]
    divs = [d for d in monthly(sessions) if d.ex_date < date(2025, 6, 1)]
    r = cd.check("TLT", sessions, divs)  # June 2, 4, 5 stored: grace not over (4 weekdays would be)
    assert not r.missing and statuses(r)[(2025, 6)] == "pending"


# eng-divcheck-2: only a distribution near the learned window counts as the month's regular one.


def test_extra_outside_the_window_does_not_hide_a_missing_regular_row() -> None:
    extra = nth_session(2024, 12, 12)  # mid-December extra, 15 days after session 1
    divs = [d for d in monthly() if d.ex_date != nth_session(2024, 12, 1)]
    r = cd.check("TLT", SESSIONS, [*divs, Dividend(extra, 0.1)])
    assert r.learned and "session 1 of the month" in r.summary  # the extra-only month is left out
    assert [f.month for f in r.missing] == [(2024, 12)]
    assert str(extra) in r.missing[0].note and "not counted" in r.missing[0].note


def test_regular_row_with_an_extra_is_a_normal_month() -> None:
    extras = [Dividend(nth_session(y, 12, 12), 0.1) for y in (2023, 2024)]
    r = cd.check("TLT", SESSIONS, monthly() + extras)
    assert r.learned and not r.missing and "session 1 of the month" in r.summary
    dec = next(f for f in r.findings if f.month == (2024, 12))
    assert dec.status == "present" and dec.note == ""


def test_weekend_shifted_regular_date_is_not_flagged() -> None:
    # Pays on the 15th, moved to the next Monday when the 15th is a weekend: the session of the
    # month and the calendar day both move, and the regular row still counts.
    def on_15th(y: int, m: int) -> date:
        d = date(y, m, 15)
        return d + timedelta(days=(7 - d.weekday()) % 7 if d.weekday() >= 5 else 0)

    months = sorted({(d.year, d.month) for d in SESSIONS})
    divs = [Dividend(on_15th(y, m), 0.3) for y, m in months]
    shifted = [d.ex_date for d in divs if d.ex_date.day != 15]
    assert date(2024, 6, 17) in shifted  # Sat 15 June 2024 -> Mon 17 June
    r = cd.check("TLT", SESSIONS, divs)
    assert r.learned and not r.missing
    assert all(
        statuses(r)[(d.year, d.month)] == "present" for d in shifted if d.month > 1 or d.year > 2023
    )


def test_tolerance_is_seven_calendar_days_around_the_window() -> None:
    oct24 = [d for d in SESSIONS if (d.year, d.month) == (2024, 10)]  # Tue 1 Oct 2024 = session 1
    rows = [Dividend(oct24[0] + timedelta(days=n), 0.3) for n in (7, 8)]
    assert cd.TOLERANCE == 7
    assert cd.regular(oct24, rows, 1, 1) == rows[:1]  # 8 Oct counts, 9 Oct does not
    # Before the window: sessions 10-12 (14-16 Oct); 7 Oct is 7 days before session 10.
    early = [Dividend(date(2024, 10, n), 0.3) for n in (4, 7)]
    assert cd.regular(oct24, early, 10, 12) == early[1:]
    # Another calendar month never counts, however close.
    assert cd.regular(oct24, [Dividend(date(2024, 9, 30), 0.3)], 1, 1) == []
