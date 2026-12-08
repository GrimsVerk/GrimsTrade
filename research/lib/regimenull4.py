"""Lane regime-null-4 (card research/cards/regime-null-4.md, pushed before any number).

Sizes two kill-only fixes for the status-quo gate's oversize on slow monthly doses with a 2009
step (regime-null-3: SQ-both 10.2% / 9.4% on D46's step / dip):

- (a) K: SQ-both and TN (regime-null-3's within-regime t-null, cut list (2009-01-01), BP,
  399 draws, p <= 2/41), applied to every gate;
- (b) SQ-both and not (STEP and FLAG): FLAG is #272's regime line (`gatenull6.regime_flag`),
  STEP a dose-only rule: >= 24 rows a side of 2009-01, |Delta_x| >= 0.5, and the dose's
  least-squares single mean break (15% trimming) within 24 months of 2009-01.

Shown, not in the rule: (b-flag) the flag gating without STEP; (K-step) TN as a kill only when
STEP holds. Designs: D46, D46f (regime-null-3's) and the real rows of W44, W47, W48, W49
(`gatenull4.load_gates`), cells G, S, D, R (null) and P-/P+, PS-/PS+ (power), seed 7401.

    uv run python -I research/lib/regimenull4.py sim [design ...]   # needs the cache
    uv run python -I research/lib/regimenull4.py report             # tables from checkpoints
    uv run python -I research/lib/regimenull4.py past               # past passes (descriptive)

Checkpoints (one .npz per design and cell) go to $REGIME_NULL_4_CKPT, a scratch dir outside the
repo; finished cells are skipped on a restart. Cached files are untrusted: run with `python -I`.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import regimenull2 as r2  # noqa: E402
import regimenull3 as r3  # noqa: E402
from gatenull4 import nw_t_cols  # noqa: E402

RESULTS = HERE.parent / "results"
SEED = 7401
GROUP = 100
SIZE_LINE = 7.5
POWER_LINE = 5.0
TIE_POINTS = 2.0  # verdict 1: (a) instead of (b) only if its worst power cost is > 2 points smaller
MIN_SIDE = 24
STEP_DX = 0.5
STEP_WINDOW_M = 24
STEP_WINDOW_W = 104
TRIM = 0.15
FLAG_DX = 0.25
FLAG_DY = 0.10
DESIGNS = ("D46", "D46f", "M44", "M47", "M48", "M49")
M_GATES = {"M44": ("W44", 0.969, 0.02), "M47": ("W47", 0.990, 0.05),
           "M48": ("W48", 0.983, 0.05), "M49": ("W49", 0.991, 0.05)}  # fmt: skip
NULL_CELLS = ("G", "S", "D", "R")
CELLS = (*NULL_CELLS, "P-", "P+", "PS-", "PS+")
RULES = ("SQ", "SQ-both", "K", "B")
SHOWN = ("B-flag", "K-step")


# ------------------------------------------------------------------ dose-only and flag stats


def delta_cols(v: np.ndarray, post: np.ndarray) -> np.ndarray:
    """(mean on post rows - mean on pre rows) / SD (ddof 1) on all rows, per column of v
    (n, s); `gatenull6.regime_flag`'s Delta."""
    out: np.ndarray = (v[post].mean(axis=0) - v[~post].mean(axis=0)) / v.std(axis=0, ddof=1)
    return out


def ls_break(x: np.ndarray, trim: float = TRIM) -> np.ndarray:
    """Row index (first row of the later segment) of each column's least-squares single mean
    break, both segments at least `trim` of the rows: the split maximising
    |mean_later - mean_earlier| * sqrt(k (n - k) / n). x is (n, s), rows in calendar order."""
    n = x.shape[0]
    kmin = max(1, math.ceil(trim * n))
    ks = np.arange(kmin, n - kmin + 1)
    cs = np.cumsum(x, axis=0)
    tot = cs[-1]
    s1 = cs[ks - 1]  # sum of the first k rows
    m1 = s1 / ks[:, None]
    m2 = (tot - s1) / (n - ks)[:, None]
    stat = np.abs(m2 - m1) * np.sqrt(ks * (n - ks) / n)[:, None]
    out: np.ndarray = ks[np.argmax(stat, axis=0)]
    return out


