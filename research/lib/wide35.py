"""Lane wide-35, gate W60 `inflation-memory` (card pushed before any number:
research/cards/wide-35.md).

Do 10-year Treasuries earn more over bills in the twelve months after US inflation shows long
memory? Dose: the DFA-1 exponent of trailing-seasonally-adjusted monthly CPI inflation over the
last 120 months, minus its mean over the previous 60 months. Row m uses CPI through m, enters at
the end of m+1; outcome: the 10-year par bond's excess return over French RF, months m+2 ..
m+13. Predicted b > 0 (ranks on t).

    DRY=1 uv run python -I research/lib/wide35.py   # counts, acf, end mismatch, screen only
    uv run python -I research/lib/wide35.py         # the one real run -> results/

W61 `claims-slowing` (card research/cards/wide-35b.md): the lag-1 autocorrelation of weekly
log initial claims (ETA 539 initial claims SA) around a linear trend inside the last 52 weeks
released by the end of
m+1, minus its mean over the previous 60 months; outcome French Mkt-RF m+2 .. m+13; b > 0.

    DRY=1 uv run python -I research/lib/wide35.py w61
    uv run python -I research/lib/wide35.py w61
"""

from __future__ import annotations

import io
import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import p8sub  # noqa: E402
from snaps import (  # noqa: E402
    DATA_LONG3_P8V_PIN,
    DATA_LONG4_P8V_PIN,
    FRENCH_PIN,
    p8path,  # noqa: E402
)
from wide27 import acf1, mi, null_stats, ym  # noqa: E402
from wide28 import Spec, fit  # noqa: E402
from wide30 import detrend, passes_pos, pos_rank  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
CPI = p8path(f"{DATA_LONG4_P8V_PIN}/BLS CUUR0000SA0.csv")
UST10Y = p8path(f"{DATA_LONG3_P8V_PIN}/H.15 RIFLGFCY10_N.B.csv")
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"

LAST = mi(2025, 10)  # last return month (train)
CPI_LAST = mi(2025, 9)
SCALES = (6, 8, 10, 12, 15, 20, 24, 30)
WINDOW = 120
SEASON_YEARS = 8
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 2760
ROWS = (mi(1991, 1), mi(2024, 9))
REP = (mi(1964, 1), mi(1989, 9))
CTRL = ("c12", "c1", "rv")
CLAIMS_SA = p8path("wide-35/<P8>/2026-12-02/ETA 539 initial claims SA.csv")
CLAIMS_NSA = p8path("wide-35/<P8>/2026-12-02/ETA 539 initial claims NSA.csv")
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
SEED61 = 2761
REP61 = (mi(1973, 1), mi(1989, 9))


def k_of(d: date) -> int:
    return mi(d.year, d.month)


def inflation(cpi: Mapping[int, float]) -> dict[int, float]:
    """p(t) = ln CPI(t) - ln CPI(t-1)."""
    return {m: math.log(v / cpi[m - 1]) for m, v in cpi.items() if m - 1 in cpi}


def seasonal_adjust(p: Mapping[int, float], years: int = SEASON_YEARS) -> dict[int, float]:
    """p*(t) = p(t) - mean p(t-12j), j=1..years + mean p(t-12*years .. t-1); past only."""
    out: dict[int, float] = {}
    n = 12 * years
    for m, v in p.items():
        same = [p.get(m - 12 * j) for j in range(1, years + 1)]
        allm = [p.get(m - i) for i in range(1, n + 1)]
        if any(x is None for x in same) or any(x is None for x in allm):
            continue
        sm = sum(x for x in same if x is not None) / years
        om = sum(x for x in allm if x is not None) / n
        out[m] = v - sm + om
    return out


