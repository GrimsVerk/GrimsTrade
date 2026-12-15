"""p1-credit-bonds-1: p1-bonds-1's timing checks on P1's corporate and railway bonds 1869-1926.

    uv run python -I research/lib/p8audit.py research/lib/p1creditbonds1.py before [--log]
    uv run python -I research/lib/p8audit.py research/lib/p1creditbonds1.py run [--log]
        [--worlds N] [--check-worlds N] [--workers K]

Card: research/cards/p1-credit-bonds-1.md. Data: private dataset P1 ("London-listed corporate and
railway bonds 1869-1929 (P1)"), the same all-securities file as p1-bonds-1, located through the
private registry (`p1bonds1.p1_bonds`); non-commercial research use, raw rows never printed,
committed or redistributed; only statistics leave the cache.

New here: the corporate-bond loader, the country index with the corrected two-month-gap fill
(p1-stocks-1's A4 with the first filled month flat), a parallel driver for the null worlds and
the joint nulls of p1-joint-null-1, the overlap with the sovereign calendar, and the report. The
rule, falls, clusters, statistics, verdict table and nulls are p1-bonds-1's and p1-joint-null-1's
code, unchanged.
"""

from __future__ import annotations

import csv
import io
import json
import math
import multiprocessing as mp
import statistics
import sys
import zipfile
from collections import defaultdict
from collections.abc import Sequence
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

IDEA = "p1-credit-bonds-1"
ym, ym_str = i17.ym, i17.ym_str
Levels = dict[int, float]

TYPE = "Corporate Bond"
STOP_CLUSTERS = 5  # brief: fewer linked clusters at the chosen rung -> stop before scoring
DROP_NEW = frozenset(yb.JST16 | {"USA"})
SOV_D = 0.20  # p1-bonds-1's primary rung (its sovereign calendar)
OUT = harness.RESEARCH / "results" / "p1-credit-bonds-1.md"
CACHE = "p1-credit-bonds-1/worlds.json"  # under the cache root; our own statistics only
WORKERS = 3


# --- loading (the raw file never leaves the cache) ---


def keep_row(r: dict[str, str]) -> bool:
    return (
        r.get("Type") == TYPE
        and r.get("Currency") == "GBP"
        and (r.get("CapitalPar") or "").strip() in ("100", "")
        and bool((r.get("ISO") or "").strip())
    )


RATIO_BAND = (0.5, 1.5)  # amendment A1: c / P x 100 over the printed yield, per 100 nominal
MIN_PRICE_NO_YIELD = 40.0  # amendment A1: securities that never print a yield
SCREEN: dict[str, int] = {}  # counts of the last screen (for the report)


def per_100(ratios: Sequence[float], prices: Sequence[float]) -> bool:
    """Amendment A1: a security is quoted per 100 nominal when the median over its rows with a
    printed yield of (coupon / price x 100) / printed yield lies in RATIO_BAND; a security that
    never prints a yield, when its median late price is at least MIN_PRICE_NO_YIELD."""
    if ratios:
        return RATIO_BAND[0] <= statistics.median(ratios) <= RATIO_BAND[1]
    return statistics.median(prices) >= MIN_PRICE_NO_YIELD


def parse_rows(rows: object, screen: bool = True) -> list[yb.Quote]:
    out = []
    ratios: dict[str, list[float]] = defaultdict(list)
    prices: dict[str, list[float]] = defaultdict(list)
    for r in rows:  # type: ignore[attr-defined]
        if not keep_row(r):
            continue
        m = ym(int(r["Year"]), int(r["Month"]))
        if not yb.FIRST <= m <= yb.LAST:
            continue
        c = yb.coupon_of(r.get("Name", ""))
        try:
            p = float(r.get("PriceMonthLate") or "")
        except ValueError:
            continue
        if c is None or not p > 0:
            continue
        yt = (r.get("YieldInvt") or "").strip()
        try:
            y = float(yt)
        except ValueError:
            y = math.nan
        if y > 0:
            ratios[r["NewID"]].append(c / p * 100 / y)
        prices[r["NewID"]].append(p)
        out.append(yb.Quote(r["NewID"], r["ISO"], m, p, c, bool(yt)))
    if not screen:
        return out
    keep = {k for k in prices if per_100(ratios[k], prices[k])}
    SCREEN.clear()
    SCREEN.update(
        securities=len(prices),
        kept=len(keep),
        dropped_by_ratio=sum(1 for k in prices if ratios[k] and k not in keep),
        dropped_no_yield=sum(1 for k in prices if not ratios[k] and k not in keep),
        rows_dropped=sum(len(v) for k, v in prices.items() if k not in keep),
        rows=sum(len(v) for v in prices.values()),
    )
    return [q for q in out if q.sid in keep]


