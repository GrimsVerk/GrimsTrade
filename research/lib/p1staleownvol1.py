"""p1-stale-ownvol-1: a stale-price check of the P1 equity index, then `own_vol_70` (rule X) on
the P1 equity pool with #231's paired-Sharpe design (London equities 1869-1926, private
dataset P1).

    uv run python -I research/lib/p8audit.py research/lib/p1staleownvol1.py data
    uv run python -I research/lib/p8audit.py research/lib/p1staleownvol1.py part1 [--worlds N]
    uv run python -I research/lib/p8audit.py research/lib/p1staleownvol1.py part2

Card: research/cards/p1-stale-ownvol-1.md. Data: private dataset P1 (never named, cited or
committed in this public repo; paths from the private registry, as `p1stocks1`). The loader,
equity filter, groups, pairs, crash calendar, scores, tests and null worlds are p1-stocks-1's
(`p1stocks1`, PR #415) unchanged; new here are the trade-evidence columns (the month's high and
low), the stale-price-robust pairs, the A4 fill without the next month's price, and the own-vol
run on the group indices with `pooled2_core` (#231's code). Only statistics leave the cache.
"""

from __future__ import annotations

import csv
import io
import math
import sys
import zipfile
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import harness  # noqa: E402
import insure1709 as i17  # noqa: E402
import p1bonds1 as yb  # noqa: E402
import p1stocks1 as ps  # noqa: E402

IDEA = "p1-stale-ownvol-1"
ym, ym_str = i17.ym, i17.ym_str
EXTRA = "p1-stale-ownvol-1/extra-v1.npz"  # under the cache root; derived, never committed
RES = harness.RESEARCH / "results"
DATA_OUT = RES / "p1-stale-ownvol-1-data.md"
FIRST, LAST = ps.FIRST, ps.LAST


# --- trade evidence: the month's high and low, aligned row for row with `ps.parse_all` ---


@dataclass
class Extra:
    m: np.ndarray  # ym, for the alignment check
    high: np.ndarray
    low: np.ndarray
    lb_num: np.ndarray  # bool: the last-business column holds a number (a price, not a date)


