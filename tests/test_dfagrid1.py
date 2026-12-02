"""Offline tests for research/lib/dfagrid1.py (lane dfa-grid-1, methods)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import dfagrid1 as g  # type: ignore[import-not-found]  # noqa: E402
import wide35  # type: ignore[import-not-found]  # noqa: E402
from wide28 import Spec, fit  # type: ignore[import-not-found]  # noqa: E402


def _series(n: int = 200, seed: int = 1) -> dict[int, float]:
    rng = np.random.default_rng(seed)
    return {1000 + i: float(v) for i, v in enumerate(rng.standard_normal(n).cumsum() * 0.1)}


def _brute(x: np.ndarray, offset_of: object) -> float:
    """DFA-1 with explicit boxes: offset_of(s) -> list of box start positions in the window."""
    y = np.cumsum(x - x.mean())
    lf, ls = [], []
    for s in wide35.SCALES:
        t = np.arange(s, dtype=float)
        f2s = []
        for starts in offset_of(s):  # type: ignore[operator]
            res = []
            for b in starts:
                seg = y[b : b + s]
                res.append(seg - np.polyval(np.polyfit(t, seg, 1), t))
            f2s.append(float(np.mean(np.concatenate(res) ** 2)))
        lf.append(0.5 * math.log(float(np.mean(f2s))))
        ls.append(math.log(s))
    return float(np.polyfit(ls, lf, 1)[0])


def test_current_mode_equals_wide35_dfa_alpha_on_every_window() -> None:
    ps = _series()
    a = g.rolling_modes(ps, ("cur",))["cur"]
    ref = wide35.rolling(ps, "dfa")
    assert sorted(a) == sorted(ref)
    assert max(abs(a[m] - ref[m]) for m in ref) < 1e-10


def test_grid_mode_averages_f2_over_all_box_offsets() -> None:
    ps = _series(140, 2)
    a = g.rolling_modes(ps, ("grid",))["grid"]
    m = max(a)
    x = np.array([ps[k] for k in range(m - 119, m + 1)])

    def grids(s: int) -> list[list[int]]:
        return [list(range(o, 120 - s + 1, s)) for o in range(s)]

    assert abs(a[m] - _brute(x, grids)) < 1e-10


def test_calendar_mode_keeps_boxes_on_absolute_month_multiples() -> None:
    ps = _series(140, 3)
    a = g.rolling_modes(ps, ("cal",))["cal"]
    m = max(a)
    w0 = m - 119
    x = np.array([ps[k] for k in range(w0, m + 1)])

    def cal(s: int) -> list[list[int]]:
        o = (-w0) % s
        return [list(range(o, 120 - s + 1, s))]

    assert abs(a[m] - _brute(x, cal)) < 1e-10


def test_rotation_beta_and_rank_helpers() -> None:
    src = g.rotation_map(10, 19, 3)
    assert [src(t) for t in (10, 16, 17, 19, 9)] == [13, 19, 10, 12, 12]
    assert g.offsets(100, 24, 2)[:2] == [24, 26] and g.offsets(100, 24, 2)[-1] == 76
    clean = g.offsets(428, 24, 2, clean=True)
    assert clean[0] == 24 and clean[-1] == 300 and len(clean) == 139
    assert len(g.offsets(439, 24, 2, clean=True)) == 145
    # every placebo k <= 103 stays >= 24 months from the real alignment (o - n = -k)
    assert all(abs((o - 428) + k) >= 24 for o in clean for k in range(25, 104, 2))
    b = g.beta_for(0.01, 4.0, 0.25)
    assert abs(b * b * 0.25 / (b * b * 0.25 + 4.0) - 0.01) < 1e-12
    assert g.beta_for(0.0, 4.0, 0.25) == 0.0
    assert g.rank_high(1.0, np.array([0.5, 2.0, math.nan, 3.0])) == 3
    assert g.gate_pass(0.1, 2.1, 2, None) and not g.gate_pass(0.1, 2.1, 2, 3)


def test_vectorized_fit_matches_the_w60_fit() -> None:
    rng = np.random.default_rng(5)
    ms = list(range(500, 620))
    rows = {
        m: (
            float(rng.standard_normal()),
            {k: float(rng.standard_normal()) for k in ("c12", "c1", "rv")},
        )
        for m in ms
    }
    dose = {m: float(rng.standard_normal()) for m in range(450, 620)}
    spec = Spec(h=12, lags=12, first=ms[0], last=ms[-1])
    y = np.array([rows[m][0] for m in ms])
    base = np.array([[1.0] + [rows[m][1][k] for k in spec.ctrl] for m in ms])
    cols = [np.array([dose.get(m - k, math.nan) for m in ms]) for k in (0, 25, 77)]
    got = g.ts_for(y, base, cols, np.array(ms, dtype=float), 12)
    for j, k in enumerate((0, 25, 77)):
        b, t, _ = fit(rows, dose, spec, k)
        assert abs(got[j, 0] - b) < 1e-10 and abs(got[j, 1] - t) < 1e-8


def test_vectorized_fit_matches_the_w63_panel_fit() -> None:
    import inflmemxc1 as xc  # type: ignore[import-not-found]

    rng = np.random.default_rng(6)
    cs = ("A", "B", "C")
    rows = [(c, m, *rng.standard_normal(3).tolist()) for c in cs for m in range(300, 360)]
    dose = {
        c: {m: float(rng.standard_normal()) for m in range(250 + 10 * i, 360)}
        for i, c in enumerate(cs)
    }
    y = np.array([r[2] for r in rows])
    base = np.zeros((len(rows), 2 + len(cs)))
    for n, r in enumerate(rows):
        base[n, 0], base[n, 1] = r[3], r[4]
        base[n, 2 + cs.index(r[0])] = 1.0
    per = np.array([r[1] for r in rows], dtype=float)
    for k in (0, 31, 75):
        col = np.array([dose[r[0]].get(r[1] - k, math.nan) for r in rows])
        got = g.ts_for(y, base, [col], per, 18)[0]
        b, t, _ = xc.fit(rows, dose, k)
        assert abs(got[0] - b) < 1e-10 and abs(got[1] - t) < 1e-8
