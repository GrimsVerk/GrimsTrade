"""Offline tests of wide-56's TIC parser and W89 dose (research/lib/wide56.py)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide56 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def _row(code: str, ym: str, vals: list[float]) -> str:
    return "\t".join(["Grand Total", code, ym, *[f'"{v:,.0f}"' for v in vals]]) + "\r\n"


def test_parse_tic_reads_one_code_and_columns() -> None:
    lines = [
        "header\tline\r\n",
        _row("99996", "2001-02", [float(i) for i in range(1, 13)]),
        _row("19992", "2001-02", [9.0] * 12),
        _row("99996", "2001-01", [1000.0 * i for i in range(1, 13)]),
    ]
    f = w.parse_tic(lines)
    assert sorted(f) == [mi(2001, 1), mi(2001, 2)]
    assert f[mi(2001, 2)][4] == 4.0 and f[mi(2001, 2)][10] == 10.0
    assert f[mi(2001, 1)][12] == 12000.0  # thousands separators


def test_dose_uses_three_months_ending_two_before() -> None:
    net = {mi(2000, k): float(k) for k in range(1, 13)}
    gross = {mi(2000, k): 10.0 for k in range(1, 13)}
    d = w.dose(net, gross)
    m = mi(2000, 10)  # flow months 2000-06 .. 2000-08
    assert d[m] == pytest.approx((6 + 7 + 8) / 30)
    assert min(d) == mi(2000, 5) and max(d) == mi(2001, 2)
    one = w.dose(net, gross, window=1)
    assert one[m] == pytest.approx(8 / 10)
    sc = w.dose(net, gross, scale_window=12)
    assert min(sc) == mi(2001, 2) and sc[mi(2001, 2)] == pytest.approx((10 + 11 + 12) / 30)


def test_net_gross_sign_and_month_end() -> None:
    f = {mi(2001, 1): {n: float(n) for n in range(1, 13)}}
    net, gross = w.net_gross(f, 6, 12, sign=-1)
    assert net[mi(2001, 1)] == 6.0 and gross[mi(2001, 1)] == 18.0
    assert w.month_end(mi(2001, 12)) == date(2001, 12, 31)
    assert w.month_end(mi(2000, 2)) == date(2000, 2, 29)


def test_passes_rule() -> None:
    assert w.passes(0.1, 2.1, 1, 2)
    assert not w.passes(0.1, 2.1, 3, 1)
    assert not w.passes(-0.1, 2.1, 1, None)
    assert w.passes(0.1, 2.0, 2, None)
