"""Monthly returns per share class, cleaned, from the reduced filings."""

from __future__ import annotations

import csv
from collections.abc import Iterable, Mapping
from pathlib import Path
from statistics import median

import numpy as np

from fundtwins import tables
from fundtwins.luck import F
from fundtwins.yardstick import choose

Months = dict[int, float]


def read(paths: Iterable[Path]) -> tuple[dict[str, Months], dict[str, dict[int, int]]]:
    """class id (or series id where none is given): month: percent, newest filing wins.

    The second value gives the last month of the three-month filing each number came from.
    """
    best: dict[tuple[str, int], tuple[str, str, float, int]] = {}

    def keep(block: list[tuple[int, float]], key: tuple[str, str, str]) -> None:
        if block:
            end = min(m for m, _ in block) + 2
            acc, c, filed = key
            for m, v in block:
                new = (_day(filed), acc, v, end)
                if (c, m) not in best or new > best[c, m]:
                    best[c, m] = new

    for p in paths:
        with p.open(encoding="utf-8", newline="") as f:
            block: list[tuple[int, float]] = []
            now = ("", "", "")
            for r in csv.DictReader(f):
                key = (r["acc"], r["class"] or r["series"], r["filed"])
                if key != now:
                    keep(block, now)
                    block, now = [], key
                v = tables.number(r["ret"])
                if v is not None:
                    block.append((int(r["month"]), v))
            keep(block, now)
    out: dict[str, Months] = {}
    ends: dict[str, dict[int, int]] = {}
    for (c, m), (_, _, v, end) in best.items():
        out.setdefault(c, {})[m] = v
        ends.setdefault(c, {})[m] = end
    return out, ends


def swap(r: Mapping[int, float], end: Mapping[int, int]) -> Months:
    """First and last month of every filing exchanged, for filers who listed them backwards.

    A month whose partner is not there (the filing runs past the cut-off) is dropped.
    """
    out = {}
    for m in r:
        t = 2 * end[m] - 2 - m
        if t in r and end[t] == end[m]:
            out[m] = r[t]
    return out


def backwards(
    r: Mapping[int, float], end: Mapping[int, int], x: F, first: int
) -> tuple[Months, bool]:
    """Puts months in order when the fund follows its yardsticks at least twice as closely with
    every filing read backwards. ``x`` is months from ``first`` by yardsticks. The average month
    does not change, so neither does the fund's edge."""
    other = swap(r, end)
    both = [m for m in other if first <= m < first + len(x) and np.isfinite(x[m - first]).all()]
    if len(both) < 24:
        return dict(r), False

    def miss(v: Mapping[int, float]) -> float:
        y = np.array([v[m] for m in both])
        z = x[[m - first for m in both]]
        cols = choose(y, z, 4)
        a = np.column_stack([np.ones(len(y)), z[:, cols]])
        b, *_ = np.linalg.lstsq(a, y, rcond=None)
        return float(((y - a @ b) ** 2).sum())

    if miss(other) < 0.5 * miss(r):
        return other, True
    return dict(r), False


