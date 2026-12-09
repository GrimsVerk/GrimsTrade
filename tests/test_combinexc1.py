"""combine-xc-1: offline checks of the combination helpers on synthetic panels."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import combinexc1 as cx  # type: ignore[import-not-found]  # noqa: E402


def test_spread_year_covers_dose_months_of_the_outcome_year() -> None:
    p = cx.spread_year({("aaa", 2010): 1.5})
    ms = sorted(p["aaa"])
    assert len(ms) == 12
    assert ms[0] == cx.mi(2009, 12) and ms[-1] == cx.mi(2010, 11)
    # outcome month m + 1 falls in 2010 for every dose month
    assert all((m + 1) // 12 == 2010 for m in ms)


def _panel(
    n_mk: int = 6, lo: int = cx.mi(2000, 1), n_m: int = 120, seed: int = 1
) -> tuple[Any, Any, Any, Any]:
    rng = np.random.default_rng(seed)
    doses: dict[str, dict[str, dict[int, float]]] = {k: {} for k in cx.COMP}
    ret, ns, ctrls = {}, {}, {}
    for i in range(n_mk):
        c = f"m{i}"
        for k in cx.COMP:
            doses[k][c] = {lo + j: float(rng.normal()) for j in range(n_m)}
        ret[c] = {lo + j: float(rng.normal()) for j in range(n_m + 1)}
        ns[c] = {lo + j: 50.0 for j in range(n_m + 1)}
        ctrls[c] = {lo + j: {"c12": float(rng.normal()), "c1": 0.0, "rv": 1.0} for j in range(n_m)}
    return doses, ret, ns, ctrls


def test_frame_rows_need_every_component_and_shift_reads_earlier_dose() -> None:
    doses, ret, ns, ctrls = _panel()
    del doses["W127"]["m0"][cx.mi(2001, 1)]
    rows = cx.frame_rows(doses, cx.COMP, ret, ns, ctrls, lo=cx.mi(2000, 1), hi=cx.mi(2009, 11))
    assert ("m0", cx.mi(2001, 1)) not in {(r[0], r[1]) for r in rows}
    r0 = next(r for r in rows if r[0] == "m1" and r[1] == cx.mi(2005, 6))
    assert r0[2] == ret["m1"][cx.mi(2005, 7)]
    lo, hi = cx.mi(2000, 1), cx.mi(2009, 11)
    rs = cx.frame_rows(doses, cx.COMP, ret, ns, ctrls, lo=lo, hi=hi, shift=3)
    r3 = next(r for r in rs if r[0] == "m1" and r[1] == cx.mi(2005, 6))
    assert r3[3]["W121"] == doses["W121"]["m1"][cx.mi(2005, 3)]


def test_ew_dose_signs_and_scales() -> None:
    doses, ret, ns, ctrls = _panel()
    rows = cx.frame_rows(doses, cx.COMP, ret, ns, ctrls, lo=cx.mi(2000, 1), hi=cx.mi(2009, 11))
    ew = cx.ew_dose(rows, cx.COMP)
    s = cx.signed_matrix(rows, cx.COMP)
    assert s[0, 0] == rows[0][3]["W121"] and s[0, 1] == -rows[0][3]["W126"]
    q = cx.twoway_basis([r[0] for r in rows], [r[1] for r in rows])
    sd = cx.resid(q, s).std(axis=0)
    assert np.allclose(ew, (s / sd).mean(axis=1))


def test_expanding_forecasts_use_only_earlier_outcomes() -> None:
    doses, ret, ns, ctrls = _panel(n_m=100)
    rows = cx.frame_rows(doses, cx.COMP, ret, ns, ctrls, lo=cx.mi(2000, 1), hi=cx.mi(2008, 3))
    f1 = cx.expanding_forecasts(rows, cx.COMP, burn=24)
    # change every outcome of the last dose month: forecasts of earlier and of that month stay
    last = max(r[1] for r in rows)
    rows2 = [(r[0], r[1], r[2] + 100.0 if r[1] == last else r[2], r[3], r[4]) for r in rows]
    f2 = cx.expanding_forecasts(rows2, cx.COMP, burn=24)
    assert np.allclose(np.nan_to_num(f1), np.nan_to_num(f2))
    ms = np.array([r[1] for r in rows])
    assert np.isnan(f1[ms < cx.mi(2002, 1)]).all() and np.isfinite(f1[ms >= cx.mi(2002, 1)]).all()


def test_planted_combination_is_found() -> None:
    doses, ret, ns, ctrls = _panel(n_mk=12, n_m=200, seed=3)
    for c in ret:
        for m in list(ret[c]):
            d = {k: doses[k][c].get(m - 1) for k in cx.COMP}
            if None not in d.values():
                ret[c][m] += 0.6 * sum(cx.SIGN[k] * d[k] for k in cx.COMP)
    rows = cx.frame_rows(doses, cx.COMP, ret, ns, ctrls, lo=cx.mi(2000, 1), hi=cx.mi(2016, 6))
    b, t, n, _, _ = cx.comb_t(rows, cx.COMP, "EW")
    assert b > 0 and t > 5 and n == len(rows)
