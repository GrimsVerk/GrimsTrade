"""Pure functions for news-pessimism-rep-1 (R123; card research/cards/news-pessimism-rep-1.md).

Everything else is W123's (`newspess1_events`), reused unchanged."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import date

MIN_ART = 2  # R123's floor (W123: 20 articles, 2,000 tokens), fixed on the card from counts
MIN_TOK = 200
W123_LAST = date(1936, 5, 18)  # W123's last gate row; R123 rows start after it
WEEK_WINDOW = 50  # weekly cell: W123's 250 sessions read in weeks
WEEK_MIN_VALID = 40  # and its 80%
WEEK_SHIFTS: list[int] = list(range(5, 44, 2))  # weekly earlier-dose calendars (20)


def raw_share_floor(
    pooled: Mapping[date, Sequence[int]], min_art: int, min_tok: int
) -> dict[date, float]:
    """x = financial negative / financial tokens where the unit has >= min_art financial
    articles and >= min_tok financial tokens. v = [fin art, fin tok, fin neg, ...]."""
    return {s: v[2] / v[1] for s, v in pooled.items() if v[0] >= min_art and v[1] >= min_tok}


def weeks_of(sessions: Sequence[date]) -> list[list[int]]:
    """Session indices grouped by ISO week, in order (sessions sorted)."""
    out: list[list[int]] = []
    key: tuple[int, int] | None = None
    for i, s in enumerate(sessions):
        k = (s.isocalendar()[0], s.isocalendar()[1])
        if k != key:
            out.append([])
            key = k
        out[-1].append(i)
    return out


def pool_weeks(
    weeks: Sequence[Sequence[int]],
    sessions: Sequence[date],
    pooled: Mapping[date, Sequence[int]],
    width: int = 3,
) -> list[list[int]]:
    """Sum of the first `width` session counts over each week's sessions (0 where absent)."""
    out = []
    for w in weeks:
        acc = [0] * width
        for i in w:
            v = pooled.get(sessions[i])
            if v is not None:
                for j in range(width):
                    acc[j] += v[j]
        out.append(acc)
    return out


def standardise_seq(x: Sequence[float], window: int, min_valid: int) -> list[float]:
    """z[i] = (x[i] - mean) / SD over the previous `window` entries' non-NaN x (>= min_valid);
    NaN where x[i] is NaN or the window is short. Same rule as W123's `standardise`."""
    out = [math.nan] * len(x)
    for i in range(window, len(x)):
        if math.isnan(x[i]):
            continue
        past = [p for p in x[i - window : i] if not math.isnan(p)]
        if len(past) < min_valid:
            continue
        m = sum(past) / len(past)
        sd = math.sqrt(sum((p - m) ** 2 for p in past) / (len(past) - 1))
        if sd > 0:
            out[i] = (x[i] - m) / sd
    return out
