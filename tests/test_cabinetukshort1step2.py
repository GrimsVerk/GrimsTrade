"""cabinet-uk-short-1 step 2 (gate W133): the pure parts, offline and synthetic."""

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
s: Any = importlib.import_module("cabinetukshort1step2")


def _ols_nw_t(x: np.ndarray, y: np.ndarray, C: np.ndarray, lags: int) -> tuple[float, float]:
    """Full OLS y on [1, x, C]; b of x with a Bartlett Newey-West SE (no small-sample factor),
    the sandwich written out for the x coefficient."""
    X = np.column_stack([np.ones(len(x)), x, C])
    beta = np.linalg.solve(X.T @ X, X.T @ y)
    u = y - X @ beta
    g = X * u[:, None]
    S = g.T @ g
    for k in range(1, lags + 1):
        G = g[k:].T @ g[:-k]
        S += (1 - k / (lags + 1)) * (G + G.T)
    inv = np.linalg.inv(X.T @ X)
    V = inv @ S @ inv
    return float(beta[1]), float(beta[1] / math.sqrt(V[1, 1]))


def test_gate_t_is_the_full_regressions_b_and_nw_t() -> None:
    rng = np.random.default_rng(1)
    n = 400
    C = rng.standard_normal((n, 2))
    x = (rng.random(n) < 0.05).astype(float)
    y = 0.8 * x + C @ np.array([0.3, -0.2]) + rng.standard_normal(n) + 1.0
    for lags in (3, 12):
        b, t = s.gate_t(x, y, C, lags)
        b0, t0 = _ols_nw_t(x, y, C, lags)
        assert b == pytest.approx(b0, rel=1e-10) and t == pytest.approx(t0, rel=1e-8)


def test_gate_t_is_nan_without_an_event() -> None:
    rng = np.random.default_rng(2)
    b, t = s.gate_t(np.zeros(50), rng.standard_normal(50), rng.standard_normal((50, 2)))
    assert math.isnan(b) and math.isnan(t)


def test_verdict_words_and_boundaries_rank_decides() -> None:
    assert s.verdict(3.7, 3.6, 1) == s.PASS
    assert s.verdict(3.6, 3.6, 2) == s.PASS
    assert s.verdict(3.7, 3.6, 3) == s.FAIL  # rank decides
    assert s.verdict(3.59, 3.6, 1) == s.FAIL
    assert s.verdict(0.0001, 3.6, 1) == s.FAIL
    assert s.verdict(0.0, 3.6, 1) == s.FAIL_SIGN
    assert s.verdict(-4.0, 3.6, 1) == s.FAIL_SIGN
    assert s.PASS == "Kill-only pass (re-test of W41; needs its own replication on untouched data)"
    assert s.FAIL == "Fail: W41 stays dead"
    assert s.FAIL_SIGN == "Fail, wrong sign: W41 stays dead"


def test_rank_is_strict_and_ignores_nan() -> None:
    assert s.rank_of(1.0, [0.5, 1.0, float("nan"), 2.0]) == 2  # tie and NaN not above
    assert s.rank_of(3.0, [0.1] * 40) == 1
    assert s.rank_of(-1.0, [0.0, 0.5]) == 3


def test_critical_takes_the_largest_term() -> None:
    c = s.critical(3.209, 3.608, 3.4)
    assert c["c"] == 3.608 and c["binding"] == "own"
    c = s.critical(3.209, 3.608, 3.9)
    assert c["c"] == 3.9 and c["binding"] == "boot"
    assert s.z_bar(150) == pytest.approx(3.209, abs=5e-4)


def test_calendars_are_w41s_set_and_shift_the_dose() -> None:
    assert s.SHIFTS[0] == 25 and s.SHIFTS[-1] == 103 and len(s.SHIFTS) == 40
    assert all(b - a == 2 for a, b in zip(s.SHIFTS, s.SHIFTS[1:], strict=False))
    m0 = s.cab.ym(1800, 6)
    dm = {m0: 1}
    f = s.cal_pos(dm, 25)
    assert f(m0 + 27) == 1.0 and f(m0 + 26) == 0.0
    assert math.isnan(f(s.cab.ym(1716, 1) + 26))  # shifted dose month before 1716-01
    g = s.cal_pos(dm, 0, skip=1)  # no skip: D(t-1)
    assert g(m0 + 1) == 1.0 and g(m0 + 2) == 0.0


