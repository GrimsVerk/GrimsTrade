"""Lane step-dose-1 (card research/cards/step-dose-1.md, pushed before any number).

Are the single-series gate's placebo families (shifted calendars, phase and IAAFT surrogates)
and its full rule sized for weekly step doses, built from trailing order statistics (a Hill
index, an order statistic, a maximum over 252 daily bars)? Synthetic doses on W93's 1,818 dose
weeks against W93's real SPY outcome rows (as gate-null-6, #272, did for spike doses).

    uv run python -I research/lib/stepdose1.py calib            # dose features only, no t
    uv run python -I research/lib/stepdose1.py real             # reproduce W93's t's
    uv run python -I research/lib/stepdose1.py sim <cell> <dir> # one cell's raw arrays
    uv run python -I research/lib/stepdose1.py report <dir>     # results/step-dose-1-sim.md

Cells: G, H0, HG, QG, MG, R (nulls); HG-pow, R-pow (planted, r2 1%, sign +).
Needs the cache (US equity implied-volatility index (P10 a), the cached Yahoo SPY file read as
cached) for everything but the pure
functions, which tests/test_stepdose1.py covers offline.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from snaps import IV_INDEX  # noqa: E402

sys.path.insert(0, str(HERE.parents[1] / "src"))

from gatenull4 import nw_t_cols, rank_pred  # noqa: E402
from gatenull6 import iaaft_batch  # noqa: E402

RESULTS = HERE.parent / "results"
SHIFTS = tuple(range(27, 106, 2))
N_SURR = 40
WIN, K = 252, 25
BURN = 500
SEED = 7393
ACF_T, ZERO_T = 0.972, 0.37
ROT_LO, ROT_HI = 210, 1608
LAGS = 4


# ------------------------------------------------------------------ pure helpers


def acf1_pairs(x: np.ndarray) -> np.ndarray:
    """Lag-1 acf of each column as the gate computes it (corr of x_t with x_{t-1})."""
    a, b = x[1:], x[:-1]
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    out: np.ndarray = (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))
    return out


def end_gap(x: np.ndarray) -> np.ndarray:
    """|last - first| / SD (ddof 1) of each column (wide53.end_gap)."""
    out: np.ndarray = np.abs(x[-1] - x[0]) / x.std(axis=0, ddof=1)
    return out


def zero_share(x: np.ndarray) -> np.ndarray:
    """Share of weekly changes that are exactly zero, per column."""
    out: np.ndarray = (np.diff(x, axis=0) == 0).mean(axis=0)
    return out


def garch_t(
    rng: np.random.Generator, n: int, s: int, alpha: float, pers: float, nu: float
) -> np.ndarray:
    """(n, s) GARCH(1,1) returns with standardised Student-t(nu) shocks, unit unconditional
    variance (omega = 1 - alpha - beta); started at the unconditional variance."""
    beta = pers - alpha
    omega = 1.0 - pers
    z = rng.standard_t(nu, (n, s)) * math.sqrt((nu - 2) / nu)
    out = np.empty((n, s))
    h = np.ones(s)
    for i in range(n):
        out[i] = np.sqrt(h) * z[i]
        h = omega + alpha * out[i] ** 2 + beta * h
    return out


def iid_t(rng: np.random.Generator, n: int, s: int, nu: float = 4.0) -> np.ndarray:
    out: np.ndarray = rng.standard_t(nu, (n, s)) * math.sqrt((nu - 2) / nu)
    return out


def ends(n_weeks: int) -> np.ndarray:
    """Index of each week's 5th bar in a daily path of BURN + WIN - 1 + 5 n_weeks bars."""
    out: np.ndarray = BURN + WIN - 1 + 5 * np.arange(n_weeks) + 4
    return out


def n_days(n_weeks: int) -> int:
    return BURN + WIN - 1 + 5 * n_weeks + 4 + 1


