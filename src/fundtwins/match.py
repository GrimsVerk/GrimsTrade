"""When is one fund a near-copy of another? Holdings and index first, returns only to confirm.

The rule was written down before any filing was read (docs/fund-twins.md) and every later change
is counted there.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from fundtwins.index_names import near_miss

# These change a fund even when the prospectus names the same index.
ALWAYS = {
    "currency hedged", "values screen", "equal weight", "leveraged or inverse",
    "covered call or buffer", "fixed end date", "one US state", "without China",
}  # fmt: skip


@dataclass(frozen=True)
class Rule:
    min_gap: float = 0.0002  # fee gap as a fraction: 0.02% a year
    min_assets: float = 100e6  # a copy smaller than this may close
    same_index_overlap: float = 0.80  # shares: same index, some funds hold a sample
    other_index_overlap: float = 0.90  # different index, nearly the same holdings
    country_gap: float = 0.02  # the Canada rule
    country_gap_same: float = 0.05  # one index, but holdings reported up to two months apart
    months: int = 36
    metal_quarters: int = 4  # holding the same metal is certain; returns only confirm it
    max_te: float = 1.0  # percent a year
    beta: tuple[float, float] = (0.97, 1.03)
    max_drift: float = 0.30  # percent a year left after both fees are added back
    max_te_same: float = 1.5  # same index: a different closing time can add noise


@dataclass(frozen=True)
class Fund:
    id: str
    name: str
    fee: float
    assets: float
    kind: str  # "shares", "bonds", "metal", "coin", "mixed"
    index: str | None = None
    weights: Mapping[str, float] = field(default_factory=dict)
    countries: Mapping[str, float] = field(default_factory=dict)
    returns: Mapping[int, float] = field(default_factory=dict)  # month number: percent
    exchange_traded: bool = False
    per_year: int = 12


@dataclass(frozen=True)
class Tracking:
    months: int
    te: float
    beta: float
    corr: float
    drift: float  # copy minus original, percent a year, fees added back
    realised: float  # copy minus original, percent a year, as investors got it


def overlap(a: Mapping[str, float], b: Mapping[str, float]) -> float:
    """Share of the two portfolios that is the same thing, 0 to 1."""
    if len(a) > len(b):
        a, b = b, a
    return sum(min(w, b[k]) for k, w in a.items() if k in b and w > 0 and b[k] > 0)


def country_gap(a: Mapping[str, float], b: Mapping[str, float]) -> float:
    """Largest difference in any one country's weight."""
    return max((abs(a.get(k, 0.0) - b.get(k, 0.0)) for k in {*a, *b}), default=0.0)


def tracking(a: Fund, b: Fund, last: int, least: int = 12) -> Tracking | None:
    """How ``b`` followed ``a`` over their newest ``last`` common periods."""
    if a.per_year != b.per_year:
        return None
    common = sorted(a.returns.keys() & b.returns.keys())[-last:]
    n = len(common)
    if n < least:
        return None
    x = [a.returns[m] for m in common]
    y = [b.returns[m] for m in common]
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((v - mx) ** 2 for v in x)
    syy = sum((v - my) ** 2 for v in y)
    sxy = sum((v - mx) * (w - my) for v, w in zip(x, y, strict=True))
    if sxx <= 0 or syy <= 0:
        return None
    diff = [w - v for v, w in zip(x, y, strict=True)]
    md = sum(diff) / n
    te = math.sqrt(sum((d - md) ** 2 for d in diff) / (n - 1) * a.per_year)
    return Tracking(
        months=n * 12 // a.per_year,
        te=te,
        beta=sxy / sxx,
        corr=sxy / math.sqrt(sxx * syy),
        drift=md * a.per_year - (a.fee - b.fee) * 100,
        realised=md * a.per_year,
    )


@dataclass(frozen=True)
class Verdict:
    ok: bool
    grade: str  # "same index", "nearly the same holdings", or ""
    reasons: tuple[str, ...]  # why not
    overlap: float
    track: Tracking | None


def judge(a: Fund, b: Fund, rule: Rule | None = None) -> Verdict:
    """Is ``b`` a cheaper near-copy of ``a``?"""
    r = rule or Rule()
    why: list[str] = []
    if a.fee - b.fee < r.min_gap - 1e-9:
        why.append("fee gap too small")
    if b.assets < r.min_assets:
        why.append("copy too small")
    if a.kind != b.kind:
        why.append("different kind of asset")
    same = a.index is not None and a.index == b.index
    share = overlap(a.weights, b.weights)
    label_a, label_b = f"{a.name} {a.index or ''}", f"{b.name} {b.index or ''}"
    misses = [m for m in near_miss(label_a, label_b) if not same or m in ALWAYS]
    why += [f"differs in: {m}" for m in misses]
    grade = "same index" if same else "nearly the same holdings"
    if a.kind == "shares":
        need = r.same_index_overlap if same else r.other_index_overlap
        if share < need:
            why.append(f"only {share:.0%} of holdings shared")
        gap = country_gap(a.countries, b.countries)
        if gap > (r.country_gap_same if same else r.country_gap):
            why.append(f"a country differs by {gap:.0%} of the fund")
    elif a.kind in ("metal", "coin"):
        if share < 0.98:
            why.append("not the same metal or coin")
    elif not same and share < r.other_index_overlap:
        why.append("bonds: no shared index and too few shared holdings")
    if a.kind in ("metal", "coin"):
        t = tracking(a, b, r.months // 3, r.metal_quarters)
    else:
        t = tracking(a, b, r.months)
    if t is None or (t.months < r.months and a.kind not in ("metal", "coin")):
        why.append("too few common months of returns")
    if t is not None:
        if t.te > (r.max_te_same if same else r.max_te):
            why.append(f"wobbles {t.te:.2f}% a year around it")
        if not r.beta[0] <= t.beta <= r.beta[1]:
            why.append(f"moves {t.beta:.2f} for 1")
        slack = max(r.max_drift, 2 * t.te / math.sqrt(t.months / 12)) if same else r.max_drift
        if abs(t.drift) > slack:
            why.append(f"returns drift {t.drift:+.2f}% a year beyond the fees")
    return Verdict(not why, grade if not why else "", tuple(why), share, t)


def best(
    a: Fund, candidates: Sequence[Fund], rule: Rule | None = None
) -> tuple[Fund, Verdict] | None:
    """Cheapest passing copy; the larger fund when fees tie."""
    good = [(b, v) for b in candidates if b.id != a.id and (v := judge(a, b, rule)).ok]
    return min(good, key=lambda p: (round(p[0].fee, 6), -p[0].assets), default=None)
