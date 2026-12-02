"""Lane gate-null-4 (card research/cards/gate-null-4.md, pushed before any number).

Does a shared regime break in the outcome (the post-2009 US rally) push the earlier-dose
("shifted") null off-centre for slow 1991-2024 monthly doses, and does it make one predicted
sign easier to pass than the other?

    uv run python -I research/lib/gatenull4.py gates   # Part 1 + remedy flips (needs the cache)
    uv run python -I research/lib/gatenull4.py sim     # Parts 2-3 (needs French factors only)

Output: research/results/gate-null-4-gates.md, research/results/gate-null-4-sim.md.
"""

from __future__ import annotations

import functools
import math
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40


def mi(y: int, m: int) -> int:
    return 12 * y + m - 1


def ym(k: int) -> str:
    return f"{k // 12}-{k % 12 + 1:02d}"


CUT = mi(2009, 1)  # regime break: rows m >= 2009-01 (card m)
PRE_LAST = mi(2008, 12)  # remedy C: rows up to 2008-12


# ------------------------------------------------------------------ the statistic, vectorised


def nw_t_cols(
    y: np.ndarray, z: np.ndarray, x: np.ndarray, period: np.ndarray, lags: int
) -> tuple[np.ndarray, np.ndarray]:
    """(b, t) of each column of x in OLS of y on [x_j, z], Newey-West (Bartlett, `lags`) over
    the integer `period` distance; the same statistic as gatepower.dk_fit with one row per
    period, computed by Frisch-Waugh for many columns at once. y is (n,) or (n, J) (one
    outcome per column of x); z (n, p) holds the constant and controls; no NaN allowed."""
    q, _ = np.linalg.qr(z)
    xt = x - q @ (q.T @ x)
    yy = y if y.ndim == 2 else y[:, None]
    yt = yy - q @ (q.T @ yy)
    sxx = (xt * xt).sum(axis=0)
    b = (xt * yt).sum(axis=0) / sxx
    e = yt - xt * b
    a = xt * e
    p0 = (period - period.min()).astype(int)
    if len(np.unique(p0)) != len(p0):
        raise ValueError("one row per period expected")
    full = np.zeros((int(p0.max()) + 1, a.shape[1]))
    full[p0] = a
    s = (full * full).sum(axis=0)
    for lag in range(1, lags + 1):
        s += 2 * (1 - lag / (lags + 1)) * (full[lag:] * full[:-lag]).sum(axis=0)
    t = np.where(s > 0, b * sxx / np.sqrt(np.where(s > 0, s, 1.0)), np.nan)
    return b, t


def rank_pred(t: np.ndarray, placebo: np.ndarray, sign: int) -> np.ndarray:
    """Rank of the true t among placebos on the predicted side (1 = most extreme); t (S,),
    placebo (S, K). sign -1: 1 + #(placebo <= t); +1: 1 + #(placebo >= t)."""
    if sign < 0:
        return 1 + (placebo <= t[:, None]).sum(axis=1)
    return 1 + (placebo >= t[:, None]).sum(axis=1)


def gate_pass(
    t: np.ndarray,
    shift_t: np.ndarray,
    surr_t: np.ndarray | None,
    sign: int,
    centre: bool = False,
) -> np.ndarray:
    """The gate rule: sign * t >= 2 and rank <= 2 of 41 among the shifted calendars (and among
    the surrogates when given). centre=True (remedy A): the t condition reads
    sign * (t - median(shifted t)) >= 2."""
    tt = t - np.median(shift_t, axis=1) if centre else t
    ok = (sign * tt >= 2) & (rank_pred(t, shift_t, sign) <= 2)
    if surr_t is not None:
        ok &= rank_pred(t, surr_t, sign) <= 2
    out: np.ndarray = ok
    return out


def regime_delta(x: np.ndarray, months: np.ndarray, cut: int = CUT) -> float:
    """(mean of x for months >= cut minus mean before) / SD of x."""
    post = months >= cut
    if post.all() or not post.any():
        return math.nan
    return float((x[post].mean() - x[~post].mean()) / x.std(ddof=1))


