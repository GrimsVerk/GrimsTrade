"""p1-railway-issuer-1: p1-bonds-1's timing checks issuer by issuer on P1's railway debentures.

    uv run python -I research/lib/p8audit.py research/lib/p1railissuer1.py before [--log]
    uv run python -I research/lib/p8audit.py research/lib/p1railissuer1.py run [--log]
        [--worlds N] [--check-worlds N] [--workers K]

Card: research/cards/p1-railway-issuer-1.md. Data: private dataset P1 ("London-listed railway
securities 1869-1929, equity-section file (P1)"), the Railways file of its equity sections,
located through the private registry (`p1stocks1.p1_files`); non-commercial research use, raw
rows never printed, committed or redistributed; only statistics leave the cache. Issuers appear
in the output only as an opaque number and a region group, never by name.

New here: the bond classifier, the issuer key, the spike rule, the issuer index (with #565's
two-month-gap rule, copied: #565 was not merged when this was written) and the report. The rule,
falls, clusters, statistics, verdict table and nulls are p1-bonds-1's and p1-joint-null-1's code,
unchanged.
"""

from __future__ import annotations

import csv
import io
import json
import math
import multiprocessing as mp
import re
import statistics
import sys
import zipfile
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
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
import p1bonds1 as yb  # noqa: E402
import p1jointnull1 as jn  # noqa: E402
import p1stocks1 as ps  # noqa: E402

IDEA = "p1-railway-issuer-1"
ym, ym_str = i17.ym, i17.ym_str
Levels = dict[int, float]

STOP_CLUSTERS = 5  # card: fewer linked clusters at the chosen rung -> stop before scoring
MIN_PAIRS = 1  # card: an issuer month counts with at least 1 security
SOV_D = 0.20  # p1-bonds-1's primary rung (its sovereign calendar)
OUT = harness.RESEARCH / "results" / "p1-railway-issuer-1.md"
CACHE = "p1-railway-issuer-1/worlds.json"  # under the cache root; our own statistics only
WORKERS = 3
HIGH_GRADE = frozenset({"R-british", "R-indian"})  # check 5 drops these region groups

# --- the bond classifier and the issuer key (card, fixed from field names and counts) ---

BOND_WORD = re.compile(r"\b(deb|mort|bond|loan|lien)")
PREF_WORD = re.compile(r"\bpref")
MAX_COUPON = 10.0
STOP_WORDS = frozenset(
    [
        "THE",
        "OF",
        "AND",
        "CO",
        "COMPANY",
        "COMPY",
        "LIMITED",
        "LTD",
        "RAILWAY",
        "RAILWAYS",
        "RY",
        "RLY",
        "RAILROAD",
        "RR",
    ]
)
KEY_WORDS = 3


def is_bond(secdes: str, rate: str) -> bool:
    d = secdes.lower()
    if not BOND_WORD.search(d) or PREF_WORD.search(d):
        return False
    try:
        c = float(rate)
    except ValueError:
        return False
    return 0 < c <= MAX_COUPON


def issuer_key(name: str) -> str:
    words = [w for w in re.sub(r"[^A-Z]", " ", name.upper()).split() if w not in STOP_WORDS]
    return " ".join(words[:KEY_WORDS])


# --- data cleaning (card) ---

RATIO_BAND = (0.5, 1.5)  # #565's A1: c / P x 100 over the printed yield, per 100 nominal
MIN_PRICE_NO_YIELD = 40.0
MAX_REL = ps.MAX_REL  # a one-month price relative outside [1/3, 3] is a data break
SPIKE_OUT = math.log(1.20)  # spike rule S1
SPIKE_BACK = math.log(1.05)


@dataclass(frozen=True)
class Row:
    sid: str
    m: int
    price: float
    coupon: float
    yld: float  # printed yield, fraction a year; NaN when not printed
    late: bool  # price from the late-price column (else the last-day column)
    key: str
    group: str


