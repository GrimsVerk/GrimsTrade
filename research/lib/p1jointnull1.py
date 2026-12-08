"""p1-joint-null-1: the P1 crash-insurance timing verdicts against nulls drawn jointly.

    uv run python -I research/lib/p1jointnull1.py run [--log] [--worlds N] [--workers K]

Card: research/cards/p1-joint-null-1.md. Data: private dataset P1 (never named in this public
repo), the bond pool of `p1bonds1` (PR #399) and the equity pool of `p1stocks1` (PR #415), rebuilt
by their own code, unchanged; only statistics leave the cache.

The records' null worlds draw each segment on its own, so countries (bonds) or sector groups
(stocks) move independently in a world. Two joint nulls here keep the co-movement:

- JBB: one shared stationary-bootstrap path of source calendar months per era (mean block 3);
  every segment takes its own return at the shared source month, or, when its span does not
  hold that month, at the month wrapped into its own span.
- JAR1: each segment's Gaussian AR(1) (its own mean, sd, clipped lag-1 acf, as the records) with
  innovations correlated across segments in the same calendar month (pairwise correlation of the
  standardised AR(1) residuals, made positive semi-definite).

The statistics (G, G_cl), the rule, falls, rotations and clusters are the records' code.
"""

from __future__ import annotations

import json
import math
import multiprocessing as mp
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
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
import p1stocks1 as ys  # noqa: E402

IDEA = "p1-joint-null-1"
WORLDS = 1000
SEEDS = {"ar1": 0, "bb": 1, "jar1": 20, "jbb": 21}
MIN_OVERLAP = 24
EIG_FLOOR = 1e-6
OUT = harness.RESEARCH / "results" / "p1-joint-null-1.md"
CACHE = "p1-joint-null-1/worlds.json"  # under the cache root; our own statistics only


# --- the joint draws (pure functions on month lists and return arrays) ---


def eras(months: Sequence[int]) -> list[tuple[int, int]]:
    """Maximal runs of consecutive calendar months in a set of months, as (first, last)."""
    ms = sorted(set(months))
    out: list[tuple[int, int]] = []
    for m in ms:
        if out and m == out[-1][1] + 1:
            out[-1] = (out[-1][0], m)
        else:
            out.append((m, m))
    return out


def shared_path(rng: np.random.Generator, n: int, block: float = i17.BLOCK) -> np.ndarray:
    """Stationary bootstrap (Politis-Romano) of positions 0..n-1, circular: the source position
    of every target position, one path shared by all segments."""
    out = np.empty(n, dtype=int)
    cur = -1
    for t in range(n):
        cur = int(rng.integers(n)) if t == 0 or rng.random() < 1 / block else (cur + 1) % n
        out[t] = cur
    return out


