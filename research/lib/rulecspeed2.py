"""rulec-speed-2: (A) do data models where returns depend on volatility (GJR-GARCH-t with a
leverage effect; the same plus a drift tied to the volatility level and to volatility shocks),
fitted to #347's 26 markets, reproduce the real rule-C-minus-rule-X gaps of the fast own-vol book?
(B) is rule X's monthly re-solved expanding k itself a handicap under the null: rule X against
variants (longer warm-up, three more years of history, rolling window, yearly re-solve) and an
oracle constant k, on rulec-speed-1's synthetic null cells. Card: research/cards/rulec-speed-2.md.

    uv run python -I research/lib/rulecspeed2.py fit            # parameters (card table)
    uv run python -I research/lib/rulecspeed2.py check          # reproduce #347's numbers
    uv run python -I research/lib/rulecspeed2.py time           # timing, no Sharpe printed
    uv run python -I research/lib/rulecspeed2.py run [--draws N] [--workers 4] [--log]

Rule C (`fastcap_stocks1.build_books`) and rule X (`kfair1.expanding_k_x` + `kfair1.x_share`,
`rs-42` from the two X shares) are #347's code, imported unchanged; synthetic null series are
rulec-speed-1's (`rulecspeed1.synthetic`). Needs the 26 markets' cached data (bonds and FX from the
macro cache, ETFs from the held P0 copy through the harness); no download.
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
from collections.abc import Sequence  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from datetime import UTC, date, datetime, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import fastcap_stocks1 as fs  # noqa: E402
import kfair1 as kf  # noqa: E402
import reshare1 as rs  # noqa: E402
import rulecspeed1 as r1  # noqa: E402

IDEA = "rulec-speed-2"
T = 0.66
SEED = 20261208
MATERIAL = 0.013  # rulec-speed-1's line (half of kfair-1's largest same-rule gap)
RESEARCH = Path(__file__).resolve().parents[1]
GROUPS = ("usb3", "fx8", "egb3", "com12")
DGPS_A = ("gjr", "gjr-edge")
DGPS_B = r1.DGPS  # iid, garch, garch-slow; null edge only
LENGTHS = r1.LENGTHS
EXTRA_YEARS = 3  # X-hist3: this many more years of the book's own sigmas before the window
WARM3 = 1096  # X-warm3: calendar days of own sigma before the first k (kfair1's warm_days)
ROLL = 1096  # X-roll3: k solved on the last 3 years' sigmas only
KSTAR_YEARS = 300  # oracle k: solve_k on one long null path of the DGP
VARIANTS = ("C", "X", "X-warm3", "X-hist3", "X-roll3", "X-year", "K*")
PAIR = ("fc-ewma10", "slow-d")
CLIP = -0.9  # simulated daily returns floored here (counted)


# --- data ---


def load26() -> list[tuple[str, str, list[date], np.ndarray]]:
    """#347's 26 tested markets as fastcap_nonstock1.load_sets builds them (groups usb3, fx8,
    egb3, com12), without the shown-only baskets."""
    import fastcap_nonstock1 as fn
    import pooled2 as p2

    out = [fn._spec_raw(s, "usb3") for s in p2.load_bonds()]
    out += [fn._spec_raw(s, "fx8") for s in p2.load_fx_daily()]
    for grp, syms in (("egb3", fn.EGB3), ("com12", fn.COM12)):
        out += [(r[0], grp, r[2], r[3]) for r in (fs.load_etf(s) for s in syms)]
    return out


def real_g() -> dict[str, dict[str, float]]:
    """#347's published per-market C and X Sharpe (results JSON): F and G per market."""
    res = json.loads((RESEARCH / "results" / "fastcap-nonstock-1.json").read_text())
    out = {}
    for m in res["markets"]:
        if m["set"] not in GROUPS:
            continue
        f = {b: m["mC"][b]["sharpe"] - m["mX"][b]["sharpe"] for b in ("fc-ewma10", "slow-d")}
        out[m["name"]] = {
            "group": m["set"],
            "F fc-ewma10": f["fc-ewma10"],
            "F slow-d": f["slow-d"],
            "G": f["fc-ewma10"] - f["slow-d"],
            "C fc": m["mC"]["fc-ewma10"]["sharpe"],
            "X fc": m["mX"]["fc-ewma10"]["sharpe"],
            "C slow": m["mC"]["slow-d"]["sharpe"],
            "X slow": m["mX"]["slow-d"]["sharpe"],
        }
    return out


