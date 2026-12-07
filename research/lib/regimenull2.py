"""Lane regime-null-2 (card research/cards/regime-null-2.md, pushed before any number).

A null for the t itself: the dose is kept fixed and the outcome is resampled together with its
controls in blocks WITHIN the regime blocks (rows before / from 2009-01-01), so the dose's
alignment with the outcome's regime means (a break's share of t) stays in every null draw while
the timing inside each regime is random. The gate would ask whether the true t is extreme
against that null (TN: p <= 2/41 on the predicted sign).

- BP (primary): block permutation within each regime (random circular offset, blocks of L rows
  in random order, every row once).
- SB (secondary): stationary bootstrap within each regime (circular, mean block L).

Sized with regime-null-1's planted nulls on its designs (D86, D58, D46; loaders, family maps
and dose cells copied from research/lib/regimenull1.py on branch `regime-null-1`, PR #360) and
two no-break designs (D46f, D86f: the outcome demeaned within each regime). Comparators on the
same draws: SQ (status quo single form, shifted calendars F0), F2 and B (regime-null-1's).

    uv run python -I research/lib/regimenull2.py sim [design ...]   # Part A/B (needs the cache)
    uv run python -I research/lib/regimenull2.py report             # tables from checkpoints
    uv run python -I research/lib/regimenull2.py real               # Part C (needs the cache)

Checkpoints (one .npz per design, cell and block length) go to $REGIME_NULL_2_CKPT, a scratch
dir outside the repo; finished cells are skipped on a restart.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from gatenull4 import nw_t_cols, rank_pred  # noqa: E402

RESULTS = HERE.parent / "results"
SHIFTS_W = tuple(range(27, 106, 2))
SHIFTS_M = tuple(range(25, 104, 2))
SEED = 7201
B_DRAWS = 399
GROUP = 100
ALPHA_COUNT = 18  # p = (1 + count) / 400 <= 2/41  <=>  count <= 18
FAMS = ("F0", "F2", "B")


def wk(d: date) -> int:
    """Week index, constant from Saturday to Friday (as wide53.wk)."""
    return (d.toordinal() - 6) // 7


def mi(y: int, m: int) -> int:
    return 12 * y + m - 1


# ------------------------------------------------------------------ resamplers (the t-null)


def regime_rows(c: np.ndarray, cut: int) -> list[np.ndarray]:
    """Row indices of each regime (before / from `cut`), empty regimes dropped."""
    out = [np.flatnonzero(c < cut), np.flatnonzero(c >= cut)]
    return [r for r in out if len(r)]


def bp_index(rng: np.random.Generator, regimes: Sequence[np.ndarray], n: int, L: int) -> np.ndarray:
    """Block permutation within each regime: row i of the draw takes the outcome and controls
    of original row out[i]. Every row is used once and stays in its regime."""
    out = np.empty(n, dtype=int)
    for rows in regimes:
        rot = np.roll(rows, -int(rng.integers(len(rows))))
        bl = [rot[i : i + L] for i in range(0, len(rot), L)]
        out[rows] = np.concatenate([bl[j] for j in rng.permutation(len(bl))])
    return out


def sb_index(rng: np.random.Generator, regimes: Sequence[np.ndarray], n: int, L: int) -> np.ndarray:
    """Stationary bootstrap (Politis-Romano) within each regime, circular inside the regime,
    geometric block lengths with mean L, with replacement."""
    out = np.empty(n, dtype=int)
    for rows in regimes:
        nr = len(rows)
        new = rng.random(nr) < 1.0 / L
        new[0] = True
        starts = rng.integers(nr, size=nr)
        pos = np.empty(nr, dtype=int)
        cur = 0
        for i in range(nr):
            cur = int(starts[i]) if new[i] else (cur + 1) % nr
            pos[i] = cur
        out[rows] = rows[pos]
    return out


def tnull(
    y: np.ndarray,
    z: np.ndarray,
    x: np.ndarray,
    c: np.ndarray,
    lags: int,
    cut: int,
    L: int,
    rng: np.random.Generator,
    draws: int = B_DRAWS,
    kind: str = "BP",
) -> np.ndarray:
    """(S, draws) null t of each dose column of x (n, S): OLS of y[pi] on z[pi] and x, NW over
    the rows' calendar positions c (the dose's time order). y is (n,) or (n, S)."""
    regs = regime_rows(c, cut)
    n = len(c)
    f = bp_index if kind == "BP" else sb_index
    out = np.empty((x.shape[1], draws))
    for b in range(draws):
        ix = f(rng, regs, n, L)
        out[:, b] = nw_t_cols(y[ix], z[ix], x, c, lags)[1]
    return out


def tn_count(t0: np.ndarray, null: np.ndarray, sign: int) -> np.ndarray:
    """# null draws at or beyond the true t on the predicted side."""
    return (sign * null >= sign * t0[:, None]).sum(axis=1)