def load_quotes(root: Path | None = None) -> list[yb.Quote]:
    root = root or i17.cache_root()
    rel, member = yb.p1_bonds()
    with zipfile.ZipFile(root / rel) as z:
        text = io.TextIOWrapper(z.open(member), encoding="utf-8", errors="replace")
        return parse_rows(csv.DictReader(text))


def credit_levels(
    quotes: Sequence[yb.Quote],
    income: str = "coupon",
    min_pairs: int = yb.MIN_PAIRS,
    fill: bool = True,
) -> tuple[dict[str, Levels], dict[str, int], int]:
    """ISO -> chained median index of monthly log total returns, as `p1bonds1.country_levels`
    (identical when fill is False), plus the card's two-month-gap rule: a run of exactly two
    uncounted months m, m+1 between counted months m-1 and m+2 is filled from the two-month
    pairs (priced in m-1 and m+1, not in m; at least min_pairs): month m gets 0 and month m+1
    the whole median two-month log return. Returns levels, securities per ISO, filled runs."""
    last: dict[str, yb.Quote] = {}
    one: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    two: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    secs: dict[str, set[str]] = defaultdict(set)
    for q in sorted(quotes, key=lambda x: (x.sid, x.m)):
        prev = last.get(q.sid)
        if prev is not None and q.m - prev.m in (1, 2):
            span = q.m - prev.m
            paid = income == "coupon" or (income == "yield" and q.has_yield)
            inc = span * q.coupon / 12 if paid else 0.0
            (one if span == 1 else two)[q.iso][q.m].append(math.log((q.price + inc) / prev.price))
        last[q.sid] = q
        secs[q.iso].add(q.sid)
    out: dict[str, Levels] = {}
    filled = 0
    for iso, by_m in one.items():
        ret = {m: statistics.median(v) for m, v in by_m.items() if len(v) >= min_pairs}
        if fill and ret:
            for m in range(min(ret), max(ret) + 1):
                v2 = two[iso].get(m + 1, [])
                gap = m - 1 in ret and m not in ret and m + 1 not in ret and m + 2 in ret
                if gap and len(v2) >= min_pairs:
                    ret[m], ret[m + 1] = 0.0, statistics.median(v2)
                    filled += 1
        lev: Levels = {}
        lvl, prev_m = 100.0, None
        for m in sorted(ret):
            if prev_m is not None and m == prev_m + 1:
                lvl *= math.exp(ret[m])
            lev[m] = lvl  # the first counted month of a run is its base
            prev_m = m
        if lev:
            out[iso] = lev
    return out, {k: len(v) for k, v in secs.items()}, filled


@dataclass
class Ctx:
    quotes: list[yb.Quote]
    levels: dict[str, Levels]
    nsec: dict[str, int]
    filled: int
    segs: list[i17.Seg]
    cnts: list[yb.Count]
    j: int


def setup() -> Ctx:
    quotes = load_quotes()
    levels, nsec, filled = credit_levels(quotes)
    segs = yb.pool_segs(levels)
    cnts = yb.fall_counts(segs)
    return Ctx(quotes, levels, nsec, filled, segs, cnts, yb.choose(cnts))


# --- overlap with the sovereign calendar (description) ---


def overlaps(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]


def sovereign_overlap(
    falls: Sequence[tuple[str, int, int]],
    clusters: Sequence[Sequence[tuple[int, int]]],
    sov: Sequence[tuple[str, int, int]],
) -> tuple[int, int, int, int]:
    """(falls overlapping a same-country sovereign fall, falls, clusters overlapping any
    sovereign cluster window, clusters). Falls as (country, peak, trough)."""
    k = sum(
        1 for c, a, b in falls if any(sc == c and overlaps((a, b), (sa, sb)) for sc, sa, sb in sov)
    )
    sw = [
        (min(x for x, _ in g), max(y for _, y in g))
        for g in yb.link_months([(a, b) for _, a, b in sov])
    ]
    cw = [(min(x for x, _ in g), max(y for _, y in g)) for g in clusters]
    kc = sum(1 for w in cw if any(overlaps(w, s) for s in sw))
    return k, len(falls), kc, len(cw)


# --- the parallel driver (per-segment nulls of p1bonds1, joint nulls of p1jointnull1) ---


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


# --- report helpers ---


HEADER = [
    "# p1-credit-bonds-1: crash insurance of monthly `tsmom12` on London-listed corporate and "
    "railway bonds 1869-1926",
    "",
    "Card: `cards/p1-credit-bonds-1.md`. Written by `lib/p1creditbonds1.py`. Data: private dataset "
    "P1 (London-listed corporate and railway bonds 1869-1929; non-commercial research use, raw "
    "data never committed). Only derived statistics appear here. Country index = chained median "
    "of sterling corporate-bond monthly log total returns (price plus c/12) by the borrower's "
    "country, months with at least 3 securities, two-month gaps filled flat-then-whole (card); "
    "log points = 100 x natural log, rule minus holding. Cash earns 0 unless a row says otherwise.",
    "",
]