def parse_rows(rows: Iterable[dict[str, str]], stats: Counter[str]) -> list[Row]:
    out = []
    for r in rows:
        stats["rows"] += 1
        if not is_bond(r.get("secdes") or "", r.get("percentfrmsecdes") or ""):
            continue
        stats["bond_rows"] += 1
        try:
            m = ym(int(r["year"]), int(r["month"]))
        except (KeyError, ValueError):
            continue
        if not yb.FIRST <= m <= yb.LAST:
            continue
        p, late = ps.num(r.get("pricemonthlate")), True
        if not p > 0:
            p, late = ps.num(r.get("pricemonthlastday")), False
        if not p > 0:
            stats["bond_rows_unpriced"] += 1
            continue
        out.append(
            Row(
                f"R{r.get('id')}",
                m,
                p,
                float(r["percentfrmsecdes"]),
                ps.yield_of(r),
                late,
                issuer_key(r.get("compsecdes") or ""),
                ps.group_of("R", r.get("region") or ""),
            )
        )
    return out


def per_100(ratios: Sequence[float], prices: Sequence[float]) -> bool:
    if ratios:
        return RATIO_BAND[0] <= statistics.median(ratios) <= RATIO_BAND[1]
    return statistics.median(prices) >= MIN_PRICE_NO_YIELD


@dataclass(frozen=True)
class Quote:
    sid: str
    iss: str  # opaque issuer label: number + region group
    m: int
    price: float
    coupon: float
    has_yield: bool
    late: bool


def clean(rows: Sequence[Row], stats: Counter[str], spike: bool = True) -> list[Quote]:
    """Per-100 screen, duplicate months, spike rule S1; issuer = modal key of the security."""
    by_sid: dict[str, list[Row]] = defaultdict(list)
    for r in rows:
        by_sid[r.sid].append(r)
    keep: dict[str, list[Row]] = {}
    for sid, rs in by_sid.items():
        ratios = [r.coupon / r.price * 100 / (r.yld * 100) for r in rs if r.yld > 0]
        if per_100(ratios, [r.price for r in rs]):
            keep[sid] = rs
        else:
            stats["screen_dropped_ids"] += 1
            stats["screen_dropped_rows"] += len(rs)
    stats["ids_priced"] = len(by_sid)
    stats["ids_kept"] = len(keep)
    # issuers: modal key per security, then an opaque number per key
    sec_key = {
        sid: sorted(Counter(r.key for r in rs).items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        for sid, rs in keep.items()
    }
    groups: dict[str, Counter[str]] = defaultdict(Counter)
    for sid, rs in keep.items():
        for r in rs:
            if r.group not in ("R-mixed", "R-other"):
                groups[sec_key[sid]][r.group] += 1
    keys = sorted(set(sec_key.values()))
    label = {}
    for n, k in enumerate(keys, 1):
        g = sorted(groups[k].items(), key=lambda kv: (-kv[1], kv[0]))
        label[k] = f"I{n:03d}-{g[0][0][2:] if g else 'mixed'}"
    stats["issuers"] = len(keys)
    out: list[Quote] = []
    for sid, rs in keep.items():
        cnt = Counter(r.m for r in rs)
        rs = sorted((r for r in rs if cnt[r.m] == 1), key=lambda r: r.m)
        stats["duplicate_rows"] += sum(v for v in cnt.values() if v > 1)
        drop = set()
        if spike:
            for i in range(1, len(rs) - 1):
                a, b, c = rs[i - 1], rs[i], rs[i + 1]
                if not (b.m == a.m + 1 and c.m == b.m + 1):
                    continue
                x, y = math.log(b.price / a.price), math.log(c.price / b.price)
                if (
                    abs(x) > SPIKE_OUT
                    and abs(y) > SPIKE_OUT
                    and x * y < 0
                    and abs(math.log(c.price / a.price)) < SPIKE_BACK
                ):
                    drop.add(i)
        stats["spike_rows"] += len(drop)
        lab = label[sec_key[sid]]
        out += [
            Quote(sid, lab, r.m, r.price, r.coupon, r.yld > 0, r.late)
            for i, r in enumerate(rs)
            if i not in drop
        ]
    return out


def load_rows(stats: Counter[str], root: Path | None = None) -> list[Row]:
    root = root or i17.cache_root()
    src = ps.p1_files(root)[0][0]  # the Railways file
    with zipfile.ZipFile(src) as zf:
        text = io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding="utf-8", errors="replace")
        return parse_rows(csv.DictReader(text), stats)


