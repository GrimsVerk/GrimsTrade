"""Turns fund records into verdicts, near-copies and the two files the page reads."""

from __future__ import annotations

import json
import re
from collections.abc import Container, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from statistics import pstdev

import numpy as np

from fundtwins import annual, cost, luck, match, panel, yardstick
from fundtwins.index_names import near_miss
from fundtwins.luck import F

MIN_MONTHS = 60
DRAWS = 2000
FALSE_ALARM = 0.025  # for each of the two families, monthly and yearly: 5% together
_COLS = (
    "id t n c fam idx closed rep cap v edge lo hi months mix basis need fee assets twin why tfee "
    "te overlap drift real over price tprice skip"
)
COLUMNS = _COLS.split()


@dataclass
class Record:
    """One share class."""

    id: str
    series: str
    name: str
    label: str = ""
    ticker: str = ""
    family: str = ""
    fee: float | None = None  # fraction a year, after waivers
    assets: float = 0.0  # whole fund, dollars
    kind: str = "mixed"
    index: str | None = None  # comparable key
    index_name: str = ""
    follows: bool = False  # an index fund, by its own filing
    leveraged: bool = False
    public: bool = True  # has a prospectus the public can buy from
    captive: bool = False  # held through insurance, a plan or another fund: no free switch
    exchange_traded: bool = False
    closed: str = ""
    price: float | None = None
    per_year: int = 12  # returns a year: monthly funds, quarterly metal and coin trusts
    returns: dict[int, float] = field(default_factory=dict)
    weights: dict[str, float] = field(default_factory=dict)
    countries: dict[str, float] = field(default_factory=dict)


@dataclass
class Rated:
    edge: luck.Edge
    mix: list[tuple[str, float]]
    verdict: str
    pick: bool = False  # on the looser 10% false-discovery list
    yearly: bool = False  # judged on calendar years


MONEY = re.compile(
    r"money market|money fund|cash (?:reserve|management|account|fund|portfolio)|liquid(?:ity)? "
    r"(?:asset|fund|reserve|portfolio)|government obligations fund|treasury (?:cash|obligations|"
    r"reserves|only)|daily (?:income|assets)|prime (?:obligations|cash|reserve)",
    re.I,
)


def like_cash(r: Record) -> bool:
    """Savings-like funds: there is no skill question, and tiny gaps to cash look like proof."""
    return bool(MONEY.search(r.name)) and not r.exchange_traded


def steady(r: Record, cash: Record) -> bool:
    """Monthly gap to a Treasury bill fund moves less than 0.12 points: savings-like."""
    gaps = [v - cash.returns[m] for m, v in r.returns.items() if m in cash.returns]
    return len(gaps) > 1 and pstdev(gaps) < 0.12


def rate_all(
    records: Sequence[Record],
    sticks: Sequence[Record],
    cash: Record,
    cut: int,
    seed: int = 20261222,
) -> dict[str, Rated]:
    """Verdict for every class with five years of months; fees and luck both counted."""
    pool = [
        r
        for r in records
        if r.per_year == 12
        and r.public
        and not r.leveraged  # built for single days, not for years
        and len(r.returns) >= MIN_MONTHS
        and not like_cash(r)
        and not steady(r, cash)
    ]
    first = min(min(r.returns) for r in pool)
    ids = {r.id: r.returns for r in [*pool, *sticks, cash]}
    x = panel.matrix(ids, [s.id for s in sticks], first, cut)
    c = panel.matrix(ids, [cash.id], first, cut)[:, 0]
    y = panel.matrix(ids, [r.id for r in pool], first, cut)
    known = np.isfinite(c) & np.isfinite(x).all(axis=1)
    out: dict[str, Rated] = {}
    resid = np.full(y.shape, np.nan)
    kept: list[int] = []
    for j, r in enumerate(pool):
        own = np.array([s.id != r.id and s.series != r.series for s in sticks])
        col = np.where(known, y[:, j], np.nan)
        if np.isfinite(col).sum() < MIN_MONTHS:
            continue
        e, cols, u = yardstick.rate(col, x[:, own], c)
        names = [s for s, o in zip(sticks, own, strict=True) if o]
        mix = [(names[k].ticker, b) for k, b in zip(cols, e.betas, strict=True)]
        out[r.id] = Rated(e, mix, "C")
        resid[:, j] = u
        kept.append(j)
    t = np.array([out[pool[j].id].edge.t for j in kept])
    null = luck.null_t(resid[:, kept], DRAWS, seed)
    sure = luck.stepdown(t, null, FALSE_ALARM)
    # chance of a t this large under no edge, from the same redraws, fund by fund
    p = (1 + (np.abs(null) >= np.abs(t)).sum(axis=0)) / (DRAWS + 1)
    loose = luck.bh(p, 0.10)
    for i, j in enumerate(kept):
        r, q = pool[j], out[pool[j].id]
        q.pick = bool(loose[i])
        if r.follows and not r.leveraged:
            q.verdict = "I"
        elif sure[i]:
            q.verdict = "S" if t[i] > 0 else "W"
    return out


