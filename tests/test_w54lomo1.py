"""Offline tests for research/lib/w54lomo1.py (lane w54-lomo-1)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
wl: Any = importlib.import_module("w54lomo1")
hc: Any = importlib.import_module("hhcredit1")


def _panel(seed: int = 3) -> tuple[dict[str, dict[int, float]], list[Any]]:
    rng = np.random.default_rng(seed)
    dose = {c: {d: float(rng.normal()) for d in range(0, 120)} for c in ("A", "B", "C")}
    rows = []
    for c in dose:
        for d in range(40, 120):
            y = 0.01 * dose[c][d - 30] + 0.02 * float(rng.normal())
            rows.append((c, d, y, 0.03 * float(rng.normal()), 0.05 * float(rng.normal())))
    return dose, rows


def test_fwl_parts_sum_to_the_gate_slope() -> None:
    dose, rows = _panel()
    spec = hc.Spec(d0=0, d1=200)
    for k in (13, 30):
        b, parts = wl.fwl_parts(rows, dose, k, lambda r: r[0])
        assert math.isclose(sum(parts.values()), b, rel_tol=1e-9, abs_tol=1e-12)
        b_fit, _, _ = hc.fit(rows, dose, spec, k)
        assert math.isclose(b, b_fit, rel_tol=1e-8, abs_tol=1e-10)
        _, by_dec = wl.fwl_parts(rows, dose, k, lambda r: str(r[1] // 40))
        assert math.isclose(sum(by_dec.values()), b, rel_tol=1e-9, abs_tol=1e-12)


def test_band_mean_rank_lowest_and_neutral() -> None:
    shifts = list(range(13, 53))
    band = range(24, 38)
    ts = [0.0] * 40
    for j, k in enumerate(shifts):
        ts[j] = -10.0 + 0.01 * j if k in band else float(j)
    assert wl.band_mean_rank(ts, shifts, band) == 7.5
    ts_eq = [1.0] * 40
    assert wl.band_mean_rank(ts_eq, shifts, band) == 20.5
    ts_nan = list(ts)
    ts_nan[0] = math.nan
    assert wl.band_mean_rank(ts_nan, shifts, band) == 7.5


def test_half_way_rule_both_directions() -> None:
    assert wl.half_way(-3.0, -1.0, -2.0)
    assert not wl.half_way(-3.0, -1.0, -2.1)
    assert wl.half_way(7.5, 20.5, 14.0)
    assert not wl.half_way(7.5, 20.5, 13.9)
    assert not wl.half_way(1.0, 1.0, 1.0)


def test_decade_bins_cover_the_rows() -> None:
    assert wl.decade(hc.qi(1978, 1)) == "1978-1989"
    assert wl.decade(hc.qi(1999, 4)) == "1990-1999"
    assert wl.decade(hc.qi(2010, 1)) == "2010-2024"
    assert wl.decade(hc.qi(2024, 3)) == "2010-2024"
