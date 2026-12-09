"""trend-dgp-1: do (A) a trend data model (AR(1) latent drift, or a two-state Markov-switching
drift, on top of rulec-speed-2's fitted GJR-GARCH-t volatility) or (B) a stationary block
bootstrap of each market's real returns reproduce #347's real rule-C-minus-rule-X gaps G of the
fast own-vol book on its 26 markets? Card: research/cards/trend-dgp-1.md.

    uv run python -I research/lib/trenddgp1.py fit        # parameters and block lengths (card)
    uv run python -I research/lib/trenddgp1.py time       # timing, no Sharpe printed
    uv run python -I research/lib/trenddgp1.py run [--draws N] [--workers 4] [--log]

Books (rule C and rule X, #347's code) and the per-market G come from rulec-speed-2's
`rulecspeed2.books_cx`, the GJR-GARCH-t fit from `rulecspeed2.fit_gjr` and its summaries from
`rulecspeed2.summarise_a`, all imported unchanged. Needs the 26 markets' cached data (bonds and
FX from the macro cache, ETFs from the held P0 copy through the harness); no download.
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from datetime import UTC, datetime  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rulecspeed2 as r2  # noqa: E402

IDEA = "trend-dgp-1"
SEED = 20261209
RESEARCH = Path(__file__).resolve().parents[1]
GROUPS = r2.GROUPS
ARMS = ("ar-drift", "ms-drift", "sb-252", "sb-pw")
SB_FIXED = 252  # sb-252: mean block length in sessions (one year: the sleeve's 12-month look-back)
CLIP = r2.CLIP


# --- fits (part A) ---


def gjr_h_real(r: np.ndarray, g: dict[str, float]) -> np.ndarray:
    """Filtered GJR variance on the real series (rulec-speed-2's fit, constant mean mu)."""
    return r2._gjr_h(r - g["mu"], g["omega"], g["alpha"], g["gamma"], g["beta"], g["h0"])


def kalman_ll(r: np.ndarray, h: np.ndarray, m: float, phi: float, q: float) -> float:
    """Gaussian quasi log-likelihood of r_t = mu_t + e_t, Var e_t = h_t (given),
    mu_t - m = phi (mu_{t-1} - m) + eta_t, Var eta = q; stationary start."""
    a = 0.0
    p = q / (1 - phi * phi)
    ll = 0.0
    c = math.log(2 * math.pi)
    for t in range(len(r)):
        f = p + h[t]
        v = r[t] - m - a
        ll -= 0.5 * (c + math.log(f) + v * v / f)
        kg = p / f
        a = phi * (a + kg * v)
        p = phi * phi * (p - kg * p) + q
    return ll


def fit_ar(r: np.ndarray, h: np.ndarray, per: int = 1) -> dict[str, float]:
    """QML (Kalman filter, Gaussian errors with the GJR variance h) of the AR(1) latent drift
    on returns of `per` sessions each; fitted in percent units. phi = 1 - exp(lk), q = exp(lq);
    three starts (drift half-lives of about 21, 126 and 504 sessions); L-BFGS-B. Half-life in
    periods."""
    from scipy.optimize import minimize

    x, hh = 100.0 * r, 1e4 * h

    def nll(p: np.ndarray) -> float:
        m, lk, lq = p
        phi = 1 - math.exp(lk)
        if not 0 <= phi < 1:
            return 1e12
        return -kalman_ll(x, hh, m, phi, math.exp(lq))

    best = None
    vbar = float(hh.mean())
    for hl in (21 / per, 126 / per, 504 / per):
        k0 = 1 - 0.5 ** (1 / max(hl, 1.0))
        # start: stationary drift SD 2% of the daily noise SD
        q0 = (0.02**2 * vbar) * (1 - (1 - k0) ** 2)
        p0 = np.array([float(x.mean()), math.log(k0), math.log(q0)])
        bnds = [(-5, 5), (math.log(1e-5), math.log(0.999)), (-40, 2)]
        got = minimize(nll, p0, method="L-BFGS-B", bounds=bnds)
        if best is None or got.fun < best.fun:
            best = got
    assert best is not None
    m, lk, lq = (float(v) for v in best.x)
    phi = 1 - math.exp(lk)
    q = math.exp(lq) / 1e4
    sd_mu = math.sqrt(q / (1 - phi * phi))
    ll0 = kalman_ll(x, hh, float(x.mean()), 0.0, 1e-30)
    return {
        "m": m / 100,
        "phi": phi,
        "q": q,
        "half_life": math.log(0.5) / math.log(phi) if phi > 0 else 0.0,
        "sd_mu_ann": sd_mu * 252 / per,
        "ll": -float(best.fun),
        "lr": 2 * (-float(best.fun) - ll0),
    }


def hamilton_ll(
    r: np.ndarray, h: np.ndarray, mu: tuple[float, float], p11: float, p22: float
) -> tuple[float, float]:
    """Log-likelihood of a two-state Markov-switching mean (states 0, 1, stay probabilities p11,
    p22) with Gaussian errors of variance h (given); stationary start. Returns (ll, P(state 1))."""
    pi1 = (1 - p11) / (2 - p11 - p22)  # stationary probability of state 1
    w0, w1 = 1 - pi1, pi1
    ll = 0.0
    c = math.log(2 * math.pi)
    m0, m1 = mu
    for t in range(len(r)):
        ht = h[t]
        d0, d1 = r[t] - m0, r[t] - m1
        f0 = math.exp(-0.5 * d0 * d0 / ht)
        f1 = math.exp(-0.5 * d1 * d1 / ht)
        s = w0 * f0 + w1 * f1
        if s <= 0:
            return -1e12, pi1
        ll += math.log(s) - 0.5 * (c + math.log(ht))
        u0, u1 = w0 * f0 / s, w1 * f1 / s
        w0 = u0 * p11 + u1 * (1 - p22)
        w1 = 1 - w0
    return ll, pi1


def fit_ms(r: np.ndarray, h: np.ndarray, per: int = 1) -> dict[str, float]:
    """MLE (Hamilton filter, Gaussian errors with the GJR variance h) of a two-state switching
    drift; fitted in percent units; stay probabilities via logits; three starts (regime mean
    durations about 21, 126 and 504 sessions, drifts mean +/- 0.1 daily SD); L-BFGS-B. State 1
    is the one with the higher drift. Returns of `per` sessions each; durations in periods."""
    from scipy.optimize import minimize

    x, hh = 100.0 * r, 1e4 * h
    sd = float(np.sqrt(hh.mean()))

    def nll(p: np.ndarray) -> float:
        m0, m1, l1, l2 = p
        p11, p22 = 1 / (1 + math.exp(-l1)), 1 / (1 + math.exp(-l2))
        return -hamilton_ll(x, hh, (m0, m1), p11, p22)[0]

    best = None
    for dur in (max(21 / per, 2.0), 126 / per, 504 / per):
        lg = math.log((1 - 1 / dur) / (1 / dur))
        p0 = np.array([float(x.mean()) - 0.1 * sd, float(x.mean()) + 0.1 * sd, lg, lg])
        bnds = [(-5, 5), (-5, 5), (0.0, 12.0), (0.0, 12.0)]
        got = minimize(nll, p0, method="L-BFGS-B", bounds=bnds)
        if best is None or got.fun < best.fun:
            best = got
    assert best is not None
    m0, m1, l1, l2 = (float(v) for v in best.x)
    p11, p22 = 1 / (1 + math.exp(-l1)), 1 / (1 + math.exp(-l2))
    if m0 > m1:  # order: state 1 = up
        m0, m1, p11, p22 = m1, m0, p22, p11
    pi_up = (1 - p11) / (2 - p11 - p22)
    ll0 = hamilton_ll(x, hh, (float(x.mean()), float(x.mean())), 0.5, 0.5)[0]
    return {
        "mu_dn": m0 / 100,
        "mu_up": m1 / 100,
        "p_dn": p11,
        "p_up": p22,
        "dur_dn": 1 / (1 - p11),
        "dur_up": 1 / (1 - p22),
        "pi_up": pi_up,
        "ll": -float(best.fun),
        "lr": 2 * (-float(best.fun) - ll0),
    }


PER = 21  # sessions per period of the trend fits (about a month)


def to_periods(r: np.ndarray, h: np.ndarray, per: int = PER) -> tuple[np.ndarray, np.ndarray]:
    """Non-overlapping sums of `per` daily returns and of the GJR variances (the tail that does
    not fill a period is dropped)."""
    n = len(r) // per * per
    return r[:n].reshape(-1, per).sum(1), h[:n].reshape(-1, per).sum(1)


def ar_daily(p: dict[str, float], per: int = PER) -> dict[str, float]:
    """Period AR(1) drift to the daily simulation: daily drift = period drift / per, phi_d =
    phi^(1/per) (same half-life in sessions), q_d keeps the stationary SD of the daily drift."""
    phi_d = p["phi"] ** (1 / per)
    sd_d = math.sqrt(p["q"] / (1 - p["phi"] ** 2)) / per
    return {"m": p["m"] / per, "phi": phi_d, "q": sd_d**2 * (1 - phi_d**2)}


def ms_daily(p: dict[str, float], per: int = PER) -> dict[str, float]:
    """Period switching drift to the daily simulation: drifts / per, mean durations x per."""
    return {
        "mu_up": p["mu_up"] / per,
        "mu_dn": p["mu_dn"] / per,
        "p_up": 1 - (1 - p["p_up"]) / per,
        "p_dn": 1 - (1 - p["p_dn"]) / per,
        "pi_up": p["pi_up"],
    }


# --- stationary bootstrap (part B) ---


def pw_block(x: np.ndarray) -> float:
    """Politis-White (2004) optimal mean block length for the stationary bootstrap, with the
    Patton-Politis-White (2009) correction: flat-top lag window, m_hat = the first lag after
    which K_N = max(5, sqrt(log10 n)) autocorrelations in a row are below 2 sqrt(log10 n / n),
    M = 2 m_hat; b = (2 G^2 / D)^(1/3) n^(1/3), D = 2 g0^2; capped at min(3 sqrt(n), n / 3)."""
    n = len(x)
    y = x - x.mean()
    kn = max(5, math.ceil(math.sqrt(math.log10(n))))
    mmax = math.ceil(math.sqrt(n)) + kn
    bmax = math.ceil(min(3 * math.sqrt(n), n / 3))
    c = 2 * math.sqrt(math.log10(n) / n)
    v0 = float(y @ y) / n
    acv = np.array([float(y[: n - k] @ y[k:]) / n for k in range(mmax + 1)])
    rho = acv / v0
    m_hat = None
    for k in range(1, mmax - kn + 2):
        if np.all(np.abs(rho[k : k + kn]) < c):
            m_hat = k - 1
            break
    if m_hat is None:
        m_hat = mmax - kn
    M = min(2 * max(m_hat, 1), mmax)
    ks = np.arange(-M, M + 1)
    u = np.abs(ks) / M
    lam = np.where(u <= 0.5, 1.0, np.where(u <= 1, 2 * (1 - u), 0.0))
    r_k = acv[np.abs(ks)]
    G = float(np.sum(lam * np.abs(ks) * r_k))
    g0 = float(np.sum(lam * r_k))
    D = 2 * g0 * g0
    b = (2 * G * G / D) ** (1 / 3) * n ** (1 / 3) if D > 0 else 1.0
    return float(min(max(b, 1.0), bmax))


def stationary_bootstrap(r: np.ndarray, b: float, rng: np.random.Generator) -> np.ndarray:
    """Politis-Romano (1994): blocks start at a uniform index, lengths geometric with mean b,
    wrapping round the end of the series; as many returns as the original."""
    n = len(r)
    idx = np.empty(n, dtype=np.int64)
    t = 0
    while t < n:
        s = int(rng.integers(n))
        ln = int(rng.geometric(1 / b))
        k = min(ln, n - t)
        idx[t : t + k] = (s + np.arange(k)) % n
        t += k
    return r[idx]


# --- simulation (part A) ---


def sim_trend(
    g: dict[str, float], drift: np.ndarray, rng: np.random.Generator
) -> tuple[np.ndarray, int]:
    """GJR-GARCH-t returns (rulec-speed-2's fitted volatility recursion, driven by the
    innovation e_t, not by the drift) plus a given drift path."""
    n = len(drift)
    nu = g["nu"]
    z = rng.standard_t(nu, n) / math.sqrt(nu / (nu - 2))
    om, al, ga, be = g["omega"], g["alpha"], g["gamma"], g["beta"]
    e_all = np.empty(n)
    v = g["h0"]
    for t in range(n):
        e = math.sqrt(v) * z[t]
        e_all[t] = e
        v = om + (al + (ga if e < 0 else 0.0)) * e * e + be * v
    r = drift + e_all
    clipped = int((r < CLIP).sum())
    return np.maximum(r, CLIP), clipped


def drift_ar(p: dict[str, float], n: int, rng: np.random.Generator) -> np.ndarray:
    from scipy.signal import lfilter

    phi, q = p["phi"], p["q"]
    eta = rng.standard_normal(n) * math.sqrt(q)
    x0 = rng.standard_normal() * math.sqrt(q / (1 - phi * phi))
    x, _ = lfilter([1.0], [1.0, -phi], eta, zi=[phi * x0])
    return p["m"] + np.asarray(x)


def drift_ms(p: dict[str, float], n: int, rng: np.random.Generator) -> np.ndarray:
    u = rng.random(n)
    s = np.empty(n, dtype=bool)  # True = up state
    cur = bool(rng.random() < p["pi_up"])
    pu, pd = p["p_up"], p["p_dn"]
    for t in range(n):
        s[t] = cur
        cur = (u[t] < pu) if cur else (u[t] >= pd)
    return np.where(s, p["mu_up"], p["mu_dn"])


# --- jobs ---


_DATA: dict[str, Any] = {}


def _init(fits: dict[str, Any], markets: list[Any]) -> None:
    _DATA["fits"], _DATA["markets"] = fits, markets


def job(j: tuple[int, int, int]) -> dict[str, Any] | None:
    mi, ai, di = j
    name, _grp, days, px = _DATA["markets"][mi]
    f = _DATA["fits"][name]
    arm = ARMS[ai]
    rng = np.random.default_rng(np.random.SeedSequence([SEED, ai, mi, di]))
    n = len(days) - 1
    nclip = 0
    if arm in ("ar-drift", "ms-drift"):
        if arm == "ar-drift":
            d = drift_ar(ar_daily(f["ar"]), n, rng)
        else:
            d = drift_ms(ms_daily(f["ms"]), n, rng)
        r, nclip = sim_trend(f["gjr"], d, rng)
    else:
        real = px[1:] / px[:-1] - 1
        b = SB_FIXED if arm == "sb-252" else f["pw"]
        r = stationary_bootstrap(real, b, rng)
    sim_px = np.concatenate([[1.0], np.cumprod(1 + r)])
    res = r2.books_cx(days, sim_px)
    if res is None:
        return None
    F = {b_: res["C"][b_] - res["X"][b_] for b_ in ("slow-d", "fc-ewma10", "rs-42")}
    return {
        "F fc": F["fc-ewma10"],
        "F slow": F["slow-d"],
        "G": F["fc-ewma10"] - F["slow-d"],
        "G rs": F["rs-42"] - F["slow-d"],
        "X fc": res["X"]["fc-ewma10"],
        "X slow": res["X"]["slow-d"],
        "years": res["years"],
        "clip": nclip,
    }


def summarise(
    markets: list[Any], outs: dict[tuple[int, int, int], Any], draws: int, real: dict[str, Any]
) -> dict[str, Any]:
    """rulec-speed-2's part-A summary per arm (its `summarise_a` reads job keys (market, model
    index 0 or 1, draw); called once per arm with this arm's outputs under both indices, and its
    first block kept), plus the pooled X Sharpe of the slow and fast books against the real ones
    (trend-strength check)."""
    res: dict[str, Any] = {}
    names = [m[0] for m in markets]
    for ai, arm in enumerate(ARMS):
        sub = {
            (mi, gi, di): outs[(mi, ai, di)]
            for mi in range(len(markets))
            for gi in (0, 1)
            for di in range(draws)
        }
        got = r2.summarise_a(markets, sub, draws, real)["gjr"]
        xs = {}
        for key, rk in (("X slow", "X slow"), ("X fc", "X fc")):
            mat = np.full((draws, len(markets)), np.nan)
            for mi in range(len(markets)):
                for di in range(draws):
                    o = outs[(mi, ai, di)]
                    if o is not None:
                        mat[di, mi] = o[key]
            xs[key] = {
                "model": r2.st(list(np.nanmean(mat, axis=1))),
                "real": float(np.mean([real[nm][rk] for nm in names])),
            }
        got["x sharpe"] = xs
        res[arm] = got
    return res


# --- report ---


def fmt(res: dict[str, Any]) -> str:
    L = [
        f"# {IDEA}: tables",
        "",
        f"Generated {res['generated']} by `research/lib/trenddgp1.py` ({res['draws']} draws a "
        "market and arm). Card: `research/cards/trend-dgp-1.md`. G = (C - X Sharpe of "
        "`fc-ewma10`) - (C - X Sharpe of `slow-d`). Mean (SE of the mean).",
        "",
        "## Pooled and per group (mean of per-market G; model: distribution over draws)",
        "",
        "| Arm | group | N | real G | model mean G (SE) | model 5% / 95% | real percentile "
        "| real cross-market SD | model cross-market SD | real SD percentile |",
        "|---|---|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    for arm in ARMS:
        for grp, p in res["A"][arm]["pooled"].items():
            m = p["model"]
            L.append(
                f"| {arm} | {grp} | {p['n']} | {p['real']:+.3f} | {m['mean']:+.3f} "
                f"({m['se']:.3f}) | {m['p5']:+.3f} / {m['p95']:+.3f} | {p['real pct']:.0f} "
                f"| {p['real cross-SD']:.3f} | {p['model cross-SD']:.3f} "
                f"| {p['real cross-SD pct']:.0f} |"
            )
    L += [
        "",
        "## Trend-strength check: pooled rule-X Sharpe of the books, model against real",
        "",
        "| Arm | real X slow-d | model X slow-d (5% / 95%) | real X fc-ewma10 "
        "| model X fc-ewma10 (5% / 95%) |",
        "|---|---:|---|---:|---|",
    ]
    for arm in ARMS:
        x = res["A"][arm]["x sharpe"]
        s, f = x["X slow"], x["X fc"]
        L.append(
            f"| {arm} | {s['real']:+.3f} | {s['model']['mean']:+.3f} ({s['model']['p5']:+.3f} / "
            f"{s['model']['p95']:+.3f}) | {f['real']:+.3f} | {f['model']['mean']:+.3f} "
            f"({f['model']['p5']:+.3f} / {f['model']['p95']:+.3f}) |"
        )
    L.append("")
    for arm in ARMS:
        a = res["A"][arm]
        L += [
            f"## {arm}: per market (real G above its own 95th percentile: {a['above95']} of 26; "
            f"below the 5th: {a['below5']})",
            "",
            "| Market | group | scored years | kept | model G (SE) | SD | 5% / 95% | real G "
            "| real pct | model F fc / F slow | model X Sharpe fc / slow | floored returns |",
            "|---|---|---:|---:|---:|---:|---|---:|---:|---|---|---:|",
        ]
        for name, p in a["markets"].items():
            g = p["G"]
            L.append(
                f"| {name} | {p['group']} | {p['years']:.1f} | {p['kept']} | {g['mean']:+.3f} "
                f"({g['se']:.3f}) | {g['sd']:.3f} | {g['p5']:+.3f} / {g['p95']:+.3f} "
                f"| {p['real G']:+.3f} | {p['real pct']:.0f} | {p['F fc']['mean']:+.3f} / "
                f"{p['F slow']['mean']:+.3f} | {p['X fc']['mean']:+.3f} / "
                f"{p['X slow']['mean']:+.3f} | {p['clip']} |"
            )
        L.append("")
    return "\n".join(L)


def tries_rows(res: dict[str, Any]) -> list[str]:
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    rows = []
    desc = {
        "ar-drift": "AR(1) latent drift on rulec-speed-2's GJR-GARCH-t, fitted per market",
        "ms-drift": "two-state switching drift on rulec-speed-2's GJR-GARCH-t, fitted per market",
        "sb-252": "stationary block bootstrap of each market's real returns, mean block 252",
        "sb-pw": "stationary block bootstrap, Politis-White mean block on squared returns",
    }
    for arm in ARMS:
        p = res["A"][arm]["pooled"]
        parts = [
            f"{g}: real {p[g]['real']:+.3f} model {p[g]['model']['mean']:+.3f} "
            f"(5-95 {p[g]['model']['p5']:+.3f} to {p[g]['model']['p95']:+.3f}, real pct "
            f"{p[g]['real pct']:.0f})"
            for g in ("all", *GROUPS)
        ]
        txt = (
            f"methods study ({desc[arm]}, #347's 26 markets, own dates, {res['draws']} draws a "
            "market; mean per-market G = (C-X fc-ewma10) - (C-X slow-d), T 0.66): "
            + "; ".join(parts)
            + f"; markets above own 95th pct {res['A'][arm]['above95']} of 26"
        )
        rows.append(f"| {now} | {IDEA} | {txt} | note | train | - | - | - | - | - | - |")
    return rows


# --- main ---


def do_fit(daily: bool = False) -> dict[str, Any]:
    out = {}
    for name, grp, _days, px in r2.load26():
        r = px[1:] / px[:-1] - 1
        g = r2.fit_gjr(r)
        h = gjr_h_real(r, g)
        rm, hm = to_periods(r, h)
        ar = fit_ar(rm, hm, PER)
        ms = fit_ms(rm, hm, PER)
        pw = pw_block(r * r)
        pw_r = pw_block(r)
        out[name] = {"group": grp, "n": len(r), "gjr": g, "ar": ar, "ms": ms, "pw": pw,
                     "pw_r": pw_r}  # fmt: skip
        if daily:  # shown only (not simulated): the same fits on daily returns
            out[name]["ar_daily_fit"] = fit_ar(r, h)
            out[name]["ms_daily_fit"] = fit_ms(r, h)
        print(
            name,
            json.dumps(
                {k: round(v, 6) for k, v in {**ar, **{f"ms_{a}": b for a, b in ms.items()}}.items()}
            ),  # fmt: skip
            f"pw {pw:.1f} pw_r {pw_r:.1f}",
            flush=True,
        )
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("fit", "time", "run"))
    ap.add_argument("--draws", type=int, default=100)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--log", action="store_true")
    ap.add_argument("--daily", action="store_true", help="fit: also the daily fits (shown only)")
    a = ap.parse_args()
    fits_p = RESEARCH / "results" / f"{IDEA}-fits.json"
    if a.what == "fit":
        fits_p.write_text(json.dumps(do_fit(a.daily), indent=1))
        return
    markets = r2.load26()
    fits = json.loads(fits_p.read_text())
    if a.what == "time":
        _init(fits, markets)
        for j in ((0, 0, 0), (4, 1, 0), (4, 2, 0), (13, 3, 0)):
            t0 = time.time()
            job(j)
            print(f"{markets[j[0]][0]} {ARMS[j[1]]}: {time.time() - t0:.1f} s", flush=True)
        return
    t0 = time.time()
    jobs = [
        (mi, ai, di)
        for ai in range(len(ARMS))
        for mi in range(len(markets))
        for di in range(a.draws)
    ]
    with ProcessPoolExecutor(
        max_workers=a.workers, initializer=_init, initargs=(fits, markets)
    ) as ex:
        outs = dict(zip(jobs, ex.map(job, jobs, chunksize=2), strict=True))
    print(f"done {time.time() - t0:.0f} s", flush=True)
    res = {
        "generated": datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
        "draws": a.draws,
        "A": summarise(markets, outs, a.draws, r2.real_g()),
    }
    (RESEARCH / "results" / f"{IDEA}.json").write_text(json.dumps(res, indent=1))
    (RESEARCH / "results" / f"{IDEA}.md").write_text(fmt(res))
    if a.log:
        with (RESEARCH / "tries.md").open("a") as f:
            f.write("\n".join(tries_rows(res)) + "\n")
    print(fmt(res))


if __name__ == "__main__":
    main()