def type_check(rows: Sequence[Row], root: Path | None = None) -> Counter[str]:
    """Counts only: the cleaned Type of bond rows matched in P1's type table by (id, month,
    late price), as p1-stocks-1's classifier check. Changes nothing."""
    root = root or i17.cache_root()
    want = {(r.sid[1:], r.m, round(r.price, 4)) for r in rows if r.late}
    out: Counter[str] = Counter(late_rows=len(want))
    with zipfile.ZipFile(ps.p1_files(root)[1]) as zf:
        text = io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding="utf-8", errors="replace")
        for r in csv.DictReader(text):
            try:
                k = (
                    r["OldID"],
                    ym(int(r["Year"]), int(r["Month"])),
                    round(float(r["PriceMonthLate"]), 4),
                )
            except ValueError:
                continue
            if k in want:
                out[r["Type"] or "blank"] += 1
                want.discard(k)
    return out


# --- issuer index (#565's credit_levels, with the data-break rule) ---


def issuer_levels(
    quotes: Sequence[Quote],
    income: str = "coupon",
    min_pairs: int = MIN_PAIRS,
    fill: bool = True,
) -> tuple[dict[str, Levels], dict[str, int], int]:
    """Issuer -> chained median index of monthly log total returns (price plus c/12; income
    'none' or 'yield' for checks 2 and 3), months with at least min_pairs securities, two-month
    gaps filled flat-then-whole (#565's rule). Pairs whose price relative is outside
    [1/MAX_REL, MAX_REL] per month are data breaks. Returns levels, securities, filled runs."""
    last: dict[str, Quote] = {}
    one: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    two: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    secs: dict[str, set[str]] = defaultdict(set)
    for q in sorted(quotes, key=lambda x: (x.sid, x.m)):
        prev = last.get(q.sid)
        if prev is not None and q.m - prev.m in (1, 2):
            span = q.m - prev.m
            rel = q.price / prev.price
            if MAX_REL ** (-span) <= rel <= MAX_REL**span:
                paid = income == "coupon" or (income == "yield" and q.has_yield)
                inc = span * q.coupon / 12 if paid else 0.0
                (one if span == 1 else two)[q.iss][q.m].append(
                    math.log((q.price + inc) / prev.price)
                )
        last[q.sid] = q
        secs[q.iss].add(q.sid)
    out: dict[str, Levels] = {}
    filled = 0
    for iss, by_m in one.items():
        ret = {m: statistics.median(v) for m, v in by_m.items() if len(v) >= min_pairs}
        if fill and ret:
            for m in range(min(ret), max(ret) + 1):
                v2 = two[iss].get(m + 1, [])
                gap = m - 1 in ret and m not in ret and m + 1 not in ret and m + 2 in ret
                if gap and len(v2) >= min_pairs:
                    ret[m], ret[m + 1] = 0.0, statistics.median(v2)
                    filled += 1
        lev: Levels = {}
        lvl, prev_m = 100.0, None
        for m in sorted(ret):
            if prev_m is not None and m == prev_m + 1:
                lvl *= math.exp(ret[m])
            lev[m] = lvl
            prev_m = m
        if lev:
            out[iss] = lev
    return out, {k: len(v) for k, v in secs.items()}, filled


def region_of(series: str) -> str:
    return "R-" + series.split("-", 1)[1]


@dataclass
class Ctx:
    rows: list[Row]
    stats: Counter[str]
    quotes: list[Quote]
    levels: dict[str, Levels]
    nsec: dict[str, int]
    filled: int
    segs: list[i17.Seg]
    cnts: list[yb.Count]
    j: int


