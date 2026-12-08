"""aqr-century-bar-1 pure functions on synthetic numbers (offline; no AQR data)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
a: Any = importlib.import_module("aqrcentury1")


def test_series_list_is_the_cards_40_in_five_families() -> None:
    specs = a.spec_list()
    assert len(specs) == 40
    fams = {f: sum(s.family == f for s in specs) for f in a.FAMILIES}
    assert fams == {"Value": 9, "Momentum": 9, "Carry": 6, "Defensive": 7, "Multi-style": 9}
    names = {s.name for s in specs}
    assert "Currencies Defensive" not in names and "US Stock Selection Carry" not in names
    assert "All Macro Defensive" in names


def test_post_publication_starts_follow_the_card() -> None:
    assert a.post_start("Value", "US") == a.ym(1985, 1)  # 1980, clipped to the yardstick
    assert a.post_start("Momentum", "US") == a.ym(1994, 1)
    assert a.post_start("Momentum", "Intl") == a.ym(1999, 1)
    assert a.post_start("Carry", "FX") == a.ym(1985, 1)
    assert a.post_start("Momentum", "COM") == a.ym(2007, 1)
    assert a.post_start("Multi-style", "US") == a.ym(1994, 1)
    assert a.post_start("Multi-style", "EQ") == a.ym(2019, 1)
    assert a.post_start("Value", "AllSS") == a.ym(1994, 1)
    assert a.post_start("Defensive", "AllSS") == a.ym(2015, 1)
    assert a.post_start("Carry", "All") == a.ym(2019, 1)
    assert a.post_start("Multi-style", "All") == a.ym(2019, 1)


def test_comparators() -> None:
    by = {s.name: s.comparator for s in a.spec_list()}
    assert by["US Stock Selection Momentum"] == "TSMOM^EQ"
    assert by["Fixed income Carry"] == "TSMOM^FI"
    assert by["Commodities Value"] == "TSMOM^CM"
    assert by["All asset classes Multi-style"] == "TSMOM"


def test_parse_table_reads_text_and_serial_dates_on_the_grid() -> None:
    rows: list[list[object]] = [
        ["notes"],
        ["Date", "X", "Y"],
        ["01/31/2000", 1.0, None],
        [36585.0, "2.5", 3.0],  # Excel serial of 2000-02-29
        ["03/31/2026", 9.0, 9.0],  # after the last month: dropped
    ]
    t = a.parse_table(rows, "X", a.ym(1999, 12), a.ym(2000, 3))
    assert math.isnan(t["X"][0]) and t["X"][1] == 1.0 and t["X"][2] == 2.5
    assert math.isnan(t["Y"][1]) and t["Y"][2] == 3.0 and math.isnan(t["X"][3])


def test_to_decimal_detects_percent() -> None:
    x = {"a": np.array([1.5, -2.0, 0.7, np.nan])}
    d, s = a.to_decimal(x)
    assert s == 100.0 and d["a"][0] == pytest.approx(0.015)
    d, s = a.to_decimal({"a": np.array([0.015, -0.02])})
    assert s == 1.0


def test_drags() -> None:
    assert a.single_drag_sr("Momentum", "US") == 0.50
    assert a.single_drag_sr("Value", "EQ") == pytest.approx(1 * 0.0005 / 0.10)
    x = np.array([0.01, -0.01, 0.02, np.nan])
    r = a.return_drag(0.1, x)
    assert r[0] == pytest.approx(0.1 * float(np.nanstd(x, ddof=1)) / math.sqrt(12))
    assert math.isnan(r[3])
    # a composite equal to the mean of its parts carries the mean drag
    p1, p2 = np.array([0.01, 0.02, -0.01, 0.0]), np.array([0.03, -0.02, 0.01, 0.02])
    comp = (p1 + p2) / 2
    cd = a.composite_drag(comp, [p1, p2], [np.full(4, 0.001), np.full(4, 0.003)])
    assert cd == pytest.approx(np.full(4, 0.002))


def test_combine_iv_respects_entry_history_and_min_series() -> None:
    rng = np.random.default_rng(0)
    n = 60
    x1 = rng.normal(0, 0.01, n)
    x2 = rng.normal(0, 0.03, n)
    g, d = a.combine_iv([x1, x2], [np.zeros(n), np.full(n, 0.001)], [0, 40], 1)
    assert np.isnan(g[:24]).all()  # 24 months of history first
    assert g[30] == pytest.approx(x1[30])  # x2 not entered before month 40
    w1 = 1 / np.std(x1[41 - 36 : 41], ddof=1)
    w2 = 1 / np.std(x2[41 - 36 : 41], ddof=1)
    assert g[41] == pytest.approx((w1 * x1[41] + w2 * x2[41]) / (w1 + w2))
    assert d[41] == pytest.approx(w2 * 0.001 / (w1 + w2))
    g2, _ = a.combine_iv([x1, x2], [np.zeros(n), np.zeros(n)], [0, 40], 2)
    assert np.isnan(g2[:40]).all() and np.isfinite(g2[40:]).all()


def test_window_and_compare() -> None:
    rng = np.random.default_rng(1)
    n = 120
    b = rng.normal(0.005, 0.03, n)
    c = b + rng.normal(0.002, 0.01, n)
    c[:10] = np.nan
    w = a.window(c, b, a.ym(2000, 1), a.ym(2000, 1), a.ym(2009, 12))
    assert w is not None
    x, y, first = w
    assert first == a.ym(2000, 11) and len(x) == 110
    idx = a.stationary_indices(len(x), 200, 12.0, 3)
    r = a.compare(x, y, first, idx)
    assert r["d"] == pytest.approx(a.sharpe(x) - a.sharpe(y))
    assert r["se"] >= r["se_jk"] and r["z"] == pytest.approx(r["d"] / r["se"])
    assert a.window(c, b, a.ym(2000, 1), a.ym(2000, 1), a.ym(2000, 12)) is None


def test_verdicts() -> None:
    assert a.verdict(5.0, 0.1) == "PASS"
    assert a.verdict(5.0, -0.1) == "near"
    assert a.verdict(3.2, 0.1) == "near"
    assert a.verdict(1.0, 0.1) == "fail"
    assert a.negative_label(-0.01) == "strong cleaner negative"
    assert a.negative_label(0.2) == "cleaner negative"
    assert a.negative_label(0.5) == "undecided"


def test_build_and_rows_on_synthetic_data() -> None:
    grid0, last = a.ym(1980, 1), a.LAST
    n = last - grid0 + 1
    rng = np.random.default_rng(2)
    cen = {s.name: rng.normal(0.003, 0.02, n) for s in a.spec_list()}
    ts = {c: rng.normal(0.004, 0.03, n) for c in a.TSMOM_COLS}
    ser, pairs = a.build(grid0, cen, ts)
    assert len(pairs) == 43
    assert {p.name for p in pairs if p.family == "Combination"} == {
        "C1 styles-iv",
        "C2 aggregates-iv",
        "C3 trend-plus-styles",
    }
    c2 = next(p for p in pairs if p.name == "C2 aggregates-iv")
    assert c2.p_first == a.ym(2014, 1)
    fam = {
        "n": 9,
        "counts_x1": [0, 0, 0],
        "counts_gross": [1, 0, 0],
        "counts_x2": [0, 0, 0],
        "best": "X",
        "best_z": 0.5,
        "best_d": 0.1,
        "strong cleaner negative": 1,
        "cleaner negative": 2,
        "undecided": 6,
        "r1_pos": 3,
        "first": a.ym(1985, 1),
        "last": last,
    }
    cmp = {
        "n": 100,
        "first": a.ym(1994, 1),
        "last": last,
        "d": 0.1,
        "se": 0.2,
        "z": 0.5,
        "sr_cand": 0.6,
        "alpha_ir": 0.1,
        "alpha_t": 0.4,
        "maxdd_cand": 0.2,
    }
    p = {
        "baselines": [
            {"name": "TSMOM", "first": a.ym(1985, 1), "last": last, "sr_x1": 0.8, "maxdd": 0.2}
        ],
        "families": {"Value": fam},
        "pairs": [
            {
                "candidate": "C1 styles-iv",
                "comparator": "TSMOM",
                "family": "Combination",
                "P": {"x1": cmp, "gross": cmp, "x2": cmp},
                "R1": {"x1": cmp},
                "verdict": "fail",
                "negative": "undecided",
            }
        ],
    }
    rows = a.tries_rows(p, "2026-12-08 02:00")
    assert len(rows) == 5
    assert all(r.count("|") == 12 for r in rows)
    assert "counts as 9 tries" in rows[1]
