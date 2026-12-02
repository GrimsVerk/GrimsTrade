"""reentry-lean-1: the `tsmom12` sleeve's return per risk in the half year after a re-entry
against its other invested time, on data ownvol-invested-1 did not use (P4 pre-1927 stocks,
pooled-2's bonds and currencies; COM8 and N5 shown). Card: research/cards/reentry-lean-1.md.

    GRIMSTRADE_DATA=<cache root> uv run --with xlrd python -I research/lib/reentrylean1.py run

Test A only (descriptive). Test B is run only if A replicates (card); it is not coded here.
Writes research/results/reentry-lean-1.{md,json}; `rows <stamp>` also prints tries.md rows.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

RESEARCH = Path(__file__).resolve().parents[1]
IDEA = "reentry-lean-1"
FLAT_WEEKS = 4  # daily steps: a re-entry follows >= 4 flat weeks (ownvol-invested-1)
PHASE_DAYS = 182
FLAT_MONTHS = 1  # monthly steps: >= 1 flat month
PHASE_MONTHS = 6
MIN_REENTRIES = 2
BINS = (-0.25, -0.5, -1.0)  # drawdown / invested sd: >= -0.25, -0.25..-0.5, -0.5..-1, < -1
NB = len(BINS) + 1
BLOCK, DRAWS, SEED = 12, 2000, 0
Z_PASS = 1.645
CONTRA = 0.17  # half of the origin's pooled-41 gap (0.82 - 0.48)
JUDGED = ("P4", "B21")
POOLS = {"J25": JUDGED, "P4": ("P4",), "B21": ("B21",), "COM8": ("COM8",), "N5": ("N5",)}


@dataclass
class Series:
    """Scored steps of one series: o step ordinals, x sleeve net return, held, window (in a
    re-entry phase window), dd drawdown at the step's start, bh the asset's own return."""

    name: str
    group: str
    ann: float
    o: np.ndarray
    x: np.ndarray
    held: np.ndarray
    window: np.ndarray
    dd: np.ndarray
    bh: np.ndarray
    reentries: int


# --------------------------------------------------------------------------- phases


def daily_window(o: np.ndarray, held: np.ndarray) -> tuple[np.ndarray, int]:
    """Re-entry phase mask on daily steps (ordinals o, all scored; ordinal 1 is a Monday).
    A week is invested if held on any of its steps; flat weeks count from the first whole week;
    a re-entry is an invested week after >= FLAT_WEEKS flat weeks; the phase is PHASE_DAYS
    from its Monday. Returns (mask, number of re-entries)."""
    o = o.astype(np.int64)
    wk = (o - 1) // 7
    w0 = int(wk[0])
    nw = int(wk[-1]) - w0 + 1
    inv = np.zeros(nw, dtype=bool)
    inv[(wk - w0)[held]] = True
    first = 0 if (int(o[0]) - 1) % 7 == 0 else 1
    mask = np.zeros(len(o), dtype=bool)
    flat, n = 0, 0
    for w in range(first, nw):
        if inv[w]:
            if flat >= FLAT_WEEKS:
                mon = (w0 + w) * 7 + 1
                mask |= (o >= mon) & (o < mon + PHASE_DAYS)
                n += 1
            flat = 0
        else:
            flat += 1
    return mask, n


def monthly_window(held: np.ndarray) -> tuple[np.ndarray, int]:
    """Re-entry phase mask on monthly steps: an invested month after >= FLAT_MONTHS flat
    months (counted from the first scored month) opens PHASE_MONTHS months."""
    mask = np.zeros(len(held), dtype=bool)
    flat, n = 0, 0
    for t in range(len(held)):
        if held[t]:
            if flat >= FLAT_MONTHS:
                mask[t : t + PHASE_MONTHS] = True
                n += 1
            flat = 0
        else:
            flat += 1
    return mask, n


def drawdown(level_before: np.ndarray) -> np.ndarray:
    """Level at each step's start over its running maximum (from the scored start), minus 1."""
    out: np.ndarray = level_before / np.maximum.accumulate(level_before) - 1.0
    return out


