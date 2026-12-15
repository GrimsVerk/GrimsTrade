"""The LP leak test, a CI test only (CoS rulings 2026-12-08 22:32 and 23:50 UTC; private-publish-3
and -4; `tests/leaklp.py`).

The runner runs no LP and needs no scipy or numpy: with commitment-only lines for every book that
reads or holds a P2-priced instrument, there is nothing for an LP to check at run time. This module
proves on a simulated record that the public set bounds no P2 return at all:

1. The strongest reader: it knows every book's exact P2 weights month by month (from the opened
   records) and every part of each book's return that is not a P2 return (coins, cash, costs).
   Each public figure (the coin-only books' monthly whole-percent cells) is a slab in the P2
   monthly returns; the commitment-only lines carry no figure; a coin-only book's label speaks
   about the coins it read, and the record shows it read no P2 instrument on any day. Every P2
   instrument's return over every run of private months (up to 12) is then bounded only by the
   reader's prior (`leaklp.BOX` per month): the LP's min and max are the prior's.
2. The LP has teeth: one quarterly 5-point band for the SPY yardstick, as #499 published it,
   bounds SPY's quarter to about 5 points on the same record.

And that the runner cannot be stopped by an optional dependency: it imports neither scipy nor
numpy, and the package declares no runtime dependency.
"""

import json
import subprocess
import sys
import tomllib
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import leaklp
import pytest
from test_private_publish import COIN_ONLY, market, paths
from test_private_record import SALT, SECRET, daily_job, git

from grimstrade import data, ledger, pricesource, publish, report, sources, weekly
from grimstrade.strategies import DISCRETE, LIVE

# --- the LP itself ---


def cell(coef: dict[tuple[str, str], float], lo: float, hi: float) -> leaklp.Cell:
    return leaklp.Cell("b", "p", coef, lo, hi)


def test_one_whole_percent_cell_bounds_its_instrument_to_one_point() -> None:
    n = leaklp.narrowest([cell({("SPY", "2027-01"): 1.0}, 2.5, 3.5)])
    assert n is not None and n.width == pytest.approx(1.0)


def test_two_offset_slabs_cut_each_other() -> None:
    a, b = ("SPY", "2027-01"), ("TLT", "2027-01")
    cells = [cell({a: 1.0, b: 1.0}, 0.0, 1.0), cell({a: 1.0, b: -1.0}, 0.0, 1.0)]
    lo, hi = leaklp.Solver(cells).range_of([a])
    assert (lo, hi) == pytest.approx((0.0, 1.0))


def test_a_variable_no_cell_touches_has_the_prior() -> None:
    solver = leaklp.Solver([cell({("SPY", "2027-01"): 1.0}, 2.5, 3.5)])
    lo, hi = solver.range_of([("SPY", "2027-02"), ("SPY", "2027-03")])
    assert (lo, hi) == (-2 * leaklp.BOX, 2 * leaklp.BOX)


def test_contradicting_cells_are_an_error() -> None:
    v = ("SPY", "2027-01")
    with pytest.raises(ValueError, match="infeasible"):
        leaklp.narrowest([cell({v: 1.0}, 0.0, 1.0), cell({v: 1.0}, 2.0, 3.0)])


# --- the simulated record ---

pytestmark = pytest.mark.usefixtures("backtest_memo")  # ci-speed-2, as test_private_publish

SWITCH = datetime(2026, 9, 26, 22, 30, tzinfo=UTC)
RUNS = [SWITCH + timedelta(days=n) for n in range(1, 100, 7)]  # weekly to 2027-01-03
PRIVATE_MONTHS = ("2026-10", "2026-11", "2026-12")


