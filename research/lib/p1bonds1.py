"""p1-bonds-1: trend's crash insurance on London-quoted sovereign bonds 1869-1926 (dataset P1).

    uv run python -I research/lib/p1bonds1.py before            # threshold counts only
    uv run python -I research/lib/p1bonds1.py run [--log] [--worlds N] [--check-worlds N]

Card: research/cards/p1-bonds-1.md. Data: private dataset P1's sovereign bond file (monthly
London quotes; academic, non-commercial research use, never committed or redistributed; only
statistics leave the cache). Its location is read from the private registry: `datasets.toml`
under `private_dir` of the gitignored `local.toml`, paths relative to the cache root. Short rate
for check 1: Bank of England, "A millennium of macroeconomic data" v3.1 (not OGL: personal or
internal non-commercial use, no series republished), jst-autocorr-2's cached long CSV.

Country indices: chained medians of sterling government-bond total returns (price plus one month
of the nominal coupon). The rule, episodes, scores, tests, fixed/rotation controls and the AR(1) /
block-bootstrap worlds are `insure1709`'s, `insure1`'s and `insurebonds1`'s code, unchanged; new
here are the loader, the pool's linked-cluster calendar and its threshold rule, per-segment null
parameters, the equal-slot book (check 9) and the report.
"""

from __future__ import annotations

import csv
import io
import math
import os
import re
import statistics
import sys
import tomllib
import zipfile
from collections import defaultdict
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness  # noqa: E402
import insure1 as i1  # noqa: E402
import insure1709 as i17  # noqa: E402
import insurebonds1 as ib  # noqa: E402

IDEA = "p1-bonds-1"
ym, ym_str = i17.ym, i17.ym_str
Levels = dict[int, float]

FIRST, LAST = ym(1869, 1), ym(1926, 12)
LADDER = (0.25, 0.20, 0.15, 0.10, 0.075, 0.05)
MIN_LINKED = 10  # threshold rule: largest rung with this many linked clusters
MIN_BOOK_FALLS = 5  # check 9's threshold rule on the book's holding index
TOO_FEW = 8  # "Too few falls" below this many linked clusters with I != 0
MIN_PAIRS = 3
WORLDS, CHECK_WORLDS, WORLD_ROT = 1000, 200, i17.WORLD_ROT
EXCLUDE = {"GBR", ""}
JST16 = {
    "AUS",
    "BEL",
    "CHE",
    "DEU",
    "DNK",
    "ESP",
    "FIN",
    "FRA",
    "GBR",
    "ITA",
    "JPN",
    "NLD",
    "NOR",
    "PRT",
    "SWE",
    "USA",
}
OUT = harness.RESEARCH / "results" / "p1-bonds-1.md"
COUPON = re.compile(r"(\d+(?:\.\d+)?)\s*%")


# --- loading (the raw file never leaves the cache) ---


@dataclass(frozen=True)
class Quote:
    sid: str
    iso: str
    m: int
    price: float
    coupon: float  # % of 100 nominal a year
    has_yield: bool


def coupon_of(name: str) -> float | None:
    hit = COUPON.search(name)
    return float(hit.group(1)) if hit else None


def keep_row(r: dict[str, str]) -> bool:
    return (
        r.get("Type") == "Government Bond"
        and r.get("Currency") == "GBP"
        and (r.get("CapitalPar") or "").strip() in ("100", "")
        and (r.get("ISO") or "") not in EXCLUDE
    )


def parse_rows(rows: Sequence[dict[str, str]] | object) -> list[Quote]:
    out = []
    for r in rows:  # type: ignore[attr-defined]
        if not keep_row(r):
            continue
        m = ym(int(r["Year"]), int(r["Month"]))
        if not FIRST <= m <= LAST:
            continue
        c = coupon_of(r.get("Name", ""))
        try:
            p = float(r.get("PriceMonthLate") or "")
        except ValueError:
            continue
        if c is None or not p > 0:
            continue
        out.append(Quote(r["NewID"], r["ISO"], m, p, c, bool((r.get("YieldInvt") or "").strip())))
    return out


def p1_bonds(config: Path = harness.ROOT / "local.toml") -> tuple[str, str]:
    """Private dataset P1's bond file as (zip path relative to the cache root, CSV member), from
    the private registry `<private_dir>/datasets.toml` (`[P1] bonds_zip`, `bonds_member`);
    `private_dir` comes from the gitignored local.toml (relative to that file). No source name or
    path is kept in the public repo."""
    if not config.exists():
        raise SystemExit(f"{config} missing: copy local.toml.example to local.toml and edit it")
    pdir = tomllib.loads(config.read_text()).get("private_dir")
    reg = (config.parent / os.path.expanduser(str(pdir)) / "datasets.toml") if pdir else None
    if reg is None or not reg.exists():
        raise SystemExit(
            f"private registry not found ({reg}): set private_dir in {config.name} to the folder "
            "that holds datasets.toml"
        )
    p1 = tomllib.loads(reg.read_text()).get("P1", {})
    if "bonds_zip" not in p1 or "bonds_member" not in p1:
        raise SystemExit(f"{reg} has no [P1] bonds_zip / bonds_member")
    return str(p1["bonds_zip"]), str(p1["bonds_member"])