def window_stats(r: np.ndarray, at: np.ndarray, k: int = K) -> dict[str, np.ndarray]:
    """For one daily path r (n,), at each index in `at`, over r[i - WIN + 1 .. i]: the Hill
    index of the positive values (k), the (k+1)-th largest value, and the maximum. Each statistic
    uses only bars up to and including i. The top k+1 are sorted before use, so an unchanged top
    gives a bit-identical value (exact zero changes, as the real dose has)."""
    v = np.lib.stride_tricks.sliding_window_view(r, WIN)[at - WIN + 1]  # (len(at), WIN)
    top = -np.partition(-v, k, axis=1)[:, : k + 1]
    top = -np.sort(-top, axis=1)  # descending
    if (top[:, k] <= 0).any():
        raise ValueError("fewer than k+1 positive values in a window")
    lg = np.log(top)
    return {"H": lg[:, :k].mean(axis=1) - lg[:, k], "Q": top[:, k], "M": top[:, 0]}


def phase_batch(rng: np.random.Generator, x: np.ndarray, m: int) -> np.ndarray:
    """Phase-randomised surrogates (gatenull2.phase_surrogates, batched): x (n, s) -> (n, s, m),
    each column's amplitude spectrum and mean kept, phases uniform (zero / Nyquist kept real)."""
    n, s = x.shape
    mu = x.mean(axis=0)
    f = np.fft.rfft(x - mu, axis=0)  # (nf, s)
    ph = rng.uniform(0, 2 * np.pi, (f.shape[0], s, m))
    ph[0] = 0.0
    if n % 2 == 0:
        ph[-1] = 0.0
    out: np.ndarray = np.fft.irfft(np.abs(f)[:, :, None] * np.exp(1j * ph), n=n, axis=0)
    return out + mu[None, :, None]


def rotate(x: np.ndarray, offsets: Sequence[int]) -> np.ndarray:
    """(n, len(offsets)): column j at week m = x[(m + o_j) mod n]."""
    n = len(x)
    idx = (np.arange(n)[:, None] + np.asarray(offsets)[None, :]) % n
    out: np.ndarray = x[idx]
    return out


def rule_rates(r: dict[str, np.ndarray], sign: int) -> dict[str, np.ndarray]:
    """Per draw booleans for one predicted sign: t alone, rank-only per family, family with t,
    the current full rule (end-gap family when acf1 >= 0.8), F1 (IAAFT gating), F2 (both)."""
    t0 = r["t"]
    tc = sign * t0 >= 2
    rs = rank_pred(t0, r["ts"], sign) <= 2
    rp = rank_pred(t0, r["tp"], sign) <= 2
    ru = rank_pred(t0, r["tu"], sign) <= 2
    gating = r["acf"] >= 0.8
    fam = np.where(r["eg"] > 1, ru, rp)
    sur = np.where(gating, fam, True)
    return {
        "t": tc,
        "rk_shift": rs,
        "rk_phase": rp,
        "rk_iaaft": ru,
        "shift": tc & rs,
        "phase": tc & rp,
        "iaaft": tc & ru,
        "full": tc & rs & sur,
        "F1": tc & rs & np.where(gating, ru, True),
        "F2": tc & rs & np.where(gating, rp & ru, True),
    }


# ------------------------------------------------------------------ design (needs the cache)


@dataclass
class Design:
    weeks: np.ndarray  # dose week indices (consecutive)
    y: np.ndarray  # (rows,)
    z: np.ndarray  # (rows, 5)
    wk: np.ndarray  # row week index
    row_idx: np.ndarray  # position of each row's week among `weeks`


def load() -> tuple[Design, np.ndarray, dict[int, float], dict]:  # pragma: no cover
    import snaps
    import wide53 as w
    import wide57 as w57

    from grimstrade.cache import cache_root

    root = cache_root()
    iv = w.parse_p10((root / snaps.p10_index(IV_INDEX)).read_text())
    spy = w.yahoo(root, "SPY")  # the cached file, read as cached; no request
    d93, when93 = w57.weekly(w57.daily_stat(iv, w57.hill))
    rows = w57.rows_from([spy], when93, w57.W93_FIRST, w57.W93_LAST)
    weeks = np.array(sorted(d93))
    if (np.diff(weeks) != 1).any():
        raise ValueError("W93's dose has gaps")
    ms = [m for m in sorted(rows) if m in d93]
    y = np.array([rows[m][0] for m in ms])
    z = np.column_stack([np.ones(len(ms))] + [[rows[m][1][c] for m in ms] for c in w.CTRL])
    pos = {int(m): i for i, m in enumerate(weeks)}
    des = Design(weeks, y, z, np.array(ms), np.array([pos[m] for m in ms]))
    real = np.array([d93[m] for m in weeks])
    return des, real, d93, rows