@pytest.fixture(scope="module")
def record(tmp_path_factory: pytest.TempPathFactory, backtest_memo: None) -> tuple[Path, Path]:
    """The real runner, switched to private mode in late September and run weekly to January
    (October to December complete). Returns the record and a clone with the private rows
    re-fetched (as the desktop does), where the true numbers can be computed."""
    from test_private_record import CONFIG

    from grimstrade import desktop, marketdata

    mp = pytest.MonkeyPatch()
    mp.setenv(marketdata.CONFIG, json.dumps(CONFIG))
    mp.setattr(marketdata, "MIN_INTERVAL", 0.0)
    saved = dict(sources.HEADERS)
    tmp = tmp_path_factory.mktemp("lp")
    trail, code = tmp / "trail", tmp / "code"
    trail.mkdir()
    code.mkdir()
    try:
        git(trail, SWITCH, "init", "-q")
        get = market(paths())
        assert daily_job(trail, code, SWITCH, None, get) == []
        for now in RUNS:
            assert daily_job(trail, code, now, SECRET, get) == []
        full = tmp / "full"
        git(tmp, SWITCH, "clone", "-q", str(trail), str(full))
        desktop.restore(full, SECRET, get, RUNS[-1] + timedelta(hours=8))
    finally:
        mp.undo()
        sources.HEADERS.clear()
        sources.HEADERS.update(saved)
    return trail, full


def month_end(m: str) -> date:
    return weekly.month_end(date(int(m[:4]), int(m[5:7]), 1))


def mean_weights(full: Path) -> dict[str, dict[str, dict[str, float]]]:
    """{book: {month: {ETF: its weight in force, averaged over the month's days}}} from the
    opened records: what the strongest reader is assumed to know."""
    by: dict[str, list[tuple[datetime, dict[str, float]]]] = {}
    for t, row in ledger.in_force(full)[0]:
        by.setdefault(row["strategy"], []).append((t, row["weights"]))
    out: dict[str, dict[str, dict[str, float]]] = {}
    for book, steps in by.items():
        for m in PRIVATE_MONTHS:
            d, sums, n = date(int(m[:4]), int(m[5:7]), 1), dict[str, float](), 0
            while d <= month_end(m):
                at = datetime(d.year, d.month, d.day, tzinfo=UTC)
                w = next((x for t, x in reversed(steps) if t <= at), {})
                for s, x in w.items():
                    if data.UNIVERSE[s] == data.ETF:
                        sums[s] = sums.get(s, 0.0) + x
                n += 1
                d += timedelta(days=1)
            out.setdefault(book, {})[m] = {s: x / n for s, x in sums.items()}
    return out


def etf_months(full: Path) -> dict[tuple[str, str], float]:
    """{(ETF, month): its close-to-close return over the month, in percentage points}."""
    out: dict[tuple[str, str], float] = {}
    for sym, bars in data.load_all(full).items():
        if data.UNIVERSE[sym] != data.ETF:
            continue
        ends: dict[str, float] = {}
        for b in bars:
            ends[f"{b.date:%Y-%m}"] = b.close
        ms = sorted(ends)
        out |= {(sym, c): 100 * (ends[c] / ends[p] - 1) for p, c in zip(ms, ms[1:], strict=False)}
    return out


def public_cells(trail: Path, full: Path) -> list[leaklp.Cell]:
    """Every figure the public summary shows, as the strongest reader's slab: `lo <= sum(w *
    x) <= hi` with the book's exact mean ETF weights `w` per month and its true non-P2 part
    folded into the bounds (so the true returns satisfy every slab exactly)."""
    weights, x = mean_weights(full), etf_months(full)
    labels = {weekly.row_label(b): b for b in LIVE}
    results = report.book_results(full, data.load_all(full))
    out = []
    page = weekly.page_cells((trail / "reports" / "weekly.md").read_text())
    assert page, "the summary shows no figure"
    for (row, m), text in page.items():
        if text == "-" or m not in PRIVATE_MONTHS:
            continue
        book = labels[row]
        w = weights.get(book, {}).get(m, {})
        coef = {(s, m): v for s, v in w.items() if v}
        res = results[book]
        prev = month_end(m).replace(day=1) - timedelta(days=1)
        value = 100 * (weekly.equity_on(res, month_end(m)) / weekly.equity_on(res, prev) - 1)
        n = int(text.rstrip("%"))
        assert round(value) == n
        known = value - sum(v * x[k] for k, v in coef.items())
        out.append(leaklp.Cell(book, m, coef, n - 0.5 - known, n + 0.5 - known))
    return out