def add_years(
    records: list[Record],
    rated: dict[str, Rated],
    years: Mapping[str, Mapping[str, Mapping[int, float]]],
    tickers: Mapping[str, str],
    known: Mapping[str, tuple[str, str, str]],
    kind: Mapping[str, Mapping[str, str]],
    cut: int,
) -> None:
    """Rates funds without five years of months on calendar years; adds those not yet listed."""
    of = {t: s for s, t in tickers.items()}
    shelf = {}
    for t in [*annual.SHELF, annual.CASH]:
        if of.get(t) in years:
            shelf[t] = annual.longest(years[of[t]])[1]
    done = {r.series for r in records if r.id in rated}
    by: dict[str, Record] = {r.id: r for r in records}
    pool = {}
    for s, classes in years.items():
        if s in done or MONEY.search(known.get(s, ("",))[0]):
            continue
        info = kind.get(s, {})
        geared = "leveraged or inverse" in near_miss(known.get(s, ("",))[0], "")
        if geared or "Y" in (info.get("is_money_market"), info.get("is_multi_inverse_index")):
            continue
        c, r = annual.longest(classes)
        if annual.wobble(r, shelf[annual.CASH]) >= 0.35:  # else a savings-like fund
            pool[c or s] = (s, r)
    got = annual.rate_all({c: r for c, (_, r) in pool.items()}, shelf, annual.CASH)
    order = list(got)
    sure = annual.holm([got[c][2] for c in order], FALSE_ALARM)
    for c, yes in zip(order, sure, strict=True):
        s, r = pool[c]
        e, mix, _ = got[c]
        if c not in by:
            name, label, tick = known.get(s, ("", "", ""))
            info = kind.get(s, {})
            by[c] = Record(
                id=c,
                series=s,
                name=name,
                label=label,
                ticker=tick,
                follows=info.get("is_index") == "Y" or bool(re.search(r"\bindex\b", name, re.I)),
                leveraged=info.get("is_multi_inverse_index") == "Y"
                or "leveraged or inverse" in near_miss(name, ""),
                closed=str(max(r)) if max(r) < cut // 12 - 2 else "",
            )
            records.append(by[c])
        rec = by[c]
        verdict = "I" if rec.follows and not rec.leveraged else "C"
        if yes and verdict == "C":
            verdict = "S" if e.t > 0 else "W"
        rated[c] = Rated(e, mix, verdict, yearly=True)


def as_fund(r: Record) -> match.Fund:
    return match.Fund(
        id=r.id,
        name=f"{r.name} {r.label}",
        fee=r.fee or 0.0,
        assets=r.assets,
        kind=r.kind,
        index=r.index,
        weights=r.weights,
        countries=r.countries,
        returns=r.returns,
        exchange_traded=r.exchange_traded,
        per_year=r.per_year,
    )


