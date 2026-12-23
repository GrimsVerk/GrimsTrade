"""Cheaper near-copies among Swedish funds, and their one check on the sealed year.

Rules: docs/fund-twins-sweden.md, fixed before any two funds were compared.

Usage: python -m fundtwins.sweden pairs --data DIR
       python -m fundtwins.sweden score --data DIR --sealed DIR
The second is run once, by the holder of the sealed folder.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from statistics import median, stdev

from fundtwins import match, tables

LAST_OPEN = "2025Q3"
SEALED = ("2025Q4", "2026Q1", "2026Q2", "2026Q3")
RULE = match.Rule(min_gap=0.0010, min_assets=100e6)
MAX_VOL_GAP = 1.0
ONE_SIDED = 0.01  # a holding this large that the other fund lacks altogether: a screen
COVER = 90.0  # percent of a fund whose prices are known at both ends of a quarter
KEEP_SAME, KEEP_OTHER = 0.70, 0.80  # shared holdings asked for at the end of the sealed year
MAX_TE, MAX_LAG, MAX_FAIL = 1.5, 0.5, 0.10
RIVAL = "rival, same funds: cheapest of the same kind and country"
NOT_OPEN = re.compile(
    r"pension|premie|institution|försäkring|\bAP7\b|tjänste|avtal|stiftelse", re.I
)
_LOOSE = re.compile(
    r"\b(?:index|indices|net|gross|total|return|returns|tr|nr|ntr|gtr|sek|eur|usd|in|the|"
    r"\d{1,3}[.,]\d\d)\b|[(),;%*]",
    re.I,
)


# Benchmarks are often reported as a code, or as "none"; names are Swedish. Both are put in the
# plain English the near-copy rule reads.
_NO_INDEX = re.compile(r"saknas|^n/a$", re.I)
_ENGLISH = [
    (re.compile(k, re.I), v)
    for k, v in (
        (r"\bOMX(SB|S30|C25|H25)ESG\w*", r"OMX \1 ESG Responsible"),
        (r"\bOMX SBXCAP\b", "OMX Stockholm Benchmark Cap"),
        (r"\bSIX ?PRX\b", "SIX Portfolio"),
        (r"\bCSRX(?:SE)?\b|\bcarn\w* (?:sm|sc|se sc|small)\b(?: cap)?", "Carnegie Small Cap"),
        (r"\bSIX(30|SE\w*?)SRI(?:GI)?\b", r"SIX \1 SRI"),
        (r"ex client defined securities", "screened"),
        (r"\bT-?BILL\b", "Treasury Bill"),
        (r"\bsmåbolag\w*", "small cap"),
        (r"\b(?:mikro|micro)(?:bolag|cap)\w*", "micro"),
        (r"\bmedelstora\b|\bmidi\b", "mid"),
        (r"\bhållbar\w*|\bklimat\w*|\bgrön\w*|\bansvar\w*|\bfossil\w*|\betisk\w*", "sustainable"),
        (r"\w*utdel\w*", "dividend"),
        (r"\btillväxt(?!marknad)\w*", "growth"),
        (r"\bvärde(?!papper)\w*", "value"),
        (r"\bvalutasäkra\w*", "hedged"),
    )
]
# Part of these funds goes to a charity: a choice, not a cost that a cheaper fund saves.
_CHARITY = re.compile(
    r"\bWWF\b|världsnatur|cancer|\bideell\b|humanfond|idéer för livet|\bgodfond\b", re.I
)


def english(text: str) -> str:
    for rx, new in _ENGLISH:
        text = rx.sub(new, text)
    return text


@dataclass
class Report:
    """One fund at one quarter-end."""

    id: str
    isin: str
    name: str
    house: str
    fees: dict[str, float]  # class: percent a year, fixed part
    extra: bool  # some class also takes a share of the gains
    size: float  # kronor
    vol: float | None
    index: str
    holdings: dict[str, float] = field(default_factory=dict)  # ISIN: fraction of the fund
    lands: dict[str, float] = field(default_factory=dict)
    prices: dict[str, float] = field(default_factory=dict)  # ISIN: kronor
    debt: float = 0.0
    funds: float = 0.0

    @property
    def fee(self) -> float | None:
        return max(self.fees.values()) if self.fees else None

    @property
    def low(self) -> float | None:
        return min(self.fees.values()) if self.fees else None

    @property
    def kind(self) -> str:
        shares = sum(self.holdings.values()) - self.debt - self.funds
        if shares >= 0.75:
            return "shares"
        return "bonds" if self.debt >= 0.75 else "mixed"


def number(text: str | None) -> float | None:
    return tables.number((text or "").strip().replace(",", ".").replace("\xa0", ""))


def index_key(text: str) -> str:
    if _NO_INDEX.search(text):
        return ""
    return " ".join(sorted(set(_LOOSE.sub(" ", english(text).lower().replace("-", " ")).split())))


def parse(body: bytes) -> Report | None:
    root = ET.fromstring(body)
    ns = {"f": root.tag[1:].split("}")[0]}
    info = root.find("f:Fondinformation", ns)
    if info is None or info.findtext("f:Fondförmögenhet", None, ns) is None:
        return None  # reported as not active

    def text(e: ET.Element, path: str) -> str:
        return (e.findtext(path, "", ns) or "").strip()

    fees: dict[str, float] = {}
    one = "f:Förvaltningsavgift/f:UtanAndelsklasser/f:Förvaltningsavgift_fast"
    v = number(text(info, one))
    if v is not None:
        fees[""] = v
    for k in info.iterfind("f:Förvaltningsavgift/f:MedAndelsklasser/f:Förvaltningsavgift", ns):
        v = number(text(k, "f:Förvaltningsavgift_Typ/f:Förvaltningsavgift_fast"))
        if v is not None:
            fees[text(k, "f:Andelsklass_namn")] = v
    index = [
        (e.text or "").strip() for e in info.iterfind("f:Jämförelseindex/f:Jämförelseindex", ns)
    ]
    index.append((info.findtext("f:Jämförelseindex", "", ns) or "").strip())
    extra = any("Prestationsbaserad" in e.tag for e in info.iter())
    r = Report(
        id=text(info, "f:Fond_institutnummer"),
        isin=text(info, "f:Fond_ISIN-kod"),
        name=text(info, "f:Fond_namn"),
        house=(root.findtext("f:Bolagsinformation/f:Fondbolag_namn", "", ns) or "").strip(),
        fees=fees,
        extra=extra,
        size=number(text(info, "f:Fondförmögenhet")) or 0.0,
        vol=number(text(info, "f:Standardavvikelse_24_månader")),
        index="; ".join(x for x in index if x),
    )
    for h in info.iterfind("f:FinansiellaInstrument/f:FinansielltInstrument", ns):
        code = text(h, "f:ISIN-kod_instrument").upper()
        w = number(text(h, "f:Andel_av_fondförmögenhet_instrument"))
        sort = text(h, "f:Tillgångsslag_enligt_LVF_5_kap")
        if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d", code) or w is None or sort[:5] == "Deriv":
            continue
        w /= 100
        r.holdings[code] = r.holdings.get(code, 0.0) + w
        land = text(h, "f:Landkod_Emittent")
        r.lands[land] = r.lands.get(land, 0.0) + w
        if number(text(h, "f:Nominellt_belopp")):
            r.debt += w
        elif sort == "Fondandel":
            r.funds += w
        p = number(text(h, "f:Kurs_som_använts_vid_värdering_av_instrumentet"))
        fx = number(text(h, "f:Valutakurs_instrument"))
        if p and fx and p > 0 and fx > 0:
            r.prices[code] = p * fx
    return r


def read(path: Path) -> dict[str, Report]:
    """fund: its newest report of that quarter."""
    out: dict[str, tuple[str, Report]] = {}
    with zipfile.ZipFile(path) as z:
        for i in z.infolist():
            if not i.filename.endswith(".xml"):
                continue
            r = parse(z.read(i))
            stamp = i.filename[:-4].rsplit("_", 1)[-1]
            if r and (r.id not in out or stamp > out[r.id][0]):
                out[r.id] = (stamp, r)
    return {k: r for k, (_, r) in out.items()}


def quarter(q: str) -> int:
    """Month number of the quarter's last month, as in the US files."""
    return int(q[:4]) * 12 + int(q[5]) * 3 - 1


