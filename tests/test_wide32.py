"""Offline tests for research/lib/wide32.py (W51 `card-credit`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide32 as w  # type: ignore[import-not-found]  # noqa: E402


def test_parse_vintages_keys_by_requested_date_and_skips_blanks() -> None:
    text = (
        "observation_date,REVOLSL_19961206,REVOLSL_20100630\n"
        "1968-01-01,1.4,1.3\n"
        "2010-04-01,,838.0\n"
        "2010-05-01,.,\n"
    )
    out = w.parse_vintages(text)
    assert set(out) == {"1996-12-06", "2010-06-30"}
    assert out["1996-12-06"] == {w.mi(1968, 1): 1.4}
    assert out["2010-06-30"] == {w.mi(1968, 1): 1.3, w.mi(2010, 4): 838.0}


def test_month_end_and_vintage_dates() -> None:
    assert w.month_end(w.mi(2024, 2)) == "2024-02-29"
    d = w.vintage_dates()
    assert d[0] == "1996-12-31" and d[-2] == "2025-10-31" and d[-1] == w.LATEST


def _series(n: int, rate: float, start: int = 0) -> dict[int, float]:
    return {start + j: math.exp(rate * j) for j in range(n)}


def test_h_is_zero_for_constant_growth_and_needs_61_growth_months() -> None:
    r = _series(12 + 61, 0.01)
    last = max(r)
    assert math.isclose(w.h_at(r, last) or 1.0, 0.0, abs_tol=1e-12)
    assert w.h_at(r, last - 1) is None  # only 60 growth months up to last-1


def test_h_sees_only_the_named_month_and_its_past() -> None:
    r = _series(12 + 61, 0.01)
    last = max(r)
    r2 = dict(r)
    r2[last + 1] = 1e9  # a later month must not move H(last)
    assert w.h_at(r2, last) == w.h_at(r, last)
    r3 = dict(r)
    r3[last] *= math.exp(0.05)  # growth at last up by 0.05
    assert math.isclose(w.h_at(r3, last) or 0.0, 0.05, abs_tol=1e-12)


def test_dose_asknown_uses_vintage_then_lagged_first_vintage() -> None:
    first = _series(200, 0.01)
    first[150] *= math.exp(0.1)  # spike at month 150 in the first vintage
    fe = w.FIRST_E
    # one vintage at the first decision month whose last month is fe - 2
    vint = {w.month_end(fe): {k + (fe - 2 - 199): v for k, v in _series(200, 0.02).items()}}
    out = w.dose_asknown(vint, first, 150 + w.FALLBACK_LAG - 1, fe)
    # fallback: H(e) uses L = e - 3, so the spike shows at e = 153, not e = 152
    assert 150 + w.FALLBACK_LAG - 1 not in out or abs(out[150 + w.FALLBACK_LAG - 1]) < 0.09
    assert out[150 + w.FALLBACK_LAG] > 0.09
    assert math.isclose(out[fe], 0.0, abs_tol=1e-12)


def test_neg_rank_and_pass_rule() -> None:
    assert w.neg_rank(-3.0, [-1.0, 0.5, -2.0]) == 1
    assert w.neg_rank(-1.5, [-1.0, 0.5, -2.0]) == 2
    assert w.passes_neg(-1.0, -2.1, 2, 1)
    assert not w.passes_neg(-1.0, -1.9, 1, 1)
    assert not w.passes_neg(-1.0, -2.1, 3, 1)
    assert not w.passes_neg(-1.0, -2.1, 1, 3)
    assert w.passes_neg(-1.0, -2.1, 1, None)
    assert not w.passes_neg(1.0, -2.1, 1, 1)