def load_quotes(root: Path | None = None) -> list[Quote]:
    root = root or i17.cache_root()
    rel, member = p1_bonds()
    with zipfile.ZipFile(root / rel) as z:
        text = io.TextIOWrapper(z.open(member), encoding="utf-8", errors="replace")
        return parse_rows(csv.DictReader(text))


def country_levels(
    quotes: Sequence[Quote], income: str = "coupon", min_pairs: int = MIN_PAIRS
) -> tuple[dict[str, Levels], dict[str, int]]:
    """ISO -> chained median index of monthly log total returns (months with >= min_pairs
    securities priced in that month and the month before); income 'coupon' (c/12 every month),
    'none' (price only) or 'yield' (c/12 only in months with a printed YieldInvt)."""
    last: dict[str, Quote] = {}
    moves: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    secs: dict[str, set[str]] = defaultdict(set)
    for q in sorted(quotes, key=lambda x: (x.sid, x.m)):
        prev = last.get(q.sid)
        if prev is not None and prev.m == q.m - 1:
            inc = (
                q.coupon / 12 if income == "coupon" or (income == "yield" and q.has_yield) else 0.0
            )
            moves[q.iso][q.m].append(math.log((q.price + inc) / prev.price))
        last[q.sid] = q
        secs[q.iso].add(q.sid)
    out: dict[str, Levels] = {}
    for iso, by_m in moves.items():
        lev: Levels = {}
        lvl, prev_m = 100.0, None
        for m in sorted(by_m):
            if len(by_m[m]) < min_pairs:
                prev_m = None
                continue
            if prev_m is not None and m == prev_m + 1:
                lvl *= math.exp(statistics.median(by_m[m]))
            # else: the first counted month of a run is its base (its return is not used), so
            # a month with too few securities always leaves a gap between two runs
            lev[m] = lvl
            prev_m = m
        if lev:
            out[iso] = lev
    return out, {k: len(v) for k, v in secs.items()}


def boe_cash(root: Path | None = None) -> Levels:
    root = root or i17.cache_root()
    return i17.read_csv(root / i17.CSV_REL, [i17.CASH], last=LAST)[i17.CASH]


# --- segments, the pool calendar and the threshold ---


def pool_segs(
    levels: dict[str, Levels],
    cash: Levels | None = None,
    lag: int = 0,
    lo: int = FIRST,
    hi: int = LAST,
    drop: frozenset[str] = frozenset(),
) -> list[i17.Seg]:
    out = []
    for iso in sorted(levels):
        if iso not in drop:
            out += ib.make_segs(iso, levels[iso], cash, lag, lo, hi)
    return out