def stats(
    d: Design, x: np.ndarray, rng: np.random.Generator, y: np.ndarray | None = None
) -> dict[str, np.ndarray]:
    """x (n_weeks, s): true t, 40 shifted t, 40 phase t, 40 IAAFT t, features."""
    yy = d.y if y is None else y
    s = x.shape[1]
    _, t0 = nw_t_cols(yy, d.z, x[d.row_idx], d.wk, LAGS)
    ts = np.empty((s, len(SHIFTS)))
    for j, k in enumerate(SHIFTS):
        _, ts[:, j] = nw_t_cols(yy, d.z, x[d.row_idx - k], d.wk, LAGS)

    def surr_t(sur: np.ndarray) -> np.ndarray:
        flat = sur[d.row_idx].reshape(len(d.row_idx), s * N_SURR)
        yr = yy if yy.ndim == 1 else np.repeat(yy, N_SURR, axis=1)
        _, t = nw_t_cols(yr, d.z, flat, d.wk, LAGS)
        out: np.ndarray = t.reshape(s, N_SURR)
        return out

    tp = surr_t(phase_batch(rng, x, N_SURR))
    sur, used = iaaft_batch(rng, x, N_SURR, 100)
    tu = surr_t(sur)
    return {
        "t": t0,
        "ts": ts,
        "tp": tp,
        "tu": tu,
        "acf": acf1_pairs(x),
        "eg": end_gap(x),
        "zero": zero_share(x),
        "rounds": np.full(s, used),
    }


# ------------------------------------------------------------------ generators


@dataclass
class Gen:
    kind: str  # "G", "H0", "H", "Q", "M"
    phi: float = 0.0
    alpha: float = 0.1
    pers: float = 0.98
    nu: float = 4.0


def gen_doses(rng: np.random.Generator, g: Gen, n_weeks: int, s: int) -> np.ndarray:
    if g.kind == "G":
        out = np.empty((n_weeks + BURN, s))
        out[0] = rng.standard_normal(s)
        e = rng.standard_normal((n_weeks + BURN, s)) * math.sqrt(1 - g.phi**2)
        for i in range(1, len(out)):
            out[i] = g.phi * out[i - 1] + e[i]
        return out[BURN:]
    nd = n_days(n_weeks)
    r = iid_t(rng, nd, s, 4.0) if g.kind == "H0" else garch_t(rng, nd, s, g.alpha, g.pers, g.nu)
    at = ends(n_weeks)
    key = "H" if g.kind in ("H0", "H") else g.kind
    return np.column_stack([window_stats(r[:, j], at)[key] for j in range(s)])


def calib(n_weeks: int, draws: int = 500) -> tuple[str, dict]:  # pragma: no cover - slow
    rng = np.random.default_rng([SEED, 0])
    lines = ["| generator | params | mean acf1 | mean zero share | mean end gap | end gap > 1 |"]
    lines.append("|---|---|---:|---:|---:|---:|")
    best: dict = {}

    def feat(x: np.ndarray) -> tuple[float, float, float, float]:
        eg = end_gap(x)
        return (
            float(acf1_pairs(x).mean()),
            float(zero_share(x).mean()),
            float(eg.mean()),
            float((eg > 1).mean()),
        )

    gphi = None
    for phi in np.arange(0.950, 0.996, 0.005):
        a, zr, eg, eg1 = feat(gen_doses(rng, Gen("G", phi=float(phi)), n_weeks, draws))
        lines.append(f"| G | phi {phi:.3f} | {a:.4f} | {zr:.3f} | {eg:.2f} | {eg1:.3f} |")
        if gphi is None or abs(a - ACF_T) < gphi[1]:
            gphi = (float(phi), abs(a - ACF_T))
    a, zr, eg, eg1 = feat(gen_doses(rng, Gen("H0"), n_weeks, draws))
    lines.append(f"| H0 | iid t4 | {a:.4f} | {zr:.3f} | {eg:.2f} | {eg1:.3f} |")
    score_best = None
    for pers in (0.95, 0.98, 0.99):
        for alpha in (0.05, 0.10, 0.15):
            for nu in (4.0, 8.0):
                g = Gen("H", alpha=alpha, pers=pers, nu=nu)
                a, zr, eg, eg1 = feat(gen_doses(rng, g, n_weeks, draws))
                sc = abs(a - ACF_T) / 0.01 + abs(zr - ZERO_T) / 0.03
                lines.append(
                    f"| HG grid | alpha {alpha}, pers {pers}, nu {nu:.0f} | {a:.4f} | {zr:.3f} | "
                    f"{eg:.2f} | {eg1:.3f} |"
                )
                if score_best is None or sc < score_best[0] - 1e-12:
                    score_best = (sc, alpha, pers, nu, a, zr)
    assert gphi is not None and score_best is not None
    best = {
        "G_phi": gphi[0],
        "alpha": score_best[1],
        "pers": score_best[2],
        "nu": score_best[3],
        "HG_acf": score_best[4],
        "HG_zero": score_best[5],
        "within": abs(score_best[4] - ACF_T) <= 0.01 and abs(score_best[5] - ZERO_T) <= 0.03,
    }
    for kind in ("Q", "M"):
        g = Gen(kind, alpha=best["alpha"], pers=best["pers"], nu=best["nu"])
        a, zr, eg, eg1 = feat(gen_doses(rng, g, n_weeks, draws))
        lines.append(f"| {kind}G | HG's params | {a:.4f} | {zr:.3f} | {eg:.2f} | {eg1:.3f} |")
    return "\n".join(lines), best