@dataclass
class Panel:
    """Each segment's return months (contiguous) and observed log returns."""

    starts: list[int]  # calendar month of each segment's first return
    xs: list[np.ndarray]
    eras: list[tuple[int, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.eras = eras(
            [s + k for s, x in zip(self.starts, self.xs, strict=True) for k in range(len(x))]
        )
        for s, x in zip(self.starts, self.xs, strict=True):
            if not any(a <= s and s + len(x) - 1 <= b for a, b in self.eras):
                raise AssertionError("a segment straddles two eras")


def jbb_paths(rng: np.random.Generator, p: Panel) -> tuple[list[np.ndarray], float]:
    """One JBB world: per segment its log-return path; and the share of segment-months whose
    source month lies in the segment's own span (drawn jointly)."""
    src = {a: a + shared_path(rng, b - a + 1) for a, b in p.eras}
    out, joint, tot = [], 0, 0
    for s, x in zip(p.starts, p.xs, strict=True):
        a = next(a for a, b in p.eras if a <= s <= b)
        tau = src[a][s - a : s - a + len(x)]
        k = tau - s
        inside = (k >= 0) & (k < len(x))
        joint += int(inside.sum())
        tot += len(x)
        out.append(x[np.mod(k, len(x))])
    return out, joint / tot if tot else math.nan


def residual_corr(p: Panel, m: np.ndarray, sd: np.ndarray, phi: np.ndarray) -> np.ndarray:
    """Pairwise correlation of the standardised AR(1) residuals over overlapping months (0 when
    fewer than MIN_OVERLAP), eigenvalues floored and rescaled to a unit diagonal."""
    res: list[dict[int, float]] = []
    for j, (s, x) in enumerate(zip(p.starts, p.xs, strict=True)):
        z = (x - m[j]) / sd[j]
        e = (z[1:] - phi[j] * z[:-1]) / math.sqrt(1 - phi[j] ** 2)
        res.append({s + 1 + k: float(v) for k, v in enumerate(e)})
    n = len(res)
    r = np.eye(n)
    for i in range(n):
        for j in range(i + 1, n):
            common = sorted(res[i].keys() & res[j].keys())
            if len(common) < MIN_OVERLAP:
                continue
            a = np.array([res[i][t] for t in common])
            b = np.array([res[j][t] for t in common])
            if a.std() > 0 and b.std() > 0:
                r[i, j] = r[j, i] = float(np.corrcoef(a, b)[0, 1])
    return psd(r)


def psd(r: np.ndarray, floor: float = EIG_FLOOR) -> np.ndarray:
    w, v = np.linalg.eigh(r)
    a = (v * np.maximum(w, floor)) @ v.T
    d = np.sqrt(np.diag(a))
    return np.asarray(a / np.outer(d, d))


@dataclass
class JointAR:
    panel: Panel
    m: np.ndarray
    sd: np.ndarray
    phi: np.ndarray
    chol: np.ndarray
    first: int
    span: int

    @classmethod
    def fit(cls, p: Panel, m: np.ndarray, sd: np.ndarray, phi: np.ndarray) -> JointAR:
        r = residual_corr(p, m, sd, phi)
        chol = np.linalg.cholesky(r + 1e-12 * np.eye(len(r)))
        first = min(p.starts)
        last = max(s + len(x) - 1 for s, x in zip(p.starts, p.xs, strict=True))
        return cls(p, m, sd, phi, chol, first, last - first + 1)

    def paths(self, rng: np.random.Generator) -> list[np.ndarray]:
        e_all = rng.standard_normal((self.span, len(self.m))) @ self.chol.T
        out = []
        for j, (s, x) in enumerate(zip(self.panel.starts, self.panel.xs, strict=True)):
            e = e_all[s - self.first : s - self.first + len(x), j]
            ph, c = self.phi[j], math.sqrt(1 - self.phi[j] ** 2)
            z = np.empty(len(x))
            z[0] = e[0]
            for t in range(1, len(x)):
                z[t] = ph * z[t - 1] + c * e[t]
            out.append(self.m[j] + self.sd[j] * z)
        return out


# --- worlds ---


@dataclass
class World:
    g: float
    gcl: float
    falls: int
    clusters: int
    top: float  # share of falls in the largest linked cluster
    joint: float = math.nan


def world_stats(
    raws: Sequence[ib.Raw],
    paths: Sequence[np.ndarray],
    rng: np.random.Generator,
    d: float,
    lag: int,
) -> World:
    """`p1stocks1.world_gaps` (same generator use), plus the world's fall and cluster counts."""
    segs, prs = [], []
    for raw, x in zip(raws, paths, strict=True):
        r_all = np.concatenate([[np.nan], np.expm1(x)])
        s = i17.build_seg(raw.series, raw.months, r_all, lag)
        if s is None:
            continue
        segs.append(s)
        prs.append(i17.pairs_of(s.r, d, d))
    if not segs or not any(prs):
        return World(math.nan, math.nan, 0, 0, math.nan)
    t = i17.timing(segs, prs, i17.offsets(segs, yb.WORLD_ROT, rng))
    spans = ys.spans_of(segs, prs)
    cid = ys.cluster_ids(spans)
    sizes = np.bincount(cid)
    return World(
        t.gap, ys.cluster_gap(t, spans)[0], len(spans), len(sizes), float(sizes.max() / len(spans))
    )


@dataclass
class Run:
    key: str
    label: str
    segs: list[i17.Seg]
    d: float
    lag: int
    deciding: bool


def draw(run: Run, kind: str, worlds: int) -> list[World]:
    raws, m, sd, phi, pools = yb.raws_of(run.segs)
    phi = np.clip(np.nan_to_num(phi), -0.9, 0.9)
    rng = np.random.default_rng(SEEDS[kind])
    panel = Panel([r.months[1] for r in raws], [np.asarray(x) for x in pools])
    jar = JointAR.fit(panel, m, sd, phi) if kind == "jar1" else None
    out = []
    for _ in range(worlds):
        share = math.nan
        if kind == "bb":
            paths = [i17.bb_path(rng, raw.per[1:], pools) for raw in raws]
        elif kind == "ar1":
            paths = [i17.ar1_path(rng, raw.per[1:], m, sd, phi) for raw in raws]
        elif kind == "jbb":
            paths, share = jbb_paths(rng, panel)
        else:
            assert jar is not None
            paths = jar.paths(rng)
        w = world_stats(raws, paths, rng, run.d, run.lag)
        w.joint = share
        out.append(w)
    return out


# --- observed ---


@dataclass
class Obs:
    g: float
    gcl: float
    gc: list[float]
    falls: int
    clusters: int
    top: float
    p_boot_cl: float
    insurance: str  # clusters with I > 0, of all


def observed(run: Run) -> Obs:
    ev = ib.evaluate(run.label, run.segs, run.d, run.d)
    prs = [i17.pairs_of(s.r, run.d, run.d) for s in run.segs]
    spans = ys.spans_of(run.segs, prs)
    gcl, gc = ys.cluster_gap(ev.t, spans)
    sizes = np.bincount(ys.cluster_ids(spans))
    cv = [i1.cmean(c, lambda e: e.ins) for c in i1.link(ev.eps)]
    return Obs(
        ev.t.gap,
        gcl,
        gc.tolist(),
        len(spans),
        len(sizes),
        float(sizes.max() / len(spans)),
        i1.boot(gc.tolist())[1],
        f"{sum(1 for v in cv if v > 0)} of {len(cv)}",
    )


# --- verdicts (card) ---


def p_of(ws: Sequence[World], obs: float, attr: str) -> float:
    v = np.array([getattr(w, attr) for w in ws], dtype=float)
    v = v[np.isfinite(v)]
    return float((v >= obs - 1e-12).mean()) if len(v) else math.nan


ORDER = ("Holds only as lower exposure", "In between", "Holds, timing beyond autocorrelation")


def bond_joint_verdict(p_j: float) -> str:
    return ORDER[2] if p_j < 0.05 else ORDER[1] if p_j < 0.10 else ORDER[0]


def weaker(a: str, b: str) -> str:
    return a if ORDER.index(a) <= ORDER.index(b) else b


def bond_wording(p_j: float, p_jcl: float, p_boot_cl: float) -> str:
    if p_j < 0.05 and p_jcl < 0.05 and p_boot_cl < 0.05:
        return "A"
    if p_j < 0.10 and p_jcl < 0.10:
        return "B"
    return "C"


def stock_verdict(p_j: float, p_jcl: float, p_boot_cl: float) -> str:
    """The p1-stocks-1 card's rule with the joint nulls (insurance passes, S_rule > S_fix: as
    recorded, unchanged by any null)."""
    if p_j < 0.05 and p_jcl < 0.05 and p_boot_cl < 0.05:
        return ORDER[2]
    if p_j < 0.10 and p_jcl < 0.10:
        return ORDER[1]
    return ORDER[0]


# --- the runs ---


def bond_runs() -> list[Run]:
    quotes, levels, _, segs, cnts, j = yb.setup()
    d = cnts[j].d
    yb.attach_raw(segs, levels, 0)
    lv, _ = yb.country_levels(quotes, "none", yb.MIN_PAIRS)
    sp = yb.pool_segs(lv)
    dp = yb.LADDER[yb.choose(yb.fall_counts(sp))]
    yb.attach_raw(sp, lv, 0)
    sl = yb.pool_segs(levels, lag=1)
    yb.attach_raw(sl, levels, 1)
    return [
        Run("bonds-primary", "Bonds primary", segs, d, 0, True),
        Run("bonds-price-only", f"Bonds check 2: price only (d {dp:.0%})", sp, dp, 0, False),
        Run("bonds-lag1", "Bonds check 7: signal one month older", sl, d, 1, False),
    ]


def stock_runs() -> list[Run]:
    c = ys.setup()
    d = c.cnts[c.j].d
    yb.attach_raw(c.segs, c.levels, 0)
    sl = yb.pool_segs(c.levels, lag=1, lo=ys.FIRST, hi=ys.LAST)
    yb.attach_raw(sl, c.levels, 1)
    return [
        Run("stocks-primary", "Stocks primary", c.segs, d, 0, True),
        Run("stocks-d0.20", "Stocks check 6a: d = 20%", c.segs, 0.20, 0, False),
        Run("stocks-lag1", "Stocks check 7: signal one month older", sl, d, 1, False),
    ]


_RUNS: dict[str, Run] = {}


def _job(arg: tuple[str, str, int]) -> tuple[str, str, list[dict[str, float]]]:
    key, kind, worlds = arg
    ws = draw(_RUNS[key], kind, worlds)
    return key, kind, [w.__dict__ for w in ws]


def compute(worlds: int, workers: int) -> dict[str, dict[str, object]]:
    _RUNS.clear()
    for r in bond_runs() + stock_runs():
        _RUNS[r.key] = r
    jobs = [
        (k, kind, worlds)
        for k, r in _RUNS.items()
        for kind in (("ar1", "bb", "jar1", "jbb") if r.deciding else ("jar1", "jbb"))
    ]
    out: dict[str, dict[str, object]] = {
        k: {"label": r.label, "d": r.d, "deciding": r.deciding, "obs": observed(r).__dict__}
        for k, r in _RUNS.items()
    }
    with mp.get_context("fork").Pool(workers) as pool:
        for key, kind, ws in pool.imap_unordered(_job, jobs):
            out[key][kind] = ws
            print(key, kind, "done", flush=True)
    return out


# --- report ---


def q(v: np.ndarray) -> str:
    v = v[np.isfinite(v)]
    if not len(v):
        return "-"
    lo, mid, hi = np.quantile(v, [0.05, 0.5, 0.95])
    return f"{mid:+.3f} ({lo:+.3f} to {hi:+.3f})"


LAB = {
    "ar1": "AR1, per segment (record)",
    "bb": "BB, per segment (record)",
    "jar1": "JAR1, joint",
    "jbb": "JBB, joint",
}


def worlds_of(res: dict[str, object], kind: str) -> list[World]:
    return [World(**w) for w in res[kind]]  # type: ignore[arg-type,union-attr]


def pj(res: dict[str, object], obs: Obs, attr: str) -> float:
    return max(p_of(worlds_of(res, k), getattr(obs, attr), attr) for k in ("jar1", "jbb"))


def report(data: dict[str, dict[str, object]]) -> list[str]:
    out = [
        "# p1-joint-null-1: the P1 insurance timing verdicts against joint nulls",
        "",
        "Card: `cards/p1-joint-null-1.md`. Written by `lib/p1jointnull1.py`. Data: private dataset "
        "P1 (bond pool of p1-bonds-1, equity pool of p1-stocks-1; raw data never committed). G = "
        "fall-weighted timing gap, G_cl = cluster-weighted gap; p = share of worlds with the "
        "statistic at least the observed; p_J = larger of JAR1 and JBB.",
        "",
        "## Summary",
        "",
        "| Run | d | Falls / clusters (largest share) | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl "
        "(JAR1 / JBB) | Record's nulls p G / p G_cl (AR1 / BB) | p_boot_cl |",
        "|---|---:|---|---:|---|---:|---|---|---:|",
    ]
    for res in data.values():
        o = Obs(**res["obs"])  # type: ignore[arg-type]
        pg = {kd: p_of(worlds_of(res, kd), o.g, "g") for kd in LAB if kd in res}
        pc = {kd: p_of(worlds_of(res, kd), o.gcl, "gcl") for kd in LAB if kd in res}
        rec = (
            f"{pg['ar1']:.3f} / {pg['bb']:.3f} ; {pc['ar1']:.3f} / {pc['bb']:.3f}"
            if "ar1" in res
            else "see record"
        )
        out.append(
            f"| {res['label']} | {float(res['d']):.0%} | {o.falls} / {o.clusters} ({o.top:.2f}) | "  # type: ignore[arg-type]
            f"{o.g:+.3f} | **{max(pg['jar1'], pg['jbb']):.3f}** ({pg['jar1']:.3f} / "
            f"{pg['jbb']:.3f}) | {o.gcl:+.3f} | **{max(pc['jar1'], pc['jbb']):.3f}** "
            f"({pc['jar1']:.3f} / {pc['jbb']:.3f}) | {rec} | {o.p_boot_cl:.3f} |"
        )
    out += ["", "## Null distributions and clustering in the worlds", ""]
    for res in data.values():
        o = Obs(**res["obs"])  # type: ignore[arg-type]
        out += [
            f"### {res['label']}",
            "",
            f"Observed: G {o.g:+.3f}, G_cl {o.gcl:+.3f}, {o.falls} falls in {o.clusters} linked "
            f"clusters ({o.falls / o.clusters:.2f} a cluster), largest cluster {o.top:.0%} of the "
            f"falls; clusters with I > 0: {o.insurance}.",
            "",
            "| Null | Median G (5-95%) | p G | Median G_cl (5-95%) | p G_cl | Median falls / "
            "clusters | Median falls a cluster | Median largest-cluster share | Joint share of "
            "segment-months |",
            "|---|---|---:|---|---:|---|---:|---:|---:|",
        ]
        for kd in LAB:
            if kd not in res:
                continue
            ws = worlds_of(res, kd)
            g = np.array([w.g for w in ws])
            gcl = np.array([w.gcl for w in ws])
            f = np.array([w.falls for w in ws], dtype=float)
            c = np.array([w.clusters for w in ws], dtype=float)
            ok = c > 0
            top = np.array([w.top for w in ws])
            js = np.array([w.joint for w in ws])
            out.append(
                f"| {LAB[kd]} | {q(g)} | {p_of(ws, o.g, 'g'):.3f} | {q(gcl)} | "
                f"{p_of(ws, o.gcl, 'gcl'):.3f} | {np.median(f):.0f} / {np.median(c):.0f} | "
                f"{np.median(f[ok] / c[ok]):.2f} | {np.nanmedian(top):.2f} | "
                f"{np.nanmean(js):.2f} |"
                if np.isfinite(js).any()
                else f"| {LAB[kd]} | {q(g)} | {p_of(ws, o.g, 'g'):.3f} | {q(gcl)} | "
                f"{p_of(ws, o.gcl, 'gcl'):.3f} | {np.median(f):.0f} / {np.median(c):.0f} | "
                f"{np.median(f[ok] / c[ok]):.2f} | {np.nanmedian(top):.2f} | - |"
            )
        out.append("")
    return out


def valid(res: dict[str, object]) -> bool:
    """Card's validity check: JBB's median falls a cluster above BB's."""

    def fpc(kd: str) -> float:
        ws = worlds_of(res, kd)
        return float(np.median([w.falls / w.clusters for w in ws if w.clusters]))

    return fpc("jbb") > fpc("bb")


def verdict_lines(data: dict[str, dict[str, object]]) -> list[str]:
    b, s = data["bonds-primary"], data["stocks-primary"]
    ob, os_ = Obs(**b["obs"]), Obs(**s["obs"])  # type: ignore[arg-type]
    bj, bjc = pj(b, ob, "g"), pj(b, ob, "gcl")
    sj, sjc = pj(s, os_, "g"), pj(s, os_, "gcl")
    s6 = data["stocks-d0.20"]
    o6 = Obs(**s6["obs"])  # type: ignore[arg-type]
    bv = weaker(ORDER[2], bond_joint_verdict(bj))
    sv = weaker(ORDER[0], stock_verdict(sj, sjc, os_.p_boot_cl))
    return [
        "## Verdicts (card rules, kill-only)",
        "",
        f"- Validity (JBB median falls a cluster above BB's): bonds {valid(b)}, stocks {valid(s)}.",
        f"- Bonds: p_J G {bj:.3f}, p_J G_cl {bjc:.3f}, p_boot_cl {ob.p_boot_cl:.3f}. Card rule "
        f"(G only): {bond_joint_verdict(bj)}; final (weaker of record and joint): **{bv}**. "
        f"Wording outcome **({bond_wording(bj, bjc, ob.p_boot_cl)})**.",
        f"- Stocks: p_J G {sj:.3f}, p_J G_cl {sjc:.3f}, p_boot_cl {os_.p_boot_cl:.3f}. Card rule: "
        f"{stock_verdict(sj, sjc, os_.p_boot_cl)}; final: **{sv}**. Per-fall clause "
        f"{'stays' if sj < 0.05 else 'goes'}; check 6a joint p G {pj(s6, o6, 'g'):.3f} / G_cl "
        f"{pj(s6, o6, 'gcl'):.3f}.",
        "",
    ]


def note_rows(data: dict[str, dict[str, object]], now: str) -> list[str]:
    rows = []
    for key, pool, rec in (
        ("bonds-primary", "p1-bonds-1 (bonds, d 20%)", "Holds, timing beyond autocorrelation"),
        ("stocks-primary", "p1-stocks-1 (stocks, d 25%)", "Holds only as lower exposure"),
    ):
        res = data[key]
        o = Obs(**res["obs"])  # type: ignore[arg-type]
        a, c = pj(res, o, "g"), pj(res, o, "gcl")
        jv = bond_joint_verdict(a) if key.startswith("bonds") else stock_verdict(a, c, o.p_boot_cl)
        rows.append(
            f"| {now} | {IDEA} | joint-resampling null (card, kill-only, re-scoring, not a try) of "
            f"{pool}: G {o.g:+.3f} p_J {a:.3f}, G_cl {o.gcl:+.3f} p_J_cl {c:.3f} (larger of JAR1 "
            f"and JBB, {len(res['jbb'])} worlds each); final verdict {weaker(rec, jv)} "  # type: ignore[arg-type]
            f"(record: {rec}); research/p1-joint-null-1.md"
            " | note | train | - | - | - | - | - | - |\n"
        )
    return rows


def main(argv: Sequence[str]) -> None:
    worlds = int(argv[argv.index("--worlds") + 1]) if "--worlds" in argv else WORLDS
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else 2
    if not argv or argv[0] not in ("run", "report"):
        print(__doc__)
        return
    path = i17.cache_root() / CACHE
    if argv[0] == "run":
        data = compute(worlds, workers)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data))
    data = json.loads(path.read_text())
    order = [
        "bonds-primary",
        "bonds-price-only",
        "bonds-lag1",
        "stocks-primary",
        "stocks-d0.20",
        "stocks-lag1",
    ]
    data = {k: data[k] for k in order}
    text = report(data) + verdict_lines(data)
    OUT.write_text("\n".join(text) + "\n")
    print("\n".join(text))
    if "--log" in argv:
        now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
        body = harness.TRIES.read_text()
        new = [r for r in note_rows(data, now) if r.split(" | ")[2][:90] not in body]
        with harness.TRIES.open("a") as f:
            f.writelines(new)
        print("rows logged:", len(new))


if __name__ == "__main__":
    main(sys.argv[1:])
