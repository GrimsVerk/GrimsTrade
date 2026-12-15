"""Lane shift-wave-1 (card research/cards/shift-wave-1.md, pushed before any number): does the
60-month own-norm step of a dose make the wave in k of the shifted (earlier-dose) placebo
family, and is the shifted rank mis-sized on such doses?

Planted-null size study. The outcome, controls and rows are a real gate's (W80's 1,011 rows;
the same rows with a 1-month outcome; W51's 406 rows); only the dose is replaced by a synthetic
series with no link to the outcome: arm N = raw series minus its past 60-month mean, arm L =
the same raw series as a level. Per draw: the true-calendar t, the 40 shifted t (k 25..103),
ranks, wave statistics of the family across k, and (N arms) a nested IAAFT rank.

    SW1_OUT=<scratch dir> uv run python -I research/lib/shiftwave1.py run D80 WN,AR90,AR96,IV
    SW1_OUT=<scratch dir> uv run python -I research/lib/shiftwave1.py run D80 AR99,RW,SD
    SW1_OUT=<scratch dir> uv run python -I research/lib/shiftwave1.py run D80h1
    SW1_OUT=<scratch dir> uv run python -I research/lib/shiftwave1.py run D51
    SW1_OUT=<scratch dir> uv run python -I research/lib/shiftwave1.py report    # -> results/
    SW1_OUT=<scratch dir> uv run python -I research/lib/shiftwave1.py posthoc   # post hoc lines

The pure functions (top) read no file, price or network; randomness comes only from the
`numpy.random.Generator` passed in.
"""

from __future__ import annotations

import json
import os
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatenull2 as g2  # noqa: E402

RESULTS = HERE.parent / "results"
WINDOW = 60
SHIFTS = tuple(range(25, 104, 2))  # the gates' 40 earlier-dose calendars
NEAR = tuple(k for k in SHIFTS if k <= 63)  # 20 shifts, inside the window (and just past it)
FARHALF = tuple(k for k in SHIFTS if k >= 65)  # 20 shifts, beyond the window
FAR40 = tuple(range(125, 204, 2))  # 40 shifts beyond two windows (synthetic history only)
KMAX, KMAX_FAR = SHIFTS[-1], FAR40[-1]
SEED = 8007
DRAWS = 4000
BATCH = 200
N_NEST = 1000
N_SURR = 40
NOMINAL = 2 / 41
LINE = 0.073  # gate-null-2's mis-size line (1.5 x nominal)
BAND = (0.034, 0.064)  # gate-null-2's "fixes it" band
DESIGNS = ("D80", "D80h1", "D51")
GENERATORS = ("WN", "AR90", "AR96", "AR99", "RW", "IV", "SD")
PHI = {"WN": 0.0, "AR90": 0.90, "AR96": 0.96, "AR99": 0.99, "RW": 1.0}
CELLS: dict[str, tuple[str, ...]] = {
    "D80": ("WN", "AR90", "AR96", "AR99", "RW", "IV", "SD"),
    "D80h1": ("WN", "AR96", "AR99", "RW"),
    "D51": ("AR96", "AR99", "RW"),
}
PERSISTENT = ("IV", "AR99", "RW")  # reading rule 1
SHORT = ("WN", "AR90", "AR96")


# ---------------------------------------------------------------- pure functions


def own_norm(r: np.ndarray, window: int = WINDOW) -> np.ndarray:
    """D(i) = r(i) minus the mean of r(i - window) .. r(i - 1) along axis 0 (`wide48.detrend`'s
    rule on an evenly spaced array); the first `window` rows have no norm and are dropped."""
    c = np.cumsum(r, axis=0)
    c = np.concatenate([np.zeros((1, *r.shape[1:])), c], axis=0)
    past = (c[window:-1] - c[: -window - 1]) / window
    out: np.ndarray = r[window:] - past
    return out


def ar_paths(rng: np.random.Generator, n: int, phi: float, m: int) -> np.ndarray:
    """m Gaussian AR(1) paths of length n (n x m), unit innovations: phi 0 white noise, phi < 1
    stationary with an exact start, phi 1 a random walk from its first shock."""
    e = rng.standard_normal((n, m))
    if phi == 0.0:
        return e
    out = np.empty_like(e)
    out[0] = e[0] / np.sqrt(1 - phi * phi) if phi < 1 else e[0]
    for i in range(1, n):
        out[i] = phi * out[i - 1] + e[i]
    return out


def lagged(d: np.ndarray, n: int, k: int) -> np.ndarray:
    """The dose of the n row months moved k steps earlier: the last n entries of d (axis 0) are
    the row months at k = 0."""
    end = d.shape[0] - k
    if end - n < 0:
        raise ValueError(f"dose too short for shift {k}")
    return d[end - n : end]


def residualise(z: np.ndarray, c: np.ndarray) -> np.ndarray:
    """z (n or n x m) minus its projection on the columns of c (which hold the constant)."""
    coef, *_ = np.linalg.lstsq(c, z, rcond=None)
    out: np.ndarray = z - c @ coef
    return out


