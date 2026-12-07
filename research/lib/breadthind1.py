"""breadth-ind-1: combo-3's breadth switch `bw-ew`, unchanged, on Ken French's 10 US industries
(value weighted, daily), 1927-2025. Card: research/cards/breadth-ind-1.md (fixed before any number).

    uv run --with numpy python research/lib/breadthind1.py          # the one logged run
    DRY=1 uv run --with numpy python research/lib/breadthind1.py    # plumbing: 120 days, no log

The rule is imported from `combo3` (not rewritten); the loader, bars and the bills re-score are
trend-1926's. Nothing after 2025-10-31 is parsed. Writes research/results/breadth-ind-1.json.
"""

from __future__ import annotations

import bisect
import json
import math
from datetime import date, timedelta

import combo3
import common as c
import harness
import numpy as np
import stats
import trend_1926 as t
from harness import UNIVERSE
from macro import cache_root
from snaps import latest_dated

from grimstrade import gym
from grimstrade.data import ETF

IDEA = "breadth-ind-1"
SET = "F25-ind10"
FIRST, LAST = date(1926, 7, 1), date(2025, 10, 31)  # nothing later is parsed
START = FIRST + timedelta(days=366)  # trend-1926's first decision, 1927-07-02
COSTS = {**gym.COSTS, ETF: gym.Costs(fee=0.0, slip=0.0002)}  # trend-1926's primary
BAR_Z = 4.72  # register/BAR.md, rows through 2026-12-07 10:55 (N 1,187; N_eff 538)
FAMILY_P = 0.10 / 11  # combo-3's family, no pick added here
ERAS = [
    ("1927-45", date(1927, 1, 1), date(1945, 12, 31)),
    ("1946-61", date(1946, 1, 1), date(1961, 12, 31)),
    ("1962-81", date(1962, 1, 1), date(1981, 12, 31)),
    ("1982-2001", date(1982, 1, 1), date(2001, 12, 31)),
    ("2002-25", date(2002, 1, 1), date(2025, 12, 31)),
]
HALVES = [
    ("1927-61", date(1927, 1, 1), date(1961, 12, 31)),
    ("1962-2001", date(1962, 1, 1), date(2001, 12, 31)),
    ("2002-25", date(2002, 1, 1), date(2025, 12, 31)),  # reported, not a bar
]
SLOW_BEARS = [
    ("1929-32", date(1929, 9, 3), date(1932, 7, 8)),
    ("1937-38", date(1937, 3, 10), date(1938, 3, 31)),
    ("1973-74", date(1973, 1, 11), date(1974, 10, 3)),
    ("2000-02", date(2000, 3, 24), date(2002, 10, 9)),
    ("2007-09", date(2007, 10, 9), date(2009, 3, 9)),
]


# --- data ---


def load() -> tuple[c.Ctx, dict[date, float], str]:
    snap = latest_dated(cache_root() / "french")
    fac = t.parse_factors(t._lines(snap / "F-F_Research_Data_Factors_daily_CSV.zip"), LAST)
    ind = t.parse_industries(t._lines(snap / "10_Industry_Portfolios_daily_CSV.zip"), LAST)
    days = sorted(d for d in fac if d >= FIRST)
    if days != sorted(d for d in ind if d >= FIRST):
        raise ValueError("the market and industry files disagree on the sessions")
    hist = {}
    for j, name in enumerate(t.INDUSTRIES):
        s = f"F25-{name}"
        UNIVERSE[s] = ETF  # research process only; src/ is untouched
        hist[s] = t.bars(days, np.array([ind[d][j] for d in days]))
    end = max(b[-1].date for b in hist.values()) - timedelta(days=1)
    start = end - timedelta(days=120) if c.DRY else START
    rf = {d: fac[d][1] for d in days}
    return c.Ctx(SET, "train", hist, harness.Panel(hist), start, end), rf, snap.name


# --- statistics on aligned daily arrays (rets[k] is the return of days[k + 1]) ---


def sl(run: harness.Run, x: np.ndarray, a: date, b: date) -> np.ndarray:
    i = max((a - run.days[0]).days, 0)
    j = min((b - run.days[0]).days, len(run.days) - 1)
    return x[i:j] if j > i else np.array([])


def sh(r: np.ndarray) -> float:
    return stats.sharpe(r) if len(r) >= 250 and r.std() > 0 else math.nan


def total(r: np.ndarray) -> float:
    return float(np.prod(1 + r) - 1) if len(r) > 5 else math.nan


def worst12(r: np.ndarray) -> float:
    if len(r) <= 365:
        return math.nan
    e = np.concatenate([[1.0], np.cumprod(1 + r)])
    return float((e[365:] / e[:-365]).min() - 1)


