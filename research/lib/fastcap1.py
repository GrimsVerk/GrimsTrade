"""fastcap-1: a fast, daily risk forecast as a loss cap on the `tsmom12` sleeve, against slow
own-vol at the same mean exposure. Card: research/cards/fastcap-1.md.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/fastcap1.py

The core (forecasts, plans, the overlay, crash windows, measures) is pure numpy on day arrays
and tested offline (`tests/test_fastcap1.py`); `main` loads the six's `tsmom12` sleeve as
risk-menu-3 / conformal-1 built it and Ken French's daily US market, appends the card's rows to
`tries.md` (first run only) and writes `research/results/fastcap-1.md` (+ `.json`). Nothing
after 2025-10-31 is read. A share decided on day D applies from day D + lag's return.
"""

from __future__ import annotations

import bisect
import csv
import json
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

IDEA = "fastcap-1"
LAST = date(2025, 10, 31)
TARGET = 0.70  # mean share the fast books' expanding k aims at (own_vol_70's)
WARM = 365  # sigmas before a fast book's k is solved
BAND = 0.05  # no-trade band of the daily books
COST = 0.0005  # per reset, on traded notional at the sleeve's gross (riskmenu_run.mix)
FLIP_COST = 0.0002  # US paper sleeve, a side
LAG = 2  # deciding: information through D, fill on D + 1, first full day D + 2
OV_WARMUP = 24  # frozen own_vol_70's monthly sigmas of warm-up
DRAWS, BLOCK, SEED = 2_000, 20.0, 0
REBOUND = 91
US_DROP, US_SPAN = 0.15, 92
F6 = (
    ("1998", date(1998, 7, 17), date(1998, 8, 31)),
    ("2008-autumn", date(2008, 9, 19), date(2008, 11, 20)),
    ("2011", date(2011, 7, 7), date(2011, 8, 8)),
    ("2018-02", date(2018, 1, 26), date(2018, 2, 8)),
    ("2020", date(2020, 2, 19), date(2020, 3, 23)),
)
SHOWN = (("2018-Q4", date(2018, 9, 20), date(2018, 12, 24)),)
SLOW = (
    ("2008 crisis", date(2007, 10, 9), date(2009, 3, 9)),
    ("2022 rates", date(2022, 1, 3), date(2022, 10, 12)),
)
ETFS = ("SPY", "QQQ", "TLT", "GLD")
COINS = ("BTC", "ETH")

Window = tuple[str, date, date]


def cal_days(a: date, b: date) -> list[date]:
    return [a + timedelta(days=i) for i in range((b - a).days + 1)]


# --- forecasts (annualised sigma per day; nan before the forecast exists) ---


def ewma_sigma(x: np.ndarray, start: int, hl: float, ann: float = 365.0) -> np.ndarray:
    """sigma_t = sqrt(ann x v_t), v_t = lam v_{t-1} + (1 - lam) x_t^2, lam = 0.5^(1/hl), v
    started at the mean of the first 30 squares from `start` (sigma nan before start + 29)."""
    lam = 0.5 ** (1 / hl)
    out = np.full(len(x), np.nan)
    if start + 30 > len(x):
        return out
    v = float(np.mean(x[start : start + 30] ** 2))
    out[start + 29] = math.sqrt(ann * v)
    for t in range(start + 30, len(x)):
        v = lam * v + (1 - lam) * x[t] ** 2
        out[t] = math.sqrt(ann * v)
    return out


def gkyz(o: np.ndarray, h: np.ndarray, lo: np.ndarray, c: np.ndarray) -> np.ndarray:
    """Garman-Klass with the overnight gap (Yang-Zhang's extension), one value per bar from the
    second: ln(O/C_prev)^2 + 0.5 ln(H/L)^2 - (2 ln 2 - 1) ln(C/O)^2. Never negative for a valid
    bar (|ln C/O| <= ln H/L); clipped at 0 for an invalid one."""
    gap = np.log(o[1:] / c[:-1]) ** 2
    hl = np.log(h[1:] / lo[1:]) ** 2
    co = np.log(c[1:] / o[1:]) ** 2
    g = gap + 0.5 * hl - (2 * math.log(2) - 1) * co
    out: np.ndarray = np.maximum(g, 0.0)
    return out


