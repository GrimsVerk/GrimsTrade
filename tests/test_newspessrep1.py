"""The news-pessimism-rep-1 functions compute what research/cards/news-pessimism-rep-1.md says."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _mod(name: str) -> Any:
    sys.path.insert(0, str(LIB))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(LIB))


def test_floor_is_the_cards_and_applies_to_articles_and_tokens() -> None:
    rv = _mod("newspessrep1_events")
    assert (rv.MIN_ART, rv.MIN_TOK) == (2, 200)
    d = [date(1950, 1, k) for k in (2, 3, 4, 5)]
    pooled = {d[0]: [2, 200, 10], d[1]: [1, 900, 9], d[2]: [5, 199, 3], d[3]: [3, 400, 8]}
    x = rv.raw_share_floor(pooled, rv.MIN_ART, rv.MIN_TOK)
    assert x == {d[0]: 0.05, d[3]: 0.02}


def test_weeks_group_by_iso_week_and_pool_counts() -> None:
    rv = _mod("newspessrep1_events")
    start = date(1950, 1, 5)  # a Thursday
    days = [start + timedelta(days=k) for k in range(12)]
    sessions = [d for d in days if d.weekday() < 6]
    weeks = rv.weeks_of(sessions)
    assert [len(w) for w in weeks] == [3, 6, 1]  # Thu-Sat, Mon-Sat, Mon
    pooled = {s: [1, 100, 3] for s in sessions[:2]}
    pw = rv.pool_weeks(weeks, sessions, pooled)
    assert pw[0] == [2, 200, 6] and pw[1] == [0, 0, 0]


def test_standardise_seq_matches_w123s_rule() -> None:
    ev = _mod("newspess1_events")
    rv = _mod("newspessrep1_events")
    sessions = [date(1940, 1, 1) + timedelta(days=k) for k in range(300)]
    xs = [0.03 + 0.001 * math.sin(k) + (0.002 if k % 7 == 0 else 0.0) for k in range(300)]
    xs[260] = math.nan
    seq = rv.standardise_seq(xs, ev.WINDOW, ev.MIN_VALID)
    ref = ev.standardise({s: v for s, v in zip(sessions, xs, strict=True) if not math.isnan(v)},
                         sessions)  # fmt: skip
    for i, s in enumerate(sessions):
        if s in ref:
            assert abs(seq[i] - ref[s]) < 1e-12
        else:
            assert math.isnan(seq[i])
    assert math.isnan(seq[260]) and not math.isnan(seq[299])


def test_window_needs_enough_valid() -> None:
    rv = _mod("newspessrep1_events")
    xs = [math.nan] * 15 + [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
    z = rv.standardise_seq(xs, 10, 4)
    assert all(math.isnan(v) for v in z[:19])
    assert not math.isnan(z[19]) and not math.isnan(z[20])