# ------------------------------------------------------------------ runs (need the cache)


CALIB_JSON = RESULTS / "step-dose-1-calib.json"
CELLS = ("G", "H0", "HG", "QG", "MG", "R", "HG-pow", "R-pow")


def cell_gen(name: str, best: dict) -> Gen | None:
    base = name.replace("-pow", "")
    if base == "R":
        return None
    if base == "G":
        return Gen("G", phi=best["G_phi"])
    if base == "H0":
        return Gen("H0")
    return Gen(base[0], alpha=best["alpha"], pers=best["pers"], nu=best["nu"])


def run_cell(name: str, outdir: Path, batch: int = 50) -> None:  # pragma: no cover
    d, real, _, _ = load()
    best = json.loads(CALIB_JSON.read_text())
    pow_ = name.endswith("-pow")
    rng = np.random.default_rng([SEED, sum(map(ord, name))])
    g = cell_gen(name, best)
    if g is None:
        offs = (
            np.round(np.linspace(ROT_LO, ROT_HI, 1000)).astype(int)
            if pow_
            else np.arange(ROT_LO, ROT_HI + 1)
        )
        total = len(offs)
    else:
        total = 1000 if pow_ else 2000
    acc: dict[str, list[np.ndarray]] = {}
    done = 0
    while done < total:
        s = min(batch, total - done)
        x = rotate(real, offs[done : done + s]) if g is None else gen_doses(rng, g, len(real), s)
        y = None
        if pow_:
            xr = x[d.row_idx]
            xr = (xr - xr.mean(axis=0)) / xr.std(axis=0)
            beta = math.sqrt(0.01 / 0.99) * float(d.y.std())
            y = d.y[:, None] + beta * xr
        for k, v in stats(d, x, rng, y).items():
            acc.setdefault(k, []).append(v)
        done += s
        print(f"{name}: {done}/{total}", flush=True)
    outdir.mkdir(parents=True, exist_ok=True)
    np.savez(outdir / f"{name}.npz", **{k: np.concatenate(v) for k, v in acc.items()})


