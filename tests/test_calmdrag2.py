"""calm-drag-2 (research/lib/calmdrag2.py): spike / trend flags, forward returns, the gated sigma,
the expanding k, the pooled descriptive bootstrap and the kill rule, on synthetic data
(offline).

- Spike, trend state and gate at D do not change when returns after D change.
- F_h(D) sums exactly days D + 2 .. D + 1 + h; the forward vol uses the same days.
- The gated sigma is ewma10 exactly on gate days and sigma52 elsewhere.
- The expanding k through day i does not change when sigmas after i change.
- A duplicated market gives the single market's pooled descriptive values.
- Each kill condition kills alone.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def cd() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("calmdrag2", LIB / "calmdrag2.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["calmdrag2"] = mod
    spec.loader.exec_module(mod)
    return mod


def series(n: int, seed: int) -> tuple[list[date], np.ndarray]:
    rng = np.random.default_rng(seed)
    days = [date(2000, 1, 3) + timedelta(days=i) for i in range(n)]
    px = 100 * np.cumprod(1 + rng.normal(0.0003, 0.012, n))
    return days, px


def test_flags_no_lookahead(cd: ModuleType) -> None:
    fc = cd.fc

    days, px = series(1400, 1)
    d0 = 1000
    px2 = px.copy()
    px2[d0 + 1 :] *= np.cumprod(1 + np.random.default_rng(9).normal(-0.01, 0.05, len(px) - d0 - 1))

    def run(p: np.ndarray) -> Any:
        ex = np.concatenate([[0.0], p[1:] / p[:-1] - 1])
        ew = fc.ewma_sigma(ex, 0, 10)
        s52 = cd.index_sigma52(days, p, days)
        lvl = p / p[0]
        return cd.flags(ew, s52, cd.trend_m(lvl, s52))

    a, b = run(px), run(px2)
    for f in ("valid", "spike", "weak", "gate"):
        assert np.array_equal(getattr(a, f)[: d0 + 1], getattr(b, f)[: d0 + 1])
    assert a.gate.sum() >= 0 and not np.array_equal(a.valid, np.zeros_like(a.valid))


def test_forward_windows(cd: ModuleType) -> None:
    ex = np.random.default_rng(2).normal(0, 0.01, 400)
    for h in (30, 91):
        f = cd.forward(ex, h)
        for d in (0, 17, 250):
            assert f[d] == pytest.approx(np.log1p(ex[d + 2 : d + 2 + h]).sum())
        assert np.isnan(f[len(ex) - h - 1])
        assert np.isfinite(f[len(ex) - h - 2])
    v = cd.forward_vol(ex, 91)
    assert v[5] == pytest.approx(ex[7 : 7 + 91].std(ddof=1) * np.sqrt(365))


def test_gated_sigma(cd: ModuleType) -> None:
    s52 = np.array([0.2, 0.2, 0.2, np.nan])
    ew = np.array([0.4, 0.1, 0.5, 0.6])
    gate = np.array([True, False, False, False])
    assert np.array_equal(cd.gated_sigma(s52, ew, gate)[:3], [0.4, 0.2, 0.2])
    s = np.array([0.1, 0.2, 0.31, 0.29])
    e = np.array([0.16, 0.29, 0.62, 0.1])
    m = np.array([0.2, 0.2, 0.9, 0.1])
    fl = cd.flags(e, s, m)
    assert fl.spike.tolist() == [True, False, True, False]
    assert fl.gate.tolist() == [True, False, False, False]


def test_expanding_k_no_lookahead(cd: ModuleType) -> None:
    rng = np.random.default_rng(3)
    days = [date(2001, 1, 1) + timedelta(days=i) for i in range(1200)]
    sig = rng.uniform(0.1, 0.3, len(days))
    k1 = cd.expanding_k(days, sig)
    sig2 = sig.copy()
    sig2[800:] *= 3
    k2 = cd.expanding_k(days, sig2)
    assert np.array_equal(k1[:801], k2[:801], equal_nan=True)
    assert np.isnan(k1[364]) and np.isfinite(k1[-1])
    assert not np.array_equal(k1[-1:], k2[-1:])
    t = cd.expanding_target(k1, sig)
    assert t[0] == pytest.approx(cd.T)
    assert t[-1] == pytest.approx(min(1.0, k1[-1] / sig[-1]))


def make_pop(cd: ModuleType, seed: int, n: int = 3000) -> Any:
    rng = np.random.default_rng(seed)
    return cd.Pop(
        ords=np.arange(n) * 2 + 730000,
        F=rng.normal(0, 0.05, (len(cd.HORIZONS), n)),
        V=rng.uniform(0.1, 0.3, n),
        spike=rng.random(n) < 0.15,
        weak=rng.random(n) < 0.4,
    )


def test_pooled_desc_duplicate(cd: ModuleType) -> None:
    p = make_pop(cd, 4)
    one = cd.pooled_desc([p], draws=50, block=30.0)
    two = cd.pooled_desc([p, p], draws=50, block=30.0)
    for key in ("all", "weak", "strong", "inter"):
        assert np.allclose(one[key]["D"], two[key]["D"])
        assert np.allclose(one[key]["se"], two[key]["se"])
        assert two[key]["n"] == 2
    g = cd.group_means(p)
    d = cd.diffs(g)
    assert np.allclose(one["all"]["D"], d["all"])
    s = p.spike
    assert d["all"][0] == pytest.approx(p.F[0, s].mean() - p.F[0, ~s].mean())


def test_kills_each_alone(cd: ModuleType) -> None:
    ok = cd.kills(0.05, 0.02, 12, 1.0, 0.5, 9)
    assert not any(ok.values())
    assert cd.kills(0.02, 0.02, 12, 1.0, 0.5, 9)["G1"]
    assert cd.kills(0.05, 0.02, 8, 1.0, 0.5, 9) == {"G1": False, "G2": True, "G3": False}
    assert cd.kills(0.05, 0.02, 12, 0.4, 0.5, 9) == {"G1": False, "G2": False, "G3": True}
