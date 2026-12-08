"""Pure parts of halving-score-1 (card `research/cards/halving-score-1.md`): daily closes from
cached Coinbase 1-minute candles, the window score, and the source-differences rows.

No harness import, so the tests can load this module directly.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

HALVING = date(2024, 4, 19)  # the last BTC cut before the window (halving2_core.CALENDARS)
WIN_FIRST = HALVING + timedelta(days=548)  # 2025-10-19
WIN_LAST = HALVING + timedelta(days=912)  # 2026-10-18
RUN_START = date(2025, 10, 17)  # the last Friday before the window (card A2)
DATA_LAST = date(2026, 11, 12)  # last complete day of the Coin Metrics snapshot 2026-11-13


def coinbase_daily_closes(candles: Iterable[Sequence[float]]) -> dict[date, float]:
    """Close of each UTC day = close of the latest 1-minute candle starting on that day.
    Coinbase candles are [start (unix s), low, high, open, close, volume]; duplicates across
    files are harmless (same start, same close)."""
    last: dict[date, tuple[int, float]] = {}
    for c in candles:
        t = int(c[0])
        d = datetime.fromtimestamp(t, UTC).date()
        if d not in last or t > last[d][0]:
            last[d] = (t, float(c[4]))
    return {d: v[1] for d, v in sorted(last.items())}


def load_coinbase_candles(root: Path, first: date, last: date) -> list[list[float]]:
    """Candles from `<root>/coinbase/1m/BTC-USD/<year>/<chunk start>.json` whose chunk can hold
    minutes of days first..last (chunks are 300 minutes)."""
    lo = int(datetime.combine(first, datetime.min.time(), UTC).timestamp()) - 18_000
    hi = int(datetime.combine(last + timedelta(days=1), datetime.min.time(), UTC).timestamp())
    out: list[list[float]] = []
    for year in range(first.year, last.year + 1):
        for f in sorted((root / "coinbase" / "1m" / "BTC-USD" / str(year)).glob("*.json")):
            if lo <= int(f.stem) < hi:
                out.extend(json.loads(f.read_text()))
    return out


def window_score(days: Sequence[date], equity: Sequence[float]) -> float:
    """Equity at the close of WIN_LAST over equity at the close of the day before WIN_FIRST,
    minus 1 (card A2). `days` are consecutive calendar days, `equity` end-of-day values."""
    i = days.index(WIN_FIRST - timedelta(days=1))
    j = days.index(WIN_LAST)
    return float(equity[j] / equity[i] - 1)


def max_drawdown(px: Sequence[float]) -> float:
    a = np.asarray(px, dtype=float)
    return float((1 - a / np.maximum.accumulate(a)).max())


def differences(
    a: Mapping[date, float], b: Mapping[date, float], first: date, last: date
) -> dict[str, float]:
    """Close-to-close comparison of two daily series on their common days in first..last:
    relative close gap (b / a - 1) median and largest absolute, daily log-return correlation,
    and the log return over the span on each."""
    ds = [d for d in sorted(set(a) & set(b)) if first <= d <= last]
    if len(ds) < 3:
        raise ValueError("fewer than three common days")
    gap = np.array([b[d] / a[d] - 1 for d in ds])
    ra = np.diff(np.log([a[d] for d in ds]))
    rb = np.diff(np.log([b[d] for d in ds]))
    return {
        "days": float(len(ds)),
        "gap_median": float(np.median(gap)),
        "gap_max_abs": float(np.abs(gap).max()),
        "ret_corr": float(np.corrcoef(ra, rb)[0, 1]),
        "logret_a": float(math.log(a[ds[-1]] / a[ds[0]])),
        "logret_b": float(math.log(b[ds[-1]] / b[ds[0]])),
    }