def ewma_series(g: np.ndarray, hl: float) -> np.ndarray:
    """EWMA of g (no warm-up), started at g's first 30 values' mean, value from index 29."""
    lam = 0.5 ** (1 / hl)
    out = np.full(len(g), np.nan)
    if len(g) < 30:
        return out
    v = float(np.mean(g[:30]))
    out[29] = v
    for t in range(30, len(g)):
        v = lam * v + (1 - lam) * g[t]
        out[t] = v
    return out


def asof(days: Sequence[date], vals: np.ndarray, grid: Sequence[date]) -> np.ndarray:
    """vals (on `days`) carried forward to each grid day (last day <= grid day); nan before."""
    out = np.full(len(grid), np.nan)
    j = -1
    n = len(days)
    for i, d in enumerate(grid):
        while j + 1 < n and days[j + 1] <= d:
            j += 1
        if j >= 0:
            out[i] = vals[j]
    return out


def ewma_corr(r: np.ndarray, hl: float) -> np.ndarray:
    """EWMA covariance -> correlation of the columns of r (T x N, 0 where no return), per day:
    T x N x N; rho 0 where a variance is 0."""
    lam = 0.5 ** (1 / hl)
    t_n, n = r.shape
    cov = np.zeros((n, n))
    out = np.zeros((t_n, n, n))
    for t in range(t_n):
        cov = lam * cov + (1 - lam) * np.outer(r[t], r[t])
        sd = np.sqrt(np.diag(cov))
        den = np.outer(sd, sd)
        rho = np.divide(cov, den, out=np.zeros_like(cov), where=den > 0)
        np.fill_diagonal(rho, 1.0)
        out[t] = rho
    return out