def sides(c: np.ndarray, cut: int) -> tuple[int, int]:
    post = int((c >= cut).sum())
    return len(c) - post, post


def step_mask(dx: np.ndarray, brk: np.ndarray, c: np.ndarray, cut: int, window: int) -> np.ndarray:
    """The card's STEP rule from the dose alone: >= 24 rows a side of the cut, |Delta_x| >= 0.5
    and the break date c[brk] within `window` grid steps of the cut."""
    pre, post = sides(c, cut)
    if pre < MIN_SIDE or post < MIN_SIDE:
        return np.zeros(len(dx), dtype=bool)
    out: np.ndarray = (np.abs(dx) >= STEP_DX) & (np.abs(c[brk] - cut) <= window)
    return out


def flag_mask(dx: np.ndarray, dy: np.ndarray, sign: int, c: np.ndarray, cut: int) -> np.ndarray:
    """#272's flag on predicted sign `sign` (n/a with fewer than 24 rows a side: False)."""
    pre, post = sides(c, cut)
    if pre < MIN_SIDE or post < MIN_SIDE:
        return np.zeros(len(dx), dtype=bool)
    out: np.ndarray = (np.sign(dx * dy) == sign) & (np.abs(dx) >= FLAG_DX) & (np.abs(dy) >= FLAG_DY)
    return out


# ------------------------------------------------------------------ rules


def masks(r: Mapping[str, np.ndarray], sign: int, c: np.ndarray, cut: int, window: int
          ) -> dict[str, np.ndarray]:  # fmt: skip
    """Pass masks on predicted sign `sign`: regime-null-3's SQ, SQ-both, K, TN, plus (b) and
    the shown variants; STEP and FLAG masks for the firing rates."""
    m = r3.masks(r, sign)
    st = step_mask(r["dx"], r["brk"].astype(int), c, cut, window)
    fl = flag_mask(r["dx"], r["dy"], sign, c, cut)
    sb = m["SQ-both"]
    return {
        "SQ": m["SQ"],
        "SQ-both": sb,
        "K": m["K"],
        "B": sb & ~(st & fl),
        "B-flag": sb & ~fl,
        "K-step": sb & (~st | m["TN"]),
        "TN": m["TN"],
        "STEP": st,
        "FLAG": fl,
        "STEP&FLAG": st & fl,
    }


def rates(r: Mapping[str, np.ndarray], c: np.ndarray, cut: int, window: int
          ) -> dict[str, tuple[float, float]]:  # fmt: skip
    mn, mp = masks(r, -1, c, cut, window), masks(r, 1, c, cut, window)
    return {k: (float(100 * mn[k].mean()), float(100 * mp[k].mean())) for k in mn}


def verdict(
    size: Mapping[tuple[str, str], Mapping[str, tuple[float, float]]],
    power: Mapping[str, Mapping[str, float]],
) -> list[str]:
    """The card's adoption rule (section 4) on point estimates. size: (design, cell) -> rule
    -> (b<0, b>0) %; power: design -> rule -> mean of the two planted signs (P cells)."""

    def over(rule: str) -> list[str]:
        return [
            f"{dn} {cl} {'b<0' if i == 0 else 'b>0'} {rr[rule][i]:.1f}"
            for (dn, cl), rr in size.items()
            for i in (0, 1)
            if rr[rule][i] > SIZE_LINE
        ]

    def cost(rule: str) -> dict[str, float]:
        return {dn: pw["SQ-both"] - pw[rule] for dn, pw in power.items()}

    out: list[str] = []
    meets: dict[str, bool] = {}
    worst: dict[str, float] = {}
    for rule, lab in (("K", "(a) K"), ("B", "(b) step-gated flag")):
        ov, cs = over(rule), cost(rule)
        short = [f"{dn} -{v:.1f}" for dn, v in cs.items() if v > POWER_LINE]
        worst[rule] = max(cs.values()) if cs else math.nan
        meets[rule] = not ov and not short
        out.append(
            f"- {lab}: size "
            + ("met" if not ov else "FAILED: " + "; ".join(ov))
            + f"; power (largest cost {worst[rule]:.1f} points) "
            + ("met" if not short else "FAILED: " + "; ".join(short))
        )
    if meets["K"] and meets["B"]:
        pick = "(a) K" if worst["K"] < worst["B"] - TIE_POINTS else "(b) step-gated flag"
        v = f"1. both meet their lines: {pick} proposed"
    elif meets["K"] or meets["B"]:
        v = "2. " + ("(a) K" if meets["K"] else "(b) step-gated flag") + " proposed"
    else:
        v = "3. no fix proposed"
    return [*out, f"- **Verdict under the card: {v}.**"]


