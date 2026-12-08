"""The offline check for missing ETF distributions (eng-divcheck-1; `grimstrade.divcheck`, run
by hand as `scripts/check-distributions.py`, and in the daily run since eng-divwire-1).

Small synthetic records: every weekday is a session; a monthly payer goes ex on the first session
of each month but January, a quarterly one on the 15th session of Mar/Jun/Sep/Dec.
"""

from __future__ import annotations

import random
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from grimstrade import divcheck
from grimstrade.data import Dividend

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check-distributions.py"


cd = divcheck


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


# eng-divcheck-3: an unchecked payer and an off-window row need a look (exit 3); the window is
# learned robustly from single-distribution months; a moved pay date is learned from recent
# history. Each case below fails or degrades on the script as of #377.


def on_session(
    n: int, months: set[tuple[int, int]], sessions: list[date] = SESSIONS
) -> list[Dividend]:
    """`monthly()`, but the months in `months` pay on session `n` instead of session 1."""
    return [
        Dividend(nth_session(d.ex_date.year, d.ex_date.month, n, sessions), 0.3)
        if (d.ex_date.year, d.ex_date.month) in months
        else d
        for d in monthly(sessions)
    ]


def last_months(n: int) -> set[tuple[int, int]]:
    """The newest `n` calendar months of `SESSIONS`."""
    return set(sorted({(d.year, d.month) for d in SESSIONS})[-n:])


def test_scattered_pay_dates_are_unchecked_and_need_a_look() -> None:
    # Every third month pays on session 10 instead of 1: no window, no move. Before #384 this was
    # "not checked" with exit 0; a later gap went unflagged.
    months = sorted({(d.year, d.month) for d in SESSIONS})
    r = cd.check("TLT", SESSIONS, on_session(10, set(months[::3])))
    assert not r.learned and "irregular timing" in r.summary
    assert r.needs_look == ["TLT (stores distributions, not checked)"]
    assert cd.exit_code([r]) == 3
    assert cd.check("GLD", SESSIONS, []).needs_look == []  # pays nothing: nothing to look at


def test_missing_rows_without_extras() -> None:
    months = sorted({(d.year, d.month) for d in SESSIONS if d.month != 1})
    # A few scattered gaps: each flagged (as before).
    few = {months[5], months[12], months[20]}
    divs = [d for d in monthly() if (d.ex_date.year, d.ex_date.month) not in few]
    r = cd.check("TLT", SESSIONS, divs)
    assert {f.month for f in r.missing} == few and cd.exit_code([r]) == 1
    # A gap in every third month: no cadence left to learn; exit 3, not 0 (before #384: exit 0).
    many = set(months[1::3])
    divs = [d for d in monthly() if (d.ex_date.year, d.ex_date.month) not in many]
    r = cd.check("TLT", SESSIONS, divs)
    assert not r.learned and "irregular ex-dates" in r.summary and cd.exit_code([r]) == 3


def test_extras_in_a_third_of_the_months_keep_the_cadence() -> None:
    # A mid-month extra in every third month: about half the gaps between ex-dates are 15-16
    # days, which before #384 broke the cadence step (median gap 28 days, too few gaps near a
    # month: "no clear cadence, not checked", exit 0). The cadence now uses one ex-date per
    # paying month and the window only single-row months.
    months = sorted({(d.year, d.month) for d in SESSIONS if d.month != 1})
    extras = [Dividend(nth_session(y, m, 12), 0.1) for y, m in months[::3]]
    r = cd.check("TLT", SESSIONS, monthly() + extras)
    assert r.learned and not r.missing and "session 1 of the month" in r.summary
    assert cd.exit_code([r]) == 0
    # A gap in a month with an extra and one in a month without: both flagged.
    gone = {nth_session(*months[3], 1), nth_session(*months[4], 1)}
    r = cd.check("TLT", SESSIONS, [d for d in monthly() + extras if d.ex_date not in gone])
    assert {f.month for f in r.missing} == {months[3], months[4]}


def test_extra_near_the_window_does_not_widen_it_or_hide_a_gap() -> None:
    # Dec 2023: regular row absent, an extra on session 4 (Wed 6 Dec). Before #384 it was learned
    # as the regular row: window sessions 1-4 for every month, so May 2024's absent regular row
    # was hidden by an extra on session 8 (Fri 10 May, within 7 days of session 4). Now the
    # window stays session 1, May 2024 is MISSING and Dec 2023 needs a look.
    dec, may = nth_session(2023, 12, 4), nth_session(2024, 5, 8)
    drop = {nth_session(2023, 12, 1), nth_session(2024, 5, 1)}
    divs = [d for d in monthly() if d.ex_date not in drop] + [
        Dividend(dec, 0.1),
        Dividend(may, 0.1),
    ]
    r = cd.check("TLT", SESSIONS, divs)
    assert r.learned and "ex-date on session 1 of the month" in r.summary
    assert [f.month for f in r.missing] == [(2024, 5)]
    assert str(may) in r.missing[0].note and "not counted" in r.missing[0].note
    d23 = next(f for f in r.findings if f.month == (2023, 12))
    assert d23.status == "present" and d23.note.startswith(f"late: {dec} is session 4")
    assert r.needs_look == ["TLT 2023-12 (late row counted)"]
    # Without the May gap nothing is missing, but the off-window December still exits 3.
    r = cd.check(
        "TLT", SESSIONS, [d for d in monthly() if d.ex_date != min(drop)] + [Dividend(dec, 0.1)]
    )
    assert not r.missing and cd.exit_code([r]) == 3


