"""Offline tests for research/lib/dkbspec1.py (DK t size by dose spectrum)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import commondosesize1 as c  # type: ignore[import-not-found]  # noqa: E402
import dkbspec1 as k  # type: ignore[import-not-found]  # noqa: E402
import wide45 as w  # type: ignore[import-not-found]  # noqa: E402


def test_phase_surrogates_keep_the_amplitudes_and_band() -> None:
    rng = np.random.default_rng(1)
    x = rng.standard_normal(486).cumsum()
    s = k.phase_surrogates(x, np.random.default_rng(2), 3)
    a0 = np.abs(np.fft.rfft(x - x.mean()))[1:]
    for j in range(3):
        assert np.allclose(np.abs(np.fft.rfft(s[:, j]))[1:], a0)
    lo = k.band(486, 1, 8)
    sl = k.phase_surrogates(x, np.random.default_rng(3), 2, lo)
    f = np.abs(np.fft.rfft(sl[:, 0]))
    assert np.allclose(f[9:], 0) and np.allclose(f[1:9], a0[:8])


def test_yule_walker_recovers_ar2() -> None:
    a = np.array([1.2, -0.35])
    x = k.ar_sim(np.random.default_rng(4), a, 200_000, 1)[:, 0]
    est = k.yule_walker(k.acf_vec(x, 2))
    assert np.allclose(est, a, atol=0.01)


def test_gph_on_simulated_long_memory() -> None:
    x = k.fd_sim(np.random.default_rng(5), 0.3, 20_000, 1)[:, 0]
    assert abs(k.gph(x, int(20_000**0.5)) - 0.3) < 0.1
    assert np.isclose(k.fd_weights(0.0, 5), np.r_[1.0, np.zeros(5)]).all()


def test_nu_counts_equal_frequencies() -> None:
    assert np.isclose(k.nu(np.ones(10), np.ones(10)), 10.0)
    assert np.isclose(k.nu(np.r_[1.0, np.zeros(9)], np.ones(10)), 1.0)


def test_bt_y_equals_bt_on_the_design_outcome() -> None:
    rng = np.random.default_rng(6)
    months = list(range(100, 220))
    b = {m: float(v) for m, v in zip(months, rng.standard_normal(120).cumsum(), strict=True)}
    rows = [
        (i, m, float(rng.normal()), float(rng.normal()), float(rng.normal()))
        for i in ("A", "B", "C")
        for m in months
    ]
    spec = w.Spec(m0=0, m1=10**6, lags=5)
    kf = c.kfit(rows, months, set(b), spec, 0)
    dg = rng.standard_normal((120, 4))
    y = np.repeat(kf.yr[:, None], 4, axis=1)  # yr is already residualised: idempotent
    b1, t1 = c.bt(kf, dg)
    b2, t2 = k.bt_y(kf, dg, y)
    assert np.allclose(b1, b2) and np.allclose(t1, t2)
