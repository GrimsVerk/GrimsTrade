"""Offline tests of research/lib/tallyr114.py and tallyr114_report.py (the extended fitter
reduces to panelpower1.batch_stats, per-calendar z within country, the planted-term rule, the
calendar refit against the gate-style design, group merging)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
tr: Any = importlib.import_module("tallyr114")
rr: Any = importlib.import_module("tallyr114_report")
t3: Any = importlib.import_module("tally3")
g5: Any = importlib.import_module("gatenull5")
pp: Any = importlib.import_module("panelpower1")
pdk: Any = importlib.import_module("paneldksize1")
s1: Any = importlib.import_module("sentimenteu1")
gp: Any = importlib.import_module("gatepower")


def _toy(rng: np.random.Generator) -> tuple[Any, np.ndarray, dict[str, dict[int, float]]]:
    """Unbalanced 3-market monthly panel, one control, dose defined on a longer span."""
    cells, ys, cs = [], [], []
    spans = {"AAA": (0, 60), "BBB": (5, 50), "CCC": (12, 60)}
    dose = {c: {m: float(rng.standard_normal()) for m in range(a - 10, b)}
            for c, (a, b) in spans.items()}  # fmt: skip
    for c, (a, b) in spans.items():
        for m in range(a, b):
            if rng.random() < 0.1:
                continue
            cells.append((c, m))
            ys.append(rng.standard_normal() - 0.3 * dose[c][m])
            cs.append(rng.standard_normal())
    mk = sorted(spans)
    dums = np.column_stack([[1.0 if c == k else 0.0 for c, _ in cells] for k in mk])
    dz = np.array([dose[c][m] for c, m in cells])
    x = np.column_stack([dz, np.array(cs), dums])
    cap = t3.Captured(x, np.array(ys), np.array([m for _, m in cells]), 3)
    p, grid = t3.panel_from_capture(cap, cells, dose, 1)
    return p, grid, dose


def _design(p: Any, grid: np.ndarray, shifts: tuple[int, ...]) -> Any:
    return pp.Design("toy", p, grid, False, shifts, [1, 2, 3], Path("-"), [1, 2, 4], None)


def test_identity_hook_equals_batch_stats() -> None:
    p, grid, _ = _toy(np.random.default_rng(3))
    d = _design(p, grid, (2, 3, 5))
    dz = pdk.shared_phase(np.random.default_rng(5), grid, p.mask, 6, demeaned=False)
    w0 = pp.row0(d, dz)
    sw = pp.resid_sd(p, w0)
    sy = pp.sd_y(d)
    betas = np.vstack([pp.beta_for(r, sy, sw) for r in (0.0, 0.05, 0.3)])
    a = pp.batch_stats(d, dz, betas, np.random.default_rng(7), np.random.default_rng(8), 50,
                       need_all=False)  # fmt: skip
    b = tr.batch_stats(tr.base_as_rescaled(d), dz, betas, np.random.default_rng(7),
                       np.random.default_rng(8), 50)  # fmt: skip
    assert set(a) == set(b)
    for k in a:
        np.testing.assert_allclose(a[k], b[k], rtol=0, atol=1e-12, equal_nan=True)


def test_zscore_cols_matches_zscore_within() -> None:
    rng = np.random.default_rng(1)
    grp = np.array([0, 0, 1, 1, 1, 2, 0, 1])
    x = rng.standard_normal((8, 3))
    out = tr.zscore_cols(x, grp)
    names = [f"c{g}" for g in grp]
    for j in range(3):
        np.testing.assert_allclose(out[:, j], s1.zscore_within(x[:, j], names), atol=1e-14)
    # a group of one row gets 0, as zscore_within
    one = tr.zscore_cols(np.array([[1.0], [2.0], [5.0]]), np.array([0, 0, 1]))
    assert one[2, 0] == 0.0


def test_planted_zero_off_grid_or_masked() -> None:
    p, grid, _ = _toy(np.random.default_rng(2))
    dz = np.where(p.mask, grid, np.nan)[:, :, None]
    u = g5.Panel(markets=p.markets, mk=np.array([0, 0, 1]), d=np.array([p.q0, p.q0 + 10**4,
                 p.q0 + 3]), y=np.zeros(3), ctrl=np.zeros((3, 0)), lags=1, q0=p.q0,
                 mask=p.mask)  # fmt: skip
    dz[3, 1, 0] = np.nan
    out = tr.plant_at(u, dz, np.arange(3))
    assert out[0, 0] == dz[0, 0, 0] or np.isnan(dz[0, 0, 0]) and out[0, 0] == 0.0
    assert out[1, 0] == 0.0  # off the grid
    assert out[2, 0] == 0.0  # masked


def test_calendar_refit_equals_gate_style_design() -> None:
    """A calendar on its own rows: dose(m - s) z-scored within country on those rows, controls
    z-scored on those rows, dummies; the hook equals sentimenteu1-style design + dk_fit."""
    rng = np.random.default_rng(4)
    p, grid, dose = _toy(rng)
    d = _design(p, grid, (4,))
    s = 4
    rows = []
    for c in sorted(dose):
        for m in range(0, 60):
            if (m - s) in dose[c] and rng.random() > 0.15:
                rows.append((c, m, float(rng.standard_normal()), dose[c][m - s],
                             {"a": float(rng.standard_normal())}))  # fmt: skip
    x, y, per = s1.design(rows, ("a",))
    t_gate = gp.dk_fit(x, y, per, 3, 0)[1]
    mi = {c: j for j, c in enumerate(p.markets)}
    u = g5.Panel(markets=p.markets, mk=np.array([mi[r[0]] for r in rows]),
                 d=np.array([r[1] for r in rows]), y=y, ctrl=np.zeros((len(rows), 0)), lags=3,
                 q0=p.q0, mask=p.mask)  # fmt: skip
    q, _ = np.linalg.qr(x[:, 1:])
    p0 = per - per.min()
    u.sub[s] = g5.Sub(keep=np.arange(len(rows)), q=q, p0=p0, np_=int(p0.max()) + 1)
    r = tr.Rescaled(d, u, (s,), True, p.mk[g5.sub(p, 0).keep])
    # the grid is the raw dose here; z within country is invariant to the grid's affine scale
    t_hook = g5.dk_t(u, s, r.xs(grid[:, :, None], s))[1][0]
    assert abs(t_hook - t_gate) < 1e-10


def test_merged_groups() -> None:
    old = (("R111", "R117"),)
    assert rr.merged_groups(old, "R114", ["R111", "R117"]) == (("R111", "R117", "R114"),)
    assert rr.merged_groups(old, "R114", []) == (("R111", "R117"), ("R114",))
    assert rr.merged_groups(old, "R114", ["W121"]) == (("R111", "R117"), ("W121", "R114"))
    ce = {"R114~R111": {"how": "bound"}, "R114~W41": {"how": "independent"}}
    assert rr.bound_partners(ce) == ["R111"]
