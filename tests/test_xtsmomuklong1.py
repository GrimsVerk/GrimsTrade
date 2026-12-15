"""xtsmom-uk-long-1 (step 1): dose construction on synthetic series only (offline)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import xtsmomuklong1 as x  # type: ignore[import-not-found]  # noqa: E402
from insure1709 import ym  # type: ignore[import-not-found]  # noqa: E402


def test_consol_return_is_a_perpetuity_with_coupon_accrual() -> None:
    y = {0: 4.0, 1: 5.0}
    c = {0: 0.0}
    r = x.consol_returns(y, c)[1]
    # price c/y: 4/5 - 1 capital, plus a month of coupon at the old yield
    assert math.isclose(r, math.log(4.0 / 5.0 + 4.0 / 1200))


def test_z12_uses_only_months_up_to_m() -> None:
    rng = np.random.default_rng(0)
    r = {m: float(v) for m, v in enumerate(rng.standard_normal(60) * 0.03)}
    s, z12, z1 = x.vol_and_z12(r)
    m = 50
    sd = float(np.std([r[k] for k in range(m - 35, m + 1)], ddof=1))
    assert math.isclose(s[m], sd)
    assert math.isclose(z12[m], sum(r[k] for k in range(m - 11, m + 1)) / (sd * math.sqrt(12)))
    assert math.isclose(z1[m], r[m] / sd)
    r2 = dict(r)
    r2[m + 1] = 99.0  # a later month never changes the dose at m
    assert math.isclose(x.vol_and_z12(r2)[1][m], z12[m])


def test_build_signs_legs_and_drops_flagged_rows() -> None:
    rng = np.random.default_rng(1)
    first = ym(1800, 1)
    rE = {first + k: float(v) for k, v in enumerate(rng.standard_normal(120) * 0.04)}
    rB = {first + k: float(v) for k, v in enumerate(rng.standard_normal(120) * 0.01)}
    g = x.build(rE, rB, set(), first, first + 119)
    _, zE, _ = x.vol_and_z12(rE)
    _, zB, _ = x.vol_and_z12(rB)
    i = 80
    m = int(g["months"][i])
    assert math.isclose(g["dose"][i, 0], zB[m])
    assert math.isclose(g["dose"][i, 1], -zE[m])
    # outcome month m+2 beyond the data: no row
    assert np.isnan(g["dose"][-1]).all()
    flagged = {m - 3}
    g2 = x.build(rE, rB, flagged, first, first + 119)
    assert np.isnan(g2["dose"][i]).all()


def test_residualised_dose_is_orthogonal_to_controls() -> None:
    rng = np.random.default_rng(2)
    ctrl = rng.standard_normal((200, 2, 2))
    dose = ctrl[:, :, 0] * 0.5 + rng.standard_normal((200, 2))
    mask = np.ones((200, 2), dtype=bool)
    res = x.residualise(dose, ctrl, mask)
    for j in range(2):
        assert abs(float(res[:, j] @ ctrl[:, j, 0])) < 1e-8
        assert abs(float(res[:, j].sum())) < 1e-8
