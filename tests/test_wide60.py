"""Offline tests of wide-60's doses (research/lib/wide60.py): W99 `bank-safe-share`, W100
`noncore-funding`."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide60 as w  # type: ignore[import-not-found]  # noqa: E402
import wide60_fetch as wf  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_shares() -> None:
    assert w.safe_share(
        {"H.8 B1003NCBAM": 30.0, "H.8 B1002NCBAM": 40.0, "H.8 B1020NCBAM": 60.0}
    ) == pytest.approx(0.3)
    assert w.all_sec_share(
        {"H.8 B1003NCBAM": 30.0, "H.8 B1002NCBAM": 40.0, "H.8 B1020NCBAM": 60.0}
    ) == pytest.approx(0.4)
    v = {"H.8 B1072NCBAM": 10.0, "H.8 B1058NCBAM": 90.0, "H.8 B3094NCBAM": 10_000.0}  # millions
    assert w.noncore_share(v) == pytest.approx(0.2)
    assert w.ltd_share(v) == pytest.approx(1 / 9)
    assert w.safe_share({"H.8 B1003NCBAM": 1.0}) is None


def test_gap_dose_uses_current_month_and_previous_ten_years() -> None:
    x = {m: math.exp(0.001 * m) for m in range(mi(1950, 1), mi(1970, 1))}
    d = w.gap_dose(x, last=mi(1969, 12))
    assert min(d) == mi(1960, 1)  # the first month with 120 earlier months
    m = mi(1965, 3)
    # ln x(m) minus the mean of ln x over m-120 .. m-1 = 0.001 * 60.5
    assert d[m] == pytest.approx(0.001 * 60.5)
    x.pop(mi(1962, 6))
    d2 = w.gap_dose(x, last=mi(1969, 12))
    assert mi(1962, 6) not in d2 and mi(1965, 3) not in d2 and mi(1972, 7) not in d2


def test_parse_p8v_and_asknown_take_vintage_of_next_month() -> None:
    months = [(1990 + i // 12, i % 12 + 1) for i in range(12 * 12)]
    head = "observation_date,A_20011031,B_20011031,A_20011130,B_20011130"
    lines = [head]
    for y, mo in months:
        ref = mi(y, mo)
        a_oct = "" if ref > mi(2001, 9) else f"{math.exp(0.002 * ref):.10f}"
        a_nov = "" if ref > mi(2001, 10) else f"{math.exp(0.002 * ref + 0.1):.10f}"
        b = "1.0" if ref <= mi(2001, 10) else ""
        lines.append(f"{y}-{mo:02d}-01,{a_oct},{b},{a_nov},{b}")
    v = w.parse_p8v("\n".join(lines))
    assert set(v) == {"A", "B"}
    assert max(v["A"][mi(2001, 10)]) == mi(2001, 9)
    assert max(v["A"][mi(2001, 11)]) == mi(2001, 10)

    def ratio(p: dict[str, float]) -> float | None:
        return p["A"] / p["B"]

    ak = w.asknown(v, ratio, first=mi(2001, 9), last=mi(2001, 10))
    # row 2001-09 reads the vintage dated 2001-10-31 (newest month 2001-09); row 2001-10 reads
    # the 2001-11-30 vintage; both a log-linear series: gap = 0.002 * 60.5
    assert ak[mi(2001, 9)] == pytest.approx(0.002 * 60.5)
    assert ak[mi(2001, 10)] == pytest.approx(0.002 * 60.5)


def test_vintage_dates_are_month_ends() -> None:
    d = wf.vintage_dates((2000, 1), (2000, 3))
    assert d == ["2000-01-31", "2000-02-29", "2000-03-31"]
    assert len(wf.vintage_dates()) == 309
    assert [len(b) for b in wf.batches(wf.vintage_dates())][:2] == [12, 12]
