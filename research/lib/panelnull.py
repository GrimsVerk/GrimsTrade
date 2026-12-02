"""Reusable helpers for cross-country panel gates with an earlier-dose ("shifted") null
(panel-episodes-1; W53/W54/W55's design in `hhcredit1`).

- `rho_k` / `rho_table`: the echo diagnostic of gate-null-5, corr(D(i, d), D(i, d - k)) over
  the rows kept at shift k, pooled and within-market.
- `Episode`, `drop_episodes`, `pseudo_episodes`: drop outcome market-periods (an episode is a
  set of markets and a span of months; a row goes when its market is in the set and its outcome
  window overlaps the span), and random pseudo-episodes of the same shape as a benchmark.
- `family`: summary of a shifted (placebo) t family against the true t.

Rows are any sequences whose first two items are (market, period); a dose is
{market: {period: value}}. Pure functions, tested offline in tests/test_panelnull.py.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np

Dose = Mapping[str, Mapping[int, float]]


# ------------------------------------------------------------------ rho_k


@dataclass(frozen=True)
class Rho:
    k: int
    pooled: float  # corr over the kept rows
    within: float  # corr after demeaning both series per market over the kept rows
    n: int  # kept rows


def _corr(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean()
    b = b - b.mean()
    den = math.sqrt(float(a @ a) * float(b @ b))
    return float(a @ b) / den if den > 0 else math.nan


def rho_k(rows: Iterable[Sequence[Any]], dose: Dose, k: int) -> Rho:
    """rho_k for one shift k over the rows (i, d, ...) with D(i, d) and D(i, d - k) defined."""
    by: dict[str, list[tuple[float, float]]] = {}
    for r in rows:
        i, d = r[0], r[1]
        s = dose.get(i, {})
        if d in s and d - k in s:
            by.setdefault(i, []).append((s[d], s[d - k]))
    pairs = [p for v in by.values() for p in v]
    n = len(pairs)
    if n < 3:
        return Rho(k, math.nan, math.nan, n)
    m = np.array(pairs)
    pooled = _corr(m[:, 0], m[:, 1])
    dm = np.concatenate([np.array(v) - np.array(v).mean(axis=0) for v in by.values()])
    within = _corr(dm[:, 0], dm[:, 1])
    return Rho(k, pooled, within, n)


def rho_table(rows: Sequence[Sequence[Any]], dose: Dose, shifts: Iterable[int]) -> list[Rho]:
    return [rho_k(rows, dose, k) for k in shifts]


# ------------------------------------------------------------------ episodes


@dataclass(frozen=True)
class Episode:
    name: str
    markets: tuple[str, ...]
    first: int  # first month index (inclusive) of the episode's outcome span
    last: int  # last month index (inclusive)


def hits(ep: Episode, market: str, window: tuple[int, int]) -> bool:
    """True when the market is in the episode and the outcome window [a, b] overlaps it."""
    a, b = window
    return market in ep.markets and a <= ep.last and b >= ep.first


def drop_episodes(
    rows: Sequence[Sequence[Any]],
    episodes: Iterable[Episode],
    window: Callable[[int], tuple[int, int]],
) -> list[Sequence[Any]]:
    """Rows (i, d, ...) kept: none of the episodes hits (i, window(d))."""
    eps = list(episodes)
    return [r for r in rows if not any(hits(e, r[0], window(r[1])) for e in eps)]


def pseudo_episodes(
    rng: np.random.Generator,
    episodes: Iterable[Episode],
    markets: Sequence[str],
    first_year: int,
    last_year: int,
) -> list[Episode]:
    """One random pseudo-episode per episode: as many markets (drawn without replacement from
    `markets`) and as many whole calendar years, placed at a random start year so the span lies
    within first_year .. last_year (month index y * 12 + m - 1)."""
    out = []
    for e in episodes:
        ny = (e.last - e.first + 1 + 11) // 12
        y0 = int(rng.integers(first_year, last_year - ny + 2))
        ms = rng.choice(len(markets), size=len(e.markets), replace=False)
        out.append(
            Episode(
                f"pseudo-{e.name}",
                tuple(markets[j] for j in sorted(ms)),
                y0 * 12,
                (y0 + ny) * 12 - 1,
            )
        )
    return out


# ------------------------------------------------------------------ shifted family


@dataclass(frozen=True)
class Family:
    median: float
    sd: float
    q05: float
    q95: float
    lean: float  # median / SD (family SDs)
    rank_low: int  # 1 + number of placebo t strictly below the true t


def family(t0: float, ts: Sequence[float]) -> Family:
    a = np.array([t for t in ts if not math.isnan(t)])
    sd = float(a.std(ddof=1))
    med = float(np.median(a))
    return Family(
        med,
        sd,
        float(np.quantile(a, 0.05)),
        float(np.quantile(a, 0.95)),
        med / sd if sd > 0 else math.nan,
        1 + int((a < t0).sum()),
    )


def percentile(value: float, draws: Sequence[float]) -> float:
    """Share (0-100) of draws strictly below value, ties counted half."""
    a = np.array(draws)
    return 100.0 * (float((a < value).sum()) + 0.5 * float((a == value).sum())) / len(a)