def before_lines(c: Ctx) -> list[str]:
    return [
        *yb.before_section(c.levels, c.nsec, c.segs, c.cnts, c.j),
        f"Amendment A1 screen (quoted per 100 nominal): {SCREEN.get('kept', 0)} of "
        f"{SCREEN.get('securities', 0)} securities kept; dropped "
        f"{SCREEN.get('dropped_by_ratio', 0)} by the yield ratio, "
        f"{SCREEN.get('dropped_no_yield', 0)} without a printed yield and a "
        f"median price under {MIN_PRICE_NO_YIELD:.0f}; {SCREEN.get('rows_dropped', 0):,} of "
        f"{SCREEN.get('rows', 0):,} priced rows. "
        f"Two-month gaps filled by the card's rule (first month flat): {c.filled} runs. "
        f"Chosen rung {c.cnts[c.j].d:.1%} with {c.cnts[c.j].linked} linked clusters (stop rule: "
        f"fewer than {STOP_CLUSTERS}).",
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
    p1-joint-null-1's ORDER (the full text never matched: p1-credit-verdict-fix-1, as #577's
    p1railissuer1.base_verdict)."""
    return v.split(" (", 1)[0]


def final_verdict(card: str, joint: str) -> str:
    c = base_verdict(card)
    return jn.weaker(c, joint) if c in jn.ORDER else card


def card_qualifiers(card: str, prim: yb.Result) -> str:
    """The card's qualifier text, shown only for a verdict on the joint-null scale."""
    return prim.qualifiers if base_verdict(card) in jn.ORDER else "-"


FLAG_CHECKS = (
    ("tsmom12m@p1-credit-price-only", "check 2"),
    ("tsmom12m@p1-credit-yield-flag", "check 3"),
    ("tsmom12m@p1-credit-lag1", "check 7"),
)


def fragility_flags(card: str, verdicts: dict[str, str]) -> list[str]:
    """Checks 2, 3, 7 under which a card verdict of the top rung loses that rung."""
    if base_verdict(card) != jn.ORDER[2]:
        return []
    return [lab for key, lab in FLAG_CHECKS if base_verdict(verdicts[key]) != jn.ORDER[2]]


ANSWER = {
    jn.ORDER[2]: "Timing holds for private credit",
    jn.ORDER[1]: "Between",
    jn.ORDER[0]: "Does not hold for private credit (exposure only)",
    "Does not hold": "Insurance does not hold",
    "Too few falls": "Too few falls",
}


# --- commands ---


def before(log: bool) -> None:
    c = setup()
    text = HEADER + before_lines(c)
    OUT.write_text("\n".join(text))
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        cc = "/".join(f"{x.falls}:{x.linked}" for x in c.cnts)
        note = (
            f"before scoring (card), holding levels only: {len(c.segs)} segments in "
            f"{len({s.series for s in c.segs})} countries; falls:linked clusters at "
            f"25/20/15/10/7.5/5% {cc}; threshold {c.cnts[c.j].d:.1%}; two-month gaps filled "
            f"{c.filled} (research/results/p1-credit-bonds-1.md)"
        )
        if f"| {IDEA} | before scoring" not in harness.TRIES.read_text():
            with harness.TRIES.open("a") as f:
                f.write(f"| {now} | {IDEA} | {note} | note | train | - | - | - | - | - | - |\n")
    print("\n".join(text[-60:]))