def test_a_late_regular_row_does_not_widen_the_window() -> None:
    # eng-divcheck-2's low-priority item: one regular row on session 5 used to make the window
    # sessions 1-5 for every month (and push every deadline 4 sessions back).
    late = nth_session(2024, 9, 5)
    divs = [d for d in monthly() if d.ex_date != nth_session(2024, 9, 1)] + [Dividend(late, 0.3)]
    r = cd.check("TLT", SESSIONS, divs)
    assert "ex-date on session 1 of the month" in r.summary
    sept = next(f for f in r.findings if f.month == (2024, 9))
    assert sept.status == "present" and "learned window session 1" in sept.note


def test_core_keeps_four_fifths() -> None:
    assert cd._core([1] * 20 + [4]) == (1, 1)  # one odd month in 21: left out
    assert cd._core([14, 15, 15, 14, 13, 15, 14]) == (14, 15)  # SPY: 6 of 7 in sessions 14-15
    assert cd._core([1, 1, 1, 4]) == (1, 4)  # four months: nothing left out
    assert cd._core([1, 1, 1, 1, 4]) == (1, 1)  # five: one left out


@pytest.mark.parametrize(("n", "since"), [(4, (2025, 3)), (10, (2024, 9)), (12, (2024, 7))])
def test_moved_pay_date_is_learned_from_recent_history(n: int, since: tuple[int, int]) -> None:
    # The fund moved from session 1 to session 10 for the newest n months. Before #384: last 4
    # flagged as four MISSING months; last 10 and 12 "irregular timing, not checked" (exit 0).
    r = cd.check("TLT", SESSIONS, on_session(10, last_months(n)))
    assert r.learned and not r.missing and cd.exit_code([r]) == 0
    assert "ex-date on session 10 of the month" in r.summary
    assert f"pay date moved: window learned from {since[0]}-{since[1]:02d} on" in r.summary
    assert "session 1 before, earlier months checked against it" in r.summary
    early = [f for f in r.findings if f.month < since]  # checked against the old window
    assert early and all(f.status == "present" and f.note == "" for f in early)
    # A gap after the move is flagged (with 4 moved months a gap would leave only 2 fully stored
    # months on the new calendar: too new to learn, see the next test).
    if n == 4:
        return
    gone = nth_session(2025, 4, 10)
    r = cd.check("TLT", SESSIONS, [d for d in on_session(10, last_months(n)) if d.ex_date != gone])
    assert [f.month for f in r.missing] == [(2025, 4)]


def test_a_move_younger_than_three_stored_months_is_flagged() -> None:
    # Two fully stored months on the new calendar (Apr, May 2025) and June: too new to learn, so
    # they are flagged MISSING against the old window (documented; a person should look).
    r = cd.check("TLT", SESSIONS, on_session(10, last_months(3)))
    assert "moved" not in r.summary
    assert [f.month for f in r.missing] == [(2025, 4), (2025, 5), (2025, 6)]


