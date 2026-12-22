"""Monthly returns per share class, cleaned, from the reduced filings."""

from __future__ import annotations

import csv
from collections.abc import Iterable, Mapping
from pathlib import Path

import numpy as np

from fundtwins import tables
from fundtwins.luck import F


def read(paths: Iterable[Path]) -> dict[str, dict[int, float]]:
    """class id (or series id where none is given): month: percent, newest filing wins."""
    best: dict[tuple[str, int], tuple[str, str, float]] = {}
    for p in paths:
        with p.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                v = tables.number(r["ret"])
                if v is None:
                    continue
                k = (r["class"] or r["series"], int(r["month"]))
                new = (_day(r["filed"]), r["acc"], v)
                if k not in best or new > best[k]:
                    best[k] = new
    out: dict[str, dict[int, float]] = {}
    for (c, m), (_, _, v) in best.items():
        out.setdefault(c, {})[m] = v
    return out


def _day(text: str) -> str:
    """Sortable date from 30-JUN-2025 or 2025-06-30."""
    m = tables.month(text)
    d = text[8:10] if len(text) == 10 else text[:2] if "-" in text else text[6:8]
    return f"{m or 0:06d}{d}"


def clean(r: Mapping[int, float], peers: Mapping[int, float] | None = None) -> dict[int, float]:
    """Drops impossible months, and the zero months some filers put in before a class opened.

    ``peers``: another class of the same fund. A month more than 3 points from it is a typing
    error or a wrong unit in one of the two, and is dropped from this one.
    """
    months = sorted(r)
    while months and r[months[0]] == 0.0:
        months.pop(0)
    while months and r[months[-1]] == 0.0:
        months.pop()
    out = {m: r[m] for m in months if -100 < r[m] < 300}
    if peers:
        out = {m: v for m, v in out.items() if m not in peers or abs(v - peers[m]) <= 3}
    return out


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