# --- GJR-GARCH-t fit (part A) ---


def _gjr_h(
    e: np.ndarray, omega: float, alpha: float, gamma: float, beta: float, h0: float
) -> np.ndarray:
    from scipy.signal import lfilter

    a = alpha + gamma * (e < 0)
    u = np.empty(len(e))
    u[0] = h0
    u[1:] = omega + a[:-1] * e[:-1] ** 2
    h: np.ndarray = lfilter([1.0], [1.0, -beta], u)
    return h


def _t_ll(e: np.ndarray, h: np.ndarray, nu: float) -> float:
    from scipy.special import gammaln

    c = gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * math.log(math.pi * (nu - 2))
    return float(np.sum(c - 0.5 * np.log(h) - (nu + 1) / 2 * np.log1p(e * e / ((nu - 2) * h))))


def fit_gjr(r: np.ndarray) -> dict[str, float]:
    """MLE of r_t = mu + e_t, h_t = omega + (alpha + gamma 1[e_{t-1} < 0]) e_{t-1}^2 + beta h_{t-1},
    e_t = sqrt(h_t) z_t, z standardised Student t (nu df); h_0 = sample variance. Fitted in
    percent units, reported in return units."""
    from scipy.optimize import minimize

    x = 100.0 * r
    v0 = float(x.var())

    def nll(p: np.ndarray) -> float:
        mu, lw, al, ga, be, nu = p
        if al + ga < 0 or al + ga / 2 + be >= 0.9995:
            return 1e12
        e = x - mu
        h = _gjr_h(e, math.exp(lw), al, ga, be, v0)
        if not np.all(np.isfinite(h)) or h.min() <= 0:
            return 1e12
        return -_t_ll(e, h, nu)

    best = None
    for be0, al0, ga0 in ((0.90, 0.05, 0.03), (0.95, 0.03, 0.01), (0.80, 0.10, 0.0)):
        lw0 = math.log(v0 * (1 - al0 - ga0 / 2 - be0))
        p0 = np.array([float(x.mean()), lw0, al0, ga0, be0, 6.0])
        bnds = [(-5, 5), (-20, 5), (0.0, 0.5), (-0.5, 0.5), (0.0, 0.9995), (2.1, 100.0)]
        got = minimize(nll, p0, method="L-BFGS-B", bounds=bnds)
        if best is None or got.fun < best.fun:
            best = got
    assert best is not None
    mu, lw, al, ga, be, nu = (float(v) for v in best.x)
    pers = al + ga / 2 + be
    return {
        "mu": mu / 100,
        "omega": math.exp(lw) / 1e4,
        "alpha": al,
        "gamma": ga,
        "beta": be,
        "nu": nu,
        "persistence": pers,
        "h0": v0 / 1e4,
        "ll": -float(best.fun),
        "lr_vol": math.sqrt(math.exp(lw) / 1e4 / (1 - pers) * 252) if pers < 1 else math.nan,
    }


def edge_x(h: np.ndarray, hbar: float) -> np.ndarray:
    """Regressors of the drift: x1 = h / hbar - 1 (volatility level), x2 = log(h_t / mean of
    h over the previous 252 sessions) (volatility shock; expanding mean before 252, 0 at t=0)."""
    c = np.concatenate([[0.0], np.cumsum(h)])
    n = len(h)
    t = np.arange(n)
    lo = np.maximum(t - 252, 0)
    cnt = t - lo
    with np.errstate(divide="ignore", invalid="ignore"):
        m = np.where(cnt > 0, (c[t] - c[lo]) / np.maximum(cnt, 1), h)
    return np.column_stack([h / hbar - 1, np.log(h / m)])


def fit_edge(r: np.ndarray, g: dict[str, float]) -> dict[str, float]:
    """Second stage: WLS (weights 1/h) of r_t on 1, x1, x2 with h from the fitted GJR."""
    e = r - g["mu"]
    h = _gjr_h(e, g["omega"], g["alpha"], g["gamma"], g["beta"], g["h0"])
    hbar = float(h.mean())
    X = np.column_stack([np.ones(len(r)), edge_x(h, hbar)])
    w = 1 / np.sqrt(h)
    Xw, yw = X * w[:, None], r * w
    beta, *_ = np.linalg.lstsq(Xw, yw, rcond=None)
    res = yw - Xw @ beta
    s2 = float(res @ res) / (len(r) - 3)
    cov = s2 * np.linalg.inv(Xw.T @ Xw)
    t = beta / np.sqrt(np.diag(cov))
    return {
        "a": float(beta[0]),
        "b1": float(beta[1]),
        "b2": float(beta[2]),
        "hbar": hbar,
        "t_a": float(t[0]),
        "t_b1": float(t[1]),
        "t_b2": float(t[2]),
    }