def prices(reports: Mapping[str, Report]) -> dict[str, float]:
    seen: dict[str, list[float]] = defaultdict(list)
    for r in reports.values():
        for k, p in r.prices.items():
            seen[k].append(p)
    return {k: median(v) for k, v in seen.items()}


def implied(r: Report, start: Mapping[str, float], end: Mapping[str, float]) -> float | None:
    """What the holdings did from one quarter-end to the next, in percent, before fees."""
    known = grown = 0.0
    whole = sum(r.holdings.values())
    for k, w in r.holdings.items():
        if k in start and k in end:
            x = end[k] / start[k] - 1
            if -0.6 < x < 1.5:  # beyond this it is a split or a wrong price
                known += w
                grown += w * x
    if whole <= 0 or 100 * known < COVER * max(whole, 0.9):
        return None
    return 100 * grown / known


def returns(quarters: Mapping[str, Mapping[str, Report]]) -> dict[str, dict[int, float]]:
    """fund: month: percent in that quarter, after the fee of its dearest class."""
    order = sorted(quarters)
    table = {q: prices(quarters[q]) for q in order}
    out: dict[str, dict[int, float]] = defaultdict(dict)
    for a, b in zip(order, order[1:], strict=False):
        if quarter(b) - quarter(a) != 3:
            continue
        for k, r in quarters[a].items():
            x = implied(r, table[a], table[b])
            if x is not None and r.fee is not None:
                out[k][quarter(b)] = x - r.fee / 4
    return dict(out)


