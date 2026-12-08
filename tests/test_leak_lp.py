"""The LP leak test (CoS ruling 2026-12-08 22:32 UTC; private-publish-3; `grimstrade.leaklp`).

Binding rule: over everything published together, no P2 instrument's return over any span of
months may be bounded tighter than `leaklp.THRESHOLD` (1 percentage point). This module fails the
build otherwise, on two records:

1. **Idealised**: many synthetic quarters in which the reader knows every book's exact P2 weights
   month by month and every non-P2 part of its return (coins, cash, costs), as in the inverting
   review's LP (research/private-publish-2.md). The schedule (`weekly.schedule`) must pass on its
   own, before the runner's check withholds anything, and pass with the margin `PUBLISH_MIN`
   after it.
2. **Real code**: a private record of the real runner on synthetic prices (several complete
   quarters), its candidate cells built by `weekly.candidates` and the cells the summary shows.

It also shows that the CoS's starting schedule (quarterly whole percent, 5-point bands only for
books with a crypto part, monthly yardsticks) fails, which is why the schedule is coarser.
"""

import math
import random
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from test_private_publish import ETFS, check_monthly, market, paths, tables
from test_private_record import SALT, SECRET, daily_job, git

from grimstrade import data, leaklp, report, weekly

# --- the LP itself ---


def cell(coef: dict[tuple[str, str], float], lo: float, hi: float) -> leaklp.Cell:
    return leaklp.Cell("b", "p", coef, lo, hi)


def test_one_whole_percent_cell_bounds_its_instrument_to_one_point() -> None:
    n = leaklp.narrowest([cell({("SPY", "2027-01"): 1.0}, 2.5, 3.5)])
    assert n is not None and n.width == pytest.approx(1.0)


def test_two_offset_slabs_cut_each_other() -> None:
    """The inverting review's finding in one line: two books holding the same instrument, each
    shifted by a public (crypto) part, can pin it far below either cell's width."""
    a = cell({("TLT", "2027-01"): 1 / 6}, -0.71, 4.29)  # TLT in [-4.3, 25.7]
    b = cell({("TLT", "2027-01"): 0.2}, -5.63, -0.63)  # TLT in [-28.2, -3.2]
    n = leaklp.narrowest([a, b])
    assert n is not None and n.width == pytest.approx(4.26 - 3.15, abs=0.01)
    assert not leaklp.passes([a, b], threshold=1.5)
    kept, withheld = leaklp.admit([a, b], threshold=1.5)
    assert kept == [a] and withheld == [b]


def test_a_span_across_components_is_the_sum_of_its_parts() -> None:
    cells = [cell({("SPY", "2027-01"): 1.0}, 0.0, 2.0), cell({("SPY", "2027-02"): 1.0}, 1.0, 3.0)]
    widths = {(b.first, b.last): b.width for b in leaklp.span_bounds(cells)}
    assert widths == {("2027-01", "2027-01"): 2.0, ("2027-02", "2027-02"): 2.0,
                      ("2027-01", "2027-02"): 4.0}  # fmt: skip


def test_contradicting_cells_are_an_error() -> None:
    cells = [cell({("SPY", "2027-01"): 1.0}, 0.0, 1.0), cell({("SPY", "2027-01"): 1.0}, 5, 6)]
    with pytest.raises(ValueError, match="infeasible"):
        leaklp.narrowest(cells)


# --- 1. the idealised record ---

P2 = tuple(ETFS)
COINS = ("BTC", "ETH")
MONTH_SD = {"SPY": 4.5, "QQQ": 5.5, "GLD": 4.5, "TLT": 4.0}
VOL = {"SPY": 16, "QQQ": 20, "GLD": 15, "TLT": 14, "BTC": 60, "ETH": 80}
Weights = tuple[dict[str, float], dict[str, float]]