def sim_gjr(
    p: dict[str, float], n: int, rng: np.random.Generator, edge: dict[str, float] | None
) -> tuple[np.ndarray, int]:
    """n simulated daily returns from the fitted model; drift mu (gjr) or a + b1 x1 + b2 x2
    (gjr-edge). Returns (r, number of returns floored at CLIP)."""
    nu = p["nu"]
    z = rng.standard_t(nu, n) / math.sqrt(nu / (nu - 2))
    om, al, ga, be = p["omega"], p["alpha"], p["gamma"], p["beta"]
    r = np.empty(n)
    v = p["h0"]
    win = np.zeros(252)
    tot, cnt = 0.0, 0
    if edge is not None:
        a, b1, b2, hbar = edge["a"], edge["b1"], edge["b2"], edge["hbar"]
    for t in range(n):
        e = math.sqrt(v) * z[t]
        if edge is None:
            mu = p["mu"]
        else:
            m = tot / cnt if cnt else v
            mu = a + b1 * (v / hbar - 1) + b2 * math.log(v / m)
            j = t % 252
            if cnt == 252:
                tot -= win[j]
            else:
                cnt += 1
            win[j] = v
            tot += v
        r[t] = mu + e
        v = om + (al + (ga if e < 0 else 0.0)) * e * e + be * v
    clipped = int((r < CLIP).sum())
    return np.maximum(r, CLIP), clipped


# --- books ---


def _ov(fr: fc.Frame) -> Any:
    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    return ov


def books_cx(days: Sequence[date], px: np.ndarray) -> dict[str, Any] | None:
    """#347's three books under rule C and rule X on one series (fastcap_nonstock1.run_market's
    books, without crash measures); None if no 5-year scored window."""
    got = fs.market_frame("m", list(days), px)
    if got is None:
        return None
    fr, _level, start = got
    win = fs.scored_window(start, fr.days[-1])
    if win is None:
        return None
    bc, _k = fs.build_books(fr, win)
    o = kf.ords_of(fr.days)
    wk = np.array([d.weekday() < 5 for d in fr.days])
    sf, ss = fr.fast["ewma10"], fr.sig52
    ov = _ov(fr)
    shs = kf.x_share(kf.expanding_k_x(o, ss, T), ss, T)
    shf = kf.x_share(kf.expanding_k_x(o, sf, T), sf, T)
    bx = {
        "slow-d": ov(shs),
        "fc-ewma10": ov(shf),
        "rs-42": ov(rs.reshare_targets(shf, shs, wk, fs.N).target),
    }
    sl = fr.sl(*win)
    out: dict[str, Any] = {"years": (win[1] - win[0]).days / 365.25}
    for tag, bk in (("C", bc), ("X", bx)):
        out[tag] = {n: fc.sharpe(bk[n].ex[sl]) for n in ("slow-d", "fc-ewma10", "rs-42")}
    out["Xshare"] = {n: float(bx[n].share[sl].mean()) for n in PAIR}
    return out


def k_x_var(
    ords: np.ndarray,
    sigma: np.ndarray,
    target: float,
    warm_days: int = kf.WARM_DAYS,
    roll_days: int | None = None,
    yearly: bool = False,
) -> np.ndarray:
    """kfair1.expanding_k_x with two options: `roll_days` solves on the finite sigmas of the last
    `roll_days` calendar days only (rolling window); `yearly` keeps the first solve (first month
    start after the warm-up) and then re-solves only at the first step of each January. With
    neither option it equals kfair1.expanding_k_x."""
    ok = np.isfinite(sigma) & (sigma > 0)
    oi = np.flatnonzero(ok)
    k = np.full(len(ords), np.nan)
    if len(oi) == 0:
        return k
    vals = sigma[oi]
    vo = ords[oi]
    f0 = int(ords[oi[0]])
    cur = math.nan
    ms = kf.month_start(ords)
    jan = np.array([date.fromordinal(int(x)).month == 1 for x in ords])
    for i in range(len(ords)):
        if not ms[i] or int(ords[i]) - f0 < warm_days:
            k[i] = cur
            continue
        hi = int(np.searchsorted(oi, i))  # finite sigmas at steps < i
        if hi == 0 or (yearly and math.isfinite(cur) and not jan[i]):
            k[i] = cur
            continue
        lo = 0 if roll_days is None else int(np.searchsorted(vo, int(ords[i]) - roll_days))
        if hi > lo:
            cur = fc.solve_k(vals[lo:hi], target)
        k[i] = cur
    return k


