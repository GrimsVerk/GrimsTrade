"""combo-3: a breadth switch between `tsmom12` and equal weight (`bw-ew`), and that book under
the `own_vol_70` rule (`bw-ov`). Card: research/cards/combo-3.md (fixed before any number).

    uv run --with numpy python research/lib/combo3.py          # the one logged run
    DRY=1 uv run --with numpy python research/lib/combo3.py    # plumbing: last 120 days, no log
"""

from __future__ import annotations

import json
import math
from datetime import date, timedelta

import common as c
import harness
import numpy as np
import stats

IDEA = "combo-3"
TARGET = 0.70  # own_vol_70's mean share
WEEKS = 52
WARMUP = 24  # monthly sigmas before k is solved (risk-menu-3, live own_vol)
BAR_Z = 4.72  # register/BAR.md, rows through 2026-12-07 08:16 (N 1,178; N_eff 534)
FAMILY_P = 0.10 / 11
SETS = ("six", "etf", "coin", "idx")
SLOW_BEARS = ("dot-com bust", "2008 crisis")
CLASS = {"SPY": "stocks", "QQQ": "stocks", "TLT": "bonds+gold", "GLD": "bonds+gold",
         "BTC": "coins", "ETH": "coins"}  # fmt: skip


# --- the rules ---


def breadth(view: harness.View) -> tuple[list[str], list[str]]:
    held = c.live(view)
    return held, [s for s in held if c.tsmom_signal(view, s)]


def bw_ew_raw(view: harness.View) -> c.Weights:
    """Equal weight while more than a third of the eligible assets are in trend, else
    `tsmom12`."""
    held, up = breadth(view)
    if not held:
        return {}
    pick = held if len(up) / len(held) > 1 / 3 else up
    return {s: 1 / len(held) for s in pick}


def tsmom() -> c.ResearchStrategy:
    return c.weekly(c.slots(c.tsmom_signal))


def bw_ew() -> c.ResearchStrategy:
    return c.weekly(bw_ew_raw)


def solve_k(sig: list[float], target: float) -> float:
    s = np.array(sig)
    lo, hi = 0.0, 10.0
    for _ in range(60):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if np.minimum(1.0, k / s).mean() < target else (lo, k)
    return (lo + hi) / 2