def prefilter(records: Sequence[Record], targets: Sequence[Record], cut: int) -> F:
    """Correlation of every record with every target over the 36 months to the cut-off."""
    first = cut - 35

    def z(rs: Sequence[Record]) -> F:
        m = panel.matrix({r.id: r.returns for r in rs}, [r.id for r in rs], first, cut)
        m = m - np.nanmean(np.where(np.isfinite(m).any(axis=0), m, 0.0), axis=0)
        bad = np.isnan(m).any(axis=0)
        m = np.where(bad, 0.0, m)
        s = np.sqrt((m**2).sum(axis=0))
        out: F = m / np.where(s > 0, s, 1)
        return out

    c: F = z(records).T @ z(targets)
    return c


def find_twins(
    records: Sequence[Record], cut: int, rule: match.Rule | None = None
) -> dict[str, tuple[str, match.Verdict]]:
    """Cheapest passing copy of every living fund, among funds anyone can buy on an exchange."""
    r = rule or match.Rule()
    live = [a for a in records if not a.closed and a.fee is not None and not a.leveraged]
    targets = [
        b for b in live if b.exchange_traded and b.assets >= r.min_assets and b.fee is not None
    ]
    monthly = prefilter(live, targets, cut)
    kinds = np.array([[a.per_year != 12 and a.index == b.index for b in targets] for a in live])
    corr: F = np.where(kinds, 1.0, monthly)
    funds = [as_fund(b) for b in targets]
    fees = np.array([b.fee for b in targets], dtype=float)
    out: dict[str, tuple[str, match.Verdict]] = {}
    for i, a in enumerate(live):
        near = np.nonzero((corr[i] > 0.97) & (fees <= (a.fee or 0) - r.min_gap + 1e-9))[0]
        got = match.best(as_fund(a), [funds[k] for k in near if targets[k].series != a.series], r)
        if got:
            out[a.id] = (got[0].id, got[1])
    return out


def same_group(
    records: Sequence[Record], sticks: Sequence[Record], cut: int, rule: match.Rule | None = None
) -> dict[str, str]:
    """The rival method: the cheapest exchange-traded fund in the same group, where a fund's group
    is the single yardstick it moves with most. Same size and fee-gap limits, nothing else."""
    r = rule or match.Rule()
    live = [
        a
        for a in records
        if not a.closed and a.fee is not None and not a.leveraged and a.per_year == 12
    ]
    corr = prefilter(live, sticks, cut)
    group = {a.id: int(np.argmax(c)) for a, c in zip(live, corr, strict=True) if c.max() > 0}
    shop: dict[int, list[Record]] = {}
    for b in live:
        if b.exchange_traded and b.assets >= r.min_assets and b.id in group:
            shop.setdefault(group[b.id], []).append(b)
    out = {}
    for a in live:
        near = [b for b in shop.get(group.get(a.id, -1), []) if b.series != a.series]
        if near:
            b = min(near, key=lambda b: (round(b.fee or 0, 6), -b.assets, b.id))
            if (a.fee or 0) - (b.fee or 0) >= r.min_gap - 1e-9:
                out[a.id] = b.id
    return out


def unjudged(r: Record, cash: Record | None) -> str:
    """Why a class has no verdict: h holds a metal or coin, g geared, p not sold to the public,
    c savings-like, s too few months."""
    if r.kind in ("metal", "coin"):
        return "h"
    if r.leveraged:
        return "g"
    if not r.public:
        return "p"
    if like_cash(r) or (cash is not None and steady(r, cash)):
        return "c"
    return "s"


def representative(records: Sequence[Record], rated: Container[str] = ()) -> set[str]:
    """One class per fund for the counts: judged, then longest record, then lowest fee."""

    def rank(r: Record) -> tuple[bool, int, float, str]:
        return (r.id in rated, len(r.returns), -(r.fee or 9), r.id)

    best: dict[str, Record] = {}
    for r in records:
        b = best.get(r.series)
        if b is None or rank(r) > rank(b):
            best[r.series] = r
    return {b.id for b in best.values()}


