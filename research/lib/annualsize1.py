"""Lane annual-size-1 (card research/cards/annual-size-1.md, pushed before any number).

Size and power of the pre-1939 JST world gate rules (NW t; outcome-forward shifted calendars,
wide-41's variant; IAAFT surrogates; both; the status-quo acf rule) for persistent annual doses
on W68's and W69's real outcome designs. Doses are synthetic (AR(1), with or without a pre-war /
interwar step) or IAAFT surrogates of the real gate-span doses (random timing). No real dose is
fitted against the real outcome at the real alignment.

    uv run python -I research/lib/annualsize1.py check   # rebuild the designs, counts only
    uv run python -I research/lib/annualsize1.py sim     # all cells -> results/annual-size-1.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import gatenull2  # noqa: E402
import gatenull4  # noqa: E402

RESULTS = HERE.parent / "results"
SHIFTS = tuple(range(3, 43))
N_SURR = 40
HORIZON = 2
LAGS = 3
LAST_DOSE = 1976  # 1934 + 42: the last dose year a forward calendar's planted outcome needs
STEP_YEAR = 1914
ACF_LINE = 0.8
PHIS = (0.70, 0.80, 0.90, 0.95)
STEPS = (0.0, 1.5)
SIZES = (1.0, 2.0)
N_NULL = 2000
N_POWER = 1000
SEED = 4310
LINE = 7.3  # gate-null-2's mis-size line (percent)

Series = dict[int, float]


@dataclass
class Rows:
    """One fit's rows: dose years t, NW periods (t + k), outcome, design [controls, 1]."""

    k: int
    t: np.ndarray
    period: np.ndarray
    y: np.ndarray
    z: np.ndarray


@dataclass
class Design:
    name: str
    sign: int  # the gate's predicted sign
    gate: tuple[int, int]
    est: float  # the gate's own b x SD(B): log points a year per dose SD
    true: Rows
    fwd: list[Rows]


def fit_rows(years: Sequence[int], out: Mapping[int, float], ctrl: Sequence[Mapping[int, float]],
             k: int = 0, h: int = HORIZON) -> Rows:  # fmt: skip
    """The rows `wide41.fit_forward` (via `wide36.fit`) uses for dose years `years` and shift k:
    dose(t) against out(t+k+h), controls of t+k; a row needs the outcome and every control."""
    ts, ps, ys, zs = [], [], [], []
    for t in years:
        tp = t + k
        y = out.get(tp + h)
        cs = [c.get(tp) for c in ctrl]
        if y is None or any(c is None for c in cs):
            continue
        ts.append(t)
        ps.append(tp)
        ys.append(y)
        zs.append([*(float(c) for c in cs if c is not None), 1.0])
    return Rows(k, np.array(ts, dtype=int), np.array(ps, dtype=int), np.array(ys, dtype=float),
                np.array(zs, dtype=float).reshape(len(ts), len(ctrl) + 1))  # fmt: skip


def build_design(name: str, sign: int, gate: tuple[int, int], est: float,
                 out: Mapping[int, float],
                 ctrl: Sequence[Mapping[int, float]]) -> Design:  # fmt: skip
    years = list(range(gate[0], gate[1] + 1))
    return Design(name, sign, gate, est, fit_rows(years, out, ctrl),
                  [fit_rows(years, out, ctrl, k) for k in SHIFTS])  # fmt: skip


def t_stats(r: Rows, x: np.ndarray, g0: int, y: np.ndarray | None = None) -> np.ndarray:
    """NW t of every column of the dose matrix x (rows = dose years from g0) on r's rows;
    y (rows, columns) replaces r.y when given (planted effect). NaN if too few rows."""
    if len(r.t) < r.z.shape[1] + 4:
        return np.full(x.shape[1], np.nan)
    xr = x[r.t - g0]
    _, t = gatenull4.nw_t_cols(r.y if y is None else y, r.z, xr, r.period, LAGS)
    return t


def rank(t: np.ndarray, pl: np.ndarray, sign: int) -> np.ndarray:
    """The gates' strict rank on the predicted side; NaN placebos skipped (t (S,), pl (S, K))."""
    with np.errstate(invalid="ignore"):
        beyond = pl < t[:, None] if sign < 0 else pl > t[:, None]
    out: np.ndarray = 1 + beyond.sum(axis=1)
    return out


