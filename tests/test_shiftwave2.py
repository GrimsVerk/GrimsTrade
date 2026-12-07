"""Offline tests of research/lib/shiftwave2.py (pure functions only)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import shiftwave2 as sw  # type: ignore[import-not-found]  # noqa: E402


def test_phi_matches_calendar_memory() -> None:
    assert sw.phi("WN", 4) == 0.0
    assert sw.phi("RW", 1) == 1.0
    assert abs(sw.phi("A99", 4) - 0.99**3) < 1e-12
    assert abs(sw.phi("A96", 1) - 0.96**12) < 1e-12


def test_own_steps_match_loops() -> None:
    rng = np.random.default_rng(0)
    for name in ("W39", "W55", "W56"):
        w = sw.WINDOW[name]
        r = rng.standard_normal((w + 30, 2, 3))
        x = sw.own_step(name, r)
        assert x.shape == (30, 2, 3)
        for g in (0, 7, 29):
            q = w + g
            if name == "W39":
                want = r[q] - r[q - 10 : q].mean(axis=0)
            elif name == "W55":
                want = r[q] - r[q - 12]
            else:
                want = r[q] - r[q - 39 : q + 1].mean(axis=0)
            assert np.allclose(x[g], want)


def test_after_step_masks_and_normalises() -> None:
    rng = np.random.default_rng(1)
    x = rng.standard_normal((20, 3, 4))
    mask = np.ones((20, 3), dtype=bool)
    mask[:5, 0] = False
    z = sw.after_step("W39", x, mask)
    assert np.isnan(z[:5, 0]).all()
    assert np.allclose(np.nanmean(z[:, 0], axis=0), 0)
    assert np.allclose(np.nanstd(z[:, 1], axis=0), 1)
    d = sw.after_step("W55", x, mask)
    assert np.allclose(np.nanmean(d[10], axis=0), 0)
    assert np.isnan(d[:5, 0]).all()


def test_raw_paths_kinds() -> None:
    rng = np.random.default_rng(2)
    rw = sw.raw_paths(rng, 50, 2, 3, 1.0)
    assert np.all(rw[0] == 0.0)
    ar = sw.raw_paths(np.random.default_rng(3), 4000, 1, 2, 0.9)
    a = ar[:, 0, 0]
    assert abs(np.corrcoef(a[1:], a[:-1])[0, 1] - 0.9) < 0.05


def test_rules_nesting() -> None:
    t = np.array([-3.0, -2.5, -2.5, -1.0, 2.5])
    b = np.sign(t)
    sh = np.zeros((5, 40))
    sh[2, :5] = -4.0  # rank 6 for draw 2
    z = {"b": b, "t": t, "shift_t": sh, "rI": np.array([1, 2, 1, 0, 1]),
         "skq": np.array([2.8, 2.8, np.nan, np.nan, np.nan])}  # fmt: skip
    r = sw.rules(z, -1)
    assert list(r["T"]) == [True, True, True, False, False]
    assert list(r["TR"]) == [True, True, False, False, False]
    assert list(r["TB"]) == [True, True, False, False, False]
    assert list(r["FULL"]) == [True, False, False, False, False]
    for a, b2 in (("FULL", "TB"), ("TB", "TR"), ("TR", "T")):
        assert not np.any(r[a] & ~r[b2])


def test_wave_stats_pure_wave() -> None:
    k = np.arange(40)
    w = sw.wave_stats(np.sin(2 * np.pi * k / 40)[None, :])
    assert w["LF"][0] > 0.99
    assert w["R1"][0] > 0.9


def test_rule3_and_rule4() -> None:
    full = {"W56 A99 N": (7.0, 0.5), "W56 WN L": (9.0, 0.5), "W39 RW N": (6.0, 0.6)}
    assert sw.rule3(full) == ["W56 A99 N"]
    ratio = {"a": 1.3, "b": 1.4}
    share = {"a": 0.7, "b": 0.8}
    assert sw.rule4(ratio, share, False) == "yes"
    assert sw.rule4(ratio, share, True) == "partly"
    assert sw.rule4({"a": 1.0, "b": 1.05}, share, False) == "no"
