"""Lane variance-null-1 (card research/cards/variance-null-1.md, pushed before any number): are
the shifted rank, the phase rank and the NW t sized for a variance outcome with persistent
variance controls?

Planted-null size study on W83's real design (wide-51): 1,020 rows 1940-07 .. 2025-06, NW 3.
Designs V (ln RV outcome, controls rv, rv12, c12, c1: the gate), VL (level RV outcome, same
controls), V0 (ln RV, controls c12, c1). The dose is replaced by a null series over W83's real
dose months: WN, AR (phi = the real dose's acf1), IV (IAAFT surrogates of the real dose), TR
(linear trend + AR noise), RW. Per draw: the true t, the 40 shifted t, the t of 40 phase and
40 IAAFT surrogates of the draw's dose.

    VN1_OUT=<scratch dir> uv run python -I research/lib/variancenull1.py check
    VN1_OUT=<scratch dir> uv run python -I research/lib/variancenull1.py run WN,AR
    VN1_OUT=<scratch dir> uv run python -I research/lib/variancenull1.py report   # -> results/

The pure functions (top) read no file, price or network; randomness comes only from the
`numpy.random.Generator` passed in.
"""

from __future__ import annotations

import json
import os
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatenull2 as g2  # noqa: E402

RESULTS = HERE.parent / "results"
SHIFTS = tuple(range(25, 104, 2))
SEED = 8383
DRAWS = 2000
BATCH = 250
CHUNK = 25  # draws per nested-surrogate fit block (memory)
N_SURR = 40
NOMINAL = 2 / 41
T_REF = 0.02275  # one-sided normal P(t <= -2)
LINE, T_LINE = 1.5 * NOMINAL, 1.5 * T_REF
GENERATORS = ("WN", "AR", "IV", "TR", "RW")
DESIGNS = ("V", "VL", "V0")
TREND_SD = 3.0  # TR: the trend moves the dose by this many stationary SD, first to last month
STATIONARY = ("WN", "AR", "IV")


# ---------------------------------------------------------------- pure functions


@dataclass(frozen=True)
class Design:
    """One design: outcome y (n), controls c (n x p, with the constant), the index of each row's
    k = 0 dose in the dose array (rows evenly spaced, so the dose of shift k sits at pos - k),
    NW lags."""

    name: str
    y: np.ndarray
    c: np.ndarray
    pos: np.ndarray
    lags: int

    @property
    def n(self) -> int:
        return len(self.y)


def residualise(z: np.ndarray, c: np.ndarray) -> np.ndarray:
    """z (n or n x m) minus its projection on the columns of c."""
    coef, *_ = np.linalg.lstsq(c, z, rcond=None)
    out: np.ndarray = z - c @ coef
    return out


def fit_t(des: Design, dose: np.ndarray, shifts: Sequence[int] = (0,)) -> np.ndarray:
    """NW t of y on [D(m - k), c] for every dose column (dose: L x m) and shift k: (m, K)."""
    d2 = dose[:, None] if dose.ndim == 1 else dose
    m = d2.shape[1]
    if des.pos.min() - max(shifts) < 0:
        raise ValueError("dose too short for the shifts")
    x = np.concatenate([d2[des.pos - k] for k in shifts], axis=1)
    y_res = residualise(des.y, des.c)
    _, t = g2.nw_slope_t(y_res, residualise(x, des.c), des.lags)
    out: np.ndarray = t.reshape(len(shifts), m).T
    return out


def acf1(x: np.ndarray) -> np.ndarray:
    """Lag-1 autocorrelation of each column (Pearson of x[1:] on x[:-1], as `wide51.acf1_of`)."""
    x2 = x[:, None] if x.ndim == 1 else x
    a, b = x2[1:] - x2[1:].mean(axis=0), x2[:-1] - x2[:-1].mean(axis=0)
    out: np.ndarray = (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))
    return out


def end_gap(x: np.ndarray) -> np.ndarray:
    """abs(last - first) / SD (ddof 1) of each column: the gate's family switch (phase if <= 1)."""
    x2 = x[:, None] if x.ndim == 1 else x
    out: np.ndarray = np.abs(x2[-1] - x2[0]) / x2.std(axis=0, ddof=1)
    return out