def batched_t(
    y_res: np.ndarray, c: np.ndarray, x: np.ndarray, lags: int
) -> tuple[np.ndarray, np.ndarray]:
    """Slope b and Newey-West t of every column of x (n x K) in y on [x_j, c] (c holds the
    constant): Frisch-Waugh on c, then the slope element of the full sandwich
    (`gatenull2.nw_slope_t`). Rows must be evenly spaced in time. Equals `wide28.fit`."""
    return g2.nw_slope_t(y_res, residualise(x, c), lags)


def wave_stats(ts: np.ndarray) -> dict[str, np.ndarray]:
    """Wave statistics of each row of ts (draws x K shifted t, in order of k): A = SD (ddof 1),
    R1 = lag-1 autocorrelation along k about the family mean, LF = share of the sum of squares
    about the mean in the two lowest Fourier harmonics, WA = A x sqrt(LF)."""
    t2 = np.atleast_2d(ts).astype(float)
    k = t2.shape[1]
    d = t2 - t2.mean(axis=1, keepdims=True)
    ss = (d * d).sum(axis=1)
    safe = np.where(ss > 0, ss, 1.0)
    a = np.sqrt(ss / (k - 1))
    r1 = (d[:, 1:] * d[:, :-1]).sum(axis=1) / safe
    p = np.abs(np.fft.rfft(d, axis=1)) ** 2
    w = np.full(p.shape[1], 2.0)
    w[0] = 0.0
    if k % 2 == 0:
        w[-1] = 1.0
    tot = (p * w).sum(axis=1)
    lf = (p[:, 1:3] * w[1:3]).sum(axis=1) / np.where(tot > 0, tot, 1.0)
    return {"A": a, "R1": r1, "LF": lf, "WA": a * np.sqrt(lf)}


def rank_top(true: np.ndarray, placebo: np.ndarray) -> np.ndarray:
    """1 + the number of placebo values strictly above the true one (placebo: draws x K)."""
    return g2.rank_high(true, placebo)


def rate_se(hits: float, n: int) -> tuple[float, float]:
    """(rate, binomial standard error)."""
    p = hits / n
    return p, float(np.sqrt(max(p * (1 - p), 0.0) / n))


def percentile_of(value: float, sample: np.ndarray) -> float:
    """Share of the sample at or below `value`, in percent."""
    return float(100.0 * np.mean(np.asarray(sample) <= value))


