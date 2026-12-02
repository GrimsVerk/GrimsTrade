"""Lane panel-cycle-1 (research/cards/panel-cycle-1.md; card pushed before any number).

Descriptive only, no gate: does the cross-country relative-return panel (hhcredit1's outcome,
21 markets; houseval1's 18 IHPD markets) have its own slow cycle (reversal or continuation of
relative returns about 6 and 8-10 years apart), and how much of the leaning shifted nulls of
W53-W56 and W59 does it explain?

- Part A: 100 y ~ L6 + L9 + c12 + c36 + market dummies, Driscoll-Kraay (full covariance), Wald
  chi2(2) on (L6, L9); shown cells beside it.
- Part B: own-lag profile on the shifted grid k = 13..52, variance ratios and the 6-10-year
  spectral band share against a calendar-year block bootstrap.
- Part C: each gate's shifted family on its rows with L6/L9 defined, with and without L6/L9 as
  controls; explained share of the lean against a derangement benchmark.

No download: cached French international returns and each gate's cached dose inputs through
the existing loaders (imported, not edited). The cached files are untrusted downloads: run with
`python -I`.

    uv run python -I research/lib/panelcycle1.py   # -> results/panel-cycle-1.md

Pure functions are tested offline in tests/test_panelcycle1.py.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hhcredit1 as hc  # noqa: E402
import panelnull as pn  # noqa: E402
from wide25 import wsum  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
LAGS = hc.LAGS  # DK lags (quarters)
SHIFTS = hc.SHIFTS  # 13..52
SEED_BOOT = 7171
SEED_BENCH = 7272
N_BOOT = 1000
N_BENCH = 200
VR_Q = tuple(range(12, 145, 12))  # months
BAND = (6.0, 10.0)  # years, spectral band
MIN_YEARS = 30
LAST_YEAR = 2024  # Part B uses whole calendar years through 2024

# Lag blocks (months before m = last month of decision quarter d), inclusive: (from, to) back.
BLOCKS: dict[str, tuple[int, int]] = {
    "L4": (36, 59),  # years 3-5 before d (wider cell only)
    "L6": (60, 83),  # years 5-7
    "L9": (84, 119),  # years 7-10
    "L12": (120, 155),  # years 10-13 (wider cell only)
}

# Leaning bands from the records (card).
GATE_BANDS: dict[str, tuple[int, int]] = {
    "W53": (27, 33),
    "W54": (24, 37),
    "W55": (24, 41),
    "W56": (32, 41),
    "W59": (24, 27),
}
# Record values to reproduce: true t, shifted median, rows.
CHECKS: dict[str, tuple[float, float, int]] = {
    "W53": (-2.71, -0.91, 3114),
    "W54": (-1.20, -1.21, 3077),
    "W55": (-1.37, -0.74, 2500),
    "W56": (-2.24, -1.21, 2615),
    "W59": (-0.23, -0.44, 3030),
}

Ret = Mapping[str, Mapping[int, float]]  # market -> month -> relative log return


# ------------------------------------------------------------------ rows


def block(e: Mapping[int, float], m: int, back: tuple[int, int]) -> float:
    """Sum of e over months m - back[1] .. m - back[0] (NaN if any is missing)."""
    return wsum(e, m - back[1], m - back[0])


def year_lag(e: Mapping[int, float], m: int, k: int) -> float:
    """Y_k: e summed over the twelve months ending k quarters before m (m-3k-11 .. m-3k)."""
    return wsum(e, m - 3 * k - 11, m - 3 * k)


@dataclass(frozen=True)
class CRow:
    i: str
    d: int
    y: float
    c12: float
    c36: float
    lag: Mapping[str, float]  # block name -> value (NaN when undefined)


def cycle_rows(
    e: Ret, d0: int = hc.ROW_FIRST, d1: int = hc.ROW_LAST, need: Sequence[str] = ("L6", "L9")
) -> list[CRow]:
    """Every (i, d), d0 <= d <= d1, with y, c12, c36 and the blocks in `need` defined; every
    block of BLOCKS is stored (NaN where undefined)."""
    out = []
    for i in sorted(e):
        ei = e[i]
        if not ei:
            continue
        lo, hi = min(ei) // 3, max(ei) // 3
        for d in range(max(d0, lo), min(d1, hi) + 1):
            m = hc.qend_month(d)
            y = wsum(ei, m + 1, m + hc.H)
            c12 = wsum(ei, m - 11, m)
            c36 = wsum(ei, m - 35, m)
            if any(math.isnan(v) for v in (y, c12, c36)):
                continue
            lag = {n: block(ei, m, b) for n, b in BLOCKS.items()}
            if any(math.isnan(lag[n]) for n in need):
                continue
            out.append(CRow(i, d, y, c12, c36, lag))
    return out


# ------------------------------------------------------------------ statistics


def dk_cov(
    x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int = LAGS
) -> tuple[np.ndarray, np.ndarray]:
    """(coefficients, Driscoll-Kraay covariance): `gatepower.dk_fit`'s estimator with the full
    matrix (scores summed by integer period, Bartlett weights over period distance). No
    constant added; x must have full column rank."""
    inv = np.linalg.inv(x.T @ x)
    b = inv @ (x.T @ y)
    u = y - x @ b
    p0 = (period - period.min()).astype(int)
    s = np.zeros((int(p0.max()) + 1, x.shape[1]))
    np.add.at(s, p0, x * u[:, None])
    meat = s.T @ s
    for lag in range(1, lags + 1):
        g = s[lag:].T @ s[:-lag]
        meat += (1 - lag / (lags + 1)) * (g + g.T)
    return b, inv @ meat @ inv


def wald(b: np.ndarray, v: np.ndarray, idx: Sequence[int]) -> tuple[float, float]:
    """(chi2, p) of b[idx] = 0 with covariance v."""
    bb = b[list(idx)]
    vv = v[np.ix_(list(idx), list(idx))]
    chi = float(bb @ np.linalg.solve(vv, bb))
    q = len(idx)
    # chi2 survival for q = 1 or 2 in closed form
    if q == 2:
        p = math.exp(-chi / 2)
    elif q == 1:
        p = math.erfc(math.sqrt(chi / 2))
    else:  # pragma: no cover - not used
        raise ValueError("q must be 1 or 2")
    return chi, p


def design(
    rows: Sequence[CRow], regs: Sequence[str], controls: bool = True
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(x, 100 y, d): columns regs (block names, times 100), c12, c36 (times 100) if controls,
    then one dummy per market."""
    cs = sorted({r.i for r in rows})
    ci = {c: j for j, c in enumerate(cs)}
    nr = len(regs) + (2 if controls else 0)
    x = np.zeros((len(rows), nr + len(cs)))
    y = np.empty(len(rows))
    per = np.empty(len(rows), dtype=int)
    for n, r in enumerate(rows):
        for j, g in enumerate(regs):
            x[n, j] = 100.0 * r.lag[g]
        if controls:
            x[n, len(regs)] = 100.0 * r.c12
            x[n, len(regs) + 1] = 100.0 * r.c36
        x[n, nr + ci[r.i]] = 1.0
        y[n] = 100.0 * r.y
        per[n] = r.d
    return x, y, per