def range_sigma(s: np.ndarray, rho: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Sleeve sigma = sqrt(w' S w), S_ij = rho_ij s_i s_j (s: T x N annualised asset sigmas,
    nan -> asset not yet priced, counts only if its weight is 0)."""
    out = np.full(len(s), np.nan)
    for t in range(len(s)):
        wt = w[t]
        st = s[t]
        if np.any((wt != 0) & ~np.isfinite(st)):
            continue
        st = np.where(np.isfinite(st), st, 0.0)
        ws = wt * st
        out[t] = math.sqrt(max(float(ws @ rho[t] @ ws), 0.0))
    return out


# --- plans: target share by apply-day index (nan: no reset that day) ---


def solve_k(sig: np.ndarray, target: float) -> float:
    """k with mean(min(1, k / sigma)) = target (bisection, as riskmenu3_run.solve_k)."""
    lo, hi = 0.0, 10.0
    for _ in range(60):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if np.minimum(1.0, k / sig).mean() < target else (lo, k)
    return (lo + hi) / 2


def expanding_k(days: Sequence[date], sigma: np.ndarray, every: Sequence[bool]) -> np.ndarray:
    """k per day: re-solved on each 1st from every finite sigma before that day (target 0.70);
    nan until WARM sigmas exist. `every` marks the days whose sigma counts (all for daily
    books)."""
    k = np.full(len(days), np.nan)
    seen: list[float] = []
    cur = math.nan
    for i, d in enumerate(days):
        if d.day == 1 and len(seen) >= WARM:
            cur = solve_k(np.array(seen), TARGET)
        k[i] = cur
        if every[i] and math.isfinite(sigma[i]) and sigma[i] > 0:
            seen.append(float(sigma[i]))
    return k


def plan(
    sigma: np.ndarray,
    k: np.ndarray | float,
    decide: np.ndarray,
    lag: int,
    warm: float | None = TARGET,
) -> np.ndarray:
    """Target min(1, k / sigma(D)) for each decision day D (decide[D] True), applied at
    D + lag; `warm` where k is nan (None: no reset); no reset where sigma is nan or 0."""
    n = len(sigma)
    kk = np.broadcast_to(np.asarray(k, dtype=float), (n,))
    out = np.full(n, np.nan)
    for i in np.flatnonzero(decide):
        j = i + lag
        if j >= n:
            continue
        s = sigma[i]
        if not (math.isfinite(s) and s > 0):
            continue
        if not math.isfinite(kk[i]):
            if warm is not None:
                out[j] = warm
            continue
        out[j] = min(1.0, kk[i] / s)
    return out


@dataclass
class Book:
    ex: np.ndarray
    share: np.ndarray
    traded: np.ndarray
    cost: np.ndarray


def overlay(
    ex: np.ndarray, gross: np.ndarray, target: np.ndarray, band: float = 0.0, cost: float = COST
) -> Book:
    """Sleeve share v, bills the rest; where target is finite and |target - v| > band, v
    becomes the target, paying `cost` x |change| x the sleeve's gross; drift in between."""
    n = len(ex)
    bex, sh, tr, cs = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    exl, gl, tl = ex.tolist(), gross.tolist(), target.tolist()
    v = 0.0
    for i in range(n):
        c = 0.0
        a = tl[i]
        if a == a and abs(a - v) > band:  # not nan
            t = abs(a - v) * gl[i]
            c = cost * t
            tr[i], cs[i] = t, c
            v = a
        x = exl[i]
        sh[i] = v
        bex[i] = v * x - c
        n1 = v * (1 + x)
        v = n1 / (n1 + 1 - v)
    return Book(bex, sh, tr, cs)


def match_k(
    build: Callable[[float], Book], win: slice, share: float, hi: float = 5.0
) -> tuple[float, Book]:
    """k so the book's mean daily share over `win` equals `share` (bisection)."""
    lo = 0.0
    for _ in range(40):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if build(k).share[win].mean() < share else (lo, k)
    k = (lo + hi) / 2
    return k, build(k)


def frozen_ownvol(days: Sequence[date], sig52: np.ndarray) -> np.ndarray:
    """risk-menu-3's `vt_expanding` (own_vol_70's research form): on each 1st, k from all
    monthly sigmas known by then (sigma of the day before), share min(1, k / sigma), 0.70 for
    the first 24 sigmas; applied from the 1st's return."""
    out = np.full(len(days), np.nan)
    seen: list[float] = []
    for i, d in enumerate(days):
        if d.day != 1 or i == 0:
            continue
        sg = sig52[i - 1]
        if math.isfinite(sg) and sg > 0:
            seen.append(float(sg))
        if len(seen) < OV_WARMUP or not math.isfinite(sg):
            out[i] = TARGET
        elif sg == 0:
            continue
        else:
            out[i] = min(1.0, solve_k(np.array(seen), TARGET) / sg)
    return out


# --- crash windows ---


def fast_falls(
    days: Sequence[date], level: np.ndarray, drop: float = US_DROP, span: int = US_SPAN
) -> list[Window]:
    """Card rule: day t whose level is >= `drop` below the max of the preceding `span` calendar
    days opens or extends an episode [peak of that max, t]; overlapping episodes merge (earliest
    peak, lowest trough)."""
    iv: list[tuple[int, int]] = []
    lo = 0
    for t in range(len(days)):
        while (days[t] - days[lo]).days > span:
            lo += 1
        if lo >= t:
            continue
        p = lo + int(np.argmax(level[lo:t]))
        if level[t] <= (1 - drop) * level[p]:
            if iv and p <= iv[-1][1]:
                iv[-1] = (iv[-1][0], t)
            else:
                iv.append((p, t))
    out: list[Window] = []
    for a, b in iv:
        tr = a + int(np.argmin(level[a : b + 1]))
        out.append((f"{days[a]:%Y-%m}", days[a], days[tr]))
    return out


# --- measures ---


def sharpe(r: np.ndarray) -> float:
    sd = r.std(ddof=1)
    return float(r.mean() / sd * math.sqrt(365)) if sd > 0 else math.nan


def mdd(r: np.ndarray) -> float:
    eq = np.cumprod(1 + r)
    return float((1 - eq / np.maximum.accumulate(eq)).max())


def stationary_idx(n: int, mean_block: float, rng: np.random.Generator) -> np.ndarray:
    restart = rng.random(n) < 1 / mean_block
    restart[0] = True
    pos = np.arange(n)
    last = np.maximum.accumulate(np.where(restart, pos, 0))
    starts = rng.integers(n, size=n)
    out: np.ndarray = (starts[last] + pos - last) % n
    return out


def sharpe_diff(a: np.ndarray, b: np.ndarray, draws: int = DRAWS) -> dict[str, float]:
    rng = np.random.default_rng(SEED)
    diffs = np.empty(draws)
    for k in range(draws):
        i = stationary_idx(len(a), BLOCK, rng)
        diffs[k] = sharpe(a[i]) - sharpe(b[i])
    return {"d": sharpe(a) - sharpe(b), "se": float(diffs.std(ddof=1)),
            "p": float((diffs <= 0).mean())}  # fmt: skip


@dataclass
class Frame:
    """One data set on a calendar-day grid."""

    name: str
    days: list[date]
    ex: np.ndarray  # sleeve daily excess
    rf: np.ndarray
    gross: np.ndarray
    sig52: np.ndarray
    fast: dict[str, np.ndarray] = field(default_factory=dict)  # forecast name -> sigma

    def idx(self, d: date) -> int:
        return (d - self.days[0]).days

    def sl(self, a: date, b: date) -> slice:
        return slice(max(self.idx(a), 0), self.idx(b) + 1)


def crash_stats(fr: Frame, b: Book, wins: Sequence[Window]) -> dict[str, dict[str, float | str]]:
    """Per window: log growth (excess + bills), log growth to trough + REBOUND, share on the
    peak day, first day the share is below half of it (to trough + REBOUND), and the part of
    the window's sleeve log loss taken before that day."""
    out: dict[str, dict[str, float | str]] = {}
    tot = np.log1p(b.ex + fr.rf)
    sl_tot = np.log1p(fr.ex + fr.rf)
    for name, a, z in wins:
        w = fr.sl(a, z)
        wr = fr.sl(a, z + timedelta(days=REBOUND))
        p0 = b.share[w.start]
        cut = next(
            (i for i in range(w.start, wr.stop) if b.share[i] < 0.5 * p0), None
        ) if p0 > 0 else None  # fmt: skip
        loss = float(sl_tot[w].sum())
        before = float(sl_tot[w.start : min(cut, w.stop)].sum()) if cut is not None else loss
        out[name] = {
            "log": float(tot[w].sum()),
            "log_rebound": float(tot[wr].sum()),
            "peak_share": float(p0),
            "half_day": str(fr.days[cut]) if cut is not None else "-",
            "part_before": before / loss if loss < 0 else math.nan,
        }
    return out


def measures(
    fr: Frame, b: Book, win: tuple[date, date], deciding: Sequence[Window],
    shown: Sequence[Window], calm: np.ndarray,
) -> dict[str, object]:  # fmt: skip
    s = fr.sl(*win)
    e = b.ex[s]
    tot = e + fr.rf[s]
    yrs = len(e) / 365.25
    cs = crash_stats(fr, b, list(deciding) + list(shown))
    dec = [cs[n] for n, _, _ in deciding]
    return {
        "share": float(b.share[s].mean()),
        "sharpe": sharpe(e),
        "mdd": mdd(tot),
        "cagr": float(np.prod(1 + tot) ** (1 / yrs) - 1),
        "total": float(np.prod(1 + tot) - 1),
        "turnover": float(b.traded[s].sum() / yrs),
        "cost": float(b.cost[s].sum() / yrs),
        "resets": float((b.traded[s] > 0).sum() / yrs),
        "crash_loss": -sum(float(c["log"]) for c in dec),
        "crash_rebound": sum(float(c["log_rebound"]) for c in dec),
        "calm_mean": float(b.ex[calm].mean() * 365) if calm.any() else math.nan,
        "windows": cs,
    }


def calm_mask(fr: Frame, win: tuple[date, date], wins: Sequence[Window]) -> np.ndarray:
    m = np.zeros(len(fr.days), dtype=bool)
    m[fr.sl(*win)] = True
    for _, a, z in wins:
        m[fr.sl(a, z + timedelta(days=REBOUND))] = False
    for _, a, z in SLOW:
        m[fr.sl(a, z)] = False
    return m


def verdict(v: dict[str, object], t: dict[str, object], d: dict[str, float]) -> dict[str, bool]:
    """Card kill rule: True = the condition kills."""
    lv, lt = float(v["crash_loss"]), float(t["crash_loss"])  # type: ignore[arg-type]
    rv, rt = float(v["crash_rebound"]), float(t["crash_rebound"])  # type: ignore[arg-type]
    return {
        "K1": lt <= 0 or lv > 0.75 * lt,
        "K2": rv < rt,
        "K3": d["d"] / d["se"] < -1,
    }


# --- data ---


def fridays(days: Sequence[date]) -> np.ndarray:
    return np.array([d.weekday() == 4 for d in days])


def sig52_series(ex: dict[date, float], start: date, days: Sequence[date]) -> np.ndarray:
    """own-vol's sigma52 (lstrend2_run.Sleeve.sigma) per day, cached by the last Sunday."""
    cache: dict[date, float] = {}
    out = np.full(len(days), np.nan)
    for i, d in enumerate(days):
        last_sun = d - timedelta(days=(d.weekday() + 1) % 7)
        if last_sun not in cache:
            mon0 = last_sun - timedelta(days=52 * 7 - 1)
            if mon0 < start:
                cache[last_sun] = math.nan
            else:
                wk = np.zeros(52)
                for dd in cal_days(mon0, last_sun):
                    wk[(dd - mon0).days // 7] += ex.get(dd, 0.0)
                cache[last_sun] = float(wk.std(ddof=1) * math.sqrt(52))
        out[i] = cache[last_sun]
    return out


def read_ohlc(path: Path) -> tuple[list[date], np.ndarray]:
    days, rows = [], []
    with path.open() as fh:
        for r in csv.DictReader(fh):
            d = date.fromisoformat(r["date"])
            if d > LAST:
                break
            v = [float(r[k]) for k in ("open", "high", "low", "close")]
            if min(v) <= 0 or v[1] < v[2]:
                continue
            days.append(d)
            rows.append(v)
    return days, np.array(rows)


def six() -> tuple[Frame, dict[str, float]]:
    import harness  # the held bar copy (P0, reproduction only)
    import lstrend2_run as l2

    s1, rf, _drag, run = l2.tsmom12_sleeve()
    first = date(1994, 2, 1)
    days = cal_days(first, LAST)
    ex = np.array([s1.ex.get(d, 0.0) for d in days])
    rfa = np.array([rf.get(d, 0.0) for d in days])
    gross = np.array([s1.gross(d) for d in days])
    fr = Frame("six", days, ex, rfa, gross, sig52_series(s1.ex, s1.start, days))
    i0 = fr.idx(s1.start)
    for hl in (5, 10, 21):
        fr.fast[f"ewma{hl}"] = ewma_sigma(ex, i0, hl)
    # range10: per-asset GKYZ, EWMA half-life 10 own days; EWMA(60) correlations
    names = ETFS + COINS
    s = np.full((len(days), len(names)), np.nan)
    r = np.zeros((len(days), len(names)))
    for j, a in enumerate(names):
        p = harness.bar_path(a, "adj" if a in ETFS else "bars")
        ad, ohlc = read_ohlc(p)
        g = gkyz(ohlc[:, 0], ohlc[:, 1], ohlc[:, 2], ohlc[:, 3])
        ann = 252.0 if a in ETFS else 365.0
        s[:, j] = asof(ad[1:], np.sqrt(ann * ewma_series(g, 10)), days)
        lr = np.log(ohlc[1:, 3] / ohlc[:-1, 3])
        for d, x in zip(ad[1:], lr, strict=True):
            if first <= d <= LAST:
                r[fr.idx(d), j] = x
    rho = ewma_corr(r, 60)
    dec_days = [x.time.date() for x in run.decisions]
    w = np.zeros((len(days), len(names)))
    for x, d in zip(run.decisions, dec_days, strict=True):
        if first <= d <= LAST:
            w[fr.idx(d)] = [x.weights.get(a, 0.0) for a in names]
    fr.fast["range10"] = range_sigma(s, rho, w)
    return fr, {"first_invested": float(i0)}


def us_sleeve(
    days: Sequence[date], ret: Sequence[float], rf: Sequence[float]
) -> tuple[dict[date, float], dict[date, float], Callable[[date], float]]:
    """conformal-1's paper `tsmom12` on one index: Friday close vs 365 days before, from the
    next session, 2 bps a side."""
    idx = np.cumprod(1 + np.array(ret))
    pos_from: list[tuple[date, float]] = []
    f = days[0] + timedelta(days=365)
    f += timedelta(days=(4 - f.weekday()) % 7)
    while f <= days[-1]:
        i = bisect.bisect_right(days, f) - 1
        j = bisect.bisect_right(days, f - timedelta(days=365)) - 1
        if j >= 0:
            pos_from.append((days[i] + timedelta(days=1), 1.0 if idx[i] > idx[j] else 0.0))
        f += timedelta(days=7)
    starts = [p[0] for p in pos_from]

    def gross(d: date) -> float:
        k = bisect.bisect_right(starts, d) - 1
        return pos_from[k][1] if k >= 0 else 0.0

    ex: dict[date, float] = {}
    rfd: dict[date, float] = {}
    prev = 0.0
    for d, r, b in zip(days, ret, rf, strict=True):
        p = gross(d)
        ex[d] = p * (r - b) - FLIP_COST * abs(p - prev)
        rfd[d] = b
        prev = p
    return ex, rfd, gross


def us() -> tuple[Frame, np.ndarray]:
    import trend_1926 as t
    from macro import cache_root
    from snaps import latest_dated

    snap = latest_dated(cache_root() / "french")
    fac = t.parse_factors(t._lines(snap / "F-F_Research_Data_Factors_daily_CSV.zip"), LAST)
    tdays = sorted(fac)
    ret = [fac[d][0] for d in tdays]
    ex_d, rf_d, gross_f = us_sleeve(tdays, ret, [fac[d][1] for d in tdays])
    start = next(d for d in tdays if gross_f(d) > 0)
    days = cal_days(tdays[0], LAST)
    ex = np.array([ex_d.get(d, 0.0) for d in days])
    fr = Frame(
        f"us ({snap.name})", days, ex, np.array([rf_d.get(d, 0.0) for d in days]),
        np.array([gross_f(d) for d in days]), sig52_series(ex_d, start, days),
    )  # fmt: skip
    i0 = fr.idx(start)
    for hl in (5, 10, 21):
        fr.fast[f"ewma{hl}"] = ewma_sigma(ex, i0, hl)
    level = asof(tdays, np.cumprod(1 + np.array(ret)), days)
    return fr, level


# --- run ---

# name: (forecast, lag, band, cost, weekly, selectable)
BOOKS = {
    "fc-ewma10": ("ewma10", LAG, BAND, COST, False, True),
    "fc-range10": ("range10", LAG, BAND, COST, False, True),
    "fc-ewma10-w": ("ewma10", LAG, 0.0, COST, True, False),
    "fc-ewma10-lag1": ("ewma10", 1, BAND, COST, False, False),
    "fc-ewma10-noband": ("ewma10", LAG, 0.0, COST, False, False),
    "fc-ewma10-c15": ("ewma10", LAG, BAND, 0.0015, False, False),
    "fc-ewma5": ("ewma5", LAG, BAND, COST, False, False),
    "fc-ewma21": ("ewma21", LAG, BAND, COST, False, False),
}


@dataclass
class Result:
    books: dict[str, dict[str, dict[str, object]]] = field(default_factory=dict)
    diffs: dict[str, dict[str, dict[str, float]]] = field(default_factory=dict)
    kills: dict[str, dict[str, dict[str, bool]]] = field(default_factory=dict)
    k: dict[str, float] = field(default_factory=dict)
    wins: dict[str, tuple[str, str]] = field(default_factory=dict)
    crash: dict[str, list[tuple[str, str, str]]] = field(default_factory=dict)


def run_frame(
    fr: Frame, key: str, win: tuple[date, date], deciding: Sequence[Window],
    shown: Sequence[Window], res: Result,
) -> None:  # fmt: skip
    days = fr.days
    every = np.ones(len(days), dtype=bool)
    fri = fridays(days)
    s = fr.sl(*win)
    res.wins[key] = (str(win[0]), str(win[1]))
    res.crash[key] = [(n, str(a), str(z)) for n, a, z in deciding]
    books: dict[str, Book] = {}
    kcache: dict[str, np.ndarray] = {}
    for name, (fc, lag, band, cost, weekly, _sel) in BOOKS.items():
        if fc not in fr.fast:
            continue
        sig = fr.fast[fc]
        dec = fri if weekly else every
        if fc not in kcache:
            kcache[fc] = expanding_k(days, sig, every)
        k = kcache[fc]
        books[name] = overlay(fr.ex, fr.gross, plan(sig, k, dec, lag), band, cost)
        sh = float(books[name].share[s].mean())

        def build(kk: float, dec: np.ndarray = dec, lag: int = lag, band: float = band,
                  cost: float = cost) -> Book:  # fmt: skip
            return overlay(fr.ex, fr.gross, plan(fr.sig52, kk, dec, lag, None), band, cost)

        kt, books[f"slow@{name}"] = match_k(build, s, sh)
        res.k[f"{key} slow@{name}"] = kt
        books[f"fixed@{name}"] = overlay(fr.ex, fr.gross, np.where(fri, sh, np.nan), 0.0, COST)
    books["own_vol_70"] = overlay(fr.ex, fr.gross, frozen_ownvol(days, fr.sig52), 0.0, COST)
    calm = calm_mask(fr, win, list(deciding) + list(shown))
    res.books[key] = {n: measures(fr, b, win, deciding, shown, calm) for n, b in books.items()}
    e = {n: b.ex[s] for n, b in books.items()}
    pairs = [(n, f"slow@{n}") for n in BOOKS if n in books]
    pairs += [(n, f"fixed@{n}") for n in ("fc-ewma10", "fc-range10") if n in books]
    pairs += [("fc-ewma10", "own_vol_70"), ("slow@fc-ewma10", "own_vol_70")]
    res.diffs[key] = {f"{a} - {b}": sharpe_diff(e[a], e[b]) for a, b in pairs}
    bk, df = res.books[key], res.diffs[key]
    res.kills[key] = {
        n: verdict(bk[n], bk[f"slow@{n}"], df[f"{n} - slow@{n}"]) for n in BOOKS if n in books
    }


def tries_rows(res: Result) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    for key, books in res.books.items():
        a, b = res.wins[key]
        for name, m in books.items():
            if key == "six S" and name in BOOKS and BOOKS[name][5]:
                kind = "variant"
            elif key == "six S" and name not in BOOKS:
                kind = "baseline"
            else:
                kind = "robustness"
            rows.append(
                f"| {now} | {IDEA} | {name}@{key.replace(' ', '-')} | {kind} | train | {a} | {b} "
                f"| {m['sharpe']:.2f} | {m['total']:+.1%} | {m['mdd']:.1%} | "
                f"{m['turnover']:.2f} |\n"
            )
    return rows


def fmt_report(res: Result) -> str:
    out = [
        "# fastcap-1: a fast daily risk forecast as a loss cap on `tsmom12` (tables)",
        "",
        "Card: `cards/fastcap-1.md`. Written by `lib/fastcap1.py`. Books: the `tsmom12` sleeve x "
        "share + bills. `slow@X` = sigma52 own-vol on X's schedule, band, lag and cost, k matched "
        "in-sample to X's mean share; `fixed@X` = X's mean share, reset each Friday. Crash loss = "
        "minus the summed log growth (excess + bills) over the deciding fast-crash windows; crash "
        "+ rebound = summed log growth from each peak to trough + 91 days. Calm = annualised mean "
        "excess on calm days. Turnover = traded notional a year at resets; resets a year. d = "
        "paired stationary bootstrap (block 20 days, 2,000 draws), SE = sd of draws.",
        "",
    ]
    for key, books in res.books.items():
        a, b = res.wins[key]
        out += [f"## {key}: {a}..{b}", "",
                "Deciding fast-crash windows: " + "; ".join(
                    f"{n} {x}..{y}" for n, x, y in res.crash[key]), "",
                "| Book | Share | Sharpe | Growth/yr | MDD | Crash loss | Crash + rebound | "
                "Calm excess/yr | Turnover/yr | Resets/yr | Cost/yr |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
        for n, m in books.items():
            out.append(
                f"| {n} | {m['share']:.3f} | {m['sharpe']:.3f} | {m['cagr']:.1%} | "
                f"{m['mdd']:.1%} | {m['crash_loss']:+.3f} | {m['crash_rebound']:+.3f} | "
                f"{m['calm_mean']:+.2%} | {m['turnover']:.2f} | {m['resets']:.1f} | "
                f"{m['cost']:.2%} |"
            )
        wn = list(next(iter(books.values()))["windows"])  # type: ignore[call-overload]
        out += ["", "Per window: log growth in the window / to trough + 91 (share on peak day; "
                "first day below half of it; part of the sleeve's window loss before that day):",
                "", "| Book | " + " | ".join(wn) + " |", "|---|" + "---|" * len(wn)]  # fmt: skip
        for n, m in books.items():
            if n.startswith("fixed@"):
                continue
            cells = []
            for w in wn:
                c = m["windows"][w]  # type: ignore[index]
                pb = c["part_before"]
                cells.append(
                    f"{c['log']:+.3f} / {c['log_rebound']:+.3f} ({c['peak_share']:.2f}; "
                    f"{c['half_day']}; {pb:.0%})" if pb == pb else
                    f"{c['log']:+.3f} / {c['log_rebound']:+.3f} ({c['peak_share']:.2f}; "
                    f"{c['half_day']}; -)"
                )  # fmt: skip
            out.append(f"| {n} | " + " | ".join(cells) + " |")
        out += ["", "| Sharpe difference | d | SE | d/SE | p |", "|---|---:|---:|---:|---:|"]
        for pair, dd in res.diffs[key].items():
            out.append(f"| {pair} | {dd['d']:+.3f} | {dd['se']:.3f} | "
                       f"{dd['d'] / dd['se']:+.2f} | {dd['p']:.3f} |")  # fmt: skip
        out += ["", "| Kill rule (True kills) | K1 crash loss | K2 crash + rebound | K3 Sharpe |",
                "|---|---|---|---|"]  # fmt: skip
        for n, kk in res.kills[key].items():
            out.append(f"| {n} | {kk['K1']} | {kk['K2']} | {kk['K3']} |")
        ks = {k.split(" ", 2)[-1]: v for k, v in res.k.items() if k.startswith(key + " ")}
        out += ["", "Matched sigma52 k: " + ", ".join(f"{k} {v:.4f}" for k, v in ks.items()), ""]
    return "\n".join(out) + "\n"


def main() -> None:
    import harness

    res = Result()
    fr6, _ = six()
    run_frame(fr6, "six S", (date(1997, 2, 1), LAST), F6, SHOWN, res)
    fru, level = us()
    allw = fast_falls(fru.days, level)
    for key, win in (("us US-A", (date(1930, 7, 1), date(1993, 12, 31))),
                     ("us US-B", (date(1994, 1, 1), LAST))):  # fmt: skip
        ws = [w for w in allw if w[1] >= win[0] and w[2] + timedelta(days=REBOUND) <= win[1]]
        run_frame(fru, key, win, ws, (), res)
    res_dir = harness.RESEARCH / "results"
    (res_dir / "fastcap-1.md").write_text(fmt_report(res))
    dump = {"books": res.books, "diffs": res.diffs, "kills": res.kills, "k": res.k,
            "wins": res.wins, "crash": res.crash,
            "us_falls_all": [(n, str(a), str(z)) for n, a, z in allw]}  # fmt: skip
    (res_dir / "fastcap-1.json").write_text(json.dumps(dump, indent=1) + "\n")
    if f"| {IDEA} | fc-ewma10@six-S |" not in harness.TRIES.read_text():
        with harness.TRIES.open("a") as fh:
            fh.writelines(tries_rows(res))
        print("logged tries rows")
    print(fmt_report(res))


if __name__ == "__main__":
    main()
