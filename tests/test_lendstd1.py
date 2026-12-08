"""Offline tests for research/lib/lendstd1.py (lending-standards-1): synthetic data only."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import lendstd1 as ls  # type: ignore[import-not-found]  # noqa: E402


def test_conservative_date_is_end_of_month_after_quarter() -> None:
    assert ls.conservative_date(ls.qi(1990, 2)) == date(1990, 7, 31)
    assert ls.conservative_date(ls.qi(1996, 4)) == date(1997, 1, 31)


def _page(title: str, due: str | None, upd: str | None) -> str:
    body = "<html><head><title>" + title + "</title></head><body>"
    if due:
        body += f"<p>responses were due by {due}.</p>"
    if upd:
        body += f"<p>Last update: {upd}</p>"
    return body + "</body></html>"


def test_fed_page_rules() -> None:
    p = ls.fed_page(
        _page(
            "FRB: Senior Loan Officer Survey: October 2013", "October 15, 2013", "November 4, 2013"
        )
    )
    assert (p.survey_q, p.d, p.rule) == (ls.qi(2013, 4), date(2013, 11, 4), "update")
    late = ls.fed_page(_page("Survey - April 2017 Survey", "April 10, 2017", "May 8, 2019"))
    assert late.rule == "due+60" and late.d == date(2017, 6, 9)
    none = ls.fed_page(_page("Survey: May 1997", None, None))
    assert none.rule == "quarter" and none.d == ls.conservative_date(ls.qi(1997, 2))


def test_fed_dates_take_the_later_survey_of_a_quarter() -> None:
    a = ls.fed_page(_page("Survey: August 1998", "August 1, 1998", "August 20, 1998"))
    b = ls.fed_page(_page("Survey: September 1998", "September 20, 1998", "October 9, 1998"))
    assert ls.fed_dates([a, b])[ls.qi(1998, 3)][0] == date(1998, 10, 9)


def test_boj_release_list_parse() -> None:
    html = (
        "<table><tr><th>Date</th><th>Detail</th></tr>"
        "<tr><td>Oct. 22, 2026</td><td>October 2026</td></tr>"
        "<tr><td>July 17, 2026</td><td>July 2026</td></tr>"
        "<tr><td>Sept. 30, 2001</td><td>September 2001</td></tr></table>"
    )
    out = ls.boj_release_dates(html)
    assert out[0] == (date(2001, 9, 30), ls.mi(2001, 9))
    assert out[-1] == (date(2026, 10, 22), ls.mi(2026, 10))


def _rows(n: int = 40, seed: int = 0) -> tuple[ls.Rows, dict[int, dict[int, float]]]:
    rng = np.random.default_rng(seed)
    dose: dict[int, dict[int, float]] = {0: {}, 1: {}}
    rel: dict[int, dict[int, tuple[date, str]]] = {0: {}, 1: {}}
    ret: dict[int, dict[int, float]] = {0: {}, 1: {}}
    sq: dict[int, dict[int, float]] = {0: {}, 1: {}}
    q0 = ls.qi(2000, 1)
    for c in (0, 1):
        for i in range(-60, n):
            q = q0 + i
            dose[c][q] = float(rng.normal())
            y, qq = divmod(q, 4)
            rel[c][q] = (date(y, 3 * qq + 2, 10), "t")
        for k in range(ls.mi(1984, 1), ls.mi(2012, 12)):
            ret[c][k] = float(rng.normal())
            sq[c][k] = 1.0 + float(rng.random())
    first = {0: q0, 1: q0 + 4}
    rw = ls.build_rows(dose, rel, ret, sq, first, ls.mi(2012, 12))
    return rw, dose


def test_build_rows_window_after_release_month() -> None:
    rw, _ = _rows()
    i = 0
    d = rw.rel[i]
    assert d == date(2000, 2, 10)
    assert rw.slot[0] == ls.qi(2000, 1)
    assert (rw.country == 1).sum() == (rw.country == 0).sum() - 4


def test_dk_var_matches_hc0_with_zero_lags() -> None:
    rng = np.random.default_rng(1)
    X = np.column_stack([rng.normal(size=50), np.ones(50)])
    e = rng.normal(size=50)
    v = ls.dk_var(X, e, np.arange(50), 0, 0)
    inv = np.linalg.inv(X.T @ X)
    hc0 = inv @ (X.T * e**2) @ X @ inv
    assert math.isclose(v, hc0[0, 0], rel_tol=1e-12)


def test_dk_sums_scores_within_a_slot() -> None:
    X = np.ones((4, 1))
    e = np.array([1.0, 1.0, -1.0, -1.0])
    # two rows in each of two slots: scores 2 and -2, V = 8, (X'X)^-1 = 1/4
    assert math.isclose(ls.dk_var(X, e, np.array([0, 0, 1, 1]), 0, 0), 8 / 16)


def test_fit_recovers_a_planted_slope_and_calendars_shift_jointly() -> None:
    rw, dose = _rows(80)
    x = ls.scale(rw, rw.x)
    rw.y = -2.0 * x + 0.1 * np.random.default_rng(2).normal(size=len(x))
    b, t = ls.fit(rw, x)
    assert b < -1.9 and t < -10
    sh = ls.shifted_dose(rw, dose, 8)
    assert sh[0] == dose[int(rw.country[0])][int(rw.slot[0]) - 8]
    ts = ls.calendars(rw, dose, (8, 9, 10))
    assert ls.rank_low(t, ts) == 1


def test_boot_sources_joint_inside_shared_range() -> None:
    rng = np.random.default_rng(3)
    slots = np.arange(100, 160)
    src = ls.boot_sources(rng, slots, 120)
    assert set(src) == set(range(100, 160))
    for t, s in src.items():
        if t >= 120:
            assert s >= 120
    # blocks are consecutive (circular) runs of 4
    assert all(src[t + 1] in (src[t] + 1, 120, 100) for t in range(120, 123))


def test_bootstrap_is_deterministic_and_centred() -> None:
    rw, _ = _rows(60)
    x = ls.scale(rw, rw.x)
    a = ls.bootstrap(rw, x, n=50, seed=7)
    b = ls.bootstrap(rw, x, n=50, seed=7)
    assert np.array_equal(a, b)
    assert abs(float(np.median(a))) < 1.0