def as_fund(r: Report, got: Mapping[int, float], key: str) -> match.Fund:
    return match.Fund(
        id=r.id,
        name=english(r.name),
        fee=(r.fee or 0.0) / 100,
        assets=r.size,
        kind=r.kind,
        index=key or None,
        weights=r.holdings,
        countries=r.lands,
        returns=got,
        exchange_traded=True,
        per_year=4,
    )


def region(r: Report) -> str:
    top = max(r.lands.items(), key=lambda kv: kv[1], default=("", 0.0))
    return top[0] if top[1] >= 0.5 else "world"


def ordinary(r: Report) -> bool:
    """Meant for ordinary savers, going by its name."""
    return bool(r.fees) and not NOT_OPEN.search(r.name)


def may_copy(r: Report) -> bool:
    return ordinary(r) and not r.extra and r.size >= RULE.min_assets


def vol_gap(a: Report, b: Report) -> float | None:
    return None if a.vol is None or b.vol is None else abs(a.vol - b.vol)


def one_sided(a: Mapping[str, float], b: Mapping[str, float]) -> float:
    """The largest holding that the other fund does not have at all."""
    return max(
        [w for k, w in a.items() if k not in b] + [w for k, w in b.items() if k not in a],
        default=0.0,
    )


def judge(a: match.Fund, b: match.Fund) -> match.Verdict:
    """The US rule, with an ethical screen read from the holdings, not from the words.

    Names and benchmarks here hide some screens and announce others that both funds apply.
    """
    v = match.judge(a, b, RULE)
    why = [w for w in v.reasons if w != "differs in: values screen"]
    if (miss := one_sided(a.weights, b.weights)) >= ONE_SIDED:
        why.append(f"one fund lacks a holding that is {miss:.1%} of the other")
    same = a.index is not None and a.index == b.index
    grade = "same index" if same else "nearly the same holdings"
    return replace(v, ok=not why, grade="" if why else grade, reasons=tuple(why))


def find(
    now: Mapping[str, Report], got: Mapping[str, Mapping[int, float]]
) -> tuple[list[tuple[Report, Report, match.Verdict]], list[tuple[Report, Report]]]:
    """Our pairs (every passing copy, cheapest first) and the rival's (one each)."""
    funds = {k: as_fund(r, got.get(k, {}), index_key(r.index)) for k, r in now.items()}
    shop = [r for r in now.values() if may_copy(r)]
    ours, rival = [], []
    for a in sorted(now.values(), key=lambda r: r.id):
        if a.fee is None or not ordinary(a):
            continue
        good = []
        for b in shop:
            if b.id == a.id or (b.fee or 0) > a.fee - 100 * RULE.min_gap + 1e-9:
                continue
            gap = vol_gap(a, b)
            if gap is None or gap > MAX_VOL_GAP:
                continue
            if bool(_CHARITY.search(a.name)) != bool(_CHARITY.search(b.name)):
                continue
            v = judge(funds[a.id], funds[b.id])
            # the US rule lets bond and mixed funds pass on one benchmark alone; here it does not
            if v.ok and v.overlap >= RULE.same_index_overlap:
                good.append((b, v))
        good.sort(key=lambda p: (p[0].fee or 0, -p[0].size, p[0].id))
        ours += [(a, b, v) for b, v in good]
        near = [
            b
            for b in shop
            if b.id != a.id
            and (b.fee or 0) <= a.fee - 100 * RULE.min_gap + 1e-9
            and (b.kind, region(b)) == (a.kind, region(a))
        ]
        if near:
            rival.append((a, min(near, key=lambda b: (b.fee or 0, -b.size, b.id))))
    return ours, rival