def units(r: Mapping[int, float], years: Mapping[int, float]) -> Months:
    """Months written as fractions (0.0123 for 1.23%), made percent where the fund's own calendar
    year says so: the mix of quarters times 100 that lands within half a point of it."""
    out = dict(r)
    for y, bar in years.items():
        months = list(range(y * 12, y * 12 + 12))
        if not all(m in r for m in months):
            continue
        tries = []
        for mask in range(16):
            grown = 1.0
            for i, m in enumerate(months):
                grown *= 1 + r[m] * (100 if mask >> (i // 3) & 1 else 1) / 100
            tries.append((abs((grown - 1) * 100 - bar), mask))
        if tries[0][0] > 0.5 and min(tries)[0] <= 0.5:
            mask = min(tries)[1]
            for i, m in enumerate(months):
                if mask >> (i // 3) & 1:
                    out[m] = r[m] * 100
    return out


def _day(text: str) -> str:
    """Sortable date from 30-JUN-2025 or 2025-06-30."""
    m = tables.month(text)
    d = text[8:10] if len(text) == 10 else text[:2] if "-" in text else text[6:8]
    return f"{m or 0:06d}{d}"


def clean(r: Mapping[int, float]) -> dict[int, float]:
    """Drops impossible months, and runs of zeros (three or more) before a class opened or after
    it emptied. One exact zero can be a real month."""
    months = sorted(r)
    for side in (1, -1):
        run = 0
        for m in months[::side]:
            if r[m] != 0.0:
                break
            run += 1
        if run >= 3:
            months = months[run:] if side == 1 else months[: len(months) - run]
    return {m: r[m] for m in months if -100 < r[m] < 300}


def reference(classes: Mapping[str, Mapping[int, float]]) -> str:
    """The class to trust: a long record and the highest middle month.

    Some fund houses report every month of a class after taking its whole entry charge off, up to
    5.75% a month, so the class without a charge is always the highest.
    """
    longest_ = max(len(r) for r in classes.values())
    pool = {c: r for c, r in classes.items() if len(r) >= 0.9 * longest_}
    common = set.intersection(*(set(r) for r in pool.values())) or None
    return max(
        pool,
        key=lambda c: (median([v for m, v in pool[c].items() if not common or m in common]), c),
    )


def align(
    classes: Mapping[str, Mapping[int, float]], fee: Mapping[str, float | None], limit: float = 0.4
) -> tuple[dict[str, dict[int, float]], set[str]]:
    """Share classes own the same portfolio, so they can differ by their fees only.

    A class that strays more than ``limit`` points in more than one month in twenty gets the
    reference class's months less the difference in fee, and is named in the second value. A
    single stray month is dropped.
    """
    if len(classes) < 2:
        return {c: dict(r) for c, r in classes.items()}, set()
    ref = reference(classes)
    base, mended = classes[ref], set()
    out: dict[str, dict[int, float]] = {ref: dict(base)}
    for c, r in classes.items():
        if c == ref:
            continue
        both = [m for m in r if m in base]
        stray = {m for m in both if abs(r[m] - base[m]) > limit}
        if both and len(stray) > len(both) / 20:
            gap = ((fee.get(c) or 0.0) - (fee.get(ref) or 0.0)) * 100 / 12
            if fee.get(c) is None or fee.get(ref) is None:
                gap = 0.0
            out[c] = {m: base[m] - gap for m in both}
            mended.add(c)
        else:
            out[c] = {m: v for m, v in r.items() if m not in stray}
    return out, mended


def yearly_gap(r: Mapping[int, float], years: Mapping[int, float]) -> float | None:
    """Middle gap, in points, between compounded months and the prospectus's calendar years."""
    gaps = []
    for y, v in years.items():
        months = [r.get(m) for m in range(y * 12, y * 12 + 12)]
        if all(m is not None for m in months):
            grown = 1.0
            for m in months:
                grown *= 1 + (m or 0.0) / 100
            gaps.append(abs((grown - 1) * 100 - v))
    return median(gaps) if gaps else None


def fractions(r: Mapping[int, float], market: Mapping[int, float]) -> bool:
    """True when a filer wrote 0.0123 for 1.23%: tiny numbers that follow the market 0.01 for 1."""
    common = [m for m in r if m in market]
    if len(common) < 12:
        return False
    x = np.array([market[m] for m in common])
    y = np.array([r[m] for m in common])
    x, y = x - x.mean(), y - y.mean()
    if not (y @ y) > 0:
        return False
    corr = float(x @ y / np.sqrt((x @ x) * (y @ y)))
    return abs(corr) > 0.6 and float(np.sqrt((y @ y) / (x @ x))) < 0.03


def matrix(panel: Mapping[str, Mapping[int, float]], ids: list[str], first: int, last: int) -> F:
    out = np.full((last - first + 1, len(ids)), np.nan)
    for j, c in enumerate(ids):
        for m, v in panel[c].items():
            if first <= m <= last:
                out[m - first, j] = v
    return out


def longest_run(r: Mapping[int, float]) -> list[int]:
    """The longest stretch of months without a gap (a gap of up to 3 months is bridged)."""
    best: list[int] = []
    cur: list[int] = []
    for m in sorted(r):
        if cur and m - cur[-1] > 4:
            cur = []
        cur.append(m)
        if len(cur) > len(best):
            best = list(cur)
    return best
