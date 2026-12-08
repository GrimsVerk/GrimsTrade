"""Offline tests of wide-58's doses (research/lib/wide58.py): W95 `vault-flow`, W96 `wage-cover`."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide58 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402

HEAD = "DATAFLOW,COUNTRY,INDICATOR,UNIT,FREQUENCY,TIME_PERIOD,OBS_VALUE,SCALE\n"


def test_parse_pubb_keeps_monthly_part_and_cut() -> None:
    text = HEAD + "".join(
        f"x,G001,RGV_REVS,FTO,M,{p},{v},6\n"
        for p, v in (("1956-M12", 1.0), ("1957-M01", 2.0), ("2025-M08", 3.0), ("2025-M09", 4.0))
    )
    h = w.parse_pubb(text)
    assert h == {mi(1957, 1): 2.0, mi(2025, 8): 3.0}


def test_vault_dose_newest_month_three_old() -> None:
    h = {mi(2000, 1) + i: math.exp(0.01 * i) for i in range(60)}
    d = w.vault_dose(h)
    m = mi(2002, 6)
    assert d[m] == pytest.approx(0.12)  # ln H(m-3) - ln H(m-15)
    assert min(d) == mi(2000, 1) + 15
    assert w.vault_dose(h, newest=2, span=3)[m] == pytest.approx(0.03)


def test_wage_dose_uses_only_past_months() -> None:
    share = {mi(1990, 1) + i: math.exp(0.001 * i) for i in range(200)}
    d = w.wage_dose(share, window=120)
    m = mi(1990, 1) + 150
    # ln s(m-1) = 0.149; mean over m-120 .. m-1 = 0.001 * (30 + 149) / 2
    assert d[m] == pytest.approx(0.149 - 0.001 * 179 / 2)
    assert min(d) == mi(1990, 1) + 120
    share2 = dict(share)
    share2[m] = 99.0  # month m itself must not move D(m)
    assert w.wage_dose(share2, window=120)[m] == pytest.approx(d[m])
    assert w.wage_level(share)[m] == pytest.approx(0.149)
    assert w.wage_change(share)[m] == pytest.approx(0.012)


def test_lshare_dose_quarter_known_three_months_before_entry() -> None:
    q = {date(1990 + i // 4, 1 + 3 * (i % 4), 1): math.exp(0.01 * i) for i in range(60)}
    d = w.lshare_dose(q)
    # m = 2001-05: entry at the end of 2001-06; latest quarter ending <= 2001-03 is 2001Q1 (i 44)
    m = mi(2001, 5)
    assert d[m] == pytest.approx(0.44 - 0.01 * (5 + 44) / 2)
    assert d[mi(2001, 4)] == pytest.approx(0.43 - 0.01 * (4 + 43) / 2)


def test_keep_window_and_drop() -> None:
    rows: dict[int, tuple[float, dict[str, float]]] = {k: (0.0, {}) for k in range(10)}
    assert sorted(w.keep(rows, 2, 7, (4, 5))) == [2, 3, 6, 7]