def all_spans() -> list[list[tuple[str, str]]]:
    etfs = [s for s, c in data.UNIVERSE.items() if c == data.ETF]
    ms = list(PRIVATE_MONTHS)
    return [[(s, m) for m in ms[i:j]] for s in etfs for i in range(len(ms))
            for j in range(i + 1, len(ms) + 1)]  # fmt: skip


def test_the_public_set_bounds_no_p2_return(record: tuple[Path, Path]) -> None:
    trail, full = record
    history = data.load_all(full)
    publish.reopen(full, SALT, history, LIVE, DISCRETE)
    cells = public_cells(trail, full)
    assert {c.book for c in cells} == COIN_ONLY  # the coin books' months are shown...
    assert {c.period for c in cells} == set(PRIVATE_MONTHS)
    assert all(not any(c.coef.values()) for c in cells)  # ...and none has a P2 coefficient
    solver = leaklp.Solver(cells)
    for span in all_spans():
        assert solver.range_of(span) == (-leaklp.BOX * len(span), leaklp.BOX * len(span)), span
    # The commitment-only lines carry no figure, and a coin-only book's label is about the
    # coins it read: re-run on the bars each line saw, no coin-only decision read a P2 one.
    p2 = frozenset(s for s, c in data.UNIVERSE.items() if c == data.ETF)
    for row in ledger.decisions(trail):
        if row.get("kind") in ("discrete", "continuous"):
            seen = publish.seen_at(history, row)
            weights, _, read = pricesource.decide(LIVE[row["strategy"]], seen, p2)
            assert not pricesource.p2_priced(read, weights, p2), row["strategy"]
        elif "commitment" in row:
            assert set(row) <= {"time", "strategy", "kind", "data_through", "commitment",
                                "code", "code_hash"}  # fmt: skip


def test_the_lp_has_teeth_on_the_same_record(record: tuple[Path, Path]) -> None:
    """#499's quarterly 5-point band for the SPY yardstick, on this record: it bounds SPY's
    return over the quarter to about 5 points (the band, with the weight 1 and the compounding
    folded in), where the public set leaves the prior's 180."""
    trail, full = record
    history = data.load_all(full)
    publish.reopen(full, SALT, history, LIVE, DISCRETE)
    res = report.book_results(full, history)["buy_hold_spy"]
    value = 100 * (weekly.equity_on(res, date(2026, 12, 31))
                   / weekly.equity_on(res, date(2026, 9, 30)) - 1)  # fmt: skip
    weights, x = mean_weights(full), etf_months(full)
    coef: dict[tuple[str, str], Any] = {}
    for m in PRIVATE_MONTHS:
        coef |= {(s, m): v for s, v in weights["buy_hold_spy"][m].items() if v}
    known = value - sum(v * x[k] for k, v in coef.items())
    lo = 5 * (value // 5)
    band = leaklp.Cell("buy_hold_spy", "2026-Q4", coef, lo - known, lo + 5 - known)
    cells = [*public_cells(trail, full), band]
    a, b = leaklp.Solver(cells).range_of([("SPY", m) for m in PRIVATE_MONTHS])
    assert b - a < 6.0


# --- no optional dependency can stop the public run ---


def test_the_runner_imports_no_scipy_or_numpy() -> None:
    code = (
        "import sys, grimstrade.run_daily, grimstrade.publish, grimstrade.weekly, "
        "grimstrade.desktop, grimstrade.pricesource\n"
        "bad = sorted(m for m in sys.modules if m.split('.')[0] in ('scipy', 'numpy'))\n"
        "print(','.join(bad))"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == ""


def test_the_package_declares_no_runtime_dependency() -> None:
    root = Path(__file__).resolve().parents[1]
    project = tomllib.loads((root / "pyproject.toml").read_text())["project"]
    assert project["dependencies"] == []