# --------------------------------------------------------------------------- data


def from_monthly(
    name: str, group: str, months: Sequence[date], r: np.ndarray, gap: int, cost: float
) -> Series:
    import pooled2_core as qc

    pos, start = qc.decide_monthly(r, gap)
    p = pos["tsmom12"]
    net = p * r - cost * np.abs(np.diff(p, prepend=0.0))
    held = p[start:] > 0
    win, n = monthly_window(held)
    lv = qc.levels(r)[start : len(r)]
    o = np.array([m.toordinal() for m in months[start:]], dtype=np.int64)
    return Series(name, group, 12.0, o, net[start:], held, win, drawdown(lv), r[start:], n)


def from_daily(
    name: str, group: str, d: np.ndarray, px: np.ndarray, av: np.ndarray, cost: float
) -> Series:
    import pooled1_core as pc
    import pooled2_core as qc

    dec = qc.decide_weekly(d, px, av)
    start = dec.first_ok + 1 + pc.LAG
    n = len(px)
    pos = pc.held(n, dec.at["tsmom12"])
    x = pc.returns(px, pos, cost)
    o = d[start:].astype(np.int64)
    held = pos[start:] > 0
    win, k = daily_window(o, held)
    bh = px[start:] / px[start - 1 : -1] - 1.0
    return Series(name, group, 252.0, o, x[start:], held, win, drawdown(px[start - 1 : -1]), bh, k)


def concat(parts: list[Series]) -> Series:
    a = parts[0]
    cat = {f: np.concatenate([getattr(p, f) for p in parts]) for f in ("o", "x", "held",
           "window", "dd", "bh")}  # fmt: skip
    return Series(a.name, a.group, a.ann, cat["o"], cat["x"], cat["held"], cat["window"],
                  cat["dd"], cat["bh"], sum(p.reentries for p in parts))  # fmt: skip


def load_indep(specs: Sequence[Any], group: str) -> list[Series]:
    import e4indep1 as ei
    import long_bond

    root = long_bond.cache_root()
    by: dict[str, list[Series]] = {}
    for s in specs:
        for seg in ei.load_segs(root, s):
            if ei.scored(seg) < ei.MIN_SCORED:
                continue
            by.setdefault(s.market, []).append(
                from_monthly(s.market, group, seg.months, np.array(seg.r), seg.gap, ei.COST)
            )
    return [concat(v) for v in by.values()]


def load_pooled2() -> list[Series]:
    import pooled2 as p2

    out = []
    for s in p2.load_nonequity():
        cost = p2.COST[s.cls]
        group = "B21" if s.group in p2.JUDGED else s.group
        if s.freq == "w":
            assert s.d is not None and s.px_ret is not None and s.av is not None
            assert int(s.d[-1]) <= p2.LAST.toordinal()
            out.append(from_daily(s.name, group, s.d, s.px_ret, s.av, cost))
        else:
            assert s.months is not None and s.r_ret is not None
            out.append(from_monthly(s.name, group, s.months, s.r_ret, s.gap, cost))
    return out


# --------------------------------------------------------------------------- statistics


def month_of(o: np.ndarray) -> np.ndarray:
    ds = [date.fromordinal(int(v)) for v in o]
    return np.array([d.year * 12 + d.month - 1 for d in ds], dtype=np.int64)


# columns of the per-month aggregate
NCOL = 6 + 4 * NB + 6