# ------------------------------------------------------------------ families (copied, RN1)


def idx_rotate(c: np.ndarray, k: int, lo: int, hi: int) -> np.ndarray:
    n = hi - lo + 1
    return lo + np.mod(c - lo - k, n)


def blocks(c: np.ndarray, cut: int, max_shift: int) -> list[tuple[int, int]]:
    lo, hi = int(c.min()), int(c.max())
    if not lo < cut <= hi:
        return [(lo, hi)]
    a, b = (lo, cut - 1), (cut, hi)
    if a[1] - a[0] + 1 <= max_shift or b[1] - b[0] + 1 <= max_shift:
        return [(lo, hi)]
    return [a, b]


def family_index(c: np.ndarray, fam: str, shifts: Sequence[int], cut: int) -> np.ndarray:
    if fam in ("F0", "B"):
        return np.stack([c - k for k in shifts])
    if fam == "F2":
        bl = blocks(c, cut, max(shifts))
        out = []
        for k in shifts:
            o = np.empty_like(c)
            for lo, hi in bl:
                m = (c >= lo) & (c <= hi)
                o[m] = idx_rotate(c[m], k, lo, hi)
            out.append(o)
        return np.stack(out)
    raise ValueError(fam)


# ------------------------------------------------------------------ designs (copied, RN1)


@dataclass
class Design:
    name: str
    c: np.ndarray
    y: np.ndarray
    z: np.ndarray
    lags: int
    shifts: tuple[int, ...]
    cut: int
    dip_end: int
    phi: float
    r2: float
    sign: int
    g0: int
    L: int
    seed_name: str = ""

    @property
    def n_grid(self) -> int:
        return int(self.c.max()) - self.g0 + 1


def flat(d: Design) -> Design:
    """The no-break twin: y minus its regime mean plus its overall mean."""
    post = d.c >= d.cut
    y = d.y.copy()
    for m in (post, ~post):
        y[m] = y[m] - y[m].mean() + d.y.mean()
    return replace(d, name=d.name + "f", y=y, seed_name=d.seed_name or d.name)


def design_d86() -> tuple[Design, dict[int, float]]:  # pragma: no cover - needs the cache
    import wide53 as w

    from grimstrade.cache import cache_root

    root = cache_root()
    pos = w.load_tff(root, (w.VIX,))
    spy = w.yahoo(root, "SPY")
    v86, when86 = w.net_share(pos, (w.VIX,))
    rows = w.rows_for([spy], when86, w.W86_FIRST, w.W86_LAST)
    ms = np.array(sorted(rows))
    y = np.array([rows[int(m)][0] for m in ms])
    z = np.column_stack([np.ones(len(ms))] + [[rows[int(m)][1][k] for m in ms] for k in w.CTRL])
    g0 = max(int(ms.min()) - max(SHIFTS_W) - 52, min(v86))
    d = Design(
        "D86", ms, y, z, 4, SHIFTS_W, wk(date(2009, 1, 1)), wk(date(2013, 12, 31)),
        0.966, 0.01, 1, g0, 13, "D86",
    )  # fmt: skip
    return d, v86


