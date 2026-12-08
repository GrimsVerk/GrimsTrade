"""Offline tests of money-asknown-1's vintage parser and as-known doses
(research/lib/moneyasknown1.py), on synthetic sheets laid out like the Dallas Fed money files."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import moneyasknown1 as ma  # type: ignore[import-not-found]  # noqa: E402

# Issue dates as plain numbers: 100 * year + month, decoded by _ym (the real run uses xlrd).


def _ym(d: float) -> tuple[int, int]:
    return int(d) // 100, int(d) % 100


def _grid(issues: dict[int, dict[tuple[int, int], object]]) -> list[list[object]]:
    """Title rows, the date row, then quarterly rows 1960Q1..1966Q4; one column per issue."""
    cols = sorted(issues)
    quarters = [(y, q) for y in range(1960, 1967) for q in (1, 2, 3, 4)]
    pad: list[object] = [""] * len(cols)
    grid: list[list[object]] = [
        ["XX", "", "", "", "Money Supply", *pad[1:]],
        ["Indicator Title/Source", "", "", "", "orig.", *pad[1:]],
        ["Time", "Q", "Y", "", *pad],
        ["", "", "", "", *[float(c) for c in cols]],
    ]
    for y, q in quarters:
        grid.append(["", float(q), float(y), "."] + [issues[c].get((y, q), ".") for c in cols])
    return grid


def test_parse_sheet_reads_issue_dates_quarters_and_skips_missing() -> None:
    grid = _grid(
        {
            196305: {(1961, 4): 100.0, (1962, 4): 110.0, (1962, 3): "."},
            196308: {(1962, 4): 111.0, (1963, 1): 0.0},
        }
    )
    v = ma.parse_sheet(grid, _ym)
    assert set(v) == {ma.mi(1963, 5), ma.mi(1963, 8)}
    assert v[ma.mi(1963, 5)] == {ma.qi(1961, 4): 100.0, ma.qi(1962, 4): 110.0}
    assert v[ma.mi(1963, 8)] == {ma.qi(1962, 4): 111.0}  # zero and '.' are missing


def test_parse_sheet_skips_undated_and_empty_columns() -> None:
    grid = _grid({196305: {(1961, 4): 1.0}, 196308: {}})
    grid[3][4] = ""  # the first issue loses its date
    v = ma.parse_sheet(grid, _ym)
    assert v == {}  # undated column skipped, the dated one is empty


def test_first_and_last_print_never_mix_issues() -> None:
    # Issue 1 holds both Q4s in one unit; issue 2 switches to another unit (x1000) and revises.
    v = {
        ma.mi(1963, 5): {ma.qi(1961, 4): 100.0, ma.qi(1962, 4): 110.0},
        ma.mi(1964, 5): {ma.qi(1962, 4): 0.112, ma.qi(1963, 4): 0.120, ma.qi(1961, 4): 0.1},
    }
    first = ma.q4_growth(v)
    last = ma.q4_growth(v, last=True)
    assert first[1962] == pytest.approx((100 * math.log(1.1), ma.mi(1963, 5)))
    assert last[1962] == pytest.approx((100 * math.log(1.12), ma.mi(1964, 5)))
    assert first[1963] == pytest.approx((100 * math.log(0.120 / 0.112), ma.mi(1964, 5)))


def _prints(rate: float = 5.0, late: int | None = None) -> dict[int, tuple[float, int]]:
    """g = rate for 1950..1969 printed in May of t+1; year 1969 = 2 * rate; `late` printed 2
    years late."""
    out = {t: (rate, ma.mi(t + 1, 5)) for t in range(1950, 1970)}
    out[1969] = (2 * rate, ma.mi(1970, 5))
    if late is not None:
        out[late] = (rate, ma.mi(late + 2, 5))
    return out


def test_demean_and_asknown_dating() -> None:
    d = ma.demean(_prints())
    assert d[1969] == pytest.approx(5.0)
    assert d[1960] == pytest.approx(0.0)
    assert 1957 not in d  # only 7 trailing years
    late = ma.demean(_prints(late=1965))
    assert 1965 not in late  # printed after November of t+1: not known in time
    assert ma.demean(_prints(late=1965), asknown=False)[1965] == pytest.approx(0.0)


def test_demean_trailing_values_must_be_printed_no_later() -> None:
    g = {t: (1.0, ma.mi(t + 1, 2)) for t in range(1950, 1961)}
    g[1958] = (1.0, ma.mi(1962, 2))  # printed after 1960's own print (1961-02)
    g[1959] = (1.0, ma.mi(1962, 2))
    g[1960] = (3.0, ma.mi(1961, 2))
    assert ma.demean(g)[1960] == pytest.approx(2.0)  # 1950..1957: 8 of 10, enough
    g[1957] = (1.0, ma.mi(1962, 2))
    assert 1960 not in ma.demean(g)  # 7 printed in time
    assert ma.demean(g, asknown=False)[1960] == pytest.approx(2.0)


def test_demean_drops_hyperinflation_years() -> None:
    d = ma.demean(_prints(), hyper=frozenset({1968}))
    assert 1968 not in d and 1969 not in d


def test_zclip_and_feed() -> None:
    z = ma.zclip({t: float(t == 2000) * 100.0 for t in range(1980, 2001)})
    assert z[2000] == ma.CLIP
    assert abs(sum(v for t, v in z.items() if t < 2000)) > 0
    f = ma.feed({"AAA": {1970: 1.5}})
    assert f == {"AAA": {1971: -1.5}}
    assert ma.zclip({1: 1.0, 2: 1.0, 3: 1.0}) == {}


def test_fresh_dose_uses_newest_issue_known_in_time() -> None:
    vint = {
        ma.mi(1971, 8): {ma.qi(1970, 2): 100.0, ma.qi(1971, 2): 110.0},
        ma.mi(1971, 11): {ma.qi(1970, 3): 100.0, ma.qi(1971, 3): 120.0},
        ma.mi(1972, 2): {ma.qi(1970, 4): 100.0, ma.qi(1971, 4): 200.0},  # too late for t = 1970
    }
    g1 = {t: (10.0, ma.mi(t + 1, 5)) for t in range(1955, 1971)}
    d = ma.fresh_dose(vint, g1)
    assert d[1970] == pytest.approx(100 * math.log(1.2) - 10.0)


def test_mean_pair_corr_and_corr_common() -> None:
    a = {"A": {t: float(t % 3) for t in range(20)}, "B": {t: float(t % 3) for t in range(20)}}
    rho, n = ma.mean_pair_corr(a)
    assert n == 1 and rho == pytest.approx(1.0)
    pooled, med, cells = ma.corr_common(a, {"A": {t: -float(t % 3) for t in range(20)}})
    assert pooled == pytest.approx(-1.0) and med == pytest.approx(-1.0) and cells == 20
