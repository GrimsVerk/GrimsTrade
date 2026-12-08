"""Offline tests of research/lib/tally3.py (pure functions on a toy panel gate)."""

from __future__ import annotations

import importlib
import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t3: Any = importlib.import_module("tally3")


def toy_gate(
    seed: int = 1,
) -> tuple[list[tuple[str, int, float, float]], dict[str, dict[int, float]]]:
    """Rows (market, period, y, c) with a dose defined on periods 0..59 (market B from 5)."""
    rng = np.random.default_rng(seed)
    dose: dict[str, dict[int, float]] = {}
    rows = []
    for c, a in (("A", 0), ("B", 5), ("C", 0)):
        dose[c] = {q: float(v) for q, v in zip(range(a, 60), np.cumsum(rng.normal(size=60 - a)),
                                               strict=True)}  # fmt: skip
        for q in range(20, 60):
            rows.append((c, q, float(rng.normal()), float(rng.normal())))
    return rows, dose


def toy_fit(rows: Sequence[Any], dose: Mapping[str, Mapping[int, float]], k: int,
            lags: int = 3) -> tuple[float, float, int]:  # fmt: skip
    keep = [r for r in rows if r[1] - k in dose[r[0]]]
    cs = sorted({r[0] for r in keep})
    x = np.zeros((len(keep), 2 + len(cs)))
    for n, r in enumerate(keep):
        x[n, 0] = dose[r[0]][r[1] - k]
        x[n, 1] = r[3]
        x[n, 2 + cs.index(r[0])] = 1.0
    y = np.array([r[2] for r in keep])
    per = np.array([r[1] + 2 for r in keep])  # DK period = dose period + a constant
    gpw = importlib.import_module("gatepower")  # at call time: conftest resets research modules
    b, t = gpw.dk_fit(x, y, per, lags, 0)
    return b, t, len(keep)


def build(flip: int = 1) -> tuple[Any, np.ndarray, list[Any], dict[str, dict[int, float]]]:
    rows, dose = toy_gate()
    cap = t3.capture(lambda: toy_fit(rows, dose, 0))
    cells = [(r[0], r[1]) for r in rows]
    p, grid = t3.panel_from_capture(cap, cells, dose, flip)
    return p, grid, rows, dose


def test_adapter_reproduces_the_gate_fit_at_every_shift() -> None:
    p, grid, rows, dose = build()
    for k in (0, 3, 9, 15):
        _, t, n = toy_fit(rows, dose, k)
        ta, na = t3.adapter_t(p, grid, k)
        assert abs(ta - t) < 1e-9
        assert na == n


def test_flip_negates_t() -> None:
    p, grid, rows, dose = build(flip=-1)
    for k in (0, 7):
        _, t, _ = toy_fit(rows, dose, k)
        assert abs(t3.adapter_t(p, grid, k)[0] + t) < 1e-9


def test_dict_corr_matches_numpy_on_one_market() -> None:
    rng = np.random.default_rng(4)
    a, b = rng.normal(size=30), rng.normal(size=30)
    r, n = t3.dict_corr({"A": dict(enumerate(a))}, {"A": {i + 0: v for i, v in enumerate(b)}})
    assert n == 30
    assert abs(r - np.corrcoef(a, b)[0, 1]) < 1e-12
    r2, n2 = t3.dict_corr({"A": {0: 1.0}}, {"B": {0: 1.0}})
    assert n2 == 0 and math.isnan(r2)


def test_all_fail_counts_joint_draws() -> None:
    a = np.array([[True, False, False, False]])
    b = np.array([[False, True, False, False]])
    assert t3.all_fail({"a": a, "b": b})[0] == 0.5


def test_r_level_reads_power() -> None:
    rates = [0.0, 0.1, 0.2, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.96]
    r = t3.r_level(rates, 0.95)
    assert 0.03 < r <= 0.04
    assert math.isinf(t3.r_level([0.0] * 10, 0.5))


# ---- tally-6: the y flip puts the gate's predicted side on the fitter's (negative) side