def design_d58() -> tuple[Design, dict[int, float]]:  # pragma: no cover - needs the cache
    import gatenull6

    des, x = gatenull6.load_design()
    rows = [des.dates[i] for i in des.row_idx]
    c = np.array([wk(r) for r in rows])
    dose = {wk(dd): v for dd, v in x.items()}
    if len(dose) != len(x):
        raise ValueError("W58 dose: more than one date per week")
    d = Design(
        "D58", c, des.y, des.z, 4, SHIFTS_W, wk(date(2009, 1, 1)), wk(date(2013, 12, 31)),
        0.68, 0.01, -1, int(c.min()) - max(SHIFTS_W) - 52, 13, "D58",
    )  # fmt: skip
    return d, dose


def design_d46() -> tuple[Design, dict[int, float]]:  # pragma: no cover - needs the cache
    import gatenull4

    oc = gatenull4.real_outcome(12)
    g = {x.gid: x for x in gatenull4.load_gates()}["W46"]
    d = Design(
        "D46", oc.months, oc.y, oc.z, oc.lags, SHIFTS_M, mi(2009, 1), mi(2013, 12),
        0.98, 0.05, -1, int(oc.months.min()) - max(SHIFTS_M) - 52, 24, "D46",
    )  # fmt: skip
    return d, dict(g.dose)


def load(name: str) -> tuple[Design, dict[int, float]]:  # pragma: no cover - needs the cache
    base = {"D86": design_d86, "D58": design_d58, "D46": design_d46}[name.rstrip("f")]
    d, dose = base()
    return (flat(d) if name.endswith("f") else d), dose


# ------------------------------------------------------------------ dose cells


def ar1(rng: np.random.Generator, n: int, s: int, phi: float) -> np.ndarray:
    out = np.empty((n, s))
    out[0] = rng.standard_normal(s)
    eps = rng.standard_normal((n, s)) * math.sqrt(1 - phi * phi)
    for i in range(1, n):
        out[i] = phi * out[i - 1] + eps[i]
    return out


def grid_dose(dose: Mapping[int, float], g0: int, g1: int) -> np.ndarray:
    keys = sorted(dose)
    out = np.empty(g1 - g0 + 1)
    last = dose[keys[0]]
    for i, g in enumerate(range(g0, g1 + 1)):
        last = dose.get(g, last)
        out[i] = last
    return out


def cell_doses(
    d: Design, cell: str, rng: np.random.Generator, s: int, real: np.ndarray | None
) -> np.ndarray:
    grid = np.arange(d.g0, d.g0 + d.n_grid)
    if cell == "R":
        if real is None:
            raise ValueError("cell R needs the real dose")
        from gatenull6 import iaaft_batch

        x, _ = iaaft_batch(rng, real[:, None], s)
        out: np.ndarray = x[:, 0, :]
        return out
    x = ar1(rng, d.n_grid, s, d.phi)
    if cell in ("S", "PS-", "PS+"):
        x += np.where(grid >= d.cut, -1.0, 0.0)[:, None]
    elif cell == "D":
        x += np.where((grid >= d.cut) & (grid <= d.dip_end), -1.0, 0.0)[:, None]
    return x


def sims_of(cell: str) -> int:
    return 500 if cell.startswith("P") else 1000


# ------------------------------------------------------------------ one cell


