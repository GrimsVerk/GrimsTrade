"""wide-33 card B (W58 `settlement-fails`): fails series, segment-wise dose, outcome and the
par-bond proxy, offline."""

from __future__ import annotations

import math
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import wide11_events as w11  # type: ignore[import-not-found]  # noqa: E402
import wide33b as b  # type: ignore[import-not-found]  # noqa: E402

CSV = (
    '"As Of Date","Time Series","Value (millions)"\n'
    '"2013-03-27","PDFASUFDA","100"\n'
    '"2013-04-03","PDFTD-USTET","50"\n'
    '"2013-04-03","OTHER","7"\n'
    '"2013-04-10","PDFTD-USTET","*"\n'
)


def test_read_pd_and_splice_at_the_report_form_change() -> None:
    raw = b.read_pd(CSV, ["PDFASUFDA", "PDFTD-USTET"])
    assert raw["PDFASUFDA"] == {date(2013, 3, 27): 100.0}
    assert raw["PDFTD-USTET"] == {date(2013, 4, 3): 50.0}
    f = b.fails(raw["PDFASUFDA"], raw["PDFTD-USTET"])
    assert f == {date(2013, 3, 27): 100.0, date(2013, 4, 3): 50.0}


def test_segment_counts_breaks_on_or_before() -> None:
    assert b.segment(date(1998, 1, 28)) == 1
    assert b.segment(date(2013, 3, 31)) == 2
    assert b.segment(date(2013, 4, 1)) == 3


def test_dose_uses_only_the_same_segment_and_enough_weeks() -> None:
    w0 = date(2012, 1, 4)
    f = {w0 + timedelta(days=7 * k): math.e ** (1.0 if k < 70 else 3.0) for k in range(80)}
    x = b.dose(f, window=52, min_weeks=26)
    # weeks in 2012-01 .. 2013-03 share a segment; 2013-04 on starts a new one
    first_new = min(d for d in f if d >= date(2013, 4, 1))
    assert first_new not in x  # fewer than 26 same-segment weeks before it
    d26 = w0 + timedelta(days=7 * 26)
    assert math.isclose(x[d26], 0.0, abs_tol=1e-12)
    assert w0 + timedelta(days=7 * 25) not in x


def test_outcome_entry_exit_and_late_bar() -> None:
    w = date(2020, 1, 1)
    days = {w + timedelta(days=k): 100.0 + k for k in range(0, 60)}
    px = w11.Closes(days)
    assert math.isclose(b.outcome(px, w), math.log(137.0 / 109.0))
    gap = {k: v for k, v in days.items() if not w + timedelta(days=30) < k < w + timedelta(days=50)}
    assert math.isnan(b.outcome(w11.Closes(gap), w))  # exit bar 13 days late


def test_par_price_at_par_and_proxy_is_flat_when_yields_do_not_move() -> None:
    assert math.isclose(b.par_price(0.05, 0.05, 10.0), 1.0, abs_tol=1e-12)
    assert b.par_price(0.05, 0.06, 10.0) < 1.0
    ys = {date(2000, 1, 3) + timedelta(days=k): 0.05 for k in range(10)}
    px = b.proxy_closes(ys)
    last = max(px.days)
    assert math.isclose(px.c[last], (1 + 0.05 / 365.25) ** 9, rel_tol=1e-6)


def test_rank_and_pass_rule() -> None:
    assert b.rank_low(-2.2, [-2.5, -1.0, math.nan]) == 2
    assert b.passes(-0.5, -2.1, 2, None)
    assert not b.passes(-0.5, -2.1, 2, 3)
    assert not b.passes(-0.5, -1.9, 1, 1)