def effect_gate(effect: float, seed: int = 2) -> tuple[list[Any], dict[str, dict[int, float]]]:
    """toy_gate with y = effect x dose(t) + noise: a known effect of known sign."""
    rows, dose = toy_gate(seed)
    rng = np.random.default_rng(seed + 10)
    out = [(c, q, effect * dose[c][q] + 0.5 * float(rng.normal()), x) for c, q, _, x in rows]
    return out, dose


def adapter_for(name: str, rows: Sequence[Any], dose: dict[str, dict[int, float]]) -> Any:
    cap = t3.capture(lambda: toy_fit(rows, dose, 0))
    return t3.panel_from_capture(cap, [(r[0], r[1]) for r in rows], dose, t3.flip_of(name))


def test_flip_of_follows_the_stated_convention() -> None:
    assert t3.sign("W41") == 1 and t3.flip_of("W41") == -1  # predicted positive: y -> -y
    assert t3.sign("W41n") == -1 and t3.flip_of("W41n") == 1  # predicted negative: y kept
    for n in ("W50", *t3.BOND):
        assert t3.flip_of(n) == -1


def test_known_effect_on_the_predicted_side_passes_the_fitters_side() -> None:
    """A gate predicted positive with a true positive effect (and W41n, predicted negative, with
    a true negative one) must come out with b < 0 and t <= -2 in the adapter: rule (d)'s side.
    tally-3's old flip (sign instead of -sign) fails this."""
    for name, effect in (("W41", 0.3), ("W66", 0.3), ("W41n", -0.3)):
        rows, dose = effect_gate(effect)
        p, grid = adapter_for(name, rows, dose)
        b, t = g5_dk(p, grid)
        assert b < 0 and t <= -2.0, (name, b, t)
        _, t_own, _ = toy_fit(rows, dose, 0)
        assert t_own * t3.sign(name) >= 2.0  # the gate's own fit sees it on its predicted side
        old = t3.panel_from_capture(t3.capture(lambda r=rows, d=dose: toy_fit(r, d, 0)),
                                    [(r[0], r[1]) for r in rows], dose, t3.sign(name))  # fmt: skip
        assert g5_dk(*old)[1] >= 2.0  # the old convention put it on the wrong side


def test_planted_positive_effect_raises_power_on_the_predicted_side() -> None:
    """No true effect; panel-power-1's plant (negative beta on the adapter's y) is a positive
    effect on a predicted-positive gate's own outcome: the share of planted draws with the
    gate's own t >= 2 rises with r, and equals the share of adapter draws with t <= -2."""
    pp = importlib.import_module("panelpower1")

    g5m = importlib.import_module("gatenull5")
    rows, dose = effect_gate(0.0)
    p, grid = adapter_for("W41", rows, dose)
    rng = np.random.default_rng(7)
    x = g5m.row_values(p, grid[:, :, None], 0)
    sd_w = pp.resid_sd(p, x)
    sy = float(np.std(p.y))
    shares = []
    for r in (0.0, 0.05, 0.2):
        beta = pp.beta_for(r, sy, sd_w)  # negative by default (the fitter's side)
        noise = rng.normal(size=(len(p.y), 200)) * 0.5
        y_ad = p.y[:, None] + noise + beta * x  # adapter outcome, planted
        _, t_ad = g5m.dk_t(p, 0, np.repeat(x, 200, axis=1), y_ad)
        _, t_own = g5m.dk_t(p, 0, np.repeat(x, 200, axis=1), -y_ad)  # the gate's own outcome
        assert np.allclose(t_own, -t_ad)
        shares.append(float(np.mean(t_own >= 2.0)))
        assert shares[-1] == float(np.mean(t_ad <= -2.0))
    assert shares[0] < shares[1] < shares[2]
    assert shares[2] > 0.9


def g5_dk(p: Any, grid: np.ndarray) -> tuple[float, float]:
    g5m = importlib.import_module("gatenull5")
    x = g5m.row_values(p, grid[:, :, None], 0)
    b, t = g5m.dk_t(p, 0, x)
    return float(b[0]), float(t[0])
