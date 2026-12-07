"""Offline tests for lane wide-54 (gate W88 `dealer-cushion`)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide54 as w54  # type: ignore[import-not-found]  # noqa: E402


def _row(code: str, d: str, dea: tuple[int, int], am: tuple[int, int], oi: int) -> dict[str, str]:
    return {
        "CFTC_Contract_Market_Code": code,
        "Report_Date_as_YYYY-MM-DD": d,
        "Lev_Money_Positions_Long_All": "0",
        "Lev_Money_Positions_Short_All": "0",
        "Dealer_Positions_Long_All": str(dea[0]),
        "Dealer_Positions_Short_All": str(dea[1]),
        "Asset_Mgr_Positions_Long_All": str(am[0]),
        "Asset_Mgr_Positions_Short_All": str(am[1]),
        "Open_Interest_All": str(oi),
    }


def test_dealer_and_asset_manager_net_shares_of_the_e_mini() -> None:
    rows = [
        _row(w54.ES, "2012-01-10", (30, 10), (5, 25), 100),
        _row(w54.ES, "1/17/2012 12:00:00 AM", (10, 50), (60, 10), 200),
        _row(w54.ES, "2013-10-08", (1, 2), (1, 2), 10),  # shutdown window
        _row(w54.NQ, "2012-01-10", (9, 0), (0, 0), 10),  # other market
    ]
    pos = w54.parse_tff(rows, (w54.ES,))
    assert sorted(pos[w54.ES]) == [date(2012, 1, 10), date(2012, 1, 17)]
    dea, when = w54.w.net_share(pos, (w54.ES,), group="dea")
    am, _ = w54.w.net_share(pos, (w54.ES,), group="am")
    k1, k2 = w54.w.wk(date(2012, 1, 10)), w54.w.wk(date(2012, 1, 17))
    assert math.isclose(dea[k1], 0.2) and math.isclose(dea[k2], -0.2)
    assert math.isclose(am[k1], -0.2) and math.isclose(am[k2], 0.25)
    assert when[k2] == date(2012, 1, 17)


def test_gate_rows_start_after_the_longest_shift_inside_the_series() -> None:
    first_report = date(2006, 6, 13)
    assert (w54.W88_FIRST - first_report).days == 7 * max(w54.w.SHIFTS)
    assert (w54.R88_FIRST - date(2018, 4, 10)).days == 7 * max(w54.w.SHIFTS)
