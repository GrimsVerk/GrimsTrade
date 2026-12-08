"""lisbon-audit-1: parser, links, signal filter and exit rules on synthetic sheets (offline)."""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "lisbonaudit1.py"

EMPTY, TXT, NUM, DATE = 0, 1, 2, 3


@pytest.fixture(scope="module")
def la() -> ModuleType:
    spec = importlib.util.spec_from_file_location("lisbonaudit1_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class FakeSheet:
    def __init__(self, grid: list[list[tuple[int, Any]]]) -> None:
        self.grid = grid
        self.nrows = len(grid)
        self.ncols = max(len(r) for r in grid)

    def _cell(self, r: int, c: int) -> tuple[int, Any]:
        row = self.grid[r]
        return row[c] if c < len(row) else (EMPTY, "")

    def cell_type(self, r: int, c: int) -> int:
        return self._cell(r, c)[0]

    def cell_value(self, r: int, c: int) -> Any:
        return self._cell(r, c)[1]


def serial(d: date) -> float:
    return float((d - date(1899, 12, 30)).days)


E = (EMPTY, "")


def test_parse_sheet_reads_blocks_names_and_drops_empty_unnamed(la: ModuleType) -> None:
    labels = [(TXT, "V. Nom"), (TXT, "Qt Adm"), (TXT, "Cotação"), (TXT, "Compra"), (TXT, "Venda")]
    grid: list[list[tuple[int, Any]]] = [
        [E, E, (TXT, "Companhia Açores"), E, E, E, E, E, E, E, E, E],
        [E, E, *labels, *labels[:-1], (TXT, "Venda")],
        [(TXT, "4ª feira"), (DATE, serial(date(1910, 1, 5))), (NUM, 100.0), E, (NUM, 90.0)]
        + [E, E, E, E, E, E, E],
        [(TXT, "4ª feira"), (DATE, serial(date(1910, 1, 12))), (NUM, 100.0), E, (TXT, "x")]
        + [(NUM, 88.0), E, E, E, E, E, E],
        [(TXT, "notas"), (NUM, 5.0)] + [E] * 10,
    ]
    blocks = la.parse_sheet(FakeSheet(grid), 1910)
    assert len(blocks) == 1  # the second block has no name and no entry: dropped
    b = blocks[0]
    assert b.key == "companhia acores" and b.par == 100.0
    assert b.obs == [
        (date(1910, 1, 5), 90.0, None, None),
        (date(1910, 1, 12), None, 88.0, None),
    ]
    assert b.text_cells == 1


def test_keys_and_firm_keys(la: ModuleType) -> None:
    assert la.name_key("Águas de  Lisboa (Portador)") == "aguas de lisboa portador"
    assert la.firm_of("aguas de lisboa portador 1934 t 20") == "aguas de lisboa"
    assert la.firm_of("banco comercial de lisboa 1a emissao") == "banco comercial de lisboa"
    assert la.firm_of("cupao") == "cupao"  # never empty


def test_par_guard_and_greedy_links(la: ModuleType) -> None:
    assert la.par_ok(None, 5.0) and la.par_ok(100000.0, 100.0) and not la.par_ok(100.0, 50.0)

    def blk(key: str, par: float | None) -> Any:
        return la.Block(1920, key, key, par, [])

    prev = {"banco alemtejo": blk("banco alemtejo", 100.0), "fabrica x": blk("fabrica x", 10.0)}
    nxt = {"banco alentejo": blk("banco alentejo", 100.0), "fabrica y": blk("fabrica y", 20.0)}
    links = la.link_years(prev, nxt, 1920)
    kept = [(lk.old, lk.new) for lk in links if not lk.guarded_out]
    assert kept == [("banco alemtejo", "banco alentejo")]
    assert any(lk.guarded_out and lk.old == "fabrica x" for lk in links)


def _block(la: ModuleType, year: int, key: str, trades: dict[int, float]) -> Any:
    """One session on the 10th of each month; trade where given."""
    obs = [(date(year, m, 10), trades.get(m), None, None) for m in range(1, 13)]
    return la.Block(year, key, key, None, obs)


def test_chains_follow_spelling_links(la: ModuleType) -> None:
    years = {
        1920: [_block(la, 1920, "portugueza de vinhos", {})],
        1921: [_block(la, 1921, "portuguesa de vinhos", {})],
        1922: [_block(la, 1922, "portuguesa de vinhos", {})],
    }
    lines, links = la.build_lines(years)
    assert len(lines) == 1 and sorted(lines[0].blocks) == [1920, 1921, 1922]
    assert len(links) == 1


def test_calendar_and_signal_filter(la: ModuleType) -> None:
    cal = la.calendar()
    assert la.mkey(1914, 8) not in cal and la.mkey(1914, 9) not in cal
    pos = {m: i for i, m in enumerate(cal)}
    mk = la.mkey
    # trades at t-12, t-1, t and 3 more months: 6 of 13 -> signal; next month traded
    p = {mk(1930, m): 1.0 for m in (1, 3, 5, 7, 12)} | {mk(1931, 1): 1.0, mk(1931, 2): 1.0}
    s = la.signals(p, cal, pos)
    assert s[mk(1931, 1)] is True
    # remove one month: 5 of 13 -> no signal
    p2 = {k: v for k, v in p.items() if k != mk(1930, 3)}
    assert mk(1931, 1) not in la.signals(p2, cal, pos)
    # missing t-1 -> no signal even with enough months
    p3 = {k: v for k, v in p.items() if k != mk(1930, 12)} | {mk(1930, 9): 1.0}
    assert mk(1931, 1) not in la.signals(p3, cal, pos)
    # closure: for t = 1914-10, t-1 is 1914-07 and the window starts 1913-08
    p4 = {mk(1913, 8): 1.0, mk(1913, 10): 1.0, mk(1914, 1): 1.0, mk(1914, 3): 1.0}
    p4 |= {mk(1914, 7): 1.0, mk(1914, 10): 1.0}
    assert la.signals(p4, cal, pos)[mk(1914, 10)] is False  # no 1914-11 trade


def test_usable_window_and_reappearance(la: ModuleType) -> None:
    leave = date(1930, 12, 31)
    assert la.usable(leave - timedelta(days=55), leave)
    assert not la.usable(leave - timedelta(days=56), leave)
    assert not la.usable(None, leave)
    years = {
        1930: [_block(la, 1930, "fabrica de papel", {11: 5.0})],
        1931: [_block(la, 1931, "other firm", {})],
        1932: [_block(la, 1932, "fabrica de papel", {})],
    }
    lines, _ = la.build_lines(years)
    first = next(ln for ln in lines if ln.first == 1930)
    assert la.reappears(first, lines)
    d = la.last_dates([first])
    assert d["trade"] == date(1930, 11, 10) and d["trade_or_quote"] == date(1930, 11, 10)


def test_verdict_needs_every_rule(la: ModuleType) -> None:
    def audit(median: float) -> dict[str, Any]:
        t2 = {"T2_relevant_trade_or_quote": {"share": 0.6}}
        return {
            "links": {"T1b_par_agree_share": 0.95},
            "exits_line": t2,
            "exits_firm": t2,
            "signals": {
                "T3_sticky_share": 0.05,
                "T4_next_month_share": 0.9,
                "T5_median": median,
                "T5_share_months_ge_9": 0.95,
            },
            "T6_exit_rate_by_decade": {"1900": {"rate": 0.05}},
        }

    assert la.verdict(audit(25), 38)["verdict"] == "GO"
    assert la.verdict(audit(17), 38)["verdict"] == "PARK"
    assert la.verdict(audit(25), 30)["verdict"] == "PARK"
    assert la.verdict(audit(25), None)["verdict"] == "PARK"