def ar_paths(rng: np.random.Generator, n: int, phi: float, m: int) -> np.ndarray:
    """m Gaussian AR(1) paths (n x m), unit innovations, exact stationary start (phi < 1); phi 0
    white noise, phi 1 a random walk from its first shock."""
    e = rng.standard_normal((n, m))
    if phi == 0.0:
        return e
    out = np.empty_like(e)
    out[0] = e[0] / np.sqrt(1 - phi * phi) if phi < 1 else e[0]
    for i in range(1, n):
        out[i] = phi * out[i - 1] + e[i]
    return out


def null_doses(
    rng: np.random.Generator, gen: str, n: int, m: int, phi: float, real: np.ndarray
) -> np.ndarray:
    """m null doses (n x m) of one generator."""
    if gen == "WN":
        return ar_paths(rng, n, 0.0, m)
    if gen == "AR":
        return ar_paths(rng, n, phi, m)
    if gen == "RW":
        return ar_paths(rng, n, 1.0, m)
    if gen == "IV":
        return g2.iaaft_surrogates(rng, real, m)
    if gen == "TR":
        noise = ar_paths(rng, n, phi, m)
        sign = rng.choice([-1.0, 1.0], size=m)
        ramp = np.linspace(-0.5, 0.5, n)[:, None] * TREND_SD / np.sqrt(1 - phi * phi)
        out: np.ndarray = noise + ramp * sign[None, :]
        return out
    raise ValueError(gen)


def nested_t(
    designs: Sequence[Design], doses: np.ndarray, seeds: Sequence[Sequence[int]], fam: str
) -> list[np.ndarray]:
    """For each design: (m, N_SURR) t of N_SURR surrogates (phase or IAAFT) of each dose column,
    each column with its own seed."""
    make = g2.phase_surrogates if fam == "phase" else g2.iaaft_surrogates
    out: list[list[np.ndarray]] = [[] for _ in designs]
    m = doses.shape[1]
    for a in range(0, m, CHUNK):
        cols = range(a, min(a + CHUNK, m))
        s = np.concatenate(
            [make(np.random.default_rng(list(seeds[j])), doses[:, j], N_SURR) for j in cols],
            axis=1,
        )
        for i, des in enumerate(designs):
            out[i].append(fit_t(des, s)[:, 0].reshape(len(cols), N_SURR))
    return [np.concatenate(o) for o in out]


def simulate_batch(
    designs: Sequence[Design],
    gen: str,
    batch: int,
    m: int,
    phi: float,
    real: np.ndarray,
    rng: np.random.Generator,
    iaaft: bool = True,
) -> dict[str, np.ndarray]:
    """One batch of m draws: per design d, `d__t0` (m), `d__ts` (m x 40 shifted), `d__tp`
    (m x 40 phase), `d__ti` (m x 40 IAAFT; absent if iaaft is False); `acf1`, `gap` per draw."""
    doses = null_doses(rng, gen, len(real), m, phi, real)
    gi = GENERATORS.index(gen)
    first = batch * BATCH
    out: dict[str, np.ndarray] = {"acf1": acf1(doses), "gap": end_gap(doses)}
    for des in designs:
        t = fit_t(des, doses, (0, *SHIFTS))
        out[f"{des.name}__t0"], out[f"{des.name}__ts"] = t[:, 0], t[:, 1:]
    ph = nested_t(designs, doses, [(SEED, gi, 1, first + j) for j in range(m)], "phase")
    for des, tp in zip(designs, ph, strict=True):
        out[f"{des.name}__tp"] = tp
    if iaaft:
        ia = nested_t(designs, doses, [(SEED, gi, 2, first + j) for j in range(m)], "iaaft")
        for des, ti in zip(designs, ia, strict=True):
            out[f"{des.name}__ti"] = ti
    return out


def lower_rank(t0: np.ndarray, placebo: np.ndarray) -> np.ndarray:
    """Rank of -t among the -placebo (1 = most negative t): 1 + number of placebo below t0."""
    out: np.ndarray = 1 + (placebo < t0[:, None]).sum(axis=1)
    return out


def upper_rank(t0: np.ndarray, placebo: np.ndarray) -> np.ndarray:
    out: np.ndarray = 1 + (placebo > t0[:, None]).sum(axis=1)
    return out


def rate(mask: np.ndarray) -> tuple[float, float]:
    """(rate, binomial SE) in percent."""
    n = len(mask)
    p = float(np.mean(mask))
    return 100 * p, 100 * float(np.sqrt(max(p * (1 - p), 0.0) / n))