def setup() -> Ctx:
    stats: Counter[str] = Counter()
    rows = load_rows(stats)
    quotes = clean(rows, stats)
    levels, nsec, filled = issuer_levels(quotes)
    segs = yb.pool_segs(levels)
    cnts = yb.fall_counts(segs)
    return Ctx(rows, stats, quotes, levels, nsec, filled, segs, cnts, yb.choose(cnts))


def overlaps(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]


def cluster_overlap(
    falls: Sequence[tuple[str, int, int]], sov: Sequence[tuple[str, int, int]]
) -> tuple[int, int]:
    """(this pool's linked clusters whose window overlaps a sovereign cluster window, clusters)."""
    sw = [
        (min(x for x, _ in g), max(y for _, y in g))
        for g in yb.link_months([(a, b) for _, a, b in sov])
    ]
    cw = [
        (min(x for x, _ in g), max(y for _, y in g))
        for g in yb.link_months([(a, b) for _, a, b in falls])
    ]
    return sum(1 for w in cw if any(overlaps(w, s) for s in sw)), len(cw)


# --- the parallel driver (copied from #565) ---


@dataclass
class Job:
    key: str
    label: str
    segs: list[i17.Seg]
    levels: dict[str, Levels]
    d: float
    lag: int


_JOBS: dict[str, Job] = {}


def _work(arg: tuple[str, str, int]) -> tuple[str, str, list[dict[str, float]]]:
    key, kind, worlds = arg
    jb = _JOBS[key]
    if kind in ("ar1", "bb", "iid"):
        g = yb.null_gaps(jb.segs, jb.d, kind, worlds, jb.lag)
        return key, kind, [{"g": float(x)} for x in g]
    ws = jn.draw(jn.Run(key, jb.label, jb.segs, jb.d, jb.lag, True), kind, worlds)
    return key, kind, [w.__dict__ for w in ws]


def run_worlds(
    jobs: Sequence[tuple[str, str, int]], path: Path, workers: int
) -> dict[str, dict[str, list[dict[str, float]]]]:
    """Run the (run, null kind, worlds) jobs, checkpointing each finished job to `path`."""
    done: dict[str, dict[str, list[dict[str, float]]]] = (
        json.loads(path.read_text()) if path.exists() else {}
    )
    todo = [x for x in jobs if len(done.get(x[0], {}).get(x[1], [])) != x[2]]
    if todo:
        with mp.get_context("fork").Pool(workers) as pool:
            for key, kind, ws in pool.imap_unordered(_work, todo):
                done.setdefault(key, {})[kind] = ws
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps(done))
                print(key, kind, "done", flush=True)
    return done


# --- report ---


HEADER = [
    "# p1-railway-issuer-1: crash insurance of monthly `tsmom12` on London-listed railway "
    "debentures, issuer by issuer, 1869-1926",
    "",
    "Card: `cards/p1-railway-issuer-1.md`. Written by `lib/p1railissuer1.py`. Data: private "
    "dataset P1 (London-listed railway securities 1869-1929, equity-section file; non-commercial "
    "research use, raw data never committed). Only derived statistics appear here; issuers are "
    "an opaque number and their region group (the source's page heading). Issuer index = "
    "chained median of its bond securities' monthly log total returns (price plus c/12), months "
    "with at least 1 security, two-month gaps filled flat-then-whole (card); log points = 100 x "
    "natural log, rule minus holding. Cash earns 0 unless a row says otherwise.",
    "",
]


def data_lines(c: Ctx, types: Counter[str] | None) -> list[str]:
    s = c.stats
    late = sum(1 for q in c.quotes if q.late)
    lines = [
        "## Classifier and cleaning (counts)",
        "",
        f"Railways file rows {s['rows']:,}; bond rows by the card's classifier "
        f"{s['bond_rows']:,}; without any price {s['bond_rows_unpriced']:,}. Priced bond "
        f"securities {s['ids_priced']}; per-100 screen (#565's A1) kept {s['ids_kept']}, dropped "
        f"{s['screen_dropped_ids']} ({s['screen_dropped_rows']:,} rows). Duplicate security-months "
        f"left out {s['duplicate_rows']}; spike rule S1 rows {s['spike_rows']}. Quotes used "
        f"{len(c.quotes):,} ({late:,} late price, {len(c.quotes) - late:,} last-day price); "
        f"issuers {s['issuers']}. Two-month gaps filled {c.filled}.",
        "",
    ]
    if types:
        n = types["late_rows"]
        hit = {k: v for k, v in types.items() if k != "late_rows"}
        tot = sum(hit.values())
        parts = ", ".join(f"{k} {v:,}" for k, v in sorted(hit.items(), key=lambda kv: -kv[1]))
        lines += [
            f"Classifier check (counts only; changes nothing): of {n:,} bond rows with a late "
            f"price, {tot:,} match P1's cleaned type table by (id, month, late price): {parts}.",
            "",
        ]
    return lines