def run(log: bool, worlds: int, check_worlds: int, workers: int) -> None:
    c = setup()
    if c.cnts[c.j].linked < STOP_CLUSTERS:
        print(f"STOP: {c.cnts[c.j].linked} linked clusters at the chosen rung (Too few falls)")
        return
    d, lv, quotes = c.cnts[c.j].d, c.levels, c.quotes
    runs: list[tuple[str, str, list[i17.Seg], dict[str, Levels], float, int, int]] = [
        ("tsmom12m@p1-credit-pool", "Primary", c.segs, lv, d, 0, worlds)
    ]
    for key, lab, inc, mp_ in (
        ("price-only", "Check 2: price only", "none", yb.MIN_PAIRS),
        ("yield-flag", "Check 3: coupon only with a printed yield", "yield", yb.MIN_PAIRS),
        ("thin", "Check 4: at least 1 security a month", "coupon", 1),
    ):
        lk, _, _ = credit_levels(quotes, inc, mp_)
        sg = yb.pool_segs(lk)
        dk = yb.LADDER[yb.choose(yb.fall_counts(sg))]
        runs.append((f"tsmom12m@p1-credit-{key}", f"{lab} (own rung {dk:.1%})", sg, lk, dk, 0, 0))
    runs.append(
        (
            "tsmom12m@p1-credit-new-countries",
            "Check 5: new countries only (no JST-16, no US)",
            yb.pool_segs(lv, drop=DROP_NEW),
            lv,
            d,
            0,
            0,
        )
    )
    for k in (c.j - 1, c.j + 1):
        if 0 <= k < len(yb.LADDER):
            x = yb.LADDER[k]
            runs.append(
                (f"tsmom12m@p1-credit-d{x:.3f}", f"Check 6: d = {x:.1%}", c.segs, lv, x, 0, 0)
            )
    runs.append(
        (
            "tsmom12m@p1-credit-lag1",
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
        runs.append((f"tsmom12m@p1-credit-{key}", lab, yb.pool_segs(lv, lo=lo, hi=hi), lv, d, 0, 0))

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
            jobs += [(key, k, nw) for k in (("ar1", "bb", "iid") if w else ("ar1", "bb"))]
    joint_keys = [
        k
        for k in (
            "tsmom12m@p1-credit-pool",
            "tsmom12m@p1-credit-price-only",
            "tsmom12m@p1-credit-lag1",
        )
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
    prim = results["tsmom12m@p1-credit-pool"]

    # joint nulls (p1-joint-null-1's statistics)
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
    o, pj, pjc = jread["tsmom12m@p1-credit-pool"]
    card_v = prim.verdict
    joint_v = jn.bond_joint_verdict(pj)
    final = final_verdict(card_v, joint_v)
    wording = jn.bond_wording(pj, pjc, o.p_boot_cl)
    flags = fragility_flags(card_v, {k: results[k].verdict for k, _ in FLAG_CHECKS})

    # sovereign overlap (description)
    sov = yb.setup()
    sov_falls = yb.fall_spans(sov[3], SOV_D)
    cf = yb.fall_spans(c.segs, d)
    k_f, n_f, k_c, n_c = sovereign_overlap(
        cf, yb.link_months([(a, b) for _, a, b in cf]), sov_falls
    )

    cash = yb.boe_cash()
    segs_c = yb.pool_segs(lv, cash)
    ev_c = ib.evaluate("Check 1: cash at the BoE discount rate", segs_c, d, d)
    bv = yb.book_view(c.segs)
    bd, bfalls, bcnt = yb.book_falls(bv)
    bk, bn, bp = i1.sign_test([x[3] for x in bfalls])
    sh_r, tot_r, mdd_r = yb.book_stats(bv.rule)
    sh_h, tot_h, mdd_h = yb.book_stats(bv.hold)
    k1 = sum(e.ins_tb > 0 for e in ev_c.eps)

    quals = card_qualifiers(card_v, prim)
    flag_txt = ", ".join(flags) or "none"
    text = list(HEADER)
    text += [
        "## Answer (card rules)",
        "",
        f"- Card verdict (per-segment nulls): **{card_v}** ({quals}).",
        f"- Joint nulls: p_J G {pj:.3f}, p_J G_cl {pjc:.3f}, p_boot_cl {o.p_boot_cl:.3f}; joint "
        f"verdict {joint_v}; wording outcome ({wording}).",
        f"- **Final verdict (weaker of the two): {final}. Answer: {ANSWER.get(final, final)}.**",
        f"- Fragility flags (card verdict lost under checks 2, 3, 7): {flag_txt}.",
        f"- Overlap with the sovereign calendar (p1-bonds-1 primary, d 20%): {k_f} of {n_f} "
        f"corporate falls overlap a same-country sovereign fall; {k_c} of {n_c} corporate linked "
        f"clusters overlap a sovereign cluster window.",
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
        f"Equal slot over the countries scored each month, {bv.country_months:,} country-months "
        f"{ym_str(bv.months[0])}..{ym_str(bv.months[-1])}. `tsmom12` per country: Sharpe "
        f"{sh_r:.2f}, total {tot_r:+.0%}, worst drawdown {mdd_r:.1%}, {bv.flips_cy:.2f} flips a "
        f"country-year; holding every country: Sharpe {sh_h:.2f}, total {tot_h:+.0%}, worst "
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
        rows.append(tries_row(now, "tsmom12m@p1-credit-cash-discount", segs_c, cash=True))
        rows.append(
            f"| {now} | {IDEA} | joint-resampling null (card, kill-only, re-scoring, not a try) "
            f"of the primary: G {o.g:+.3f} p_J {pj:.3f}, G_cl {o.gcl:+.3f} p_J_cl {pjc:.3f} "
            f"(larger of JAR1 and JBB, {worlds} worlds each); card verdict {card_v}; final "
            f"{final}; research/p1-credit-bonds-1.md | note | train | - | - | - | - | - | - |\n"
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
