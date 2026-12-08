"""Lane regime-null-5 (card research/cards/regime-null-5.md, pushed before any number).

Settles regime-null-4's proposal (b) = SQ-both and not (STEP and FLAG) before adoption:

1. a second seed (7501) for M44 and M49 (W44's and W49's real rows), pooled with
   regime-null-4's seed-7401 checkpoints (6,000 sims per null cell, 2,000 per power sign);
2. (b) sized on the unsized members: D88 (W88's weekly rows), M43 (W43), M72 (W72), M77 (W77)
   and M79J (W79's JP leg); D86 / D86f (W86's weekly rows, regime-null-3's designs) and W79's US
   leg are reported but sit outside the class (fewer than 24 rows before 2009: (b) = SQ-both);
3. the adoption rule fixed on the card, read on the pooled seeds across the sized class.

K (regime-null-4's (a)) is not re-run: no within-regime t-null here (it is not a candidate).
The per-sim machinery is regime-null-4's (`regimenull4.run_cell`) without the BP draws, which
use their own generator, so the main random stream is unchanged.

    uv run python -I research/lib/regimenull5.py facts             # design facts (rows, sides)
    uv run python -I research/lib/regimenull5.py sim [design ...]  # needs the cache
    uv run python -I research/lib/regimenull5.py report            # tables from checkpoints

Checkpoints (one .npz per design and cell) go to $REGIME_NULL_5_CKPT; regime-null-4's are read
from $REGIME_NULL_4_CKPT. Cached files are untrusted: run with `python -I`. No FRED-origin file
is read (fred-exit-1): W48 / M48 and W36 are not loaded.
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
import regimenull4 as r4  # noqa: E402
from gatenull4 import nw_t_cols  # noqa: E402

RESULTS = HERE.parent / "results"
SEED = 7501
OLD_SEED = 7401
GROUP = 100
SIZE_LINE = r4.SIZE_LINE
POWER_LINE = r4.POWER_LINE
# design -> (gate, phi = the gate's recorded dose acf1, power R2)
NEW_M = {
    "M43": ("W43", 0.94, 0.02),
    "M72": ("W72", 0.96, 0.02),
    "M77": ("W77", 0.939, 0.05),
    "M79J": ("W79 JP", 0.976, 0.05),
}
RN4_M = {"M44": ("W44", 0.969, 0.02), "M49": ("W49", 0.991, 0.05)}
DESIGNS = ("M44", "M49", "D88", "M43", "M72", "M77", "M79J")
NO_R = ("M72", "M77", "M79J")  # the real dose starts after the grid start: no R cell
POOLED = ("M44", "M49")  # seeds 7401 + 7501
OLD_ONLY = ("D46", "D46f", "M47")  # regime-null-4's seed 7401, read from its checkpoints
OUTSIDE = ("D86", "D86f")  # 13 rows before 2009: (b) = SQ-both; regime-null-3's rates, not re-run
CELLS = r4.CELLS
NULL_CELLS = r4.NULL_CELLS
SHOW = ("SQ-both", "B", "B-flag")


# ------------------------------------------------------------------ rules (regime-null-4's)


def masks(r: Mapping[str, np.ndarray], sign: int, c: np.ndarray, cut: int, window: int
          ) -> dict[str, np.ndarray]:  # fmt: skip
    """regime-null-4's masks without the t-null (K is not a candidate here): SQ-both, (b) and
    the shown flag-only variant, plus the STEP / FLAG firing masks."""
    rr = dict(r)
    if "BP" not in rr:
        rr["BP"] = np.zeros((len(rr["t"]), 0))
    m = r4.masks(rr, sign, c, cut, window)
    return {k: m[k] for k in ("SQ-both", "B", "B-flag", "STEP", "FLAG", "STEP&FLAG")}


def rates(r: Mapping[str, np.ndarray], c: np.ndarray, cut: int, window: int
          ) -> dict[str, tuple[float, float]]:  # fmt: skip
    mn, mp = masks(r, -1, c, cut, window), masks(r, 1, c, cut, window)
    return {k: (float(100 * mn[k].mean()), float(100 * mp[k].mean())) for k in mn}


def pool(parts: Sequence[Mapping[str, np.ndarray]]) -> dict[str, np.ndarray]:
    """Concatenate the per-sim arrays of several seeds (keys common to all parts; BP dropped)."""
    keys = [k for k in parts[0] if k != "BP" and all(k in p for p in parts)]
    return {k: np.concatenate([p[k] for p in parts]) for k in keys}


def verdict(
    size: Mapping[tuple[str, str], Mapping[str, tuple[float, float]]],
    power: Mapping[str, Mapping[str, float]],
) -> list[str]:
    """The card's adoption rule (section 4) on point estimates over the designs given."""
    over = [
        f"{dn} {cl} {'b<0' if i == 0 else 'b>0'} {rr['B'][i]:.1f}"
        for (dn, cl), rr in size.items()
        for i in (0, 1)
        if rr["B"][i] > SIZE_LINE
    ]
    cost = {dn: pw["SQ-both"] - pw["B"] for dn, pw in power.items()}
    short = [f"{dn} -{v:.1f}" for dn, v in cost.items() if v > POWER_LINE]
    big = max(size.items(), key=lambda kv: max(kv[1]["B"]))
    worst = max(cost.items(), key=lambda kv: kv[1])
    ok = not over and not short
    return [
        f"- size: largest (b) rate {max(big[1]['B']):.1f}% ({big[0][0]} {big[0][1]}); "
        + ("met" if not over else "FAILED: " + "; ".join(over)),
        f"- power: largest (b) cost {worst[1]:.1f} points ({worst[0]}); "
        + ("met" if not short else "FAILED: " + "; ".join(short)),
        "- **Adoption rule: " + ("both lines hold: (b) qualifies for adoption" if ok
                                 else "a line fails: (b) is not adopted") + ".**",
    ]  # fmt: skip