def aggregate(s: Series, m0: int, T: int) -> np.ndarray:
    """Per calendar month (m0 .. m0+T-1) sums: sleeve phase (n, s1, s2), sleeve other (n, s1,
    s2), per depth bin phase (n, s1) and other (n, s1), buy-and-hold window (n, s1, s2) and
    outside (n, s1, s2)."""
    mi = month_of(s.o) - m0
    A = np.zeros((T, NCOL))
    inv = s.held
    sd = float(s.x[inv].std(ddof=1) * math.sqrt(s.ann)) if inv.sum() > 2 else math.nan
    z = s.dd / sd if sd > 0 else np.zeros(len(s.dd))
    b = np.zeros(len(z), dtype=np.int64)
    for edge in BINS:
        b += z < edge
    ph, ot = inv & s.window, inv & ~s.window

    def put(col: int, m: np.ndarray, v: np.ndarray, sq: bool = True) -> None:
        np.add.at(A[:, col], mi[m], 1.0)
        np.add.at(A[:, col + 1], mi[m], v[m])
        if sq:
            np.add.at(A[:, col + 2], mi[m], v[m] ** 2)

    put(0, ph, s.x)
    put(3, ot, s.x)
    for k in range(NB):
        put(6 + 2 * k, ph & (b == k), s.x, sq=False)
        put(6 + 2 * NB + 2 * k, ot & (b == k), s.x, sq=False)
    c = 6 + 4 * NB
    put(c, s.window, s.bh)
    put(c + 3, ~s.window, s.bh)
    return A


def _sr(n: np.ndarray, s1: np.ndarray, s2: np.ndarray, ann: float) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = s1 / n
        var = (s2 - s1 * s1 / n) / (n - 1)
        out: np.ndarray = np.where((n >= 2) & (var > 0), mu / np.sqrt(var) * math.sqrt(ann),
                                   np.nan)  # fmt: skip
    return out


def stats(S: np.ndarray, ann: float) -> dict[str, np.ndarray]:
    """From summed aggregates S[..., NCOL]: a (Sharpe gap), g_raw, g_dep, bh gap, parts."""
    n_p, s1_p, s2_p = S[..., 0], S[..., 1], S[..., 2]
    n_o, s1_o, s2_o = S[..., 3], S[..., 4], S[..., 5]
    sr_p, sr_o = _sr(n_p, s1_p, s2_p, ann), _sr(n_o, s1_o, s2_o, ann)
    n_i, s1_i, s2_i = n_p + n_o, s1_p + s1_o, s2_p + s2_o
    with np.errstate(invalid="ignore", divide="ignore"):
        sd_i = np.sqrt((s2_i - s1_i * s1_i / n_i) / (n_i - 1))
        g_raw = (s1_p / n_p - s1_o / n_o) / sd_i * math.sqrt(ann)
        num = np.zeros(n_p.shape)
        wsum = np.zeros(n_p.shape)
        for k in range(NB):
            pn, ps = S[..., 6 + 2 * k], S[..., 7 + 2 * k]
            on, os_ = S[..., 6 + 2 * NB + 2 * k], S[..., 7 + 2 * NB + 2 * k]
            ok = (pn >= 1) & (on >= 1)
            diff = np.where(ok, ps / np.where(ok, pn, 1) - os_ / np.where(ok, on, 1), 0.0)
            num += np.where(ok, pn * diff, 0.0)
            wsum += np.where(ok, pn, 0.0)
        g_dep = np.where(wsum > 0, num / wsum, np.nan) / sd_i * math.sqrt(ann)
    c = 6 + 4 * NB
    bh_w = _sr(S[..., c], S[..., c + 1], S[..., c + 2], ann)
    bh_o = _sr(S[..., c + 3], S[..., c + 4], S[..., c + 5], ann)
    return {
        "a": sr_p - sr_o,
        "sr_phase": sr_p,
        "sr_other": sr_o,
        "g_raw": g_raw,
        "g_dep": g_dep,
        "bh_gap": bh_w - bh_o,
        "bh_window": bh_w,
        "bh_outside": bh_o,
        "share_phase": n_p / n_i,
    }