def before_lines(c: Ctx, types: Counter[str] | None = None) -> list[str]:
    reg = Counter(region_of(s.series) for s in c.segs)
    sp = yb.fall_spans(c.segs, c.cnts[c.j].d)
    fr = Counter(region_of(x) for x, _, _ in sp)
    return [
        *data_lines(c, types),
        *yb.before_section(c.levels, c.nsec, c.segs, c.cnts, c.j),
        "(In this table 'Countries' means issuers, and 'Segment' an issuer number with its "
        "region group.)",
        "",
        "Segments by region group: "
        + ", ".join(f"{k[2:]} {v}" for k, v in sorted(reg.items()))
        + ". Falls at the chosen rung by region group: "
        + ", ".join(f"{k[2:]} {v}" for k, v in sorted(fr.items()))
        + f". Chosen rung {c.cnts[c.j].d:.1%} with {c.cnts[c.j].linked} linked clusters (stop "
        f"rule: fewer than {STOP_CLUSTERS}).",
        "",
    ]


def tries_row(now: str, variant: str, segs: Sequence[i17.Seg], cash: bool = False) -> str:
    row = yb.tries_row(now, variant, segs, cash)
    return row.replace(f"| {yb.IDEA} |", f"| {IDEA} |", 1)


def append_rows(rows: Sequence[str]) -> int:
    text = harness.TRIES.read_text()
    new = [r for r in rows if f"| {IDEA} | {r.split(' | ')[2]} |" not in text]
    with harness.TRIES.open("a") as f:
        f.writelines(new)
    return len(new)


def base_verdict(v: str) -> str:
    """p1-bonds-1's verdict text without its "(not exposure only)" tail, so it compares with
    p1-joint-null-1's ORDER (#565's copy compared the full text and never matched)."""
    return v.split(" (", 1)[0]


def final_verdict(card: str, joint: str) -> str:
    c = base_verdict(card)
    return jn.weaker(c, joint) if c in jn.ORDER else card


ANSWER = {
    jn.ORDER[2]: "Holds: timing shows issuer by issuer",
    jn.ORDER[1]: "Between",
    jn.ORDER[0]: "Does not hold (exposure only)",
    "Does not hold": "Does not hold (the insurance itself fails)",
    "Too few falls": "Too few falls",
}


def before(log: bool) -> None:
    c = setup()
    types = type_check(c.rows)
    text = HEADER + before_lines(c, types)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(text) + "\n")
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        cc = "/".join(f"{x.falls}:{x.linked}" for x in c.cnts)
        note = (
            f"before scoring (card), holding levels only: {len(c.segs)} segments of "
            f"{len({s.series for s in c.segs})} issuers; falls:linked clusters at "
            f"25/20/15/10/7.5/5% {cc}; threshold {c.cnts[c.j].d:.1%}; two-month gaps filled "
            f"{c.filled} (research/results/p1-railway-issuer-1.md)"
        )
        if f"| {IDEA} | before scoring" not in harness.TRIES.read_text():
            with harness.TRIES.open("a") as f:
                f.write(f"| {now} | {IDEA} | {note} | note | train | - | - | - | - | - | - |\n")
    print("\n".join(text[:40]))


