"""conformal-1: size `tsmom12` so an adaptive-conformal bound on next week's loss stays under a
cap, against own-vol at the same average exposure. Card: research/cards/conformal-1.md.

    uv run python -I research/lib/conformal1.py

The core (ACI, the weekly plans, the overlay, the measures) is pure and tested offline
(`tests/test_conformal1.py`); `main` loads the six's `tsmom12` sleeve as risk-menu-3 built it
and Ken French's daily US market, appends the card's rows to `tries.md` (first run only) and
writes `research/results/conformal-1.md` (+ `.json`). Nothing after 2025-10-31 is read.
"""

from __future__ import annotations

import bisect
import json
import math
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

IDEA = "conformal-1"
LAST = date(2025, 10, 31)
CAP = 0.015  # weekly loss of the book, excess of bills (card)
ALPHA, GAMMA = 0.10, 0.005  # main setting (card)
WARM_SCORES = 52  # scores before the bound is used (card)
WARM_SHARE = 0.70  # own-vol's warm-up share
OV_TARGET, OV_WARMUP = 0.70, 24  # frozen own_vol_70 (risk-menu-3)
RESET_COST = 0.0005  # per reset, on traded notional at the sleeve's gross (riskmenu_run.mix)
FLIP_COST = 0.0002  # US paper sleeve, a side
DRAWS, BLOCK, SEED = 2_000, 20.0, 0
FAST = (
    ("1929", date(1929, 9, 16), date(1929, 11, 13)),
    ("1987", date(1987, 8, 25), date(1987, 10, 19)),
    ("1990", date(1990, 7, 16), date(1990, 10, 11)),
    ("1998", date(1998, 7, 17), date(1998, 10, 8)),
    ("2018", date(2018, 9, 20), date(2018, 12, 24)),
    ("2020", date(2020, 2, 19), date(2020, 3, 23)),
)
SLOW = (
    ("2008 crisis", date(2007, 10, 9), date(2009, 3, 9)),
    ("2022 rates", date(2022, 1, 3), date(2022, 10, 12)),
)
SETTINGS = {  # name: (alpha, gamma, lag)
    "aci-main": (ALPHA, GAMMA, 1),
    "aci-g02": (ALPHA, 0.02, 1),
    "aci-a05": (0.05, GAMMA, 1),
    "aci-main-lag2": (ALPHA, GAMMA, 2),
}

Sigma = Callable[[date], float]


def cal_days(a: date, b: date) -> list[date]:
    return [a + timedelta(days=i) for i in range((b - a).days + 1)]


# --- adaptive conformal inference ---


@dataclass
class ACI:
    """Gibbs and Candes (2021): the (1 - a_t) conformal quantile of all past scores, with
    a_{t+1} = a_t + gamma (alpha - err_t). gamma 0 is plain (expanding) split conformal."""

    alpha: float
    gamma: float
    a: float = field(init=False)
    scores: list[float] = field(default_factory=list)
    updates: int = 0
    misses: int = 0

    def __post_init__(self) -> None:
        self.a = self.alpha

    def quantile(self) -> float:
        n = len(self.scores)
        if self.a >= 1:
            return -math.inf
        r = math.ceil((n + 1) * (1 - self.a) - 1e-12)
        if r > n:
            return math.inf
        return self.scores[max(r, 1) - 1]

    def add(self, s: float, q: float | None) -> None:
        """Reveal score s; q is the quantile that was in force for it (None: not in force)."""
        if q is not None:
            err = 1.0 if s > q else 0.0
            self.a += self.gamma * (self.alpha - err)
            self.updates += 1
            self.misses += int(err)
        bisect.insort(self.scores, s)

    def bound(self) -> float:
        """Gibbs and Candes' Prop. 4.1: |miss rate - alpha| <= this, for any sequence."""
        if self.gamma == 0 or self.updates == 0:
            return math.inf
        return (max(self.alpha, 1 - self.alpha) + self.gamma) / (self.gamma * self.updates)