def paired_diff(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Mean of a - b over paired draws and its standard error."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    return float(d.mean()), float(d.std(ddof=1) / np.sqrt(len(d)))


@dataclass(frozen=True)
class Design:
    name: str
    y: np.ndarray  # n outcomes, rows evenly spaced
    c: np.ndarray  # n x p controls with the constant
    lags: int

    @property
    def n(self) -> int:
        return len(self.y)


def fit_family(des: Design, dose: np.ndarray, shifts: Sequence[int]) -> np.ndarray:
    """NW t of the dose columns (L x m, last n rows = the row months) at each shift:
    (m, len(shifts)). Shift 0 is the true calendar."""
    m = dose.shape[1]
    y_res = residualise(des.y, des.c)
    x = np.concatenate([lagged(dose, des.n, k) for k in shifts], axis=1)
    _, t = batched_t(y_res, des.c, x, des.lags)
    out: np.ndarray = t.reshape(len(shifts), m).T
    return out


def raw_batch(
    rng: np.random.Generator, gen: str, n_raw: int, m: int, real: np.ndarray | None = None
) -> np.ndarray:
    """m raw series (n_raw x m) of one generator. IV and SD are IAAFT surrogates of `real`."""
    if gen in PHI:
        return ar_paths(rng, n_raw, PHI[gen], m)
    if real is None:
        raise ValueError(f"{gen} needs the real series")
    return g2.iaaft_surrogates(rng, real, m)


def arms_of(gen: str, raw: np.ndarray, window: int = WINDOW) -> dict[str, np.ndarray]:
    """Dose arrays by arm from one raw batch: N = own-norm, L = level over the same months; the
    SD generator is its own single arm S (the surrogate is the dose)."""
    if gen == "SD":
        return {"S": raw}
    return {"N": own_norm(raw, window), "L": raw[window:]}


def nested_iaaft_rank(
    des: Design, dose: np.ndarray, span: int, seed: Sequence[int], n_surr: int = N_SURR
) -> tuple[int, int]:
    """Rank of the true t (from the top, from the bottom) among n_surr IAAFT surrogates of one
    dose series (its last `span` values, as the gate surrogates its whole dose series)."""
    x = dose[-span:]
    s = g2.iaaft_surrogates(np.random.default_rng(list(seed)), x, n_surr)
    t = fit_family(des, np.column_stack([x, s]), (0,))[:, 0]
    return int(1 + (t[1:] > t[0]).sum()), int(1 + (t[1:] < t[0]).sum())


def simulate(
    des: Design,
    gen: str,
    seed: Sequence[int],
    draws: int = DRAWS,
    batch: int = BATCH,
    n_nest: int = N_NEST,
    real: np.ndarray | None = None,
    window: int = WINDOW,
) -> dict[str, dict[str, np.ndarray]]:
    """Per-draw statistics of one cell, by arm: t0 (true calendar), ts (draws x 40 shifted t),
    tf (draws x 40 FAR40 t; synthetic generators only), nest (first n_nest draws x 2: IAAFT
    rank from the top and from the bottom; arms N and S only)."""
    far = gen in PHI
    kmax = KMAX_FAR if far else KMAX
    span = des.n + KMAX  # the dose months a gate with shifts to 103 holds
    n_raw = des.n + kmax + (0 if gen == "SD" else window)
    if real is not None and len(real) != n_raw:
        raise ValueError(f"{gen}: real series has {len(real)} values, the design needs {n_raw}")
    rng = np.random.default_rng(list(seed))
    shifts = (0, *SHIFTS, *(FAR40 if far else ()))
    acc: dict[str, dict[str, list[np.ndarray]]] = {}
    done = 0
    while done < draws:
        m = min(batch, draws - done)
        for arm, dose in arms_of(gen, raw_batch(rng, gen, n_raw, m, real), window).items():
            t = fit_family(des, dose, shifts)
            a = acc.setdefault(arm, {"t0": [], "ts": [], "tf": [], "nest": []})
            a["t0"].append(t[:, 0])
            a["ts"].append(t[:, 1 : 1 + len(SHIFTS)])
            if far:
                a["tf"].append(t[:, 1 + len(SHIFTS) :])
            if arm != "L":
                rows = [
                    nested_iaaft_rank(des, dose[:, j], span, (*seed, 1, done + j))
                    for j in range(m)
                    if done + j < n_nest
                ]
                if rows:
                    a["nest"].append(np.array(rows))
        done += m
    return {
        arm: {k: np.concatenate(v) for k, v in parts.items() if v} for arm, parts in acc.items()
    }


def summarise(
    cell: Mapping[str, np.ndarray], obs: Mapping[str, float] | None = None
) -> dict[str, Any]:
    """One cell-arm's table row (JSON-ready) from its per-draw statistics."""
    t0, ts = cell["t0"], cell["ts"]
    n = len(t0)
    top, bot = rank_top(t0, ts), rank_top(-t0, -ts)
    near = [i for i, k in enumerate(SHIFTS) if k in NEAR]
    farh = [i for i, k in enumerate(SHIFTS) if k in FARHALF]
    ws = wave_stats(ts)
    med = np.median(ts, axis=1)

    def r(mask: np.ndarray) -> list[float]:
        return [round(100 * v, 2) for v in rate_se(float(mask.sum()), len(mask))]

    def q(x: np.ndarray) -> list[float]:
        return [round(float(v), 3) for v in np.quantile(x, [0.05, 0.25, 0.5, 0.75, 0.95])]

    cc = np.array([np.corrcoef(t0, ts[:, j])[0, 1] for j in range(ts.shape[1])])
    cm = np.corrcoef(ts.T)
    hi = ws["WA"] > np.median(ws["WA"])
    out: dict[str, Any] = {
        "draws": n,
        "rank2_top": r(top <= 2),
        "rank2_bot": r(bot <= 2),
        "rank2_mean": round(50 * float((top <= 2).mean() + (bot <= 2).mean()), 2),
        "rank1_top": r(top == 1),
        "t2": r(t0 >= 2),
        "t2_abs": r(np.abs(t0) >= 2),
        "t2_rank2_top": r((t0 >= 2) & (top <= 2)),
        "t2_rank2_bot": r((t0 <= -2) & (bot <= 2)),
        "near1_top": r(rank_top(t0, ts[:, near]) == 1),
        "farhalf1_top": r(rank_top(t0, ts[:, farh]) == 1),
        "sd_t0": round(float(t0.std(ddof=1)), 3),
        "sd_shift_pooled": round(float(ts.std(ddof=1)), 3),
        "A": q(ws["A"]),
        "R1": q(ws["R1"]),
        "LF": q(ws["LF"]),
        "WA": q(ws["WA"]),
        "median": q(med),
        "max": q(ts.max(axis=1)),
        "share_abs2": q((np.abs(ts) >= 2).mean(axis=1)),
        "corr_t0_tk_min": [int(SHIFTS[int(cc.argmin())]), round(float(cc.min()), 3)],
        "corr_t0_tk_max": [int(SHIFTS[int(cc.argmax())]), round(float(cc.max()), 3)],
        "corr_t0_tk_mean": round(float(cc.mean()), 3),
        "corr_among_shift_mean": round(float(cm[np.triu_indices_from(cm, 1)].mean()), 3),
        "rank2_top_hi_wave": r((top <= 2)[hi]),
        "rank2_top_lo_wave": r((top <= 2)[~hi]),
    }
    if "tf" in cell:
        out["far40_rank2_top"] = r(rank_top(t0, cell["tf"]) <= 2)
        out["far40_WA"] = q(wave_stats(cell["tf"])["WA"])
    if "nest" in cell:
        m = len(cell["nest"])
        it, ib = cell["nest"][:, 0] <= 2, cell["nest"][:, 1] <= 2
        out["nest_draws"] = m
        out["iaaft2_top"] = r(it)
        out["iaaft2_bot"] = r(ib)
        out["both2_top"] = r(it & (top[:m] <= 2))
        out["t2_iaaft2_top"] = r(it & (t0[:m] >= 2))
        out["t2_both_top"] = r(it & (top[:m] <= 2) & (t0[:m] >= 2))
        out["t2_both_bot"] = r(ib & (bot[:m] <= 2) & (t0[:m] <= -2))
        out["t2_rank2_top_first"] = r((t0[:m] >= 2) & (top[:m] <= 2))
    if obs:
        out["obs_pct"] = {
            k: round(percentile_of(v, {"median": med, "max": ts.max(axis=1), **ws}[k]), 1)
            for k, v in obs.items()
        }
    return out


def observed(ts: Sequence[float]) -> dict[str, float]:
    """The wave statistics, median and max of one real family of shifted t."""
    a = np.asarray(ts, dtype=float)
    ws = wave_stats(a)
    return {
        **{k: float(v[0]) for k, v in ws.items()},
        "median": float(np.median(a)),
        "max": float(a.max()),
    }


def rule1(tab: Mapping[str, Mapping[str, Any]], pairs: Mapping[str, Mapping[str, float]]) -> str:
    """The card's reading rule 1 on D80: yes / no / partly."""
    ratios = [pairs[f"D80/{g}"]["wa_ratio"] for g in PERSISTENT]
    shares = [pairs[f"D80/{g}"]["wa_share"] for g in PERSISTENT]
    n_med = [tab[f"D80/{g}/N"]["WA"][2] for g in PERSISTENT]
    short = [tab[f"D80/{g}/L"]["WA"][2] for g in SHORT]
    if all(x <= 1.10 for x in ratios):
        return "no"
    needs_step = all(s < 0.8 * min(n_med) for s in short)
    if all(x >= 1.25 for x in ratios) and all(s >= 0.65 for s in shares) and needs_step:
        return "yes"
    return "partly"


# ---------------------------------------------------------------- cache and run


def _arrays(rows: Mapping[int, tuple[float, dict[str, float]]], ctrl: Sequence[str]) -> Design:
    ms = sorted(rows)
    if ms[-1] - ms[0] + 1 != len(ms):
        raise SystemExit("rows are not contiguous months")
    y = np.array([rows[m][0] for m in ms])
    c = np.array([[1.0] + [rows[m][1][k] for k in ctrl] for m in ms])
    return Design("", y, c, 0)


def load() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """The three designs, the real series for IV / SD and the real gates' own fits."""
    import wide32 as w32
    import wide49 as w49
    from wide27 import mi
    from wide28 import Spec, build, fit

    mkt, daily = w49.load_market()
    vint = w49.load_vintages(w49.P8V_DIR, "G.17 IP.B50001.S")
    m0, m1 = mi(1926, 12), w49.ROWS[1]
    v, g, _ = w49.asknown(vint, m0, m1)
    dose = w49.dose_from(v)
    level = w49.dose_from(v, norm=False)
    base = {m: r for m, r in build(mkt, daily, w49.BASE).items() if m in dose}
    rows = w49.with_control(base, "G", g)
    d80 = replace(_arrays(rows, w49.SPEC.ctrl), name="D80", lags=12)
    spec1 = replace(w49.BASE, h=1, lags=3)
    rows1 = w49.with_control(
        {m: r for m, r in build(mkt, daily, spec1).items() if m in rows}, "G", g
    )
    d80h1 = replace(_arrays(rows1, w49.SPEC.ctrl), name="D80h1", lags=3)
    v51 = w49.load_vintages(w49.credit_dir(), w32.SID)
    dose51 = w32.reindex(
        w32.dose_asknown(v51, v51[w32.month_end(w32.FIRST_E)], mi(1968, 1), w32.LAST)
    )
    spec51 = Spec(h=12, lags=12, first=w32.ROW_FIRST - 1, last=w32.ROW_LAST - 1)
    rows51 = {m: r for m, r in build(mkt, daily, spec51).items() if m in dose51}
    d51 = replace(_arrays(rows51, spec51.ctrl), name="D51", lags=12)
    if (d80.n, d80h1.n, d51.n) != (1011, 1011, 406):
        raise SystemExit(f"row counts {d80.n}, {d80h1.n}, {d51.n}: expected 1011, 1011, 406")
    last = max(rows)

    def arr(d: Mapping[int, float], first: int) -> np.ndarray:
        return np.array([d[m] for m in range(first, last + 1)])

    real_d = arr(dose, min(rows) - KMAX)
    real_l = arr(level, min(rows) - KMAX)
    real_v = arr(level, min(rows) - KMAX - WINDOW)
    last51 = max(rows51)
    real_d51 = np.array([dose51[m] for m in range(min(rows51) - KMAX, last51 + 1)])
    # code check (card): the batched fitter equals wide28.fit on the real doses, all shifts
    ks = (0, *SHIFTS)
    checks = {}
    for name, des, rr, dd, sp, arr_d in (
        ("D80", d80, rows, dose, w49.SPEC, real_d),
        ("D80h1", d80h1, rows1, dose, replace(w49.SPEC, h=1, lags=3), real_d),
        ("D51", d51, rows51, dose51, spec51, real_d51),
    ):
        ref = np.array([fit(rr, dd, sp, k)[1] for k in ks])
        got = fit_family(des, arr_d[:, None], ks)[0]
        gap = float(np.abs(ref - got).max())
        if gap > 1e-8:
            raise SystemExit(f"{name}: batched fitter differs from wide28.fit by {gap:.2e}")
        checks[name] = {"t0": float(ref[0]), "max_gap": gap, "ts": [float(x) for x in ref[1:]]}
    pub = _published()
    if (
        round(checks["D80"]["t0"], 2) != pub[0]
        or [round(x, 2) for x in checks["D80"]["ts"]] != pub[1]
    ):
        raise SystemExit("W80's published gate t or shifted t are not reproduced")
    if round(checks["D51"]["t0"], 3) != -0.416:
        raise SystemExit("W51's gate t -0.416 is not reproduced")
    lvl = fit_family(d80, real_l[:, None], ks)[0]
    if not np.allclose(real_v[WINDOW:], real_l) or not np.allclose(own_norm(real_v), real_d):
        raise SystemExit("own_norm does not reproduce W80's dose from ln V")
    return {
        "designs": {"D80": d80, "D80h1": d80h1, "D51": d51},
        "real": {"IV": real_v, "SD": real_d},
        "checks": checks,
        "level": {"t0": float(lvl[0]), "ts": [float(x) for x in lvl[1:]]},
    }


def _published() -> tuple[float, list[float]]:  # pragma: no cover - reads the results file
    """W80's published gate t and 40 shifted t (results/output-variability.md)."""
    text = (RESULTS / "output-variability.md").read_text()
    line = next(x for x in text.splitlines() if x.startswith("Shifted t_k beside rho_k: "))
    ts = [float(p.split(": ")[1].split(" ")[0]) for p in line.split("rho_k: ", 1)[1].split(", ")]
    gate = next(x for x in text.splitlines() if x.startswith("- **Gate: b "))
    return float(gate.split("NW t ")[1].split(" ")[0]), ts


def out_dir() -> Path:  # pragma: no cover
    p = os.environ.get("SW1_OUT")
    if not p:
        raise SystemExit("set SW1_OUT to a scratch folder for the per-draw statistics")
    Path(p).mkdir(parents=True, exist_ok=True)
    return Path(p)


def run(design: str, gens: Sequence[str] = ()) -> None:  # pragma: no cover - needs the cache
    """One design's cells (all, or the named generators: the run is split over processes)."""
    data = load()
    des = data["designs"][design]
    out = out_dir()
    gens = gens or CELLS[design]
    if any(g not in CELLS[design] for g in gens):
        raise SystemExit(f"{design} has the cells {CELLS[design]}")
    if design == "D80" and gens[0] == CELLS[design][0]:
        (out / "shift-wave-1-real.json").write_text(
            json.dumps({"checks": data["checks"], "level": data["level"]})
        )
    for gen in gens:
        t0 = time.time()
        seed = (SEED, DESIGNS.index(design), GENERATORS.index(gen))
        res = simulate(des, gen, seed, real=data["real"].get(gen))
        flat = {f"{arm}__{k}": v for arm, parts in res.items() for k, v in parts.items()}
        np.savez_compressed(out / f"shift-wave-1-{design}-{gen}.npz", **flat)
        print(f"{design} {gen}: {time.time() - t0:.0f} s", flush=True)


def _cell(out: Path, design: str, gen: str) -> dict[str, dict[str, np.ndarray]]:  # pragma: no cover
    z = np.load(out / f"shift-wave-1-{design}-{gen}.npz")
    res: dict[str, dict[str, np.ndarray]] = {}
    for key in z.files:
        arm, k = key.split("__")
        res.setdefault(arm, {})[k] = z[key]
    return res


def report() -> None:  # pragma: no cover - needs the run's files
    out = out_dir()
    real = json.loads((out / "shift-wave-1-real.json").read_text())
    obs = observed(real["checks"]["D80"]["ts"])
    obs_l = observed(real["level"]["ts"])
    obs51 = observed(real["checks"]["D51"]["ts"])
    tab: dict[str, Any] = {}
    pairs: dict[str, Any] = {}
    for design in DESIGNS:
        for gen in CELLS[design]:
            if not (out / f"shift-wave-1-{design}-{gen}.npz").exists():
                continue
            res = _cell(out, design, gen)
            o = obs if design == "D80" else obs51 if design == "D51" else None
            for arm, cell in res.items():
                tab[f"{design}/{gen}/{arm}"] = summarise(cell, o)
                if design == "D80":
                    tab[f"{design}/{gen}/{arm}"]["obs_level_pct"] = summarise(cell, obs_l)[
                        "obs_pct"
                    ]
            if "N" in res and "L" in res:
                wn = wave_stats(res["N"]["ts"])
                wl = wave_stats(res["L"]["ts"])
                rn = rank_top(res["N"]["t0"], res["N"]["ts"]) <= 2
                rl = rank_top(res["L"]["t0"], res["L"]["ts"]) <= 2
                d, se = paired_diff(rn, rl)
                pairs[f"{design}/{gen}"] = {
                    "wa_ratio": round(float(np.median(wn["WA"]) / np.median(wl["WA"])), 3),
                    "wa_share": round(float(np.mean(wn["WA"] > wl["WA"])), 3),
                    "a_ratio": round(float(np.median(wn["A"]) / np.median(wl["A"])), 3),
                    "rank2_diff": [round(100 * d, 2), round(100 * se, 2)],
                    "corr_t0": round(float(np.corrcoef(res["N"]["t0"], res["L"]["t0"])[0, 1]), 3),
                }
    verdict1 = rule1(tab, pairs) if all(f"D80/{g}" in pairs for g in PERSISTENT) else "n/a"
    doc = {
        "observed_W80": obs,
        "observed_W80_level": {**obs_l, "t0": real["level"]["t0"]},
        "observed_W51": {**obs51, "t0": real["checks"]["D51"]["t0"]},
        "checks": {k: {"t0": v["t0"], "max_gap": v["max_gap"]} for k, v in real["checks"].items()},
        "rule1": verdict1,
        "pairs": pairs,
        "cells": tab,
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "shift-wave-1.json").write_text(json.dumps(doc, indent=1) + "\n")
    (RESULTS / "shift-wave-1.md").write_text(markdown(doc))
    print(markdown(doc))


def markdown(doc: Mapping[str, Any]) -> str:
    """The results tables from the report's JSON document."""
    tab, pairs = doc["cells"], doc["pairs"]

    def pm(x: Sequence[float]) -> str:
        return f"{x[0]:.1f} ({x[1]:.1f})"

    def o(d: Mapping[str, float]) -> str:
        signed = ("median", "max")
        return ", ".join(f"{k} {v:+.2f}" if k in signed else f"{k} {v:.2f}" for k, v in d.items())

    lines = [
        "# shift-wave-1: results",
        "",
        "Card: `research/cards/shift-wave-1.md`. Code: `research/lib/shiftwave1.py`. One run,",
        "inputs from the cloud cache fetched on 2026-12-07. Rates in % with the binomial MC SE in",
        "brackets; nominal 4.9% for rank <= 2 of 41 and 4.8% for rank 1 of 21.",
        "",
        "## Code check and the real families",
        "",
        *[
            f"- {k}: batched fitter against `wide28.fit` on the real dose, 41 calendars: max gap "
            f"{v['max_gap']:.1e}; true t {v['t0']:+.3f}"
            for k, v in doc["checks"].items()
        ],
        f"- W80's real shifted family: {o(doc['observed_W80'])}",
        f"- W80's level dose (ln V, shown cell 10; true t {doc['observed_W80_level']['t0']:+.2f}):"
        f" {o({k: v for k, v in doc['observed_W80_level'].items() if k != 't0'})}",
        f"- W51's real shifted family: "
        f"{o({k: v for k, v in doc['observed_W51'].items() if k != 't0'})}",
        "",
        f"**Reading rule 1 (card): {doc['rule1']}.**",
        "",
        "## Rank rule: size by cell-arm (predicted side b > 0 unless stated)",
        "",
        "| Cell / arm | rank <= 2 of 41 | mirror side | rank 1 | near half, rank 1 of 21 | far"
        " half, rank 1 of 21 | FAR40 rank <= 2 | t >= 2 | t >= 2 and rank <= 2 | SD of true t |"
        " pooled SD of shifted t |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, c in tab.items():
        far = pm(c["far40_rank2_top"]) if "far40_rank2_top" in c else "-"
        lines.append(
            f"| {key} | {pm(c['rank2_top'])} | {pm(c['rank2_bot'])} | {pm(c['rank1_top'])} | "
            f"{pm(c['near1_top'])} | {pm(c['farhalf1_top'])} | {far} | {pm(c['t2'])} | "
            f"{pm(c['t2_rank2_top'])} | {c['sd_t0']:.2f} | {c['sd_shift_pooled']:.2f} |"
        )
    lines += [
        "",
        "## Nested IAAFT rank (first 1,000 draws; N arms and SD)",
        "",
        "| Cell / arm | IAAFT rank <= 2 | mirror | both ranks <= 2 | t >= 2 and shifted (same"
        " draws) | t >= 2 and IAAFT | t >= 2 and both | mirror: t <= -2 and both |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, c in tab.items():
        if "iaaft2_top" in c:
            lines.append(
                f"| {key} | {pm(c['iaaft2_top'])} | {pm(c['iaaft2_bot'])} | {pm(c['both2_top'])} |"
                f" {pm(c['t2_rank2_top_first'])} | {pm(c['t2_iaaft2_top'])} | "
                f"{pm(c['t2_both_top'])} | {pm(c['t2_both_bot'])} |"
            )
    lines += [
        "",
        "## Wave statistics of the shifted family (5 / 50 / 95% over draws)",
        "",
        "| Cell / arm | WA | A | LF | R1 | family median | family max | mean corr among shifted t"
        " | corr(true t, t_k): min at k, max at k"
        " | rank <= 2: high-WA half / low-WA half (post hoc, not on the card) |",
        "|---|---|---|---|---|---|---|---:|---|---|",
    ]

    def q3(x: Sequence[float], sign: bool = False) -> str:
        f = "{:+.2f}" if sign else "{:.2f}"
        return " / ".join(f.format(x[i]) for i in (0, 2, 4))

    for key, c in tab.items():
        lines.append(
            f"| {key} | {q3(c['WA'])} | {q3(c['A'])} | {q3(c['LF'])} | {q3(c['R1'])} | "
            f"{q3(c['median'], True)} | {q3(c['max'], True)} | {c['corr_among_shift_mean']:+.2f} |"
            f" {c['corr_t0_tk_min'][1]:+.2f} at {c['corr_t0_tk_min'][0]}, "
            f"{c['corr_t0_tk_max'][1]:+.2f} at {c['corr_t0_tk_max'][0]} | "
            f"{pm(c['rank2_top_hi_wave'])} / {pm(c['rank2_top_lo_wave'])} |"
        )
    lines += [
        "",
        "## Own-norm against level, paired on the same raw draws",
        "",
        "| Cell | median WA, N / L | ratio | share of draws WA_N > WA_L | ratio of median A | rank"
        " <= 2 rate, N minus L (paired SE) | corr of the two arms' true t |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for key, p in pairs.items():
        lines.append(
            f"| {key} | {tab[key + '/N']['WA'][2]:.2f} / {tab[key + '/L']['WA'][2]:.2f} | "
            f"{p['wa_ratio']:.2f} | {100 * p['wa_share']:.0f}% | {p['a_ratio']:.2f} | "
            f"{p['rank2_diff'][0]:+.1f} ({p['rank2_diff'][1]:.1f}) | {p['corr_t0']:+.2f} |"
        )
    lines += [
        "",
        "## Where the real families sit (percentile of the observed statistic among the draws)",
        "",
        "| Cell / arm | W80's family: WA | A | LF | R1 | median | max | W80's level-dose family:"
        " WA | A | LF | R1 | median | max |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    names = ("WA", "A", "LF", "R1", "median", "max")
    for key, c in tab.items():
        if "obs_level_pct" in c:
            lines.append(
                f"| {key} | "
                + " | ".join(f"{c['obs_pct'][k]:.1f}" for k in names)
                + " | "
                + " | ".join(f"{c['obs_level_pct'][k]:.1f}" for k in names)
                + " |"
            )
    d51 = [(k, c) for k, c in tab.items() if k.startswith("D51/") and "obs_pct" in c]
    if d51:
        lines += [
            "",
            "| Cell / arm | W51's family: WA | A | LF | R1 | median | max |",
            "|---|---:|---:|---:|---:|---:|---:|",
            *[
                f"| {k} | " + " | ".join(f"{c['obs_pct'][x]:.1f}" for x in names) + " |"
                for k, c in d51
            ],
        ]
    return "\n".join(lines) + "\n"


THIN = (25, 39, 53, 67, 81, 95)  # post hoc: shifts further apart than the 12-month overlap


def dose_memory(
    gen: str, n: int, seed: Sequence[int], real: np.ndarray | None = None
) -> dict[str, Any]:
    """Post hoc, dose side only: mean lag-1 autocorrelation and mean correlation rho_k of the
    row months' dose with its own shifted copies, over the first batch of a cell's draws."""
    far = gen in PHI
    n_raw = n + (KMAX_FAR if far else KMAX) + (0 if gen == "SD" else WINDOW)
    raw = raw_batch(np.random.default_rng(list(seed)), gen, n_raw, BATCH, real)
    out = {}
    for arm, d in arms_of(gen, raw).items():
        x0 = lagged(d, n, 0)
        z0 = (x0 - x0.mean(axis=0)) / x0.std(axis=0)

        def rho(k: int, d: np.ndarray = d, z0: np.ndarray = z0) -> float:
            xk = lagged(d, n, k)
            return float(((xk - xk.mean(axis=0)) / xk.std(axis=0) * z0).mean())

        rk = [rho(k) for k in SHIFTS]
        out[arm] = {
            "acf1": round(rho(1), 3),
            "rho_min": [int(SHIFTS[int(np.argmin(rk))]), round(min(rk), 3)],
            "rho_25": round(rk[0], 3),
        }
    return out


def posthoc() -> None:  # pragma: no cover - needs the run's files
    """Post hoc lines (not on the card), from the stored per-draw statistics: the thinned family,
    the rough number of independent placebos, the doses' memory, and where W80's real 1-month
    family sits."""
    out = out_dir()
    data = load()
    real = json.loads((out / "shift-wave-1-real.json").read_text())
    obs1 = observed(real["checks"]["D80h1"]["ts"])
    thin = [SHIFTS.index(k) for k in THIN]
    lines = [
        "# shift-wave-1: post hoc lines (not on the card)",
        "",
        "From the stored per-draw statistics of the one run; `research/lib/shiftwave1.py posthoc`.",
        "Thinned family: k = 25, 39, 53, 67, 81, 95 (rank 1 of 7, nominal 14.3%). Independent",
        "placebos (rough): 1 / P(rank 1 of 41) - 1. Dose memory: mean over the cell's first 200",
        "draws of the lag-1 autocorrelation and of rho_k (row months against the shifted copy).",
        "",
        "| Cell / arm | thinned, rank 1 of 7 (MC SE) | over nominal | rank <= 2 of 41 over nominal"
        " | independent placebos (rough) | dose acf1 | rho_k at 25 | lowest rho_k (at k) |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    pct = []
    for design in DESIGNS:
        des = data["designs"][design]
        for gen in CELLS[design]:
            res = _cell(out, design, gen)
            seed = (SEED, DESIGNS.index(design), GENERATORS.index(gen))
            mem = dose_memory(gen, des.n, seed, data["real"].get(gen))
            for arm, cell in res.items():
                t0, ts = cell["t0"], cell["ts"]
                top = rank_top(t0, ts)
                p7, se7 = rate_se(float((rank_top(t0, ts[:, thin]) == 1).sum()), len(t0))
                p1 = float((top == 1).mean())
                m = mem[arm]
                lines.append(
                    f"| {design}/{gen}/{arm} | {100 * p7:.1f} ({100 * se7:.1f}) | {7 * p7:.2f} | "
                    f"{float((top <= 2).mean()) / NOMINAL:.2f} | {1 / p1 - 1:.1f} | "
                    f"{m['acf1']:+.3f} | {m['rho_25']:+.2f} | {m['rho_min'][1]:+.2f} "
                    f"({m['rho_min'][0]}) |"
                )
                if design == "D80h1":
                    ws = {**wave_stats(ts), "median": np.median(ts, axis=1), "max": ts.max(axis=1)}
                    pct.append(
                        f"| {design}/{gen}/{arm} | "
                        + " | ".join(f"{percentile_of(v, ws[k]):.1f}" for k, v in obs1.items())
                        + " |"
                    )
    lines += [
        "",
        "W80's real dose against the 1-month outcome (the D80h1 code check's family): "
        + ", ".join(f"{k} {v:.2f}" for k, v in obs1.items())
        + ". Percentile among the draws:",
        "",
        "| Cell / arm | " + " | ".join(obs1) + " |",
        "|---|" + "---:|" * len(obs1),
        *pct,
        "",
    ]
    # W80's own 40 IAAFT surrogates (wide49: seed [4980, 1]) through the batched fitter, beside
    # the SD cell's 4,000 surrogates of the same dose
    des, real_d = data["designs"]["D80"], data["real"]["SD"]
    own = g2.iaaft_surrogates(np.random.default_rng([4980, 1]), real_d, N_SURR)
    t = fit_family(des, np.column_stack([real_d, own]), (0,))[:, 0]
    sd_t0 = _cell(out, "D80", "SD")["S"]["t0"]
    blocks = sd_t0.reshape(-1, N_SURR).std(axis=1, ddof=1)
    own_sd = float(t[1:].std(ddof=1))
    lines += [
        f"W80's own 40 IAAFT surrogates rebuilt (seed 4980): SD {own_sd:.2f}, "
        f"{100 * float(np.mean(np.abs(t[1:]) >= 2)):.1f}% past abs 2, min {t[1:].min():+.2f}, max "
        f"{t[1:].max():+.2f}, rank of the true t {int(1 + (t[1:] > t[0]).sum())} of 41. The SD "
        f"cell's 4,000 surrogates of the same dose: SD {sd_t0.std(ddof=1):.2f}, "
        f"{100 * float(np.mean(np.abs(sd_t0) >= 2)):.1f}% past abs 2; of its 100 blocks of 40, "
        f"{100 * float(np.mean(blocks <= own_sd)):.0f}% have an SD at or below W80's "
        f"(5 / 50 / 95% of the block SD: "
        + " / ".join(f"{v:.2f}" for v in np.quantile(blocks, [0.05, 0.5, 0.95]))
        + ").",
        "",
    ]
    (RESULTS / "shift-wave-1-posthoc.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":  # pragma: no cover
    if len(sys.argv) > 2 and sys.argv[1] == "run":
        run(sys.argv[2], tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else ())
    elif len(sys.argv) > 1 and sys.argv[1] == "report":
        report()
    elif len(sys.argv) > 1 and sys.argv[1] == "posthoc":
        posthoc()
    else:
        raise SystemExit(__doc__)
