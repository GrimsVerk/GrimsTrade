"""invest-rate-xc-1: offline tests on synthetic panels (no JST file)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import investratexc1 as ix  # type: ignore[import-not-found]  # noqa: E402

NONE: frozenset[int] = frozenset()


def test_dose_is_trailing_and_skips_war_years() -> None:
    iy = {t: 0.10 + 0.001 * (t - 1900) for t in range(1900, 1960)}
    d = ix.dose(iy, "GBR", NONE)
    # changing a later value never changes an earlier dose
    iy2 = dict(iy)
    iy2[1950] = 0.9
    d2 = ix.dose(iy2, "GBR", NONE)
    assert all(d[t] == d2[t] for t in d if t < 1950)
    # war years have no dose and stay out of later trailing means
    assert not any(1939 <= t <= 1945 or 1914 <= t <= 1918 for t in d)
    # 1946: the latest 10 kept years in 1931..1945 are 1931..1938 (8 values), so defined
    assert 1946 in d
    exp = 100 * (iy[1946] - np.mean([iy[u] for u in range(1931, 1939)]))
    assert d[1946] == pytest.approx(exp)


def test_dose_needs_eight_trailing_values() -> None:
    iy = {t: 0.2 for t in range(1950, 1960)}
    d = ix.dose(iy, "SWE", NONE)
    assert min(d) == 1958 and d[1958] == pytest.approx(0.0)


def _panel(b: float, seed: int = 1) -> tuple[ix.Panel, ix.Panel, ix.Panel]:
    rng = np.random.default_rng(seed)
    y: ix.Panel = {}
    d: ix.Panel = {}
    dp: ix.Panel = {}
    common = rng.normal(0, 0.15, 200)
    for j, c in enumerate(("AUS", "SWE", "USA", "GBR", "NOR", "DNK")):
        x = np.zeros(200)
        for k in range(1, 200):
            x[k] = 0.7 * x[k - 1] + rng.normal()
        d[c] = {1850 + k: float(x[k]) for k in range(200)}
        y[c] = {
            1850 + k: 0.01 * j + common[k] + b * x[k - 2] + rng.normal(0, 0.1)
            for k in range(2, 200)
        }
        dp[c] = {1850 + k: float(rng.uniform(0.02, 0.06)) for k in range(200)}
    return y, d, dp


def test_two_way_fit_recovers_a_planted_negative_slope() -> None:
    y, d, dp = _panel(-0.03)
    cs = sorted(y)
    ks = ix.keys(cs, y, d, dp, {})
    rows = ix.rows_of(ks, y, d, dp)
    f = ix.fit(rows)
    assert f.b == pytest.approx(-0.03, abs=0.01)
    assert f.t < -5
    # outcome years respect the card's window and the dropped war years
    assert min(t for _, t in ks) >= ix.FIRST and max(t for _, t in ks) <= ix.LAST
    assert not any(1914 <= t <= 1918 for _, t in ks)


def test_shift_drops_rows_without_a_shifted_dose_and_null_draws_refit() -> None:
    y, d, dp = _panel(0.0, seed=3)
    ks = ix.keys(sorted(y), y, d, dp, {})
    r0 = ix.rows_of(ks, y, d, dp)
    r44 = ix.rows_of(ks, y, d, dp, shift=44)
    assert len(r44) < len(r0)
    sur = ix.surrogates(r0, 20, seed=5)
    assert sur.shape == (len(r0), 20)
    # each surrogate keeps each country's own dose values (rank remap)
    c0 = [k for k, r in enumerate(r0) if r[0] == "AUS"]
    assert sorted(sur[c0, 0]) == pytest.approx(sorted(r0[k][3] for k in c0))
    t = ix.fit_many(r0, np.column_stack([[r[3] for r in r0]]))
    assert t[0] == pytest.approx(ix.fit(r0).t)


def test_verdict_conditions() -> None:
    good = ix.Fit(-0.01, -3.0, 500, 100)
    neg = ix.Fit(-0.01, -1.0, 200, 50)
    assert ix.verdict(good, 1, -2.5, 2.8, (neg, neg), neg) == (True, [])
    ok, miss = ix.verdict(good, 3, -2.5, 3.1, (neg, ix.Fit(0.01, 1.0, 200, 50)), neg)
    assert not ok and miss == ["calendar rank", "#284 shared-phase", "halves"]
    assert ix.verdict(ix.Fit(0.01, 2.5, 500, 100), 1, -2.0, 2.0, (neg, neg), neg)[1][:2] == [
        "sign",
        "t",
    ]


def test_power_matches_triage_table_and_interp_reproduces_points() -> None:
    assert ix.power(0.30, 200) == pytest.approx(0.77, abs=0.005)
    assert ix.power(0.15, 300) == pytest.approx(0.21, abs=0.005)
    assert ix.interp_power(0.297, 0.996, 0.37, 0.37) == pytest.approx(0.297, abs=1e-9)
    assert ix.interp_power(0.297, 0.996, 0.37, 0.74) == pytest.approx(0.996, abs=1e-9)
    assert ix.cap([("A", 1)] * 175, 0.75) == pytest.approx(25.0)
