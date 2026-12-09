"""held-rows-rebuild-1: monthly RTDS vintage loader, known-family adapter, cache paths (offline)."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

hr = importlib.import_module("heldrebuild1")
snaps = importlib.import_module("snaps")
mi = importlib.import_module("wide27").mi


def test_monthly_vint_dates_mid_month_and_ends_before_next() -> None:
    v = hr.monthly_vint(
        {
            mi(1962, 11): {mi(1962, 9): 1.0, mi(1962, 10): 2.0},
            mi(1962, 12): {mi(1962, 10): 2.5, mi(1962, 11): 3.0},
        }
    )
    assert v.first_day() == date(1962, 11, 15)
    assert v.asof(date(1962, 11, 14)) == {}
    assert v.asof(date(1962, 12, 14)) == {mi(1962, 9): 1.0, mi(1962, 10): 2.0}
    assert v.asof(date(1962, 12, 15)) == {mi(1962, 10): 2.5, mi(1962, 11): 3.0}
    assert v.asof(date(2030, 1, 1)) == {mi(1962, 10): 2.5, mi(1962, 11): 3.0}


def test_monthly_vint_skips_empty_vintages() -> None:
    v = hr.monthly_vint({mi(1962, 11): {}, mi(1962, 12): {mi(1962, 11): 3.0}})
    assert v.first_day() == date(1962, 12, 15)


def test_build_kf_recovers_given_shifts_on_sparse_rows() -> None:
    gp2 = importlib.import_module("gatepower2")
    dk_fit = importlib.import_module("gatepower").dk_fit

    rng = np.random.default_rng(1)
    dose = {m: float(math.sin(m / 7.0) + 0.1 * rng.normal()) for m in range(100, 400)}
    rows = [m for m in range(200, 400) if (m // 15) % 2 == 0]  # sparse spells
    y = rng.normal(size=len(rows))
    c = rng.normal(size=len(rows))

    def xk(k: int) -> np.ndarray:
        return np.column_stack([[dose[m - k] for m in rows], np.ones(len(rows)), c])

    true = gp2.Call(
        xk(0), y, np.array(rows), 3, 0, float(dk_fit(xk(0), y, np.array(rows), 3, 0)[1]), "t", 0
    )
    plac = [(k, float(dk_fit(xk(k), y, np.array(rows), 3, 0)[1])) for k in (25, 27, 29)]
    plac.append((31, 99.0))  # a placebo t the adapter cannot match: dropped
    b = hr.build_kf("X-rb-kf", true, dose, plac, -1)
    assert b.shifts == (25, 27, 29)
    assert abs(b.t_adapter - true.t) < 1e-9
    assert b.grid.shape == (300, 1)


def test_rebuilt_caches_are_not_p8_origin() -> None:
    for p in (
        "held-rows-rebuild-1/designs/W82-rb.pkl",
        "held-rows-rebuild-1/draws-b/W90-rb-000.npz",
        "held-rows-rebuild-1/draws-d/W83-rb-039.npz",
    ):
        assert snaps.p8_origin(p) is None
    assert snaps.p8_origin("gate-power-2/draws-b-v2/W82-000.npz") == "W82"