# ------------------------------------------------------------------ designs


def load(name: str) -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - needs the cache
    if name in ("D46", "D46f"):
        return r2.load(name)
    import gatenull4

    gid, phi, rsq = M_GATES[name]
    g = {x.gid: x for x in gatenull4.load_gates()}[gid]
    c = g.months
    d = r2.Design(
        name, c, g.y, g.z, g.lags, r2.SHIFTS_M, r2.mi(2009, 1), r2.mi(2013, 12),
        phi, rsq, g.sign, int(c.min()) - max(r2.SHIFTS_M) - 52, 24, name,
    )  # fmt: skip
    return d, dict(g.dose)


def window_of(d: r2.Design) -> int:
    return STEP_WINDOW_W if d.shifts == r2.SHIFTS_W else STEP_WINDOW_M


def sims_of(cell: str) -> int:
    return 1000 if cell.startswith("P") else 3000


# ------------------------------------------------------------------ one cell (regime-null-3's)


def run_cell(d: r2.Design, cell: str, real: np.ndarray | None) -> dict[str, np.ndarray]:
    """regime-null-3's per-sim arrays (true t, shifted / phase / IAAFT placebo t, acf1, end
    gap, 399 BP null t) on seed 7401, plus the dose's Delta_x and break row on the design rows
    and the outcome's Delta_y (per sim: the P cells' outcome carries the planted effect)."""
    from gatenull6 import iaaft_batch

    base = d.seed_name or d.name
    rng = np.random.default_rng([SEED, sum(map(ord, base)), sum(map(ord, cell))])
    sims = sims_of(cell)
    ri = d.c - d.g0
    regs = r3.cut_regimes(d.c, r3.cut_positions(d))
    f0 = r2.family_index(d.c, "F0", d.shifts, d.cut) - d.g0
    post = d.c >= d.cut
    k = len(d.shifts)
    keys = ("t", "F0", "PH", "IA", "acf1", "egap", "BP", "dx", "dy", "brk")
    acc: dict[str, list[np.ndarray]] = {q: [] for q in keys}
    for grp in range(math.ceil(sims / GROUP)):
        s = min(GROUP, sims - grp * GROUP)
        x = r2.cell_doses(d, cell, rng, s, real)
        xr = x[ri]
        if cell.startswith("P"):
            sg = -1 if cell.endswith("-") else 1
            xs = (xr - xr.mean(axis=0)) / xr.std(axis=0)
            beta = sg * math.sqrt(d.r2 / (1 - d.r2)) * float(d.y.std())
            ys = d.y[:, None] + beta * xs
        else:
            ys = np.repeat(d.y[:, None], s, axis=1)
        acc["t"].append(nw_t_cols(ys, d.z, xr, d.c, d.lags)[1])
        shifted = np.stack([x[f0[j]] for j in range(k)], axis=2)
        yk = np.repeat(ys, k, axis=1)
        acc["F0"].append(
            nw_t_cols(yk, d.z, shifted.reshape(len(ri), s * k), d.c, d.lags)[1].reshape(s, k)
        )
        acc["PH"].append(r3.leg_t(ys, d.z, r3.phase_batch(rng, x, r3.N_SURR), ri, d.c, d.lags))
        acc["IA"].append(r3.leg_t(ys, d.z, iaaft_batch(rng, x, r3.N_SURR)[0], ri, d.c, d.lags))
        acc["acf1"].append(r3.acf1_cols(x))
        acc["egap"].append(r3.end_gap_cols(x))
        rb = np.random.default_rng([SEED, sum(map(ord, base)), sum(map(ord, cell)), d.L, 1, grp])
        acc["BP"].append(r3.tnull(ys, d.z, xr, d.c, d.lags, regs, d.L, rb))
        acc["dx"].append(delta_cols(xr, post))
        acc["dy"].append(delta_cols(ys, post))
        acc["brk"].append(ls_break(xr))
    return {q: np.concatenate(v) for q, v in acc.items()}