def month_weights(book: str, rng: random.Random, trend: dict[str, bool]) -> Weights:
    """(P2 weights, coin weights) of each live book in one month, as its rule makes them; the
    four trend books share one in/out signal per asset, as they do live (the worst case: their
    slabs are nearly parallel)."""
    ins = [a for a in P2 if trend[a]]
    coins_in = [c for c in COINS if trend[c]]
    if book == "buy_hold_spy":
        return {"SPY": 1.0}, {}
    if book == "sixty_forty":
        return {"SPY": 0.6, "TLT": 0.4}, {}
    if book == "equal_weight":
        return {a: 1 / 6 for a in P2}, {c: 1 / 6 for c in COINS}
    if book == "buy_hold_btc":
        return {}, {"BTC": 1.0}
    if book == "crypto_mean_reversion":
        return {}, {c: 0.5 for c in COINS if rng.random() < 0.2}
    if book == "ts_momentum":
        coin_w = {c: 0.4 / (VOL[c] / 100) / 6 * rng.uniform(0.6, 1.4) for c in coins_in}
        return {a: 1 / 6 for a in ins}, coin_w
    if book == "xs_momentum":
        w: dict[str, float] = {}
        for _ in range(6):
            for p in rng.sample([*P2, *COINS], 2):
                w[p] = w.get(p, 0.0) + 1 / 12
        return {a: x for a, x in w.items() if a in P2}, {c: x for c, x in w.items() if c in COINS}
    if book == "vol_target_spy":
        return {"SPY": min(1.0, 10 / rng.uniform(9, 30))}, {}
    if book == "risk_parity":
        v = {a: VOL[a] * rng.uniform(0.8, 1.2) for a in VOL}
        t = sum(1 / x for x in v.values())
        return {a: 1 / v[a] / t for a in P2}, {c: 1 / v[c] / t for c in COINS}
    if book == "preset_careful":
        etf_w = {a: 0.225 * min(1.0, 20 / rng.uniform(10, 30)) for a in ins}
        return etf_w, {c: 0.05 * min(1.0, 20 / VOL[c] / rng.uniform(0.7, 1.3)) for c in coins_in}
    if book == "preset_middle":
        return {a: 0.2 for a in ins}, {c: 0.1 for c in coins_in}
    if book == "own_vol_70":
        s = rng.uniform(0.4, 1.0)
        return {a: s / 6 for a in ins}, {c: s / 6 for c in coins_in}
    raise KeyError(book)


BOOKS = ["buy_hold_btc", "buy_hold_spy", "sixty_forty", "equal_weight", "ts_momentum",
         "xs_momentum", "vol_target_spy", "risk_parity", "crypto_mean_reversion",
         "preset_careful", "preset_middle", "own_vol_70"]  # fmt: skip
Schedule = Callable[[str], tuple[str, int]]


def start_schedule(book: str) -> tuple[str, int]:
    """The CoS's starting point: per-book quarterly whole percent, 5-point bands for books with
    a crypto part, the yardsticks monthly."""
    crypto = {"equal_weight", "ts_momentum", "xs_momentum", "risk_parity", "preset_careful",
              "preset_middle", "own_vol_70", "buy_hold_btc", "crypto_mean_reversion"}  # fmt: skip
    if book in ("buy_hold_spy", "sixty_forty", "equal_weight", "buy_hold_btc"):
        return ("M", 5 if book in crypto and book != "buy_hold_btc" else 1)
    return ("Q", 5 if book in crypto else 1)


def idealised(quarters: int, seed: int, schedule: Schedule = weekly.schedule) -> list[leaklp.Cell]:
    """Every cell the schedule publishes over `quarters` synthetic quarters, oldest first, as
    the strongest reader sees it."""
    rng = random.Random(seed)
    trend = dict.fromkeys(VOL, True)
    cells = []
    for q in range(quarters):
        months = [f"{2030 + q // 4:04d}-{3 * (q % 4) + m + 1:02d}" for m in range(3)]
        x: dict[tuple[str, str], float] = {}
        per: dict[tuple[str, str], tuple[dict[str, float], float]] = {}
        for m in months:
            for a in VOL:
                if rng.random() < 0.1:
                    trend[a] = not trend[a]
            for a in P2:
                x[a, m] = rng.gauss(0.7, MONTH_SD[a])
            coin = {c: rng.gauss(2, 20) for c in COINS}
            rf = rng.uniform(0, 0.45)
            for b in BOOKS:
                wp, wc = month_weights(b, rng, trend)
                known = sum(w * coin[c] for c, w in wc.items())
                known += (1 - sum(wp.values()) - sum(wc.values())) * rf - rng.uniform(0, 0.05)
                per[b, m] = (wp, known)
        for b in BOOKS:
            period, band = schedule(b)
            for group in [[m] for m in months] if period == "M" else [months]:
                coef: dict[tuple[str, str], float] = {}
                known = value = 0.0
                for m in group:
                    wp, k = per[b, m]
                    for a, w in wp.items():
                        coef[a, m] = w
                        value += w * x[a, m]
                    known += k
                lo, hi = weekly.band_of(value + known, band)
                cells.append(leaklp.Cell(b, f"{period}{group[0]}", coef, lo - known, hi - known))
    return cells


