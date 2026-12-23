"""The same luck test on calendar-year returns, for funds without five years of monthly filings.

Monthly returns start in 2019. Prospectuses give up to ten calendar years each since 2010, so
funds that closed before 2024 can still be judged, on few and rough numbers. Half of the 5% room
for a false alarm goes to this family of tests, half to the monthly one.
"""

from __future__ import annotations

import csv
import re
from collections import defaultdict
from collections.abc import Mapping, Sequence
from functools import cache
from pathlib import Path
from statistics import median, pstdev

import numpy as np

from fundtwins import tables
from fundtwins.luck import Edge, F
from fundtwins.yardstick import choose

# Long-lived cheap index funds (and two cheap bond funds and a money fund), by their old tickers.
SHELF_TEXT = (
    "VTSMX VIGRX VIVAX VIMSX NAESX VISVX VISGX VGTSX VDMIX VEIEX VBMFX VBISX VBLTX VGSIX "
    "VWEHX VWITX"
)
SHELF = SHELF_TEXT.split()
CASH = "VMMXX"
MIN_YEARS = 5


def read(paths: Sequence[Path]) -> dict[str, dict[str, dict[int, float]]]:
    """series: class: calendar year: percent. The middle value where filings disagree."""
    seen: dict[tuple[str, str, int], list[float]] = defaultdict(list)
    for p in paths:
        with p.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                m = re.fullmatch(r"annualreturn((?:19|20)\d\d)", r["tag"].lower())
                if m:
                    year = int(m.group(1))
                elif r["tag"].lower() == "annlrtrpct" and r["ddate"].endswith("1231"):
                    year = int(r["ddate"][:4])
                else:
                    continue
                v = tables.number(r["value"])
                if v is not None and -1 < v < 5 and r["series"] and not r["measure"]:
                    fund, cls = tables.owner(r)
                    if v == 0:  # filed for years before the fund existed
                        continue
                    seen[fund, cls, year].append(v * 100)
    out: dict[str, dict[str, dict[int, float]]] = defaultdict(lambda: defaultdict(dict))
    for (s, c, y), vs in seen.items():
        out[s][c][y] = median(vs)
    return {s: dict(c) for s, c in out.items()}


def longest(classes: Mapping[str, Mapping[int, float]]) -> tuple[str, Mapping[int, float]]:
    return max(classes.items(), key=lambda kv: (len(kv[1]), kv[0]))


def wobble(r: Mapping[int, float], cash: Mapping[int, float]) -> float:
    """How much the yearly gap to a money fund moves, in points."""
    gaps = [v - cash[y] for y, v in r.items() if y in cash]
    return pstdev(gaps) if len(gaps) >= 2 else 0.0


def tail(t: float, dof: int) -> float:
    """Two-sided chance of a Student t at least this large."""
    x = np.linspace(0, np.pi / 2, 4001)
    start = np.arctan(abs(t) / np.sqrt(dof))
    w = np.cos(x) ** (dof - 1)
    w[x < start] = 0.0
    whole = np.cos(x) ** (dof - 1)
    return float(min(1.0, np.trapezoid(w, x) / np.trapezoid(whole, x)))


@cache
def reach(dof: int) -> float:
    """How many standard errors a 95% range needs on each side: 2.0 for many years, 3.2 for few."""
    low, high = 1.9, 13.0
    for _ in range(40):
        mid = (low + high) / 2
        low, high = (mid, high) if tail(mid, dof) > 0.05 else (low, mid)
    return high


def rate(y: F, x: F, cash: F) -> tuple[Edge, list[int], float]:
    """Edge, yardsticks and chance; plain errors with a Student t, since years are few."""
    ok = np.isfinite(y) & np.isfinite(cash)
    y, x, cash = y[ok] - cash[ok], x[ok] - cash[ok][:, None], cash[ok]
    n = len(y)
    cols = choose(y, x, most=min(3, (n - 3) // 2))
    z = np.column_stack([np.ones(n), x[:, cols]])
    b, *_ = np.linalg.lstsq(z, y, rcond=None)
    u = y - z @ b
    dof = n - z.shape[1]
    s2 = float(u @ u) / dof
    se = float(np.sqrt(s2 * np.linalg.inv(z.T @ z)[0, 0]))
    var = float(((y - y.mean()) ** 2).sum())
    t = float(b[0]) / se if se > 0 else 0.0
    e = Edge(
        months=12 * n,
        yearly=float(b[0]),
        se=se,
        t=t,
        r2=1 - float(u @ u) / var if var > 0 else 0.0,
        te=float(np.sqrt(s2)),
        betas=tuple(float(v) for v in b[1:]),
    )
    return e, cols, tail(t, dof)


def holm(p: Sequence[float], level: float) -> list[bool]:
    """Holm's stepdown: the chance of even one false alarm stays below ``level``."""
    n = len(p)
    out = [False] * n
    for k, i in enumerate(sorted(range(n), key=lambda i: p[i])):
        if p[i] > level / (n - k):
            break
        out[i] = True
    return out


def rate_all(
    funds: Mapping[str, Mapping[int, float]], shelf: Mapping[str, Mapping[int, float]], cash: str
) -> dict[str, tuple[Edge, list[tuple[str, float]], float]]:
    """``funds`` and ``shelf`` by name; ``cash`` names the money fund inside ``shelf``."""
    years = range(min(shelf[cash]), max(shelf[cash]) + 1)
    names = [k for k in shelf if k != cash]

    def row(r: Mapping[int, float]) -> F:
        return np.array([r.get(y, np.nan) for y in years])

    x = np.column_stack([row(shelf[k]) for k in names])
    c = row(shelf[cash])
    out = {}
    for f, r in funds.items():
        y = row(r)
        if (np.isfinite(y) & np.isfinite(c)).sum() < MIN_YEARS:
            continue
        e, cols, p = rate(y, x, c)
        out[f] = (e, [(names[k], b) for k, b in zip(cols, e.betas, strict=True)], p)
    return out