# ------------------------------------------------------------------ driver with checkpoints


def ckpt_dir() -> Path:
    p = Path(os.environ["REGIME_NULL_4_CKPT"])
    p.mkdir(parents=True, exist_ok=True)
    return p


def run_design(name: str) -> None:  # pragma: no cover - needs the cache
    import time

    d, dose = load(name)
    real = r2.grid_dose(dose, d.g0, int(d.c.max()))
    for cell in CELLS:
        f = ckpt_dir() / f"{name}-{cell}.npz"
        if f.exists():
            continue
        t1 = time.time()
        r = run_cell(d, cell, real)
        np.savez(f, **r)  # type: ignore[arg-type]
        print(name, cell, f"{time.time() - t1:.0f}s", flush=True)


def get(name: str, cell: str) -> dict[str, np.ndarray] | None:
    f = ckpt_dir() / f"{name}-{cell}.npz"
    if not f.exists():
        return None
    with np.load(f) as z:
        return {k: z[k] for k in z.files}


def design_meta(name: str) -> tuple[np.ndarray, int, int]:  # pragma: no cover - needs the cache
    d, _ = load(name)
    return d.c, d.cut, window_of(d)


def sim_report() -> str:  # pragma: no cover - needs the checkpoints
    allr = (*RULES, *SHOWN)
    lines = [
        "# regime-null-4: two kill-only fixes for the slow monthly 2009-step oversize",
        "",
        "Card: `research/cards/regime-null-4.md`. Code: `research/lib/regimenull4.py`.",
        f"Seed {SEED}; 3,000 sims per null cell (G, S, D, R), 1,000 per power sign (P, PS);",
        "BP t-null 399 draws per group of 100 sims, cut list (2009-01-01), L 24. Rates in %,",
        "b < 0 / b > 0. SQ-both: t, shifted rank and the gating surrogate leg (status quo);",
        "K = (a): SQ-both and TN; B = (b): SQ-both and not (STEP and FLAG); shown: B-flag",
        "(SQ-both and not FLAG), K-step (SQ-both and (not STEP or TN)). STEP / FLAG / S&F:",
        "firing rates of the dose-only step rule and #272's flag (per predicted sign).",
        "",
    ]
    size: dict[tuple[str, str], dict[str, tuple[float, float]]] = {}
    power: dict[str, dict[str, float]] = {}
    pspow: dict[str, dict[str, float]] = {}
    for name in DESIGNS:
        c, cut, win = design_meta(name)
        lines += [
            f"## {name}",
            "",
            "| Cell | n | " + " | ".join(allr) + " | STEP | FLAG | S&F | mean dx | mean dy |",
            "|---|---:|" + "---|" * len(allr) + "---|---|---|---:|---:|",
        ]
        for cell in CELLS:
            r = get(name, cell)
            if r is None:
                continue
            rr = rates(r, c, cut, win)
            n = len(r["t"])
            if cell.startswith("P"):
                i = 0 if cell.endswith("-") else 1
                cs = [f"{rr[q][i]:.1f}" for q in allr]
                tgt = power if cell in ("P-", "P+") else pspow
                for q in (*allr, "TN"):
                    tgt.setdefault(name, {}).setdefault(q, 0.0)
                    tgt[name][q] += rr[q][i] / 2
                fire = [f"{rr[q][i]:.0f}" for q in ("STEP", "FLAG", "STEP&FLAG")]
            else:
                size[(name, cell)] = rr
                cs = [f"{rr[q][0]:.1f} / {rr[q][1]:.1f}" for q in allr]
                fire = [f"{rr['STEP'][0]:.0f}"] + [
                    f"{rr[q][0]:.0f} / {rr[q][1]:.0f}" for q in ("FLAG", "STEP&FLAG")
                ]
            lines.append(
                f"| {cell} | {n} | " + " | ".join(cs) + " | " + " | ".join(fire)
                + f" | {float(r['dx'].mean()):+.2f} | {float(r['dy'].mean()):+.2f} |"
            )  # fmt: skip
        lines.append("")
    lines += ["## Largest null rates (SE at the rate, n 3,000)", ""]
    for rule in ("SQ-both", "K", "B", *SHOWN):
        vals = [(rr[rule][i], dn, cl, i) for (dn, cl), rr in size.items() for i in (0, 1)]
        top = sorted(vals, reverse=True)[:4]
        lines.append(
            f"- {rule}: "
            + "; ".join(
                f"{dn} {cl} {'b<0' if i == 0 else 'b>0'} {p:.1f} (SE {r3.se(p, 3000):.2f})"
                for p, dn, cl, i in top
            )
        )
    lines += ["", "## Power (mean of the planted signs, %)", ""]
    hdr = " | ".join(allr)
    lines += [
        f"| Design | {hdr} | K - SQ-both | B - SQ-both | PS: {hdr} |",
        "|---|" + "---:|" * (2 * len(allr) + 2),
    ]
    for dn, pw in power.items():
        ps = pspow.get(dn, {})
        lines.append(
            f"| {dn} | " + " | ".join(f"{pw[q]:.1f}" for q in allr)
            + f" | {pw['K'] - pw['SQ-both']:+.1f} | {pw['B'] - pw['SQ-both']:+.1f} | "
            + " | ".join(f"{ps.get(q, math.nan):.1f}" for q in allr) + " |"
        )  # fmt: skip
    lines += ["", "## Adoption rule (card, section 4)", "", *verdict(size, power), ""]
    sq_over = [
        f"{dn} {cl} {'b<0' if i == 0 else 'b>0'} {rr['SQ-both'][i]:.1f}"
        for (dn, cl), rr in size.items()
        for i in (0, 1)
        if rr["SQ-both"][i] > SIZE_LINE
    ]
    lines += ["Status quo (SQ-both) over the line: " + ("; ".join(sq_over) or "none"), ""]
    for rule in SHOWN:
        ov = [1 for rr in size.values() for i in (0, 1) if rr[rule][i] > SIZE_LINE]
        costs = [pw["SQ-both"] - pw[rule] for pw in power.values()]
        lines.append(
            f"Shown {rule}: cells over the line {len(ov)}; largest power cost {max(costs):.1f}"
        )
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ past passes (descriptive)