@dataclass(frozen=True)
class Fit:
    b: tuple[float, ...]
    t: tuple[float, ...]
    chi2: float
    p: float
    n: int


def fit_blocks(rows: Sequence[CRow], regs: Sequence[str], test: Sequence[str]) -> Fit:
    """100 y ~ regs + c12 + c36 + dummies, DK; b and t for regs, Wald on `test`."""
    x, y, per = design(rows, regs)
    b, v = dk_cov(x, y, per)
    se = np.sqrt(np.diag(v))
    chi, p = wald(b, v, [regs.index(g) for g in test])
    k = len(regs)
    return Fit(
        tuple(float(z) for z in b[:k]),
        tuple(float(z) for z in (b[:k] / se[:k])),
        chi,
        p,
        len(rows),
    )


def fama_macbeth(
    rows: Sequence[CRow], regs: Sequence[str], nw: int = 4, min_rows: int = 8
) -> tuple[tuple[float, ...], tuple[float, ...], int]:
    """Mean per-quarter OLS slopes (constant, regs, c12, c36) and Newey-West t; quarters with at
    least min_rows rows."""
    by: dict[int, list[CRow]] = {}
    for r in rows:
        by.setdefault(r.d, []).append(r)
    sl = []
    k = len(regs)
    for _, rr in sorted(by.items()):
        if len(rr) < max(min_rows, k + 4):
            continue
        x = np.array([[1.0, *(100 * r.lag[g] for g in regs), 100 * r.c12, 100 * r.c36] for r in rr])
        y = np.array([100 * r.y for r in rr])
        b = np.linalg.lstsq(x, y, rcond=None)[0]
        sl.append(b[1 : 1 + k])
    s = np.array(sl)
    n = len(s)
    u = s - s.mean(axis=0)
    var = (u * u).sum(axis=0) / n
    for lag in range(1, nw + 1):
        var += 2 * (1 - lag / (nw + 1)) * (u[lag:] * u[:-lag]).sum(axis=0) / n
    mean = s.mean(axis=0)
    return tuple(mean.tolist()), tuple((mean / np.sqrt(var / n)).tolist()), n