def overpaid(
    records: Sequence[Record], twins: Mapping[str, tuple[str, match.Verdict]]
) -> dict[str, float]:
    """Dollars a year per fund, once per fund: at its cheapest class, so a lower bound.

    Filings give assets per fund and not per class. A fund whose cheapest class has no cheaper
    copy counts as zero, even if its other classes overpay. Funds held through insurance or another
    fund are left out: their owners cannot simply switch.
    """
    by = {r.id: r for r in records}
    cheap: dict[str, Record] = {}
    for r in records:
        if r.fee is not None and not r.closed and not r.captive:
            b = cheap.get(r.series)
            if b is None or (r.fee, r.id) < (b.fee or 0, b.id):
                cheap[r.series] = r
    out = {}
    for r in cheap.values():
        if r.id in twins:
            twin = by[twins[r.id][0]]
            assert r.fee is not None and twin.fee is not None
            out[r.series] = cost.yearly_saving(r.assets, r.fee, twin.fee)
    return out


COINS = (
    "Cheaper trusts hold the same coin. We name none as a copy, because filings give their values "
    "only once a quarter, at different hours, and that is too rough to confirm it."
)


def why(a: Record, b: Record, v: match.Verdict) -> str:
    if a.kind in ("metal", "coin"):
        return "Both hold the same thing and nothing else."
    same = f"Both follow the same index and share {v.overlap:.0%} of their holdings."
    if v.grade == "same index":
        return same if a.kind == "shares" else "Both follow the same index."
    return f"They follow different indexes but share {v.overlap:.0%} of their holdings."


def write(
    out: Path,
    records: Sequence[Record],
    rated: Mapping[str, Rated],
    twins: Mapping[str, tuple[str, match.Verdict]],
    meta: Mapping[str, object],
    cash: Record | None = None,
) -> None:
    by = {r.id: r for r in records}
    rep = representative(records, rated)
    over = overpaid(records, twins)
    paid: set[str] = set()

    def f(v: float | None, d: int) -> str:
        return "" if v is None else f"{v:.{d}f}"

    lines = ["\t".join(COLUMNS)]
    for r in sorted(records, key=lambda r: (r.fee is None, r.fee or 0, r.id)):
        row = dict.fromkeys(COLUMNS, "")
        row |= {
            "id": r.id, "t": r.ticker, "n": r.name, "c": r.label, "fam": r.family,
            "idx": r.index_name, "closed": r.closed, "rep": "1" if r.id in rep else "",
            "cap": "1" if r.captive else "",
            "v": "N", "fee": f(None if r.fee is None else r.fee * 100, 3),
            "assets": f(r.assets, 0) if r.assets else "",
            "price": f(r.price if r.exchange_traded else 0.0, 2),
            "skip": "" if r.id in rated else unjudged(r, cash),
        }  # fmt: skip
        if r.id in rated:
            q = rated[r.id]
            e = q.edge
            side = 1.99 * e.se
            if q.yearly:
                side = annual.reach(e.months // 12 - 1 - len(e.betas)) * e.se
            row |= {
                "v": q.verdict, "edge": f(e.yearly, 2), "lo": f(e.yearly - side, 2),
                "hi": f(e.yearly + side, 2), "months": str(e.months),
                "mix": ";".join(f"{k}:{b:.2f}" for k, b in q.mix if round(b, 2)),
                "basis": "y" if q.yearly else "m",
                "need": f(luck.years_needed(e.te), 0),
            }  # fmt: skip
        if r.kind == "coin" and not r.closed:
            row["why"] = COINS
        if r.id in twins:
            twin, v = twins[r.id]
            t = by[twin]
            assert t.fee is not None and v.track is not None
            row |= {
                "twin": twin, "why": why(r, t, v), "tfee": f(t.fee * 100, 3),
                "te": f(v.track.te, 2), "overlap": f(v.overlap, 3), "drift": f(v.track.drift, 2),
                "real": f(v.track.realised, 2), "tprice": f(t.price, 2),
            }  # fmt: skip
            if r.series in over and r.series not in paid:
                paid.add(r.series)
                row["over"] = f(over[r.series], 0)
        lines.append("\t".join(str(row[c]).replace("\t", " ").replace("\n", " ") for c in COLUMNS))
    out.mkdir(parents=True, exist_ok=True)
    (out / "funds.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "meta.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