def one_gate(
    gid: str, c: np.ndarray, y: np.ndarray, z: np.ndarray, x: np.ndarray, lags: int,
    sign: int, cut: int, window: int, L: int,
) -> str:  # fmt: skip
    """TN p (1,999 draws), STEP and FLAG on a real gate's rows (descriptive)."""
    t0 = nw_t_cols(y, z, x[:, None], c, lags)[1]
    regs = r3.cut_regimes(c, [cut])
    rng = np.random.default_rng([SEED, sum(map(ord, gid))])
    nl = r3.tnull(y, z, x[:, None], c, lags, regs, L, rng, draws=1999)[0]
    cnt = int((sign * nl >= sign * t0[0]).sum())
    p = (1 + cnt) / 2000
    post = c >= cut
    pre_n, post_n = sides(c, cut)
    if pre_n >= 2 and post_n >= 2:
        dx = delta_cols(x[:, None], post)
        dy = delta_cols(y[:, None], post)
    else:
        dx = dy = np.array([math.nan])
    brk = ls_break(x[:, None])
    st = bool(step_mask(dx, brk, c, cut, window)[0])
    fl = bool(flag_mask(dx, dy, sign, c, cut)[0])
    tn_pass = p <= 2 / 41
    na = pre_n < MIN_SIDE or post_n < MIN_SIDE
    dxs = "n/a" if na else f"{dx[0]:+.2f}"
    dys = "n/a" if na else f"{dy[0]:+.2f}"
    return (
        f"| {gid} | {len(c)} ({pre_n} / {post_n}) | {t0[0]:+.2f} | {np.median(nl):+.2f} | "
        f"{p:.3f} | {'pass' if tn_pass else '**fail: K kills**'} | {dxs} | "
        f"{dys} | {c[brk[0]] // 12}-{c[brk[0]] % 12 + 1:02d} | {'yes' if st else 'no'} | "
        f"{'FLAG' if fl else 'no'} | {'**kills**' if st and fl else 'no change'} |"
    )