def own_lag_profile(rows: Sequence[CRow], e: Ret, shifts: Sequence[int] = SHIFTS) -> list[Fit]:
    """Per k: 100 y ~ Y_k + c12 + c36 + dummies (DK) on rows with Y_k defined."""
    out = []
    for k in shifts:
        rr = []
        for r in rows:
            v = year_lag(e[r.i], hc.qend_month(r.d), k)
            if not math.isnan(v):
                rr.append(CRow(r.i, r.d, r.y, r.c12, r.c36, {"Y": v}))
        out.append(fit_blocks(rr, ["Y"], ["Y"]))
    return out


# ------------------------------------------------------------------ variance ratio, spectrum


def by_year(e: Ret, last_year: int = LAST_YEAR) -> dict[str, dict[int, list[float]]]:
    """market -> calendar year -> that year's monthly e in order (years <= last_year)."""
    out: dict[str, dict[int, list[float]]] = {}
    for c, s in e.items():
        yy: dict[int, list[float]] = {}
        for m in sorted(s):
            if m // 12 <= last_year:
                yy.setdefault(m // 12, []).append(s[m])
        out[c] = yy
    return out


def variance_ratio(x: np.ndarray, q: int) -> float:
    """var of overlapping q-sums of demeaned x / (q var(x))."""
    z = x - x.mean()
    c = np.concatenate([[0.0], np.cumsum(z)])
    sq = c[q:] - c[:-q]
    return float((sq @ sq) / len(sq)) / (q * float(z @ z) / len(z))


def pooled_vr(series: Mapping[str, np.ndarray], qs: Sequence[int] = VR_Q) -> list[float]:
    """Month-weighted mean over markets of VR(q); a market enters a q only with > 2q months."""
    out = []
    for q in qs:
        num = den = 0.0
        for x in series.values():
            if len(x) > 2 * q:
                num += len(x) * variance_ratio(x, q)
                den += len(x)
        out.append(num / den if den else math.nan)
    return out


def band_share(a: np.ndarray, band: tuple[float, float] = BAND) -> float:
    """Share of the (demeaned) periodogram at Fourier periods within band (years)."""
    z = a - a.mean()
    n = len(z)
    p = np.abs(np.fft.rfft(z)) ** 2
    j = np.arange(len(p))
    ok = j >= 1
    per = np.where(ok, n / np.maximum(j, 1), np.inf)
    inb = ok & (per >= band[0]) & (per <= band[1])
    tot = float(p[ok].sum())
    return float(p[inb].sum()) / tot if tot > 0 else math.nan


def mean_band_share(annual: Mapping[str, np.ndarray], min_years: int = MIN_YEARS) -> float:
    v = [band_share(a) for a in annual.values() if len(a) >= min_years]
    return float(np.mean(v)) if v else math.nan


def resample(
    yrs: Mapping[str, Mapping[int, Sequence[float]]], order: Sequence[int]
) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """(monthly series, annual sums of full years) per market, its years taken in `order`."""
    mon: dict[str, np.ndarray] = {}
    ann: dict[str, np.ndarray] = {}
    for c, yy in yrs.items():
        ms: list[float] = []
        an: list[float] = []
        for y in order:
            v = yy.get(y)
            if v:
                ms.extend(v)
                if len(v) == 12:
                    an.append(sum(v))
        mon[c] = np.array(ms)
        ann[c] = np.array(an)
    return mon, ann


def year_bootstrap(
    yrs: Mapping[str, Mapping[int, Sequence[float]]], n: int, seed: int
) -> tuple[list[float], list[list[float]], list[float]]:
    """(real VRs + band share appended as last item, bootstrap VR lists, bootstrap shares):
    whole calendar years of the cross-section drawn with replacement."""
    years = sorted({y for yy in yrs.values() for y in yy})
    mon, ann = resample(yrs, years)
    real = [*pooled_vr(mon), mean_band_share(ann)]
    rng = np.random.default_rng(seed)
    vrs, shares = [], []
    for _ in range(n):
        order = [int(v) for v in rng.choice(years, size=len(years), replace=True)]
        m, a = resample(yrs, order)
        vrs.append(pooled_vr(m))
        shares.append(mean_band_share(a))
    return real, vrs, shares


# ------------------------------------------------------------------ Part C


@dataclass(frozen=True)
class Gate:
    name: str
    dose: hc.Dose
    rows: list[hc.Row]
    e: Ret  # the gate's outcome panel


def gate_fits(
    rows: Sequence[hc.Row],
    dose: hc.Dose,
    extra: Mapping[tuple[str, int], Sequence[float]] | None,
    shifts: Sequence[int] = SHIFTS,
) -> tuple[float, list[float]]:
    """(true t, shifted t's) of hhcredit1.fit's design with optional extra controls per row
    (times 100); rows lacking an extra value are dropped (callers pass complete extras)."""
    rr = [r for r in rows if extra is None or (r[0], r[1]) in extra]
    out = []
    for k in (0, *shifts):
        keep = [r for r in rr if r[1] - k in dose.get(r[0], {})]
        if len(keep) < 10:
            out.append(math.nan)
            continue
        cs = sorted({r[0] for r in keep})
        ci = {c: j for j, c in enumerate(cs)}
        ne = 0 if extra is None else len(next(iter(extra.values())))
        nr = 3 + ne
        x = np.zeros((len(keep), nr + len(cs)))
        y = np.empty(len(keep))
        per = np.empty(len(keep), dtype=int)
        for n, (i, d, yy, c12, c36) in enumerate(keep):
            x[n, 0] = dose[i][d - k]
            x[n, 1:3] = (c12, c36)
            if extra is not None:
                x[n, 3:nr] = [100.0 * v for v in extra[(i, d)]]
            x[n, nr + ci[i]] = 1.0
            y[n] = 100.0 * yy
            per[n] = d
        b, v = dk_cov(x, y, per)
        out.append(float(b[0] / math.sqrt(v[0, 0])))
    return out[0], out[1:]


def band_mean(ts: Sequence[float], band: tuple[int, int], shifts: Sequence[int] = SHIFTS) -> float:
    v = [
        t for k, t in zip(shifts, ts, strict=True) if band[0] <= k <= band[1] and not math.isnan(t)
    ]
    return float(np.mean(v)) if v else math.nan


def explained(base: float, ctrl: float) -> float:
    """1 - |ctrl| / |base|: share of the lean removed by the controls (1 = all, < 0 = grew)."""
    return 1.0 - abs(ctrl) / abs(base) if base != 0 else math.nan


def lag_extra(
    rows: Sequence[hc.Row], e: Ret, partner: Callable[[str, int], str | None] | None = None
) -> dict[tuple[str, int], tuple[float, float]]:
    """(L6, L9) per gate row with both defined; with `partner`, taken from partner(i, d)'s
    market at the same quarter (None = row dropped)."""
    out = {}
    for r in rows:
        i, d = r[0], r[1]
        j = i if partner is None else partner(i, d)
        if j is None:
            continue
        m = hc.qend_month(d)
        a, b = block(e[j], m, BLOCKS["L6"]), block(e[j], m, BLOCKS["L9"])
        if not (math.isnan(a) or math.isnan(b)):
            out[(i, d)] = (a, b)
    return out


def derangement_partner(
    rng: np.random.Generator, markets: Sequence[str], e: Ret
) -> Callable[[str, int], str | None]:
    """A random cyclic order of the markets; market i's partner is the next market in that order
    with L6 and L9 defined at d (never i itself)."""
    order = [markets[j] for j in rng.permutation(len(markets))]
    pos = {c: n for n, c in enumerate(order)}

    def partner(i: str, d: int) -> str | None:
        m = hc.qend_month(d)
        for s in range(1, len(order)):
            j = order[(pos[i] + s) % len(order)]
            if not math.isnan(block(e[j], m, BLOCKS["L6"])) and not math.isnan(
                block(e[j], m, BLOCKS["L9"])
            ):
                return j
        return None

    return partner


def bridge(rows: Sequence[hc.Row], dose: hc.Dose) -> tuple[float, float]:
    """Within-market corr of D(i, s) with c12 and with c36 at s over the gate rows."""
    by: dict[str, list[tuple[float, float, float]]] = {}
    for i, d, _, c12, c36 in rows:
        by.setdefault(i, []).append((dose[i][d], c12, c36))
    dm = np.concatenate([np.array(v) - np.array(v).mean(axis=0) for v in by.values() if len(v) > 2])
    c = np.corrcoef(dm.T)
    return float(c[0, 1]), float(c[0, 2])


# ------------------------------------------------------------------ run


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def panels() -> dict[str, Ret]:  # pragma: no cover - needs the cache
    import houseval1 as hv
    from wide25 import excess

    rets, _ = hc.load_rets(0)
    return {"P21": excess(rets), "P18": excess(hv.restrict(rets))}


def load_gates(p: Mapping[str, Ret]) -> list[Gate]:  # pragma: no cover - needs the cache
    import gatenull5 as g5
    import houseval1 as hv
    import panelepisodes1 as pe
    import wide34 as w34

    out = []
    for name, load in (("W53", g5.load_real), ("W54", g5.load_w54), ("W55", pe.load_w55)):
        data = load()
        if data is not None:
            dose, rows, _ = data
            out.append(Gate(name, dose, rows, p["P21"]))
    dose = hc.demean(hv.doses(hv.load_releases()))
    out.append(Gate("W56", dose, hc.base_rows(p["P18"], dose, hc.Spec(d0=hv.ROW_FIRST)), p["P18"]))
    rels = w34.load_rels()
    first = next(r for r in rels if r.name == hv.FIRST_RELEASE)
    dose = hc.demean(w34.doses(rels, first))
    out.append(Gate("W59", dose, hc.base_rows(p["P18"], dose, hc.Spec()), p["P18"]))
    return out


def part_a(p: Mapping[str, Ret]) -> list[str]:  # pragma: no cover - needs the cache
    lines = [
        "## Part A: own lagged relative returns (L6 = years 5-7, L9 = years 7-10 before d)",
        "",
    ]
    lines += [
        "| Panel | Cell | rows | b L6 (t) | b L9 (t) | Wald chi2(2) on L6, L9 | p |",
        "|---|---|---:|---|---|---:|---:|",
    ]
    for pn_, e in p.items():
        rows = cycle_rows(e)
        win = lambda d: (hc.qend_month(d) + 1, hc.qend_month(d) + hc.H)  # noqa: E731
        cells: list[tuple[str, list[CRow]]] = [
            ("All rows (primary)" if pn_ == "P21" else "All rows", rows),
            ("d 1978-2000", [r for r in rows if r.d < hc.HALF]),
            ("d 2001-2024", [r for r in rows if r.d >= hc.HALF]),
            ("Without 2008-2010 outcomes", [r for r in rows if not hc.GFC[0] <= r.d <= hc.GFC[1]]),
            ("Without Japan 1990-98", [
                r for r in rows if not pn.hits(pn.JAPAN_1990_98, r.i, win(r.d))
            ]),
        ]  # fmt: skip
        for name, rr in cells:
            ft = fit_blocks(rr, ["L6", "L9"], ["L6", "L9"])
            lines.append(
                f"| {pn_} | {name} | {ft.n} | {f(ft.b[0], 3)} ({f(ft.t[0])}) | "
                f"{f(ft.b[1], 3)} ({f(ft.t[1])}) | {ft.chi2:.2f} | {ft.p:.3f} |"
            )
        for g in ("L6", "L9"):
            ft = fit_blocks(rows, [g], [g])
            col = f"{f(ft.b[0], 3)} ({f(ft.t[0])})"
            lines.append(
                f"| {pn_} | {g} alone | {ft.n} | {col if g == 'L6' else ''} | "
                f"{col if g == 'L9' else ''} | {ft.chi2:.2f} (1 df) | {ft.p:.3f} |"
            )
        wide = cycle_rows(e, need=("L4", "L6", "L9", "L12"))
        ft = fit_blocks(wide, ["L4", "L6", "L9", "L12"], ["L6", "L9"])
        lines.append(
            f"| {pn_} | Wider: + L4 (years 3-5), L12 (years 10-13): L4 {f(ft.b[0], 3)} "
            f"({f(ft.t[0])}), L12 {f(ft.b[3], 3)} ({f(ft.t[3])}) | {ft.n} | {f(ft.b[1], 3)} "
            f"({f(ft.t[1])}) | {f(ft.b[2], 3)} ({f(ft.t[2])}) | {ft.chi2:.2f} | {ft.p:.3f} |"
        )
        fb, ftt, nq = fama_macbeth(rows, ["L6", "L9"])
        lines.append(
            f"| {pn_} | Fama-MacBeth (quarters {nq}, NW 4) | {len(rows)} | {f(fb[0], 3)} "
            f"({f(ftt[0])}) | {f(fb[1], 3)} ({f(ftt[1])}) | | |"
        )
        sd = {g: float(np.std([100 * r.lag[g] for r in rows], ddof=1)) for g in ("L6", "L9")}
        lines.append(
            f"| {pn_} | SD over rows (%): y {float(np.std([100 * r.y for r in rows], ddof=1)):.1f}"
            f", L6 {sd['L6']:.1f}, L9 {sd['L9']:.1f}; markets {len({r.i for r in rows})}, d "
            f"{hc.qs(min(r.d for r in rows))}-{hc.qs(max(r.d for r in rows))} | | | | | |"
        )
    lines.append("")
    return lines


def part_b(p: Mapping[str, Ret], gates: Sequence[Gate]) -> list[str]:  # pragma: no cover
    lines = ["## Part B: own-lag profile, variance ratio, spectrum", ""]
    lines += ["### B1 own-lag profile (100 y ~ Y_k + c12 + c36 + dummies, DK)", ""]
    prof = {}
    for pn_, e in p.items():
        prof[pn_] = own_lag_profile(cycle_rows(e, need=()), e)
    gt = {g.name: gate_fits(g.rows, g.dose, None) for g in gates}
    head = "| k | t^y_k P21 | t^y_k P18 | " + " | ".join(f"t_k {n}" for n in gt) + " |"
    lines += [head, "|---:|" + "---:|" * (2 + len(gt))]
    for n, k in enumerate(SHIFTS):
        lines.append(
            f"| {k} | {f(prof['P21'][n].t[0])} | {f(prof['P18'][n].t[0])} | "
            + " | ".join(f(v[1][n]) for v in gt.values())
            + " |"
        )
    lines.append("")
    for pn_ in p:
        ty = [x.t[0] for x in prof[pn_]]
        cors = []
        for name, (_, ts) in gt.items():
            ok = [(a, b) for a, b in zip(ty, ts, strict=True) if not math.isnan(b)]
            a = np.array(ok)
            cors.append(f"{name} {float(np.corrcoef(a.T)[0, 1]):+.2f}")
        bands = ", ".join(
            f"k {a}-{b}: {band_mean(ty, (a, b)):+.2f}" for a, b in ((24, 41), (24, 30), (31, 41))
        )
        lines.append(
            f"{pn_}: t^y_k median {float(np.median(ty)):+.2f}, mean over {bands}; "
            f"corr(t^y_k, t_k) over k: {', '.join(cors)}."
        )
    lines.append("")
    lines += ["### B2-B3 variance ratio and 6-10-year spectral share (calendar-year bootstrap)", ""]
    for pn_, e in p.items():
        real, vrs, shares = year_bootstrap(by_year(e), N_BOOT, SEED_BOOT)
        lines += [f"{pn_} ({N_BOOT} bootstraps, seed {SEED_BOOT}):", ""]
        lines += ["| q (months) | VR real | boot 5% | boot 50% | boot 95% | percentile |"]
        lines.append("|---:|---:|---:|---:|---:|---:|")
        for n, q in enumerate(VR_Q):
            b = [v[n] for v in vrs]
            lines.append(
                f"| {q} | {real[n]:.3f} | {np.quantile(b, 0.05):.3f} | {np.quantile(b, 0.5):.3f} | "
                f"{np.quantile(b, 0.95):.3f} | {pn.percentile(real[n], b):.0f} |"
            )
        lines += [
            "",
            f"Spectral share of periods {BAND[0]:.0f}-{BAND[1]:.0f} years (calendar-year relative "
            f"returns, markets with >= {MIN_YEARS} full years, mean over markets): real "
            f"{real[-1]:.3f}; bootstrap 5/50/95% {np.quantile(shares, 0.05):.3f} / "
            f"{np.quantile(shares, 0.5):.3f} / {np.quantile(shares, 0.95):.3f}; percentile "
            f"{pn.percentile(real[-1], shares):.0f}.",
            "",
        ]
    return lines


def part_c(gates: Sequence[Gate]) -> tuple[list[str], dict[str, float]]:  # pragma: no cover
    lines = ["## Part C: each gate's lean with and without L6 and L9 as controls", ""]
    rng = np.random.default_rng(SEED_BENCH)
    rep, shares = [], {}
    table = [
        "| Gate | cell | rows (true fit) | true t | shifted median (SD) | lean | band k "
        "| band mean t_k |",
        "|---|---|---:|---:|---|---:|---|---:|",
    ]
    summ = [
        "| Gate | bridge corr(D, c12) / (D, c36) | explained share: median (benchmark 50/90%, pct) "
        "| explained share: band mean (benchmark 50/90%, pct) |",
        "|---|---|---|---|",
    ]
    for g in gates:
        band = GATE_BANDS[g.name]
        t0, ts0 = gate_fits(g.rows, g.dose, None)
        fam0 = pn.family(t0, ts0)
        t_rec, med_rec, n_rec = CHECKS[g.name]
        ok = abs(t0 - t_rec) < 0.006 and abs(fam0.median - med_rec) < 0.006 and len(g.rows) == n_rec
        rep.append(
            f"{g.name}: t {f(t0)}, shifted median {f(fam0.median)}, rows {len(g.rows)} "
            f"(record {t_rec:+.2f}, {med_rec:+.2f}, {n_rec}): "
            f"{'reproduced' if ok else 'NOT reproduced'}."
        )
        if not ok:
            continue
        ex = lag_extra(g.rows, g.e)
        rr = [r for r in g.rows if (r[0], r[1]) in ex]
        ta, tsa = gate_fits(rr, g.dose, None)
        tb, tsb = gate_fits(rr, g.dose, ex)
        fa, fb = pn.family(ta, tsa), pn.family(tb, tsb)
        ba, bb = band_mean(tsa, band), band_mean(tsb, band)
        for cell, n, t, fm, bm in (
            ("record rows", len(g.rows), t0, fam0, band_mean(ts0, band)),
            ("rows with L6, L9 (R')", len(rr), ta, fa, ba),
            ("R' + L6, L9 controls", len(rr), tb, fb, bb),
        ):
            table.append(
                f"| {g.name} | {cell} | {n} | {f(t)} | {f(fm.median)} ({fm.sd:.2f}) | {f(fm.lean)} "
                f"| {band[0]}-{band[1]} | {f(bm)} |"
            )
        em, eb = explained(fa.median, fb.median), explained(ba, bb)
        bm_, bb_ = [], []
        mk = sorted(g.e)
        for _ in range(N_BENCH):
            part = derangement_partner(rng, mk, g.e)
            exr = lag_extra(rr, g.e, part)
            rk = [r for r in rr if (r[0], r[1]) in exr]
            tr, tsr = gate_fits(rk, g.dose, exr)
            # benchmark against the base on the same kept rows
            tq, tsq = (ta, tsa) if len(rk) == len(rr) else gate_fits(rk, g.dose, None)
            bm_.append(explained(float(np.nanmedian(tsq)), float(np.nanmedian(tsr))))
            bb_.append(explained(band_mean(tsq, band), band_mean(tsr, band)))
        c1, c3 = bridge(g.rows, g.dose)
        shares[g.name] = em
        shares[g.name + "_pct"] = pn.percentile(em, bm_)
        shares[g.name + "_p90"] = float(np.quantile(bm_, 0.9))
        summ.append(
            f"| {g.name} | {c1:+.2f} / {c3:+.2f} | {em:+.2f} ({np.quantile(bm_, 0.5):+.2f}, "
            f"{np.quantile(bm_, 0.9):+.2f}; {pn.percentile(em, bm_):.0f}) | {eb:+.2f} "
            f"({np.quantile(bb_, 0.5):+.2f}, {np.quantile(bb_, 0.9):+.2f}; "
            f"{pn.percentile(eb, bb_):.0f}) |"
        )
        print(g.name, "done", flush=True)
    lines += ["Reproduction: " + " ".join(rep), "", *table, "", *summ, ""]
    lines.append(
        f"Benchmark: {N_BENCH} draws (seed {SEED_BENCH}), L6 and L9 taken from the next market "
        "in a random cyclic order that has both at d (never the row's own market)."
    )
    lines.append("")
    return lines, shares


def channel(
    rows: Sequence[hc.Row], dose: hc.Dose, ex: Mapping[tuple[str, int], Sequence[float]], k: int
) -> tuple[float, float]:
    """Within-market corr of the shifted dose D(i, d - k) with L6(i, d) and L9(i, d) over the
    rows with both defined: the link the outcome's own reversal needs to reach a placebo."""
    by: dict[str, list[tuple[float, float, float]]] = {}
    for r in rows:
        i, d = r[0], r[1]
        if (i, d) in ex and d - k in dose.get(i, {}):
            by.setdefault(i, []).append((dose[i][d - k], *ex[(i, d)]))
    dm = np.concatenate([np.array(v) - np.array(v).mean(axis=0) for v in by.values() if len(v) > 2])
    c = np.corrcoef(dm.T)
    return float(c[0, 1]), float(c[0, 2])


def posthoc() -> None:  # pragma: no cover - needs the cache
    """Shown after the card's run (post hoc): per gate, mean over its leaning band and over all
    k of the within-market corr of D(i, d - k) with L6 and L9 at d (the transmission link)."""
    p = panels()
    lines = [f"# panel-cycle-1 post hoc, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    lines += [
        "Within-market corr of the shifted dose D(i, d - k) with the outcome's own L6 / L9 at d",
        "(rows R'). The outcome's reversal (b < 0 on L6, L9) can push a placebo t_k negative only",
        "through a positive corr here (and positive t_k through a negative one).",
        "",
        "| Gate | band k | mean corr with L6 / L9 over the band | over all k 13-52 "
        "| max abs over k |",
        "|---|---|---|---|---:|",
    ]
    for g in load_gates(p):
        band = GATE_BANDS[g.name]
        ex = lag_extra(g.rows, g.e)
        cs = {k: channel(g.rows, g.dose, ex, k) for k in SHIFTS}
        inb = [cs[k] for k in SHIFTS if band[0] <= k <= band[1]]
        a6, a9 = float(np.mean([c[0] for c in inb])), float(np.mean([c[1] for c in inb]))
        b6 = float(np.mean([c[0] for c in cs.values()]))
        b9 = float(np.mean([c[1] for c in cs.values()]))
        mx = max(max(abs(c[0]), abs(c[1])) for c in cs.values())
        lines.append(
            f"| {g.name} | {band[0]}-{band[1]} | {a6:+.2f} / {a9:+.2f} | {b6:+.2f} / {b9:+.2f} | "
            f"{mx:.2f} |"
        )
    lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "panel-cycle-1-posthoc.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


SEED_PERM = 7373
N_PERM = 500


def year_permutation(e: Ret, rng: np.random.Generator) -> dict[str, dict[int, float]]:
    """The real cross-section with whole calendar years permuted (without replacement): new
    year Y takes every market's months of old year perm(Y), where that market has them. Keeps
    each year's cross-section and within-year dependence; removes dependence across years."""
    yrs = sorted({m // 12 for v in e.values() for m in v})
    src = dict(zip(yrs, (int(y) for y in rng.permutation(yrs)), strict=True))
    out: dict[str, dict[int, float]] = {c: {} for c in e}
    for y in yrs:
        for c, v in e.items():
            for mo in range(12):
                if src[y] * 12 + mo in v:
                    out[c][y * 12 + mo] = v[src[y] * 12 + mo]
    return out


def null_perm() -> None:  # pragma: no cover - needs the cache
    """Post-review, not carded: Part A's statistics under a calendar-year permutation null on
    P21 (N_PERM draws, seed SEED_PERM): null mean b and t, rejection rate of the card's
    p < 0.05 rule, and where the real values sit."""
    e = panels()["P21"]
    rng = np.random.default_rng(SEED_PERM)

    def stats(ee: Ret) -> dict[str, tuple[float, ...]]:
        rows = cycle_rows(ee)
        out: dict[str, tuple[float, ...]] = {}
        for name, rr in (
            ("all", rows),
            ("early", [r for r in rows if r.d < hc.HALF]),
            ("late", [r for r in rows if r.d >= hc.HALF]),
        ):
            ft = fit_blocks(rr, ["L6", "L9"], ["L6", "L9"])
            out[name] = (*ft.b, *ft.t, ft.p)
        w = fit_blocks(
            cycle_rows(ee, need=("L4", "L6", "L9", "L12")), ["L4", "L6", "L9", "L12"], ["L6", "L9"]
        )
        out["wide"] = (*w.b, *w.t, w.p)
        return out

    real = stats(e)
    draws = [stats(year_permutation(e, rng)) for _ in range(N_PERM)]
    lines = [
        f"# panel-cycle-1 post-review null, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Post-review, not carded (the lead's review of #277). Part A on P21 under a calendar-year",
        f"permutation null: {N_PERM} draws (seed {SEED_PERM}), whole calendar years of the real",
        "cross-section permuted without replacement (`year_permutation`), so each year's",
        "cross-section is kept and any dependence across years is removed; rows rebuilt by",
        "`cycle_rows` (a late-starting market's permuted years can leave gaps, which drop rows).",
        "Percentile = share of null draws at or below the real value.",
        "",
        "| Cell | coef | real b (t) | null mean b (mean t) | pct of real b | pct of real t |",
        "|---|---|---|---|---:|---:|",
    ]
    names = {
        "all": ("L6", "L9"),
        "early": ("L6", "L9"),
        "late": ("L6", "L9"),
        "wide": ("L4", "L6", "L9", "L12"),
    }
    labels = {
        "all": "All rows (the card's test)",
        "early": "d 1984Q4-2000Q4 (card label 1978-2000)",
        "late": "d 2001-2024",
        "wide": "Wider (L4, L6, L9, L12)",
    }
    for cell, regs in names.items():
        k = len(regs)
        for j, g in enumerate(regs):
            nb = [d[cell][j] for d in draws]
            nt = [d[cell][k + j] for d in draws]
            rb, rt = real[cell][j], real[cell][k + j]
            lines.append(
                f"| {labels[cell]} | {g} | {f(rb, 3)} ({f(rt)}) | {f(float(np.mean(nb)), 3)} "
                f"({f(float(np.mean(nt)))}) | {100 * np.mean(np.array(nb) <= rb):.0f} | "
                f"{100 * np.mean(np.array(nt) <= rt):.0f} |"
            )
    lines += [
        "",
        "| Cell | real Wald p (L6, L9) | null share p < 0.05 | share of null p <= real p |",
    ]
    lines.append("|---|---:|---:|---:|")
    for cell in names:
        ps = np.array([d[cell][-1] for d in draws])
        rp = real[cell][-1]
        lines.append(
            f"| {labels[cell]} | {rp:.3f} | {np.mean(ps < 0.05):.3f} | {np.mean(ps <= rp):.3f} |"
        )
    lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "panel-cycle-1-null.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main() -> None:  # pragma: no cover - needs the cache
    if len(sys.argv) > 1 and sys.argv[1] == "posthoc":
        posthoc()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "null":
        null_perm()
        return
    p = panels()
    lines = [f"# panel-cycle-1, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    lines += part_a(p)
    print("A done", flush=True)
    gates = load_gates(p)
    lines += part_b(p, gates)
    print("B done", flush=True)
    c, _ = part_c(gates)
    lines += c
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "panel-cycle-1.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