def kstar(dgp: str, years: int = KSTAR_YEARS, seed: int = SEED) -> dict[str, float]:
    """Oracle constant k per book: solve_k (target T) on every finite sigma of one long null
    path of the DGP (what rule X's expanding k tends to with unlimited history)."""
    rng = np.random.default_rng(np.random.SeedSequence([seed, 999, DGPS_B.index(dgp)]))
    days, px = r1.synthetic(dgp, years, 0.0, rng)
    got = fs.market_frame("k", days, px)
    assert got is not None
    fr = got[0]
    out = {}
    for name, s in (("fc-ewma10", fr.fast["ewma10"]), ("slow-d", fr.sig52)):
        v = s[np.isfinite(s) & (s > 0)]
        out[name] = fc.solve_k(v, T)
    return out


def books_b(
    days: list[date], px: np.ndarray, cut: int, ks: dict[str, float]
) -> dict[str, Any] | None:
    """Part B on one null series: the base series is days[cut:]; X-hist3 uses the whole series.
    Sharpe of `fc-ewma10` and `slow-d` on the base scored window under every variant."""
    got = fs.market_frame("b", days[cut:], px[cut:] / px[cut])
    if got is None:
        return None
    fr, _lv, start = got
    win = fs.scored_window(start, fr.days[-1])
    if win is None:
        return None
    sl = fr.sl(*win)
    bc, _k = fs.build_books(fr, win)
    o = kf.ords_of(fr.days)
    ov = _ov(fr)
    sig = {"fc-ewma10": fr.fast["ewma10"], "slow-d": fr.sig52}
    gl = fs.market_frame("l", days, px)
    assert gl is not None
    frl = gl[0]
    sll = frl.sl(*win)
    ol = kf.ords_of(frl.days)
    sigl = {"fc-ewma10": frl.fast["ewma10"], "slow-d": frl.sig52}
    ovl = _ov(frl)
    out: dict[str, Any] = {"years": (win[1] - win[0]).days / 365.25}
    for b in PAIR:
        s = sig[b]
        ks_ = {
            "X": kf.expanding_k_x(o, s, T),
            "X-warm3": kf.expanding_k_x(o, s, T, warm_days=WARM3),
            "X-roll3": k_x_var(o, s, T, roll_days=ROLL),
            "X-year": k_x_var(o, s, T, yearly=True),
            "K*": np.full(len(o), ks[b]),
        }
        bk = {v: ov(kf.x_share(k, s, T)) for v, k in ks_.items()}
        bk["C"] = bc[b]
        S = {v: fc.sharpe(x.ex[sl]) for v, x in bk.items()}
        sh = {v: float(x.share[sl].mean()) for v, x in bk.items()}
        bl = ovl(kf.x_share(kf.expanding_k_x(ol, sigl[b], T), sigl[b], T))
        S["X-hist3"] = fc.sharpe(bl.ex[sll])
        sh["X-hist3"] = float(bl.share[sll].mean())
        out[b] = {"S": S, "share": sh}
    out["sleeve_same"] = float(np.max(np.abs(fr.ex[sl] - frl.ex[sll])))
    return out


# --- jobs ---


_DATA: dict[str, Any] = {}


def _init(
    fits: dict[str, Any],
    markets: list[tuple[str, str, list[date], np.ndarray]],
    ks: dict[str, dict[str, float]],
) -> None:
    _DATA["fits"], _DATA["markets"], _DATA["ks"] = fits, markets, ks


def job_a(j: tuple[int, int, int]) -> dict[str, Any] | None:
    mi, gi, di = j
    name, _grp, days, _px = _DATA["markets"][mi]
    f = _DATA["fits"][name]
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 1, mi, gi, di]))
    r, nclip = sim_gjr(
        f["gjr"], len(days) - 1, rng, f["edge"] if DGPS_A[gi] == "gjr-edge" else None
    )
    px = np.concatenate([[1.0], np.cumprod(1 + r)])
    res = books_cx(days, px)
    if res is None:
        return None
    F = {b: res["C"][b] - res["X"][b] for b in ("slow-d", "fc-ewma10", "rs-42")}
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