def past_report() -> str:  # pragma: no cover - needs the cache
    import gatenull4

    lines = [
        "# regime-null-4: past passes under the two fixes (descriptive, no re-score)",
        "",
        "TN p: the within-regime t-null on the gate's real rows (BP, cut list (2009-01-01),",
        f"L 24 monthly, 1,999 draws, seed {SEED}); (a) K kills when p > 2/41. STEP / FLAG: the",
        "card's dose-only step rule and #272's flag on the predicted sign; (b) kills when both",
        "hold. Break: the dose's least-squares single mean break (first month of the later",
        "segment). Row months as the gate's fit index.",
        "",
        "| Gate | rows (pre / post) | t | TN null median | TN p | (a) | Delta_x | Delta_y | "
        "break | STEP | FLAG | (b) |",
        "|---|---|---:|---:|---:|---|---:|---:|---|---|---|---|",
    ]
    gs = {g.gid: g for g in gatenull4.load_gates()}
    cut = r2.mi(2009, 1)
    stored = {"W32": -3.71, "W36": -2.31, "W45": 3.50, "W79 JP": 3.16}
    for gid in ("W36", "W45"):
        g = gs[gid]
        x = gatenull4._x(g.dose, g.months)
        lines.append(one_gate(gid, g.months, g.y, g.z, x, g.lags, g.sign, cut, 24, 24))
    import gatenull6_rows as g6r

    w = g6r.w32()  # TLT m+2..m+4 on the drought dose, intercept only, NW 3
    c32 = np.array([r2.mi(d.year, d.month) for d in w.dates])
    z1 = np.ones((len(c32), 1))
    lines.append(one_gate("W32", c32, w.y, z1, np.asarray(w.dose), 3, w.sign, cut, 24, 24))
    import spreadunseen1 as su

    jp = su.build("JP", su.jp_curve())  # 12-month bond excess on the spread, NW 18
    cj = np.array(jp.rows)
    yj = np.array([jp.y[m] for m in jp.rows])
    xj = np.array([jp.dose[m] for m in jp.rows])
    zj = np.ones((len(cj), 1))
    lines.append(one_gate("W79 JP", cj, yj, zj, xj, su.LAGS, su.SIGN, cut, 24, 24))
    lines += [
        "",
        "Stored t (gate records): "
        + ", ".join(f"{k} {v:+.2f}" for k, v in stored.items())
        + ". W53, W73: panel gates, both fixes undefined (n/a).",
    ]
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if not argv:
        raise SystemExit("usage: regimenull4.py sim [designs] | report | past")
    RESULTS.mkdir(exist_ok=True)
    if argv[0] == "sim":
        for name in argv[1:] or DESIGNS:
            run_design(name)
    elif argv[0] == "report":
        text = sim_report()
        (RESULTS / "regime-null-4-sim.md").write_text(text)
        print(text)
    elif argv[0] == "past":
        text = past_report()
        (RESULTS / "regime-null-4-past.md").write_text(text)
        print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