def real_check() -> str:  # pragma: no cover - needs the cache
    import gatenull2
    import wide53 as w
    from wide28 import fit

    d, real, d93, rows = load()
    b, t, n = fit(rows, d93, w.SPEC)
    _, t0 = nw_t_cols(d.y, d.z, real[d.row_idx][:, None], d.wk, LAGS)
    ts_ref = [fit(rows, d93, w.SPEC, k)[1] for k in SHIFTS]
    ts = [nw_t_cols(d.y, d.z, real[d.row_idx - k][:, None], d.wk, LAGS)[1][0] for k in SHIFTS]
    out = [
        f"W93 rows {len(d.y)}, dose weeks {len(real)}; fit t {t:+.6f} (n {n}), vectorised "
        f"{t0[0]:+.6f}; max |shifted diff| {np.max(np.abs(np.array(ts) - ts_ref)):.2e}"
    ]
    for fam in ("phase", "iaaft"):
        sur = gatenull2.surrogate_doses(d93, fam, N_SURR, 5393)
        ref = [fit(rows, x, w.SPEC)[1] for x in sur]
        mat = np.column_stack([[x[m] for m in d.weeks] for x in sur])
        _, tv = nw_t_cols(d.y, d.z, mat[d.row_idx], d.wk, LAGS)
        rank = 1 + int((np.array(ref) > t).sum())
        out.append(
            f"{fam}: rank of t {rank} of 41; max |diff| vectorised vs fit "
            f"{np.max(np.abs(tv - ref)):.2e}"
        )
    out.append(
        f"real dose: acf1 {acf1_pairs(real[:, None])[0]:.3f}, zero share "
        f"{zero_share(real[:, None])[0]:.3f}, end gap {end_gap(real[:, None])[0]:.2f}"
    )
    return "\n".join(out)


def summ(r: dict[str, np.ndarray]) -> dict[str, float]:
    o: dict[str, float] = {"n": float(len(r["t"]))}
    o["acf"] = float(r["acf"].mean())
    o["zero"] = float(r["zero"].mean())
    o["eg1"] = float(100 * (r["eg"] > 1).mean())
    o["t_sd"] = float(r["t"].std(ddof=1))
    o["t2"] = float(100 * (np.abs(r["t"]) >= 2).mean())
    for fam, key in (("shift", "ts"), ("phase", "tp"), ("iaaft", "tu")):
        o[f"sd_{fam}"] = float(r[key].std(axis=1, ddof=1).mean())
        o[f"q95_{fam}"] = float(np.quantile(r[key], 0.95, axis=1).mean())
    o["rounds"] = float(r["rounds"].mean())
    o["rounds_cap"] = float(100 * (r["rounds"] >= 100).mean())
    for sg, lab in ((-1, "neg"), (1, "pos")):
        for k, v in rule_rates(r, sg).items():
            o[f"{k}_{lab}"] = float(100 * v.mean())
    for k in rule_rates(r, 1):
        o[f"{k}_mean"] = (o[f"{k}_neg"] + o[f"{k}_pos"]) / 2
    return o


def report(raw: Path) -> str:  # pragma: no cover - needs the run files
    best = json.loads(CALIB_JSON.read_text())
    res = {c: summ(dict(np.load(raw / f"{c}.npz"))) for c in CELLS if (raw / f"{c}.npz").exists()}
    nulls = [c for c in res if not c.endswith("-pow")]
    L = ["# step-dose-1: simulation results", ""]
    L.append(
        f"Card `research/cards/step-dose-1.md`. Calibration: G phi {best['G_phi']:.3f}; HG/QG/MG "
        f"GARCH alpha {best['alpha']}, persistence {best['pers']}, nu {best['nu']:.0f}. Seed "
        f"{SEED}. Rates in %. Outcome: W93's 1,652 real SPY rows."
    )
    L += ["", "## Dose features and t spreads", ""]
    L.append(
        "| cell | draws | acf1 | zero share | end gap > 1 | true t SD | abs t >= 2 | shifted SD / "
        "q95 | phase SD / q95 | IAAFT SD / q95 | IAAFT rounds (at cap) |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|---|---|---|---|")
    for c in res:
        o = res[c]
        L.append(
            f"| {c} | {o['n']:.0f} | {o['acf']:.3f} | {o['zero']:.3f} | {o['eg1']:.1f} | "
            f"{o['t_sd']:.2f} | {o['t2']:.1f} | {o['sd_shift']:.2f} / {o['q95_shift']:+.2f} | "
            f"{o['sd_phase']:.2f} / {o['q95_phase']:+.2f} | {o['sd_iaaft']:.2f} / "
            f"{o['q95_iaaft']:+.2f} | {o['rounds']:.0f} ({o['rounds_cap']:.0f}%) |"
        )
    L += ["", "## Null rates: b < 0 / b > 0 (mean)", ""]
    keys = ["t", "rk_shift", "rk_phase", "rk_iaaft", "shift", "phase", "iaaft", "full", "F1", "F2"]
    L.append("| cell | " + " | ".join(keys) + " |")
    L.append("|---|" + "---|" * len(keys))
    for c in nulls:
        o = res[c]
        cells = [f"{o[k + '_neg']:.1f} / {o[k + '_pos']:.1f} ({o[k + '_mean']:.1f})" for k in keys]
        L.append(f"| {c} | " + " | ".join(cells) + " |")
    L += ["", "## Power at r2 1% (sign +): pass rate for b > 0", ""]
    L.append("| cell | t | shift | full | F1 | F2 |")
    L.append("|---|---:|---:|---:|---:|---:|")
    for c in res:
        if c.endswith("-pow"):
            o = res[c]
            L.append(
                f"| {c} | {o['t_pos']:.1f} | {o['shift_pos']:.1f} | {o['full_pos']:.1f} | "
                f"{o['F1_pos']:.1f} | {o['F2_pos']:.1f} |"
            )
    L += ["", "## Card lines", ""]
    L += verdict(res)
    (raw / "summary.json").write_text(json.dumps(res, indent=1))
    return "\n".join(L) + "\n"