def summary(run: harness.Run, r: np.ndarray) -> dict[str, object]:
    """`r`: the run's daily returns in this reading (cash 0: run.rets; bills: total return with
    the bill on cash, used for returns, and above-bill returns for Sharpe are passed in xs)."""
    return {
        "mdd": stats.max_drawdown(r), "cagr": stats.cagr(r),
        "worst12": worst12(r),
        "slow": {n: total(sl(run, r, a, b)) for n, a, b in SLOW_BEARS},
        "after": {n: total(sl(run, r, b, b + timedelta(days=182))) for n, _, b in SLOW_BEARS},
    }  # fmt: skip


def sharpes(run: harness.Run, xs: np.ndarray) -> dict[str, object]:
    return {
        "sharpe": stats.sharpe(xs),
        "eras": {n: sh(sl(run, xs, a, b)) for n, a, b in ERAS},
        "halves": {n: sh(sl(run, xs, a, b)) for n, a, b in HALVES},
        "since2003": sh(sl(run, xs, date(2003, 1, 1), run.days[-1])),
    }


def reading(runs: dict[str, harness.Run], rf: dict[date, float] | None) -> dict[str, object]:
    out: dict[str, object] = {}
    xs: dict[str, np.ndarray] = {}
    for k, run in runs.items():
        if rf is None:
            r = x = run.rets
        else:
            x = t.above_bills(run, rf)
            bill = np.array([rf.get(d, 0.0) for d in run.days[1:]])
            r = x + bill
        xs[k] = x
        out[k] = {**sharpes(run, x), **summary(run, r)}
    a, tw = runs["bw-ew"], runs["tsmom12"]
    out["A_vs_tsmom12"] = combo3.boot(xs["bw-ew"], xs["tsmom12"])
    out["halves_d"] = {
        n: sh(sl(a, xs["bw-ew"], lo, hi)) - sh(sl(tw, xs["tsmom12"], lo, hi))
        for n, lo, hi in HALVES
    }
    return out


def bars(rd: dict[str, object]) -> dict[str, object]:
    A, T, E = rd["bw-ew"], rd["tsmom12"], rd["equal-weight"]  # type: ignore[index]
    cmp = rd["A_vs_tsmom12"]  # type: ignore[index]
    ahead = sum(A["eras"][n] > T["eras"][n] for n, _, _ in ERAS)  # type: ignore[index]
    slow = {n: A["slow"][n] >= T["slow"][n] - 0.05 for n, _, _ in SLOW_BEARS}  # type: ignore[index]
    hd = rd["halves_d"]  # type: ignore[index]
    b = {
        "1 z>=4.72": cmp["z"] >= BAR_Z,  # type: ignore[index]
        "2 eras ahead >=4 of 5": ahead >= 4,
        "3 insurance kept": A["mdd"] <= T["mdd"] + 0.05 and all(slow.values()),  # type: ignore[index]
        "4 d>0 in 1927-61 and 1962-2001": hd["1927-61"] > 0 and hd["1962-2001"] > 0,  # type: ignore[index]
        "5 above equal weight": A["sharpe"] > E["sharpe"],  # type: ignore[index]
        "6 since 2003 not behind": A["since2003"] >= T["since2003"],  # type: ignore[index]
    }
    kill = cmp["d"] <= 0 or not b["3 insurance kept"]  # type: ignore[index]
    return {"bars": b, "eras_ahead": ahead, "slow_within_5": slow, "pass": all(b.values()),
            "kill": kill, "family_p_bar": FAMILY_P, "family_pass": cmp["p"] < FAMILY_P}  # type: ignore[index]  # fmt: skip


# --- descriptive: breadth states and the atlas 2b split on the industries ---


