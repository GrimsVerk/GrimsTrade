"""Offline tests for research/lib/beigebook1*.py (lane beige-book-tone-1)."""

from __future__ import annotations

import importlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
bb: Any = importlib.import_module("beigebook1")
cal: Any = importlib.import_module("beigebook1_cal")
ft: Any = importlib.import_module("fedtext1")
ps: Any = importlib.import_module("polsurp1")


def test_card_dictionary_counts_activity_not_prices() -> None:
    card = bb.DICTS["card"]
    assert bb.pairs("Retail sales increased strongly.", *card) == (2, 0)
    assert bb.pairs("Layoffs rose in several Districts.", *card) == (0, 1)
    assert bb.pairs("Manufacturing activity weakened.", *card) == (0, 2)
    # price words are not targets in the card's list, but are in fed-text-1's
    assert bb.pairs("Prices rose.", *card) == (0, 0)
    assert bb.pairs("Prices rose.", *bb.DICTS["fedtext1"]) == (1, 0)
    # the counting rule is fed-text-1's: with fed-text-1's targets the counts are equal
    text = "Growth slowed; employment rose. Unemployment fell, wages rose and demand was soft."
    assert bb.pairs(text, *bb.DICTS["fedtext1"]) == ft.pairs(text)


def test_card_dictionary_sets() -> None:
    assert bb.ADDED_UP.isdisjoint(ft.TARGET_UP)
    assert len(bb.ADDED_UP) == 10 and {"layoffs"} == bb.ADDED_DOWN
    assert bb.FT_ACTIVITY_UP < ft.TARGET_UP
    dropped = ft.TARGET_UP - bb.FT_ACTIVITY_UP
    assert dropped == {
        "inflation",
        "inflationary",
        "price",
        "prices",
        "wage",
        "wages",
        "cost",
        "costs",
        "compensation",
        "expectations",
    }


def _page(report: str) -> str:
    d: dict[str, Any] = {
        "props": {"pageProps": {"layoutData": {"sitecore": {"route": {"fields": {}}}}}}
    }
    d["props"]["pageProps"]["layoutData"]["sitecore"]["route"]["fields"] = {
        "Report": {"value": report}
    }
    return (
        "<html><body><nav>Menu sales rose</nav>"
        f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(d)}</script></body></html>'
    )


def test_report_body_and_printed_date() -> None:
    rep = "<p><strong>January 13, 2010</strong></p>\r\n<p>Sales &amp; orders rose.</p>"
    txt = bb.body_text(bb.report_html(_page(rep)))
    assert "Menu" not in txt and "Sales & orders rose." in txt
    assert bb.printed_date(txt) == date(2010, 1, 13)
    assert bb.report_html("<html>no data</html>") == ""


def test_book_month() -> None:
    assert cal.Book(date(1983, 7, 1), "cover").month == "1983-07"


def test_shifted_pairs_forward_only_and_carry_dose() -> None:
    n = 400
    ev = [(50, 0.5), (90, -0.2)]
    true_pos = [50, 90, 130]
    out = bb.shifted_pairs(ev, 21, true_pos, n)
    assert out == [(71, 0.5), (111, -0.2)]
    assert all(k > 0 for k in bb.SHIFTS) and len(bb.SHIFTS) == 40


def test_shifted_pairs_drop_near_true() -> None:
    out = bb.shifted_pairs([(50, 1.0), (60, 2.0)], 21, [50, 60, 72], 400)
    # 50 + 21 = 71 is 1 session from 72: dropped; 60 + 21 = 81 kept
    assert out == [(81, 2.0)]


def test_weekday_pairs_same_weekday_and_dose() -> None:
    start = date(2001, 1, 1)
    days = [
        start + timedelta(days=i) for i in range(800) if (start + timedelta(days=i)).weekday() < 5
    ]
    ev = [(30, 0.3), (60, -0.4), (300, 1.0)]
    draws, short = bb.weekday_pairs(ev, days, [p for p, _ in ev])
    assert len(draws) == bb.N_R and short == 0
    for dr in draws:
        assert [d for _, d in dr] == [0.3, -0.4, 1.0]
        for (q, _), (p, _) in zip(dr, ev, strict=True):
            assert days[q].weekday() == days[p].weekday()
            assert days[q].year == days[p].year
            assert min(abs(q - t) for t, _ in ev) >= bb.NEAR_R


def test_nw_t_zero_lags_equals_hc1() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=80)
    y = 0.3 * x + rng.normal(size=80)
    b0, t0, _ = bb.nw_t(y, x, 0)
    b1, t1, _ = ps.ols_hc1(y, x)
    assert abs(b0 - b1) < 1e-12 and abs(t0 - t1) < 1e-9


def test_stat_pairs_window_sum() -> None:
    r = np.zeros(200)
    r[52:71] = 1.0  # days +2..+20 after day 0 = 50
    c = ps.cumsum0(r)
    b, t, n = bb.stat_pairs(c, [(50, 1.0), (10, 0.0), (75, 0.0), (100, 0.0), (130, 0.0)])
    assert n == 5 and abs(b - 19.0) < 1e-9