def dfa_alpha(x: Sequence[float] | np.ndarray, scales: Sequence[int] = SCALES) -> float:
    """DFA-1 exponent: slope of ln F(s) on ln s; non-overlapping boxes from the start."""
    a = np.asarray(x, dtype=float)
    y = np.cumsum(a - a.mean())
    lf, ls = [], []
    for s in scales:
        nb = len(y) // s
        if nb < 2:
            continue
        t = np.arange(s, dtype=float)
        res = []
        for b in range(nb):
            seg = y[b * s : (b + 1) * s]
            coef = np.polyfit(t, seg, 1)
            res.append(seg - np.polyval(coef, t))
        f = math.sqrt(float(np.mean(np.concatenate(res) ** 2)))
        if f > 0:
            lf.append(math.log(f))
            ls.append(math.log(s))
    if len(lf) < 2:
        return math.nan
    return float(np.polyfit(ls, lf, 1)[0])


def ar_persistence(x: Sequence[float] | np.ndarray, p: int = 4) -> float:
    """Sum of AR(p) coefficients of x (OLS with a constant)."""
    a = np.asarray(x, dtype=float)
    y = a[p:]
    xs = np.column_stack([np.ones(len(y))] + [a[p - j : len(a) - j] for j in range(1, p + 1)])
    coef = np.linalg.lstsq(xs, y, rcond=None)[0]
    return float(coef[1:].sum())


def rolling(ps: Mapping[int, float], stat: str = "dfa", window: int = WINDOW) -> dict[int, float]:
    """Statistic of p* over months m-window+1 .. m, where all are present."""
    out: dict[int, float] = {}
    for m in sorted(ps):
        w = [ps.get(m - i) for i in range(window - 1, -1, -1)]
        if any(v is None for v in w):
            continue
        arr = np.array(w, dtype=float)
        out[m] = dfa_alpha(arr) if stat == "dfa" else ar_persistence(arr)
    return out


def window_stats(x: Sequence[float] | np.ndarray) -> tuple[float, float]:
    """(lag-1 autocorrelation, ln SD) of the residuals of x on a linear trend (card B)."""
    a = np.asarray(x, dtype=float)
    t = np.arange(len(a), dtype=float)
    e = a - np.polyval(np.polyfit(t, a, 1), t)
    ss = float(np.sum(e * e))
    if ss <= 0:
        return math.nan, math.nan
    return float(np.sum(e[1:] * e[:-1]) / ss), 0.5 * math.log(ss / (len(e) - 2))


def claims_indicators(
    weekly: Sequence[tuple[date, float]], last_month: int, n: int = 52
) -> tuple[dict[int, float], dict[int, float]]:
    """Row m -> (AC1, ln SD) over the last n weeks released (S + 5 days) by the end of m+1."""
    rel = [(k_of(d + timedelta(days=5)), math.log(v)) for d, v in weekly if v > 0]
    ac: dict[int, float] = {}
    sd: dict[int, float] = {}
    j = 0
    for m in range(rel[0][0], last_month + 1):
        while j < len(rel) and rel[j][0] <= m + 1:
            j += 1
        if j < n:
            continue
        a, b = window_stats([v for _, v in rel[j - n : j]])
        if not math.isnan(a):
            ac[m], sd[m] = a, b
    return ac, sd


def past_seasonal(weekly: Sequence[tuple[date, float]], years: int = 5) -> list[tuple[date, float]]:
    """exp of ln x(w) - mean over j=1..years of [ln x(w-52j) - mean ln x(w-52j-26 .. w-52j+25)];
    past weeks only (a review check of W61 on ETA 539 initial claims NSA, not on a card)."""
    lx_ = [math.log(v) for _, v in weekly]
    out: list[tuple[date, float]] = []
    for i, (d, _) in enumerate(weekly):
        if i - 52 * years - 26 < 0:
            continue
        sf = 0.0
        for j in range(1, years + 1):
            c = i - 52 * j
            sf += lx_[c] - sum(lx_[c - 26 : c + 26]) / 52
        out.append((d, math.exp(lx_[i] - sf / years)))
    return out


def parse_rf(text: str, last: int = LAST) -> dict[int, float]:
    """Monthly RF (%) from the French factors CSV text."""
    out: dict[int, float] = {}
    for line in io.StringIO(text):
        parts = [q.strip() for q in line.strip().split(",")]
        if out and "Annual" in line:
            break
        if len(parts) == 5 and len(parts[0]) == 6 and parts[0].isdigit():
            k = mi(int(parts[0][:4]), int(parts[0][4:]))
            if k <= last:
                out[k] = float(parts[4])
    return out


