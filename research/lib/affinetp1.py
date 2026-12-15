"""Lane affine-tp-1: an ACM-style (Adrian, Crump and Moench 2013) affine term-premium model per
country on the cached keyless zero curves (CA, CH, GB, US; zc-curve-1's cache), and gate W74
`inflation-uncertainty-tp-level` (card pushed before any number: research/cards/affine-tp-1.md;
counted under W24's mechanism).

Does a country's model 10-year term premium, own-detrended (minus its mean of the previous 60
months) and relative to the other panel countries, rise with W66's inflation-uncertainty dose D
(own-detrended, demeaned across the four)? Predicted b > 0 (ranks on t).

Model (per country, monthly, its own span 1985-01 .. 2025-09): K principal components of zero
yields at 12, 18, ..., 120 months; VAR(1); excess returns of n = 18 .. 120-month zeros over the
one-month rate regressed on VAR innovations and lagged factors; prices of risk lambda_0,
lambda_1; short-rate loadings by OLS; bond-price recursions with and without the prices of risk;
TP(n) = model yield - risk-neutral yield. Short rate: Svensson curve at one month (US, CH), a
Diebold-Li Nelson-Siegel curve fitted to the published 0.5 .. 10-year points at one month
(CA, GB). Zero curves only.

    DRY=1 uv run python -I research/lib/affinetp1.py   # honesty checks H1-H4, counts, acf
    uv run python -I research/lib/affinetp1.py         # the one real run -> results/

Month index: `wide27.mi`, y * 12 + month - 1. Yields in percent, continuously compounded.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import inflmemxc1 as ix  # noqa: E402
import zccurve1 as zc  # noqa: E402
from wide27 import mi, ym  # noqa: E402
from wide30 import detrend  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

PANEL = ("CA", "CH", "GB", "US")
FIRST = mi(1985, 1)
LAST = mi(2025, 9)
ROWS = (mi(1991, 1), mi(2025, 7))
LEAD = 2  # outcome month m + 2
BASE = 60  # own-detrending window (the dose's)
K = 5
PC_MATS = tuple(range(12, 121, 6))  # months
RX_MATS = (18, 24, 36, 48, 60, 72, 84, 96, 108, 120)
NS_LAMBDA = 0.0609  # Diebold-Li, per month
NS_POINTS = tuple(0.5 * i for i in range(1, 21))  # years 0.5 .. 10
SHIFTS = tuple(range(61, 140, 2))  # gating, clean offsets
W66_SHIFTS = ix.SHIFTS  # 25 .. 103, shown
N_SURR = 40
SEED = 7474
SEED_SP = 7475
SEED_SP_L = 7476
N_SP = 1000
MIN_RT = 120  # real-time fits: at least this many months
H1_MAX, H2_MIN, H3_MAX = 0.20, 0.80, 0.50
ACM_FILE = "affine-tp-1/2026-12-03/ACMTermPremium.xls"

Panel = dict[str, dict[int, float]]
YieldFn = dict[int, dict[int, float]]  # month -> {maturity in months: yield %}


# ------------------------------------------------------------------ pure: curves


def ns_loadings(tau: np.ndarray, lam: float = NS_LAMBDA) -> np.ndarray:
    """(len(tau), 3) Nelson-Siegel loadings at maturities tau (months)."""
    x = lam * np.asarray(tau, dtype=float)
    f1 = (1.0 - np.exp(-x)) / x
    return np.column_stack([np.ones_like(x), f1, f1 - np.exp(-x)])


def ns_short(points: Mapping[float, float], at_months: float = 1.0) -> float | None:
    """OLS Nelson-Siegel (fixed lambda) on {maturity in years: yield %}, read at `at_months`;
    None with fewer than 4 points."""
    if len(points) < 4:
        return None
    ks = sorted(points)
    a = ns_loadings(np.array([12.0 * k for k in ks]))
    b = np.linalg.lstsq(a, np.array([points[k] for k in ks]), rcond=None)[0]
    return float(ns_loadings(np.array([at_months]))[0] @ b)


def ns_points(curve: Mapping[float, float]) -> dict[float, float]:
    """The month's published yields at 0.5, 1.0, ..., 10 years (exact grid points only)."""
    out = {}
    for n in NS_POINTS:
        for k in (n, round(n, 4)):
            if k in curve:
                out[n] = curve[k]
                break
    return out