def test_the_schedule_passes_the_lp_on_many_idealised_quarters() -> None:
    """Fifty years of quarters, exact weights. Before the runner's check: nothing under the
    threshold. After it (fail closed at PUBLISH_MIN): the margin holds and almost nothing is
    withheld. research/private-publish-3.md has the larger runs (400 quarters, three seeds)."""
    cells = idealised(200, seed=1)
    raw = leaklp.narrowest(cells)
    assert raw is not None and raw.width >= leaklp.THRESHOLD
    kept, withheld = leaklp.admit(cells, threshold=weekly.PUBLISH_MIN)
    after = leaklp.narrowest(kept)
    assert after is not None and after.width >= weekly.PUBLISH_MIN - 1e-9
    assert len(withheld) <= 0.01 * len(cells)


def test_the_starting_schedule_fails_the_lp() -> None:
    n = leaklp.narrowest(idealised(60, seed=1, schedule=start_schedule))
    assert n is not None and n.width < leaklp.THRESHOLD


def test_the_coin_books_add_no_constraint() -> None:
    """A book of coins and cash only (`weekly.P2_FREE`) has no P2 coefficient: its monthly whole
    percent says nothing about a P2 price."""
    cells = idealised(4, seed=2)
    free = [c for c in cells if c.book in weekly.P2_FREE]
    assert free and all(not any(c.coef.values()) for c in free)


# --- 2. the real-code record ---

SWITCH = datetime(2026, 3, 26, 22, 30, tzinfo=UTC)
RUNS = [SWITCH + timedelta(days=n) for n in range(1, 284, 7)]  # weekly to 2027-01-03