def parse_extra(root: Path | None = None) -> Extra:
    """The month's high and low price per row, in `ps.parse_all`'s row order (same files, same
    row skip rule). Cached as a compact derived file under the cache root."""
    root = root or i17.cache_root()
    path = root / EXTRA
    if path.exists():
        z = np.load(path, allow_pickle=False)
        return Extra(**{k: z[k] for k in z.files})
    cols: dict[str, list[float | int | bool]] = {"m": [], "high": [], "low": [], "lb_num": []}
    for src in ps.p1_files(root)[0]:
        with zipfile.ZipFile(src) as zf:
            text = io.TextIOWrapper(zf.open(zf.namelist()[0]), encoding="utf-8", errors="replace")
            for r in csv.DictReader(text):
                try:
                    m = ym(int(r["year"]), int(r["month"]))
                except (KeyError, ValueError):
                    continue
                cols["m"].append(m)
                cols["high"].append(ps.num(r.get("pricemonthhigh")))
                cols["low"].append(ps.num(r.get("pricemonthlow")))
                cols["lb_num"].append(math.isfinite(ps.num(r.get("lastbusiness"))))
    ex = Extra(
        m=np.array(cols["m"], dtype=np.int32),
        high=np.array(cols["high"], dtype=float),
        low=np.array(cols["low"], dtype=float),
        lb_num=np.array(cols["lb_num"], dtype=bool),
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(path, **ex.__dict__)
    return ex


def traded(ex: Extra) -> np.ndarray:
    """Trade evidence in the month: high and low both printed and the high above the low."""
    ok = np.isfinite(ex.high) & np.isfinite(ex.low)
    return ok & (np.where(ok, ex.high, 0.0) > np.where(ok, ex.low, 0.0))


def pair_index(p: ps.Parsed) -> tuple[np.ndarray, np.ndarray]:
    """Row indices (start, end) of the pairs `ps.pairs_of` keeps, in its order (same rules)."""
    keep = p.equity & p.has_price & (p.grp != ps.EXCLUDE_GROUP)
    idx = np.nonzero(keep)[0]
    order = idx[np.lexsort((p.m[idx], p.sid[idx]))]
    sid, m = p.sid[order], p.m[order]
    dup = np.zeros(len(order), dtype=bool)
    same = (sid[1:] == sid[:-1]) & (m[1:] == m[:-1])
    dup[1:] |= same
    dup[:-1] |= same
    order, sid, m = order[~dup], sid[~dup], m[~dup]
    a, b = order[:-1], order[1:]
    span = (m[1:] - m[:-1]).astype(int)
    ok = (sid[1:] == sid[:-1]) & ((span == 1) | (span == 2))
    pa, pb = p.paid[a], p.paid[b]
    paid_changed = np.isfinite(pa) & np.isfinite(pb) & ~np.isclose(pa, pb)
    rel = p.price[b] / p.price[a]
    in_range = (rel >= 1 / ps.MAX_REL) & (rel <= ps.MAX_REL)
    ok &= ~paid_changed & in_range
    return a[ok], b[ok]


@dataclass
class Ctx:
    p: ps.Parsed
    pr: ps.Pairs
    a: np.ndarray
    b: np.ndarray
    tr: np.ndarray  # per row: traded

    def keep(self, mode: str) -> np.ndarray:
        """Pairs kept: 'all' (p1-stocks-1), 'both' (both ends traded), 'end' (end traded)."""
        if mode == "all":
            return np.ones(len(self.a), dtype=bool)
        if mode == "both":
            return self.tr[self.a] & self.tr[self.b]
        if mode == "end":
            return self.tr[self.b]
        raise ValueError(mode)

    def pairs(self, mode: str) -> ps.Pairs:
        return self.pr.take(self.keep(mode))


def setup() -> Ctx:
    p = ps.parse_all()
    ex = parse_extra()
    if len(ex.m) != len(p.m) or not np.array_equal(ex.m, p.m):
        raise AssertionError("trade-evidence rows do not align with the parsed quotes")
    pr = ps.pairs_of(p)
    a, b = pair_index(p)
    if not (np.array_equal(p.m[b], pr.m) and np.array_equal(p.sid[b], pr.sid)):
        raise AssertionError("pair_index does not reproduce pairs_of")
    return Ctx(p, pr, a, b, traded(ex))


# --- counts only (no return, level, fall or position) ---


def counted_months(pr: ps.Pairs) -> dict[str, set[int]]:
    """Group -> months with at least MIN_SECS one-month pairs, plus A4 fills (two-month runs
    between counted months with MIN_SECS two-month pairs at the run's end). Counts only."""
    out: dict[str, set[int]] = {}
    g = ps.names(pr.grp)
    for k in sorted(set(g.tolist())):
        sel = g == k
        m1 = pr.m[sel & (pr.span == 1)]
        m2 = pr.m[sel & (pr.span == 2)]
        u1, c1 = np.unique(m1, return_counts=True)
        u2, c2 = np.unique(m2, return_counts=True)
        ok = {int(x) for x, c in zip(u1, c1, strict=True) if c >= ps.MIN_SECS}
        two = {int(x) for x, c in zip(u2, c2, strict=True) if c >= ps.MIN_SECS}
        if ok:
            for mm in range(min(ok), max(ok) + 1):
                gap2 = mm - 1 in ok and mm not in ok and mm + 1 not in ok and mm + 2 in ok
                if gap2 and mm + 1 in two:
                    ok |= {mm, mm + 1}
        out[k] = ok
    return out


def seg_structure(months: dict[str, set[int]]) -> list[i17.Seg]:
    """p1-stocks-1's segments (12 warm-up + at least 60 scored months, 1869-01..1926-12) from
    the counted months alone: flat placeholder levels, no return is read."""
    flat = {k: dict.fromkeys(sorted(v), 100.0) for k, v in months.items() if v}
    return yb.pool_segs(flat, lo=FIRST, hi=LAST)


def data_step() -> None:
    c = setup()
    p, tr = c.p, c.tr
    eq = p.equity & p.has_price & (p.grp != ps.EXCLUDE_GROUP)
    ex = parse_extra()
    hl = np.isfinite(ex.high) & np.isfinite(ex.low)
    L = [
        "# p1-stale-ownvol-1: data step (trade evidence in P1's equity rows; counts only)",
        "",
        "Generated by `research/lib/p1staleownvol1.py data`. Counts and shares only: no return, "
        "index level, fall, autocorrelation or rule position. Data: private dataset P1 (not "
        "named here; raw files stay in the local cache, never committed). Equity rows, groups and "
        "pairs are p1-stocks-1's (`p1stocks1`, amendment A1-A4).",
        "",
        "## Trade evidence per priced equity row, by decade",
        "",
        "'High and low' = both the month's high and low printed; 'high > low' = printed and "
        "different (the card's trade evidence); 'high = low' = printed and equal; 'last-business "
        "number' = the source's last-business column holds a number (it is a price, not a date).",
        "",
        "| Decade | Section | Priced equity rows | High and low | High > low | High = low | "
        "Last-business number |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    dec = p.m // 120
    for d in sorted(set(dec[eq].tolist())):
        for s, name in ps.SECTIONS.items():
            sel = eq & (dec == d) & (p.sec == s)
            n = int(sel.sum())
            if not n:
                continue
            heq = sel & hl & (np.nan_to_num(ex.high) == np.nan_to_num(ex.low))
            L.append(
                f"| {d * 10}s | {name} | {n:,} | {(sel & hl).sum() / n:.2f} | "
                f"{(sel & tr).sum() / n:.2f} | {heq.sum() / n:.2f} | "
                f"{(sel & ex.lb_num).sum() / n:.2f} |"
            )
    L += ["", "## Pairs kept by each filter, by decade (one-month; two-month in brackets)", ""]
    L += [
        "| Decade | All pairs | Both ends traded | share | End traded | share |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    kb, ke = c.keep("both"), c.keep("end")
    pdec = c.pr.m // 120
    for d in sorted(set(pdec.tolist())):
        sel = pdec == d
        one, two = sel & (c.pr.span == 1), sel & (c.pr.span == 2)
        n = int(one.sum())
        L.append(
            f"| {d * 10}s | {n:,} ({int(two.sum()):,}) | {int((one & kb).sum()):,} "
            f"({int((two & kb).sum()):,}) | {(one & kb).sum() / max(n, 1):.2f} | "
            f"{int((one & ke).sum()):,} ({int((two & ke).sum()):,}) | "
            f"{(one & ke).sum() / max(n, 1):.2f} |"
        )
    L += [
        "",
        "## Group months counted (5+ securities) and segments, per filter",
        "",
        "| Group | Counted months all / both / end | Securities with a pair all / both / end |",
        "|---|---|---|",
    ]
    cm = {mode: counted_months(c.pairs(mode)) for mode in ("all", "both", "end")}
    nsec = {mode: ps.nsec_of(c.pairs(mode)) for mode in ("all", "both", "end")}
    for g in sorted(cm["all"]):
        L.append(
            f"| {g} | {' / '.join(str(len(cm[x].get(g, set()))) for x in cm)} | "
            f"{' / '.join(str(nsec[x].get(g, 0)) for x in nsec)} |"
        )
    L += [
        "",
        "| Filter | Segments | Groups with a segment | Scored group-months 1869-1926 | "
        "Share of 'all' |",
        "|---|---:|---:|---:|---:|",
    ]
    base = None
    for mode, segs in ((x, seg_structure(cm[x])) for x in cm):
        n = sum(len(s.months) - 1 for s in segs)
        base = base or n
        L.append(
            f"| {mode} | {len(segs)} | {len({s.series for s in segs})} | {n:,} | {n / base:.2f} |"
        )
    L.append("")
    DATA_OUT.write_text("\n".join(L) + "\n")
    print("\n".join(L))


# --- part 1: the robust index, its smoothness, and p1-stocks-1's primary on it ---

OUT = RES / "p1-stale-ownvol-1.md"
MODES = {"robust": "both", "base": "all", "end": "end"}
LABEL = {
    "robust": "robust (both ends traded)",
    "base": "base-A4z (unfiltered)",
    "end": "end-only (end month traded)",
}
LINE = 0.15  # card: part 2 runs only if the robust median segment lag-1 acf is at most this
MOVE = -0.05  # card: the acf moves down if Delta <= this and the sign test p < 0.05
SE_ONE, Y_ONE = 0.042, 42.75  # #231: SE 0.021 x sqrt(4) as one market's SE at 42.75 years
D41, SE41, D110 = 0.022, 0.016, 0.06


def levels_of(pr: ps.Pairs, key: np.ndarray | None = None) -> dict[str, ps.Levels]:
    """Group (or `key`) indices as p1-stocks-1, A4 filled without the next month's price."""
    lv, _ = ps.index_levels(pr, ps.names(pr.grp) if key is None else key, first_zero=True)
    return lv


def segs_of(lv: dict[str, ps.Levels]) -> list[i17.Seg]:
    return yb.pool_segs(lv, lo=FIRST, hi=LAST)


@dataclass
class Smooth:
    seg_acf: np.ndarray
    n_above: int
    group_acf: dict[str, float]
    pool_acf: float
    pool_vol: float
    zero_share: float


def smooth_of(pr: ps.Pairs) -> Smooth:
    segs = segs_of(levels_of(pr))
    acfs = np.array([yb.seg_stat(s).acf1 for s in segs])
    noise = np.array([1.645 / math.sqrt(len(s.months) - 2) for s in segs])
    by: dict[str, tuple[list[int], list[float]]] = {}
    zero = tot = 0
    for s in segs:
        ms, xs = by.setdefault(s.series, ([], []))
        ms += s.months[1:]
        xs += np.log1p(s.r[1:]).tolist()
        zero += int((s.r[1:] == 0).sum())
        tot += len(s.r) - 1
    gacf = {k: i17.acf(np.array(m), np.array(x), 1)[0] for k, (m, x) in by.items()}
    pool = levels_of(pr, np.full(len(pr.m), "pool"))["pool"]
    ms = sorted(pool)
    x = np.array(
        [math.log(pool[b] / pool[a]) for a, b in zip(ms, ms[1:], strict=False) if b == a + 1]
    )
    mx = np.array([b for a, b in zip(ms, ms[1:], strict=False) if b == a + 1])
    sel = (mx >= FIRST) & (mx <= LAST)
    return Smooth(
        acfs,
        int((acfs > noise).sum()),
        gacf,
        i17.acf(mx[sel], x[sel], 1)[0],
        float(x[sel].std(ddof=1) * math.sqrt(12)),
        zero / max(tot, 1),
    )


def sign_p(diffs: Sequence[float]) -> tuple[int, int, float]:
    """(negatives, non-zero, one-sided binomial p of at least that many negatives)."""
    nz = [d for d in diffs if d != 0]
    k, n = sum(1 for d in nz if d < 0), len(nz)
    p = sum(math.comb(n, j) for j in range(k, n + 1)) / 2**n if n else math.nan
    return k, n, p


# --- part 2 units (counted here only for the power line; no own-vol return) ---

MIN_SCORED2 = 48  # e4indep1.MIN_SCORED


@dataclass
class Unit:
    name: str
    section: str
    segs: list[tuple[list[int], np.ndarray]]  # (months of each return, simple returns)

    def scored(self, gap: int) -> int:
        return sum(len(r) - 12 - gap for _, r in self.segs)


def units_of(lv: dict[str, ps.Levels], gap: int = 0) -> list[Unit]:
    """Per group: maximal runs of counted months in FIRST..LAST; a run's first month is its
    base; a run counts with at least MIN_SCORED2 scored months (returns - 12 - gap)."""
    out = []
    for g in sorted(lv):
        ms = [m for m in sorted(lv[g]) if FIRST <= m <= LAST]
        runs: list[list[int]] = []
        for m in ms:
            if runs and m == runs[-1][-1] + 1:
                runs[-1].append(m)
            else:
                runs.append([m])
        segs = []
        for run in runs:
            r = np.array([lv[g][b] / lv[g][a] - 1 for a, b in zip(run, run[1:], strict=False)])
            if len(r) - 12 - gap >= MIN_SCORED2:
                segs.append((run[1:], r))
        if segs:
            out.append(Unit(g, g.split(".", 1)[0], segs))
    return out


def power_of(units: Sequence[Unit]) -> dict[str, float]:
    """The card's power line: mean pairwise correlation c of the units' monthly returns on
    common months, mean scored years, expected SE and power at +0.022 / +0.06."""
    ser = {
        u.name: dict(kv for ms, r in u.segs for kv in zip(ms, r.tolist(), strict=True))
        for u in units
    }
    cs = []
    names = list(ser)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            common = sorted(set(ser[a]) & set(ser[b]))
            if len(common) >= 36:
                xa, xb = [ser[a][m] for m in common], [ser[b][m] for m in common]
                cs.append(float(np.corrcoef(xa, xb)[0, 1]))
    m = len(units)
    c = float(np.mean(cs)) if cs else math.nan
    yb_ = float(np.mean([u.scored(0) / 12 for u in units]))
    se = SE_ONE * math.sqrt(Y_ONE / yb_) * math.sqrt((1 + (m - 1) * c) / m)
    phi = _ncdf
    return {
        "M": m,
        "c": c,
        "years": yb_,
        "se": se,
        "power_022": phi(D41 / se - 1.645),
        "power_060": phi(D110 / se - 1.645),
    }


def _ncdf(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def before(log: bool) -> None:
    c = setup()
    sm = {k: smooth_of(c.pairs(v)) for k, v in MODES.items()}
    rb, bs = sm["robust"], sm["base"]
    common = sorted(set(rb.group_acf) & set(bs.group_acf))
    diffs = [rb.group_acf[g] - bs.group_acf[g] for g in common]
    delta = float(np.median(diffs))
    k, n, p = sign_p(diffs)
    moves = delta <= MOVE and p < 0.05
    med = float(np.median(rb.seg_acf))
    line_ok = med <= LINE
    segs_r = segs_of(levels_of(c.pairs("both")))
    cnts = yb.fall_counts(segs_r)
    j = yb.choose(cnts)
    pw = power_of(units_of(levels_of(c.pairs("both"))))
    L = [
        "# p1-stale-ownvol-1: stale-price check of the P1 equity index, then own-vol",
        "",
        "Card: `cards/p1-stale-ownvol-1.md`. Written by `lib/p1staleownvol1.py`. Data: private "
        "dataset P1 (London equity sections; not named here, raw data never committed). Only "
        "derived statistics appear here. Indices as p1-stocks-1 (equal-weighted group means of "
        "monthly total returns, 5+ securities a month), A4 filled without the next month's "
        "price (A4z). Robust = only pairs whose start and end months are traded (high above "
        "low).",
        "",
        "## Part 1, before scoring: smoothness (holding levels only; no rule position)",
        "",
        "| Index | Segments | Segment lag-1 acf median (range) | Above noise line | Pooled "
        "index lag-1 acf | Pooled index vol a year | Group months with return exactly 0 |",
        "|---|---:|---|---:|---:|---:|---:|",
    ]
    for key, x in sm.items():
        L.append(
            f"| {LABEL[key]} | {len(x.seg_acf)} | {np.median(x.seg_acf):+.3f} "
            f"({x.seg_acf.min():+.2f} to {x.seg_acf.max():+.2f}) | {x.n_above} | "
            f"{x.pool_acf:+.3f} | {x.pool_vol:.1%} | {x.zero_share:.3f} |"
        )
    L += [
        "",
        "| Group | acf base-A4z | acf robust | robust - base |",
        "|---|---:|---:|---:|",
    ]
    for g, d in zip(common, diffs, strict=True):
        L.append(f"| {g} | {bs.group_acf[g]:+.3f} | {rb.group_acf[g]:+.3f} | {d:+.3f} |")
    L += [
        "",
        f"Delta (median over {len(common)} groups of robust - base acf) = **{delta:+.3f}**; "
        f"groups with lower acf {k} of {n}, one-sided sign p {p:.3f}. Card: moves down if "
        f"Delta <= {MOVE:+.2f} and p < 0.05: **{'moves down' if moves else 'does not move'}**.",
        "",
        f"Smoothness line (card): robust median segment acf {med:+.3f} against the line "
        f"{LINE:+.2f}: **{'met, part 2 runs' if line_ok else 'NOT met, part 2 stops'}**.",
        "",
        "Robust index fall counts on the ladder (card rule: the largest d with at least "
        f"{yb.MIN_LINKED} linked clusters):",
        "",
        *yb.counts_rows(cnts, j),
        "Part 2 power (card formula; part 1 index returns only, no own-vol return): "
        f"M {pw['M']:.0f} groups with a 48-month segment, mean scored years {pw['years']:.1f}, "
        f"mean pairwise return correlation c {pw['c']:+.3f}; expected SE {pw['se']:.3f}; power "
        f"at D +0.022 {pw['power_022']:.2f}, at +0.06 {pw['power_060']:.2f}.",
        "",
    ]
    text = "\n".join(L).replace("| Countries with a fall |", "| Groups with a fall |")
    OUT.write_text(text)
    print(text)
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        cc = "/".join(f"{x.falls}:{x.linked}" for x in cnts)
        note = (
            f"before scoring (card), holding levels only: robust index (both ends traded) "
            f"{len(segs_r)} segments; segment lag-1 acf median {med:+.2f} (base-A4z "
            f"{np.median(bs.seg_acf):+.2f}); group Delta {delta:+.3f} (sign p {p:.3f}); "
            f"smoothness line {LINE:+.2f} {'met' if line_ok else 'not met'}; falls:linked "
            f"clusters at 25/20/15/10/7.5/5% {cc} (research/results/p1-stale-ownvol-1.md)"
        )
        if f"| {IDEA} | before scoring" not in harness.TRIES.read_text():
            with harness.TRIES.open("a") as f:
                f.write(f"| {now} | {IDEA} | {note} | note | train | - | - | - | - | - | - |\n")


def part1(which: str, worlds: int, log: bool, d_fix: float | None = None) -> None:
    """p1-stocks-1's primary on one index; `d_fix` (post hoc, description only) scores a fixed
    rung instead of the index's own ladder choice."""
    c = setup()
    pr = c.pairs(MODES[which])
    lv = levels_of(pr)
    segs = segs_of(lv)
    cnts = yb.fall_counts(segs)
    d = cnts[yb.choose(cnts)].d if d_fix is None else d_fix
    tag = which if d_fix is None else f"{which}-d{d_fix:.2f}"
    post = "" if d_fix is None else " (post hoc, fixed rung, description only)"
    r = ps.evaluate(f"{LABEL[which]} (d = {d:.1%}){post}", segs, lv, d, worlds)
    out = RES / f"p1-stale-ownvol-1-part1-{tag}.md"
    L = [
        f"## Part 1: {LABEL[which]}, p1-stocks-1's primary at d = {d:.1%}{post} ({worlds} "
        "worlds per null)",
        "",
        *ps.SUM_HEAD,
        ps.sum_row(r),
        "",
        f"**Verdict: {r.verdict}** ({r.base.qualifiers}).",
        "",
        *yb.test_rows(r.base),
        *yb.control_rows(r.base),
        *ps.cluster_null_rows(r),
        *yb.cluster_rows(r.base),
    ]
    view = None
    if which == "robust":
        pool = levels_of(pr, np.full(len(pr.m), "pool"))["pool"]
        view = ps.series_view("pool (robust)", pool)
        if view is not None:
            L += ["Pooled robust index as one series (description):", ""]
            L += ps.series_rows([view])
    text = "\n".join(L).replace("| Countries |", "| Groups |").replace("| Country |", "| Group |")
    out.write_text(text + "\n")
    print(text)
    if log:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        rows = [ps.tries_row(now, f"tsmom12m@p1-stale-{tag}-groupbook", segs)]
        if view is not None:
            rows.append(ps.pool_row(now, view, "tsmom12m@p1-stale-robust-pool"))
        rows = [x.replace(f"| {ps.IDEA} |", f"| {IDEA} |") for x in rows]
        text = harness.TRIES.read_text()
        new = [x for x in rows if f"| {IDEA} | {x.split(' | ')[2]} |" not in text]
        with harness.TRIES.open("a") as f:
            f.writelines(new)
        print(f"rows appended: {len(new)}")


def clusters() -> None:
    """Post hoc (after review of #571): each linked cluster's gap g_c on base-A4z and the robust
    index at d 25% and 20% (no null worlds), to see where G_cl changes."""
    c = setup()
    L = [
        "# p1-stale-ownvol-1: per-cluster timing gap g_c (post hoc, after review; no null)",
        "",
        "Generated by `research/lib/p1staleownvol1.py clusters`. g_c = mean over the cluster's "
        "falls of (S rule - mean S over the rotations); G_cl = mean of g_c.",
        "",
    ]
    for which in ("base", "robust"):
        pr = c.pairs(MODES[which])
        lv = levels_of(pr)
        segs = segs_of(lv)
        for d in (0.25, 0.20):
            r = ps.evaluate(LABEL[which], segs, lv, d, 0)
            prs = [i17.pairs_of(s.r, d, d) for s in segs]
            spans = ps.spans_of(segs, prs)
            cid = ps.cluster_ids(spans)
            L += [
                f"## {LABEL[which]}, d = {d:.0%}: G_cl {r.gcl:+.3f}, {len(r.gc)} clusters",
                "",
                "| First peak | Last trough | Falls | g_c |",
                "|---|---|---:|---:|",
            ]
            for k in range(int(cid.max()) + 1):
                sp = [spans[i] for i in range(len(spans)) if cid[i] == k]
                L.append(
                    f"| {ym_str(min(x[0] for x in sp))} | {ym_str(max(x[1] for x in sp))} | "
                    f"{len(sp)} | {r.gc[k]:+.3f} |"
                )
            L.append("")
    (RES / "p1-stale-ownvol-1-clusters.md").write_text("\n".join(L))
    print("\n".join(L))


def main(argv: Sequence[str]) -> None:
    cmd = argv[0] if argv else "data"
    worlds = int(argv[argv.index("--worlds") + 1]) if "--worlds" in argv else yb.WORLDS
    if cmd == "data":
        data_step()
    elif cmd == "before":
        before("--log" in argv)
    elif cmd == "clusters":
        clusters()
    elif cmd == "part1":
        d_fix = float(argv[argv.index("--d") + 1]) if "--d" in argv else None
        part1(argv[1], worlds, "--log" in argv, d_fix)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    main(sys.argv[1:])