# ------------------------------------------------------------------ synthetic doses


def ar1_paths(rng: np.random.Generator, n: int, s: int, phi: float) -> np.ndarray:
    """(n, s) stationary Gaussian AR(1) paths with unit marginal SD."""
    out = np.empty((n, s))
    out[0] = rng.standard_normal(s)
    sc = math.sqrt(1 - phi * phi)
    eps = rng.standard_normal((n, s)) * sc
    for i in range(1, n):
        out[i] = phi * out[i - 1] + eps[i]
    return out


def break_shape(months: np.ndarray, shape: str, delta: float) -> np.ndarray:
    """Added to the dose: 'none'; 'step' (delta from 2009-01 to the end); 'dip' (delta over
    2009-01 .. 2013-12, 60 months)."""
    if shape == "none":
        return np.zeros(len(months))
    if shape == "step":
        return np.where(months >= CUT, delta, 0.0)
    if shape == "dip":
        return np.where((months >= CUT) & (months < CUT + 60), delta, 0.0)
    raise ValueError(shape)


def phase_surr_batch(rng: np.random.Generator, x: np.ndarray, m: int) -> np.ndarray:
    """x (n, s) -> (n, s, m) phase-randomised surrogates of each column (as gatenull2's)."""
    n = x.shape[0]
    mu = x.mean(axis=0)
    f = np.fft.rfft(x - mu, axis=0)  # (nf, s)
    ph = rng.uniform(0, 2 * np.pi, (f.shape[0], x.shape[1], m))
    ph[0] = 0.0
    if n % 2 == 0:
        ph[-1] = 0.0
    sp = np.abs(f)[:, :, None] * np.exp(1j * ph)
    out: np.ndarray = np.fft.irfft(sp, n=n, axis=0) + mu[None, :, None]
    return out


@dataclass
class Outcome:
    months: np.ndarray  # row months (dose month m)
    y: np.ndarray
    z: np.ndarray  # constant + controls
    lags: int


@dataclass
class SimCell:
    phi: float
    shape: str = "none"
    delta: float = 0.0
    r2: float = 0.0  # planted share of the outcome's variance (power); 0 = null
    sign: int = -1  # sign of the planted effect
    sims: int = 2000
    seed: int = 0
    out: dict[str, float] = field(default_factory=dict)


