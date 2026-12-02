"""Offline tests for research/lib/wide31.py (W48 `inventory-build`, W49 `bank-births`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide31 as w  # type: ignore[import-not-found]  # noqa: E402


def test_parse_fred_skips_blanks_and_months_after_the_train_cut() -> None:
    text = "observation_date,X\n1967-01-01,10.5\n1967-02-01,.\n1967-03-01,\n2025-11-01,9\n"
    assert w.parse_fred(text) == {w.mi(1967, 1): 10.5}


def test_log_growth_needs_both_months() -> None:
    x = {0: 1.0, 12: math.e, 13: 2.0}
    assert w.log_growth(x) == {12: 1.0}


def test_w48_dose_is_growth_minus_its_past_60_month_mean() -> None:
    inv = {m: math.exp(0.01 * m * m) for m in range(200)}
    d = w.w48_dose(inv)
    assert min(d) == 72  # growth from 12, 60 past months needed
    g = w.log_growth(inv)
    assert math.isclose(d[100], g[100] - sum(g[100 - i] for i in range(1, 61)) / 60)


def _rec(cls: str, est: str, ins: str, end: str = "12/31/9999") -> dict[str, object]:
    return {"BKCLASS": cls, "ESTYMD": est, "INSDATE": ins, "ENDEFYMD": end}


def test_births_counts_de_novo_commercial_banks_only() -> None:
    recs = [
        _rec("N", "03/15/1985", "03/15/1985"),  # counts
        _rec("NM", "03/01/1985", "12/01/1985"),  # insured within a year: counts
        _rec("SM", "03/01/1985", "06/01/1987"),  # insured late: an old bank joining, no
        _rec("NM", "03/01/1985", "03/01/1985", "05/01/1985"),  # interim charter, no
        _rec("SA", "03/01/1985", "03/01/1985"),  # thrift, no (counted with classes=None)
        _rec("N", "11/01/2025", "11/01/2025"),  # after the train cut, no
    ]
    b = w.births(recs, first=w.mi(1985, 1), last=w.mi(2025, 10))
    assert b[w.mi(1985, 3)] == 2
    assert b[w.mi(1985, 4)] == 0
    assert sum(b.values()) == 2
    assert w.births(recs, None, w.mi(1985, 1), w.mi(2025, 10))[w.mi(1985, 3)] == 3


def test_entry_lags_match_the_cards() -> None:
    # W48 enters at m+3 (m' = m+2), W49 at m+4 (m' = m+3): wide28 enters at m'+1.
    assert w.reindex({5: 1.0}, 2) == {7: 1.0}
    assert w.reindex({5: 1.0}, 3) == {8: 1.0}
    assert w.passes_neg(-1.0, -2.5, 1, 2)
    assert not w.passes_neg(-1.0, -1.9, 1, 1)
    assert w.neg_rank(-3.0, [-1.0, -4.0, 0.0]) == 2
