"""trend-dgp-1 (research/lib/trenddgp1.py): trend data models and the stationary bootstrap.

- The stationary bootstrap returns as many values as the input, all taken from it, in runs
  whose mean length is about the requested block length.
- The Politis-White block length is short for independent noise and long for a persistent series.
- The Kalman filter with no drift variance is the plain Gaussian likelihood; the AR fit finds a
  planted persistent drift.
- The switching drift takes only its two values and stays in each for about the fitted duration.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _load(name: str) -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location(name, LIB / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


td = _load("trenddgp1")


def test_stationary_bootstrap_draws_runs_from_the_series() -> None:
    r = np.arange(5000, dtype=float)
    out = td.stationary_bootstrap(r, 50.0, np.random.default_rng(1))
    assert len(out) == len(r)
    assert set(out.tolist()) <= set(r.tolist())
    breaks = int(np.sum(np.diff(out) != 1)) + 1  # a wrap-round also counts as a break
    assert 40 < len(r) / breaks < 60


def test_pw_block_short_for_noise_long_for_persistent_series() -> None:
    rng = np.random.default_rng(2)
    noise = rng.standard_normal(10000)
    assert td.pw_block(noise) < 5
    ar = np.zeros(10000)
    for t in range(1, len(ar)):
        ar[t] = 0.97 * ar[t - 1] + noise[t]
    assert td.pw_block(ar) > 30


def test_kalman_without_drift_variance_is_gaussian_ll() -> None:
    rng = np.random.default_rng(3)
    r = rng.standard_normal(500) * 0.01
    h = np.full(500, 1e-4)
    ll = td.kalman_ll(r, h, 0.0, 0.0, 1e-300)
    want = float(np.sum(-0.5 * (math.log(2 * math.pi) + np.log(h) + r * r / h)))
    assert abs(ll - want) < 1e-8


def test_ar_fit_finds_planted_drift() -> None:
    rng = np.random.default_rng(4)
    n = 6000
    p = {"m": 0.0, "phi": 0.995, "q": (0.1 * 0.01) ** 2 * (1 - 0.995**2)}
    d = td.drift_ar(p, n, rng)
    r = d + rng.standard_normal(n) * 0.01
    got = td.fit_ar(r, np.full(n, 1e-4))
    assert got["phi"] > 0.95
    assert got["lr"] > 10


def test_switching_drift_two_values_and_durations() -> None:
    p = {"mu_up": 0.001, "mu_dn": -0.001, "p_up": 0.99, "p_dn": 0.98, "pi_up": 2 / 3}
    d = td.drift_ms(p, 200000, np.random.default_rng(5))
    assert set(np.unique(d).tolist()) == {0.001, -0.001}
    up = d > 0
    assert abs(up.mean() - 2 / 3) < 0.05
    runs = int(np.sum(up[1:] != up[:-1]))
    assert 65 < len(d) / runs < 85  # runs alternate: mean (100 + 50) / 2