def fridays(a: date, b: date) -> list[date]:
    f = a + timedelta(days=(4 - a.weekday()) % 7)
    out = []
    while f <= b:
        out.append(f)
        f += timedelta(days=7)
    return out


def week_loss(ex: dict[date, float], d: date) -> float:
    """1 - growth of the 7 days after decision day d."""
    g = 1.0
    for i in range(1, 8):
        g *= 1 + ex.get(d + timedelta(days=i), 0.0)
    return 1 - g


@dataclass
class Week:
    day: date
    v: float  # weekly vol forecast (nan: none)
    q: float | None  # quantile in force (None: warm-up or no forecast)
    a: float  # a_t used
    share: float | None
    score: float = math.nan  # filled when revealed
    miss: bool | None = None


def conformal_plan(
    ex: dict[date, float],
    sigma: Sigma,
    days: Sequence[date],
    alpha: float,
    gamma: float,
    cap: float = CAP,
    lag: int = 1,
) -> tuple[dict[date, float | None], list[Week], ACI]:
    """Weekly targets {reset day: share or None (keep)} of the ACI cap rule; decisions on
    `days` (Fridays) use only ex on days <= the decision (a score is revealed 7 days later)."""
    aci = ACI(alpha, gamma)
    weeks: list[Week] = []
    targets: dict[date, float | None] = {}
    for d in days:
        if weeks and weeks[-1].day + timedelta(days=7) <= d:
            w = weeks[-1]
            if math.isfinite(w.v) and w.v > 0 and math.isnan(w.score):
                w.score = week_loss(ex, w.day) / w.v
                if w.q is not None:
                    w.miss = w.score > w.q
                aci.add(w.score, w.q)
        sg = sigma(d)
        v = sg / math.sqrt(52) if math.isfinite(sg) else math.nan
        if not (math.isfinite(v) and v > 0):
            weeks.append(Week(d, math.nan, None, aci.a, None))
            targets[d + timedelta(days=lag)] = None
            continue
        if len(aci.scores) < WARM_SCORES:
            weeks.append(Week(d, v, None, aci.a, WARM_SHARE))
            targets[d + timedelta(days=lag)] = WARM_SHARE
            continue
        q = aci.quantile()
        u = q * v
        share = 0.0 if u == math.inf else (1.0 if u <= 0 else min(1.0, cap / u))
        weeks.append(Week(d, v, q, aci.a, share))
        targets[d + timedelta(days=lag)] = share
    return targets, weeks, aci


def ownvol_weekly_plan(
    sigma: Sigma, days: Sequence[date], k: float, lag: int = 1
) -> dict[date, float | None]:
    out: dict[date, float | None] = {}
    for d in days:
        sg = sigma(d)
        out[d + timedelta(days=lag)] = min(1.0, k / sg) if math.isfinite(sg) and sg > 0 else None
    return out


def solve_k(sig: list[float], target: float) -> float:
    """As riskmenu3_run.solve_k: k with mean(min(1, k / sigma)) = target."""
    s = np.array(sig)
    lo, hi = 0.0, 10.0
    for _ in range(60):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if np.minimum(1.0, k / s).mean() < target else (lo, k)
    return (lo + hi) / 2