def needed_months() -> tuple[int, ...]:
    """Every maturity (months) the model reads from the data, besides the short rate."""
    s = set(PC_MATS) | set(RX_MATS) | {n - 1 for n in RX_MATS} | {24, 60, 120}
    return tuple(sorted(s))


def grid_yields(curve: Mapping[float, float], mats: Sequence[int]) -> dict[int, float] | None:
    """Linear interpolation of a published grid curve at maturities in months; None if any is
    outside the grid."""
    out = {}
    for n in mats:
        v = zc.interp(curve, n / 12.0)
        if v is None:
            return None
        out[n] = v
    return out


# ------------------------------------------------------------------ pure: the ACM model


@dataclass(frozen=True)
class Acm:
    mu: np.ndarray
    phi: np.ndarray
    sigma: np.ndarray
    s2: float
    lam0: np.ndarray
    lam1: np.ndarray
    d0: float
    d1: np.ndarray
    mean: np.ndarray  # yield means of the PC maturities
    w: np.ndarray  # PC weights (len(PC_MATS), K)
    r2_short: float


def pcs(y: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(scores T x k, means, weights) of the first k principal components of y (T x M)."""
    mean = y.mean(axis=0)
    z = y - mean
    val, vec = np.linalg.eigh(z.T @ z / len(z))
    w = vec[:, np.argsort(val)[::-1][:k]]
    return z @ w, mean, w


def fit_acm(
    ypc: np.ndarray,
    rx: np.ndarray,
    r: np.ndarray,
    k: int = K,
) -> tuple[Acm, np.ndarray]:
    """ACM three-step estimator. ypc: T x len(PC_MATS) yields (%); rx: (T-1) x N monthly log
    excess returns (decimal) from t to t+1, rx[t, j] for maturity RX_MATS[j] bought at t;
    r: T short rates (monthly decimal log yield). Returns (model, X)."""
    x, mean, w = pcs(ypc, k)
    t = len(x)
    z = np.column_stack([np.ones(t - 1), x[:-1]])
    coef = np.linalg.lstsq(z, x[1:], rcond=None)[0]
    mu, phi = coef[0], coef[1:].T
    v = x[1:] - z @ coef
    sigma = v.T @ v / (t - 1)
    zr = np.column_stack([np.ones(t - 1), v, x[:-1]])
    cr = np.linalg.lstsq(zr, rx, rcond=None)[0]  # (1 + 2k) x N
    a, beta, c = cr[0], cr[1 : k + 1], cr[k + 1 :].T  # a: N, beta: k x N, c: N x k
    e = rx - zr @ cr
    s2 = float((e * e).sum() / e.size)
    bstar = np.array([np.outer(beta[:, j], beta[:, j]).ravel() for j in range(beta.shape[1])])
    bb = np.linalg.inv(beta @ beta.T) @ beta
    lam0 = bb @ (a + 0.5 * (bstar @ sigma.ravel() + s2))
    lam1 = bb @ c
    zs = np.column_stack([np.ones(t), x])
    ds = np.linalg.lstsq(zs, r, rcond=None)[0]
    res = r - zs @ ds
    r2 = 1.0 - float(res @ res) / float(((r - r.mean()) ** 2).sum())
    m = Acm(mu, phi, sigma, s2, lam0, lam1, float(ds[0]), ds[1:], mean, w, r2)
    return m, x


def loadings(m: Acm, nmax: int, risk_neutral: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """(A, B): log price of an n-month zero = A[n] + B[n] @ X, n = 0 .. nmax (ACM recursion)."""
    k = len(m.mu)
    l0 = np.zeros(k) if risk_neutral else m.lam0
    l1 = np.zeros((k, k)) if risk_neutral else m.lam1
    a = np.zeros(nmax + 1)
    b = np.zeros((nmax + 1, k))
    for n in range(1, nmax + 1):
        bp = b[n - 1]
        a[n] = a[n - 1] + bp @ (m.mu - l0) + 0.5 * (bp @ m.sigma @ bp + m.s2) - m.d0
        b[n] = bp @ (m.phi - l1) - m.d1
    return a, b


def model_yields(m: Acm, x: np.ndarray, n: int, risk_neutral: bool = False) -> np.ndarray:
    """Model n-month yield (%) for each row of X."""
    a, b = loadings(m, n, risk_neutral)
    return -1200.0 * (a[n] + x @ b[n]) / n


def term_premium(m: Acm, x: np.ndarray, n: int) -> np.ndarray:
    return model_yields(m, x, n) - model_yields(m, x, n, True)


def excess_returns(yd: Sequence[Mapping[int, float]], r: np.ndarray) -> np.ndarray:
    """(T-1) x N: n y_t(n)/1200 - (n-1) y_{t+1}(n-1)/1200 - r_t (r monthly decimal)."""
    out = np.empty((len(yd) - 1, len(RX_MATS)))
    for t in range(len(yd) - 1):
        for j, n in enumerate(RX_MATS):
            out[t, j] = n * yd[t][n] / 1200.0 - (n - 1) * yd[t + 1][n - 1] / 1200.0 - r[t]
    return out


def run_acm(
    months: Sequence[int],
    yd: Mapping[int, Mapping[int, float]],
    short: Mapping[int, float],
    k: int = K,
) -> tuple[Acm, dict[str, dict[int, float]], dict[int, float]]:
    """Fit on consecutive `months`; returns (model, {'tp10', 'tp5', 'y2', 'y5', 'y10'}: month ->
    value, fit errors RMSE (pp) by maturity 24/60/120)."""
    seq = [yd[m] for m in months]
    ypc = np.array([[d[n] for n in PC_MATS] for d in seq])
    r = np.array([short[m] / 1200.0 for m in months])
    model, x = fit_acm(ypc, excess_returns(seq, r), r, k)
    out: dict[str, dict[int, float]] = {}
    rmse = {}
    for n in (24, 60, 120):
        fy = model_yields(model, x, n)
        out[f"y{n // 12}"] = dict(zip(months, fy.tolist(), strict=True))
        obs = np.array([d[n] for d in seq])
        rmse[n] = float(np.sqrt(np.mean((fy - obs) ** 2)))
    out["tp10"] = dict(zip(months, term_premium(model, x, 120).tolist(), strict=True))
    out["tp5"] = dict(zip(months, term_premium(model, x, 60).tolist(), strict=True))
    return model, out, rmse


def realtime_tp10(
    months: Sequence[int],
    yd: Mapping[int, Mapping[int, float]],
    short: Mapping[int, float],
    k: int = K,
    min_n: int = MIN_RT,
) -> dict[int, float]:
    """TP10 at each month from a model fitted on the months up to it (at least min_n)."""
    out: dict[int, float] = {}
    for i in range(min_n - 1, len(months)):
        _, o, _ = run_acm(months[: i + 1], yd, short, k)
        out[months[i]] = o["tp10"][months[i]]
    return out


def max_eig(phi: np.ndarray) -> float:
    return float(np.max(np.abs(np.linalg.eigvals(phi))))


def longest_run(months: Sequence[int]) -> list[int]:
    """The longest stretch of consecutive months."""
    ms = sorted(months)
    best: list[int] = []
    cur: list[int] = []
    for m in ms:
        cur = [*cur, m] if cur and m == cur[-1] + 1 else [m]
        if len(cur) > len(best):
            best = cur
    return best


# ------------------------------------------------------------------ pure: gate pieces


def clean_shift(k: int, base: int = BASE, lead: int = LEAD) -> bool:
    """True when the real-alignment outcome window of D(m - k), TP over m-k+lead-base ..
    m-k+lead, shares no month with the gate outcome's window m+lead-base .. m+lead."""
    return m_hi(-k, lead) < m_lo(0, base, lead)


def m_hi(off: int, lead: int = LEAD) -> int:
    return off + lead


def m_lo(off: int, base: int = BASE, lead: int = LEAD) -> int:
    return off + lead - base


def outcome_rows(
    y: Mapping[str, Mapping[int, float]],
    dose: Mapping[str, Mapping[int, float]],
    first: int,
    last: int,
    lead: int = LEAD,
    drop: tuple[int, int] | None = None,
) -> list[tuple[str, int, float, float, float]]:
    """(i, m, y(i, m + lead), 0, 0) for m in first .. last with D and y defined (the zeros fill
    `inflmemxc1.fit`'s control slots, unused with controls off)."""
    out = []
    for c in sorted(dose):
        for m in sorted(dose[c]):
            if not first <= m <= last or (drop and drop[0] <= m <= drop[1]):
                continue
            v = y.get(c, {}).get(m + lead)
            if v is None:
                continue
            out.append((c, m, v, 0.0, 0.0))
    return out


def lead_change(s: Mapping[int, float], h: int = 12) -> dict[int, float]:
    """Series dated t holding s(t + h) - s(t): read by `outcome_rows` at m + 2, it is the change
    from m + 2 to m + 2 + h."""
    return {t: s[t + h] - v for t, v in s.items() if t + h in s}


def parse_acm_rows(rows: Sequence[Sequence[object]]) -> dict[int, float]:
    """NY Fed ACM monthly sheet rows: header with DATE and ACMTP10, then 'DD-Mon-YYYY' rows."""
    hdr = [str(v) for v in rows[0]]
    i, j = hdr.index("DATE"), hdr.index("ACMTP10")
    out: dict[int, float] = {}
    for r in rows[1:]:
        try:
            d = datetime.strptime(str(r[i]).strip(), "%d-%b-%Y")
            out[mi(d.year, d.month)] = float(r[j])  # type: ignore[arg-type]
        except (ValueError, TypeError):
            continue
    return out


# ------------------------------------------------------------------ data (needs the cache)


def country_data(
    cc: str, ns_all: bool = False
) -> tuple[YieldFn, dict[int, float], dict[str, list[float]]]:  # pragma: no cover - cache
    """(month -> {months: yield}, month -> short rate %, short-rate check errors) for one country,
    months FIRST .. LAST with every needed maturity and a short rate."""
    mats = needed_months()
    yd: YieldFn = {}
    short: dict[int, float] = {}
    chk: dict[str, list[float]] = {}
    if cc in ("US", "CH"):
        raw = (
            zc.parse_gsw(zc._read("us/feds200628.csv"))
            if cc == "US"
            else zc.parse_snb_params(zc._read("ch/rendopar.csv"))
        )
        for m, p in zc.month_end(raw).items():
            if not FIRST <= m <= LAST:
                continue
            yd[m] = {n: zc.nss(p, n / 12.0) for n in mats}
            pts = {n: zc.nss(p, n) for n in NS_POINTS}
            ns1 = ns_short(pts)
            sv1 = zc.nss(p, 1.0 / 12.0)
            if ns1 is not None:
                chk.setdefault("ns_vs_svensson_1m", []).append(ns1 - sv1)
            short[m] = ns1 if (ns_all and ns1 is not None) else sv1
        return yd, short, chk
    me = (
        zc.month_end(zc.parse_boc(zc._read("ca/boc_zero_all.csv")))
        if cc == "CA"
        else zc.month_end(zc._boe())
    )
    for m, c in me.items():
        if not FIRST <= m <= LAST:
            continue
        g = grid_yields(c, mats)
        s = ns_short(ns_points(c))
        if g is None or s is None:
            continue
        yd[m], short[m] = g, s
        if cc == "GB" and round(1.0 / 12.0, 4) in c:
            chk.setdefault("ns_vs_boe_1m", []).append(s - c[round(1.0 / 12.0, 4)])
        if cc == "CA" and 0.25 in c:
            s3 = ns_short(ns_points(c), 3.0)
            if s3 is not None:
                chk.setdefault("ns3m_vs_boc_3m", []).append(s3 - c[0.25])
    return yd, short, chk


def acm_published() -> dict[int, float]:  # pragma: no cover - needs the cache
    import xlrd

    from grimstrade.cache import cache_root

    try:
        base = cache_root()
    except (SystemExit, KeyError):
        base = Path("~/data/grimstrade").expanduser()
    book = xlrd.open_workbook(str(base / ACM_FILE))
    sh = book.sheet_by_name("ACM Monthly")
    return parse_acm_rows([sh.row_values(i) for i in range(sh.nrows)])


def corr_on(a: Mapping[int, float], b: Mapping[int, float]) -> tuple[float, float, int]:
    """(correlation, mean of a - b, n) over common keys."""
    ks = sorted(set(a) & set(b))
    if len(ks) < 3:
        return math.nan, math.nan, len(ks)
    x = np.array([a[k] for k in ks])
    y = np.array([b[k] for k in ks])
    return float(np.corrcoef(x, y)[0, 1]), float((x - y).mean()), len(ks)


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1
    import paneldksize1
    import panelnull
    import wide39 as w39

    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    def rmse(v: Sequence[float]) -> float:
        a = np.array(v)
        return float(np.sqrt(np.mean(a * a))) if len(a) else math.nan

    data = {c: country_data(c) for c in PANEL}
    fits: dict[str, tuple[Acm, dict[str, dict[int, float]], dict[int, float], list[int]]] = {}
    say("## Honesty checks H1-H4 (card; any failure: no gate)")
    say()
    say(
        "| Country | months fitted | RMSE 2y / 5y / 10y (pp) | max abs eig Phi | "
        "short-rate R^2 on X | TP10 mean / SD (pp) |"
    )
    say("|---|---|---|---:|---:|---|")
    ok = True
    for c in PANEL:
        yd, short, _ = data[c]
        run = longest_run([m for m in yd if m in short])
        model, out, err = run_acm(run, yd, short)
        fits[c] = (model, out, err, run)
        tp = np.array(list(out["tp10"].values()))
        e = max_eig(model.phi)
        ok &= max(err.values()) <= H1_MAX and e < 1.0
        gaps = len([m for m in yd if m in short]) - len(run)
        say(
            f"| {c} | {ym(run[0])} .. {ym(run[-1])} ({len(run)}; {gaps} outside the run) | "
            f"{err[24]:.3f} / {err[60]:.3f} / {err[120]:.3f} | {e:.4f} | {model.r2_short:.3f} | "
            f"{tp.mean():+.2f} / {tp.std(ddof=1):.2f} |"
        )
    acm = acm_published()
    rho, md, n = corr_on(fits["US"][1]["tp10"], acm)
    ok &= rho >= H2_MIN
    ch12 = {
        m: v - fits["US"][1]["tp10"][m - 12]
        for m, v in fits["US"][1]["tp10"].items()
        if m - 12 in fits["US"][1]["tp10"]
    }
    a12 = {m: v - acm[m - 12] for m, v in acm.items() if m - 12 in acm}
    rho12, _, n12 = corr_on(ch12, a12)
    say()
    say(
        f"H2 (US vs published ACMTP10, levels): corr {rho:.3f}, mean difference (ours - ACM) "
        f"{md:+.2f} pp, {n} months; 12-month changes corr {rho12:.3f} ({n12} months)."
    )
    gb = data["GB"][2].get("ns_vs_boe_1m", [])
    h3 = rmse(gb)
    ok &= h3 <= H3_MAX
    say(
        f"H3 (NS-rule 1-month rate vs BoE's published 1-month, GB): RMSE {h3:.3f} pp, mean "
        f"{np.mean(gb):+.3f}, {len(gb)} months. Shown: NS rule vs US Svensson 1m RMSE "
        f"{rmse(data['US'][2]['ns_vs_svensson_1m']):.3f}; vs CH Svensson 1m "
        f"{rmse(data['CH'][2]['ns_vs_svensson_1m']):.3f}; NS rule at 3m vs BoC 3m RMSE "
        f"{rmse(data['CA'][2].get('ns3m_vs_boc_3m', [])):.3f} pp."
    )
    say(f"H1 bar {H1_MAX} pp, H2 bar {H2_MIN}, H3 bar {H3_MAX} pp, H4 eig < 1: **all hold: {ok}**.")
    if not ok:
        say()
        say("**An honesty check failed: no gate (card). Descriptive only.**")
        _write(lines)
        return

    cpi = ix.load_cpi(PANEL)  # the gate reads no P8-origin input (bond-resource-1)
    unc = {c: w39.country_unc(cpi[c]) for c in PANEL}
    own = {c: detrend(unc[c]) for c in PANEL}
    dose = ix.demean(own, PANEL)
    tp10 = {c: fits[c][1]["tp10"] for c in PANEL}
    tps = {c: detrend(tp10[c]) for c in PANEL}
    yrel = ix.relative(tps, PANEL)
    grows = outcome_rows(yrel, dose, *ROWS)
    spec = ix.FitSpec(controls=False)
    acf = ix.pooled_acf(dose, *ROWS)
    gating = acf >= 0.8
    gv = np.array([dose[r[0]][r[1]] for r in grows])
    say()
    say("## Dry run (counts; no dose-outcome number)")
    say()
    per = {c: [r[1] for r in grows if r[0] == c] for c in PANEL}
    say(
        "Gate rows "
        + f"{len(grows)}: "
        + ", ".join(f"{c} {len(v)} ({ym(min(v))} .. {ym(max(v))})" for c, v in per.items() if v)
        + "."
    )
    say(
        f"Pooled within-country lag-1 acf of D on the gate rows {acf:.3f}: IAAFT gates: "
        f"{gating}. D SD {gv.std(ddof=1):.3f}. Outcome SD "
        f"{np.std([r[2] for r in grows], ddof=1):.3f} pp."
    )
    say(f"Clean shifts (k = {SHIFTS[0]} .. {SHIFTS[-1]}): {all(clean_shift(k) for k in SHIFTS)}.")
    if DRY:
        _write(lines, dry=True)
        return

    b0, t0, n0 = ix.fit(grows, dose, spec=spec)
    ts_shift = [ix.fit(grows, dose, k, spec)[1] for k in SHIFTS]
    ts_w66 = [ix.fit(grows, dose, k, spec)[1] for k in W66_SHIFTS]
    sur = hhcredit1.surrogates(dose, N_SURR, SEED)
    ts_surr = [ix.fit(grows, s, spec=spec)[1] for s in sur]
    r_shift, r_surr = ix.rank_high(t0, ts_shift), ix.rank_high(t0, ts_surr)
    g, mask, cs, m0 = w39.to_grid(dose)
    spa = paneldksize1.shared_phase(np.random.default_rng(SEED_SP), g, mask, N_SP)
    ts_sp = [ix.fit(grows, w39.grid_dose(spa, mask, cs, m0, k), spec=spec)[1] for k in range(N_SP)]
    asp = np.abs(np.array([t for t in ts_sp if not math.isnan(t)]))
    q95 = float(np.quantile(asp, 0.95))
    passed = ix.passes(b0, t0, r_shift, r_surr if gating else None) and t0 > q95
    sd = float(gv.std(ddof=1))

    def fam(ts: Sequence[float]) -> str:
        a = np.array([t for t in ts if not math.isnan(t)])
        return (
            f"SD {a.std(ddof=1):.2f}, median {np.median(a):+.2f}, 5/95% "
            f"{np.quantile(a, 0.05):+.2f}/{np.quantile(a, 0.95):+.2f}, extremes "
            f"{a.min():+.2f}/{a.max():+.2f}, share |t| > 2 {np.mean(np.abs(a) > 2):.0%}"
        )

    say()
    say("## Result")
    say()
    say(
        f"**W74: b {b0:+.3f} pp of 10-year term premium per unit of D ({b0 * sd:+.3f} pp per SD "
        f"of {sd:.3f}), DK t {t0:+.2f}, {n0} rows; rank of t {r_shift} of 41 clean shifted "
        f"calendars and {r_surr} of 41 IAAFT surrogates ({'gating' if gating else 'shown'}); "
        f"S-null 95% |t| {q95:.2f} (kill if t <= it): "
        f"{'PASS (kill-only, unreplicated)' if passed else 'FAIL'}.**"
    )
    say()
    say(
        f"Shared-phase S null (paneldksize1.shared_phase, {len(asp)} draws, seed {SEED_SP}): true "
        f"t at percentile {w39.percentile(t0, ts_sp):.1f}; P(|t| >= 2) {np.mean(asp >= 2):.1%}; "
        f"95% |t| {q95:.2f}; mean t {np.nanmean(ts_sp):+.2f}."
    )
    say(f"Clean shifted null (k 61..139): {fam(ts_shift)}.")
    say(f"IAAFT null: {fam(ts_surr)}.")
    say(
        f"W66's shifts (k 25..103, shown, overlapping windows): rank "
        f"{ix.rank_high(t0, ts_w66)} of 41; {fam(ts_w66)}."
    )

    a, z = ROWS
    cells: list[tuple[str, float, float, int]] = [("Gate (TP10*, relative, D)", b0, t0, n0)]
    lvl = ix.demean({c: {m: v for m, v in unc[c].items() if m in own[c]} for c in PANEL}, PANEL)
    raw_rel = ix.relative(tp10, PANEL)
    lrows = outcome_rows(raw_rel, lvl, a, z)
    bl, tl, nl = ix.fit(lrows, lvl, spec=spec)
    gl, mkl, csl, m0l = w39.to_grid(lvl)
    spl = paneldksize1.shared_phase(np.random.default_rng(SEED_SP_L), gl, mkl, N_SP)
    ts_spl = [
        ix.fit(lrows, w39.grid_dose(spl, mkl, csl, m0l, k), spec=spec)[1] for k in range(N_SP)
    ]
    aspl = np.abs(np.array([t for t in ts_spl if not math.isnan(t)]))
    cells.append(("1. Raw TP10 level, relative, on level dose L", bl, tl, nl))
    cells.append(
        (
            "2. Raw TP10 level, relative, on D",
            *ix.fit(outcome_rows(raw_rel, dose, a, z), dose, spec=spec),
        )
    )
    chg = ix.relative({c: lead_change(tp10[c]) for c in PANEL}, PANEL)
    cells.append(
        (
            "3. Change TP10(m+14) - TP10(m+2), relative, on D",
            *ix.fit(outcome_rows(chg, dose, a, z), dose, spec=spec),
        )
    )
    fwd = {c: {m: 2.0 * v - fits[c][1]["tp5"][m] for m, v in tp10[c].items()} for c in PANEL}
    frel = ix.relative({c: detrend(fwd[c]) for c in PANEL}, PANEL)
    cells.append(
        (
            "4. 5-10y forward TP*, relative, on D",
            *ix.fit(outcome_rows(frel, dose, a, z), dose, spec=spec),
        )
    )
    tp3 = {c: run_acm(fits[c][3], data[c][0], data[c][1], 3)[1]["tp10"] for c in PANEL}
    cells.append(
        (
            "5. K = 3",
            *ix.fit(
                outcome_rows(ix.relative({c: detrend(tp3[c]) for c in PANEL}, PANEL), dose, a, z),
                dose,
                spec=spec,
            ),
        )
    )
    tpns: dict[str, dict[int, float]] = {}
    for c in PANEL:
        if c in ("US", "CH"):
            yd2, sh2, _ = country_data(c, ns_all=True)
            tpns[c] = run_acm(longest_run([m for m in yd2 if m in sh2]), yd2, sh2)[1]["tp10"]
        else:
            tpns[c] = tp10[c]
    cells.append(
        (
            "6. NS short-rate rule in all four",
            *ix.fit(
                outcome_rows(ix.relative({c: detrend(tpns[c]) for c in PANEL}, PANEL), dose, a, z),
                dose,
                spec=spec,
            ),
        )
    )
    rt = {c: realtime_tp10(fits[c][3], data[c][0], data[c][1]) for c in PANEL}
    rtrows = outcome_rows(ix.relative({c: detrend(rt[c]) for c in PANEL}, PANEL), dose, a, z)
    cells.append(("7. Real-time ACM (expanding, >= 120 months)", *ix.fit(rtrows, dose, spec=spec)))
    cells.append(
        (
            "8a. Rows 1991-01 .. 2007-12",
            *ix.fit([r for r in grows if r[1] < ix.HALF], dose, spec=spec),
        )
    )
    cells.append(
        (
            "8b. Rows 2008-01 .. 2025-07",
            *ix.fit([r for r in grows if r[1] >= ix.HALF], dose, spec=spec),
        )
    )
    cells.append(
        (
            "8c. Without rows 2020-01 .. 2023-12",
            *ix.fit(outcome_rows(yrel, dose, a, z, drop=ix.PANDEMIC), dose, spec=spec),
        )
    )
    inf12 = ix.demean({c: w39.pi12(cpi[c]) for c in PANEL}, PANEL)
    cells.append(
        (
            "9. + 12-month CPI inflation, demeaned",
            *ix.fit(grows, dose, spec=ix.FitSpec(controls=False, extra=(inf12,))),
        )
    )
    for drop in PANEL:
        p3 = tuple(c for c in PANEL if c != drop)
        d3 = ix.demean(own, p3)
        y3 = ix.relative({c: tps[c] for c in p3}, p3)
        cells.append((f"10. Without {drop}", *ix.fit(outcome_rows(y3, d3, a, z), d3, spec=spec)))
    fb, ft, fn = ix.fama_macbeth(grows, dose, 12, 4)
    say()
    say("| Cell (pp of TP per unit of dose) | b | t | rows |")
    say("|---|---:|---:|---:|")
    for lab, b, t, n in cells:
        say(f"| {'**' + lab + '**' if lab.startswith('Gate') else lab} | {ix.fmt(b, t, n)} |")
    say(f"| 11. Fama-MacBeth (monthly slopes, NW 12; n = months) | {ix.fmt(fb, ft, fn)} |")
    say()
    say(
        f"Cell 1's own S null (L's draws, seed {SEED_SP_L}): percentile "
        f"{w39.percentile(tl, ts_spl):.1f}; P(|t| >= 2) {np.mean(aspl >= 2):.1%}; 95% |t| "
        f"{np.quantile(aspl, 0.95):.2f}."
    )
    say()
    say("12. Per country (own TP10* on own-detrended u, constant, NW 18; uncalibrated):")
    say()
    say("| Country | b | t | rows |")
    say("|---|---:|---:|---:|")
    for c in PANEL:
        cr = outcome_rows({c: tps[c]}, {c: own[c]}, a, z)
        say(f"| {c} | {ix.fmt(*ix.fit(cr, {c: own[c]}, spec=spec))} |")
    say()
    say("13. Within-country rho_k beside t_k (gating shifts; descriptive):")
    say()
    say("| k | t_k | rho_k within-market | rows |")
    say("|---:|---:|---:|---:|")
    for rk, tk in zip(panelnull.rho_table(grows, dose, SHIFTS), ts_shift, strict=True):
        say(f"| {rk.k} | {tk:+.2f} | {rk.within:+.2f} | {rk.n} |")
    say()
    say("No replication sample exists (card): a pass would stay unreplicated.")
    _write(lines)


def _write(lines: Sequence[str], dry: bool = False) -> None:  # pragma: no cover - output
    name = "inflation-uncertainty-tp-level-dry.md" if dry else "inflation-uncertainty-tp-level.md"
    out = RESULTS / name
    out.write_text(
        "# W74 `inflation-uncertainty-tp-level`: run output\n\n"
        "Lane affine-tp-1, card `research/cards/affine-tp-1.md`; produced by "
        f"`research/lib/affinetp1.py` ({'dry run' if dry else 'the one real run'}). "
        "Statistics only.\n\n" + "\n".join(lines) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
