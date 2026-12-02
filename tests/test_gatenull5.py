"""Offline tests for research/lib/gatenull5.py (lane gate-null-5)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
g5: Any = importlib.import_module("gatenull5")
hc: Any = importlib.import_module("hhcredit1")


def _toy(seed: int = 3) -> tuple[Any, list[Any], dict[str, dict[int, float]]]:
    """A small synthetic panel in hhcredit1's shapes: 4 markets, staggered dose starts."""
    rng = np.random.default_rng(seed)
    starts = {"AA": 100, "BB": 104, "CC": 112, "DD": 100}
    x = {
        c: {
            d: float(v)
            for d, v in zip(range(s, 200), rng.standard_normal(200 - s).cumsum() * 0.3, strict=True)
        }
        for c, s in starts.items()
    }
    dose = hc.demean(x)
    rows = []
    for c in sorted(dose):
        for d in sorted(dose[c]):
            if 120 <= d <= 190:
                rows.append(
                    (
                        c,
                        d,
                        float(rng.standard_normal()),
                        float(rng.standard_normal()),
                        float(rng.standard_normal()),
                    )
                )
    return g5.panel_from_rows(rows, dose), rows, dose


def test_dk_t_matches_hhcredit1_fit_with_shifts() -> None:
    p, rows, dose = _toy()
    grid = g5.to_grid(p, dose)[:, :, None]
    spec = hc.Spec()
    for k in (0, 13, 21):
        b, t, n = hc.fit(rows, dose, spec, k)
        bv, tv = g5.dk_t(p, k, g5.row_values(p, grid, k))
        assert len(g5.sub(p, k).keep) == n
        assert abs(bv[0] - b) < 1e-10
        assert abs(tv[0] - t) < 1e-8


def test_dk_t_columns_and_planted_y() -> None:
    p, rows, dose = _toy(4)
    rng = np.random.default_rng(0)
    n = len(p.d)
    x = rng.standard_normal((n, 3))
    y = rng.standard_normal((n, 3))
    b, t = g5.dk_t(p, 0, x, y)
    for j in range(3):
        rr = [(r[0], r[1], y[i, j] / 100.0, r[3], r[4]) for i, r in enumerate(rows)]
        dd: dict[str, dict[int, float]] = {c: {} for c in dose}
        for i, r in enumerate(rows):
            dd[r[0]][r[1]] = x[i, j]
        bj, tj, _ = hc.fit(rr, dd, hc.Spec())
        assert abs(b[j] - bj) < 1e-9
        assert abs(t[j] - tj) < 1e-8


def test_demean_masked_equals_hhcredit1_demean() -> None:
    p, _, dose = _toy(5)
    rng = np.random.default_rng(1)
    raw = rng.standard_normal(p.mask.shape)
    x = {
        c: {p.q0 + q: float(raw[q, j]) for q in np.flatnonzero(p.mask[:, j])}
        for j, c in enumerate(p.markets)
    }
    ref = g5.to_grid(p, hc.demean(x))
    got = g5.demean_masked(raw[:, :, None], p.mask)[:, :, 0]
    assert np.allclose(np.nan_to_num(ref), np.nan_to_num(got))
    assert np.array_equal(np.isnan(ref), np.isnan(got))


def test_ar2_coefs_period_and_unit_variance() -> None:
    a1, a2 = g5.ar2_coefs(40.0, 0.97)
    assert abs(g5.ar2_period(a1, a2) - 40.0) < 1e-9
    assert math.isnan(g5.ar2_period(0.5, 0.2))  # real roots
    x = g5.ar2_paths(np.random.default_rng(2), 4000, (20,), a1, a2)
    assert abs(x.std() - 1.0) < 0.1


def test_fit_ar2_recovers_coefficients() -> None:
    a1, a2 = g5.ar2_coefs(32.0, 0.9)
    x = g5.ar2_paths(np.random.default_rng(3), 3000, (3,), a1, a2)
    mask = np.ones((3000, 3), dtype=bool)
    b1, b2 = g5.fit_ar2(x, mask)
    assert abs(b1 - a1) < 0.03 and abs(b2 - a2) < 0.03
    c1, c2 = g5.fit_ar2_batch(np.stack([x, x], axis=2), mask)
    assert np.allclose(c1, b1) and np.allclose(c2, b2)


def test_circular_rows_match_circular_dose() -> None:
    p, rows, dose = _toy(6)
    grid = g5.to_grid(p, dose)[:, :, None]
    lengths = [ln for _, ln in g5.market_spans(p)]
    off = g5.circular_offsets(np.random.default_rng(7), lengths, 1, 2)
    assert (off >= g5.CIRC_MIN).all()
    assert all((off[j] <= ln - g5.CIRC_MIN).all() for j, ln in enumerate(lengths))
    got = g5.circular_rows(p, grid, off)
    for j in range(2):
        cd = g5.circular_dose(dose, {c: int(off[m, 0, j]) for m, c in enumerate(p.markets)})
        ref = np.array([cd[r[0]][r[1]] for r in rows])
        assert np.allclose(got[:, 0, j], ref)
        # a rotation keeps each market's values
        for c in dose:
            assert sorted(cd[c].values()) == sorted(dose[c].values())


def test_rules_and_rank() -> None:
    t0 = np.array([-2.5, -2.5, -1.5, 2.5])
    ts = np.array([[0.0] * 39 + [-3.0], [-3.0, -2.9] + [0.0] * 38, [0.0] * 40, [0.0] * 40])
    tu = np.zeros((4, 40))
    tb = np.zeros((4, 21))
    ok = np.array([True, True, True, False])
    r = g5.rules(t0, ts, tu, tu, tb, ok, -1)
    assert r["both"].tolist() == [True, False, False, False]  # rank 2 passes, rank 3 fails
    assert r["B"].tolist() == [True, True, False, False]  # B ignores the shifted family
    rp = g5.rules(t0, ts, tu, tu, tb, ok, 1)
    assert rp["both"].tolist() == [False, False, False, True]
    assert rp["B"].tolist() == [False, False, False, True]  # fallback to the status quo
    # centring: t0 - median must be <= -2
    ts2 = np.full((1, 40), -1.0)
    ts2[0, :2] = 0.0
    a = g5.rules(
        np.array([-2.5]),
        ts2,
        np.zeros((1, 40)),
        np.zeros((1, 40)),
        np.zeros((1, 21)),
        np.array([False]),
        -1,
    )
    assert a["both"].tolist() == [True] and a["A"].tolist() == [False]
