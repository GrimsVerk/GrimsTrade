"""Offline tests for research/lib/wide37.py (W64 `country-reversal`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide37 as w  # type: ignore[import-not-found]  # noqa: E402


def _panel(n_m: int = 12, seed: int = 1, beta: float = 0.0) -> np.ndarray:
    """Years 1880-1977 x n_m markets of excess returns; relative part follows
    r(s) = beta * sum r(s-1..s-4) + noise."""
    rng = np.random.default_rng(seed)
    t = len(w.YEARS)
    rel = np.zeros((t, n_m))
    for s in range(t):
        past = rel[max(s - 4, 0) : s].sum(axis=0)
        rel[s] = beta * past + rng.normal(0, 0.2, n_m)
        rel[s] -= rel[s].mean()
    return rel + rng.normal(0.05, 0.15, (t, 1))


def test_relative_and_min_markets() -> None:
    e = np.full((len(w.YEARS), 7), np.nan)
    e[0, :] = np.arange(7.0)
    e[1, :5] = 1.0  # five markets: below the floor
    r = w.relative(e)
    assert abs(np.nansum(r[0])) < 1e-12
    assert np.isnan(r[1]).all()


def test_dose_sums_window_and_needs_every_year() -> None:
    r = np.ones((len(w.YEARS), 2))
    r[10, 1] = np.nan
    d = w.dose(r)
    assert np.isnan(d[3]).all()  # not enough history
    assert d[4, 0] == 4.0
    assert np.isnan(d[11:15, 1]).all() and d[15, 1] == 4.0
    assert d[11, 0] == 4.0


def test_rows_respect_outcome_span() -> None:
    rw = w.build(_panel())
    assert rw.year.min() == w.S0 and rw.year.max() == w.Y1
    assert len(rw.y) == (w.Y1 - w.S0 + 1) * 12


def test_fit_finds_planted_reversal_and_not_noise() -> None:
    b, t = w.fit(w.build(_panel(beta=-0.15, seed=3)))
    assert b < -0.08 and t < -3
    b0, t0 = w.fit(w.build(_panel(beta=0.0, seed=4)), market_fe=False)
    assert abs(t0) < 3


def test_book_goes_long_the_losers() -> None:
    years = np.array([1900] * 6)
    rw = w.Rows(years, np.arange(6), np.array([1, 2, 3, 4, 5, 6.0]), np.array([6, 5, 4, 3, 2, 1.0]))
    yb, b, _ = w.book(rw)
    assert list(yb) == [1900]
    assert b[0] == (5.5 - 1.5)


def test_book_turnover() -> None:
    years = np.array([1900] * 6 + [1901] * 6)
    mk = np.tile(np.arange(6), 2)
    d = np.array([1, 2, 3, 4, 5, 6, 6, 5, 4, 3, 2, 1.0])
    _, _, turn = w.book(w.Rows(years, mk, np.zeros(12), d))
    assert turn == 1.0


def test_permute_keeps_cross_sections() -> None:
    e = _panel()
    p = w.permute(e, np.random.default_rng(0))
    assert sorted(map(tuple, np.round(p, 12))) == sorted(map(tuple, np.round(e, 12)))


def test_block_bootstrap_deterministic_and_sane() -> None:
    b = np.random.default_rng(5).normal(0.02, 0.1, 80)
    z1, se1 = w.block_boot_z(b, n=2000, seed=1)
    z2, se2 = w.block_boot_z(b, n=2000, seed=1)
    assert (z1, se1) == (z2, se2)
    assert 0.5 * 0.1 / math.sqrt(80) < se1 < 2 * 0.1 / math.sqrt(80)


def test_pct_and_nw_t() -> None:
    assert w.pct(0.0, np.array([-1.0, 1.0, np.nan, 2.0, -2.0])) == 50.0
    v = np.random.default_rng(2).normal(1.0, 0.1, 200)
    assert w.nw_t(v) > 50


def test_fama_macbeth_sign() -> None:
    yb, fb = w.fama_macbeth(w.build(_panel(beta=-0.15, seed=3)))
    assert yb < 0 and fb < -2


def test_permute_kept_leaves_empty_years_in_place() -> None:
    e = _panel()
    e[34:39] = np.nan  # 1914-1918
    p = w.permute_kept(e, np.random.default_rng(0))
    assert np.isnan(p[34:39]).all()
    assert np.isfinite(p[:34]).all() and np.isfinite(p[39:]).all()
    assert sorted(map(tuple, np.round(p[np.isfinite(p).any(axis=1)], 12))) == sorted(
        map(tuple, np.round(e[np.isfinite(e).any(axis=1)], 12))
    )