def verdict(res: dict[str, dict[str, float]]) -> list[str]:
    """The card's pre-set lines, applied mechanically."""
    matched = [c for c in ("H0", "HG", "QG") if c in res]
    out = []

    def material(rule: str) -> bool:
        def hit(c: str) -> bool:
            o = res[c]
            return o[f"{rule}_mean"] > 5.9 or max(o[f"{rule}_neg"], o[f"{rule}_pos"]) > 7.3

        return ("R" in res and hit("R")) or sum(hit(c) for c in matched) >= 2

    mat = material("full")
    out.append(
        f"- Full rule material: {'YES' if mat else 'no'} (same lines, shifted only: "
        f"{'yes' if material('shift') else 'no'})"
    )
    for fam in ("shift", "phase", "iaaft"):
        parts = []
        for c in res:
            if c.endswith("-pow"):
                continue
            v = res[c][f"rk_{fam}_mean"]
            cls = "liberal" if v > 7.3 else "conservative" if v < 2.5 else "about right"
            parts.append(f"{c} {v:.1f} {cls}")
        steps = [
            c
            for c in ("HG", "QG")
            if c in res
            and "G" in res
            and abs(res[c][f"rk_{fam}_mean"] - res["G"][f"rk_{fam}_mean"]) > 2
        ]
        out.append(
            f"- rank-only {fam}: "
            + "; ".join(parts)
            + f". Steps matter: {'yes (' + ', '.join(steps) + ')' if steps else 'no'}"
        )
    cons = ("R" in res and res["R"]["full_mean"] < 2.5) and sum(
        res[c]["full_mean"] < 2.5 for c in matched
    ) >= 2
    out.append(f"- Full rule conservative by the card's line: {'yes' if cons else 'no'}")
    if mat:
        ok = []
        for fx in ("F1", "F2"):
            sized = all(res[c][f"{fx}_mean"] <= 4.9 for c in ["R", *matched] if c in res)
            cost = all(
                res[p]["full_pos"] - res[p][f"{fx}_pos"] <= 5
                for p in ("HG-pow", "R-pow")
                if p in res
            )
            if sized and cost:
                ok.append(fx)
        out.append(f"- Fixes that qualify: {', '.join(ok) or 'none'}")
    else:
        out.append("- No proposal (full rule not material).")
    return out


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "calib":
        d, real, _, _ = load()
        text, best = calib(len(real))
        RESULTS.mkdir(exist_ok=True)
        CALIB_JSON.write_text(json.dumps(best, indent=1) + "\n")
        body = (
            "# step-dose-1: calibration (dose features only, no outcome, no t)\n\n"
            f"500 draws per row, {len(real)} weeks. Chosen: {json.dumps(best)}\n\n" + text + "\n"
        )
        (RESULTS / "step-dose-1-calib.md").write_text(body)
        print(body)
    elif cmd == "real":
        text = real_check()
        (RESULTS / "step-dose-1-real.md").write_text(
            "# step-dose-1: reproduction of W93 with the vectorised statistic\n\n```\n"
            + text
            + "\n```\n"
        )
        print(text)
    elif cmd == "sim":
        run_cell(argv[1], Path(argv[2]))
    elif cmd == "report":
        text = report(Path(argv[1]))
        (RESULTS / "step-dose-1-sim.md").write_text(text)
        print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