def build(
    ex: Mapping[int, float],
    dy: Mapping[int, Sequence[float]],
    spec: Spec,
    extra: Mapping[str, Mapping[int, float]] | None = None,
) -> dict[int, tuple[float, dict[str, float]]]:
    """Row m -> (y, controls). Entry at the end of m+1; y = sum of ex over m+2 .. m+1+h."""
    out: dict[int, tuple[float, dict[str, float]]] = {}
    for m in range(spec.first, spec.last + 1):
        if spec.drop and spec.drop[0] <= m <= spec.drop[1]:
            continue
        fut = [ex.get(m + 1 + i) for i in range(1, spec.h + 1)]
        past = [ex.get(u) for u in range(m - 10, m + 2)]
        dd = [dy.get(u) for u in (m - 1, m, m + 1)]
        if any(x is None for x in fut + past) or any(not d for d in dd):
            continue
        ss = sum(x * x for d in dd if d for x in d)
        c = {
            "c12": float(sum(x for x in past if x is not None)),
            "c1": float(ex[m + 1]),
            "rv": math.log(ss) if ss > 0 else math.nan,
        }
        for key, series in (extra or {}).items():
            c[key] = series.get(m, math.nan)
        if any(math.isnan(c[k]) for k in spec.ctrl):
            continue
        out[m] = (float(sum(x for x in fut if x is not None)), c)
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2
    import long_x as lx
    import smoothscreen1 as sc

    from grimstrade.cache import cache_root

    root = cache_root()
    cpi_s = lx.parse_p8v(p8sub.read_copy(root, CPI))  # p8-resource-1: BLS
    cpi = {k_of(d): v for d, v in cpi_s if k_of(d) <= CPI_LAST}
    y_s = lx.parse_p8v(p8sub.read_copy(root, UST10Y))  # p8-resource-1: H.15
    me = lx.month_end(y_s)
    bond = {k_of(d): r * 100.0 for d, r in lx.bond_returns(me, 10.0, monthly=True)}
    with zipfile.ZipFile(root / FACTORS) as z:
        rf = parse_rf(z.read(z.namelist()[0]).decode("latin-1"))
    ex = {m: bond[m] - rf[m] for m in bond if m in rf and m <= LAST}
    dy: dict[int, list[float]] = {}
    for (_, a), (d1, b) in zip(y_s, y_s[1:], strict=False):
        dy.setdefault(k_of(d1), []).append(b - a)
    ylev = {k_of(d): v for d, v in me}

    # smoothing screen on the new series (monthly log CPI levels), four periods
    screen_lines = []
    for a, z in ((1962, 1979), (1980, 1999), (2000, 2019), (2020, 2025)):
        lev = [math.log(cpi[m]) for m in range(mi(a, 1), min(mi(z, 12), CPI_LAST) + 1)]
        s = sc.screen(lev, "price")
        cls, fl = sc.classify(s)
        screen_lines.append(
            f"| CPI {a}-{z} | {s.n} | {s.acf1.rho:+.2f} | {s.acf2.rho:+.2f} "
            f"| {s.vr[6][0]:.2f} | {cls} | {' '.join(fl) or '-'} |"
        )

    p = inflation(cpi)
    ps = seasonal_adjust(p)
    alpha = rolling(ps, "dfa")
    dose = detrend(alpha)
    ar = detrend(rolling(ps, "ar"))
    infl12 = {m: 100 * math.log(cpi[m] / cpi[m - 12]) for m in cpi if m - 12 in cpi}
    dy60 = {m: ylev[m + 1] - ylev[m - 59] for m in ylev if m + 1 in ylev and m - 59 in ylev}

    full = sorted(dose)
    contiguous = full[-1] - full[0] + 1 == len(full)
    acf = acf1(dose, full)
    dv = np.array([dose[m] for m in full])
    endgap = abs(dv[-1] - dv[0]) / dv.std(ddof=1)
    spec = Spec(h=12, lags=12, first=ROWS[0], last=ROWS[1])
    grows = {m: r for m, r in build(ex, dy, spec).items() if m in dose}
    shift_ok = all(all((m - k) in dose for m in grows) for k in SHIFTS)
    common = [m for m in grows if m in infl12]
    corr_inf = float(np.corrcoef([dose[m] for m in common], [infl12[m] for m in common])[0, 1])
    av = np.array([alpha[m] for m in sorted(alpha) if ROWS[0] <= m <= ROWS[1]])
    src = (
        f"CPI {ym(min(cpi))} .. {ym(max(cpi))}; bond excess {ym(min(ex))} .. {ym(max(ex))}; "
        f"alpha {ym(min(alpha))} .. {ym(max(alpha))}"
    )
    print(src)
    print(f"dose {ym(full[0])} .. {ym(full[-1])}: {len(full)}, contiguous {contiguous}")
    print(f"gate rows {len(grows)} ({ym(min(grows))} .. {ym(max(grows))})")
    print(f"lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; shifts defined {shift_ok}")
    print(f"dose SD {dv.std(ddof=1):.3f}; alpha on gate rows {av.mean():.2f} sd {av.std():.2f}")
    family = "iaaft" if endgap > 1 else "phase"
    gating_surr = acf >= 0.8
    print(f"surrogate family: {family}; gating: {gating_surr}")
    print("\n".join(screen_lines))
    if DRY:
        return
    sur = gatenull2.surrogate_doses(dose, family, N_SURR, SEED)
    bb, t, nn = fit(grows, dose, spec)
    ts_shift = [fit(grows, dose, spec, k)[1] for k in SHIFTS]
    ts_surr = [fit(grows, s, spec)[1] for s in sur]
    r_shift, r_surr = pos_rank(t, ts_shift), pos_rank(t, ts_surr)
    other = "iaaft" if family == "phase" else "phase"
    ts_other = [
        fit(grows, s, spec)[1] for s in gatenull2.surrogate_doses(dose, other, N_SURR, SEED)
    ]
    r_other = pos_rank(t, ts_other)
    ok = passes_pos(bb, t, r_shift, r_surr if gating_surr else None)
    cells: list[tuple[str, float, float, int]] = [("Gate", bb, t, nn)]
    extra = {"dy60": dy60, "inf12": infl12}

    def cell(label: str, sp: Spec, d: Mapping[int, float] = dose) -> None:
        rr = {m: r for m, r in build(ex, dy, sp, extra).items() if m in d}
        cells.append((label, *fit(rr, d, sp)))

    a, z = ROWS
    cell("Horizon 3 months (NW 3)", Spec(h=3, lags=3, first=a, last=z))
    cell("Horizon 6 months (NW 6)", Spec(h=6, lags=6, first=a, last=z))
    cell("No controls", Spec(h=12, lags=12, ctrl=(), first=a, last=z))
    cell("Without rv", Spec(h=12, lags=12, ctrl=("c12", "c1"), first=a, last=z))
    cell("Level dose a(m), not detrended", spec, alpha)
    cell("AR(4) sum of coefficients, detrended", spec, ar)
    sp_dy = Spec(h=12, lags=12, ctrl=(*CTRL, "dy60"), first=a, last=z)
    sp_inf = Spec(h=12, lags=12, ctrl=(*CTRL, "inf12"), first=a, last=z)
    cell("+ 60-month change of the 10-year yield", sp_dy)
    cell("+ 12-month CPI inflation", sp_inf)
    cell("Rows 1991-01 .. 2007-12", Spec(h=12, lags=12, first=a, last=mi(2007, 12)))
    cell("Rows 2008-01 .. 2024-09", Spec(h=12, lags=12, first=mi(2008, 1), last=z))
    cell(
        "Without rows 2020-01 .. 2023-12",
        Spec(h=12, lags=12, drop=(mi(2020, 1), mi(2023, 12)), first=a, last=z),
    )
    rep = None
    if ok:
        rsp = Spec(h=12, lags=12, first=REP[0], last=REP[1])
        rrows = {m: r for m, r in build(ex, dy, rsp).items() if m in dose}
        rb, rt, rn = fit(rrows, dose, rsp)
        rr = pos_rank(rt, [fit(rrows, s, rsp)[1] for s in sur])
        rep = (rb, rt, rn, rr, rb > 0 and rt >= 2 and rr <= 2)
    ns, nu = null_stats(ts_shift), null_stats(ts_surr)
    lines = [
        "# W60 `inflation-memory`: results",
        "",
        "Card: `research/cards/wide-35.md`. Code: `research/lib/wide35.py`. One real run.",
        "",
        f"- {src}; dose SD {dv.std(ddof=1):.3f}; gate rows {nn}.",
        f"- DFA exponent a(m) on the gate rows: mean {av.mean():.2f}, SD {av.std():.2f}.",
        f"- Lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; surrogates `{family}`, "
        f"gating: {gating_surr}; corr of D with 12-month CPI inflation {corr_inf:+.2f}.",
        f"- **Gate: b {bb:+.3f} % per unit of D over 12 months, t {t:+.2f}; rank of t "
        f"{r_shift} of 41 (shifted), {r_surr} of 41 (surrogates). Pass: {ok}.**",
        f"- Shown, not gating: rank of t among 40 `{other}` surrogates: {r_other} of 41.",
        "",
        "Smoothing screen (`smoothscreen1`, monthly log CPI levels):",
        "",
        "| Period | Changes | acf1 | acf2 | VR6 | Class | Flags |",
        "|---|---:|---:|---:|---:|---|---|",
        *screen_lines,
        "",
        "| Cell | b, % | t | Rows |",
        "|---|---:|---:|---:|",
    ]
    lines += [f"| {c[0]} | {c[1]:+.3f} | {c[2]:+.2f} | {c[3]} |" for c in cells]
    lines += ["", "| Null | SD | share \\|t\\|>=2 | 5% | 50% | 95% | min | max |"]
    lines += ["|---|---:|---:|---:|---:|---:|---:|---:|"]
    no = null_stats(ts_other)
    for label, s in (
        ("Shifted (k 25..103)", ns),
        (f"Surrogates ({family})", nu),
        (f"Surrogates ({other}, shown)", no),
    ):
        lines.append(
            f"| {label} | {s['sd']:.2f} | {s['share2']:.2f} | {s['q05']:+.2f} | {s['q50']:+.2f} "
            f"| {s['q95']:+.2f} | {s['min']:+.2f} | {s['max']:+.2f} |"
        )
    pairs = list(zip(SHIFTS, ts_shift, strict=True))
    lines += ["", "Shifted t by k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in pairs)]
    lines += ["", "R60: " + ("not run (the gate failed)" if rep is None else str(rep))]
    text = "\n".join(lines) + "\n"
    (RESULTS / "inflation-memory.md").write_text(text)
    print(text)


def main_w61() -> None:  # pragma: no cover - needs the cache
    import gatenull2
    import long_x as lx
    import smoothscreen1 as sc
    from wide27 import parse_factors
    from wide28 import build as build_mkt
    from wide28 import parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    weekly = lx.parse_p8v(p8sub.read_copy(root, CLAIMS_SA))  # p8-resource-1: DOL
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    screen_lines = []
    for a, z in ((1967, 1989), (1990, 2007), (2008, 2019), (2020, 2025)):
        lev = [math.log(v) for d, v in weekly if a <= d.year <= z]
        s = sc.screen(lev, "price")
        cls, fl = sc.classify(s)
        screen_lines.append(
            f"| ETA 539 initial claims SA {a}-{z} | {s.n} | {s.acf1.rho:+.2f} | {s.acf2.rho:+.2f} "
            f"| {s.vr[6][0]:.2f} | {cls} | {' '.join(fl) or '-'} |"
        )
    ac, lsd = claims_indicators(weekly, LAST - 1)
    dose = detrend(ac)
    dvar = detrend(lsd)
    full = sorted(dose)
    contiguous = full[-1] - full[0] + 1 == len(full)
    acf = acf1(dose, full)
    dv = np.array([dose[m] for m in full])
    endgap = abs(dv[-1] - dv[0]) / dv.std(ddof=1)
    spec = Spec(h=12, lags=12, first=ROWS[0], last=ROWS[1])
    grows = {m: r for m, r in build_mkt(mkt, daily, spec).items() if m in dose}
    shift_ok = all(all((m - k) in dose for m in grows) for k in SHIFTS)
    sv = np.array([ac[m] for m in grows])
    src = f"ETA 539 initial claims SA weeks {weekly[0][0]} .. {weekly[-1][0]}: {len(weekly)}"
    print(src)
    print(f"dose {ym(full[0])} .. {ym(full[-1])}: {len(full)}, contiguous {contiguous}")
    print(f"gate rows {len(grows)} ({ym(min(grows))} .. {ym(max(grows))})")
    print(f"lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; shifts defined {shift_ok}")
    print(f"dose SD {dv.std(ddof=1):.3f}; S on gate rows {sv.mean():.2f} sd {sv.std():.2f}")
    family = "iaaft" if endgap > 1 else "phase"
    other = "iaaft" if family == "phase" else "phase"
    gating_surr = acf >= 0.8
    print(f"surrogate family: {family}; gating: {gating_surr}")
    print("\n".join(screen_lines))
    if DRY:
        return
    sur = gatenull2.surrogate_doses(dose, family, N_SURR, SEED61)
    bb, t, nn = fit(grows, dose, spec)
    ts_shift = [fit(grows, dose, spec, k)[1] for k in SHIFTS]
    ts_surr = [fit(grows, s, spec)[1] for s in sur]
    ts_other = [
        fit(grows, s, spec)[1] for s in gatenull2.surrogate_doses(dose, other, N_SURR, SEED61)
    ]
    r_shift, r_surr, r_other = (
        pos_rank(t, ts_shift),
        pos_rank(t, ts_surr),
        pos_rank(t, ts_other),
    )
    ok = passes_pos(bb, t, r_shift, r_surr if gating_surr else None)
    cells: list[tuple[str, float, float, int]] = [("Gate", bb, t, nn)]

    def cell(label: str, sp: Spec, d: Mapping[int, float] = dose) -> None:
        rr = {m: r for m, r in build_mkt(mkt, daily, sp).items() if m in d}
        cells.append((label, *fit(rr, d, sp)))

    a, z = ROWS
    cell("Horizon 3 months (NW 3)", Spec(h=3, lags=3, first=a, last=z))
    cell("Horizon 6 months (NW 6)", Spec(h=6, lags=6, first=a, last=z))
    cell("No controls", Spec(h=12, lags=12, ctrl=(), first=a, last=z))
    cell("Without rv", Spec(h=12, lags=12, ctrl=("c12", "c1"), first=a, last=z))
    cell("Variance reading: ln SD of residuals, detrended", spec, dvar)
    cell("Level S(m), not detrended", spec, ac)
    cell("Rows 1991-01 .. 2007-12", Spec(h=12, lags=12, first=a, last=mi(2007, 12)))
    cell("Rows 2008-01 .. 2024-09", Spec(h=12, lags=12, first=mi(2008, 1), last=z))
    cell(
        "Without rows 2019-01 .. 2021-12",
        Spec(h=12, lags=12, drop=(mi(2019, 1), mi(2021, 12)), first=a, last=z),
    )
    rep = None
    if ok:
        rsp = Spec(h=12, lags=12, first=REP61[0], last=REP61[1])
        rrows = {m: r for m, r in build_mkt(mkt, daily, rsp).items() if m in dose}
        rb, rt, rn = fit(rrows, dose, rsp)
        rr = pos_rank(rt, [fit(rrows, s, rsp)[1] for s in sur])
        rep = (rb, rt, rn, rr, rb > 0 and rt >= 2 and rr <= 2)
    ns, nu, no = null_stats(ts_shift), null_stats(ts_surr), null_stats(ts_other)
    lines = [
        "# W61 `claims-slowing`: results",
        "",
        "Card: `research/cards/wide-35b.md`. Code: `research/lib/wide35.py w61`. One real run.",
        "",
        f"- {src}; dose SD {dv.std(ddof=1):.3f}; gate rows {nn}.",
        f"- AC1 S(m) on the gate rows: mean {sv.mean():.2f}, SD {sv.std():.2f}.",
        f"- Lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; surrogates `{family}`, "
        f"gating: {gating_surr}.",
        f"- **Gate: b {bb:+.3f} % per unit of D over 12 months, t {t:+.2f}; rank of t "
        f"{r_shift} of 41 (shifted), {r_surr} of 41 (surrogates). Pass: {ok}.**",
        f"- Shown, not gating: rank of t among 40 `{other}` surrogates: {r_other} of 41.",
        "",
        "Smoothing screen (`smoothscreen1`, weekly log ETA 539 initial claims SA levels):",
        "",
        "| Period | Changes | acf1 | acf2 | VR6 | Class | Flags |",
        "|---|---:|---:|---:|---:|---|---|",
        *screen_lines,
        "",
        "| Cell | b, % | t | Rows |",
        "|---|---:|---:|---:|",
    ]
    lines += [f"| {c[0]} | {c[1]:+.3f} | {c[2]:+.2f} | {c[3]} |" for c in cells]
    lines += ["", "| Null | SD | share \\|t\\|>=2 | 5% | 50% | 95% | min | max |"]
    lines += ["|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label, s in (
        ("Shifted (k 25..103)", ns),
        (f"Surrogates ({family})", nu),
        (f"Surrogates ({other}, shown)", no),
    ):
        lines.append(
            f"| {label} | {s['sd']:.2f} | {s['share2']:.2f} | {s['q05']:+.2f} | {s['q50']:+.2f} "
            f"| {s['q95']:+.2f} | {s['min']:+.2f} | {s['max']:+.2f} |"
        )
    pairs = list(zip(SHIFTS, ts_shift, strict=True))
    lines += ["", "Shifted t by k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in pairs)]
    lines += ["", "R61: " + ("not run (the gate failed)" if rep is None else str(rep))]
    text = "\n".join(lines) + "\n"
    (RESULTS / "claims-slowing.md").write_text(text)
    print(text)


def review_checks() -> None:  # pragma: no cover - needs the cache
    """Post-review diagnostics (shown, not gating): W60 rho_k at the top shifts; W61 on ETA 539
    initial claims NSA with a past-only seasonal adjustment (as-known: ETA 539 initial claims NSA
    is not revised)."""
    import long_x as lx
    from wide27 import parse_factors
    from wide28 import build as build_mkt
    from wide28 import parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    cpi_t = p8sub.read_copy(root, CPI)  # p8-resource-1: BLS
    cpi = {k_of(d): v for d, v in lx.parse_p8v(cpi_t) if k_of(d) <= CPI_LAST}
    dose = detrend(rolling(seasonal_adjust(inflation(cpi)), "dfa"))
    rows = [m for m in range(ROWS[0], ROWS[1] + 1) if m in dose]
    for k in (25, 27, 29, 37, 39):
        a = np.array([dose[m] for m in rows])
        b = np.array([dose[m - k] for m in rows])
        print(f"W60 rho_k k={k}: {np.corrcoef(a, b)[0, 1]:+.3f}")
    nsa = lx.parse_p8v(p8sub.read_copy(root, CLAIMS_NSA))
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    ac, _ = claims_indicators(past_seasonal(nsa), LAST - 1)
    d61 = detrend(ac)
    spec = Spec(h=12, lags=12, first=ROWS[0], last=ROWS[1])
    grows = {m: r for m, r in build_mkt(mkt, daily, spec).items() if m in d61}
    b, t, n = fit(grows, d61, spec)
    ts_shift = [fit(grows, d61, spec, k)[1] for k in SHIFTS]
    print(
        f"W61 on ETA 539 initial claims NSA, past-only seasonal: b {b:+.3f}, t {t:+.2f}, rows {n}, "
        f"shifted rank {pos_rank(t, ts_shift)} of 41; dose {ym(min(d61))} .. {ym(max(d61))}"
    )


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "review":
        review_checks()
    elif len(sys.argv) > 1 and sys.argv[1] == "w61":
        main_w61()
    else:
        main()