@pytest.fixture(scope="module")
def long_record(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """The real runner, switched to private mode in late March and run weekly to January:
    three complete private quarters (Q2-Q4 2026). Returns the record and a clone of it with
    the private rows re-fetched (as the desktop does), where the true numbers can be computed."""
    from test_private_record import CONFIG

    from grimstrade import desktop, marketdata, sources

    mp = pytest.MonkeyPatch()
    mp.setenv(marketdata.CONFIG, __import__("json").dumps(CONFIG))
    mp.setattr(marketdata, "MIN_INTERVAL", 0.0)
    saved = dict(sources.HEADERS)
    tmp = tmp_path_factory.mktemp("long")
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


def real_cells(trail: Path) -> tuple[list[weekly.Candidate], list[weekly.Candidate]]:
    from grimstrade import ledger, publish
    from grimstrade.strategies import DISCRETE, LIVE

    history = data.load_all(trail)
    publish.reopen(trail, SALT, history, LIVE, DISCRETE)
    results = report.book_results(trail, history)
    assert ledger.in_force(trail)[0]
    return weekly.candidates(trail, history, results), weekly.published_cells(
        trail, history, results
    )[0]


def test_the_real_record_passes_the_lp(long_record: tuple[Path, Path]) -> None:
    _, full = long_record
    cands, shown = real_cells(full)
    quarterly = [c for c in cands if c.period == weekly.QUARTER]
    assert len({c.end for c in quarterly}) >= 3  # Q2-Q4 2026
    assert any(any(c.cell.coef.values()) for c in quarterly)
    raw = leaklp.narrowest([c.cell for c in cands])
    after = leaklp.narrowest([c.cell for c in shown])
    assert raw is not None and raw.width >= leaklp.THRESHOLD
    assert after is not None and after.width >= weekly.PUBLISH_MIN - 1e-9
    # The slabs are honest: the true P2 month returns satisfy every cell.
    x = weekly._p2_month_returns(data.load_all(full))
    for c in cands:
        v = sum(w * x[k] for k, w in c.cell.coef.items())
        assert c.cell.lo - 1e-6 <= v <= c.cell.hi + 1e-6


def test_the_real_summary_shows_exactly_the_admitted_cells(long_record: tuple[Path, Path]) -> None:
    trail, full = long_record
    text = (trail / "reports" / "weekly.md").read_text()
    assert check_monthly(text) == []
    _, shown = real_cells(full)
    found = {kind: (header, rows) for kind, header, rows in tables(text)}
    header, rows = found["Q"]
    by_name = {r[0].removesuffix(" (yardstick)"): r for r in rows}
    for c in shown:
        if c.period != weekly.QUARTER:
            continue
        label = weekly.period_label(c.period, c.end)
        if label in header:
            row = by_name[weekly.PLAIN.get(c.book, report.plain_name(c.book))]
            assert row[header.index(label)] == c.text
    assert all(math.isfinite(c.cell.lo) for c in shown)
    assert date(2026, 12, 31) in {c.end for c in shown}


# --- inverting review 2: the switch quarter and frozen cells ---


def test_the_public_months_are_those_on_the_record_branch(long_record: tuple[Path, Path]) -> None:
    """The bars up to the switch stay public on the branch: their months are known to a reader."""
    _, full = long_record  # the branch's files as committed, the private rows re-fetched
    public = weekly._public_months(full, data.load_all(full))
    assert ("SPY", "2026-02") in public
    assert ("SPY", "2026-04") not in public and ("SPY", "2026-03") not in public


def test_a_quarter_that_straddles_the_switch_is_a_dash(
    long_record: tuple[Path, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Finding 1: with the switch inside a quarter, every P2 book's band would bound the same
    short private stretch. Such a quarter is never published, whatever its values."""
    _, full = long_record
    monkeypatch.setattr(weekly, "_public_months", lambda root, history: {
        (s, "2026-04") for s in ETFS})  # fmt: skip
    cands, shown = real_cells(full)
    q2 = [c for c in cands if c.period == weekly.QUARTER and c.end == date(2026, 6, 30)]
    assert q2 and all(c.text == "-" and not c.cell.coef for c in q2)
    q3 = [c for c in shown if c.period == weekly.QUARTER and c.end == date(2026, 9, 30)]
    assert q3 and all(c.text != "-" for c in q3)
    monthly = [c for c in cands if c.period == weekly.MONTH and c.end == date(2026, 4, 30)]
    assert monthly and all(c.text != "-" for c in monthly)


def set_cell(page: str, row: str, period: str, text: str) -> str:
    """`page` with the cell of `row` under `period` replaced by `text`."""
    out, head = [], []
    for line in page.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| Strategy |"):
            head = cells
        elif line.startswith("|") and cells[0] == row and period in head:
            cells[head.index(period)] = text
            line = "| " + " | ".join(cells) + " |"
        out.append(line)
    return "\n".join(out) + "\n"


def test_a_published_cell_keeps_its_text(long_record: tuple[Path, Path]) -> None:
    """A cell the page already shows is never published with another text (a revised row, a
    line that no longer reopens, a closed book leaving the check), and a dash stays a dash."""
    trail, full = long_record
    from grimstrade import publish
    from grimstrade.strategies import DISCRETE, LIVE

    history = data.load_all(full)
    publish.reopen(full, SALT, history, LIVE, DISCRETE)
    results = report.book_results(full, history)
    page = (trail / "reports" / "weekly.md").read_text()
    shown, _ = weekly.published_cells(full, history, results, previous=page)
    a, b = [c for c in shown if c.period == weekly.QUARTER and c.end == date(2026, 9, 30)][:2]
    label = weekly.period_label(a.period, a.end)
    assert weekly.page_cells(page)[weekly.row_label(a.book), label] == a.text
    band = weekly.parse_band(a.text, weekly.BAND)
    assert band is not None
    moved = f"{int(band[0]) + 5:+d} to {int(band[1]) + 5:+d}%"
    edited = set_cell(set_cell(page, weekly.row_label(a.book), label, moved),
                      weekly.row_label(b.book), label, "-")  # fmt: skip
    again, withheld = weekly.published_cells(full, history, results, previous=edited)
    texts = {(c.book, c.end): c.text for c in again if c.period == weekly.QUARTER}
    assert texts[a.book, a.end] == moved
    assert (b.book, b.end) not in texts
    assert any((c.book, c.end) == (b.book, b.end) for c in withheld)
    assert weekly.parse_band("+3%", 1) == (2.5, 3.5) and weekly.parse_band("0%", 1) == (-0.5, 0.5)
    assert weekly.parse_band("+3 to +8%", weekly.BAND) is None