def link_months(spans: Sequence[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    """`insure1.link` on month spans: single linkage on overlapping [peak, trough] windows."""
    out: list[list[tuple[int, int]]] = []
    end = -1
    for a, b in sorted(spans):
        if out and a <= end:
            out[-1].append((a, b))
            end = max(end, b)
        else:
            out.append([(a, b)])
            end = b
    return out


@dataclass
class Count:
    d: float
    falls: int
    linked: int
    countries: int
    one_month: int


def fall_spans(segs: Sequence[i17.Seg], d: float) -> list[tuple[str, int, int]]:
    """Holding-level falls only (positions not read): (series, peak month, trough month)."""
    return [(s.series, s.months[a], s.months[b]) for s in segs for a, b in i17.pairs_of(s.r, d, d)]


def fall_counts(segs: Sequence[i17.Seg], ladder: Sequence[float] = LADDER) -> list[Count]:
    out = []
    for d in ladder:
        sp = fall_spans(segs, d)
        out.append(
            Count(
                d,
                len(sp),
                len(link_months([(a, b) for _, a, b in sp])),
                len({s for s, _, _ in sp}),
                sum(1 for _, a, b in sp if b - a == 1),
            )
        )
    return out


def choose(counts: Sequence[Count], need: int = MIN_LINKED) -> int:
    return next((j for j, c in enumerate(counts) if c.linked >= need), len(counts) - 1)


# --- before scoring: per-segment autocorrelation and jumps ---


@dataclass
class SegStat:
    series: str
    lo: int
    hi: int
    n: int
    mean: float
    sd: float
    acf1: float
    jumps: int  # |monthly log return| > 0.4


def seg_stat(s: i17.Seg) -> SegStat:
    x = np.log1p(s.r[1:])
    ms = np.array(s.months[1:])
    a1 = i17.acf(ms, x, 1)[0]
    return SegStat(
        s.series,
        s.months[0],
        s.months[-1],
        len(x),
        float(x.mean()),
        float(x.std(ddof=1)),
        a1,
        int((np.abs(x) > 0.4).sum()),
    )


# --- evaluation ---


@dataclass
class Result:
    label: str
    d: float
    ev: i17.Eval
    linked: list[list[i1.Episode]]
    gaps: dict[str, np.ndarray]
    worlds: int

    def cvals(self, f: Callable[[i1.Episode], float]) -> list[float]:
        return [i1.cmean(g, f) for g in self.linked]

    def ctest(self, f: Callable[[i1.Episode], float]) -> tuple[int, int, float, float, float]:
        v = self.cvals(f)
        k, n, p = i1.sign_test(v)
        m, bp, _, _ = i1.boot(v) if v else (math.nan, 1.0, 0.0, 0.0)
        return k, n, p, m, bp

    def p(self, kind: str) -> float:
        g = self.gaps.get(kind, np.zeros(0))
        g = g[np.isfinite(g)]
        return float((g >= self.ev.t.gap - 1e-12).mean()) if len(g) else math.nan

    @property
    def p_null(self) -> float:
        return max(self.p("ar1"), self.p("bb"))

    @property
    def ins_ok(self) -> bool:
        _, _, pc, _, bc = self.ctest(lambda e: e.ins)
        _, _, pe, _, be = self.ev.tests(lambda e: e.ins)
        return pc < 0.05 and bc < 0.05 and pe < 0.05 and be < 0.05

    @property
    def verdict(self) -> str:
        nz = sum(1 for v in self.cvals(lambda e: e.ins) if v != 0)
        if nz < TOO_FEW:
            return "Too few falls"
        if not self.ins_ok:
            return "Does not hold"
        t = self.ev.t
        above_fix = t.rule.s_mean[0] > t.fixed.s_mean[0]
        pn = self.p_null
        if not math.isnan(pn) and pn < 0.05 and above_fix:
            return "Holds, timing beyond autocorrelation (not exposure only)"
        if not math.isnan(pn) and pn < 0.10 and above_fix:
            return "In between"
        if math.isnan(pn):
            return "Holds (timing not run)"
        return "Holds only as lower exposure"

    @property
    def qualifiers(self) -> str:
        cv = self.cvals(lambda e: e.ins)
        share = sum(1 for v in cv if v > 0) / len(cv) if cv else math.nan
        _, _, pn, _, bn = self.ctest(lambda e: e.net)
        t = self.ev.t
        return "; ".join(
            [
                "at the claimed strength" if share >= 0.80 else "weaker than claimed",
                "kept" if pn < 0.05 and bn < 0.05 else "handed back in the rebound",
                "cheaper than holding less"
                if t.rule.prem[0] < t.fixed.prem[0]
                else "not cheaper than holding less",
            ]
        )


def raws_of(
    segs: Sequence[i17.Seg],
) -> tuple[list[ib.Raw], np.ndarray, np.ndarray, np.ndarray, list[np.ndarray]]:
    """One raw run and one null 'period' per scored segment (its own mean, sd, lag-1 acf and
    return pool). The run starts 12 + lag months before the first scored month, as observed."""
    raws, m, sd, phi, pools = [], [], [], [], []
    for j, s in enumerate(segs):
        st = seg_stat(s)
        lev_months = list(range(s.months[0] - s.warm, s.months[-1] + 1))  # type: ignore[attr-defined]
        x = s.xall  # type: ignore[attr-defined]
        raws.append(ib.Raw(s.series, lev_months, np.full(len(lev_months), j), x))
        m.append(float(x.mean()))
        sd.append(float(x.std(ddof=1)))
        phi.append(st.acf1)
        pools.append(x)
    return raws, np.array(m), np.array(sd), np.array(phi), pools


def world_gap(
    raws: Sequence[ib.Raw],
    paths: Sequence[np.ndarray],
    rng: np.random.Generator,
    d: float,
    lag: int,
) -> float:
    segs, prs = [], []
    for raw, x in zip(raws, paths, strict=True):
        r_all = np.concatenate([[np.nan], np.expm1(x)])
        s = i17.build_seg(raw.series, raw.months, r_all, lag)
        if s is None:
            continue
        segs.append(s)
        prs.append(i17.pairs_of(s.r, d, d))
    if not segs or not any(prs):
        return math.nan
    return i17.timing(segs, prs, i17.offsets(segs, WORLD_ROT, rng)).gap


SEEDS = {"ar1": 0, "bb": 1, "iid": 2}


def null_gaps(segs: Sequence[i17.Seg], d: float, kind: str, worlds: int, lag: int) -> np.ndarray:
    raws, m, sd, phi, pools = raws_of(segs)
    phi = np.zeros(len(phi)) if kind == "iid" else np.clip(np.nan_to_num(phi), -0.9, 0.9)
    rng = np.random.default_rng(SEEDS[kind])
    out = np.full(worlds, np.nan)
    for w in range(worlds):
        if kind == "bb":
            paths = [i17.bb_path(rng, raw.per[1:], pools) for raw in raws]
        else:
            paths = [i17.ar1_path(rng, raw.per[1:], m, sd, phi) for raw in raws]
        out[w] = world_gap(raws, paths, rng, d, lag)
    return out


def attach_raw(segs: Sequence[i17.Seg], levels: dict[str, Levels], lag: int) -> None:
    """Keep each segment's observed log returns from its run start (warm-up included)."""
    for s in segs:
        lev = levels[s.series]
        warm = 12 + lag
        ms = list(range(s.months[0] - warm, s.months[-1] + 1))
        while ms and ms[0] not in lev:
            ms.pop(0)
            warm -= 1
        s.warm = s.months[0] - ms[0]  # type: ignore[attr-defined]
        s.xall = np.array([math.log(lev[k] / lev[k - 1]) for k in ms[1:]])  # type: ignore[attr-defined]


def evaluate(
    label: str,
    segs: list[i17.Seg],
    levels: dict[str, Levels],
    d: float,
    worlds: int,
    lag: int = 0,
    kinds: Sequence[str] = ("ar1", "bb", "iid"),
) -> Result:
    ev = ib.evaluate(label, segs, d, d)
    linked = i1.link(ev.eps)
    gaps: dict[str, np.ndarray] = {}
    if worlds and ev.eps:
        attach_raw(segs, levels, lag)
        gaps = {k: null_gaps(segs, d, k, worlds, lag) for k in kinds}
    return Result(label, d, ev, linked, gaps, worlds)


# --- check 9: the pool as one equal-slot book ---


@dataclass
class BookView:
    months: list[int]
    hold: np.ndarray
    rule: np.ndarray
    flips_cy: float
    country_months: int


def book_view(segs: Sequence[i17.Seg]) -> BookView:
    hr: dict[int, list[float]] = defaultdict(list)
    rr: dict[int, list[float]] = defaultdict(list)
    flips, cm = 0.0, 0
    for s in segs:
        rule = i17.rule_returns(s.pos, s.r)
        for i in range(1, len(s.months)):
            hr[s.months[i]].append(float(s.r[i]))
            rr[s.months[i]].append(float(rule[i]))
        flips += float(np.abs(np.diff(s.pos)).sum())
        cm += len(s.months) - 1
    ms = sorted(hr)
    return BookView(
        ms,
        np.array([np.mean(hr[m]) for m in ms]),
        np.array([np.mean(rr[m]) for m in ms]),
        flips / (cm / 12),
        cm,
    )


def book_stats(rule: np.ndarray) -> tuple[float, float, float]:
    sh = float(rule.mean() / rule.std() * math.sqrt(12)) if rule.std() > 0 else 0.0
    eq = np.cumprod(1 + rule)
    return sh, float(eq[-1] - 1), float((1 - eq / np.maximum.accumulate(eq)).max())


def book_falls(bv: BookView) -> tuple[float, list[tuple[int, int, float, float]], list[int]]:
    """Threshold by the card's rule on the book's holding index, then per fall: (peak, trough,
    holding log pts, I)."""
    px = np.concatenate([[1.0], np.cumprod(1 + bv.hold)])
    rx = np.concatenate([[1.0], np.cumprod(1 + bv.rule)])
    cnt = [len(i1.zigzag(px, d, d)[0]) for d in LADDER]
    d = next((x for x, c in zip(LADDER, cnt, strict=True) if c >= MIN_BOOK_FALLS), LADDER[-1])
    out = []
    for a, b in i1.zigzag(px, d, d)[0]:
        h = 100 * math.log(px[b] / px[a])
        r = 100 * math.log(rx[b] / rx[a])
        ins = r - h
        out.append((a, b, h, 0.0 if abs(ins) < ib.TIE else ins))
    return d, out, cnt


# --- report helpers ---


def fmt_m(bv_months: Sequence[int], i: int) -> str:
    """Index into the book's level array (0 = the month before the first return)."""
    return ym_str(bv_months[i] - 1 if i == 0 else bv_months[i - 1])


def counts_rows(cnts: Sequence[Count], j: int) -> list[str]:
    out = [
        "| Fall d | Falls | Linked clusters | Countries with a fall | One-month falls |",
        "|---:|---:|---:|---:|---:|",
    ]
    for k, c in enumerate(cnts):
        mark = " **(chosen)**" if k == j else ""
        out.append(f"| {c.d:.1%}{mark} | {c.falls} | {c.linked} | {c.countries} | {c.one_month} |")
    return out + [""]


def segstat_rows(segs: Sequence[i17.Seg], nsec: dict[str, int]) -> list[str]:
    out = [
        "| Segment | First scored | Last | Months | Securities (all months) | Mean log r a "
        "month | Sd | Lag-1 acf | Months with abs. log r > 0.4 |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for s in segs:
        st = seg_stat(s)
        out.append(
            f"| {s.series} | {ym_str(st.lo + 1)} | {ym_str(st.hi)} | {st.n} | "
            f"{nsec.get(s.series, 0)} | {st.mean:+.4f} | {st.sd:.4f} | {st.acf1:+.2f} | "
            f"{st.jumps} |"
        )
    return out + [""]


def before_section(
    levels: dict[str, Levels],
    nsec: dict[str, int],
    segs: Sequence[i17.Seg],
    cnts: Sequence[Count],
    j: int,
) -> list[str]:
    acfs = np.array([seg_stat(s).acf1 for s in segs])
    noise = [1.645 / math.sqrt(len(s.months) - 2) for s in segs]
    n_above = sum(1 for a, z in zip(acfs, noise, strict=True) if a > z)
    return [
        "## Before scoring (holding levels only; no rule position read)",
        "",
        f"Countries with any counted month: {len(levels)}; scored segments (12 warm-up + at "
        f"least 60 months): {len(segs)} in {len({s.series for s in segs})} countries; "
        f"country-months scored: {sum(len(s.months) - 1 for s in segs):,}. Lag-1 acf of the "
        f"segments' monthly log total returns: median {np.median(acfs):+.2f}, range "
        f"{acfs.min():+.2f} to {acfs.max():+.2f}; above the noise line 1.645/sqrt(n): "
        f"{n_above}.",
        "",
        "Fall counts on the ladder (card rule: the largest d with at least "
        f"{MIN_LINKED} linked clusters):",
        "",
        *counts_rows(cnts, j),
        *segstat_rows(segs, nsec),
    ]


def q(a: np.ndarray, fmt: str = "+.3f") -> str:
    a = a[np.isfinite(a)]
    if not len(a):
        return "-"
    lo, mid, hi = np.quantile(a, [0.05, 0.5, 0.95])
    return f"{mid:{fmt}} ({lo:{fmt}} to {hi:{fmt}})"


SUM_HEAD = [
    "| Run | d | Falls / linked clusters | Clusters I > 0 (ties against) | Cluster sign p / "
    "boot p | Falls I > 0 / ties | Fall sign p / boot p | S rule / fixed / random (p_rot) | "
    "Gap G | p AR1 / BB (worlds) | P rule / fixed | Verdict |",
    "|---|---:|---|---|---|---|---|---|---:|---|---|---|",
]


def sum_row(r: Result) -> str:
    ev, t = r.ev, r.ev.t
    kc, nc, pc, _, bc = r.ctest(lambda e: e.ins)
    _, _, pe, _, be = ev.tests(lambda e: e.ins)
    cv = r.cvals(lambda e: e.ins)
    ties = sum(1 for e in ev.eps if e.ins == 0)
    pn = f"{r.p('ar1'):.3f} / {r.p('bb'):.3f} ({r.worlds})" if r.gaps else "not run"
    return (
        f"| {r.label} | {r.d:.1%} | {ev.n} / {len(r.linked)} | "
        f"{sum(1 for v in cv if v > 0)} of {len(cv)} | {pc:.3g} / {bc:.3f} | "
        f"{ev.k} / {ties} of {ev.n} | {pe:.3g} / {be:.3f} | "
        f"{t.rule.s_mean[0]:+.2f} / {t.fixed.s_mean[0]:+.2f} / "
        f"{float(np.median(t.rot.s_mean)):+.2f} ({t.p_rot:.3f}) | {t.gap:+.3f} | {pn} | "
        f"{t.rule.prem[0]:.2f} / {t.fixed.prem[0]:.2f} | {r.verdict} |"
    )


def cluster_rows(r: Result) -> list[str]:
    out = [
        "| # | First peak | Last trough | Falls | Countries | Mean depth | Mean I | Mean S | "
        "Mean N |",
        "|---:|---|---|---:|---|---:|---:|---:|---:|",
    ]
    for j, g in enumerate(r.linked):
        a = min(i17.ym_of(e.peak) for e in g)
        b = max(i17.ym_of(e.trough) for e in g)
        isos = sorted({e.series.split("-")[0] for e in g})
        out.append(
            f"| {j + 1} | {ym_str(a)} | {ym_str(b)} | {len(g)} | {' '.join(isos)} | "
            f"{np.mean([e.depth for e in g]):.0%} | {i1.cmean(g, lambda e: e.ins):+.1f} | "
            f"{i1.cmean(g, lambda e: e.share):+.2f} | {i1.cmean(g, lambda e: e.net):+.1f} |"
        )
    return out + [""]


def fall_rows(r: Result) -> list[str]:
    out = [
        "| # | Country | Peak | Trough | Months | Depth | Holding | Rule | I | S | B (12 m) | N |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for j, e in enumerate(sorted(r.ev.eps, key=lambda x: x.peak)):
        a, b = i17.ym_of(e.peak), i17.ym_of(e.trough)
        out.append(
            f"| {j + 1} | {e.series.split('-')[0]} | {ym_str(a)} | {ym_str(b)} | {b - a} | "
            f"{e.depth:.0%} | {e.hold:+.0f} | {e.rule:+.0f} | {e.ins:+.1f} | {e.share:+.2f} | "
            f"{e.rebound:+.0f} | {e.net:+.0f} |"
        )
    return out + [""]


def test_rows(r: Result) -> list[str]:
    out = [
        "| Test | n (value != 0) | Above 0 | Sign p | Mean, log pts | Bootstrap p |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for lab, f in (("I", lambda e: e.ins), ("N = I + B", lambda e: e.net)):
        k, n, p, m, bp = r.ctest(f)
        out.append(f"| {lab}, linked clusters | {n} | {k} | {p:.3g} | {m:+.1f} | {bp:.3f} |")
        k, n, p, m, bp = r.ev.tests(f)
        out.append(f"| {lab}, single falls | {n} | {k} | {p:.3g} | {m:+.1f} | {bp:.3f} |")
    return out + [""]


def control_rows(r: Result) -> list[str]:
    t = r.ev.t
    sc = [i1.cmean(g, lambda e: e.share) for g in r.linked]
    out = [
        "| | Mean S per fall | Pooled premium P |",
        "|---|---:|---:|",
        f"| `tsmom12` monthly | {t.rule.s_mean[0]:+.3f} | {t.rule.prem[0]:.2f} |",
        f"| Fixed exposure (each segment's mean position; mean {np.mean(t.xs):.0%}) | "
        f"{t.fixed.s_mean[0]:+.3f} | {t.fixed.prem[0]:.2f} |",
        f"| Random dates (1,000 rotations, median, 5-95%) | {q(t.rot.s_mean)} | "
        f"{q(t.rot.prem[np.isfinite(t.rot.prem)], '.2f')} |",
        f"| p: rotations at least as good | {t.p_rot:.3f} | {t.p_prem:.3f} |",
        "",
        f"Gap G = {t.gap:+.3f}. Mean S over linked clusters (rule): {np.mean(sc):+.3f}. Calm drag "
        f"(rule minus holding per calm year): {r.ev.calm_drag:+.2f} log points.",
        "",
    ]
    if r.gaps:
        out += [
            "| Null | Median G (5-95%) | p: worlds with G >= observed | Worlds without a fall |",
            "|---|---:|---:|---:|",
        ]
        lab = {
            "ar1": "AR1 (each segment's mean, sd, lag-1 acf)",
            "bb": "BB (each segment's returns, mean block 3 m)",
            "iid": "Reference: iid Gaussian",
        }
        for k, g in r.gaps.items():
            out.append(f"| {lab[k]} | {q(g)} | {r.p(k):.3f} | {int((~np.isfinite(g)).sum())} |")
        out += ["", f"p_null (larger of AR1 and BB) = {r.p_null:.3f}.", ""]
    return out


def tries_row(now: str, variant: str, segs: Sequence[i17.Seg], cash: bool = False) -> str:
    bv = book_view(segs)
    rule = bv.rule
    if cash:
        rr: dict[int, list[float]] = defaultdict(list)
        for s in segs:
            x = i17.rule_returns(s.pos, s.r, s.cash)
            for i in range(1, len(s.months)):
                rr[s.months[i]].append(float(x[i]))
        rule = np.array([np.mean(rr[m]) for m in bv.months])
    sh, tot, mdd = book_stats(rule)
    a = i17.month_end(bv.months[0]).isoformat()
    b = i17.month_end(bv.months[-1]).isoformat()
    return (
        f"| {now} | {IDEA} | {variant} | insure-check | train | {a} | {b} | {sh:.2f} | "
        f"{tot:+.1%} | {mdd:.1%} | {bv.flips_cy:.2f} |\n"
    )


def append_rows(rows: Sequence[str]) -> int:
    text = harness.TRIES.read_text()
    new = [r for r in rows if f"| {IDEA} | {r.split(' | ')[2]} |" not in text]
    with harness.TRIES.open("a") as f:
        f.writelines(new)
    return len(new)


# --- commands ---


def setup() -> tuple[
    list[Quote], dict[str, Levels], dict[str, int], list[i17.Seg], list[Count], int
]:
    quotes = load_quotes()
    levels, nsec = country_levels(quotes)
    segs = pool_segs(levels)
    cnts = fall_counts(segs)
    return quotes, levels, nsec, segs, cnts, choose(cnts)


HEADER = [
    "# p1-bonds-1: crash insurance of monthly `tsmom12` on London-quoted sovereign bonds 1869-1926",
    "",
    "Card: `cards/p1-bonds-1.md`. Written by `lib/p1bonds1.py`. Data: private dataset P1 "
    "(sovereign bond file, monthly London quotes; academic, non-commercial research use, raw "
    "data never committed). Only derived "
    "statistics appear here. Country index = chained median of sterling government-bond "
    "monthly total returns (price plus c/12), months with at least 3 securities; log points = "
    "100 x natural log, rule minus holding. Cash earns 0 unless a row says otherwise.",
    "",
]


def before(log: bool) -> None:
    _, levels, nsec, segs, cnts, j = setup()
    text = HEADER + before_section(levels, nsec, segs, cnts, j)
    OUT.write_text("\n".join(text))
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        c = "/".join(f"{x.falls}:{x.linked}" for x in cnts)
        note = (
            f"before scoring (card), holding levels only: {len(segs)} segments in "
            f"{len({s.series for s in segs})} countries; falls:linked clusters at "
            f"25/20/15/10/7.5/5% {c}; threshold {cnts[j].d:.1%} "
            f"(research/results/p1-bonds-1.md)"
        )
        if f"| {IDEA} | before scoring" not in harness.TRIES.read_text():
            with harness.TRIES.open("a") as f:
                f.write(f"| {now} | {IDEA} | {note} | note | train | - | - | - | - | - | - |\n")
    print("\n".join(text[-40:]))


def run(log: bool, worlds: int, check_worlds: int) -> None:
    quotes, levels, nsec, segs, cnts, j = setup()
    d = cnts[j].d
    prim = evaluate("Primary", segs, levels, d, worlds)
    print(sum_row(prim), flush=True)
    res: list[tuple[str, Result, list[i17.Seg]]] = [("tsmom12m@p1-bonds-pool", prim, segs)]

    cash = boe_cash()
    segs_c = pool_segs(levels, cash)
    ev_c = ib.evaluate("Check 1: cash at the BoE discount rate", segs_c, d, d)
    for key, lab, inc, mp in (
        ("price-only", "Check 2: price only", "none", MIN_PAIRS),
        ("yield-flag", "Check 3: coupon only with a printed yield", "yield", MIN_PAIRS),
        ("thin", "Check 4: at least 1 security a month", "coupon", 1),
    ):
        lv, _ = country_levels(quotes, inc, mp)
        sg = pool_segs(lv)
        cj = choose(fall_counts(sg))
        r = evaluate(
            f"{lab} (own threshold rule: {LADDER[cj]:.1%}) ", sg, lv, LADDER[cj], check_worlds
        )
        print(sum_row(r), flush=True)
        res.append((f"tsmom12m@p1-bonds-{key}", r, sg))
    sg = pool_segs(levels, drop=frozenset(JST16))
    r = evaluate("Check 5: new countries only (no JST-16, no US)", sg, levels, d, check_worlds)
    res.append(("tsmom12m@p1-bonds-new-countries", r, sg))
    for k in (j - 1, j + 1):
        if 0 <= k < len(LADDER):
            r = evaluate(f"Check 6: d = {LADDER[k]:.1%}", segs, levels, LADDER[k], check_worlds)
            res.append((f"tsmom12m@p1-bonds-d{LADDER[k]:.3f}", r, segs))
    sg = pool_segs(levels, lag=1)
    r = evaluate("Check 7: signal one month older", sg, levels, d, check_worlds, lag=1)
    res.append(("tsmom12m@p1-bonds-lag1", r, sg))
    for key, lab, lo, hi in (
        ("era1", "Check 8a: 1869-1899", FIRST, ym(1899, 12)),
        ("era2", "Check 8b: 1899-1926 (1899 warm-up)", ym(1899, 1), LAST),
    ):
        sg = pool_segs(levels, lo=lo, hi=hi)
        r = evaluate(lab, sg, levels, d, check_worlds)
        res.append((f"tsmom12m@p1-bonds-{key}", r, sg))
    for _, r, _ in res[4:]:
        print(sum_row(r), flush=True)

    bv = book_view(segs)
    bd, bfalls, bcnt = book_falls(bv)
    k, n, p = i1.sign_test([x[3] for x in bfalls])
    sh_r, tot_r, mdd_r = book_stats(bv.rule)
    sh_h, tot_h, mdd_h = book_stats(bv.hold)

    text = list(HEADER)
    text += ["## Summary", "", *SUM_HEAD, *(sum_row(r) for _, r, _ in res), ""]
    k1 = sum(e.ins_tb > 0 for e in ev_c.eps)
    text += [
        f"Check 1 (cash at the BoE discount rate when out; the gap code has cash at 0, so no "
        f"nulls): falls with I > 0 {k1} of {len(ev_c.eps)}; sign p "
        f"{i1.sign_test([e.ins_tb for e in ev_c.eps])[2]:.3g}; mean S "
        f"{np.mean([e.ins_tb / abs(e.hold) for e in ev_c.eps]):+.2f}.",
        "",
        f"**Primary verdict: {prim.verdict}** ({prim.qualifiers}).",
        "",
        "## Primary: tests",
        "",
        *test_rows(prim),
        "## Primary: timing controls and AR-preserving nulls",
        "",
        *control_rows(prim),
        "## Check 9: the pool as one equal-slot book (description)",
        "",
        f"Equal slot over the countries scored each month, {bv.country_months:,} country-months "
        f"{ym_str(bv.months[0])}..{ym_str(bv.months[-1])}. `tsmom12` per country: Sharpe "
        f"{sh_r:.2f}, total {tot_r:+.0%}, worst drawdown {mdd_r:.1%}, {bv.flips_cy:.2f} flips a "
        f"country-year; holding every country: Sharpe {sh_h:.2f}, total {tot_h:+.0%}, worst "
        f"drawdown {mdd_h:.1%} (cash at 0, sqrt(12)). Book holding-index falls at "
        f"25/20/15/10/7.5/5%: {'/'.join(map(str, bcnt))}; threshold {bd:.1%}: rule lost less "
        f"in {sum(1 for x in bfalls if x[3] > 0)} of {len(bfalls)} (sign p {p:.3g}, ties "
        f"dropped: {k} of {n}).",
        "",
        "| Peak | Trough | Holding, log pts | I |",
        "|---|---|---:|---:|",
        *(
            f"| {fmt_m(bv.months, a)} | {fmt_m(bv.months, b)} | {h:+.1f} | {i:+.1f} |"
            for a, b, h, i in bfalls
        ),
        "",
        "## Primary: linked clusters (the pool's crash calendar)",
        "",
        *cluster_rows(prim),
        "## Primary: every fall",
        "",
        *fall_rows(prim),
        *before_section(levels, nsec, segs, cnts, j),
    ]
    OUT.write_text("\n".join(text) + "\n")
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        rows = [tries_row(now, v, sg) for v, _, sg in res]
        rows.append(tries_row(now, "tsmom12m@p1-bonds-cash-discount", segs_c, cash=True))
        print("rows logged:", append_rows(rows))


def main(argv: Sequence[str]) -> None:
    worlds = int(argv[argv.index("--worlds") + 1]) if "--worlds" in argv else WORLDS
    cw = int(argv[argv.index("--check-worlds") + 1]) if "--check-worlds" in argv else CHECK_WORLDS
    if argv and argv[0] == "before":
        before("--log" in argv)
    elif argv and argv[0] == "posthoc":
        print("\n".join(posthoc(cw)))
    elif argv and argv[0] == "run":
        run("--log" in argv, worlds, cw)
    else:
        print(__doc__)


# --- post hoc (written after the card's results were seen; description only, no rows) ---


def posthoc(worlds: int = CHECK_WORLDS) -> list[str]:
    """Three descriptions added after the run: (a) the per-fall gap weighted by linked cluster
    and with the two largest clusters left out (the nulls treat falls as independent across
    countries, which the clusters are not); (b) AAFT surrogates per segment (whole spectrum kept,
    so real 12-month momentum is partly removed too; insure-bonds-1's description null);
    (c) the pooled acf of the segments' monthly log returns at lags 1-12."""
    _, levels, _, segs, cnts, j = setup()
    d = cnts[j].d
    ev = ib.evaluate("Primary", segs, d, d)
    t = ev.t
    g = t.rule.s_eps[0] - t.rot.s_eps.mean(axis=0)
    key = {id(e): k for k, e in enumerate(ev.eps)}
    linked = i1.link(ev.eps)
    cg = [float(np.mean([g[key[id(e)]] for e in c])) for c in linked]
    big = sorted(range(len(linked)), key=lambda k: -len(linked[k]))[:2]
    rest = [g[key[id(e)]] for k, c in enumerate(linked) if k not in big for e in c]
    out = [
        f"(a) Per-fall gap G {g.mean():+.3f} over {len(g)} falls; mean of the {len(cg)} cluster "
        f"means {np.mean(cg):+.3f} (cluster G above 0 in {sum(1 for x in cg if x > 0)} of "
        f"{len(cg)}); without the two largest clusters "
        f"({', '.join(str(len(linked[k])) for k in big)} falls) {np.mean(rest):+.3f} over "
        f"{len(rest)} falls.",
    ]
    attach_raw(segs, levels, 0)
    rng = np.random.default_rng(3)
    gaps = np.full(worlds, np.nan)
    raws = raws_of(segs)[0]
    for w in range(worlds):
        paths = [ib.aaft_path(rng, raw.x) for raw in raws]
        gaps[w] = world_gap(raws, paths, rng, d, 0)
    v = gaps[np.isfinite(gaps)]
    out.append(
        f"(b) AAFT surrogates ({worlds} worlds, seed 3): median G {q(gaps)}; share with G >= "
        f"observed {float((v >= t.gap - 1e-12).mean()):.3f}."
    )
    xs = [np.log1p(s.r[1:]) for s in segs]
    acfs = []
    for lag in range(1, 13):
        num = den = 0.0
        for x in xs:
            z = x - x.mean()
            num += float((z[lag:] * z[:-lag]).sum())
            den += float((z * z).sum())
        acfs.append(num / den)
    out.append(
        "(c) Pooled acf of monthly log returns, lags 1-12: "
        + ", ".join(f"{a:+.2f}" for a in acfs)
        + "."
    )
    return out


if __name__ == "__main__":
    main(sys.argv[1:])