def run_cell(
    d: Design, cell: str, real: np.ndarray | None, L: int, parts: Sequence[str]
) -> dict[str, np.ndarray]:
    """Per sim: true t, true t with the dummy, (s, 40) F0 / F2 / B placebo t, and (s, 399)
    null t under BP and SB. The doses depend only on (base design, cell), so D46 and D46f (and
    every L) see the same doses."""
    base = d.seed_name or d.name
    rng = np.random.default_rng([SEED, sum(map(ord, base)), sum(map(ord, cell))])
    sims = sims_of(cell)
    ri = d.c - d.g0
    ix = {f: family_index(d.c, f, d.shifts, d.cut) - d.g0 for f in FAMS}
    zb = np.column_stack([d.z, (d.c >= d.cut).astype(float)])
    acc: dict[str, list[np.ndarray]] = {k: [] for k in ("t", "tB", *FAMS, "BP", "SB")}
    k = len(d.shifts)
    for grp in range(math.ceil(sims / GROUP)):
        s = min(GROUP, sims - grp * GROUP)
        x = cell_doses(d, cell, rng, s, real)
        xr = x[ri]
        if cell.startswith("P"):
            sg = -1 if cell.endswith("-") else 1
            xs = (xr - xr.mean(axis=0)) / xr.std(axis=0)
            beta = sg * math.sqrt(d.r2 / (1 - d.r2)) * float(d.y.std())
            ys = d.y[:, None] + beta * xs
        else:
            ys = np.repeat(d.y[:, None], s, axis=1)
        acc["t"].append(nw_t_cols(ys, d.z, xr, d.c, d.lags)[1])
        if "fam" in parts:
            for f, zz in (("F0", d.z), ("F2", d.z), ("B", zb)):
                cols = np.stack([x[ix[f][j]] for j in range(k)], axis=2)  # (rows, s, K)
                yrep = np.repeat(ys, k, axis=1)
                t = nw_t_cols(yrep, zz, cols.reshape(len(ri), s * k), d.c, d.lags)[1]
                acc[f].append(t.reshape(s, k))
            acc["tB"].append(nw_t_cols(ys, zb, xr, d.c, d.lags)[1])
        for kind in ("BP", "SB"):
            if kind in parts:
                r2 = np.random.default_rng([SEED, sum(map(ord, base)), sum(map(ord, cell)), L,
                                            1 if kind == "BP" else 2, grp])  # fmt: skip
                acc[kind].append(tnull(ys, d.z, xr, d.c, d.lags, d.cut, L, r2, kind=kind))
    return {kk: np.concatenate(v) for kk, v in acc.items() if v}


# ------------------------------------------------------------------ rules


def rule_rates(r: Mapping[str, np.ndarray]) -> dict[str, tuple[float, float]]:
    """False-pass (or pass) rate in % on sign -1 and +1 for every rule present."""
    t0 = r["t"]
    out: dict[str, tuple[float, float]] = {}

    def pct(m: np.ndarray) -> float:
        return float(100 * m.mean())

    def both(fn: object) -> tuple[float, float]:
        return (pct(fn(-1)), pct(fn(1)))  # type: ignore[operator]

    if "F0" in r:
        f0 = r["F0"]
        out["SQ"] = both(lambda s: (s * t0 >= 2) & (rank_pred(t0, f0, s) <= 2))
        out["F2"] = both(lambda s: (s * t0 >= 2) & (rank_pred(t0, r["F2"], s) <= 2))
        out["B"] = both(lambda s: (s * r["tB"] >= 2) & (rank_pred(r["tB"], r["B"], s) <= 2))
    for kind in ("BP", "SB"):
        if kind not in r:
            continue
        nl = r[kind]
        out[f"TN {kind}"] = both(lambda s, nl=nl: tn_count(t0, nl, s) <= ALPHA_COUNT)
        out[f"TN+t {kind}"] = both(
            lambda s, nl=nl: (tn_count(t0, nl, s) <= ALPHA_COUNT) & (s * t0 >= 2)
        )
        if "F0" in r:
            out[f"TN+F0 {kind}"] = both(
                lambda s, nl=nl: (
                    (tn_count(t0, nl, s) <= ALPHA_COUNT) & (rank_pred(t0, r["F0"], s) <= 2)
                )
            )
    return out