def test_outcome_and_controls_formulas_and_no_fill() -> None:
    S = {m: 100.0 * 1.01**m for m in range(0, 20)}
    del S[10]
    R = {m: 6.0 for m in range(0, 20)}
    y, c1, c12 = s.outcome_and_controls(S, R)
    assert y[5] == pytest.approx(100 * 0.01 - 0.5)
    assert 10 not in y and 11 not in y  # S(10) missing: no fill
    assert c1[5] == pytest.approx(100 * math.log(1.01))
    assert c12[15] == pytest.approx(100 * 12 * math.log(1.01))
    assert 11 not in c1 and 12 not in c1  # need S(t-1) and S(t-2)
    assert 11 not in c12  # needs S(t-1)


def test_rows_drop_only_missing_and_lost_months_listed() -> None:
    y = {m: 1.0 for m in range(0, 30)}
    c1 = {m: 0.0 for m in range(0, 30) if m != 7}
    c12 = {m: 0.0 for m in range(0, 30)}
    ms, P, Y, C = s.rows(lambda t: 1.0 if t == 9 else 0.0, y, c1, c12, ((5, 12), (20, 22)))
    assert 7 not in ms and len(ms) == 10 and C.shape == (10, 2) and P.sum() == 1.0
    assert s.lost_months(ms, ((5, 12),)) == ["0-08"]


def test_leg_constants_match_the_card() -> None:
    assert s.FULL_ROWS == 2592 and s.MIN_ROWS == 2556
    ym = s.cab.ym
    leg = ((ym(1721, 1), ym(1920, 12)), (ym(1960, 1), ym(1975, 12)))
    assert leg == s.LEG
    assert abs(s.CRIT_OWN_CARD - 3.608) < 5e-4
    assert s.GATE == "W133" and s.MECHANISMS == 150


def test_bootstrap_is_seeded_and_keeps_the_position_fixed() -> None:
    rng = np.random.default_rng(3)
    n = 120
    P = (rng.random(n) < 0.1).astype(float)
    y, C = rng.standard_normal(n), rng.standard_normal((n, 2))
    a = s.boot_t(P, y, C, chunks=2, per=30, sub=7)
    b = s.boot_t(P, y, C, chunks=2, per=30, sub=30)
    assert a.shape == (60,) and np.array_equal(a, b)
    assert np.isfinite(a).all()
    # resample 0 of chunk 0 by hand: the same t as the gate on the resampled rows, P fixed
    aq: Any = importlib.import_module("aqrcentury1")
    ix = aq.stationary_indices(n, 30, 12, s.BOOT_SEED0)[0]
    yr, zr = s.fw_resid(s.design(C[ix]), y[ix], P)
    _b, t = s.pc.dk_bt(zr[:, None, None], yr[:, None, None], 12)
    assert a[0] == pytest.approx(float(t[0]), rel=1e-12)
    q = np.sort(a)
    assert q[-2] <= s.boot_crit(a, 150) <= q[-1]


def test_surrogates_are_seeded_and_keep_the_event_count() -> None:
    dm, _ = s.cab.event_months()
    a, b = s.surrogate_sets(dm), s.surrogate_sets(dm)
    k = sum(1 for m, v in dm.items() if v > 0 and s.cab.dose_defined(m))
    assert a == b and len(a) == 40 and all(len(x) == k for x in a)
    assert all(s.cab.dose_defined(m) for x in a for m in x)


def test_manifest_check(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_bytes(b"abc")
    good = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    m = tmp_path / "MANIFEST.sha256"
    m.write_text(f"{good}  a.txt\n")
    assert s.check_manifest(m) == 1
    m.write_text(f"{'0' * 64}  a.txt\n")
    with pytest.raises(s.Abort, match="mismatch"):
        s.check_manifest(m)
    m.write_text(f"{good}  b.txt\n")
    with pytest.raises(s.Abort, match="missing"):
        s.check_manifest(m)


def test_step1_guard_holds_as_carded() -> None:
    g = s.guard_holds(*s._load_step1())
    assert g["ok"] and g["every_seed_ok"] and g["figures"] == 16
    assert g["lowest"] == pytest.approx(0.735) and g["twice_best"] == pytest.approx(0.21)
    assert g["crit_own_max"] == s.CRIT_OWN_CARD