def run_cell(oc: Outcome, cell: SimCell, d0: int, d1: int, batch: int = 100) -> dict[str, float]:
    """One simulation cell against the fixed real outcome. The dose covers months d0..d1."""
    dm = np.arange(d0, d1 + 1)
    rows = oc.months
    idx0 = rows - d0
    sh = np.array(SHIFTS)
    zb = np.column_stack([oc.z, (rows >= CUT).astype(float)])
    pre = rows <= PRE_LAST
    shape_id = {"none": 0, "step": 1, "dip": 2}[cell.shape]
    rng = np.random.default_rng(
        [cell.seed, round(cell.phi * 1000), shape_id, round(-cell.delta * 10), cell.sign + 1]
    )
    ysd = float(oc.y.std())
    keys = ["sq_shift", "sq_both", "A_shift", "A_both", "B_shift", "B_both", "C_shift", "C_both"]
    acc: dict[str, list[np.ndarray]] = {f"{k}_{s}": [] for k in keys for s in ("neg", "pos")}
    acc.update({"rank_neg": [], "rank_pos": [], "med": [], "med_surr": [], "t": []})
    done = 0
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        x = ar1_paths(rng, len(dm), s, cell.phi) + break_shape(dm, cell.shape, cell.delta)[:, None]
        sur = phase_surr_batch(rng, x, N_SURR)  # (n, s, m)
        xt = x[idx0]  # (rows, s)
        xs = np.stack([x[idx0 - k] for k in sh], axis=2)  # (rows, s, 40)
        xu = sur[idx0]  # (rows, s, 40)
        xall = np.concatenate([xt[:, :, None], xs, xu], axis=2)  # (rows, s, 81)
        if cell.r2 > 0:
            beta = cell.sign * math.sqrt(cell.r2 / (1 - cell.r2)) * ysd
            ys = oc.y[:, None] + beta * xt  # (rows, s)
        else:
            ys = np.repeat(oc.y[:, None], s, axis=1)
        yrep = np.repeat(ys, 81, axis=1)
        flat = xall.reshape(len(rows), s * 81)
        res = {}
        for name, z, mask in (("sq", oc.z, None), ("B", zb, None), ("C", oc.z, pre)):
            if mask is None:
                _, t = nw_t_cols(yrep, z, flat, rows, oc.lags)
            else:
                _, t = nw_t_cols(yrep[mask], z[mask], flat[mask], rows[mask], oc.lags)
            res[name] = t.reshape(s, 81)
        for name, tt in res.items():
            t0, ts, tu = tt[:, 0], tt[:, 1:41], tt[:, 41:]
            for sg, lab in ((-1, "neg"), (1, "pos")):
                if name == "sq":
                    acc[f"sq_shift_{lab}"].append(gate_pass(t0, ts, None, sg))
                    acc[f"sq_both_{lab}"].append(gate_pass(t0, ts, tu, sg))
                    acc[f"A_shift_{lab}"].append(gate_pass(t0, ts, None, sg, centre=True))
                    acc[f"A_both_{lab}"].append(gate_pass(t0, ts, tu, sg, centre=True))
                    acc[f"rank_{lab}"].append(rank_pred(t0, ts, sg) <= 2)
                else:
                    acc[f"{name}_shift_{lab}"].append(gate_pass(t0, ts, None, sg))
                    acc[f"{name}_both_{lab}"].append(gate_pass(t0, ts, tu, sg))
            if name == "sq":
                acc["med"].append(np.median(ts, axis=1))
                acc["med_surr"].append(np.median(tu, axis=1))
                acc["t"].append(t0)
        done += s
    out: dict[str, float] = {}
    for k, v in acc.items():
        a = np.concatenate(v)
        if k in ("med", "med_surr", "t"):
            out[f"{k}_mean"] = float(a.mean())
            out[f"{k}_q05"] = float(np.quantile(a, 0.05))
            out[f"{k}_q95"] = float(np.quantile(a, 0.95))
            if k == "med":
                out["med_le_m080"] = float(np.mean(a <= -0.80))
        else:
            out[k] = float(100 * a.mean())
    return out


# ------------------------------------------------------------------ real gates (Part 1)


@dataclass
class Gate:
    gid: str
    name: str
    sign: int
    lag: int  # fit month = card month + lag
    months: np.ndarray  # fit-index row months
    y: np.ndarray
    z: np.ndarray
    lags: int
    dose: dict[int, float]
    surrogates: list[dict[int, float]]
    stored_t: float
    stored_med: float
    family: str


def _x(d: Mapping[int, float], months: np.ndarray, k: int = 0) -> np.ndarray:
    return np.array([d.get(int(m) - k, math.nan) for m in months])


def gate_ts(
    g: Gate, z: np.ndarray | None = None, mask: np.ndarray | None = None
) -> tuple[float, float, np.ndarray, np.ndarray]:
    """(b, t, shifted t (40), surrogate t (40)) on the gate's rows (optionally masked, with
    other controls). Columns with missing dose drop their own rows (a per-column fit)."""
    zz = g.z if z is None else z
    keep = np.ones(len(g.months), bool) if mask is None else mask
    cols = [_x(g.dose, g.months)] + [_x(g.dose, g.months, k) for k in SHIFTS]
    cols += [_x(s, g.months) for s in g.surrogates]
    bs, ts = [], []
    for c in cols:
        ok = keep & ~np.isnan(c)
        b, t = nw_t_cols(g.y[ok], zz[ok], c[ok][:, None], g.months[ok], g.lags)
        bs.append(float(b[0]))
        ts.append(float(t[0]))
    return bs[0], ts[0], np.array(ts[1:41]), np.array(ts[41:])