def first_of_months(a: date, b: date) -> list[date]:
    out, m = [], date(a.year, a.month, 1)
    while m <= b:
        out.append(m)
        m = date(m.year + m.month // 12, m.month % 12 + 1, 1)
    return out


def ov_shares(base: harness.Run, target: float = TARGET) -> dict[tuple[int, int], float]:
    """Own-vol share per month from the base book's own daily gym returns, live `own_vol_70`
    rule: sigma of the 52 complete Monday-Sunday weekly sums up to the day before the 1st (None
    until those weeks lie after the first invested day), k from every positive sigma known by
    then, share = min(1, k / sigma); target during the warm-up; sigma 0 keeps the last share.
    Only returns dated before the 1st enter a month's share."""
    ret = {base.days[k + 1]: float(x) for k, x in enumerate(base.rets)}
    start = next((d.time.date() for d in base.decisions if sum(d.weights.values()) > 0), None)
    out: dict[tuple[int, int], float] = {}
    seen: list[float] = []
    last = target
    for m in first_of_months(base.days[0], base.days[-1]):
        end = m - timedelta(days=1)
        sun = end - timedelta(days=(end.weekday() + 1) % 7)
        mon0 = sun - timedelta(days=WEEKS * 7 - 1)
        sg: float | None = None
        if start is not None and mon0 >= start:
            wk = np.zeros(WEEKS)
            for i in range(WEEKS * 7):
                wk[i // 7] += ret.get(mon0 + timedelta(days=i), 0.0)
            sg = float(wk.std(ddof=1) * math.sqrt(WEEKS))
        if sg is not None and sg > 0:
            seen.append(sg)
        if sg is None or len(seen) < WARMUP:
            share = target
        elif sg == 0:
            share = last
        else:
            share = min(1.0, solve_k(seen, target) / sg)
        out[(m.year, m.month)] = last = share
    return out


def overlay(base: c.ResearchStrategy, shares: dict[tuple[int, int], float]) -> c.ResearchStrategy:
    def f(view: harness.View) -> c.Weights:
        t = view.today
        sh = shares.get((t.year, t.month), TARGET)
        return {s: sh * x for s, x in base(view).items() if sh * x > 0}

    return f


# --- statistics ---


def boot(a: np.ndarray, b: np.ndarray, draws: int = 2000, seed: int = 0) -> dict[str, float]:
    """Paired stationary bootstrap (mean block 20 days) of Sharpe(a) - Sharpe(b)."""
    rng = np.random.default_rng(seed)
    diffs = np.empty(draws)
    for k in range(draws):
        i = stats._stationary_indices(len(a), 20, rng)
        diffs[k] = stats.sharpe(a[i]) - stats.sharpe(b[i])
    d = stats.sharpe(a) - stats.sharpe(b)
    se = float(diffs.std(ddof=1))
    return {"d": d, "se": se, "z": d / se if se > 0 else math.nan,
            "p": float((diffs <= 0).mean()), "corr": float(np.corrcoef(a, b)[0, 1])}  # fmt: skip


def window_ret(run: harness.Run, a: date, b: date) -> float:
    r = run.rets_between(a, b)
    return float(np.prod(1 + r) - 1) if len(r) > 5 and run.days[0] <= a else math.nan


def worst_12m(run: harness.Run) -> float:
    e = run.equity
    return float((e[365:] / e[:-365]).min() - 1) if len(e) > 365 else math.nan


def sharpe_from(run: harness.Run, a: date, rf: np.ndarray | None = None) -> float:
    i = max((a - run.days[0]).days, 0)
    r = run.rets[i:] - (rf[i:] if rf is not None else 0)
    return stats.sharpe(r)


def summary(run: harness.Run, rf: np.ndarray | None = None) -> dict[str, object]:
    r = run.rets - (rf if rf is not None else 0)
    return {
        "sharpe": stats.sharpe(r), "cagr": stats.cagr(run.rets),
        "mdd": stats.max_drawdown(run.rets), "worst12": worst_12m(run),
        "exposure": run.exposure, "turnover": run.score.turnover,
        "since2003": sharpe_from(run, date(2003, 1, 1), rf), "eras": c.era_sharpes(run),
        "stress": {n: window_ret(run, a, b) for n, a, b in harness.STRESS},
        "rebound": {n: window_ret(run, b, b + timedelta(days=182)) for n, _, b in harness.STRESS},
    }  # fmt: skip


def bars(book: dict, twin: dict, cmp: dict, cmp_bills: dict | None, ew: dict,
         oou: list[float]) -> dict[str, object]:  # fmt: skip
    eras = [n for n in ("2000-09", "2010-16", "2017-21", "2022-25")]
    ahead = sum(book["eras"][n] > twin["eras"][n] for n in eras)
    slow = all(book["stress"][n] >= twin["stress"][n] - 0.05 for n in SLOW_BEARS)
    b = {
        "1 z>=4.72 (cash 0)": cmp["z"] >= BAR_Z,
        "1 z>=4.72 (above bills)": cmp_bills is not None and cmp_bills["z"] >= BAR_Z,
        "2 eras ahead >=3 of 4": ahead >= 3,
        "3 insurance kept": book["mdd"] <= twin["mdd"] + 0.05 and slow,
        "4 OOU d>0 in >=2 of 3": sum(x > 0 for x in oou) >= 2,
        "5 above equal weight": book["sharpe"] > ew["sharpe"],
        "6 since 2003 not behind": book["since2003"] >= twin["since2003"],
    }
    kill = (
        cmp["d"] <= 0
        or (cmp_bills is not None and cmp_bills["d"] <= 0)
        or not b["3 insurance kept"]
    )
    return {"bars": b, "eras_ahead": ahead, "pass": all(b.values()), "kill": kill}


# --- descriptive: breadth states and where A differs from `tsmom12`, by asset class ---


def states(run: harness.Run, panel: harness.Panel) -> dict[str, float]:
    n = {"off": 0, "mixed": 0, "on": 0}
    for d in run.decisions:
        if d.time.weekday() != 4:
            continue
        held, up = breadth(panel.view(d.time))
        if not held:
            continue
        b = len(up) / len(held)
        n["off" if b <= 1 / 3 else ("on" if b >= 2 / 3 else "mixed")] += 1
    tot = sum(n.values()) or 1
    return {k: v / tot for k, v in n.items()}


def by_class(a: harness.Run, t: harness.Run, panel: harness.Panel) -> dict[str, dict[str, float]]:
    """Points a year of (A's target weights - `tsmom12`'s) x each asset's next-day close-to-
    close return, before costs, by asset class and era (approximate: target, not held, weights)."""
    out: dict[str, dict[str, float]] = {}
    closes = {
        s: dict(zip([date.fromordinal(int(x)) for x in panel.ord[s]], panel.c[s], strict=True))
        for s in panel.syms
    }
    wa = {d.time.date(): d.weights for d in a.decisions}
    wt = {d.time.date(): d.weights for d in t.decisions}
    eras = [(n, x, y) for n, x, y in harness.ERAS if x.year >= 1994]
    acc: dict[tuple[str, str], float] = {}
    yrs: dict[str, float] = {}
    for n, x, y in eras:
        lo, hi = max(x, a.days[0]), min(y, a.days[-1])
        yrs[n] = max((hi - lo).days / 365.25, 1e-9)
    for s in panel.syms:
        ds = sorted(closes[s])
        for i in range(1, len(ds)):
            d0, d1 = ds[i - 1], ds[i]
            if d0 not in wa:
                continue
            dw = wa[d0].get(s, 0.0) - wt.get(d0, {}).get(s, 0.0)
            if dw == 0:
                continue
            r = closes[s][d1] / closes[s][d0] - 1
            era = next((n for n, x, y in eras if x <= d1 <= y), None)
            if era:
                key = (CLASS.get(s, s), era)
                acc[key] = acc.get(key, 0.0) + dw * r
    for (cl, era), v in acc.items():
        out.setdefault(cl, {})[era] = 100 * v / yrs[era]
    return out


# --- the run ---


def cash_rf(ctx: c.Ctx, rates: object) -> np.ndarray:
    run = harness.run(IDEA, "all-cash", lambda v: {}, period=ctx.period, panel=ctx.panel,
                      history=ctx.hist, start=ctx.start, end=ctx.end, log=False,
                      rates=rates)  # type: ignore[arg-type]  # fmt: skip
    return run.rets


def go(ctx: c.Ctx, variant: str, strat: c.ResearchStrategy, kind: str, log: bool,
       rates: object = ()) -> harness.Run:  # fmt: skip
    tag = variant if ctx.name == "six" else f"{variant}@{ctx.name}"
    tag += "/bills" if rates else ""
    return harness.run(IDEA, tag, strat, kind=kind, period=ctx.period, panel=ctx.panel,
                       history=ctx.hist, start=ctx.start, end=ctx.end,
                       log=log and not c.DRY, rates=rates)  # type: ignore[arg-type]  # fmt: skip


def run_set(name: str) -> dict[str, object]:
    ctx = c.ctx(name)
    six = name == "six"
    kind = "variant" if six else "robustness"
    t = go(ctx, "tsmom12", tsmom(), "baseline", log=False)
    ew = go(ctx, "equal-weight", c.weekly(c.equal_weight), "baseline", log=False)
    a_strat = bw_ew()
    a = go(ctx, "bw-ew", a_strat, kind, log=True)
    sh_t, sh_a = ov_shares(t), ov_shares(a)
    ovt_strat, b_strat = overlay(tsmom(), sh_t), overlay(a_strat, sh_a)
    ovt = go(ctx, "ov-tsmom12", ovt_strat, "baseline", log=True)
    b = go(ctx, "bw-ov", b_strat, kind, log=True)
    runs = {"tsmom12": t, "equal-weight": ew, "bw-ew": a, "ov-tsmom12": ovt, "bw-ov": b}
    res: dict[str, object] = {
        "start": str(ctx.start), "end": str(ctx.end),
        "summary": {k: summary(r) for k, r in runs.items()},
        "A_vs_tsmom12": boot(a.rets, t.rets), "B_vs_ovt": boot(b.rets, ovt.rets),
        "B_vs_tsmom12": boot(b.rets, t.rets),
        "mean_share": {"ov-tsmom12": float(np.mean(list(sh_t.values()))),
                       "bw-ov": float(np.mean(list(sh_a.values())))},
    }  # fmt: skip
    if six:
        rates = harness.bill_rates()
        rf = cash_rf(ctx, rates)
        tb = go(ctx, "tsmom12", tsmom(), "robustness", log=False, rates=rates)  # combo-2 logged it
        assert len(rf) == len(tb.rets), "cash and book calendars differ"
        ab = go(ctx, "bw-ew", a_strat, "robustness", log=True, rates=rates)
        ovtb = go(ctx, "ov-tsmom12", ovt_strat, "robustness", log=True, rates=rates)
        bb = go(ctx, "bw-ov", b_strat, "robustness", log=True, rates=rates)
        res["bills"] = {
            "summary": {k: summary(r, rf) for k, r in
                        {"tsmom12": tb, "bw-ew": ab, "ov-tsmom12": ovtb, "bw-ov": bb}.items()},
            "A_vs_tsmom12": boot(ab.rets - rf, tb.rets - rf),
            "B_vs_ovt": boot(bb.rets - rf, ovtb.rets - rf),
            "mean_rf": float(rf.mean() * 365),
        }  # fmt: skip
        res["states"] = states(t, ctx.panel)
        res["by_class"] = by_class(a, t, ctx.panel)
        res["cred_xs"] = cred_xs(ctx, a)
    return res


def cred_xs(ctx: c.Ctx, a: harness.Run) -> dict[str, float] | str:
    """Re-score wide-19's logged `cred-xs` (log=False) and correlate it with A."""
    try:
        import wide19
    except ImportError as e:  # pragma: no cover
        return f"not available ({e})"
    end = min(ctx.end, wide19.LAST)
    r = harness.run(
        "wide-19", "cred-xs", wide19.rule("cred-xs"), period=ctx.period,
        panel=ctx.panel, history=ctx.hist, start=ctx.start, end=end, log=False,
    )  # fmt: skip
    s = stats.sharpe(r.rets)
    n = len(r.rets)
    corr = float(np.corrcoef(a.rets[:n], r.rets)[0, 1])
    if round(s, 2) != 1.09:
        return f"not reproduced (Sharpe {s:.3f}, logged 1.09): omitted"
    return {"sharpe": s, "corr_with_bw_ew": corr}


def main() -> None:
    out = {name: run_set(name) for name in SETS}
    six = out["six"]
    sm = six["summary"]  # type: ignore[index]
    oou_a = [out[n]["A_vs_tsmom12"]["d"] for n in SETS[1:]]  # type: ignore[index]
    oou_b = [out[n]["B_vs_ovt"]["d"] for n in SETS[1:]]  # type: ignore[index]
    bl = six["bills"]  # type: ignore[index]
    six["verdict"] = {  # type: ignore[index]
        "bw-ew": bars(sm["bw-ew"], sm["tsmom12"], six["A_vs_tsmom12"], bl["A_vs_tsmom12"],
                      sm["equal-weight"], oou_a),
        "bw-ov": bars(sm["bw-ov"], sm["ov-tsmom12"], six["B_vs_ovt"], bl["B_vs_ovt"],
                      sm["equal-weight"], oou_b),
    }  # fmt: skip
    path = harness.RESEARCH / "results" / ("combo-3.json" if not c.DRY else "combo-3.dry.json")
    path.write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps(six["verdict"], indent=1, default=str))  # type: ignore[index]


if __name__ == "__main__":
    main()
