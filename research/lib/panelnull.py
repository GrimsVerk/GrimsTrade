"""Reusable helpers for cross-country panel gates with an earlier-dose ("shifted") null
(panel-episodes-1; W53/W54/W55's design in `hhcredit1`).

- `rho_k` / `rho_table`: the echo diagnostic of gate-null-5, corr(D(i, d), D(i, d - k)) over
  the rows kept at shift k, pooled and within-market.
- `Episode`, `drop_episodes`, `pseudo_episodes`: drop outcome market-periods (an episode is a
  set of markets and a span of months; a row goes when its market is in the set and its outcome
  window overlaps the span), and random pseudo-episodes of the same shape as a benchmark.
- `family`: summary of a shifted (placebo) t family against the true t.
- `diagnostic_block`: the descriptive block every new 21-market panel gate shows beside its
  verdict (DECISIONS 2026-12-02): within-market rho_k beside t_k, and a drop-Japan-1990-98 cell.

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


# ------------------------------------------------------------------ diagnostic block

JAPAN_1990_98 = Episode("Japan 1990-98", ("JP",), 1990 * 12, 1998 * 12 + 11)

# (rows) -> (true t, shifted t's in the order of `shifts`, rows used by the fit)
Cell = Callable[[Sequence[Sequence[Any]]], tuple[float, Sequence[float], int]]


def _f(v: float) -> str:
    return "nan" if math.isnan(v) else f"{v:+.2f}"


def diagnostic_block(
    rows: Sequence[Sequence[Any]],
    dose: Dose,
    shifts: Sequence[int],
    cell: Cell,
    window: Callable[[int], tuple[int, int]],
    episodes: Sequence[Episode] = (JAPAN_1990_98,),
) -> list[str]:
    """Markdown lines of the adopted descriptive diagnostic (DECISIONS 2026-12-02; never a kill
    or pass condition): a cell table (base, then each episode dropped: rows, true t, shifted
    median, SD, lean, rank, median move toward 0) and the rho_k table (t_k and within-market
    rho_k per shift on the base rows). `cell` fits the gate on the given rows; `window` maps a
    decision period to its outcome months, as in `drop_episodes`.

    Month index: episode months are `wide25.mi` months, y * 12 + m - 1 (JAPAN_1990_98 is
    1990 * 12 .. 1998 * 12 + 11), so `window` must return months on that same index (as
    `panelepisodes1.window` does). A drop that removes no row gets a warning line, the usual sign
    of a mismatched index."""
    t0, ts0, n0 = cell(rows)
    fam0 = family(t0, ts0)
    n_cal = 1 + sum(1 for t in ts0 if not math.isnan(t))
    out = [
        "Descriptive diagnostic (docs/DECISIONS.md 2026-12-02; does not change the verdict):",
        "",
        "| Cell | rows | true t | shifted median | SD | lean (SDs) | "
        f"rank (1 = lowest of {n_cal}) | median move to 0 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        f"| Base | {n0} | {_f(t0)} | {_f(fam0.median)} | {fam0.sd:.2f} | {_f(fam0.lean)} | "
        f"{fam0.rank_low} | |",
    ]
    warn = []
    for e in episodes:
        kept = drop_episodes(rows, (e,), window)
        if len(kept) == len(rows):
            warn.append(
                f"Warning: dropping {e.name} removed no rows; check that `window` uses the "
                "episode's month index (y * 12 + m - 1)."
            )
        t, ts, n = cell(kept)
        fm = family(t, ts)
        move = abs(fam0.median) - abs(fm.median)
        out.append(
            f"| Drop {e.name} | {n} | {_f(t)} | {_f(fm.median)} | {fm.sd:.2f} | {_f(fm.lean)} | "
            f"{fm.rank_low} | {_f(move)} |"
        )
    if warn:
        out += ["", *warn]
    out += ["", "| k | t_k | rho_k within-market | rows |", "|---:|---:|---:|---:|"]
    for r, tk in zip(rho_table(rows, dose, shifts), ts0, strict=True):
        out.append(f"| {r.k} | {_f(tk)} | {_f(r.within)} | {r.n} |")
    return out