def states_and_split(run: harness.Run, panel: harness.Panel, rf: dict[date, float]) -> dict:
    """Per Friday of the twin: breadth state; return of the out-of-trend (and in-trend)
    industries, equal weighted, from this Friday's close to the next decision Friday's close.
    Annualised per unit (mean weekly return x 52), cash 0 and above bills, by era block."""
    closes = {
        s: dict(zip([date.fromordinal(int(x)) for x in panel.ord[s]], panel.c[s], strict=True))
        for s in panel.syms
    }
    fr = [d.time for d in run.decisions if d.time.weekday() == 4]
    rfd = sorted(rf)
    cum = np.concatenate([[0.0], np.cumsum(np.log1p([rf[x] for x in rfd]))])
    blocks = [("all", date.min, date.max), *HALVES]
    acc: dict[tuple[str, str, str], list[float]] = {}
    count: dict[tuple[str, str], int] = {}

    def wret(syms: list[str], d0: date, d1: date) -> float | None:
        cs = [closes[s] for s in syms]
        rs = [x[d1] / x[d0] - 1 for x in cs if d0 in x and d1 in x]
        return float(np.mean(rs)) if rs else None

    for k in range(len(fr) - 1):
        held, up = combo3.breadth(panel.view(fr[k]))
        d0, d1 = fr[k].date(), fr[k + 1].date()
        if not held:
            continue
        b = len(up) / len(held)
        st = "off" if b <= 1 / 3 else ("on" if b >= 2 / 3 else "mixed")
        out_ = [s for s in held if s not in up]
        i0, i1 = bisect.bisect_right(rfd, d0), bisect.bisect_right(rfd, d1)
        bill = float(math.expm1(cum[i1] - cum[i0]))
        for name, lo, hi in blocks:
            if not lo <= d0 <= hi:
                continue
            count[(name, st)] = count.get((name, st), 0) + 1
            for grp, syms in (("out", out_), ("in", up)):
                r = wret(syms, d0, d1) if syms else None
                if r is not None:
                    acc.setdefault((name, st, grp), []).append(r)
                    acc.setdefault((name, st, grp + "-xb"), []).append(r - bill)
    tot = {n: sum(v for (m, _), v in count.items() if m == n) for n, _, _ in blocks}
    res: dict = {}
    for name, _, _ in blocks:
        res[name] = {
            st: {
                "share": count.get((name, st), 0) / max(tot[name], 1),
                **{
                    g: (
                        100 * 52 * float(np.mean(acc[(name, st, g)]))
                        if acc.get((name, st, g))
                        else None
                    )
                    for g in ("out", "in", "out-xb", "in-xb")
                },
            }  # fmt: skip
            for st in ("off", "mixed", "on")
        }
    return res


def slow_breadth(run: harness.Run, panel: harness.Panel) -> dict[str, dict[str, int]]:
    """Fridays inside each slow bear by breadth state (how the switch sat through it)."""
    out: dict[str, dict[str, int]] = {}
    for n, a, b in SLOW_BEARS:
        cnt = {"off": 0, "mixed": 0, "on": 0}
        for d in run.decisions:
            if d.time.weekday() != 4 or not a <= d.time.date() <= b:
                continue
            held, up = combo3.breadth(panel.view(d.time))
            if held:
                x = len(up) / len(held)
                cnt["off" if x <= 1 / 3 else ("on" if x >= 2 / 3 else "mixed")] += 1
        out[n] = cnt
    return out


# --- the run ---


def go(ctx: c.Ctx, variant: str, strat: c.ResearchStrategy, kind: str) -> harness.Run:
    return harness.run(IDEA, f"{variant}@{SET}", strat, kind=kind, period="train",
                       panel=ctx.panel, history=ctx.hist, start=ctx.start, end=ctx.end,
                       costs=COSTS, log=not c.DRY)  # fmt: skip


def main() -> None:
    ctx, rf, snap = load()
    runs = {
        "tsmom12": go(ctx, "tsmom12", combo3.tsmom(), "baseline"),
        "equal-weight": go(ctx, "equal-weight", c.weekly(c.equal_weight), "baseline"),
        "bw-ew": go(ctx, "bw-ew", combo3.bw_ew(), "robustness"),
    }
    cash0, bills = reading(runs, None), reading(runs, rf)
    tw = runs["tsmom12"]
    out = {
        "snapshot": snap, "start": str(ctx.start), "end": str(ctx.end),
        "exposure": {k: r.exposure for k, r in runs.items()},
        "turnover": {k: r.score.turnover for k, r in runs.items()},
        "corr_A_twin": float(np.corrcoef(runs["bw-ew"].rets, tw.rets)[0, 1]),
        "cash0": cash0, "bills": bills,
        "verdict": {"cash0": bars(cash0), "bills": bars(bills)},
        "split": states_and_split(tw, ctx.panel, rf),
        "slow_breadth": slow_breadth(tw, ctx.panel),
    }  # fmt: skip
    v = out["verdict"]
    out["pass"] = v["cash0"]["pass"] and v["bills"]["pass"]  # type: ignore[index]
    out["kill"] = v["cash0"]["kill"] or v["bills"]["kill"]  # type: ignore[index]
    name = "breadth-ind-1.json" if not c.DRY else "breadth-ind-1.dry.json"
    (harness.RESEARCH / "results" / name).write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({"pass": out["pass"], "kill": out["kill"], **v}, indent=1, default=str))


if __name__ == "__main__":
    main()