def job_b(j: tuple[int, int, int, int]) -> dict[str, Any] | None:
    ci, ti, ln, di = j
    dgp = DGPS_B[ti]
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 2, ci, di]))
    days, px = r1.synthetic(dgp, ln + EXTRA_YEARS, 0.0, rng)
    start = r1.END - timedelta(days=round((ln + 2.1) * 365.25))
    cut = next(i for i, d in enumerate(days) if d >= start)
    return books_b(days, px, cut, _DATA["ks"][dgp])


def jobs_a(draws: int, n_markets: int) -> list[tuple[int, int, int]]:
    return [
        (mi, gi, di) for mi in range(n_markets) for gi in range(len(DGPS_A)) for di in range(draws)
    ]


def jobs_b(draws: int) -> list[tuple[int, int, int, int]]:
    out = []
    ci = 0
    for ti in range(len(DGPS_B)):
        for ln in LENGTHS:
            out += [(ci, ti, ln, di) for di in range(draws)]
            ci += 1
    return out


# --- summaries ---


def st(v: Sequence[float]) -> dict[str, float]:
    a = np.array([x for x in v if math.isfinite(x)])
    n = len(a)
    sd = float(a.std(ddof=1)) if n > 1 else math.nan
    return {
        "n": n,
        "mean": float(a.mean()),
        "sd": sd,
        "se": sd / math.sqrt(n),
        "p5": float(np.percentile(a, 5)),
        "p95": float(np.percentile(a, 95)),
    }


def pct(x: float, v: Sequence[float]) -> float:
    a = np.asarray(v)
    return float((a < x).mean() * 100)


def material(s: dict[str, float]) -> bool:
    return s["mean"] > MATERIAL and s["mean"] > 2 * s["se"]


def summarise_a(
    markets: list[tuple[str, str, list[date], np.ndarray]],
    outs: dict[tuple[int, int, int], dict[str, Any] | None],
    draws: int,
    real: dict[str, dict[str, float]],
) -> dict[str, Any]:
    res: dict[str, Any] = {}
    for gi, dgp in enumerate(DGPS_A):
        per: dict[str, Any] = {}
        mat = np.full((draws, len(markets)), np.nan)
        for mi, (name, grp, *_r) in enumerate(markets):
            rows = [outs[(mi, gi, di)] for di in range(draws)]
            ok = [x for x in rows if x is not None]
            for di, x in enumerate(rows):
                if x is not None:
                    mat[di, mi] = x["G"]
            g = [x["G"] for x in ok]
            per[name] = {
                "group": grp,
                "kept": len(ok),
                "G": st(g),
                "F fc": st([x["F fc"] for x in ok]),
                "F slow": st([x["F slow"] for x in ok]),
                "G rs": st([x["G rs"] for x in ok]),
                "X fc": st([x["X fc"] for x in ok]),
                "X slow": st([x["X slow"] for x in ok]),
                "years": float(np.mean([x["years"] for x in ok])),
                "clip": int(sum(x["clip"] for x in ok)),
                "real G": real[name]["G"],
                "real pct": pct(real[name]["G"], g),
            }
        pooled = {}
        names = [m[0] for m in markets]
        for grp in ("all", *GROUPS):
            cols = [i for i, m in enumerate(markets) if grp == "all" or m[1] == grp]
            draws_mean = np.nanmean(mat[:, cols], axis=1)
            rv = float(np.mean([real[names[i]]["G"] for i in cols]))
            sdx = np.nanstd(mat[:, cols], axis=1, ddof=1)
            rsd = float(np.std([real[names[i]]["G"] for i in cols], ddof=1))
            pooled[grp] = {
                "n": len(cols),
                "model": st(list(draws_mean)),
                "real": rv,
                "real pct": pct(rv, list(draws_mean)),
                "model cross-SD": float(np.mean(sdx)),
                "real cross-SD": rsd,
                "real cross-SD pct": pct(rsd, list(sdx)),
            }
        above = sum(1 for p in per.values() if p["real pct"] >= 95)
        below = sum(1 for p in per.values() if p["real pct"] < 5)
        res[dgp] = {"markets": per, "pooled": pooled, "above95": above, "below5": below}
    return res