def test_main_exit_code_3_and_help(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    months = sorted({(d.year, d.month) for d in SESSIONS})
    root = tmp_path / "irregular"
    _write_root(root, on_session(10, set(months[::3])))
    assert cd.main(["--root", str(root)]) == 3
    out = capsys.readouterr().out
    assert "Result: no missing distribution." in out
    assert "Needs a look: 1 item(s): TLT (stores distributions, not checked)." in out
    with pytest.raises(SystemExit):
        cd.main(["--help"])
    out = capsys.readouterr().out
    assert "exit codes:" in out and "  3  nothing missing, but something needs a look" in out


# eng-divcheck-3 review: a move read from noise must never hide an earlier gap.


def test_gap_before_a_move_is_still_flagged() -> None:
    # Review case F: a monthly payer on session 1 with a gap in 2023-05, then a real move to
    # session 4 from 2024-01. #377 exits 1 (2023-05 MISSING); skipping the months before the move
    # turned that into exit 0. They are now checked against the old window.
    moved = {(d.year, d.month) for d in SESSIONS if (d.year, d.month) >= (2024, 1)}
    divs = [d for d in on_session(4, moved) if d.ex_date != nth_session(2023, 5, 1)]
    r = cd.check("TLT", SESSIONS, divs)
    assert "pay date moved: window learned from 2024-02 on" in r.summary
    assert [f.month for f in r.missing] == [(2023, 5)]
    assert "session 1 (before the move)" in r.missing[0].note and cd.exit_code([r]) == 1


def test_scattered_earlier_months_are_not_a_move() -> None:
    # A "move" needs the earlier months to fit a window of their own: here they do not (sessions
    # 8, 8 and an extra-only month on 21), so the whole history is used and the gap is flagged.
    sessions = weekdays(date(2019, 9, 25), date(2021, 8, 10))
    rows = [
        ("2019-12-11", 0.3), ("2019-12-16", 0.1), ("2020-03-11", 0.3), ("2020-06-10", 0.3),
        ("2020-09-29", 0.1), ("2020-12-04", 0.3), ("2021-03-04", 0.3), ("2021-06-04", 0.3),
    ]  # fmt: skip
    divs = [Dividend(date.fromisoformat(d), a) for d, a in rows]
    r = cd.check("SPY", sessions, divs)
    assert "moved" not in r.summary and [f.month for f in r.missing] == [(2020, 9)]


def _old_script() -> ModuleType:
    """The script as of #377 (commit 2acbae0), from git history."""
    src = subprocess.run(
        ["git", "-C", str(SCRIPT.parents[1]), "show", "2acbae0:scripts/check-distributions.py"],
        capture_output=True,
        text=True,
    )
    if src.returncode != 0:
        pytest.skip("git history with #377's script not available")
    mod = ModuleType("check_distributions_377")
    mod.__file__ = str(SCRIPT)  # it finds the repo from its own path
    sys.modules[mod.__name__] = mod
    exec(compile(src.stdout, "check_distributions_377", "exec"), mod.__dict__)
    return mod


def _fuzz_record(rng: random.Random) -> tuple[list[date], list[Dividend]]:
    """A random record with no move: monthly, quarterly or semiannual; a fixed session or an
    nth weekday (plus 0 or 3 days, as SPY's 3rd Friday and QQQ's Monday after it); random extras
    (amount 0.1) and usually one dropped row."""
    start = date(rng.randint(2019, 2024), rng.randint(1, 12), rng.randint(1, 28))
    sessions = weekdays(start, start + timedelta(days=rng.randint(500, 2200)))
    by_month: dict[tuple[int, int], list[date]] = {}
    for d in sessions:
        by_month.setdefault((d.year, d.month), []).append(d)
    period = rng.choice([1, 1, 3, 3, 6])
    phase, skip_jan = rng.randrange(period), period == 1 and rng.random() < 0.5
    fixed = rng.randint(1, 15) if rng.random() < 0.5 else 0
    w, n, off = rng.randrange(5), rng.randint(1, 3), rng.choice([0, 0, 3])
    divs = set()
    for (y, m), ms in sorted(by_month.items()):
        if (m - 1) % period != phase or (skip_jan and m == 1):
            continue
        if fixed:
            day = ms[min(fixed, len(ms)) - 1]
        else:
            first = date(y, m, 1)
            anchor = first + timedelta(days=(w - first.weekday()) % 7 + 7 * (n - 1) + off)
            day = next((s for s in ms if s >= anchor), ms[-1])
        divs.add(Dividend(day, 0.3))
        if rng.random() < 0.08:
            divs.add(Dividend(ms[rng.randrange(len(ms))], 0.1))
    out = sorted(divs, key=lambda d: d.ex_date)
    if out and rng.random() < 0.7:
        out.pop(rng.randrange(len(out)))
    return sessions, out


def test_fuzz_no_record_flagged_by_377_passes_now() -> None:
    # Seeded, fast: 400 records with no planted move. None that #377 flags (exit 1) may exit 0
    # here (review: skipping months before a noise "move" did that to 60 of 3000). Exit 3 is
    # allowed (visible). In a 9000-record run of the same generator: 0 records 1 -> 0, 16
    # 1 -> 3 (unchecked), 126 0 -> 1, all of them a month with no regular row (#377 counted an
    # extra or missed the gap).
    old = _old_script()
    rng = random.Random(384)
    flagged = 0
    for _ in range(400):
        sessions, divs = _fuzz_record(rng)
        if old.check("TLT", sessions, divs).missing:
            flagged += 1
            assert cd.exit_code([cd.check("TLT", sessions, divs)]) != 0, (sessions[0], divs)
    assert flagged > 100  # the generator does plant gaps


def test_script_is_the_module_command_line(tmp_path: Path) -> None:
    # scripts/check-distributions.py stays the documented command (eng-divwire-1 moved the logic
    # into grimstrade.divcheck so the daily run can import it).
    out = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--root", str(tmp_path)],
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0 and "Result: no missing distribution." in out.stdout