def acf1_rows(x: np.ndarray) -> np.ndarray:
    """Pearson corr of (x[i-1], x[i]) per column (as `wide36.acf1` on a contiguous span)."""
    a, b = x[1:], x[:-1]
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    out: np.ndarray = (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))
    return out


def ar1_step(rng: np.random.Generator, years: np.ndarray, s: int, phi: float,
             step: float) -> np.ndarray:  # fmt: skip
    """(len(years), s) unit-SD stationary AR(1) paths plus `step` on years >= STEP_YEAR."""
    x = gatenull4.ar1_paths(rng, len(years), s, phi)
    out: np.ndarray = x + step * (years >= STEP_YEAR)[:, None]
    return out


def iaaft_batch(rng: np.random.Generator, x: np.ndarray, m: int = N_SURR) -> np.ndarray:
    """(n, s) -> (n, s * m): m IAAFT surrogates of each column, column-major by draw."""
    return np.concatenate([gatenull2.iaaft_surrogates(rng, x[:, j], m) for j in range(x.shape[1])],
                          axis=1)  # fmt: skip


@dataclass
class Cell:
    design: str
    dose: str  # "ar" or "real"
    phi: float = math.nan
    step: float = 0.0
    size: float = 0.0  # planted effect in multiples of the gate's own estimate (0 = null)
    sims: int = N_NULL


def draw_stats(d: Design, x: np.ndarray, g0: int, rng: np.random.Generator,
               beta: float = 0.0) -> dict[str, np.ndarray]:  # fmt: skip
    """True t, forward t (S, 40), IAAFT t (S, 40), acf1 and realised step for doses x
    (rows = dose years g0.., columns = draws); beta: planted log points a year per dose SD."""
    s = x.shape[1]
    span = np.arange(d.gate[0], d.gate[1] + 1)
    xs = x[span - g0]
    mu, sd = xs.mean(axis=0), xs.std(axis=0, ddof=1)
    zst = (x - mu) / sd

    def yy(r: Rows) -> np.ndarray | None:
        if beta == 0.0:
            return None
        out: np.ndarray = r.y[:, None] + beta * zst[r.t + r.k - g0]
        return out

    t0 = t_stats(d.true, x, g0, yy(d.true))
    tf = np.column_stack([t_stats(r, x, g0, yy(r)) for r in d.fwd])
    sur = iaaft_batch(rng, xs)  # (n_span, s * 40), surrogate j of draw i at column i * 40 + j
    y0 = yy(d.true)
    ysur = None if y0 is None else np.repeat(y0, N_SURR, axis=1)
    ti = t_stats(d.true, sur, d.gate[0], ysur).reshape(s, N_SURR)
    gr = d.true.t
    pre, post = gr < STEP_YEAR, gr > STEP_YEAR
    xg = x[gr - g0]
    dstep = (xg[post].mean(axis=0) - xg[pre].mean(axis=0)) / xg.std(axis=0, ddof=1)
    return {"t0": t0, "tf": tf, "ti": ti, "acf": acf1_rows(xs), "step_sd": dstep}