def ownvol_frozen_plan(sigma: Sigma, first: date, last: date) -> dict[date, float | None]:
    """risk-menu-3's `vt_expanding` (own_vol_70's research form): on each 1st, k from all monthly
    sigmas known by then, share min(1, k / sigma), 0.70 for the first 24 sigmas."""
    seen: list[float] = []
    out: dict[date, float | None] = {}
    d = date(first.year, first.month, 1)
    if d < first:
        d = date(d.year + d.month // 12, d.month % 12 + 1, 1)
    while d <= last:
        sg = sigma(d - timedelta(days=1))
        if math.isfinite(sg) and sg > 0:
            seen.append(sg)
        if len(seen) < OV_WARMUP or not math.isfinite(sg):
            out[d] = OV_TARGET
        elif sg == 0:
            out[d] = None
        else:
            out[d] = min(1.0, solve_k(seen, OV_TARGET) / sg)
        d = date(d.year + d.month // 12, d.month % 12 + 1, 1)
    return out


# --- the overlay (riskmenu_run.mix with one sleeve and any reset days) ---


@dataclass
class Book:
    ex: dict[date, float] = field(default_factory=dict)
    share: dict[date, float] = field(default_factory=dict)
    traded: dict[date, float] = field(default_factory=dict)
    cost: dict[date, float] = field(default_factory=dict)


def overlay(
    ex: dict[date, float],
    gross: Callable[[date], float],
    targets: dict[date, float | None],
    start: date,
    end: date,
    cost: float = RESET_COST,
) -> Book:
    """Sleeve share v, bills the rest; on a reset day v becomes the target (None keeps the
    drifted share), paying `cost` on |change| x the sleeve's gross; drift in between."""
    out = Book()
    v = 0.0
    for d in cal_days(start, end):
        c = 0.0
        if d in targets:
            a = targets[d]
            a = v if a is None else a
            g = gross(d)
            c = cost * abs(a - v) * g
            out.traded[d] = abs(a - v) * g
            out.cost[d] = c
            v = a
        x = ex.get(d, 0.0)
        out.share[d] = v
        out.ex[d] = v * x - c
        n1, nb = v * (1 + x), 1 - v
        v = n1 / (n1 + nb)
    return out


def match_k(
    ex: dict[date, float],
    gross: Callable[[date], float],
    sigma: Sigma,
    days: Sequence[date],
    start: date,
    win: tuple[date, date],
    share: float,
    lag: int = 1,
) -> tuple[float, Book]:
    """Weekly own-vol with k solved so its mean daily share over `win` equals `share`."""
    sig = {d: sigma(d) for d in days}

    def build(k: float) -> Book:
        return overlay(ex, gross, ownvol_weekly_plan(sig.__getitem__, days, k, lag), start, win[1])

    lo, hi = 0.0, 2.0
    for _ in range(40):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if mean_share(build(k), win) < share else (lo, k)
    k = (lo + hi) / 2
    return k, build(k)


# --- measures ---


def arr(x: dict[date, float], win: tuple[date, date]) -> np.ndarray:
    return np.array([x.get(d, 0.0) for d in cal_days(*win)])


def mean_share(b: Book, win: tuple[date, date]) -> float:
    return float(np.mean([b.share.get(d, 0.0) for d in cal_days(*win)]))


def sharpe(r: np.ndarray) -> float:
    sd = r.std(ddof=1)
    return float(r.mean() / sd * math.sqrt(365)) if sd > 0 else math.nan


def mdd(r: np.ndarray) -> float:
    """As lstrend2_run.mdd (the risk menu's worst loss)."""
    eq = np.cumprod(1 + r)
    return float((1 - eq / np.maximum.accumulate(eq)).max())


def week_losses(ex: dict[date, float], win: tuple[date, date]) -> list[tuple[date, float]]:
    """(Friday, book loss over the 7 days after it) for every Friday week inside win."""
    return [
        (f, week_loss(ex, f))
        for f in fridays(win[0] - timedelta(days=1), win[1] - timedelta(days=7))
    ]


def breaches(ex: dict[date, float], win: tuple[date, date], cap: float = CAP) -> dict[str, float]:
    wl = week_losses(ex, win)
    hit = np.array([x > cap for _, x in wl], dtype=float)
    run13 = int(np.convolve(hit, np.ones(13), "valid").max()) if len(hit) >= 13 else int(hit.sum())
    return {
        "weeks": len(wl),
        "breaches": int(hit.sum()),
        "rate": float(hit.mean()),
        "max13": run13,
        "worst_week": float(max(x for _, x in wl)),
    }


def stationary_idx(n: int, mean_block: float, rng: np.random.Generator) -> np.ndarray:
    """Politis-Romano stationary bootstrap indices (as research/lib/stats.py)."""
    restart = rng.random(n) < 1 / mean_block
    restart[0] = True
    pos = np.arange(n)
    last = np.maximum.accumulate(np.where(restart, pos, 0))
    starts = rng.integers(n, size=n)
    out: np.ndarray = (starts[last] + pos - last) % n
    return out


def sharpe_diff(a: np.ndarray, b: np.ndarray, draws: int = DRAWS) -> dict[str, float]:
    """Paired stationary bootstrap of Sharpe(a) - Sharpe(b): d, SE (sd of draws), one-sided p
    (share of draws with a not ahead)."""
    rng = np.random.default_rng(SEED)
    diffs = np.empty(draws)
    for k in range(draws):
        i = stationary_idx(len(a), BLOCK, rng)
        diffs[k] = sharpe(a[i]) - sharpe(b[i])
    return {
        "d": sharpe(a) - sharpe(b),
        "se": float(diffs.std(ddof=1)),
        "p": float((diffs <= 0).mean()),
    }


def measures(b: Book, rf: dict[date, float], win: tuple[date, date]) -> dict[str, float]:
    e = arr(b.ex, win)
    tot = e + arr(rf, win)
    yrs = len(e) / 365.25
    days = cal_days(*win)
    out = {
        "share": mean_share(b, win),
        "sharpe": sharpe(e),
        "mdd": mdd(tot),
        "cagr": float(np.prod(1 + tot) ** (1 / yrs) - 1),
        "turnover": sum(b.traded.get(d, 0.0) for d in days) / yrs,
        "cost": sum(b.cost.get(d, 0.0) for d in days) / yrs,
        "total": float(np.prod(1 + tot) - 1),
    }
    out.update(breaches(b.ex, win))
    for name, a, z in FAST + SLOW:
        if a >= win[0] and z <= win[1]:
            w = (a, z)
            out[f"ret {name}"] = float(np.prod(1 + arr(b.ex, w) + arr(rf, w)) - 1)
            out[f"br {name}"] = breaches(b.ex, (a, z))["breaches"] if (z - a).days >= 7 else 0
    return out


def calibration(weeks: list[Week], win: tuple[date, date]) -> dict[str, float]:
    """Sleeve-level miss rate of the bound in force, overall and in fast-crash weeks."""
    inw = [
        w
        for w in weeks
        if w.miss is not None and w.day >= win[0] and w.day + timedelta(days=7) <= win[1]
    ]

    def crash(w: Week) -> bool:
        return any(w.day + timedelta(days=1) <= z and w.day + timedelta(days=7) >= a
                   for _, a, z in FAST)  # fmt: skip

    cw = [w for w in inw if crash(w)]
    return {
        "n": len(inw),
        "miss": float(np.mean([w.miss for w in inw])) if inw else math.nan,
        "n_crash": len(cw),
        "miss_crash": float(np.mean([w.miss for w in cw])) if cw else math.nan,
        "cash_weeks": sum(1 for w in inw if w.share == 0.0),
    }


# --- data ---


@dataclass
class Data:
    name: str
    ex: dict[date, float]
    rf: dict[date, float]
    gross: Callable[[date], float]
    sigma: Sigma
    start: date  # first day the sleeve is invested
    first: date  # first day of data
    raw: tuple[object, ...] = ()  # (sleeve, run) of the six, for the reproduction check


def six() -> Data:
    import lstrend2_run as l2

    s1, rf, _drag, run = l2.tsmom12_sleeve()
    first = date(1994, 2, 1)  # risk-menu-2/3's W start
    cache: dict[date, float] = {}

    def sig(d: date) -> float:
        if d not in cache:
            cache[d] = s1.sigma(d)
        return cache[d]

    return Data("six", s1.ex, rf, s1.gross, sig, s1.start, first, (s1, run))


def repro_check(dt: Data) -> float:
    """Max |daily excess| gap between this overlay's own_vol_70 and risk-menu-3's
    `vt_expanding` on the six (must be ~0: the card's reproduction check)."""
    import riskmenu3_run as r3
    import riskmenu_run as rm

    s1, run = dt.raw
    ref, _ = r3.vt_expanding(s1, OV_TARGET, rm.held_count(run))  # type: ignore[arg-type]
    mine = overlay(dt.ex, dt.gross, ownvol_frozen_plan(dt.sigma, dt.first, LAST), dt.first, LAST)
    return max(abs(ref.ex.get(d, 0.0) - mine.ex.get(d, 0.0)) for d in cal_days(dt.first, LAST))


def us_sleeve(
    days: Sequence[date], ret: Sequence[float], rf: Sequence[float]
) -> tuple[dict[date, float], dict[date, float], Callable[[date], float]]:
    """Paper `tsmom12` on one index: Friday close vs 365 days before, from the next session,
    2 bps a side. Returns (daily excess, daily bill, gross by day)."""
    idx = np.cumprod(1 + np.array(ret))
    pos_from: list[tuple[date, float]] = []  # (first day the position applies, position)
    for f in fridays(days[0] + timedelta(days=365), days[-1]):
        i = bisect.bisect_right(days, f) - 1
        j = bisect.bisect_right(days, f - timedelta(days=365)) - 1
        if j < 0:
            continue
        pos_from.append((days[i] + timedelta(days=1), 1.0 if idx[i] > idx[j] else 0.0))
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


def us() -> Data:
    import lstrend2_run as l2
    import trend_1926 as t
    from macro import cache_root
    from snaps import latest_dated

    snap = latest_dated(cache_root() / "french")
    fac = t.parse_factors(t._lines(snap / "F-F_Research_Data_Factors_daily_CSV.zip"), LAST)
    days = sorted(fac)
    ex, rf, gross = us_sleeve(days, [fac[d][0] for d in days], [fac[d][1] for d in days])
    start = next(d for d in days if gross(d) > 0)
    s = l2.Sleeve(ex, start, gross, gross)
    cache: dict[date, float] = {}

    def sig(d: date) -> float:
        if d not in cache:
            cache[d] = s.sigma(d)
        return cache[d]

    return Data(f"us ({snap.name})", ex, rf, gross, sig, start, days[0])


# --- run ---


def first_common(plan_w: list[Week], ov: dict[date, float | None], ov_sig: Sigma) -> date:
    """First 1st of a month on which the ACI bound is in force and own-vol's k is solved."""
    aci0 = next(w.day for w in plan_w if w.q is not None)
    n = 0
    for d in sorted(ov):
        sg = ov_sig(d - timedelta(days=1))
        n += int(math.isfinite(sg) and sg > 0)
        if n >= OV_WARMUP and d > aci0 and math.isfinite(sg):
            return d
    raise ValueError("no common start")


@dataclass
class Result:
    books: dict[str, dict[str, dict[str, float]]] = field(default_factory=dict)  # win->book->m
    diffs: dict[str, dict[str, dict[str, float]]] = field(default_factory=dict)  # win->pair->d
    calib: dict[str, dict[str, dict[str, float]]] = field(default_factory=dict)  # win->rule->c
    k: dict[str, float] = field(default_factory=dict)
    wins: dict[str, tuple[str, str]] = field(default_factory=dict)
    aci_bound: dict[str, dict[str, float]] = field(default_factory=dict)


def run_data(
    dt: Data, wins: dict[str, tuple[date, date] | None], res: Result, tag: str
) -> dict[str, dict[str, Book]]:
    fr = fridays(dt.first, LAST)
    end = LAST
    plans = {
        name: conformal_plan(dt.ex, dt.sigma, fr, a, g, CAP, lag)
        for name, (a, g, lag) in SETTINGS.items()
    }
    plans["aci-static"] = conformal_plan(dt.ex, dt.sigma, fr, ALPHA, 0.0, CAP, 1)
    ov = ownvol_frozen_plan(dt.sigma, dt.first, end)
    s0 = first_common(plans["aci-main"][1], ov, dt.sigma)
    books: dict[str, Book] = {n: overlay(dt.ex, dt.gross, p[0], dt.first, end)
                              for n, p in plans.items()}  # fmt: skip
    books["own_vol_70"] = overlay(dt.ex, dt.gross, ov, dt.first, end)
    out: dict[str, dict[str, Book]] = {}
    for wname, w in wins.items():
        win = w if w is not None and w[0] >= s0 else (s0, w[1] if w else end)
        key = f"{tag} {wname}"
        res.wins[key] = (str(win[0]), str(win[1]))
        bw: dict[str, Book] = dict(books)
        for name in SETTINGS:
            lag = SETTINGS[name][2]
            sh = mean_share(books[name], win)
            k, bw[f"ownvol-w@{name}"] = match_k(
                dt.ex, dt.gross, dt.sigma, fr, dt.first, win, sh, lag
            )
            res.k[f"{key} ownvol-w@{name}"] = k
            bw[f"fixed@{name}"] = overlay(
                dt.ex, dt.gross, {f + timedelta(days=lag): sh for f in fr}, dt.first, end
            )
        res.books[key] = {n: measures(b, dt.rf, win) for n, b in bw.items()}
        e = {n: arr(b.ex, win) for n, b in bw.items()}
        pairs = [(n, f"ownvol-w@{n}") for n in SETTINGS]
        pairs += [(n, f"fixed@{n}") for n in SETTINGS]
        pairs += [("aci-main", "own_vol_70"), ("aci-main", "aci-static")]
        pairs += [("ownvol-w@aci-main", "own_vol_70")]
        res.diffs[key] = {f"{a} - {b}": sharpe_diff(e[a], e[b]) for a, b in pairs}
        res.calib[key] = {n: calibration(p[1], win) for n, p in plans.items()}
        out[wname] = bw
    res.aci_bound[tag] = {
        n: {"miss": p[2].misses / max(p[2].updates, 1), "bound": p[2].bound(),
            "updates": p[2].updates, "alpha": p[2].alpha}
        for n, p in plans.items()
    }  # fmt: skip
    return out


def tries_rows(res: Result) -> list[str]:
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    rows = []
    for key, books in res.books.items():
        a, b = res.wins[key]
        deciding_six = key == "six S"
        for name, m in books.items():
            if deciding_six and name == "aci-main":
                kind = "variant"
            elif deciding_six and name in SETTINGS:
                kind = "robustness"
            elif deciding_six:
                kind = "baseline"
            else:
                kind = "robustness"
            var = f"{name}@{key.replace(' ', '-')}"
            rows.append(
                f"| {now} | {IDEA} | {var} | {kind} | train | {a} | {b} | {m['sharpe']:.2f} | "
                f"{m['total']:+.1%} | {m['mdd']:.1%} | {m['turnover']:.2f} |\n"
            )
    return rows


def fmt_report(res: Result) -> str:
    out = [
        "# conformal-1: adaptive-conformal loss cap against own-vol (tables)",
        "",
        "Card: `cards/conformal-1.md`. Written by `lib/conformal1.py`. Books are the `tsmom12` "
        f"sleeve x share + bills; cap C = {CAP:.1%} weekly book loss (excess of bills). "
        "Sharpe on daily excess returns (365 days); d = paired stationary bootstrap (block 20 "
        "days, 2,000 draws), SE = sd of the draws, p one-sided. Breaches: Friday weeks with a "
        "book loss above C. MDD on the total-return curve. Turnover = traded notional a year at "
        "resets (the sleeve's own trading is common to all books).",
        "",
    ]
    for key, books in res.books.items():
        a, b = res.wins[key]
        out += [
            f"## {key}: {a}..{b}",
            "",
            "| Book | Share | Sharpe | Growth/yr | MDD | Breaches (rate) | Most in 13 wk | "
            "Worst week | Turnover/yr | Cost/yr |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for n, m in books.items():
            out.append(
                f"| {n} | {m['share']:.2f} | {m['sharpe']:.3f} | {m['cagr']:.1%} | "
                f"{m['mdd']:.1%} | {m['breaches']:.0f} of {m['weeks']:.0f} ({m['rate']:.1%}) | "
                f"{m['max13']:.0f} | {m['worst_week']:.1%} | {m['turnover']:.2f} | "
                f"{m['cost']:.2%} |"
            )
        crash = [k[4:] for k in next(iter(books.values())) if k.startswith("ret ")]
        if crash:
            out += ["", "Return inside each window (breaches in it):", "",
                    "| Book | " + " | ".join(crash) + " |",
                    "|---|" + "---:|" * len(crash)]  # fmt: skip
            for n, m in books.items():
                cells = [f"{m['ret ' + c]:+.1%} ({m['br ' + c]:.0f})" for c in crash]
                out.append(f"| {n} | " + " | ".join(cells) + " |")
        out += ["", "| Sharpe difference | d | SE | d/SE | p |", "|---|---:|---:|---:|---:|"]
        for pair, dd in res.diffs[key].items():
            out.append(
                f"| {pair} | {dd['d']:+.3f} | {dd['se']:.3f} | {dd['d'] / dd['se']:+.2f} | "
                f"{dd['p']:.3f} |"
            )
        out += ["", "| Bound (sleeve level) | Weeks | Miss rate | Crash weeks | Miss in crash "
                "weeks | Weeks at share 0 |", "|---|---:|---:|---:|---:|---:|"]  # fmt: skip
        for n, c in res.calib[key].items():
            out.append(
                f"| {n} | {c['n']:.0f} | {c['miss']:.1%} | {c['n_crash']:.0f} | "
                f"{c['miss_crash']:.1%} | {c['cash_weeks']:.0f} |"
            )
        ks = {k.split(" ", 2)[-1]: v for k, v in res.k.items() if k.startswith(key + " ")}
        out += ["", "Matched own-vol k: " + ", ".join(f"{k} {v:.4f}" for k, v in ks.items()), ""]
    out += ["## ACI over the whole history (sanity: Gibbs-Candes bound)", "",
            "| Data | Rule | alpha | Updates | Miss rate | Bound on abs(miss - alpha) |",
            "|---|---|---:|---:|---:|---:|"]  # fmt: skip
    for tag, d in res.aci_bound.items():
        for n, v in d.items():
            out.append(
                f"| {tag} | {n} | {v['alpha']:.2f} | {v['updates']:.0f} | {v['miss']:.1%} | "
                f"{v['bound']:.3f} |"
            )
    return "\n".join(out) + "\n"


def main() -> None:
    import harness

    res = Result()
    dsix = six()
    run_data(dsix, {"S": None}, res, "six")
    dus = us()
    run_data(
        dus,
        {"US-A": (date(1929, 1, 1), date(1993, 12, 31)), "US-B": (date(1994, 1, 1), LAST)},
        res,
        "us",
    )
    res_dir = harness.RESEARCH / "results"
    (res_dir / "conformal-1.md").write_text(fmt_report(res))
    dump = {"books": res.books, "diffs": res.diffs, "calib": res.calib, "k": res.k,
            "wins": res.wins, "aci_bound": res.aci_bound}  # fmt: skip
    (res_dir / "conformal-1.json").write_text(json.dumps(dump, indent=1) + "\n")
    if f"| {IDEA} | aci-main@six-S |" not in harness.TRIES.read_text():
        with harness.TRIES.open("a") as fh:
            fh.writelines(tries_rows(res))
        print("logged tries rows")
    print(fmt_report(res))


if __name__ == "__main__":
    main()