def null_centre(r: Mapping[str, np.ndarray], kind: str = "BP") -> tuple[float, float, float]:
    """Mean of the true t, mean of the null's median, mean null SD."""
    nl = r[kind]
    return (
        float(r["t"].mean()),
        float(np.median(nl, axis=1).mean()),
        float(nl.std(axis=1, ddof=1).mean()),
    )


# ------------------------------------------------------------------ driver with checkpoints


def ckpt_dir() -> Path:
    p = Path(os.environ["REGIME_NULL_2_CKPT"])
    p.mkdir(parents=True, exist_ok=True)
    return p


DESIGNS = ("D86", "D58", "D46", "D46f", "D86f")


def sens_lengths(L: int) -> tuple[int, int]:
    return (7, 26) if L == 13 else (12, 48)


def run_design(name: str) -> None:  # pragma: no cover - needs the cache
    import time

    d, dose = load(name)
    real = grid_dose(dose, d.g0, int(d.c.max())) if name.startswith("D86") else None
    jobs: list[tuple[str, int, tuple[str, ...]]] = []
    cells = ["G", "S", "D"] + (["R"] if name.startswith("D86") else []) + ["P-", "P+"]
    if name.startswith("D46"):
        cells += ["PS-", "PS+"]
    jobs += [(c, d.L, ("fam", "BP", "SB")) for c in cells]
    if name in ("D86", "D46"):
        jobs += [(c, ll, ("BP",)) for ll in sens_lengths(d.L) for c in ("G", "S")]
    for cell, L, parts in jobs:
        f = ckpt_dir() / f"{name}-{cell}-L{L}.npz"
        if f.exists():
            continue
        t1 = time.time()
        r = run_cell(d, cell, real, L, parts)
        np.savez(f, **r)
        print(name, cell, L, f"{time.time() - t1:.0f}s", rule_rates(r), flush=True)


def get(name: str, cell: str, L: int) -> dict[str, np.ndarray] | None:
    f = ckpt_dir() / f"{name}-{cell}-L{L}.npz"
    if not f.exists():
        return None
    with np.load(f) as z:
        return {k: z[k] for k in z.files}


BASE_L = {"D86": 13, "D58": 13, "D46": 24, "D46f": 24, "D86f": 13}
RULES = ("SQ", "F2", "B", "TN BP", "TN+t BP", "TN+F0 BP", "TN SB", "TN+t SB", "TN+F0 SB")