# ------------------------------------------------------------------ designs (FRED-free)


def _design(name: str, c: np.ndarray, y: np.ndarray, z: np.ndarray, lags: int, phi: float,
            rsq: float, sign: int) -> r2.Design:  # fmt: skip
    return r2.Design(
        name, c, y, z, lags, r2.SHIFTS_M, r2.mi(2009, 1), r2.mi(2013, 12),
        phi, rsq, sign, int(c.min()) - max(r2.SHIFTS_M) - 52, 24, name,
    )  # fmt: skip


def _rows_z(rows: Mapping[int, tuple[float, Mapping[str, float]]], dose: Mapping[int, float],
            ctrl: Sequence[str]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:  # fmt: skip
    ms = np.array(sorted(m for m in rows if m in dose and not math.isnan(dose[m])))
    y = np.array([rows[int(m)][0] for m in ms])
    z = np.column_stack([np.ones(len(ms))] + [[rows[int(m)][1][k] for m in ms] for k in ctrl])
    return ms, y, z


def load_m44_m49(name: str) -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - cache
    """W44's or W49's rows as `gatenull4.load_gates` builds them, without loading W48 (FRED
    origin) or W36."""
    import zipfile

    import long_x
    import wide27
    import wide28
    import wide29
    import wide30
    import wide31

    from grimstrade.cache import cache_root

    root = cache_root()
    mkt, daily = wide31._load_returns(root)
    gid, phi, rsq = RN4_M[name]
    if name == "M44":
        vs = wide27.parse_vintages(long_x.xlsx_rows(root / wide27.EMPLOY, "employ"))
        zf = zipfile.ZipFile(root / wide27.FACTORS)
        m27 = wide27.parse_factors(zf.read(zf.namelist()[0]).decode("latin-1"))
        dose = wide27.dose_series(vs)
        spec: object = wide27.Spec()
        rows = {m: r for m, r in wide27.build(vs, m27, spec).items() if m in dose}
        sign = 1
    else:
        dose = wide30.reindex(wide29.heat(wide31.births(wide31._fdic(root))), 3)
        spec = wide28.Spec(h=12, lags=12, first=r2.mi(1991, 1) + 3, last=r2.mi(2024, 6) + 3)
        rows = {m: r for m, r in wide28.build(mkt, daily, spec).items() if m in dose}
        sign = -1
    c, y, z = _rows_z(rows, dose, spec.ctrl)  # type: ignore[attr-defined]
    return _design(name, c, y, z, spec.lags, phi, rsq, sign), dict(dose)  # type: ignore[attr-defined]


def load_m43() -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - needs the cache
    """W43: Food (VW) minus 60-month beta x market over m+2 .. m+4 on -PDSI (Corn Belt),
    intercept only, NW 3, dose months 1960-01 .. 2025-07 (wide26.gate)."""
    import wide26

    data = wide26.load()
    dose: dict[int, float] = data["d361"]  # type: ignore[assignment]
    y = wide26.ys(data["Food_vw"], data["mkt"], wide26.GATE)  # type: ignore[arg-type]
    ms = np.array([m for m in wide26.months(wide26.GATE) if m in dose and m in y])
    yy = np.array([y[int(m)] for m in ms])
    _, phi, rsq = NEW_M["M43"]
    return _design("M43", ms, yy, np.ones((len(ms), 1)), 3, phi, rsq, -1), dict(dose)


def load_m72() -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - needs the cache
    """W72: WTI futures excess over m+2 .. m+4 on the crude-stock dose, controls c12, c1, rv,
    NW 3, rows 1996-03 .. 2023-11 (wide44)."""
    import wide44

    from grimstrade.cache import cache_root

    os.environ.setdefault("GRIMSTRADE_CACHE", str(cache_root()))
    ret, _basis, _stocks, dose, _days = wide44.load("crude")
    spec = wide44.Spec()
    c, y, z = _rows_z(wide44.build(ret, spec), dose, spec.ctrl)
    _, phi, rsq = NEW_M["M72"]
    return _design("M72", c, y, z, spec.lags, phi, rsq, -1), dict(dose)


def load_m77() -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - needs the cache
    """W77: French market m+2 .. m+13 on employment turnover, controls c12, c1, rv, NW 12,
    rows 1954-01 .. 2024-09 (wide48)."""
    import wide28
    import wide48

    emp, mkt, daily = wide48.load()
    dose = wide48.dose_from(wide48.turnover(wide48.shares(emp, wide48.SECTORS)))
    spec = wide48.SPEC
    c, y, z = _rows_z(wide28.build(mkt, daily, spec), dose, spec.ctrl)
    _, phi, rsq = NEW_M["M77"]
    return _design("M77", c, y, z, spec.lags, phi, rsq, 1), dict(dose)


def load_m79(leg: str = "JP") -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - cache
    """W79's leg: 12-month 10-year zero excess (m+2 .. m+13) on the 10y - 1y spread,
    intercept only, NW 18 (spreadunseen1)."""
    import spreadunseen1 as su

    cty = su.build(leg, su.jp_curve() if leg == "JP" else su.us_curve())
    c = np.array(cty.rows)
    y = np.array([cty.y[m] for m in cty.rows])
    name = "M79J" if leg == "JP" else "M79U"
    _, phi, rsq = NEW_M["M79J"] if leg == "JP" else ("W79 US", 0.917, 0.05)
    return _design(name, c, y, np.ones((len(c), 1)), su.LAGS, phi, rsq, su.SIGN), dict(cty.dose)


def load(name: str) -> tuple[r2.Design, dict[int, float]]:  # pragma: no cover - needs the cache
    if name in RN4_M:
        return load_m44_m49(name)
    if name in ("D86", "D86f", "D88"):
        return r3.load(name)
    if name == "M79U":
        return load_m79("US")
    loaders = {"M43": load_m43, "M72": load_m72, "M77": load_m77, "M79J": load_m79}
    return loaders[name]()


def facts(names: Sequence[str]) -> str:  # pragma: no cover - needs the cache
    """Design facts the card may read: rows, span, rows each side of 2009-01, NW lags, the
    dose's lag-1 acf on the rows, the grid start against the dose's first value."""
    out = ["| Design | rows | span | pre / post 2009 | lags | controls | acf1 (rows) | "
           "grid start before dose start |", "|---|---:|---|---|---:|---:|---:|---:|"]  # fmt: skip
    for n in names:
        d, dose = load(n)
        pre, post = r4.sides(d.c, d.cut)
        x = np.array([dose.get(int(m), math.nan) for m in d.c])
        x = x[~np.isnan(x)]
        a = float(np.corrcoef(x[:-1], x[1:])[0, 1])
        gap = max(0, min(dose) - d.g0)
        weekly = d.shifts == r2.SHIFTS_W
        span = (f"wk {int(d.c.min())}..{int(d.c.max())}" if weekly else
                f"{d.c.min() // 12}-{d.c.min() % 12 + 1:02d}..{d.c.max() // 12}-"
                f"{d.c.max() % 12 + 1:02d}")  # fmt: skip
        out.append(f"| {n} | {len(d.c)} | {span} | {pre} / {post} | {d.lags} | "
                   f"{d.z.shape[1] - 1} | {a:.3f} | {gap} |")  # fmt: skip
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------ one cell


def run_cell(d: r2.Design, cell: str, real: np.ndarray | None, seed: int = SEED
             ) -> dict[str, np.ndarray]:  # fmt: skip
    """`regimenull4.run_cell` on `seed` without the BP t-null draws (their generator is
    separate, so the doses, planted effects and placebo legs are the same stream)."""
    from gatenull6 import iaaft_batch

    base = d.seed_name or d.name
    rng = np.random.default_rng([seed, sum(map(ord, base)), sum(map(ord, cell))])
    sims = r4.sims_of(cell)
    ri = d.c - d.g0
    f0 = r2.family_index(d.c, "F0", d.shifts, d.cut) - d.g0
    post = d.c >= d.cut
    k = len(d.shifts)
    keys = ("t", "F0", "PH", "IA", "acf1", "egap", "dx", "dy", "brk")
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
        acc["dx"].append(r4.delta_cols(xr, post))
        acc["dy"].append(r4.delta_cols(ys, post))
        acc["brk"].append(r4.ls_break(xr))
    return {q: np.concatenate(v) for q, v in acc.items()}


# ------------------------------------------------------------------ driver with checkpoints


def ckpt_dir(var: str = "REGIME_NULL_5_CKPT") -> Path:
    p = Path(os.environ[var])
    p.mkdir(parents=True, exist_ok=True)
    return p


def run_design(name: str) -> None:  # pragma: no cover - needs the cache
    import time

    d, dose = load(name)
    real = r2.grid_dose(dose, d.g0, int(d.c.max()))
    for cell in CELLS:
        f = ckpt_dir() / f"{name}-{cell}.npz"
        if f.exists() or (cell == "R" and name in NO_R):
            continue
        t1 = time.time()
        r = run_cell(d, cell, real)
        np.savez(f, **r)  # type: ignore[arg-type]
        print(name, cell, f"{time.time() - t1:.0f}s", flush=True)


def get(name: str, cell: str, var: str = "REGIME_NULL_5_CKPT") -> dict[str, np.ndarray] | None:
    f = ckpt_dir(var) / f"{name}-{cell}.npz"
    if not f.exists():
        return None
    with np.load(f) as z:
        return {k: z[k] for k in z.files if k != "BP"}


def cell_arrays(name: str, cell: str, which: str) -> dict[str, np.ndarray] | None:
    """which: 'new' (seed 7501), 'old' (7401, regime-null-4) or 'pooled' (both)."""
    new = get(name, cell)
    old = get(name, cell, "REGIME_NULL_4_CKPT") if name in (*POOLED, *OLD_ONLY) else None
    if which == "new":
        return new
    if which == "old":
        return old
    parts = [p for p in (old, new) if p is not None]
    return pool(parts) if parts else None


def sim_report() -> str:  # pragma: no cover - needs the checkpoints
    lines = [
        "# regime-null-5: (b) on a second seed, the unsized class members, the pooled rule",
        "",
        "Card: `research/cards/regime-null-5.md`. Code: `research/lib/regimenull5.py`.",
        f"Seeds {SEED} (this lane) and {OLD_SEED} (regime-null-4's checkpoints). 3,000 sims per",
        "null cell and 1,000 per power sign per seed. Rates in %, b < 0 / b > 0 (power cells: the",
        "planted sign). SQ-both: the status-quo rule; B = (b): SQ-both and not (STEP and FLAG);",
        "B-flag (shown): SQ-both and not FLAG. STEP / FLAG / S&F: firing rates.",
        "",
    ]
    size: dict[tuple[str, str], dict[str, tuple[float, float]]] = {}
    power: dict[str, dict[str, float]] = {}
    pspow: dict[str, dict[str, float]] = {}
    per_seed: list[str] = []
    order = (*OLD_ONLY, *POOLED, "D88", "M43", "M72", "M77", "M79J")
    for name in order:
        which = "old" if name in OLD_ONLY else ("pooled" if name in POOLED else "new")
        d, _ = load(name) if name not in OLD_ONLY else r4.load(name)
        c, cut, win = d.c, d.cut, r4.window_of(d)
        lab = {"old": f"seed {OLD_SEED}", "pooled": f"seeds {OLD_SEED} + {SEED}",
               "new": f"seed {SEED}"}[which]  # fmt: skip
        lines += [
            f"## {name} ({lab}; rows {len(c)}, pre / post 2009 {r4.sides(c, cut)})",
            "",
            "| Cell | n | " + " | ".join(SHOW) + " | STEP | FLAG | S&F | mean dx | mean dy |",
            "|---|---:|" + "---|" * len(SHOW) + "---|---|---|---:|---:|",
        ]
        for cell in CELLS:
            r = cell_arrays(name, cell, which)
            if r is None:
                continue
            rr = rates(r, c, cut, win)
            n = len(r["t"])
            if cell.startswith("P"):
                i = 0 if cell.endswith("-") else 1
                cs = [f"{rr[q][i]:.1f}" for q in SHOW]
                tgt = power if cell in ("P-", "P+") else pspow
                for q in SHOW:
                    tgt.setdefault(name, {}).setdefault(q, 0.0)
                    tgt[name][q] += rr[q][i] / 2
                fire = [f"{rr[q][i]:.0f}" for q in ("STEP", "FLAG", "STEP&FLAG")]
            else:
                size[(name, cell)] = rr
                cs = [f"{rr[q][0]:.1f} / {rr[q][1]:.1f}" for q in SHOW]
                fire = [f"{rr['STEP'][0]:.0f}"] + [
                    f"{rr[q][0]:.0f} / {rr[q][1]:.0f}" for q in ("FLAG", "STEP&FLAG")
                ]
            lines.append(
                f"| {cell} | {n} | " + " | ".join(cs) + " | " + " | ".join(fire)
                + f" | {float(r['dx'].mean()):+.2f} | {float(r['dy'].mean()):+.2f} |"
            )  # fmt: skip
            if which == "pooled":
                for w in ("old", "new"):
                    rw = cell_arrays(name, cell, w)
                    if rw is None:
                        continue
                    q = rates(rw, c, cut, win)
                    seed = OLD_SEED if w == "old" else SEED
                    if cell.startswith("P"):
                        i = 0 if cell.endswith("-") else 1
                        txt = " / ".join(f"{q[k][i]:.1f}" for k in ("SQ-both", "B"))
                    else:
                        txt = "; ".join(f"{k} {q[k][0]:.1f} / {q[k][1]:.1f}"
                                        for k in ("SQ-both", "B"))  # fmt: skip
                    per_seed.append(f"| {name} | {cell} | {seed} | {len(rw['t'])} | {txt} |")
        lines.append("")
    lines += [
        "## Per seed (M44, M49): SQ-both and (b)",
        "",
        "| Design | Cell | seed | n | rates |",
        "|---|---|---:|---:|---|",
        *per_seed,
        "",
    ]
    lines += ["## Power (mean of the planted signs, %)", "",
              "| Design | SQ-both | (b) | B-flag | (b) - SQ-both | PS: SQ-both / (b) |",
              "|---|---:|---:|---:|---:|---|"]  # fmt: skip
    for dn, pw in power.items():
        ps = pspow.get(dn, {})
        lines.append(
            f"| {dn} | {pw['SQ-both']:.1f} | {pw['B']:.1f} | {pw['B-flag']:.1f} | "
            f"{pw['B'] - pw['SQ-both']:+.1f} | {ps.get('SQ-both', math.nan):.1f} / "
            f"{ps.get('B', math.nan):.1f} |"
        )
    lines += ["", "## Largest null rates of (b) (SE at the rate)", ""]
    vals = [(rr["B"][i], dn, cl, i) for (dn, cl), rr in size.items() for i in (0, 1)
            if dn not in OUTSIDE]  # fmt: skip
    for p, dn, cl, i in sorted(vals, reverse=True)[:6]:
        n = 6000 if dn in POOLED else 3000
        lines.append(f"- {dn} {cl} {'b<0' if i == 0 else 'b>0'} {p:.1f} (n {n}, SE "
                     f"{r3.se(p, n):.2f})")  # fmt: skip
    cls = {k: v for k, v in size.items() if k[0] not in OUTSIDE}
    cpw = {k: v for k, v in power.items() if k not in OUTSIDE}
    lines += [
        "",
        "## Adoption rule (card, section 4), sized class without M48",
        "",
        *verdict(cls, cpw),
        "",
        "M48 (W48's rows; FRED-origin inputs, not re-run) enters the rule as recorded by",
        "regime-null-4 (seed 7401): (b) largest null rate 4.3%, power cost 4.1 points.",
        "",
    ]
    sq_over = [f"{dn} {cl} {'b<0' if i == 0 else 'b>0'} {rr['SQ-both'][i]:.1f}"
               for (dn, cl), rr in size.items() for i in (0, 1)
               if rr["SQ-both"][i] > SIZE_LINE]  # fmt: skip
    lines += ["Status quo (SQ-both) over the line: " + ("; ".join(sq_over) or "none"), ""]
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if not argv:
        raise SystemExit("usage: regimenull5.py facts | sim [designs] | report")
    if argv[0] == "facts":
        print(facts(argv[1:] or (*DESIGNS, "M79U")))
    elif argv[0] == "sim":
        for name in argv[1:] or DESIGNS:
            run_design(name)
    elif argv[0] == "report":
        RESULTS.mkdir(exist_ok=True)
        text = sim_report()
        (RESULTS / "regime-null-5-sim.md").write_text(text)
        print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
