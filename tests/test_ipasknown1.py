"""Offline tests of ip-asknown-1 (research/lib/ipasknown1.py): as-known dating of quarterly IP
issues, the JKP data rule, the panel fit and the multivariate surrogates, on synthetic data."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import ipasknown1 as ia  # type: ignore[import-not-found]  # noqa: E402

mi = ia.mi


def _q(y: int, q: int) -> int:
    return 4 * y + q - 1


def _issue(last_y: int, last_q: int, n: int = 8, scale: float = 1.0) -> dict[int, float]:
    """n quarters ending at (last_y, last_q), level 100 * 1.01 ** j (1% a quarter) * scale."""
    end = _q(last_y, last_q)
    return {j: scale * 100.0 * 1.01 ** (j - end + n) for j in range(end - n + 1, end + 1)}


def test_asknown_uses_newest_issue_known_at_entry() -> None:
    # Issue May 1990 holds data to 1989Q4 (lag 5); issue Aug 1990 to 1990Q1, other base.
    vint = {mi(1990, 5): _issue(1989, 4), mi(1990, 8): _issue(1990, 1, scale=2.0)}
    got = ia.asknown(vint, [mi(1990, 5), mi(1990, 7), mi(1990, 8)])
    # m = 1990-05: entry at the end of 1990-06, the May issue is known (v <= m).
    g, last_q, v = got[mi(1990, 5)]
    assert v == mi(1990, 5)
    assert last_q == _q(1989, 4)
    assert g == pytest.approx(400 * math.log(1.01))
    assert got[mi(1990, 7)][2] == mi(1990, 5)  # August issue not known before the end of 1990-09
    assert got[mi(1990, 8)][1] == _q(1990, 1)  # growth inside one issue: base change harmless
    assert got[mi(1990, 8)][0] == pytest.approx(400 * math.log(1.01))


def test_asknown_drops_skipped_and_stale_issues() -> None:
    vint = {mi(1990, 2): _issue(1989, 3), mi(1990, 11): _issue(1989, 4)}
    got = ia.asknown(vint, range(mi(1990, 2), mi(1990, 12)))
    assert mi(1990, 4) in got  # v = m - 2
    assert mi(1990, 5) not in got  # newest known issue older than m - 2
    # The November issue's newest quarter ends 1989-12, 11 months before: stale, dropped.
    assert mi(1990, 11) not in got


def test_last_print_takes_latest_issue() -> None:
    vint = {mi(1990, 5): _issue(1989, 4), mi(1990, 8): {**_issue(1990, 1), _q(1989, 4): 999.0}}
    lv = vint[mi(1990, 8)]
    want = 100 * math.log(999.0 / lv[_q(1988, 4)])
    assert ia.last_print(vint, _q(1989, 4)) == pytest.approx(want)
    assert ia.last_print(vint, _q(1985, 1)) is None


def _jkp_rows(loc: str, y: int, mth: int, days: int, n_stocks: int) -> list[dict[str, str]]:
    return [
        {
            "location": loc,
            "date": f"{y}-{mth:02d}-{d + 1:02d}",
            "ret": "0.01",
            "n_stocks": str(n_stocks),
        }
        for d in range(days)
    ]


def test_parse_jkp_data_rule() -> None:
    rows = (
        _jkp_rows("aaa", 1990, 1, 20, 12)
        + _jkp_rows("aaa", 1990, 2, 9, 50)  # too few days
        + _jkp_rows("aaa", 1990, 3, 20, 12)[:-1]
        + _jkp_rows("aaa", 1990, 3, 1, 9)  # one day under 10 stocks
        + _jkp_rows("bbb", 1990, 1, 20, 99)  # not asked for
    )
    out = ia.parse_jkp(rows, {"aaa"})
    assert set(out) == {"aaa"}
    assert set(out["aaa"]) == {mi(1990, 1)}
    assert out["aaa"][mi(1990, 1)][0] == pytest.approx(1.0)  # percent


def test_build_rows_outcome_and_controls() -> None:
    daily = {m: [1.0, -1.0] for m in range(mi(1990, 1), mi(1992, 1))}
    daily[mi(1991, 3)] = [2.0, 2.0]
    rows = ia.build_rows("X", daily, mi(1990, 11), mi(1991, 1))
    r = {x.m: x for x in rows}[mi(1991, 1)]
    # outcome months 1991-03 .. 1991-05: 8 + 2 + 2
    assert r.y == pytest.approx(math.log(12.0))
    assert r.ctrl["rv"] == pytest.approx(math.log(6.0))
    assert r.ctrl["rv12"] == pytest.approx(math.log(24.0))
    assert r.ctrl["c1"] == pytest.approx(100 * (1.01 * 0.99 - 1))
    assert r.ret3 == pytest.approx(100 * (1.02**2 - 1) + 2 * 100 * (1.01 * 0.99 - 1))
    assert {x.m for x in rows} == {mi(1990, 11), mi(1990, 12), mi(1991, 1)}


def test_fit_recovers_slope_and_shift() -> None:
    rng = np.random.default_rng(1)
    rows, dose = [], {}
    for c in ("A", "B", "C"):
        dose[c] = {m: float(rng.normal()) for m in range(0, 400)}
        for m in range(150, 400):
            ctrl = {k: float(rng.normal()) for k in ia.CTRL}
            y = 5.0 * (c == "B") - 0.3 * dose[c][m] + 0.5 * ctrl["rv"] + 0.1 * rng.normal()
            rows.append(ia.Row(c, m, y, ctrl, None, None, 0.0))
    b, t, n = ia.fit(rows, dose)
    assert b == pytest.approx(-0.3, abs=0.02) and t < -20 and n == 750
    b25, _, n25 = ia.fit(rows, dose, k=25)
    assert abs(b25) < 0.05 and n25 == 750
    bfe, _, _ = ia.fit(rows, dose, month_fe=True)
    assert bfe == pytest.approx(-0.3, abs=0.03)


def test_ranks_and_pass() -> None:
    assert ia.neg_rank(-3.0, [-1.0, 0.0, math.nan]) == 1
    assert ia.neg_rank(-1.0, [-2.0, -1.5, 0.0]) == 3
    assert ia.passes(-0.1, -2.1, 2, 1)
    assert not ia.passes(-0.1, -2.1, 3, 1)
    assert not ia.passes(-0.1, -2.1, 1, 3)
    assert ia.passes(-0.1, -2.1, 1, None)
    assert not ia.passes(0.1, -2.1, 1, 1)


def test_grid_matrix_fills_holes() -> None:
    d = {"A": {2: 1.0, 4: 3.0}, "B": {1: 5.0, 2: 6.0, 3: 7.0, 4: 8.0}}
    m = ia.grid_matrix(d, ["A", "B"], 1, 4)
    assert m[:, 0].tolist() == [1.0, 1.0, 1.0, 3.0]
    assert m[:, 1].tolist() == [5.0, 6.0, 7.0, 8.0]


def _two_series(n: int = 256) -> np.ndarray:
    rng = np.random.default_rng(3)
    e = rng.normal(size=(n, 2))
    x = np.zeros((n, 2))
    for i in range(1, n):
        x[i] = 0.9 * x[i - 1] + e[i]
    x[:, 1] = 0.7 * x[:, 0] + 0.3 * x[:, 1]
    return x


def test_mv_phase_keeps_spectra_and_cross_correlation() -> None:
    x = _two_series()
    s = ia.mv_phase(np.random.default_rng(5), x, 3)
    assert len(s) == 3
    for z in s:
        assert np.allclose(
            np.abs(np.fft.rfft(z - z.mean(0), axis=0)), np.abs(np.fft.rfft(x - x.mean(0), axis=0))
        )
        assert np.corrcoef(z.T)[0, 1] == pytest.approx(np.corrcoef(x.T)[0, 1], abs=1e-9)
        assert not np.allclose(z, x)


def test_mv_iaaft_keeps_values_and_roughly_cross_correlation() -> None:
    x = _two_series()
    s = ia.mv_iaaft(np.random.default_rng(5), x, 2)
    for z in s:
        for j in range(2):
            assert np.allclose(np.sort(z[:, j]), np.sort(x[:, j]))
        assert np.corrcoef(z.T)[0, 1] == pytest.approx(np.corrcoef(x.T)[0, 1], abs=0.1)


def test_touches() -> None:
    span = (mi(1987, 10), mi(1987, 12))
    assert ia.touches(mi(1987, 8), span)  # outcome 1987-10 .. 1987-12
    assert ia.touches(mi(1987, 10), span)  # outcome 1987-12 .. 1988-02
    assert not ia.touches(mi(1987, 5), span)  # outcome 1987-07 .. 1987-09
    assert not ia.touches(mi(1987, 11), span)  # outcome 1988-01 .. 1988-03
