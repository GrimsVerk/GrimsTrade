"""drought-uk-short-1 step 2 (gate W132): the pure parts, offline and synthetic."""

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
s: Any = importlib.import_module("droughtukshort1step2")


def _nw_t(x: np.ndarray, y: np.ndarray, lags: int) -> tuple[float, float]:
    """Textbook OLS slope with a Bartlett Newey-West SE, no small-sample factor."""
    xc, yc = x - x.mean(), y - y.mean()
    b = (xc @ yc) / (xc @ xc)
    u = xc * (yc - b * xc)
    v = u @ u
    for k in range(1, lags + 1):
        v += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k])
    return float(b), float(b * (xc @ xc) / np.sqrt(v))


def test_gate_t_is_ols_slope_with_bartlett_nw() -> None:
    rng = np.random.default_rng(1)
    x = rng.standard_normal(300)
    y = 0.2 * x + rng.standard_normal(300) + 5.0
    for lags in (3, 12):
        b, t = s.gate_t(x, y, lags)
        b0, t0 = _nw_t(x, y, lags)
        assert b == pytest.approx(b0, rel=1e-12) and t == pytest.approx(t0, rel=1e-10)


def test_verdict_words_and_boundaries() -> None:
    assert s.verdict(-3.5, 3.4) == s.PASS
    assert s.verdict(-3.4, 3.4) == s.PASS
    assert s.verdict(-3.39, 3.4) == s.FAIL
    assert s.verdict(-0.0001, 3.4) == s.FAIL
    assert s.verdict(0.0, 3.4) == s.FAIL_SIGN
    assert s.PASS.startswith("Kill-only pass (re-test of W32;")
    assert s.FAIL == "Fail: W32 stays dead"
    assert s.FAIL_SIGN == "Fail, wrong sign: W32 stays dead"


def test_critical_takes_the_largest_term() -> None:
    c = s.critical(3.209, 3.311, 3.05)
    assert c["c"] == 3.311 and c["binding"] == "own"
    c = s.critical(3.209, 3.311, 3.6)
    assert c["c"] == 3.6 and c["binding"] == "boot"
    assert s.z_bar(150) == pytest.approx(3.209, abs=5e-4)


def test_hash_check_aborts_on_mismatch_or_missing(tmp_path: Path) -> None:
    p = tmp_path / "f.txt"
    p.write_bytes(b"abc")
    good = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert s.check_hashes({"f": (p, good)}) == {"f": "ok"}
    with pytest.raises(s.Abort, match="mismatch"):
        s.check_hashes({"f": (p, "0" * 64)})
    with pytest.raises(s.Abort, match="missing"):
        s.check_hashes({"g": (tmp_path / "nope", good)})


def test_outcome_scales_by_the_volatility_two_months_earlier() -> None:
    rB = {10: 0.02, 11: -0.01, 12: 0.03}
    sd = {8: 0.01, 9: 0.02}
    assert s.outcome(rB, sd) == {10: pytest.approx(2.0), 11: pytest.approx(-0.5)}


def test_rows_use_dose_two_months_back_and_drop_missing() -> None:
    d1 = {m: float(m) for m in range(0, 20)}
    yout = {m: 1.0 for m in range(2, 22) if m != 7}
    ms, P, y = s.rows(d1, yout, 5, 21)
    assert 7 not in ms and list(P) == [float(m - 2) for m in ms]
    assert ms[-1] == 21  # D1(19) exists
    assert s.lost_months(ms, 5, 21) == ["0-08"]


def test_bootstrap_is_seeded_and_keeps_the_position_fixed() -> None:
    rng = np.random.default_rng(3)
    P, y = rng.standard_normal(80), rng.standard_normal(80)
    a = s.boot_t(P, y, chunks=2, per=40)
    b = s.boot_t(P, y, chunks=2, per=40)
    assert a.shape == (80,) and np.array_equal(a, b)
    assert np.isfinite(a).all()
    q = np.sort(-a)
    assert q[-2] <= s.boot_crit(a, 150) <= q[-1]


def test_step1_guard_holds_as_carded() -> None:
    g = s.guard_holds(s._load_step1())
    assert g["ok"] and g["every_seed_ok"]
    assert g["guard_binding"] == pytest.approx(0.7995) and g["twice_best"] == pytest.approx(0.012)
    assert g["crit_own_max"] == s.CRIT_OWN_CARD