def pairs(data: Path) -> None:
    quarters = {p.stem: read(p) for p in sorted((data / "se").glob("*.zip")) if p.stem <= LAST_OPEN}
    now = quarters[LAST_OPEN]
    got = returns(quarters)
    ours, rival = find(now, got)
    full = sum(len(v) >= RULE.months // 3 for v in got.values())
    print("quarters", len(quarters), "funds now", len(now), "with three years of returns", full)
    print("originals with a copy", len({a.id for a, *_ in ours}), "rival names", len(rival))
    first = {a.id: b.id for a, b, _ in reversed(ours)}  # each original's cheapest copy
    for name in ("se_candidates.csv", "se_pairs.csv"):
        rows = [p for p in ours if name == "se_candidates.csv" or first[p[0].id] == p[1].id]
        with (data / name).open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(
                ["id", "twin", "isin", "twin_isin", "name", "twin_name", "house", "twin_house",
                 "grade",
                 "fee", "low", "twin_fee", "size", "twin_size", "overlap", "te", "drift", "vol",
                 "twin_vol", "index", "twin_index"]
            )  # fmt: skip
            for a, b, v in rows:
                assert v.track is not None
                w.writerow(
                    [a.id, b.id, a.isin, b.isin, a.name, b.name, a.house, b.house, v.grade, a.fee,
                     a.low, b.fee, round(a.size), round(b.size), round(v.overlap, 3),
                     round(v.track.te, 2), round(v.track.drift, 2), a.vol, b.vol, a.index, b.index]
                )  # fmt: skip
    with (data / "se_rivals.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "twin", "name", "grade"])
        for a, b in rival:
            w.writerow([a.id, b.id, f"{a.name} to {b.name}", ""])


def check(
    a: Sequence[Report], b: Sequence[Report], ra: Mapping[int, float], rb: Mapping[int, float],
    same: bool,
) -> tuple[str, str]:  # fmt: skip
    """("pass", "fail" or "missing", detail) for the reports of one pair at the last quarter."""
    x, y = a[-1], b[-1]
    gap = vol_gap(x, y)
    months = [quarter(q) for q in SEALED]
    if x.fee is None or y.fee is None or gap is None:
        return "missing", "fee or volatility not reported"
    if not all(m in ra and m in rb for m in months):
        return "missing", "returns cannot be worked out for all four quarters"
    d = [rb[m] - ra[m] for m in months]
    te, lag, share = 2 * stdev(d), sum(d), match.overlap(x.holdings, y.holdings)
    bad = []
    if y.fee >= x.fee:
        bad.append("fee no longer lower")
    if share < (KEEP_SAME if same else KEEP_OTHER):
        bad.append("holdings drifted apart")
    if gap > MAX_VOL_GAP:
        bad.append("reported volatility differs")
    if te > MAX_TE:
        bad.append("wobble")
    if lag < -MAX_LAG:
        bad.append("returned less")
    seen = (
        f"shared {share:.0%}, volatility gap {gap:.2f}, wobble {te:.2f}, "
        f"copy minus original {lag:+.2f}"
    )
    return ("fail" if bad else "pass"), "; ".join([*bad, seen])


def score(data: Path, sealed: Path) -> dict[str, object]:
    quarters = {LAST_OPEN: read(data / "se" / f"{LAST_OPEN}.zip")}
    quarters |= {q: read(sealed / f"{q}.zip") for q in SEALED}
    got = returns(quarters)
    end = quarters[SEALED[-1]]
    out: dict[str, object] = {
        name: hashlib.sha256((data / name).read_bytes()).hexdigest()[:16]
        for name in ("se_pairs.csv", "se_rivals.csv")
    }
    lines: dict[str, list[dict[str, str]]] = {}
    for part, name in (("pairs", "se_pairs.csv"), (RIVAL, "se_rivals.csv")):
        with (data / name).open(encoding="utf-8", newline="") as f:
            lines[part] = list(csv.DictReader(f))
    named = {r["id"] for r in lines["pairs"]}
    for part, every in lines.items():
        rows = [r for r in every if r["id"] in named]
        lists: dict[str, list[str]] = {"pass": [], "fail": [], "missing": []}
        for r in rows:
            i, j = r["id"], r["twin"]
            if i not in end or j not in end:
                lists["missing"].append(f"{r['name']}: no report at the end")
                continue
            how, why = check(
                [end[i]], [end[j]], got.get(i, {}), got.get(j, {}), r["grade"] == "same index"
            )
            lists[how].append(f"{r['name']}: {why}")
        n = len(lists["pass"]) + len(lists["fail"])
        ok = n > 0 and len(lists["fail"]) <= n * MAX_FAIL
        out[part] = {
            "pairs": len(rows), "scored": n, "passed": len(lists["pass"]),
            "held up": lists["pass"], "failed": lists["fail"], "missing": lists["missing"],
            "verdict": "pass" if ok else "fail",
        }  # fmt: skip
    return out


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=["pairs", "score"])
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--sealed", type=Path)
    a = ap.parse_args(argv)
    if a.step == "pairs":
        pairs(a.data)
    elif a.sealed is None:
        ap.error("score needs --sealed")
    else:
        print(json.dumps(score(a.data, a.sealed), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