def side_masks(
    t0: np.ndarray,
    ts: np.ndarray,
    tp: np.ndarray,
    ti: np.ndarray | None,
    acf: np.ndarray,
    gap: np.ndarray,
    side: int,
) -> dict[str, np.ndarray]:
    """Rejection masks of one side (side -1: predicted b < 0, as W83; +1 mirror)."""
    rk = lower_rank if side < 0 else upper_rank
    tt = side * t0  # >= 2 on the tested side (t <= -2 when side is -1)
    s = rk(t0, ts) <= 2
    p = rk(t0, tp) <= 2
    out = {"T": tt >= 2, "S": s, "P": p, "ST": s & (tt >= 2), "PT": p & (tt >= 2)}
    if ti is not None:
        i = rk(t0, ti) <= 2
        f = np.where(gap > 1, i, p)
        gating = acf >= 0.8
        b = s & (f | ~gating)
        out.update({"I": i, "F": f, "B": b, "G": b & (tt >= 2)})
    return out


def summarise(cell: Mapping[str, np.ndarray], des: str) -> dict[str, Any]:
    """One generator-design cell's table entries (JSON-ready)."""
    t0, ts, tp = cell[f"{des}__t0"], cell[f"{des}__ts"], cell[f"{des}__tp"]
    ti = cell.get(f"{des}__ti")
    acf, gap = cell["acf1"], cell["gap"]
    res: dict[str, Any] = {"draws": len(t0)}
    for side, lab in ((-1, "pred"), (1, "mirror")):
        res[lab] = {
            k: [round(v, 2) for v in rate(msk)]
            for k, msk in side_masks(t0, ts, tp, ti, acf, gap, side).items()
        }
    res["mean2"] = {k: round((res["pred"][k][0] + res["mirror"][k][0]) / 2, 2) for k in res["pred"]}
    res["sd_t0"] = round(float(t0.std(ddof=1)), 3)
    res["q_t0"] = [round(float(x), 3) for x in np.quantile(t0, [0.02275, 0.5, 0.97725])]
    res["sd_shift_med"] = round(float(np.median(ts.std(axis=1, ddof=1))), 3)
    res["sd_phase_med"] = round(float(np.median(tp.std(axis=1, ddof=1))), 3)
    if ti is not None:
        res["sd_iaaft_med"] = round(float(np.median(ti.std(axis=1, ddof=1))), 3)
    res["acf1_med"] = round(float(np.median(acf)), 3)
    res["gap_gt1"] = round(100 * float(np.mean(gap > 1)), 1)
    res["gating_share"] = round(100 * float(np.mean(acf >= 0.8)), 1)
    res["p_t_le_w83"] = round(100 * float(np.mean(t0 <= -1.54)), 2)
    return res


