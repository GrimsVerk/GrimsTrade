"""Offline tests of money-growth-1's doses (research/lib/moneygrowth1.py): W106 `money-growth`
(real-time M2 vintages) and R106 (JST broad money)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import moneygrowth1 as mg  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def _series(
    first: int, last: int, rate: float = 0.005, bump: int | None = None
) -> dict[int, float]:
    """Levels growing at `rate` a month; from `bump` on, at 2 * rate."""
    out, x = {}, 100.0
    for j in range(first, last + 1):
        out[j] = x
        x *= math.exp(2 * rate if bump is not None and j >= bump else rate)
    return out


def test_vintage_labels() -> None:
    assert mg.vintage_q("M273Q1") == 4 * 1973
    assert mg.vintage_q("M226Q4") == 4 * 2026 + 3
    assert mg.vintage_q("DATE") is None
    assert mg.vintage_q("rinvbf73Q1") is None


def test_parse_vintages_drops_empty_and_blank() -> None:
    rows = [
        ["DATE", "M265Q4", "M273Q1"],
        ["1959:01", None, 280.5],
        ["1959:02", float("nan"), 281.0],
        ["junk", 1.0, 2.0],
    ]
    v = mg.parse_vintages(rows)
    assert list(v) == [4 * 1973]
    assert v[4 * 1973] == {mi(1959, 1): 280.5, mi(1959, 2): 281.0}


def test_gap_constant_growth_is_zero_and_needs_window() -> None:
    lv = _series(mi(1959, 1), mi(1973, 1))
    last = mi(1973, 1)
    assert mg.growth(lv, last) == pytest.approx(6.0)  # 12 x 0.5% in percent
    assert mg.gap_at(lv, last) == pytest.approx(0.0, abs=1e-9)
    # needs levels back to last - 132
    assert mg.gap_at(lv, mi(1959, 1) + 131) is None
    assert mg.gap_at(lv, mi(1959, 1) + 132) is not None


def test_gap_sign_after_acceleration() -> None:
    lv = _series(mi(1959, 1), mi(1980, 1), bump=mi(1979, 2))
    assert mg.gap_at(lv, mi(1980, 1)) > 0  # growth above its own past ten years


def test_asknown_uses_vintage_dated_by_mid_next_month_and_falls_back() -> None:
    v1 = 4 * 1980 + 3  # 1980Q4, dated mid-November 1980
    v2 = 4 * 1981  # 1981Q1, dated mid-February 1981, short history
    v3 = 4 * 1981 + 2  # 1981Q3, dated mid-August 1981
    vint = {
        v1: _series(mi(1959, 1), mi(1980, 10)),
        v2: _series(mi(1977, 1), mi(1981, 1), bump=mi(1980, 1)),
        v3: _series(mi(1959, 1), mi(1981, 7), bump=mi(1981, 1)),
    }
    d = mg.asknown_dose(vint, last_dose=mi(1981, 9))
    assert min(d) == mi(1980, 10)  # row m uses vintages dated <= mid of m+1
    # rows Jan .. Jun 1981 would use 1981Q1 (no window): they fall back to 1980Q4
    assert d[mi(1981, 1)] == pytest.approx(d[mi(1980, 10)])
    assert d[mi(1981, 6)] == pytest.approx(d[mi(1980, 10)])
    assert d[mi(1981, 7)] > 0.5  # 1981Q3 sees the acceleration
    raw = mg.asknown_dose(vint, raw=True, last_dose=mi(1981, 9))
    assert raw[mi(1980, 10)] == pytest.approx(6.0)


def test_asknown_rejects_stale_vintage() -> None:
    v = 4 * 1990  # dated mid-February 1990
    vint = {v: _series(mi(1959, 1), mi(1989, 10))}  # ends 4 months before
    assert mg.asknown_dose(vint, last_dose=mi(1990, 6)) == {}


def test_today_dose() -> None:
    lv = _series(mi(1959, 1), mi(2000, 1))
    d = mg.today_dose(lv, last_dose=mi(1999, 12))
    assert min(d) == mi(1959, 1) + 132 and max(d) == mi(1999, 12)


def test_jst_dose_skips_us_and_hyper_years_and_clips() -> None:
    years = range(1870, 2021)
    money = {
        "USA": {t: 1.05 ** (t - 1870) for t in years},
        "DEU": {t: 1.05 ** (t - 1870) * (1 + 0.01 * ((t * 7) % 5)) for t in years},
    }
    money["DEU"][1923] *= 1e6  # hyperinflation spike
    cpi = {"DEU": {t: (1e6 if t >= 1923 else 1.0) for t in years}}
    d = mg.jst_money_dose(money, cpi)
    assert set(d) == {"DEU"}
    assert 1923 not in d["DEU"] and 1924 not in d["DEU"] and 1925 in d["DEU"]
    assert max(abs(v) for v in d["DEU"].values()) <= mg.CLIP
    z = mg.lag_neg(d)
    t0 = min(d["DEU"])
    assert z["DEU"][t0 + 1] == pytest.approx(-d["DEU"][t0])


def test_flip_signs() -> None:
    assert mg.flip_signs("b +0.0123, t -1.50, rows 900") == "b -0.0123, t +1.50, rows 900"
    assert mg.flip_signs("on y(t) b -0.1 t +2.0") == "on y(t) b +0.1 t -2.0"