def summarise_b(
    outs: list[tuple[tuple[int, int, int, int], dict[str, Any] | None]], draws: int
) -> dict[str, Any]:
    by: dict[tuple[int, int], list[dict[str, Any]]] = {}
    drop: dict[tuple[int, int], int] = {}
    for (_ci, ti, ln, _di), o in outs:
        if o is None:
            drop[(ti, ln)] = drop.get((ti, ln), 0) + 1
        else:
            by.setdefault((ti, ln), []).append(o)
    res: dict[str, Any] = {}
    for ti, dgp in enumerate(DGPS_B):
        for ln in LENGTHS:
            rows = by.get((ti, ln), [])
            c: dict[str, Any] = {
                "kept": len(rows),
                "draws": draws,
                "dropped": drop.get((ti, ln), 0),
                "years": float(np.mean([x["years"] for x in rows])),
                "sleeve_same": float(max(x["sleeve_same"] for x in rows)),
            }
            for b in PAIR:
                c[b] = {
                    "S": {v: st([x[b]["S"][v] for x in rows]) for v in VARIANTS},
                    "share": {
                        v: float(np.mean([x[b]["share"][v] for x in rows])) for v in VARIANTS
                    },
                    "v - X": {
                        v: st([x[b]["S"][v] - x[b]["S"]["X"] for x in rows]) for v in VARIANTS
                    },
                }

            # pair (fast minus slow) of each variant's own gap to X and to C, and the split
            def pair(f: Any, rows: list[dict[str, Any]] = rows) -> dict[str, float]:
                return st([f(x["fc-ewma10"]["S"]) - f(x["slow-d"]["S"]) for x in rows])

            c["pair"] = {
                **{f"{v} - X": pair(lambda S, v=v: S[v] - S["X"]) for v in VARIANTS if v != "X"},
                **{f"C - {v}": pair(lambda S, v=v: S["C"] - S[v]) for v in VARIANTS if v != "C"},
            }
            res[f"{dgp}|{ln}"] = c
    return res


# --- report ---


def _c(s: dict[str, float], bold: bool = True) -> str:
    t = f"{s['mean']:+.3f} ({s['se']:.3f})"
    return f"**{t}**" if bold and material(s) else t


