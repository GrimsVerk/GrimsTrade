"""bsv-bar-1 pure functions on synthetic numbers (offline; no BSV data)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
b: Any = importlib.import_module("bsvbar1")


def _sheet() -> list[list[object]]:
    names: list[object] = [
        None,
        None,
        "Trend",
        None,
        None,
        None,
        None,
        None,
        "Beting-Against-Beta (BAB)",
    ]
    hdr: list[object] = ["Year", "Month", "EQ", "FI", "COM", "FX", "MA", None, "EQ"]
    rows: list[list[object]] = [["notes"], [], names, hdr]
    rows.append([1800.0, 1.0, 1.5, "NA", "NA", 2.0, 1.0, None, -0.5])
    rows.append([1800.0, 2.0, -1.0, 0.5, "NA", 0.0, 0.2, None, ""])
    return rows


def test_parse_rows_layout_and_missing() -> None:
    months, s = b.parse_rows(_sheet())
    assert list(months) == [1800 * 12, 1800 * 12 + 1]
    assert set(s) == {("Trend", c) for c in b.BLOCKS} | {("BAB", "EQ")}
    assert s[("Trend", "EQ")].tolist() == [1.5, -1.0]
    assert math.isnan(s[("Trend", "FI")][0]) and s[("Trend", "FI")][1] == 0.5
    assert math.isnan(s[("BAB", "EQ")][1])


def test_to_decimal_detects_percent() -> None:
    pct = {("Trend", "EQ"): np.array([1.5, -2.0, 0.8, np.nan])}
    dec, scale = b.to_decimal(pct)
    assert scale == 100.0 and dec[("Trend", "EQ")][0] == pytest.approx(0.015)
    same, scale1 = b.to_decimal({("Trend", "EQ"): np.array([0.015, -0.02])})
    assert scale1 == 1.0 and same[("Trend", "EQ")][1] == -0.02


def test_drag_matches_card_and_era() -> None:
    early, late = 1900 * 12, 1990 * 12
    assert b.drag_sr("Momentum", "EQ", early) == pytest.approx(4 * 0.0020 / 0.10)
    assert b.drag_sr("Seasonal", "FI", early) == pytest.approx(0.30)
    assert b.drag_sr("Trend", "COM", late) == pytest.approx(3 * 0.0010 / 0.12)


def test_class_drag_lowers_sharpe_by_the_drag() -> None:
    rng = np.random.default_rng(1)
    x = rng.normal(0.005, 0.03, 600)
    months = np.arange(1990 * 12, 1990 * 12 + 600)  # all modern era
    d = b.class_drag("Value", "FX", x, months)
    assert b.sharpe(x) - b.sharpe(x - d) == pytest.approx(b.drag_sr("Value", "FX", 1990 * 12))


def test_ma_drag_scales_with_composite_vol() -> None:
    rng = np.random.default_rng(2)
    comps = [rng.normal(0, 0.02, 300) for _ in range(4)]
    drags = [np.full(300, 0.001) for _ in range(4)]
    ew = np.mean(np.vstack(comps), axis=0)
    out = b.ma_drag(2 * ew, comps, drags)
    assert np.allclose(out, 0.002)


def test_combine_entry_rule_and_weights() -> None:
    n = 40
    series = [np.full(n, 0.01 * (i + 1)) for i in range(4)]
    series[3][:10] = np.nan  # enters 24 returns later than the others
    drags = [np.full(n, 0.001) for _ in range(4)]
    g, d = b.combine(series, drags, "ew")
    assert np.all(np.isnan(g[:34]))  # needs MIN_SERIES (4) entered: series 4 enters at t = 34
    assert g[34] == pytest.approx(0.025) and d[34] == pytest.approx(0.001)
    rng = np.random.default_rng(3)
    vol = [rng.normal(0, s, 60) for s in (0.01, 0.02, 0.04, 0.08)]
    gi, _ = b.combine(vol, [np.zeros(60)] * 4, "iv")
    assert np.isnan(gi[23]) and np.isfinite(gi[24])


def test_compare_null_and_planted_edge() -> None:
    rng = np.random.default_rng(4)
    n = 1200
    comp = rng.normal(0.004, 0.03, n)
    months = np.arange(1900 * 12, 1900 * 12 + n)
    idx = b.stationary_indices(n, 300, b.BOOT_BLOCK, b.SEED)
    same = b.compare(comp.copy(), comp, months, idx)
    assert same["d"] == pytest.approx(0.0) and same["z"] == pytest.approx(0.0)
    better = comp + rng.normal(0.006, 0.01, n)
    c = b.compare(better, comp, months, idx)
    assert c["d"] > 0 and c["se"] >= c["se_jk"] and c["z"] > 2
    assert c["n_new"] + c["n_repl"] == n


def test_bootstrap_is_seeded_and_circular() -> None:
    a = b.stationary_indices(50, 20, 5.0, 7)
    assert np.array_equal(a, b.stationary_indices(50, 20, 5.0, 7))
    assert a.min() >= 0 and a.max() < 50


def test_verdict_and_negative_labels() -> None:
    base = {"z": 5.0, "d_new": 0.1, "d_repl": 0.1, "upper95": 0.5}
    assert b.verdict(base) == "PASS"
    assert b.verdict({**base, "d_repl": -0.1}) == "near"
    assert b.verdict({**base, "z": 1.0}) == "fail"
    assert b.negative_label({**base, "upper95": -0.01}) == "strong cleaner negative"
    assert b.negative_label({**base, "upper95": 0.2}) == "cleaner negative"


def test_tries_rows_have_eleven_cells() -> None:
    c = {
        "n": 10, "first": 1800 * 12, "last": 2016 * 12 + 11, "sr_cand": 0.3, "sr_comp": 0.5,
        "rho": 0.1, "d": -0.2, "se": 0.1, "z": -2.0, "d_new": -0.1, "d_repl": -0.3,
        "alpha_ir": 0.2, "alpha_t": 1.0, "maxdd_cand": 0.4, "upper95": -0.03,
    }  # fmt: skip
    p = {
        "baselines": [{"name": "Trend EQ", "first": 21600, "last": 24203, "n": 1,
                       "sr_x1": 0.5, "maxdd": 0.2}],
        "pairs": [{"candidate": "combo-ew", "comparator": "trend-ew", "group": "combination",
                   "x1": c, "gross": c, "x2": c, "verdict": "fail",
                   "negative": "strong cleaner negative"}],
    }  # fmt: skip
    rows = b.tries_rows(p, "2026-12-08 01:00")
    assert len(rows) == 4
    assert all(r.count("|") == 12 for r in rows)
    assert "2016-12-31" in rows[1]
