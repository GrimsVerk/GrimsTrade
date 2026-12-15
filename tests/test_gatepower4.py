"""Offline tests of gate-power-4's two-way row adapter (research/lib/gatepower4.py)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

g5: Any = importlib.import_module("gatenull5")
gpw: Any = importlib.import_module("gatepower")
g4: Any = importlib.import_module("gatepower4")


def test_basis_drops_dependent_columns() -> None:
    rng = np.random.default_rng(1)
    a = rng.standard_normal((30, 3))
    z = np.column_stack([a, a[:, 0] + a[:, 1], np.zeros(30)])
    q = g4.basis(z)
    assert q.shape[1] == 3
    assert np.allclose(q.T @ q, np.eye(3))
    assert np.allclose(q @ (q.T @ a), a)


def test_dummies_drop_first() -> None:
    m = g4.dummies(np.array([5, 3, 5, 7]), True)
    assert m.shape == (4, 2)
    assert m.tolist() == [[1, 0], [0, 0], [1, 0], [0, 1]]


def test_rescale_by_market() -> None:
    x = np.array([[1.0], [3.0], [10.0], [30.0], [50.0]])
    out = g4.rescale_by_market(x, np.array([0, 0, 1, 1, 1]))
    assert np.isclose(np.std(out[:2, 0], ddof=1), 1.0)
    assert np.isclose(np.std(out[2:, 0], ddof=1), 1.0)


def _gate_fit(m: np.ndarray, p: np.ndarray, y: np.ndarray, d: np.ndarray, c: np.ndarray) -> float:
    """A two-way gate's own fit: exact two-way residuals (market and period dummies), DK by
    period, 2 lags (policyratexc1.fit's statistic)."""
    q = g4.basis(np.column_stack([g4.dummies(m, False), g4.dummies(p, True)]))
    z = np.column_stack([y, d, c])
    z = z - q @ (q.T @ z)
    return float(gpw.dk_fit(z[:, 1:], z[:, 0], p, 2, 0)[1])


def _synthetic(sep: bool = False) -> tuple[Any, list[Any]]:
    rng = np.random.default_rng(7)
    mk = ["A", "B", "C"]
    dose = {c: {t: float(rng.standard_normal()) for t in range(0, 80)} for c in mk}
    rows = []
    for i, c in enumerate(mk):
        for p in range(40, 80):
            if (p + i) % 11 == 0:
                continue  # unbalanced
            dt = p - 1 + (5 if sep and c == "B" and p >= 60 else 0)
            rows.append(
                (c, p, float(rng.standard_normal() + 0.1 * i), dt, float(rng.standard_normal()))
            )

    def call(k: int, idx: int) -> Any:
        rr = [
            r
            for r in rows
            if r[3] in dose[r[0]] and (r[3] - k) in dose[r[0]] and not (k and r[1] % 7 == 0)
        ]
        m = np.array([r[0] for r in rr])
        p = np.array([r[1] for r in rr], dtype=np.int64)
        y = np.array([r[2] for r in rr])
        d = np.array([dose[r[0]][r[3] - k] for r in rr])
        c = np.array([[r[4]] for r in rr])
        dt = np.array([r[3] for r in rr], dtype=np.int64)
        return g4.RowCall(m, p, y, d, c, (("c",), "both", 2, False), _gate_fit(m, p, y, d, c),
                          idx, dt if sep else None)  # fmt: skip

    true = call(0, 0)
    return true, [true, *[call(k, i + 1) for i, k in enumerate(range(5, 30))]]


def test_build_two_way_reproduces_gate_and_calendars() -> None:
    true, calls = _synthetic()
    b = g4.build_two_way("X", true, calls, -1)
    assert abs(b.t_adapter - true.t) < 1e-9
    assert len(b.shifts) == 25
    assert b.placebo_check < 1e-9
    # every calendar t through the adapter equals the gate's own fit on that calendar's rows
    for c, k in zip(calls[1:], range(5, 30), strict=True):
        xk = g5.row_values(b.panel, b.grid[:, :, None], k)
        assert abs(float(g5.dk_t(b.panel, k, xk)[1][0]) - c.t) < 1e-9


def test_build_two_way_with_separate_dose_period() -> None:
    true, calls = _synthetic(sep=True)
    b = g4.build_two_way("X", true, calls, +1)
    assert abs(b.t_adapter - true.t) < 1e-9
    assert len(b.shifts) == 25
    assert b.panel.dt is not None


def test_stats_b_all_matches_dk_t() -> None:
    pp: Any = importlib.import_module("panelpower1")

    true, calls = _synthetic()
    b = g4.build_two_way("X", true, calls, -1)
    g4._patch_pp()
    rng = np.random.default_rng(3)
    dz = np.where(b.panel.mask[:, :, None], rng.standard_normal((*b.grid.shape, 4)), np.nan)
    betas = np.vstack([np.zeros(4), np.full(4, -0.5)])
    z = g4.stats_b_all(_Design(b), dz, betas, chunk=3)
    w = pp.planted_rows(b.panel, dz, 0)
    x = g5.row_values(b.panel, dz, 0)
    t1 = g5.dk_t(b.panel, 0, x, b.panel.y[g5.sub(b.panel, 0).keep][:, None] - 0.5 * w)[1]
    assert np.allclose(z["t"][1], t1)
    assert z["rS"].shape == (2, 4)


class _Design:
    def __init__(self, b: object) -> None:
        self.p = b.panel  # type: ignore[attr-defined]
        self.shifts = b.shifts  # type: ignore[attr-defined]


def test_rescaled_planted_dose_matches_entered_dose() -> None:
    rng = np.random.default_rng(5)
    q, m = 30, 2
    grid = rng.standard_normal((q, m)) * np.array([10.0, 0.5])
    mk = np.repeat([0, 1], 20)
    d = np.concatenate([np.arange(5, 25), np.arange(8, 28)])
    p = g4.TwoWayPanel(markets=["0", "1"], mk=mk, d=d, y=rng.standard_normal(40),
                       ctrl=np.zeros((40, 0)), lags=1, q0=0, mask=np.ones((q, m), bool),
                       period_fe=False, rescale=True)  # fmt: skip
    dz = grid[:, :, None]
    assert np.allclose(g4.planted_rows_dt(p, dz, 0), g5.row_values(p, dz, 0))


def _grid(seed: int, t: int, m: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((t, m)).cumsum(axis=0)
    x[rng.random((t, m)) < 0.2] = np.nan  # unbalanced
    return x


def test_syn_crit_equals_design_power() -> None:
    """The exact-projection null critical value is design_power's, draw for draw."""
    pc = importlib.import_module("powercalib1")
    for effects, lags in (("two-way", 2), ("market", 1)):
        x = _grid(7, 24, 5)
        ref = pc.design_power(x, 1, lags, effects, irs=(0.0,), draws=50, null_draws=2000)
        got, n = g4.syn_crit(x, 1, lags, effects, 2000)
        assert n == 2000
        assert abs(got - ref["null_crit"]) < 1e-6


def test_r1_figures_lower_and_floor() -> None:
    rng = np.random.default_rng(3)
    r = len(importlib.import_module("powerscale1").R_GRID)
    tp = rng.standard_normal((r, 4000)) + np.arange(r)[:, None] * 0.8
    sh = rng.standard_normal((r, 4000)) * 0.1 + np.arange(r)[:, None] * 0.05
    f = g4.r1_figures(tp, sh, 25.0, 9.0)
    assert f["c_r1"] == 9.0  # the synthetic value is the floor when it is larger
    assert all(v == 0.0 for v in f["rates_c"][:3])
    for rule in ("a", "b", "c"):
        for k, v in f[rule + "_low"].items():
            got = [x for x in (f[rule][k], f[rule + "_dir"][k]) if np.isfinite(x)]
            assert v == min(got)
    g = g4.r1_figures(tp, None, 25.0, float("nan"))
    assert g["c_r1"] == g["c_own"] and g["a_low"] == g["a"]


def test_kept_prev_has_w96_back() -> None:
    """Custody's 84 kept rows plus W96's open-copy row (held-rows-rebuild-3, #589): 85."""
    rows = g4.kept_prev()
    ids = [g["gid"] for g in rows]
    assert len(rows) == 85 and len(set(ids)) == 85
    assert ids.count("W96") == 1
    assert not set(ids) & {"W19", "W31", "W37", "weather-2", "seasonal-20y"}


def test_replace_section() -> None:
    base = "# t\n\n## a\nx\n"
    new = "\n## gate-power-4 (d): s\ny\n"
    once = g4.replace_section(base, new)
    assert once == base + new
    assert g4.replace_section(once, new.replace("y", "z")) == base + new.replace("y", "z")