def fmt(res: dict[str, Any]) -> str:  # noqa: C901
    L = [
        f"# {IDEA}: tables",
        "",
        f"Generated {res['generated']} by `research/lib/rulecspeed2.py` (part A {res['draws_a']} "
        f"draws a market and model, part B {res['draws_b']} draws a cell). Card: "
        "`research/cards/rulec-speed-2.md`. G = (C - X Sharpe of `fc-ewma10`) - (C - X Sharpe of "
        "`slow-d`). Mean (SE of the mean); bold = mean above 0.013 and above 2 SE.",
        "",
    ]
    A = res["A"]
    L += [
        "## Part A: pooled and per group (mean of per-market G; model: distribution over draws)",
        "",
        "| Model | group | N | real G | model mean G (SE) | model 5% / 95% | real percentile "
        "| real cross-market SD | model cross-market SD | real SD percentile |",
        "|---|---|---:|---:|---:|---|---:|---:|---:|---:|",
    ]
    for dgp in DGPS_A:
        for grp, p in A[dgp]["pooled"].items():
            m = p["model"]
            L.append(
                f"| {dgp} | {grp} | {p['n']} | {p['real']:+.3f} | {_c(m, False)} "
                f"| {m['p5']:+.3f} / {m['p95']:+.3f} | {p['real pct']:.0f} "
                f"| {p['real cross-SD']:.3f} | {p['model cross-SD']:.3f} "
                f"| {p['real cross-SD pct']:.0f} |"
            )
    L.append("")
    for dgp in DGPS_A:
        L += [
            f"## Part A, {dgp}: per market (real G above its own 95th percentile: "
            f"{A[dgp]['above95']} of 26; below the 5th: {A[dgp]['below5']})",
            "",
            "| Market | group | scored years | kept | model G (SE) | SD | 5% / 95% | real G "
            "| real pct | model F fc / F slow | model X Sharpe fc / slow | floored returns |",
            "|---|---|---:|---:|---:|---:|---|---:|---:|---|---|---:|",
        ]
        for name, p in A[dgp]["markets"].items():
            g = p["G"]
            L.append(
                f"| {name} | {p['group']} | {p['years']:.1f} | {p['kept']} | {_c(g, False)} "
                f"| {g['sd']:.3f} | {g['p5']:+.3f} / {g['p95']:+.3f} | {p['real G']:+.3f} "
                f"| {p['real pct']:.0f} | {p['F fc']['mean']:+.3f} / "
                f"{p['F slow']['mean']:+.3f} | {p['X fc']['mean']:+.3f} / "
                f"{p['X slow']['mean']:+.3f} | {p['clip']} |"
            )
        L.append("")
    B = res["B"]
    L += [
        "## Part B: null cells, Sharpe level of each book under each k rule",
        "",
        "K* = oracle constant k (solve_k on a 300-year null path of the DGP). Mean (SE).",
        "",
        "| DGP | years | book | " + " | ".join(VARIANTS) + " | X share |",
        "|---|---:|---|" + "---:|" * len(VARIANTS) + "---:|",
    ]
    for key, c in B.items():
        dgp, ln = key.split("|")
        for b in PAIR:
            L.append(
                f"| {dgp} | {ln} ({c['years']:.1f}) | {b} | "
                + " | ".join(_c(c[b]["S"][v], False) for v in VARIANTS)
                + f" | {c[b]['share']['X']:.3f} |"
            )
    L += [
        "",
        "## Part B: paired differences (fast book own, and pair fast minus slow)",
        "",
        "Own: S_v - S_X of `fc-ewma10`. Pair: (S_v - S_X) fast minus slow. Split of the "
        "pair C-X gap: C - K* (rule C flatters) + K* - X (rule X handicaps).",
        "",
        "| DGP | years | own warm3 - X | own hist3 - X | own roll3 - X | own year - X "
        "| own K* - X | pair warm3 - X | pair hist3 - X | pair roll3 - X | pair year - X "
        "| pair C - X (G) | pair C - K* | pair K* - X |",
        "|---|---:|" + "---:|" * 12,
    ]
    for key, c in B.items():
        dgp, ln = key.split("|")
        o = c["fc-ewma10"]["v - X"]
        p = c["pair"]
        L.append(
            f"| {dgp} | {ln} | {_c(o['X-warm3'])} | {_c(o['X-hist3'])} | {_c(o['X-roll3'])} "
            f"| {_c(o['X-year'])} | {_c(o['K*'])} | {_c(p['X-warm3 - X'])} "
            f"| {_c(p['X-hist3 - X'])} | {_c(p['X-roll3 - X'])} | {_c(p['X-year - X'])} "
            f"| {_c(p['C - X'])} | {_c(p['C - K*'])} | {_c(p['K* - X'])} |"
        )
    L += [
        "",
        "Pair C minus each variant (the rule-C gap left if the variant replaced rule X):",
        "",
        "| DGP | years | C - X | C - X-warm3 | C - X-hist3 | C - X-roll3 | C - X-year | C - K* |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, c in B.items():
        dgp, ln = key.split("|")
        p = c["pair"]
        L.append(
            f"| {dgp} | {ln} | "
            + " | ".join(_c(p[f"C - {v}"]) for v in VARIANTS if v != "C")
            + " |"
        )
    L.append("")
    return "\n".join(L)


def tries_rows(res: dict[str, Any]) -> list[str]:
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    rows = []
    for dgp in DGPS_A:
        p = res["A"][dgp]["pooled"]
        parts = [
            f"{g}: real {p[g]['real']:+.3f} model {p[g]['model']['mean']:+.3f} "
            f"(5-95 {p[g]['model']['p5']:+.3f} to {p[g]['model']['p95']:+.3f}, real pct "
            f"{p[g]['real pct']:.0f})"
            for g in ("all", *GROUPS)
        ]
        txt = (
            f"methods study part A (fitted {dgp} on #347's 26 markets, own dates, "
            f"{res['draws_a']} draws a market; mean per-market G = (C-X fc-ewma10) - (C-X "
            f"slow-d), T 0.66): "
            + "; ".join(parts)
            + f"; markets above own 95th pct {res['A'][dgp]['above95']} of 26"
        )
        rows.append(f"| {now} | {IDEA} | {txt} | note | train | - | - | - | - | - | - |")
    for dgp in DGPS_B:
        parts = []
        for ln in LENGTHS:
            c = res["B"][f"{dgp}|{ln}"]
            p = c["pair"]
            parts.append(
                f"{ln}y: G {p['C - X']['mean']:+.3f} C-K* {p['C - K*']['mean']:+.3f} "
                f"K*-X {p['K* - X']['mean']:+.3f} warm3 {p['X-warm3 - X']['mean']:+.3f} "
                f"hist3 {p['X-hist3 - X']['mean']:+.3f} roll3 "
                f"{p['X-roll3 - X']['mean']:+.3f} year {p['X-year - X']['mean']:+.3f}"
            )
        txt = (
            f"methods study part B (synthetic {dgp}, null edge, {res['draws_b']} draws a cell; "
            "pair fast minus slow of rule-X variants minus rule X, and the split C-K* / K*-X, "
            "T 0.66): " + "; ".join(parts)
        )
        rows.append(f"| {now} | {IDEA} | {txt} | note | train | - | - | - | - | - | - |")
    return rows


# --- main ---


def do_fit() -> dict[str, Any]:
    out = {}
    for name, grp, _days, px in load26():
        r = px[1:] / px[:-1] - 1
        g = fit_gjr(r)
        e = fit_edge(r, g)
        out[name] = {"group": grp, "n": len(r), "gjr": g, "edge": e}
        print(name, json.dumps({k: round(v, 6) for k, v in {**g, **e}.items()}), flush=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("fit", "check", "time", "run"))
    ap.add_argument("--draws", type=int, default=100)
    ap.add_argument("--draws-b", type=int, default=100)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--log", action="store_true")
    a = ap.parse_args()
    fits_p = RESEARCH / "results" / f"{IDEA}-fits.json"
    if a.what == "fit":
        fits = do_fit()
        fits_p.write_text(json.dumps(fits, indent=1))
        return
    markets = load26()
    if a.what == "check":
        real = real_g()
        worst = 0.0
        for name, _g, days, px in markets:
            b = books_cx(days, px)
            assert b is not None
            d = max(
                abs(b["C"]["fc-ewma10"] - real[name]["C fc"]),
                abs(b["X"]["fc-ewma10"] - real[name]["X fc"]),
                abs(b["C"]["slow-d"] - real[name]["C slow"]),
                abs(b["X"]["slow-d"] - real[name]["X slow"]),
            )
            worst = max(worst, d)
            print(f"{name}: max |diff| to #347's JSON {d:.2e}", flush=True)
        print(f"worst {worst:.2e}")
        return
    fits = json.loads(fits_p.read_text())
    if a.what == "time":
        _init(fits, markets, {d: {"fc-ewma10": 0.1, "slow-d": 0.1} for d in DGPS_B})
        for j in ((3, 0, 0), (13, 1, 0)):
            t0 = time.time()
            job_a(j)
            print(f"A {markets[j[0]][0]}: {time.time() - t0:.1f} s", flush=True)
        for jb_ in ((0, 2, 10, 0), (5, 2, 50, 0)):
            t0 = time.time()
            job_b(jb_)
            print(f"B {jb_[2]} y: {time.time() - t0:.1f} s", flush=True)
        return
    t0 = time.time()
    ks = {d: kstar(d) for d in DGPS_B}
    print("K*", ks, f"{time.time() - t0:.0f} s", flush=True)
    ja = jobs_a(a.draws, len(markets))
    jb = jobs_b(a.draws_b)
    with ProcessPoolExecutor(
        max_workers=a.workers, initializer=_init, initargs=(fits, markets, ks)
    ) as ex:
        oa = dict(zip(ja, ex.map(job_a, ja, chunksize=2), strict=True))
        print(f"part A done {time.time() - t0:.0f} s", flush=True)
        ob = list(zip(jb, ex.map(job_b, jb, chunksize=2), strict=True))
        print(f"part B done {time.time() - t0:.0f} s", flush=True)
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    res = {
        "generated": now,
        "draws_a": a.draws,
        "draws_b": a.draws_b,
        "kstar": ks,
        "A": summarise_a(markets, oa, a.draws, real_g()),
        "B": summarise_b(ob, a.draws_b),
    }
    (RESEARCH / "results" / f"{IDEA}.json").write_text(json.dumps(res, indent=1))
    (RESEARCH / "results" / f"{IDEA}.md").write_text(fmt(res))
    if a.log:
        with (RESEARCH / "tries.md").open("a") as f:
            f.write("\n".join(tries_rows(res)) + "\n")
    print(fmt(res))


if __name__ == "__main__":
    main()
