"""Offline tests of research/lib/tallycaladapt.py and tallycaladapt_report.py (W115's scale
against the hook, the base-panel path with the identity hook, the rank rules, the change rule,
the IR fail curves with one gate left out)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
tc: Any = importlib.import_module("tallycaladapt")
tcr: Any = importlib.import_module("tallycaladapt_report")
tr: Any = importlib.import_module("tallyr114")
t3: Any = importlib.import_module("tally3")
t4: Any = importlib.import_module("tally4")
g5: Any = importlib.import_module("gatenull5")
pp: Any = importlib.import_module("panelpower1")
pdk: Any = importlib.import_module("paneldksize1")
ls: Any = importlib.import_module("lendstd1")


def _toy(rng: np.random.Generator) -> tuple[Any, np.ndarray, Any]:
    """Two-country quarterly panel in W115's layout: dose, per-country c12 / rv, intercepts."""
    spans = {0: (0, 70), 1: (30, 70)}
    dose = {c: {q: float(rng.standard_normal() * (1 + c) + 3 * c) for q in range(a - 20, b)}
            for c, (a, b) in spans.items()}  # fmt: skip
    cs, sl, ys, c12, rv = [], [], [], [], []
    for c, (a, b) in spans.items():
        for q in range(a, b):
            cs.append(c)
            sl.append(q)
            ys.append(float(rng.standard_normal() - 0.2 * dose[c][q]))
            c12.append(float(rng.standard_normal()))
            rv.append(float(rng.standard_normal()))
    rw = ls.Rows(np.array(cs), np.array(sl), [None] * len(cs),
                 np.array([dose[c][q] for c, q in zip(cs, sl, strict=True)]), np.array(ys),
                 np.array(c12), np.array(rv), [])  # fmt: skip
    names = {0: "AAA", 1: "BBB"}
    x0 = ls.scale(rw, rw.x)
    sd = t3_scaled(dose, rw, names)
    cap, cells = _capture(rw, sd, names)
    assert np.allclose(cap.x[:, 0], x0, atol=1e-12)
    p, grid = t3.panel_from_capture(cap, cells, sd, 1)
    return p, grid, (rw, dose, names)


def t3_scaled(dose: Any, rw: Any, names: Any) -> dict[str, dict[int, float]]:
    out = {}
    for c, s in dose.items():
        sd = float(np.nanstd(rw.x[rw.country == c], ddof=1))
        out[names[c]] = {int(q): v / sd for q, v in s.items()}
    return out


def _capture(rw: Any, sd: Any, names: Any) -> tuple[Any, list[tuple[str, int]]]:
    xd = np.array([sd[names[int(c)]][int(q)] for c, q in zip(rw.country, rw.slot, strict=True)])
    ctrl, dums = [], []
    for c in np.unique(rw.country):
        dm = (rw.country == c).astype(float)
        ctrl += [dm * rw.c12, dm * rw.rv]
        dums.append(dm)
    x = np.column_stack([xd, *ctrl, *dums])
    cells = [(names[int(c)], int(q)) for c, q in zip(rw.country, rw.slot, strict=True)]
    return t3.Captured(x, rw.y, np.asarray(rw.slot), 2), cells


def test_hook_equals_w115_scale_on_calendars() -> None:
    """The hook (z within country on the calendar's rows) gives lendstd1.calendars' t, which
    divides by the country SD only: the country intercepts absorb the mean."""
    p, grid, (rw, dose, _) = _toy(np.random.default_rng(11))
    shifts = (8, 9, 15)
    d = pp.Design("toy", p, grid, False, shifts, [1, 2, 3], Path("-"), [1, 2, 4], None)
    r = tr.Rescaled(d, p, shifts, True, p.mk[g5.sub(p, 0).keep])
    own = ls.calendars(rw, dose, shifts)
    g = grid[:, :, None]
    for i, s in enumerate(shifts):
        t = g5.dk_t(p, s, r.xs(g, s))[1][0]
        assert abs(t - own[i]) < 1e-10
        assert len(g5.sub(p, s).keep) == int(np.isfinite(ls.shifted_dose(rw, dose, s)).sum())
    t0 = g5.dk_t(p, 0, r.x0(g))[1][0]
    assert abs(t0 - ls.fit(rw, ls.scale(rw, rw.x))[1]) < 1e-10


def test_base_panel_identity_hook_equals_batch_stats() -> None:
    """W115's path (calendars on the base panel) with the identity hook is batch_stats."""
    p, grid, _ = _toy(np.random.default_rng(12))
    d = pp.Design("toy", p, grid, False, (8, 10), [1, 2, 3], Path("-"), [1, 2, 4], None)
    dz = pdk.shared_phase(np.random.default_rng(5), grid, p.mask, 4, demeaned=False)
    w0 = pp.row0(d, dz)
    sw = pp.resid_sd(p, w0)
    sy = pp.sd_y(d)
    betas = np.vstack([pp.beta_for(x, sy, sw) for x in (0.0, 0.05, 0.4)])
    a = pp.batch_stats(d, dz, betas, np.random.default_rng(7), np.random.default_rng(8), 30)
    b = tr.batch_stats(tr.Rescaled(d, p, (8, 10), False, p.mk[g5.sub(p, 0).keep]), dz, betas,
                       np.random.default_rng(7), np.random.default_rng(8), 30)  # fmt: skip
    for k in a:
        np.testing.assert_allclose(a[k], b[k], rtol=0, atol=1e-12, equal_nan=True)


def test_rank_rules() -> None:
    ts = [-3.0, -1.0, -2.0, 0.5, float("nan")]
    assert tc.rank_pred_side(ts, -2.0, -1) == 2  # only -3 is strictly more negative
    assert tc.rank_pred_side(ts, -2.0, 1) == 3  # -1 and 0.5 are larger
    assert tc.rank_low(ts, -2.0) == 3  # -3 and the tie -2 count against
    assert tc.rank_low([-1.0, 0.0], -2.0) == 1


def test_change_rule() -> None:
    assert tc.rel_change(0.5, 0.5) == 0.0
    assert math.isnan(tc.rel_change(1.0, 0.0))
    assert abs(tc.rel_change(0.55, 0.5) - 0.1) < 1e-12
    assert not tc.moves(0.0047, 0.0047, 2)
    assert tc.moves(0.0058, 0.0047, 2)  # +23%
    assert tc.moves(0.2234, 0.2244, 3)  # quoted rounding 0.224 -> 0.223
    assert not tc.moves(0.2241, 0.2244, 3)


def test_ir_q_drop() -> None:
    rng = np.random.default_rng(3)
    mix = {n: rng.random((5, 40)) for n in (*t4.FIVE, "W38", "R117")}
    q = tcr.ir_q(mix)
    assert np.allclose(q["W38"], 1 - mix["W38"].mean(axis=1))
    qd = tcr.ir_q(mix, "R117")
    assert np.all(qd["R117"] == 1.0)
    assert np.allclose(qd["F5"], q["F5"])
    q5 = tcr.ir_q(mix, t4.FIVE[0])
    assert np.allclose(q5["F5"], t4.fail_joint([mix[n] for n in t4.FIVE[1:]]).mean(axis=1))


def test_p8_pairs() -> None:
    keys = ("R111~W53", "R111~W38", "W121~W56", "R114~W50", "W115~W55", "R111~W53")
    ce: list[tuple[str, dict[str, Any]]] = [(k, {}) for k in keys]
    out = tcr.p8_pairs(ce, ["R111", "W121", "R114"], [("W121", "W56")])
    assert out == [("R111", "W53"), ("R114", "W50")]
