"""Lane regime-null-3 (card research/cards/regime-null-3.md, pushed before any number).

Confirmatory run of regime-null-2's within-regime t-null (TN, block permutation of the outcome
with its controls inside the regimes, the dose fixed) under the card's fixed cut rule (cut list
K = (2009-01-01) for every gate), fresh seed 7301, 3,000 sims per null cell, W88's design
added (D88), and the gate's own legs per sim (40 shifted calendars, 40 phase and 40 IAAFT
surrogates; the surrogate leg gates when the dose's lag-1 acf >= 0.8, IAAFT if its end gap > 1
else phase), so the full rule ("both") is sized.

Rules: SQ (s t >= 2, shifted rank <= 2), SQ-both (and the gating surrogate leg), TN (p <= 2/41
against the t-null), TN-both (TN replacing the t line, legs kept), K (SQ-both and TN).

    uv run python -I research/lib/regimenull3.py sim [design ...]   # needs the cache
    uv run python -I research/lib/regimenull3.py report             # tables from checkpoints

Checkpoints (one .npz per design and cell) go to $REGIME_NULL_3_CKPT, a scratch dir outside
the repo; finished cells are skipped on a restart. Reuses regimenull2.py (designs, BP, TN).
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import regimenull2 as r2  # noqa: E402
from gatenull4 import nw_t_cols, rank_pred  # noqa: E402

RESULTS = HERE.parent / "results"
SEED = 7301
B_DRAWS = 399
GROUP = 100
N_SURR = 40
ALPHA_COUNT = 18  # p = (1 + count) / 400 <= 2/41  <=>  count <= 18
CUT_LIST = (date(2009, 1, 1),)  # the card's cut list K, for every gate
SIZE_LINE = 7.5
POWER_LINE = 5.0
NULL_CELLS = ("G", "S", "D", "R")
DESIGNS = ("D86", "D58", "D46", "D46f", "D86f", "D88")
R_DESIGNS = ("D86", "D86f", "D88")


# ------------------------------------------------------------------ the cut rule (card, 1)


def cut_regimes(c: np.ndarray, cuts: Sequence[int]) -> list[np.ndarray]:
    """Row indices of each regime: the rows between the cut positions that fall strictly
    inside the row window (first row < cut <= last row); a row at or after a cut is in the
    later regime. Every non-empty regime is kept; no cut inside: one regime."""
    lo, hi = int(c.min()), int(c.max())
    inside = sorted(k for k in cuts if lo < k <= hi)
    edges = [lo, *inside, hi + 1]
    out = [np.flatnonzero((c >= a) & (c < b)) for a, b in zip(edges[:-1], edges[1:], strict=True)]
    return [r for r in out if len(r)]


def tnull(
    y: np.ndarray,
    z: np.ndarray,
    x: np.ndarray,
    c: np.ndarray,
    lags: int,
    regimes: Sequence[np.ndarray],
    L: int,
    rng: np.random.Generator,
    draws: int = B_DRAWS,
) -> np.ndarray:
    """(S, draws) null t of each dose column under within-regime block permutation."""
    out = np.empty((x.shape[1], draws))
    for b in range(draws):
        ix = r2.bp_index(rng, regimes, len(c), L)
        out[:, b] = nw_t_cols(y[ix], z[ix], x, c, lags)[1]
    return out


# ------------------------------------------------------------------ the gate's surrogate leg


def acf1_cols(x: np.ndarray) -> np.ndarray:
    """Lag-1 acf of each column as `wide53.acf1_of` (Pearson corr of x_t and x_{t-1})."""
    a, b = x[1:], x[:-1]
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    out: np.ndarray = (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))
    return out


def end_gap_cols(x: np.ndarray) -> np.ndarray:
    """|x_last - x_first| / SD of each column (`wide53.end_gap`)."""
    out: np.ndarray = np.abs(x[-1] - x[0]) / x.std(axis=0, ddof=1)
    return out


def phase_batch(rng: np.random.Generator, x: np.ndarray, m: int) -> np.ndarray:
    """(n, s, m) phase surrogates of each column (`gatenull2.phase_surrogates` per column)."""
    from gatenull2 import phase_surrogates

    return np.stack([phase_surrogates(rng, x[:, j], m) for j in range(x.shape[1])], axis=1)


def leg_t(
    ys: np.ndarray, z: np.ndarray, sur: np.ndarray, ri: np.ndarray, c: np.ndarray, lags: int
) -> np.ndarray:
    """(s, m) t of each placebo dose (sur: (n_grid, s, m)) on the design rows."""
    _, s, m = sur.shape
    cols = sur[ri].reshape(len(ri), s * m)
    yrep = np.repeat(ys, m, axis=1)
    out: np.ndarray = nw_t_cols(yrep, z, cols, c, lags)[1].reshape(s, m)
    return out


# ------------------------------------------------------------------ rules


def masks(r: Mapping[str, np.ndarray], sign: int) -> dict[str, np.ndarray]:
    """Pass masks of every rule on predicted sign `sign` (arrays as stored per cell)."""
    t0 = r["t"]
    sh = rank_pred(t0, r["F0"], sign) <= 2
    ph = rank_pred(t0, r["PH"], sign) <= 2
    ia = rank_pred(t0, r["IA"], sign) <= 2
    gating = r["acf1"] >= 0.8
    fam_ok = np.where(r["egap"] > 1, ia, ph)
    surr = ~gating | fam_ok
    tline = sign * t0 >= 2
    tn = r2.tn_count(t0, r["BP"], sign) <= ALPHA_COUNT
    sq = tline & sh
    return {
        "SQ": sq,
        "SQ-both": sq & surr,
        "TN": tn,
        "TN-both": tn & sh & surr,
        "K": sq & surr & tn,
        "SQ+phase": sq & ph,
        "SQ+IAAFT": sq & ia,
        "TN+F0+phase": tn & sh & ph,
        "TN+F0+IAAFT": tn & sh & ia,
    }


RULES = ("SQ", "SQ-both", "TN", "TN-both", "K")
FORCED = ("SQ+phase", "SQ+IAAFT", "TN+F0+phase", "TN+F0+IAAFT")


def rates(r: Mapping[str, np.ndarray]) -> dict[str, tuple[float, float]]:
    """Pass rate in % on sign -1 and +1 for every rule."""
    mn, mp = masks(r, -1), masks(r, 1)
    return {k: (float(100 * mn[k].mean()), float(100 * mp[k].mean())) for k in mn}


def se(p_pct: float, n: int) -> float:
    return 100 * math.sqrt(max(p_pct / 100 * (1 - p_pct / 100), 1e-12) / n)


# ------------------------------------------------------------------ designs


def design_d88() -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - needs the cache
    import wide53 as w
    import wide54

    from grimstrade.cache import cache_root

    root = cache_root()
    pos = wide54.load_tff(root, (wide54.ES,))
    spy = w.yahoo(root, "SPY")
    d88, when88 = w.net_share(pos, (wide54.ES,), group="dea")
    rows = w.rows_for([spy], when88, wide54.W88_FIRST, wide54.W88_LAST)
    ms = np.array(sorted(rows))
    y = np.array([rows[int(m)][0] for m in ms])
    z = np.column_stack([np.ones(len(ms))] + [[rows[int(m)][1][k] for m in ms] for k in w.CTRL])
    g0 = max(int(ms.min()) - max(r2.SHIFTS_W) - 52, min(d88))
    d = r2.Design(
        "D88", ms, y, z, 4, r2.SHIFTS_W, r2.wk(date(2009, 1, 1)), r2.wk(date(2013, 12, 31)),
        0.969, 0.01, 1, g0, 13, "D88",
    )  # fmt: skip
    return d, d88


def load(name: str) -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - needs the cache
    if name == "D88":
        return design_d88()
    return r2.load(name)


def cut_positions(d: r2.Design) -> list[int]:
    weekly = d.shifts == r2.SHIFTS_W
    return [r2.wk(k) if weekly else r2.mi(k.year, k.month) for k in CUT_LIST]


def sims_of(cell: str) -> int:
    return 1000 if cell.startswith("P") else 3000


def cells_of(name: str) -> list[str]:
    out = ["G", "S", "D"] + (["R"] if name in R_DESIGNS else []) + ["P-", "P+"]
    if name.startswith("D46"):
        out += ["PS-", "PS+"]
    return out


# ------------------------------------------------------------------ one cell


def run_cell(d: r2.Design, cell: str, real: np.ndarray | None) -> dict[str, np.ndarray]:
    """Per sim: true t, (s, 40) shifted / phase / IAAFT placebo t, the dose's acf1 and end
    gap, and (s, 399) t-null draws (BP, the card's cut rule)."""
    base = d.seed_name or d.name
    rng = np.random.default_rng([SEED, sum(map(ord, base)), sum(map(ord, cell))])
    sims = sims_of(cell)
    ri = d.c - d.g0
    regs = cut_regimes(d.c, cut_positions(d))
    f0 = r2.family_index(d.c, "F0", d.shifts, d.cut) - d.g0
    k = len(d.shifts)
    keys = ("t", "F0", "PH", "IA", "acf1", "egap", "BP")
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
        shifted = np.stack([x[f0[j]] for j in range(k)], axis=2)  # (rows, s, K) -> as a grid
        yk = np.repeat(ys, k, axis=1)
        acc["F0"].append(
            nw_t_cols(yk, d.z, shifted.reshape(len(ri), s * k), d.c, d.lags)[1].reshape(s, k)
        )
        from gatenull6 import iaaft_batch

        acc["PH"].append(leg_t(ys, d.z, phase_batch(rng, x, N_SURR), ri, d.c, d.lags))
        acc["IA"].append(leg_t(ys, d.z, iaaft_batch(rng, x, N_SURR)[0], ri, d.c, d.lags))
        acc["acf1"].append(acf1_cols(x))
        acc["egap"].append(end_gap_cols(x))
        rb = np.random.default_rng([SEED, sum(map(ord, base)), sum(map(ord, cell)), d.L, 1, grp])
        acc["BP"].append(tnull(ys, d.z, xr, d.c, d.lags, regs, d.L, rb))
    return {q: np.concatenate(v) for q, v in acc.items()}


# ------------------------------------------------------------------ driver with checkpoints


def ckpt_dir() -> Path:
    p = Path(os.environ["REGIME_NULL_3_CKPT"])
    p.mkdir(parents=True, exist_ok=True)
    return p


def run_design(name: str) -> None:  # pragma: no cover - needs the cache
    import time

    d, dose = load(name)
    real = r2.grid_dose(dose, d.g0, int(d.c.max())) if name in R_DESIGNS else None
    for cell in cells_of(name):
        f = ckpt_dir() / f"{name}-{cell}.npz"
        if f.exists():
            continue
        t1 = time.time()
        r = run_cell(d, cell, real)
        np.savez(f, **r)
        rr = rates(r)
        print(name, cell, f"{time.time() - t1:.0f}s", {q: rr[q] for q in RULES}, flush=True)


def get(name: str, cell: str) -> dict[str, np.ndarray] | None:
    f = ckpt_dir() / f"{name}-{cell}.npz"
    if not f.exists():
        return None
    with np.load(f) as z:
        return {k: z[k] for k in z.files}


# ------------------------------------------------------------------ report and verdict


def verdict(
    size: Mapping[tuple[str, str], Mapping[str, tuple[float, float]]],
    power: Mapping[str, Mapping[str, float]],
) -> list[str]:
    """The card's adoption rule (section 4) on point estimates. size: (design, cell) -> rule
    -> (b<0, b>0) in %; power: design -> rule -> mean of the two planted signs (P cells)."""

    def over(rule: str) -> list[str]:
        return [
            f"{dn} {cl} {'b<0' if i == 0 else 'b>0'} {v[i]:.1f}"
            for (dn, cl), rr in size.items()
            for v in [rr[rule]]
            for i in (0, 1)
            if v[i] > SIZE_LINE
        ]

    def short(rule: str) -> list[str]:
        return [
            f"{dn} {pw[rule] - pw['SQ-both']:+.1f}"
            for dn, pw in power.items()
            if pw[rule] < pw["SQ-both"] - POWER_LINE
        ]

    s1, s2, sk = over("TN"), over("TN-both"), over("K")
    p, pk = short("TN-both"), short("K")
    nn = [
        f"{dn} G {sum(size[(dn, 'G')]['TN']) / 2:.1f}"
        for dn in ("D46f", "D86f")
        if (dn, "G") in size and sum(size[(dn, "G")]["TN"]) / 2 < 2.5
    ]
    lines = [
        f"- S1 (TN alone <= {SIZE_LINE}% in every null cell): "
        + ("met" if not s1 else "FAILED: " + "; ".join(s1)),
        f"- S2 (TN-both <= {SIZE_LINE}%): " + ("met" if not s2 else "FAILED: " + "; ".join(s2)),
        f"- P (TN-both not > {POWER_LINE} points below SQ-both on any P design): "
        + ("met" if not p else "FAILED: " + "; ".join(p)),
        "- N (TN alone, D46f / D86f G mean >= 2.5%): "
        + ("met" if not nn else "FAILED: " + "; ".join(nn)),
        "- K (SQ-both and TN) size: "
        + ("met" if not sk else "FAILED: " + "; ".join(sk))
        + "; power: "
        + ("met" if not pk else "FAILED: " + "; ".join(pk)),
    ]
    if not (s1 or s2 or p or nn):
        v = "1. TN-both proposed for adoption"
    elif not (s1 or s2):
        v = "2. size-safe, costly; " + (
            "K proposed instead" if not (sk or pk) else "K not proposed either"
        )
    else:
        v = "3. not size-safe: TN not proposed; K " + (
            "meets its line" if not (sk or pk) else "does not meet its line"
        )
    return [*lines, f"- **Verdict under the card: {v}.**"]


def sim_report() -> str:  # pragma: no cover - needs the checkpoints
    lines = [
        "# regime-null-3: confirmatory planted nulls for the within-regime t-null, full rule",
        "",
        "Card: `research/cards/regime-null-3.md`. Code: `research/lib/regimenull3.py`.",
        f"Seed {SEED}; cut list K = (2009-01-01); BP, {B_DRAWS} null draws per group of {GROUP}",
        "sims; 3,000 sims per null cell, 1,000 per power sign. Rates in %, b < 0 / b > 0.",
        "SQ: s t >= 2 and shifted rank <= 2; SQ-both: and the gating surrogate leg (acf1 >= 0.8;",
        "IAAFT if end gap > 1 else phase); TN: p <= 2/41 against the t-null; TN-both: TN, shifted",
        "rank and gating leg; K: SQ-both and TN. Power rows: pass rate on the planted sign.",
        "",
    ]
    size: dict[tuple[str, str], dict[str, tuple[float, float]]] = {}
    power: dict[str, dict[str, float]] = {}
    for name in DESIGNS:
        lines += [
            f"## {name}",
            "",
            "| Cell | n | "
            + " | ".join(RULES)
            + " | gating % | IAAFT fam % | mean t | null median |",
            "|---|---:|" + "---|" * len(RULES) + "---:|---:|---:|---:|",
        ]
        forced: list[str] = []
        for cell in cells_of(name):
            r = get(name, cell)
            if r is None:
                continue
            rr = rates(r)
            n = len(r["t"])
            gat = 100 * float((r["acf1"] >= 0.8).mean())
            fam = 100 * float(((r["acf1"] >= 0.8) & (r["egap"] > 1)).mean())
            mt = float(r["t"].mean())
            mc = float(np.median(r["BP"], axis=1).mean())
            if cell.startswith("P"):
                i = 0 if cell.endswith("-") else 1
                cs = [f"{rr[q][i]:.1f}" for q in RULES]
                if cell in ("P-", "P+"):
                    for q in (*RULES, *FORCED):
                        power.setdefault(name, {}).setdefault(q, 0.0)
                        power[name][q] += rr[q][i] / 2
            else:
                size[(name, cell)] = rr
                cs = [f"{rr[q][0]:.1f} / {rr[q][1]:.1f}" for q in RULES]
                forced.append(
                    f"| {cell} | "
                    + " | ".join(f"{rr[q][0]:.1f} / {rr[q][1]:.1f}" for q in FORCED)
                    + " |"
                )
            lines.append(
                f"| {cell} | {n} | "
                + " | ".join(cs)
                + f" | {gat:.0f} | {fam:.0f} | {mt:+.2f} | {mc:+.2f} |"
            )
        if name in power:
            pw = power[name]
            lines.append(
                "| P mean | | " + " | ".join(f"**{pw[q]:.1f}**" for q in RULES) + " | | | | |"
            )
        lines += [
            "",
            "Forced families (shown, not in the rule; null cells):",
            "",
            "| Cell | " + " | ".join(FORCED) + " |",
            "|---|" + "---|" * len(FORCED),
            *forced,
            "",
        ]
    lines += ["## Largest null rates (TN, TN-both; SE at the rate)", ""]
    for rule in ("TN", "TN-both", "SQ-both"):
        vals = [(rr[rule][i], dn, cl, i) for (dn, cl), rr in size.items() for i in (0, 1)]
        top = sorted(vals, reverse=True)[:4]
        lines.append(
            f"- {rule}: "
            + "; ".join(
                f"{dn} {cl} {'b<0' if i == 0 else 'b>0'} {p:.1f} (SE {se(p, 3000):.2f})"
                for p, dn, cl, i in top
            )
        )
    if ("D86f", "R") in size:
        rr = size[("D86f", "R")]
        lines += [
            "",
            "D86f R: TN "
            + " / ".join(f"{v:.2f} (SE {se(v, 3000):.2f})" for v in rr["TN"])
            + "; TN-both "
            + " / ".join(f"{v:.2f} (SE {se(v, 3000):.2f})" for v in rr["TN-both"]),
        ]
    lines += ["", "## Power (mean of the planted signs, P cells)", ""]
    lines += [
        "| Design | " + " | ".join((*RULES, *FORCED)) + " | TN-both - SQ-both |",
        "|---|" + "---:|" * (len(RULES) + len(FORCED) + 1),
    ]
    for dn, pw in power.items():
        lines.append(
            f"| {dn} | "
            + " | ".join(f"{pw[q]:.1f}" for q in (*RULES, *FORCED))
            + f" | {pw['TN-both'] - pw['SQ-both']:+.1f} |"
        )
    lines += ["", "## Adoption rule (card, section 4)", "", *verdict(size, power), ""]
    return "\n".join(lines)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if not argv:
        raise SystemExit("usage: regimenull3.py sim [designs] | report")
    if argv[0] == "sim":
        for name in argv[1:] or DESIGNS:
            run_design(name)
    elif argv[0] == "report":
        RESULTS.mkdir(exist_ok=True)
        text = sim_report()
        (RESULTS / "regime-null-3-sim.md").write_text(text + "\n")
        print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