def verdict(tab: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """The card's reading rule 3 on V (WN, AR, IV) with VL beside."""

    def clearly(cell: Mapping[str, Any], key: str) -> bool:
        r, se = cell["pred"][key]
        line = 100 * (T_LINE if key == "T" else LINE)
        return bool(r - 2 * se > line)

    v = {g: tab[f"{g}/V"] for g in STATIONARY}
    vl = {g: tab[f"{g}/VL"] for g in STATIONARY}
    g_sized = all(c["pred"]["G"][0] <= 100 * NOMINAL for c in v.values())
    p_ok = not any(clearly(c, "P") for c in v.values())
    a = g_sized and p_ok
    vl_bad = sum(any(clearly(c, k) for k in ("G", "P", "T")) for c in vl.values())
    persist = ("AR", "IV")
    c_ = any(clearly(v[g], "P") for g in persist) and not any(
        clearly(v[g], k) for g in persist for k in ("S", "T")
    )
    d = any(clearly(v[g], "T") for g in persist)
    e = any(clearly(v[g], "S") for g in persist) and all(
        not clearly(v[g], "P") and v[g]["pred"]["G"][0] <= 100 * NOMINAL for g in persist
    )
    return {
        "a": a,
        "b": a and vl_bad >= 2,
        "c": c_,
        "d": d,
        "e": e,
        "G_sized_V": g_sized,
        "P_not_clearly_V": p_ok,
        "VL_bad_count": vl_bad,
    }


# ---------------------------------------------------------------- cache and run


def load() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """W83's designs, real dose and the code check."""
    import wide51 as w
    from wide27 import mi, ym
    from wide28 import fit

    vint, mkt, _rf, daily = w.load()
    ip = vint["G.17 IP.B50001.S"]
    g, lag_g, _ = w.asknown_dose(ip, mi(1927, 1), w.LAST_DOSE, w.growth12)
    rows = w.subset(w.build_var(mkt, daily, w.SPEC83), lambda m: m in lag_g)
    rows_l = w.subset(w.build_var(mkt, daily, w.SPEC83, log=False), lambda m: m in lag_g)
    ms = sorted(rows)
    keys = sorted(g)
    if ms[-1] - ms[0] + 1 != len(ms) or len(ms) != 1020 or sorted(rows_l) != ms:
        raise SystemExit("W83 rows are not the 1,020 contiguous months")
    if keys[-1] - keys[0] + 1 != len(keys):
        raise SystemExit("W83's dose is not contiguous")
    real = np.array([g[k] for k in keys])
    pos = np.array([m - keys[0] for m in ms])

    def des(name: str, rr: Mapping[int, tuple[float, dict[str, float]]], ctrl: Sequence[str]):
        y = np.array([rr[m][0] for m in ms])
        c = np.array([[1.0] + [rr[m][1][k] for k in ctrl] for m in ms])
        return Design(name, y, c, pos, w.SPEC83.lags)

    ctrl = w.SPEC83.ctrl
    designs = {
        "V": des("V", rows, ctrl),
        "VL": des("VL", rows_l, ctrl),
        "V0": des("V0", rows, ("c12", "c1")),
    }
    # code check (card): batched fitter = wide28.fit at k = 0 and all 40 shifts; W83 reproduced
    ks = (0, *SHIFTS)
    ref = np.array([fit(rows, g, w.SPEC83, k)[1] for k in ks])
    got = fit_t(designs["V"], real, ks)[0]
    gap = float(np.abs(ref - got).max())
    if gap > 1e-8:
        raise SystemExit(f"batched fitter differs from wide28.fit by {gap:.2e}")
    surr = {}
    for fam in ("phase", "iaaft"):
        sd = g2.surrogate_doses(g, fam, N_SURR, w.SEED83)
        mat = np.column_stack([[s[k] for k in keys] for s in sd])
        tt = fit_t(designs["V"], mat)[:, 0]
        ref_s = [fit(rows, s, w.SPEC83)[1] for s in sd[:3]]
        if not np.allclose(tt[:3], ref_s, atol=1e-8):
            raise SystemExit(f"{fam} surrogate t differ from wide28.fit")
        surr[fam] = int(w.neg_rank(float(got[0]), tt.tolist()))
    r_shift = int(w.neg_rank(float(got[0]), got[1:].tolist()))
    if (round(float(got[0]), 2), r_shift, surr["phase"], surr["iaaft"]) != (-1.54, 1, 3, 5):
        raise SystemExit(f"W83 not reproduced: {got[0]:.3f} {r_shift} {surr}")
    check = {
        "rows": f"{ym(ms[0])} .. {ym(ms[-1])} ({len(ms)})",
        "dose": f"{ym(keys[0])} .. {ym(keys[-1])} ({len(keys)})",
        "first_pos": int(pos[0]),
        "acf1": float(acf1(real)[0]),
        "end_gap": float(end_gap(real)[0]),
        "max_gap": gap,
        "t": float(got[0]),
        "rank_shift": r_shift,
        "rank_phase": surr["phase"],
        "rank_iaaft": surr["iaaft"],
        "real_t_VL_V0": [float(fit_t(designs[d], real)[0, 0]) for d in ("VL", "V0")],
    }
    return {"designs": designs, "real": real, "check": check}


def out_dir() -> Path:  # pragma: no cover
    p = os.environ.get("VN1_OUT")
    if not p:
        raise SystemExit("set VN1_OUT to a scratch folder for the per-draw statistics")
    Path(p).mkdir(parents=True, exist_ok=True)
    return Path(p)


def run(gens: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    data = load()
    out = out_dir()
    (out / "variance-null-1-check.json").write_text(json.dumps(data["check"], indent=1))
    designs = [data["designs"][d] for d in DESIGNS]
    phi = round(data["check"]["acf1"], 3)
    for gen in gens:
        rng = np.random.default_rng([SEED, GENERATORS.index(gen)])
        for b in range(DRAWS // BATCH):
            f = out / f"variance-null-1-{gen}-{b:02d}.npz"
            # the stream must advance identically whether or not a batch is on disk
            if f.exists():
                null_doses(rng, gen, len(data["real"]), BATCH, phi, data["real"])
                continue
            t0 = time.time()
            res = simulate_batch(designs, gen, b, BATCH, phi, data["real"], rng)
            np.savez_compressed(f, **res)
            print(f"{gen} batch {b}: {time.time() - t0:.0f} s", flush=True)


def _cell(out: Path, gen: str) -> dict[str, np.ndarray]:  # pragma: no cover
    parts = [np.load(out / f"variance-null-1-{gen}-{b:02d}.npz") for b in range(DRAWS // BATCH)]
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0].files}


def report() -> None:  # pragma: no cover - needs the run's files
    out = out_dir()
    check = json.loads((out / "variance-null-1-check.json").read_text())
    tab: dict[str, dict[str, Any]] = {}
    paired: dict[str, dict[str, list[float]]] = {}
    for gen in GENERATORS:
        cell = _cell(out, gen)
        for d in DESIGNS:
            tab[f"{gen}/{d}"] = summarise(cell, d)
        # V against V0 and VL, paired on the same doses (predicted side)
        mk = {
            d: side_masks(
                cell[f"{d}__t0"],
                cell[f"{d}__ts"],
                cell[f"{d}__tp"],
                cell.get(f"{d}__ti"),
                cell["acf1"],
                cell["gap"],
                -1,
            )
            for d in DESIGNS
        }
        for other in ("V0", "VL"):
            for k in mk["V"]:
                dd = mk[other][k].astype(float) - mk["V"][k].astype(float)
                paired.setdefault(f"{gen}/{other}-V", {})[k] = [
                    round(100 * float(dd.mean()), 2),
                    round(100 * float(dd.std(ddof=1) / np.sqrt(len(dd))), 2),
                ]
    doc = {"check": check, "table": tab, "paired": paired, "verdict": verdict(tab)}
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "variance-null-1.json").write_text(json.dumps(doc, indent=1))
    text = markdown(doc)
    (RESULTS / "variance-null-1.md").write_text(text)
    print(text)


def markdown(doc: Mapping[str, Any]) -> str:
    c, tab, pr, v = doc["check"], doc["table"], doc["paired"], doc["verdict"]
    keys = ("T", "S", "P", "I", "F", "B", "G", "ST", "PT")
    lines = [
        "# variance-null-1: size of the gate's nulls on W83's variance design",
        "",
        "Card `research/cards/variance-null-1.md`; code `research/lib/variancenull1.py`.",
        "Rates in %",
        "(MC SE in brackets) on the predicted side (b < 0, as W83). T: t <= -2 (reference 2.28%);",
        "S: shifted rank <= 2 of 41; P: phase rank; I: IAAFT rank; F: the gate's family by",
        "its end-gap",
        "rule; B: S and F (F when acf1 >= 0.8); G: the full rule (b < 0, t <= -2, S,",
        "F when gating);",
        "ST, PT: S or P with t <= -2. Nominal 4.88% for ranks.",
        "",
        f"- Code check: rows {c['rows']}, dose {c['dose']}; batched fitter = wide28.fit to "
        f"{c['max_gap']:.1e}; W83 t {c['t']:+.3f}, shifted rank {c['rank_shift']}, phase rank "
        f"{c['rank_phase']}, IAAFT rank {c['rank_iaaft']} (as published); real dose acf1 "
        f"{c['acf1']:.3f}, end gap {c['end_gap']:.2f}; the real dose's t on VL "
        f"{c['real_t_VL_V0'][0]:+.2f}, on V0 {c['real_t_VL_V0'][1]:+.2f}.",
        "",
    ]
    for d, title in (
        ("V", "V: ln RV, controls rv, rv12, c12, c1 (W83's gate)"),
        ("VL", "VL: level RV, same controls (skew contrast)"),
        ("V0", "V0: ln RV, controls c12, c1 (no variance controls)"),
    ):
        lines += [
            f"## {title}",
            "",
            "| Dose | " + " | ".join(keys) + " | SD t | t 2.3% q | P(t <= -1.54) |",
            "|---|" + "---:|" * (len(keys) + 3),
        ]
        for g in GENERATORS:
            e = tab[f"{g}/{d}"]
            cells = [
                f"{e['pred'][k][0]:.1f} ({e['pred'][k][1]:.1f})" if k in e["pred"] else "-"
                for k in keys
            ]
            lines.append(
                f"| {g} | "
                + " | ".join(cells)
                + f" | {e['sd_t0']:.2f} | {e['q_t0'][0]:+.2f} | {e['p_t_le_w83']:.1f} |"
            )
        lines.append("")
    lines += [
        "## Mirror side (b > 0) and two-side mean, V",
        "",
        "| Dose | "
        + " | ".join(f"{k} mirror" for k in ("T", "S", "P", "I", "G"))
        + " | "
        + " | ".join(f"{k} mean" for k in ("T", "S", "P", "I", "G"))
        + " |",
        "|---|" + "---:|" * 10,
    ]
    for g in GENERATORS:
        e = tab[f"{g}/V"]
        lines.append(
            f"| {g} | "
            + " | ".join(f"{e['mirror'][k][0]:.1f}" for k in ("T", "S", "P", "I", "G"))
            + " | "
            + " | ".join(f"{e['mean2'][k]:.1f}" for k in ("T", "S", "P", "I", "G"))
            + " |"
        )
    lines += [
        "",
        "## Null widths and dose properties, V",
        "",
        "| Dose | SD t (draws) | median SD shifted | median SD phase | median SD IAAFT "
        "| median acf1 | % end gap > 1 | % gating |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for g in GENERATORS:
        e = tab[f"{g}/V"]
        lines.append(
            f"| {g} | {e['sd_t0']:.2f} | {e['sd_shift_med']:.2f} | "
            f"{e['sd_phase_med']:.2f} | {e.get('sd_iaaft_med', float('nan')):.2f} | "
            f"{e['acf1_med']:.3f} | {e['gap_gt1']:.0f} | {e['gating_share']:.0f} |"
        )
    lines += [
        "",
        "## Paired differences (points, same doses; SE in brackets)",
        "",
        "| Dose | contrast | " + " | ".join(keys) + " |",
        "|---|---|" + "---:|" * len(keys),
    ]
    for g in GENERATORS:
        for other in ("VL", "V0"):
            p = pr[f"{g}/{other}-V"]
            lines.append(
                f"| {g} | {other} - V | "
                + " | ".join(f"{p[k][0]:+.1f} ({p[k][1]:.1f})" if k in p else "-" for k in keys)
                + " |"
            )
    lines += [
        "",
        "## Card rule 3 (computed)",
        "",
        f"- (a) no new convention: {v['a']} (G sized on V in WN, AR, IV: "
        f"{v['G_sized_V']}; P not clearly mis-sized there: {v['P_not_clearly_V']})",
        f"- (b) log outcome required: {v['b']} (VL clearly mis-sized in "
        f"{v['VL_bad_count']} of WN, AR, IV)",
        f"- (c) surrogate rank not enough: {v['c']}",
        f"- (d) t bar too low: {v['d']}",
        f"- (e) phase-only: {v['e']}",
        "",
    ]
    return "\n".join(lines)


POSTHOC_LAGS = (3, 6, 12, 24)


def posthoc() -> None:  # pragma: no cover - needs the cache and the run's files
    """Post hoc (not on the card): the same null doses (same streams) on V with NW lags 3, 6, 12,
    24: P(t <= -2) and the SD of t; lag 3 must equal the stored t."""
    from dataclasses import replace

    data = load()
    out = out_dir()
    v = data["designs"]["V"]
    phi = round(data["check"]["acf1"], 3)
    real = data["real"]
    res: dict[str, Any] = {}
    for gen in GENERATORS:
        rng = np.random.default_rng([SEED, GENERATORS.index(gen)])
        stored = _cell(out, gen)["V__t0"]
        ts: dict[int, list[np.ndarray]] = {k: [] for k in POSTHOC_LAGS}
        for _ in range(DRAWS // BATCH):
            doses = null_doses(rng, gen, len(real), BATCH, phi, real)
            for k in POSTHOC_LAGS:
                ts[k].append(fit_t(replace(v, lags=k), doses)[:, 0])
        t = {k: np.concatenate(x) for k, x in ts.items()}
        if not np.allclose(t[3], stored, atol=1e-9):
            raise SystemExit(f"{gen}: regenerated doses do not reproduce the stored t")
        res[gen] = {
            str(k): {
                "T": [round(x, 2) for x in rate(t[k] <= -2)],
                "sd": round(float(t[k].std(ddof=1)), 3),
                "q": round(float(np.quantile(t[k], T_REF)), 2),
            }
            for k in POSTHOC_LAGS
        }
    (RESULTS / "variance-null-1-posthoc.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


def main() -> None:  # pragma: no cover
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        print(json.dumps(load()["check"], indent=1))
    elif cmd == "run":
        gens = tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 else GENERATORS
        if any(g not in GENERATORS for g in gens):
            raise SystemExit(f"generators: {GENERATORS}")
        run(gens)
    elif cmd == "report":
        report()
    elif cmd == "posthoc":
        posthoc()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
