"""Offline tests of w63-si-1's pure helpers (research/lib/w63si1.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import w63si1 as w  # type: ignore[import-not-found]  # noqa: E402


def test_ar1_paths_match_phi_and_sd() -> None:
    x = w.ar1_paths(np.random.default_rng(0), 0.5, 2.0, 400, 200)
    assert x.shape == (200, 400)
    assert abs(float(x.std()) / 2.0 - 1) < 0.05
    assert abs(float(np.mean([w.acf(r, 1) for r in x])) - 0.5) < 0.03


def test_spectral_paths_keep_the_periodogram() -> None:
    rng = np.random.default_rng(1)
    base = np.cumsum(rng.standard_normal(301)) * 0.1 + rng.standard_normal(301)
    s = w.spectral_paths(np.random.default_rng(2), base, 5)
    v = base - base.mean()
    for r in s:
        assert np.allclose(np.abs(np.fft.rfft(r)), np.abs(np.fft.rfft(v)))
        assert abs(float(r.mean())) < 1e-9
    assert not np.allclose(s[0], v)


def test_window_sums_equal_direct_sums() -> None:
    p = np.arange(20.0).reshape(2, 10)
    a, b = np.array([5, 7]), np.array([7, 9])  # months; column 0 is month 5
    out = w.window_sums(p, 5, a, b)
    assert np.allclose(out, [[0 + 1 + 2, 2 + 3 + 4], [10 + 11 + 12, 12 + 13 + 14]])


def test_boot_q_se_is_small_for_many_draws() -> None:
    t = np.random.default_rng(3).standard_normal(5000)
    se = w.boot_q_se(np.random.default_rng(4), t, b=200)
    assert 0.005 < se < 0.08


def test_q1_labels() -> None:
    assert w.q1(11.0, 11.5, 4000, 2.40, 2.45, 0.03) == "SI = S"
    assert w.q1(11.0, 13.0, 4000, 2.36, 2.62, 0.04) == "SI stricter"
    assert w.q1(11.0, 13.0, 4000, 2.36, 2.40, 0.04) == "SI stricter in rate only"
    assert w.q1(13.0, 11.0, 4000, 2.6, 2.4, 0.04) == "S stricter"


def _rates(**kw: float) -> dict[str, float]:
    r = {f"{d}_{o}": 7.0 for d in w.DOSES for o in w.OUTS}
    r.update(kw)
    return r


def test_q2_source_partly_fully_and_not() -> None:
    r = _rates(S_O3=11.5, SI_O3=12.0, S_O0=11.5, SI_O0=12.5)
    assert w.q2(r, 5000) == ("persistent dose x persistent outcome: the source (fully)", "O3")
    r = _rates(S_O3=11.5, SI_O3=12.0, S_O0=14.0, SI_O0=15.0)
    assert w.q2(r, 5000)[0].endswith("(partly; the real path adds)")
    assert w.q2(_rates(), 5000)[0] == "not the source; the real path"
    r = _rates(S_O3=12.0, SI_O3=12.0, iid_O3=12.0, iid_O2=12.0)
    assert w.q2(r, 5000)[0] == "dose x persistence of any outcome"


def test_q3_needs_all_three_conditions() -> None:
    src = "persistent dose x persistent outcome: the source (partly; the real path adds)"
    assert w.q3("SI stricter", src, 12.0, 11.0).startswith("favours")
    assert w.q3("SI stricter", src, 10.0, 11.0).startswith("SI premium tied")
    assert w.q3("SI = S", src, 12.0, 11.0).startswith("no SI line")


def test_joint_spectral_shared_keeps_cross_spectrum() -> None:
    rng = np.random.default_rng(5)
    x = rng.standard_normal((200, 3))
    x[:, 1] += np.roll(x[:, 0], 2)
    s = w.joint_spectral_paths(np.random.default_rng(6), x, 4, shared=True)
    v = x - x.mean(axis=0)
    f = np.fft.rfft(v, axis=0)
    for r in s:
        g = np.fft.rfft(r, axis=0)
        assert np.allclose(np.abs(g), np.abs(f))
        assert np.allclose(g[:, 0] * np.conj(g[:, 1]), f[:, 0] * np.conj(f[:, 1]))
    ind = w.joint_spectral_paths(np.random.default_rng(6), x, 2, shared=False)
    gi = np.fft.rfft(ind[0], axis=0)
    assert np.allclose(np.abs(gi), np.abs(f))
    assert not np.allclose(gi[:, 0] * np.conj(gi[:, 1]), f[:, 0] * np.conj(f[:, 1]))
