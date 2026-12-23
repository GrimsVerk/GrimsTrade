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
AVERAGE = re.compile(r"averageannualreturn(year01|year05|sinceinception)")
LOAD = "maximumsaleschargeimposedonpurchasesoverofferingprice"


Class = tuple[str, str]
Seen = dict[int, dict[int, float]]  # calendar year: filing: percent


def five(years: Mapping[int, float], last: int) -> float | None:
    """Average of the five calendar years to ``last``, percent a year."""
    grown = 1.0
    for y in range(last - 4, last + 1):
        if y not in years:
            return None
        grown *= 1 + years[y] / 100
    return float(100 * grown**0.2 - 100)


def settle(seen: Seen, said: Mapping[int, tuple[int, float]]) -> dict[int, float]:
    """One figure a year: the middle one, unless another reading fits the 5-year averages in the
    fund's own filings and the middle one does not. ``said`` is filing: last year, average."""
    out = {y: median(vs.values()) for y, vs in seen.items()}
    for y, vs in seen.items():
        if max(vs.values()) - min(vs.values()) <= 0.5:
            continue

        def miss(v: float, y: int = y) -> float:
            gaps = [
                abs(got - want)
                for last, want in said.values()
                if last - 4 <= y <= last and (got := five(out | {y: v}, last)) is not None
            ]
            return median(gaps) if gaps else 99.0

        best = min(sorted(set(vs.values())), key=miss)
        if miss(best) <= 0.15 < miss(out[y]):
            out[y] = best
    return out


def read(paths: Sequence[Path]) -> dict[str, dict[str, dict[int, float]]]:
    """series: class: calendar year: percent, whole years only, one figure where filings differ."""
    seen: dict[Class, Seen] = defaultdict(lambda: defaultdict(dict))
    said: dict[Class, dict[int, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    load: dict[Class, float] = defaultdict(float)
    number_of: dict[str, int] = {}
    for p in paths:
        with p.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                tag = r["tag"].lower()
                m = re.fullmatch(r"annualreturn((?:19|20)\d\d)", tag)
                year = int(m.group(1)) if m else 0
                if tag == "annlrtrpct" and r["ddate"].endswith("1231"):
                    year = int(r["ddate"][:4])
                span = AVERAGE.fullmatch(tag)
                if not (year or span or tag == LOAD) or not r["series"] or r["measure"]:
                    continue
                v = tables.number(r["value"])
                if v is None or not -1 < v < 5:
                    continue
                who = tables.owner(r)
                acc = number_of.setdefault(r["acc"], len(number_of))
                if tag == LOAD:
                    load[who] = max(load[who], v)
                elif span:
                    said[who][acc][span.group(1)] = v * 100
                elif v != 0:  # zeros are filed for years before the fund existed
                    seen[who][year][acc] = v * 100
    out: dict[str, dict[str, dict[int, float]]] = defaultdict(dict)
    for who, years in seen.items():
        last: dict[int, int] = {}
        for y, vs in years.items():
            for acc in vs:
                last[acc] = max(last.get(acc, 0), y)
        # what an owner who paid the entry charge got, put back to what the fund did
        paid = (1 - load[who]) ** 0.2 if load[who] < 0.1 else 1.0
        fives = {
            acc: (last[acc], ((1 + x["year05"] / 100) / paid - 1) * 100)
            for acc, x in said[who].items()
            if acc in last and "year05" in x
        }
        begun = part_year(min(years), last, said[who])
        out[who[0]][who[1]] = {y: v for y, v in settle(years, fives).items() if y > begun}
    return {s: {c: ys for c, ys in cs.items() if ys} for s, cs in out.items()}


def part_year(first: int, last: Mapping[int, int], said: Mapping[int, Mapping[str, float]]) -> int:
    """The newest year that was not whole, 0 if none.

    A filing that lists five years but gives an average since inception, and none over five years,
    says that the fund opened during the oldest of the five.
    """
    young, old = 0, 9999
    for acc, end in last.items():
        x = said.get(acc, {})
        if "year05" in x:
            old = min(old, end - 4)
        elif "sinceinception" in x and "year01" in x and first <= end - 4:
            young = max(young, end - 4)
    return young if young < old else 0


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