def draws_counts(T: int, draws: int, block: int, seed: int) -> np.ndarray:
    """Month multiplicities of `draws` circular block-bootstrap draws over T months."""
    rng = np.random.default_rng(seed)
    nb = -(-T // block)
    out = np.zeros((draws, T))
    for i in range(draws):
        st = rng.integers(0, T, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % T).ravel()[:T]
        out[i] = np.bincount(idx, minlength=T)
    return out


KEYS = ("a", "g_raw", "g_dep", "bh_gap")


def run_stats(
    series: Sequence[Series], draws: int = DRAWS, block: int = BLOCK, seed: int = SEED
) -> dict[str, Any]:
    m0 = min(int(month_of(s.o[:1])[0]) for s in series)
    m1 = max(int(month_of(s.o[-1:])[0]) for s in series)
    T = m1 - m0 + 1
    C = draws_counts(T, draws, block, seed)
    per: dict[str, dict[str, Any]] = {}
    boot: dict[str, dict[str, np.ndarray]] = {}
    for s in series:
        A = aggregate(s, m0, T)
        pt = stats(A.sum(axis=0), s.ann)
        bt = stats(C @ A, s.ann)
        row: dict[str, Any] = {k: float(v) for k, v in pt.items()}
        row.update(group=s.group, reentries=s.reentries, ann=s.ann,
                   first=date.fromordinal(int(s.o[0])).isoformat(),
                   last=date.fromordinal(int(s.o[-1])).isoformat(),
                   counted=s.reentries >= MIN_REENTRIES)  # fmt: skip
        per[s.name] = row
        boot[s.name] = bt
    pools: dict[str, dict[str, Any]] = {}
    for pn, groups in POOLS.items():
        names = [nm for nm, r in per.items() if r["group"] in groups and r["counted"]]
        if not names:
            continue
        res: dict[str, Any] = {"n": len(names)}
        for k in KEYS:
            pts = np.array([per[nm][k] for nm in names])
            D = float(np.nanmean(pts))
            bd = np.nanmean(np.stack([boot[nm][k] for nm in names]), axis=0)
            se = float(np.nanstd(bd, ddof=1))
            res[k] = {
                "D": D,
                "se": se,
                "z": D / se if se > 0 else math.nan,
                "se_cluster": float(np.nanstd(pts, ddof=1) / math.sqrt(np.isfinite(pts).sum())),
                "n_pos": int((pts > 0).sum()),
                "n_fin": int(np.isfinite(pts).sum()),
            }
        res["sr_phase"] = float(np.nanmean([per[nm]["sr_phase"] for nm in names]))
        res["sr_other"] = float(np.nanmean([per[nm]["sr_other"] for nm in names]))
        pools[pn] = res
    return {"per": per, "pools": pools, "months": T}


def verdict(pools: dict[str, Any]) -> dict[str, str]:
    j, p4, b21 = pools["J25"]["a"], pools["P4"]["a"], pools["B21"]["a"]
    if j["z"] >= Z_PASS and p4["D"] > 0 and b21["D"] > 0:
        a = "replicates"
    elif j["D"] + Z_PASS * j["se"] < CONTRA:
        a = "contradicted"
    else:
        a = "not shown, not contradicted"
    gr, gd = pools["J25"]["g_raw"], pools["J25"]["g_dep"]
    if a != "replicates":
        conf = "not applicable (A does not replicate)"
    elif gd["z"] >= Z_PASS and gd["D"] >= gr["D"] / 2:
        conf = "beyond depth"
    elif gd["D"] < gr["D"] / 2 or gd["z"] < 1.0:
        conf = "not separated from a rebound-after-depth effect"
    else:
        conf = "in between (g_dep >= g_raw / 2, 1.0 <= z < 1.645)"
    return {"A": a, "confound": conf, "B": "run" if a == "replicates" else "not run (card)"}


# --------------------------------------------------------------------------- report


def write(res: dict[str, Any]) -> str:
    per, pools, v = res["per"], res["pools"], res["verdict"]
    L = [
        "# reentry-lean-1 results (generated by `research/lib/reentrylean1.py run`; do not edit)",
        "",
        "a = Sharpe of the `tsmom12` sleeve on invested steps in the re-entry phase minus on its",
        "other invested steps (annualised). g_raw / g_dep = (phase mean - other mean) / invested",
        "sd, annualised; g_dep within drawdown-depth bins, weighted by phase steps. bh = the",
        "asset's own Sharpe in the phase windows minus outside them (all steps). D = equal-weight",
        "mean over counted series (>= 2 re-entries). SE: joint circular 12-month block bootstrap",
        f"over one monthly calendar ({DRAWS:,} draws, seed {SEED}); cl = market-cluster SE.",
        "",
        f"**Verdict A: {v['A']}.** Confound reading: {v['confound']}. Test B: {v['B']}.",
        "",
        "## Pools",
        "",
        "| Pool | N | Sharpe phase / other | a: D (SE, cl, z) | a > 0 | g_raw: D (SE, z) | "
        "g_dep: D (SE, z) | bh gap: D (SE, z) |",
        "|---|---:|---|---|---:|---|---|---|",
    ]

    def c3(p: dict[str, Any]) -> str:
        return f"{p['D']:+.3f} ({p['se']:.3f}, z {p['z']:+.2f})"

    for pn, p in pools.items():
        a = p["a"]
        L.append(
            f"| {pn} | {p['n']} | {p['sr_phase']:.2f} / {p['sr_other']:.2f} | {a['D']:+.3f} "
            f"({a['se']:.3f}, {a['se_cluster']:.3f}, z {a['z']:+.2f}) | {a['n_pos']}/{a['n_fin']} "
            f"| {c3(p['g_raw'])} | {c3(p['g_dep'])} | {c3(p['bh_gap'])} |"
        )
    L += [
        "",
        "## Series",
        "",
        "| Series | Group | Span | Re-entries | Phase share of invested | Sharpe phase | "
        "Sharpe other | a | g_raw | g_dep | bh gap |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for nm, r in per.items():
        L.append(
            f"| {nm}{'' if r['counted'] else ' (not counted)'} | {r['group']} | "
            f"{r['first'][:7]}..{r['last'][:7]} | {r['reentries']} | {r['share_phase']:.2f} | "
            f"{r['sr_phase']:+.2f} | {r['sr_other']:+.2f} | {r['a']:+.2f} | {r['g_raw']:+.2f} | "
            f"{r['g_dep']:+.2f} | {r['bh_gap']:+.2f} |"
        )
    text = "\n".join(L) + "\n"
    (RESEARCH / "results" / f"{IDEA}.md").write_text(text)
    (RESEARCH / "results" / f"{IDEA}.json").write_text(json.dumps(res, indent=1) + "\n")
    return text


def rows(res: dict[str, Any], stamp: str) -> list[str]:
    out = []
    for pn, p in res["pools"].items():
        a, gd = p["a"], p["g_dep"]
        mem = [r for r in res["per"].values() if r["group"] in POOLS[pn] and r["counted"]]
        lo, hi = min(r["first"] for r in mem), max(r["last"] for r in mem)
        role = "deciding" if pn == "J25" else ("judged part" if pn in JUDGED else "shown")
        out.append(
            f"| {stamp} | {IDEA} | descriptive (not a try): tsmom12 sleeve Sharpe in the half "
            f"year after a re-entry minus other invested time, {pn} ({role}, {p['n']} series): "
            f"{p['sr_phase']:.2f} vs {p['sr_other']:.2f}, D {a['D']:+.3f} (SE {a['se']:.3f}, z "
            f"{a['z']:+.2f}), {a['n_pos']}/{a['n_fin']} positive; depth-matched g {gd['D']:+.3f} "
            f"(SE {gd['se']:.3f}); verdict A {res['verdict']['A']} (research/{IDEA}.md) | note | "
            f"train | {lo} | {hi} | - | - | - | - |"
        )
    return out


def main(argv: Sequence[str]) -> None:
    import e4indep1 as ei

    series = load_indep(ei.PRIMARY, "P4") + load_pooled2() + load_indep(ei.SECONDARY, "N5")
    res = run_stats(series)
    res["verdict"] = verdict(res["pools"])
    print(write(res))
    if len(argv) > 1 and argv[1] == "rows":
        print("\n".join(rows(res, argv[2] if len(argv) > 2 else "")))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ("run", "rows"):
        main(sys.argv)
