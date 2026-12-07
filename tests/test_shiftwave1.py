"""Offline tests for lane shift-wave-1 (research/cards/shift-wave-1.md): the own-norm step, the
batched fitter, the wave statistics and the draw loop. Synthetic rows only."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _mod(name: str) -> Any:
    sys.path.insert(0, str(LIB))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(LIB))


def _design(s: Any, n: int = 150, lags: int = 12, seed: int = 3) -> Any:
    rng = np.random.default_rng(seed)
    c = np.column_stack([np.ones(n), rng.standard_normal((n, 3))])
    y = np.convolve(rng.standard_normal(n + 11), np.ones(12), mode="valid")  # overlapping sums
    return s.Design("T", y, c, lags)


def test_own_norm_is_the_gates_detrend_rule() -> None:
    s, w48 = _mod("shiftwave1"), _mod("wide48")
    rng = np.random.default_rng(1)
    r = rng.standard_normal(200).cumsum()
    want = w48.detrend(dict(enumerate(r.tolist())))
    got = s.own_norm(r)
    assert len(got) == 140 and sorted(want) == list(range(60, 200))
    assert np.allclose(got, [want[i] for i in range(60, 200)], atol=1e-12)
    two = s.own_norm(np.column_stack([r, 2 * r]))  # column by column
    assert np.allclose(two[:, 1], 2 * got)
    assert np.allclose(s.own_norm(np.full(100, 7.0)), 0.0)  # a constant has no gap to its norm


def test_arms_share_the_raw_series_and_the_months() -> None:
    s = _mod("shiftwave1")
    raw = np.arange(100.0)[:, None]
    arms = s.arms_of("AR99", raw)
    assert arms["L"].shape == arms["N"].shape == (40, 1)
    assert arms["L"][0, 0] == 60.0 and arms["N"][0, 0] == 60.0 - 29.5  # month 60 in both
    assert list(s.arms_of("SD", raw)) == ["S"]
    assert np.array_equal(s.lagged(np.arange(10.0), 4, 0), [6, 7, 8, 9])
    assert np.array_equal(s.lagged(np.arange(10.0), 4, 3), [3, 4, 5, 6])  # three steps earlier


def test_batched_fitter_equals_the_gates_fit_at_every_shift() -> None:
    s, w28 = _mod("shiftwave1"), _mod("wide28")
    des = _design(s)
    rng = np.random.default_rng(8)
    dose = s.ar_paths(rng, des.n + 30, 0.9, 2)
    ctrl = ("c12", "c1", "rv")
    rows = {
        1000 + i: (float(des.y[i]), dict(zip(ctrl, des.c[i, 1:].tolist(), strict=True)))
        for i in range(des.n)
    }
    spec = w28.Spec(h=12, lags=12, ctrl=ctrl, first=1000, last=1000 + des.n - 1)
    shifts = (0, 7, 30)
    got = s.fit_family(des, dose, shifts)
    assert got.shape == (2, 3)
    for j in range(2):
        d = {1000 - 30 + i: float(v) for i, v in enumerate(dose[:, j])}
        for a, k in enumerate(shifts):
            _, t, n = w28.fit(rows, d, spec, k)
            assert n == des.n
            assert abs(got[j, a] - t) < 1e-8


def test_wave_statistics_tell_a_slow_wave_from_noise_and_from_an_offset() -> None:
    s = _mod("shiftwave1")
    j = np.arange(40)
    slow = 1.5 * np.sin(2 * np.pi * j / 40) + 0.7  # one cycle over the family, off-centre
    rough = np.where(j % 2 == 0, 1.5, -1.5)  # the fastest pattern
    flat = np.full(40, 2.4)  # near-copies: an offset, no wave
    w = s.wave_stats(np.stack([slow, rough, flat]))
    assert math.isclose(w["LF"][0], 1.0, abs_tol=1e-12) and w["R1"][0] > 0.95
    assert math.isclose(w["A"][0], np.std(slow, ddof=1)) and math.isclose(w["WA"][0], w["A"][0])
    assert w["LF"][1] < 1e-12 and w["R1"][1] < -0.95 and w["WA"][1] < 1e-6
    assert w["A"][2] == 0.0 and w["WA"][2] == 0.0 and np.isfinite(w["R1"][2])
    two = s.wave_stats(np.sin(2 * np.pi * 2 * j / 40))  # the second harmonic still counts
    three = s.wave_stats(np.sin(2 * np.pi * 3 * j / 40))  # the third does not
    assert math.isclose(two["LF"][0], 1.0, abs_tol=1e-12) and three["LF"][0] < 1e-12
    noise = s.wave_stats(np.random.default_rng(0).standard_normal((2000, 40)))
    assert abs(float(noise["LF"].mean()) - 2 / 19.5) < 0.01  # two of 19.5 harmonic shares
    obs = s.observed(slow.tolist())
    assert math.isclose(obs["max"], 2.2) and math.isclose(obs["WA"], float(w["WA"][0]))


def test_rates_ranks_and_percentiles() -> None:
    s = _mod("shiftwave1")
    p, se = s.rate_se(200, 4000)
    assert p == 0.05 and math.isclose(se, math.sqrt(0.05 * 0.95 / 4000))
    pl = np.array([[0.0, 1.0, 2.0], [0.0, 1.0, 2.0]])
    assert list(s.rank_top(np.array([1.5, -1.0]), pl)) == [2, 4]
    assert s.percentile_of(1.0, np.array([0.0, 1.0, 2.0, 3.0])) == 50.0
    d, e = s.paired_diff(np.array([1, 1, 0, 0]), np.array([0, 1, 0, 0]))
    assert d == 0.25 and math.isclose(e, 0.25)
    assert math.isclose(s.NOMINAL, 2 / 41) and len(s.SHIFTS) == len(s.FAR40) == 40
    assert len(s.NEAR) == len(s.FARHALF) == 20 and set(s.NEAR) | set(s.FARHALF) == set(s.SHIFTS)


def test_draw_loop_is_deterministic_paired_and_complete() -> None:
    s = _mod("shiftwave1")
    des = _design(s, n=120)
    a = s.simulate(des, "AR96", (1, 2, 3), draws=12, batch=5, n_nest=4)
    b = s.simulate(des, "AR96", (1, 2, 3), draws=12, batch=5, n_nest=4)
    assert set(a) == {"N", "L"}
    for arm in a:
        assert a[arm]["t0"].shape == (12,) and a[arm]["ts"].shape == a[arm]["tf"].shape == (12, 40)
        for k in a[arm]:
            assert np.array_equal(a[arm][k], b[arm][k])
    assert a["N"]["nest"].shape == (4, 2) and "nest" not in a["L"]
    assert ((a["N"]["nest"] >= 1) & (a["N"]["nest"] <= 41)).all()
    assert not np.allclose(a["N"]["t0"], a["L"]["t0"])
    other = s.simulate(des, "AR96", (1, 2, 4), draws=12, batch=5, n_nest=0)
    assert not np.allclose(other["N"]["t0"], a["N"]["t0"]) and "nest" not in other["N"]
    # a surrogate generator has no synthetic history: no FAR40, and it needs the real series
    real = s.ar_paths(np.random.default_rng(5), des.n + s.KMAX, 0.9, 1)[:, 0]
    sd = s.simulate(des, "SD", (9,), draws=6, batch=6, n_nest=2, real=real)
    assert set(sd) == {"S"} and "tf" not in sd["S"] and sd["S"]["nest"].shape == (2, 2)
    row = s.summarise(a["N"], {"WA": 1.0, "median": 0.0})
    assert row["draws"] == 12 and 0.0 <= row["rank2_top"][0] <= 100.0
    assert set(row["obs_pct"]) == {"WA", "median"} and row["nest_draws"] == 4


def test_true_calendar_of_a_null_dose_is_roughly_standard() -> None:
    """A white-noise dose against overlapping outcomes: the NW t is centred and the rank of the
    true calendar is near uniform (a coarse sanity check of the whole pipeline, fixed seed)."""
    s = _mod("shiftwave1")
    des = _design(s, n=300)
    res = s.simulate(des, "WN", (7,), draws=400, batch=200, n_nest=0)["L"]
    assert abs(float(res["t0"].mean())) < 0.2 and 0.8 < float(res["t0"].std()) < 1.3
    top = s.rank_top(res["t0"], res["ts"])
    assert 0.3 < float((top <= 20).mean()) < 0.7


def test_rule_one_reads_yes_no_and_partly() -> None:
    s = _mod("shiftwave1")

    def tab(n: float, short: float) -> dict[str, dict[str, list[float]]]:
        t = {f"D80/{g}/N": {"WA": [0, 0, n, 0, 0]} for g in s.PERSISTENT}
        t.update({f"D80/{g}/L": {"WA": [0, 0, short, 0, 0]} for g in s.SHORT})
        return t

    def pairs(ratio: float, share: float) -> dict[str, dict[str, float]]:
        return {f"D80/{g}": {"wa_ratio": ratio, "wa_share": share} for g in s.PERSISTENT}

    assert s.rule1(tab(1.0, 0.5), pairs(1.6, 0.8)) == "yes"
    assert s.rule1(tab(1.0, 0.9), pairs(1.6, 0.8)) == "partly"  # a level dose waves as much
    assert s.rule1(tab(1.0, 0.5), pairs(1.6, 0.6)) == "partly"
    assert s.rule1(tab(1.0, 0.5), pairs(1.05, 0.5)) == "no"