def sim_report() -> str:  # pragma: no cover - needs the checkpoints
    lines = [
        "# regime-null-2: planted nulls and power for the within-regime t-null",
        "",
        "Card: `research/cards/regime-null-2.md`. Code: `research/lib/regimenull2.py`.",
        f"Seed {SEED}; {B_DRAWS} null draws per group of {GROUP} sims. Rates in %, b < 0 / b > 0.",
        "SQ: s t >= 2 and rank <= 2 of 41 among the shifted calendars (status quo, single form);",
        "F2, B: regime-null-1's (single form). TN: p <= 2/41 against the t-null (BP block",
        "permutation, primary; SB stationary bootstrap); TN+t: and s t >= 2; TN+F0: and the",
        "shifted rank <= 2. Power rows (P, PS): pass rate on the planted sign.",
        "",
    ]
    for name in DESIGNS:
        L = BASE_L[name]
        lines += [
            f"## {name} (L = {L})",
            "",
            "| Cell | " + " | ".join(RULES) + " | mean t | BP null median | BP null SD |",
            "|---|" + "---|" * len(RULES) + "---:|---:|---:|",
        ]
        power: dict[str, dict[str, float]] = {}
        for cell in ("G", "S", "D", "R", "P-", "P+", "PS-", "PS+"):
            r = get(name, cell, L)
            if r is None:
                continue
            rr = rule_rates(r)
            mt, mc, sd = null_centre(r)
            if cell.startswith("P"):
                lab = cell[:-1]
                for rule in RULES:
                    v = rr[rule][0] if cell.endswith("-") else rr[rule][1]
                    power.setdefault(lab, {}).setdefault(rule, 0.0)
                    power[lab][rule] += v / 2
                cells = [f"{rr[q][0 if cell.endswith('-') else 1]:.1f}" for q in RULES]
            else:
                cells = [f"{rr[q][0]:.1f} / {rr[q][1]:.1f}" for q in RULES]
            lines.append(
                f"| {cell} | " + " | ".join(cells) + f" | {mt:+.2f} | {mc:+.2f} | {sd:.2f} |"
            )
        for lab, pw in power.items():
            lines.append(
                f"| {lab} mean | " + " | ".join(f"**{pw[q]:.1f}**" for q in RULES) + " | | | |"
            )
        lines.append("")
        if name in ("D86", "D46"):
            lines += ["Block-length sensitivity (TN BP, b < 0 / b > 0):", ""]
            for ll in (sens_lengths(L)[0], L, sens_lengths(L)[1]):
                vals = []
                for cell in ("G", "S"):
                    r = get(name, cell, ll)
                    if r is not None:
                        a, b = rule_rates(r)["TN BP"]
                        vals.append(f"{cell} {a:.1f} / {b:.1f}")
                lines.append(f"- L = {ll}: " + "; ".join(vals))
            lines.append("")
    return "\n".join(lines)


# ------------------------------------------------------------------ Part C (descriptive)


def real_report() -> str:  # pragma: no cover - needs the cache
    import gatenull4

    lines = [
        "# regime-null-2, Part C: the real W86, W58, W46 against the t-null (descriptive)",
        "",
        "No verdict changes, no re-score. BP null, 1,999 draws, the design's block length; rows",
        "with a missing dose dropped as in the gates. p on the gate's predicted sign.",
        "",
        "| Gate | rows | true t | null median | null 5% / 95% | p (predicted sign) |",
        "|---|---:|---:|---:|---|---:|",
    ]
    for name, gid in (("D86", "W86"), ("D58", "W58"), ("D46", "W46")):
        d, dose = load(name)
        if gid == "W46":
            g = {x.gid: x for x in gatenull4.load_gates()}["W46"]
            c, y, z, lags = g.months, g.y, g.z, g.lags
        else:
            c, y, z, lags = d.c, d.y, d.z, d.lags
        x = np.array([dose.get(int(i), math.nan) for i in c])
        ok = ~np.isnan(x)
        c, y, z, x = c[ok], y[ok], z[ok], x[ok]
        t0 = nw_t_cols(y, z, x[:, None], c, lags)[1]
        rng = np.random.default_rng([SEED, sum(map(ord, gid))])
        nl = tnull(y, z, x[:, None], c, lags, d.cut, d.L, rng, draws=1999)[0]
        cnt = int((d.sign * nl >= d.sign * t0[0]).sum())
        lines.append(
            f"| {gid} | {len(c)} | {t0[0]:+.2f} | {np.median(nl):+.2f} | "
            f"{np.quantile(nl, 0.05):+.2f} / {np.quantile(nl, 0.95):+.2f} | "
            f"{(1 + cnt) / 2000:.3f} |"
        )
    return "\n".join(lines)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if not argv:
        raise SystemExit("usage: regimenull2.py sim [designs] | report | real")
    RESULTS.mkdir(exist_ok=True)
    if argv[0] == "sim":
        for name in argv[1:] or DESIGNS:
            run_design(name)
    elif argv[0] == "report":
        text = sim_report()
        (RESULTS / "regime-null-2-sim.md").write_text(text + "\n")
        print(text)
    elif argv[0] == "real":
        text = real_report()
        (RESULTS / "regime-null-2-real.md").write_text(text + "\n")
        print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