def _wide28_rows(
    build: Callable[..., dict[int, tuple[float, dict[str, float]]]],
    args: Sequence[object],
    spec: object,
    dose: Mapping[int, float],
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rows = {m: r for m, r in build(*args, spec).items() if m in dose}
    ms = np.array(sorted(rows))
    y = np.array([rows[int(m)][0] for m in ms])
    ctrl = spec.ctrl  # type: ignore[attr-defined]
    z = np.column_stack([np.ones(len(ms))] + [[rows[int(m)][1][k] for m in ms] for k in ctrl])
    return ms, y, z


def load_gates() -> list[Gate]:  # pragma: no cover - needs the cache
    import gatenull2
    import long_x
    import wide27
    import wide28
    import wide29
    import wide30
    import wide31
    import xlrd  # type: ignore[import-untyped]

    from grimstrade.cache import cache_root

    root = cache_root()
    mkt, daily = wide31._load_returns(root)
    gates: list[Gate] = []

    def add(
        gid: str,
        name: str,
        sign: int,
        lag: int,
        spec: object,
        dose: dict[int, float],
        full: dict[int, float],
        fam: str,
        seed: int,
        st: float,
        smed: float,
        builder: Callable[..., dict[int, tuple[float, dict[str, float]]]] = wide28.build,
        bargs: Sequence[object] = (),
    ) -> None:
        ms, y, z = _wide28_rows(builder, bargs or (mkt, daily), spec, dose)
        sur = gatenull2.surrogate_doses(full, fam, N_SURR, seed)
        gates.append(Gate(gid, name, sign, lag, ms, y, z, spec.lags, dose, sur, st, smed, fam))  # type: ignore[attr-defined]

    # W44 revision-noise (wide27): b > 0, rows 1990-01 .. 2025-07, h 3, NW 3
    vs = wide27.parse_vintages(long_x.xlsx_rows(root / wide27.EMPLOY, "employ"))
    m27 = wide27.parse_factors(
        zipfile.ZipFile(root / wide27.FACTORS)
        .read(zipfile.ZipFile(root / wide27.FACTORS).namelist()[0])
        .decode("latin-1")
    )
    d44 = wide27.dose_series(vs)
    f44 = {v: d44[v] for v in sorted(d44) if v <= wide27.ROW_LAST}
    add(
        "W44",
        "revision-noise",
        1,
        0,
        wide27.Spec(),
        d44,
        f44,
        "phase",
        wide27.SEED,
        0.24,
        0.53,
        builder=wide27.build,
        bargs=(vs, m27),
    )
    # W45 arms-fear (wide28): b > 0, rows 2008-08 .. 2023-09, h 3, NW 3
    import csv

    with (root / wide28.NICS).open(newline="") as f:
        d45 = wide28.dose_series(wide28.parse_nics(list(csv.DictReader(f))))
    add("W45", "arms-fear", 1, 0, wide28.Spec(), d45, d45, "iaaft", wide28.SEED, 3.50, 0.30)
    # W46 ipo-heat (wide29): b < 0
    rows = wide29.read_sheet((root / wide29.IPO).read_bytes())
    n = {m: v for m, v in wide29.parse_ipo(rows).items() if m <= wide29.LAST}
    d46 = wide29.heat(n)
    sp46 = wide28.Spec(h=12, lags=12, first=wide29.ROW_FIRST, last=wide29.ROW_LAST)
    add("W46", "ipo-heat", -1, 0, sp46, d46, d46, "phase", wide29.SEED, -1.09, -0.09)
    # W47 payout-ratio (wide30): b > 0
    sheet = xlrd.open_workbook(str(root / wide30.SHILLER)).sheet_by_name("Data")
    raw = wide30.parse_shiller([sheet.row_values(i) for i in range(sheet.nrows)])
    d47 = wide30.reindex(wide30.detrend({m: v for m, v in raw.items() if m <= wide30.LAST}))
    sp47 = wide28.Spec(h=12, lags=12, first=wide30.ROW_FIRST, last=wide30.ROW_LAST)
    add("W47", "payout-ratio", 1, wide30.LAG, sp47, d47, d47, "iaaft", wide30.SEED, 0.80, 0.56)
    # W48 inventory-build, W49 bank-births (wide31): b < 0
    inv = wide31.parse_fred((root / wide31.INVENTORY).read_text())
    d48 = wide30.reindex(wide31.w48_dose(inv), 2)
    sp48 = wide28.Spec(h=12, lags=12, first=mi(1991, 1) + 2, last=mi(2024, 7) + 2)
    add("W48", "inventory-build", -1, 2, sp48, d48, d48, "phase", 2748, 0.58, 0.06)
    d49 = wide30.reindex(wide29.heat(wide31.births(wide31._fdic(root))), 3)
    sp49 = wide28.Spec(h=12, lags=12, first=mi(1991, 1) + 3, last=mi(2024, 6) + 3)
    add("W49", "bank-births", -1, 3, sp49, d49, d49, "iaaft", 2749, -1.20, -0.80)
    gates.append(_w36())
    return gates


def _w36() -> Gate:  # pragma: no cover - needs the cache
    import wide22
    import wide22_events as ev

    ind, _res, mkt = wide22.load()
    g = ev.yoy(ind)
    y = {m - ev.LAG: v for m, v in mkt.items()}
    months = [m for m in sorted(g) if m in y]
    allm = np.arange(months[0], months[-1] + 1)
    yy = np.array([y[int(m)] for m in allm])
    sur = ev.phase_surrogates(g)
    return Gate(
        "W36",
        "grid-load-premium",
        -1,
        0,
        allm,
        yy,
        np.ones((len(allm), 1)),
        3,
        g,
        sur,
        -2.31,
        -0.44,
        "phase",
    )


def verdict_text(sign: int, tt: float, s1: np.ndarray, s2: np.ndarray, centre: bool = False) -> str:
    """One verdict cell: t (centred for remedy A), ranks among shifted / surrogate t, and
    pass or fail under shifted-only / both."""
    a = np.array([tt])
    sh = gate_pass(a, s1[None, :], None, sign, centre)[0]
    bo = gate_pass(a, s1[None, :], s2[None, :], sign, centre)[0]
    r1 = int(rank_pred(a, s1[None, :], sign)[0])
    r2 = int(rank_pred(a, s2[None, :], sign)[0])
    tc = tt - float(np.median(s1)) if centre else tt
    return f"t {tc:+.2f}, ranks {r1}/{r2}: {'pass' if sh else 'fail'} / {'pass' if bo else 'fail'}"


def gates_report() -> str:  # pragma: no cover - needs the cache
    gates = load_gates()
    lines = [
        "# gate-null-4, Part 1: the real gates",
        "",
        "Code: `research/lib/gatenull4.py gates` (one run). Rows by card month m; the",
        "regime dummy is 1 for m >= 2009-01. Delta = (post-2008 mean - earlier mean) / SD of",
        "the dose on the gate rows. Predicted sign: - for b < 0 (W36, W46, W48, W49).",
        "",
        "| Gate | sign | rows | t (stored) | shifted median (stored) | surr. median | Delta_0 "
        "| median Delta_k | corr(t_k, Delta_k) | slope t on Delta |",
        "|---|:-:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    pooled_t: list[float] = []
    pooled_d: list[float] = []
    flips = [
        "",
        "## Verdicts under the remedies (descriptive)",
        "",
        "| Gate | status quo (shift / both) | A centre | B regime dummy | C rows <= 2008-12 |",
        "|---|---|---|---|---|",
    ]
    per_k = ["", "## Shifted t and Delta_k by k", ""]
    for g in gates:
        card = g.months - g.lag
        b, t, ts, tu = gate_ts(g)
        x0 = _x(g.dose, g.months)
        ok0 = ~np.isnan(x0)
        d0 = regime_delta(x0[ok0], card[ok0])
        dk = []
        for k in SHIFTS:
            xk = _x(g.dose, g.months, k)
            ok = ~np.isnan(xk)
            dk.append(regime_delta(xk[ok], card[ok]))
        dka = np.array(dk)
        good = ~np.isnan(dka)
        corr = float(np.corrcoef(ts[good], dka[good])[0, 1]) if good.sum() > 2 else math.nan
        slope = float(np.polyfit(dka[good], ts[good], 1)[0]) if good.sum() > 2 else math.nan
        pooled_t += list(ts[good])
        pooled_d += list(dka[good])
        lines.append(
            f"| {g.gid} `{g.name}` | {'+' if g.sign > 0 else '-'} | {len(g.months)} | "
            f"{t:+.2f} ({g.stored_t:+.2f}) | {np.median(ts):+.2f} ({g.stored_med:+.2f}) | "
            f"{np.median(tu):+.2f} | {d0:+.2f} | {np.nanmedian(dka):+.2f} | {corr:+.2f} | "
            f"{slope:+.2f} |"
        )
        per_k.append(
            f"{g.gid}: "
            + ", ".join(f"{k}: {a:+.2f}/{d:+.2f}" for k, a, d in zip(SHIFTS, ts, dka, strict=True))
        )

        verdict = functools.partial(verdict_text, g.sign)

        zb = np.column_stack([g.z, (card >= CUT).astype(float)])
        pre = card <= PRE_LAST
        vb = verdict(*gate_ts(g, z=zb)[1:]) if 0 < (card >= CUT).sum() < len(card) - 10 else "n/a"
        vc = verdict(*gate_ts(g, mask=pre)[1:]) if pre.sum() >= 60 else "n/a (< 60 rows)"
        flips.append(
            f"| {g.gid} | {verdict(t, ts, tu)} | {verdict(t, ts, tu, True)} | {vb} | {vc} |"
        )
    pt, pd = np.array(pooled_t), np.array(pooled_d)
    lines += [
        "",
        f"Pooled over gates and k ({len(pt)} placebo t): corr(t_k, Delta_k) "
        f"{np.corrcoef(pt, pd)[0, 1]:+.2f}, slope {np.polyfit(pd, pt, 1)[0]:+.2f} t per "
        "SD of regime shift.",
    ]
    lines += [
        "",
        "Verdict cells: t (centred for A), rank of the true t among the 40 shifted /",
        "40 surrogate t on the predicted side, then pass or fail for shifted-only / both.",
    ]
    return "\n".join(lines + flips + per_k) + "\n"


# ------------------------------------------------------------------ simulation (Parts 2-3)


def real_outcome(h: int = 12) -> Outcome:  # pragma: no cover - needs the cache
    import wide28
    import wide31

    from grimstrade.cache import cache_root

    mkt, daily = wide31._load_returns(cache_root())
    spec = wide28.Spec(h=h, lags=h, first=mi(1991, 1), last=mi(2024, 9))
    rows = wide28.build(mkt, daily, spec)
    ms = np.array(sorted(rows))
    y = np.array([rows[int(m)][0] for m in ms])
    z = np.column_stack([np.ones(len(ms))] + [[rows[int(m)][1][k] for m in ms] for k in spec.ctrl])
    return Outcome(ms, y, z, h)


SIZE_CELLS = [
    (phi, shape, delta)
    for phi in (0.95, 0.98, 0.99)
    for shape, delta in (("none", 0.0), ("step", -0.5), ("step", -1.0), ("dip", -1.0))
]


def sim_report(sims: int = 2000) -> str:  # pragma: no cover - needs the cache
    oc = real_outcome(12)
    d0, d1 = mi(1966, 1), mi(2025, 10)
    lines = [
        "# gate-null-4, Parts 2-3: simulation against the real US market",
        "",
        f"Outcome: French Mkt-RF summed over m+2..m+13, controls c12 c1 rv, NW 12, rows "
        f"{ym(int(oc.months[0]))} .. {ym(int(oc.months[-1]))} ({len(oc.months)}). Dose: "
        f"AR(1) over {ym(d0)} .. {ym(d1)}, unit SD, plus a break. {sims} simulations per "
        "cell. Rates in %. 'neg' = a b < 0 prediction, 'pos' = b > 0.",
        "",
        "## Size: shifted-null centre and false passes",
        "",
        "| phi | break | med shifted: mean (5/95%) | P(med <= -0.80) | med surr | "
        "rank-only neg / pos | shift-only neg / pos | both neg / pos |",
        "|---:|---|---|---:|---:|---|---|---|",
    ]
    rem = [
        "",
        "## Remedies under the null (false passes, %, neg / pos)",
        "",
        "| phi | break | status quo both | A centre both | B dummy both | C pre-2009 both | "
        "A shift | B shift | C shift |",
        "|---:|---|---|---|---|---|---|---|---|",
    ]
    for phi, shape, delta in SIZE_CELLS:
        o = run_cell(oc, SimCell(phi, shape, delta, sims=sims, seed=4), d0, d1)
        br = "none" if shape == "none" else f"{shape} {delta:+.1f}"

        def pr(k: str, o: dict[str, float] = o) -> str:
            return f"{o[k + '_neg']:.1f} / {o[k + '_pos']:.1f}"

        lines.append(
            f"| {phi} | {br} | {o['med_mean']:+.2f} ({o['med_q05']:+.2f} / {o['med_q95']:+.2f}) "
            f"| {100 * o['med_le_m080']:.1f} | {o['med_surr_mean']:+.2f} | "
            f"{o['rank_neg']:.1f} / {o['rank_pos']:.1f} | {pr('sq_shift')} | {pr('sq_both')} |"
        )
        rem.append(
            f"| {phi} | {br} | {pr('sq_both')} | {pr('A_both')} | {pr('B_both')} | "
            f"{pr('C_both')} | {pr('A_shift')} | {pr('B_shift')} | {pr('C_shift')} |"
        )
    pw = [
        "",
        "## Power (effect planted: dose explains 5% of the outcome's variance)",
        "",
        "| phi | break | planted sign | status quo both | A both | B both | C both | "
        "status quo shift | A shift | B shift | C shift |",
        "|---:|---|:-:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for phi in (0.95, 0.98, 0.99):
        for shape, delta in (("none", 0.0), ("step", -1.0)):
            for sg in (-1, 1):
                o = run_cell(
                    oc, SimCell(phi, shape, delta, r2=0.05, sign=sg, sims=sims // 2, seed=5), d0, d1
                )
                lab = "neg" if sg < 0 else "pos"
                br = "none" if shape == "none" else f"{shape} {delta:+.1f}"
                pw.append(
                    f"| {phi} | {br} | {'-' if sg < 0 else '+'} | "
                    + " | ".join(
                        f"{o[k + '_' + lab]:.1f}"
                        for k in (
                            "sq_both",
                            "A_both",
                            "B_both",
                            "C_both",
                            "sq_shift",
                            "A_shift",
                            "B_shift",
                            "C_shift",
                        )
                    )
                    + " |"
                )
    oc3 = real_outcome(3)
    sh = [
        "",
        "## Shown: the 3-month outcome (m+2..m+4, NW 3), phi 0.98",
        "",
        "| break | med shifted | shift-only neg / pos | both neg / pos | B both neg / pos |",
        "|---|---:|---|---|---|",
    ]
    for shape, delta in (("none", 0.0), ("step", -1.0), ("dip", -1.0)):
        o = run_cell(oc3, SimCell(0.98, shape, delta, sims=sims, seed=6), d0, d1)
        br = "none" if shape == "none" else f"{shape} {delta:+.1f}"
        sh.append(
            f"| {br} | {o['med_mean']:+.2f} | {o['sq_shift_neg']:.1f} / "
            f"{o['sq_shift_pos']:.1f} | {o['sq_both_neg']:.1f} / {o['sq_both_pos']:.1f} | "
            f"{o['B_both_neg']:.1f} / {o['B_both_pos']:.1f} |"
        )
    return "\n".join(lines + rem + pw + sh) + "\n"


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    if arg == "gates":
        text = gates_report()
        (RESULTS / "gate-null-4-gates.md").write_text(text)
    elif arg == "sim":
        text = sim_report()
        (RESULTS / "gate-null-4-sim.md").write_text(text)
    else:
        raise SystemExit("usage: gatenull4.py gates|sim")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