def alignment(xs: np.ndarray, ref: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Post-review check (cell R leak): per column of xs (gate-span doses), the Pearson corr
    with the real dose `ref` at the real alignment, and whether the best circular shift of the
    column lies within +-2 years of the real alignment with corr > 0.8 (a near-rotation)."""
    n = len(ref)
    rc = (ref - ref.mean()) / ref.std()
    cs = []
    for k in range(n):
        v = np.roll(xs, k, axis=0)
        v = (v - v.mean(axis=0)) / v.std(axis=0)
        cs.append((v * rc[:, None]).mean(axis=0))
    c = np.array(cs)  # (n shifts, columns)
    best = c.argmax(axis=0)
    near = np.isin(best, [0, 1, 2, n - 1, n - 2]) & (c.max(axis=0) > 0.8)
    return c[0], near


def rule_rates(st: Mapping[str, np.ndarray], sign: int) -> dict[str, np.ndarray]:
    t0, tf, ti = st["t0"], st["tf"], st["ti"]
    tc = sign * t0 >= 2
    rf, ri = rank(t0, tf, sign) <= 2, rank(t0, ti, sign) <= 2
    both = tc & rf & ri
    sq = np.where(st["acf"] >= ACF_LINE, both, tc & rf)
    return {"T": tc, "F": tc & rf, "I": tc & ri, "B": both, "SQ": sq, "Fr": rf, "Ir": ri}


def run_cell(d: Design, cell: Cell, real_dose: np.ndarray | None = None,
             batch: int = 100, ref: np.ndarray | None = None) -> dict[str, float]:  # fmt: skip
    """One cell. `ref` (the real gate-span dose) only feeds the post-review alignment check;
    it never enters a fit and does not touch the random stream."""
    g0 = d.gate[0]
    years = np.arange(g0, LAST_DOSE + 1)
    rng = np.random.default_rng([SEED, int(d.name[1:]), int(cell.dose == "real"),
                                 round(0 if math.isnan(cell.phi) else cell.phi * 100),
                                 round(cell.step * 10), round(cell.size * 10)])  # fmt: skip
    beta = cell.size * d.est
    acc: dict[str, list[np.ndarray]] = {}
    done = 0
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        if cell.dose == "ar":
            x = ar1_step(rng, years, s, cell.phi, cell.step)
        else:
            assert real_dose is not None
            x = iaaft_batch(rng, real_dose[:, None], s)  # (n_span, s): random timing
        st = draw_stats(d, x, g0, rng, beta)
        if ref is not None:
            r0, near = alignment(x[np.arange(d.gate[0], d.gate[1] + 1) - g0], ref)
            acc.setdefault("_r0", []).append(r0)
            acc.setdefault("r0_abs05", []).append(np.abs(r0) > 0.5)
            acc.setdefault("r0_08", []).append(r0 > 0.8)
            acc.setdefault("nearrot", []).append(near)
        for sg in (-1, 1):
            for k, v in rule_rates(st, sg).items():
                acc.setdefault(f"{k}_{sg:+d}", []).append(v)
        acc.setdefault("T2", []).append(np.abs(st["t0"]) >= 2)
        acc.setdefault("hiacf", []).append(st["acf"] >= ACF_LINE)
        for k in ("acf", "step_sd"):
            acc.setdefault(k, []).append(st[k])
        acc.setdefault("sd_f", []).append(np.nanstd(st["tf"], axis=1, ddof=1))
        acc.setdefault("sd_i", []).append(np.nanstd(st["ti"], axis=1, ddof=1))
        acc.setdefault("med_f", []).append(np.nanmedian(st["tf"], axis=1))
        acc.setdefault("med_i", []).append(np.nanmedian(st["ti"], axis=1))
        acc.setdefault("sd_t0", []).append(st["t0"])
        done += s
    out: dict[str, float] = {"n": float(cell.sims)}
    if "_r0" in acc:
        r0 = np.concatenate(acc.pop("_r0"))
        lo = np.abs(r0) <= 0.5
        out["r0_sd"] = float(r0.std(ddof=1))
        out["corr_r0_t0"] = float(np.corrcoef(r0, np.concatenate(acc["sd_t0"]))[0, 1])
        for sg in (-1, 1):
            for k in ("F", "I", "B", "SQ"):
                v = np.concatenate(acc[f"{k}_{sg:+d}"])
                out[f"{k}_{sg:+d}_lo"] = float(100 * v[lo].mean())
                out[f"{k}_{sg:+d}_hi"] = float(100 * v[~lo].mean()) if (~lo).any() else math.nan
    for k, v in acc.items():
        a = np.concatenate(v)
        if a.dtype == bool:
            out[k] = float(100 * a.mean())
        elif k == "sd_t0":
            out[k] = float(np.std(a, ddof=1))
        else:
            out[k] = float(np.mean(a))
    return out


def se(p: float, n: float) -> float:
    return 100 * math.sqrt(max(p / 100 * (1 - p / 100), 1e-12) / n)


# --- real data (needs the cache) ---


def load() -> dict[str, dict[str, Series]]:  # pragma: no cover - needs the cache
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    names = ["tloans", "gdp", "rgdpmad", "eq_tr", "bond_tr", "bill_rate", "cpi", "debtgdp"]
    p = lmb.root() / "jst" / "JSTdatasetR6.xlsx"
    j = lm.parse_jst(lx.xlsx_rows(p, "Sheet1"), names)
    return {
        v: {iso: {d.year: x for d, x in ser if x == x} for iso, ser in j[v].items()} for v in names
    }


def designs() -> tuple[list[Design], dict[str, np.ndarray], list[str]]:  # pragma: no cover
    import jstgates1 as jg
    import wide36 as w36
    import wide38 as w38
    import wide41 as w41
    import wide42 as w42

    jst = load()
    gs = {c: w36.growth(jst["rgdpmad"][c]) for c in w38.COUNTRIES}
    gbar = {y: float(np.mean([gs[c][y] for c in w38.COUNTRIES]))
            for y in gs["USA"] if all(y in gs[c] for c in w38.COUNTRIES)}  # fmt: skip

    def world(num: str, den: str) -> Series:
        drop = {iso: frozenset(y for y in jst[num][iso]
                               if jg.dropped(iso, y, jg.hyper_years(jst["cpi"].get(iso, {}))))
                for iso in jst[num]}  # fmt: skip
        return w36.world_mean(jst[num], jst[den], drop)

    w68, w69 = world("eq_tr", "bond_tr"), world("bond_tr", "bill_rate")
    d68 = build_design("O68", -1, w41.GATE, -0.102 * 0.221, w41.window_mean(w68),
                       w41.controls(w68, gbar))  # fmt: skip
    d69 = build_design("O69", 1, w42.GATE, 0.101 * 0.180, w41.window_mean(w69),
                       w41.controls(w69, gbar))  # fmt: skip
    credit = {c: w38.log_ratio(jst["tloans"][c], jst["gdp"][c]) for c in jst["tloans"]
              if c in jst["gdp"]}  # fmt: skip
    b68, _ = w41.build_dose(credit)
    b69, _ = w42.build_dose({c: jst["debtgdp"][c] for c in w42.COUNTRIES})
    real = {
        "O68": np.array([b68[y] for y in range(w41.GATE[0], w41.GATE[1] + 1)]),
        "O69": np.array([b69[y] for y in range(w42.GATE[0], w42.GATE[1] + 1)]),
    }
    lines = []
    for d, b in ((d68, b68), (d69, b69)):
        nk = [len(r.t) for r in d.fwd]
        a1 = w36.acf1(b, list(range(d.gate[0], d.gate[1] + 1)))
        lines.append(
            f"- {d.name}: {len(d.true.t)} gate rows (dose years {d.true.t[0]}-{d.true.t[-1]}); "
            f"forward-calendar rows {min(nk)}-{max(nk)}; real B (resampled only) gate-span "
            f"acf1 {a1:.2f}, SD {real[d.name].std(ddof=1):.3f}; planted 1x = "
            f"{d.est:+.4f} log points a year per dose SD."
        )
    return [d68, d69], real, lines


def cells() -> list[Cell]:
    out = []
    for dn in ("O68", "O69"):
        for phi in PHIS:
            for step in STEPS:
                out.append(Cell(dn, "ar", phi, step))
        out.append(Cell(dn, "real"))
    for dn in ("O68", "O69"):
        for phi in PHIS:
            for step in STEPS:
                for size in SIZES:
                    out.append(Cell(dn, "ar", phi, step, size, N_POWER))
    return out


def label(c: Cell) -> str:
    dose = "real B, IAAFT" if c.dose == "real" else f"AR {c.phi:.2f}"
    return f"{c.design} | {dose} | {c.step:+.1f}" if c.dose == "ar" else f"{c.design} | {dose} | -"


def report(rows: list[tuple[Cell, dict[str, float]]], check: list[str]) -> str:
    def r(o: dict[str, float], k: str) -> str:
        return f"{o[k]:.1f} ({se(o[k], o['n']):.1f})"

    nul = [(c, o) for c, o in rows if c.size == 0]
    pw = [(c, o) for c, o in rows if c.size > 0]
    head = ("| Outcome | Dose | Step | acf1 | Step/SD | acf>=0.8 | abs t>=2 | T | F | I | B | SQ "
            "| F rank only | I rank only | fwd SD / med | IAAFT SD / med |")  # fmt: skip
    sep = "|---|---|---:|" + "---:|" * 13
    lines = [
        "# annual-size-1: size and power of the pre-1939 JST world gate rules",
        "",
        "Card `research/cards/annual-size-1.md`; code `research/lib/annualsize1.py`. JST R6 (CC "
        "BY-NC-SA 4.0): statistics only. Synthetic doses (or IAAFT surrogates of the real gate-"
        "span doses) against the real outcomes; no real dose is fitted against the real outcome "
        "at the real alignment.",
        "",
        "## Designs (rebuilt; must match the gates' dry runs: 37 / 46 rows, forward rows "
        "26-35 / 35-44)",
        "",
        *check,
        "",
        "Rules (rates in %, MC SE in brackets): T = one-sided NW t >= 2 on the predicted side; "
        "F = T and rank <= 2 of 41 among outcome-forward calendars; I = T and IAAFT rank <= 2; "
        "B = T and both; SQ = F if gate-span acf1 < 0.8 else B. Nominal rank level 4.9%, "
        f"mis-size line {LINE}%.",
        "",
    ]
    for sg, name in ((-1, "b < 0"), (1, "b > 0")):
        lines += [f"## Size, predicted {name} ({N_NULL:,} nulls per cell)", "", head, sep]
        for c, o in nul:
            lines.append(
                f"| {label(c)} | {o['acf']:.2f} | {o['step_sd']:+.2f} | {o['hiacf']:.0f}% | "
                f"{o['T2']:.1f} | " + " | ".join(r(o, f"{k}_{sg:+d}") for k in
                                                ("T", "F", "I", "B", "SQ", "Fr", "Ir"))
                + f" | {o['sd_f']:.2f} / {o['med_f']:+.2f} | {o['sd_i']:.2f} / {o['med_i']:+.2f} |"
            )  # fmt: skip
        lines.append("")
    lines += [
        "## Post-review alignment check (null cells): corr of each draw's gate-span dose with "
        "the real dose at the real alignment (no fit of the real dose)",
        "",
        "r0 = corr(draw, real B) at the real alignment; near-rotation = best circular shift "
        "within +-2 years with corr > 0.8. Rates of F, I, B, SQ (b < 0 / b > 0) among draws "
        "with abs(r0) <= 0.5 and > 0.5.",
        "",
        "| Outcome | Dose | Step | r0 SD | abs r0 > 0.5 | r0 > 0.8 | near-rotation | "
        "corr(r0, t) | F lo | F hi | I lo | I hi | B lo | B hi | SQ lo | SQ hi |",
        "|---|---|---:|" + "---:|" * 12,
    ]

    for c, o in nul:
        lines.append(
            f"| {label(c)} | {o['r0_sd']:.2f} | {o['r0_abs05']:.1f}% | {o['r0_08']:.1f}% | "
            f"{o['nearrot']:.1f}% | {o['corr_r0_t0']:+.2f} | "
            + " | ".join(
                f"{o[f'{k}_-1_{h}']:.1f} / {o[f'{k}_+1_{h}']:.1f}"
                for k in ("F", "I", "B", "SQ")
                for h in ("lo", "hi")
            )
            + " |"
        )
    lines.append("")
    lines += [
        f"## Power, the gate's predicted sign ({N_POWER:,} planted-signal controls per cell)",
        "",
        "| Outcome | Dose | Step | Planted | T | F | I | B | SQ | F rank only | I rank only | "
        "true t SD |",
        "|---|---|---:|---:|" + "---:|" * 8,
    ]
    for c, o in pw:
        d = DESIGN_SIGN[c.design]
        lines.append(
            f"| {label(c)} | {c.size:.0f}x | "
            + " | ".join(r(o, f"{k}_{d:+d}") for k in ("T", "F", "I", "B", "SQ", "Fr", "Ir"))
            + f" | {o['sd_t0']:.2f} |"
        )
    return "\n".join(lines) + "\n"


DESIGN_SIGN = {"O68": -1, "O69": 1}


def _clean(row: Mapping[str, object]) -> dict[str, object]:
    """NaN -> None (JSON null)."""
    return {k: None if isinstance(v, float) and math.isnan(v) else v for k, v in row.items()}


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    ds, real, check = designs()
    print("\n".join(check))
    if arg == "check":
        return
    by = {d.name: d for d in ds}
    rows: list[tuple[Cell, dict[str, float]]] = []
    RESULTS.mkdir(exist_ok=True)
    for c in cells():
        t0 = time.time()
        o = run_cell(
            by[c.design],
            c,
            real[c.design] if c.dose == "real" else None,
            ref=real[c.design] if c.size == 0 else None,
        )
        rows.append((c, o))
        print(f"{label(c)} size {c.size}: SQ {o['SQ_-1']:.1f}/{o['SQ_+1']:.1f} "
              f"({time.time() - t0:.0f}s)", flush=True)  # fmt: skip
        (RESULTS / "annual-size-1.json").write_text(
            json.dumps([_clean({**c.__dict__, **o}) for c, o in rows], indent=1)
        )
    text = report(rows, check)
    (RESULTS / "annual-size-1.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