def run(log: bool, worlds: int, check_worlds: int, workers: int) -> None:
    c = setup()
    if c.cnts[c.j].linked < STOP_CLUSTERS:
        print(f"STOP: {c.cnts[c.j].linked} linked clusters at the chosen rung (Too few falls)")
        return
    d, lv = c.cnts[c.j].d, c.levels
    runs: list[tuple[str, str, list[i17.Seg], dict[str, Levels], float, int, int]] = [
        ("tsmom12m@p1-rail-issuer", "Primary", c.segs, lv, d, 0, worlds)
    ]
    nospike = clean(c.rows, Counter(), spike=False)
    for key, lab, inc, qs in (
        ("price-only", "Check 2: price only", "none", c.quotes),
        ("yield-flag", "Check 3: coupon only with a printed yield", "yield", c.quotes),
        ("no-spike", "Check 4: spike rule S1 off", "coupon", nospike),
    ):
        lk, _, _ = issuer_levels(qs, inc)
        sg = yb.pool_segs(lk)
        dk = yb.LADDER[yb.choose(yb.fall_counts(sg))]
        runs.append((f"tsmom12m@p1-rail-{key}", f"{lab} (own rung {dk:.1%})", sg, lk, dk, 0, 0))
    drop = frozenset(k for k in lv if region_of(k) in HIGH_GRADE)
    runs.append(
        (
            "tsmom12m@p1-rail-no-high-grade",
            "Check 5: without British and Indian issuers",
            yb.pool_segs(lv, drop=drop),
            lv,
            d,
            0,
            0,
        )
    )
    for kk in (c.j - 1, c.j + 1):
        if 0 <= kk < len(yb.LADDER):
            x = yb.LADDER[kk]
            runs.append(
                (f"tsmom12m@p1-rail-d{x:.3f}", f"Check 6: d = {x:.1%}", c.segs, lv, x, 0, 0)
            )
    runs.append(
        (
            "tsmom12m@p1-rail-lag1",
            "Check 7: signal one month older",
            yb.pool_segs(lv, lag=1),
            lv,
            d,
            1,
            0,
        )
    )
    for key, lab, lo, hi in (
        ("era1", "Check 8a: 1869-1899", yb.FIRST, ym(1899, 12)),
        ("era2", "Check 8b: 1899-1926 (1899 warm-up)", ym(1899, 1), yb.LAST),
    ):
        runs.append((f"tsmom12m@p1-rail-{key}", lab, yb.pool_segs(lv, lo=lo, hi=hi), lv, d, 0, 0))

    results: dict[str, yb.Result] = {}
    jobs: list[tuple[str, str, int]] = []
    _JOBS.clear()
    for key, lab, sg, lk, dk, lag, w in runs:
        r = yb.evaluate(lab, sg, lk, dk, 0, lag)
        nw = w or check_worlds
        r.worlds = nw
        results[key] = r
        if r.ev.eps:
            yb.attach_raw(sg, lk, lag)
            _JOBS[key] = Job(key, lab, sg, lk, dk, lag)
            jobs += [(key, kd, nw) for kd in (("ar1", "bb", "iid") if w else ("ar1", "bb"))]
    joint_keys = [
        k
        for k in ("tsmom12m@p1-rail-issuer", "tsmom12m@p1-rail-price-only", "tsmom12m@p1-rail-lag1")
        if k in _JOBS
    ]
    jobs += [(k, kind, worlds) for k in joint_keys for kind in ("jar1", "jbb")]
    for key, r in results.items():
        print(key, r.ev.n, "falls", len(r.linked), "clusters", flush=True)
    data = run_worlds(jobs, i17.cache_root() / CACHE, workers)
    for key, r in results.items():
        if key in data:
            r.gaps = {
                k: np.array([x["g"] for x in v], dtype=float)
                for k, v in data[key].items()
                if k in ("ar1", "bb", "iid")
            }
    prim = results["tsmom12m@p1-rail-issuer"]

    jrows, jread = [], {}
    for k in joint_keys:
        jb = _JOBS[k]
        o = jn.observed(jn.Run(k, jb.label, jb.segs, jb.d, jb.lag, True))
        res = {kind: data[k][kind] for kind in ("jar1", "jbb")}
        pg = {kind: jn.p_of(jn.worlds_of(res, kind), o.g, "g") for kind in res}  # type: ignore[arg-type]
        pc = {kind: jn.p_of(jn.worlds_of(res, kind), o.gcl, "gcl") for kind in res}  # type: ignore[arg-type]
        pj, pjc = max(pg.values()), max(pc.values())
        jread[k] = (o, pj, pjc)
        fpc = {
            kind: float(
                np.median([w.falls / w.clusters for w in jn.worlds_of(res, kind) if w.clusters])  # type: ignore[arg-type]
            )
            for kind in res
        }
        jrows.append(
            f"| {jb.label} | {o.falls} / {o.clusters} ({o.top:.2f}) | {o.g:+.3f} | **{pj:.3f}** "
            f"({pg['jar1']:.3f} / {pg['jbb']:.3f}) | {o.gcl:+.3f} | **{pjc:.3f}** "
            f"({pc['jar1']:.3f} / {pc['jbb']:.3f}) | {o.p_boot_cl:.3f} | "
            f"{o.falls / o.clusters:.2f} / {fpc['jar1']:.2f} / {fpc['jbb']:.2f} | "
            f"{jn.q(np.array([w.g for w in jn.worlds_of(res, 'jbb')]))} |"  # type: ignore[arg-type]
        )
    o, pj, pjc = jread["tsmom12m@p1-rail-issuer"]
    card_v = prim.verdict
    joint_v = jn.bond_joint_verdict(pj)
    final = final_verdict(card_v, joint_v)
    wording = jn.bond_wording(pj, pjc, o.p_boot_cl)
    flags = [
        lab
        for key, lab in (
            ("tsmom12m@p1-rail-price-only", "check 2"),
            ("tsmom12m@p1-rail-yield-flag", "check 3"),
            ("tsmom12m@p1-rail-lag1", "check 7"),
        )
        if base_verdict(card_v) == jn.ORDER[2] and base_verdict(results[key].verdict) != jn.ORDER[2]
    ]

    sov = yb.setup()
    cf = yb.fall_spans(c.segs, d)
    k_c, n_c = cluster_overlap(cf, yb.fall_spans(sov[3], SOV_D))
    per_iss = Counter(x for x, _, _ in cf)
    fr = Counter(region_of(x) for x, _, _ in cf)

    cash = yb.boe_cash()
    segs_c = yb.pool_segs(lv, cash)
    ev_c = ib.evaluate("Check 1: cash at the BoE discount rate", segs_c, d, d)
    bv = yb.book_view(c.segs)
    bd, bfalls, bcnt = yb.book_falls(bv)
    bk, bn, bp = i1.sign_test([x[3] for x in bfalls])
    sh_r, tot_r, mdd_r = yb.book_stats(bv.rule)
    sh_h, tot_h, mdd_h = yb.book_stats(bv.hold)
    k1 = sum(e.ins_tb > 0 for e in ev_c.eps)

    quals = prim.qualifiers if base_verdict(card_v) in jn.ORDER else "-"
    text = list(HEADER)
    text += [
        "## Answer (card rules)",
        "",
        f"- Card verdict (per-segment nulls): **{card_v}** ({quals}).",
        f"- Joint nulls: p_J G {pj:.3f}, p_J G_cl {pjc:.3f}, p_boot_cl {o.p_boot_cl:.3f}; joint "
        f"verdict {joint_v}; wording outcome ({wording}).",
        f"- **Final verdict (weaker of the two): {final}. Answer: {ANSWER.get(final, final)}.**",
        "- Fragility flags (card verdict lost under checks 2, 3, 7): "
        f"{', '.join(flags) or 'none'}.",
        f"- Falls at {d:.1%} by region group: "
        + ", ".join(f"{k[2:]} {v}" for k, v in sorted(fr.items()))
        + f"; issuers with a fall {len(per_iss)}, most falls on one issuer "
        f"{max(per_iss.values()) if per_iss else 0}.",
        f"- Overlap with the sovereign calendar (p1-bonds-1 primary, d 20%): {k_c} of {n_c} "
        f"linked clusters of this pool overlap a sovereign cluster window.",
        "",
        "## Summary",
        "",
        *yb.SUM_HEAD,
        *(yb.sum_row(r) for r in results.values()),
        "",
        f"Check 1 (cash at the BoE discount rate when out; no nulls): falls with I > 0 {k1} of "
        f"{len(ev_c.eps)}; sign p {i1.sign_test([e.ins_tb for e in ev_c.eps])[2]:.3g}; mean S "
        f"{np.mean([e.ins_tb / abs(e.hold) for e in ev_c.eps]) if ev_c.eps else math.nan:+.2f}.",
        "",
        "## Joint nulls (p1-joint-null-1's JAR1 and JBB)",
        "",
        "| Run | Falls / clusters (largest share) | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl "
        "(JAR1 / JBB) | p_boot_cl | Falls a cluster: observed / JAR1 / JBB median | JBB median G "
        "(5-95%) |",
        "|---|---|---:|---|---:|---|---:|---|---|",
        *jrows,
        "",
        "## Primary: tests",
        "",
        *yb.test_rows(prim),
        "## Primary: timing controls and AR-preserving nulls",
        "",
        *yb.control_rows(prim),
        "## Check 9: the pool as one equal-slot book (description)",
        "",
        f"Equal slot over the issuers scored each month, {bv.country_months:,} issuer-months "
        f"{ym_str(bv.months[0])}..{ym_str(bv.months[-1])}. `tsmom12` per issuer: Sharpe "
        f"{sh_r:.2f}, total {tot_r:+.0%}, worst drawdown {mdd_r:.1%}, {bv.flips_cy:.2f} flips an "
        f"issuer-year; holding every issuer: Sharpe {sh_h:.2f}, total {tot_h:+.0%}, worst "
        f"drawdown {mdd_h:.1%} (cash at 0, sqrt(12)). Book holding-index falls at "
        f"25/20/15/10/7.5/5%: {'/'.join(map(str, bcnt))}; threshold {bd:.1%}: rule lost less "
        f"in {sum(1 for x in bfalls if x[3] > 0)} of {len(bfalls)} (sign p {bp:.3g}, ties "
        f"dropped: {bk} of {bn}).",
        "",
        "| Peak | Trough | Holding, log pts | I |",
        "|---|---|---:|---:|",
        *(
            f"| {yb.fmt_m(bv.months, a)} | {yb.fmt_m(bv.months, b)} | {h:+.1f} | {i:+.1f} |"
            for a, b, h, i in bfalls
        ),
        "",
        "## Primary: linked clusters (the pool's crash calendar)",
        "",
        *yb.cluster_rows(prim),
        "## Primary: every fall",
        "",
        *yb.fall_rows(prim),
        *before_lines(c),
    ]
    OUT.write_text("\n".join(text) + "\n")
    print("\n".join(text[:40]))
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        rows = [tries_row(now, key, sg) for key, _, sg, *_ in runs]
        rows.append(tries_row(now, "tsmom12m@p1-rail-cash-discount", segs_c, cash=True))
        rows.append(
            f"| {now} | {IDEA} | joint-resampling null (card, kill-only, re-scoring, not a try) "
            f"of the primary: G {o.g:+.3f} p_J {pj:.3f}, G_cl {o.gcl:+.3f} p_J_cl {pjc:.3f} "
            f"(larger of JAR1 and JBB, {worlds} worlds each); card verdict {card_v}; final "
            f"{final}; research/p1-railway-issuer-1.md | note | train | - | - | - | - | - | - |\n"
        )
        print("rows logged:", append_rows(rows))


def main(argv: Sequence[str]) -> None:
    def arg(name: str, default: int) -> int:
        return int(argv[argv.index(name) + 1]) if name in argv else default

    if argv and argv[0] == "before":
        before("--log" in argv)
    elif argv and argv[0] == "run":
        run(
            "--log" in argv,
            arg("--worlds", yb.WORLDS),
            arg("--check-worlds", yb.CHECK_WORLDS),
            arg("--workers", WORKERS),
        )
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
