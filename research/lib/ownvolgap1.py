"""ownvol-gap-1: why the research own-vol (combo-3's `ov-tsmom12`) and hedge-books-1's replay of
the live `own_vol_70` module differ. Card: research/cards/ownvol-gap-1.md (fixed before any
number). Diagnostic only: every configuration is a `robustness` row; the live module
(`src/grimstrade/strategies/own_vol.py`) is imported and called, never edited.

    uv run --with numpy python research/lib/ownvolgap1.py          # the one logged run
    DRY=1 uv run --with numpy python research/lib/ownvolgap1.py    # plumbing: last 200 days

Two engines:
- L (live): the strategy called once a day at 22:30 UTC on the bars closed by then
  (`lagcost1.scheduled`, as hedge-books-1's `book_decisions`), then `gym.simulate`.
- R (research): `harness.run` with `common.weekly` decisions and combo-3's monthly `overlay`.
Both at the protocol's costs (hedge-books-1's PROTO), cash 0, 1994-02-01..2025-10-31.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import harness  # noqa: E402  (puts src/ on the path)
import numpy as np  # noqa: E402
import stats  # noqa: E402

from grimstrade import gym, report  # noqa: E402
from grimstrade.data import CRYPTO, ETF, Bar  # noqa: E402
from grimstrade.gym import Decision  # noqa: E402
from grimstrade.strategies import own_vol as ov  # noqa: E402

IDEA = "ownvol-gap-1"
DRY = bool(os.environ.get("DRY"))
START = harness.TRAIN_START
LAST = date(2025, 10, 31)  # hedge-books-1's window
PROTO: dict[str, gym.Costs] = {
    CRYPTO: gym.Costs(fee=0.0025, slip=0.0005),
    ETF: gym.Costs(fee=0.0, slip=0.0002),
}
TARGET = ov.TARGET
PRIOR_FIRST = ov.PRIOR[0][0]
PRIOR_LAST = ov.PRIOR[-1][0]

History = Mapping[str, Sequence[Bar]]
Weights = dict[str, float]
Shares = dict[tuple[int, int], float]


def cut(hist: History, last: date) -> dict[str, list[Bar]]:
    return {s: [b for b in bars if b.date <= last] for s, bars in hist.items()}


def months(a: date, b: date) -> list[date]:
    out, m = [], ov.first_of(a)
    while m <= b:
        out.append(m)
        m = ov.next_month(m)
    return out


# --- live-engine strategies (all built on the module's own Sleeve and plan) ---


def prior_sigmas() -> dict[str, float]:
    """The research sigmas of `PRIOR` by month, 0 for the months inside its range it leaves out
    (the research run's sigma-0 months, whose share is kept)."""
    have = dict(ov.PRIOR)
    out: dict[str, float] = {}
    m = date.fromisoformat(PRIOR_FIRST + "-01")
    while ov.month(m) <= PRIOR_LAST:
        out[ov.month(m)] = have.get(ov.month(m), 0.0)
        m = ov.next_month(m)
    return out


def live_sigmas(sleeve: ov.Sleeve, this: date) -> dict[str, float | None]:
    """The module's own monthly sigmas, as `own_vol.decide` builds them."""
    sig: dict[str, float | None] = {}
    m = ov.first_of(min(ds[0] for ds in sleeve.dates.values()))
    while m <= this:
        sig[ov.month(m)] = sleeve.sigma(m - timedelta(days=1))
        m = ov.next_month(m)
    return sig


def prioraware_share(sleeve: ov.Sleeve, this: date) -> float:
    """The module's `plan` with the month's sigma from `PRIOR` inside its range (None before it),
    the module's own sigma after it."""
    ps = prior_sigmas()
    sig: dict[str, float | None] = {}
    for m, s in live_sigmas(sleeve, this).items():
        sig[m] = None if m < PRIOR_FIRST else ps[m] if m <= PRIOR_LAST else s
    return ov.plan(sig, ov.month(this), TARGET, ())[0]


def scaled(
    share_of: Callable[[ov.Sleeve, date], float],
) -> Callable[[History], tuple[Weights, str]]:
    def decide(history: History) -> tuple[Weights, str]:
        sleeve = ov.Sleeve(history)
        if sleeve.today is None or not sleeve.fridays:
            return {}, "cash"
        sh = share_of(sleeve, ov.first_of(sleeve.today))
        base = sleeve.held(sleeve.today)
        return {s: sh * w for s, w in base.items() if sh * w > 0}, f"share {sh:.4f}"

    return decide


def from_table(shares: Shares) -> Callable[[ov.Sleeve, date], float]:
    return lambda _s, m: shares.get((m.year, m.month), TARGET)


def live_strategy(
    name: str, shares: Shares | None = None
) -> Callable[[History], tuple[Weights, str]]:
    if name == "live-replay":
        return ov.decide  # the module exactly as the runner calls it (prior = PRIOR)
    if name == "live-noprior":
        return ov.own_vol(TARGET, ())
    if name == "fixed70":
        return scaled(lambda _s, _m: TARGET)
    if name == "live-sleeve100":
        return scaled(lambda _s, _m: 1.0)
    if name == "live-prioraware":
        return scaled(prioraware_share)
    if name == "live-engine-research-shares":
        assert shares is not None
        return scaled(from_table(shares))
    raise KeyError(name)


def live_decisions(name: str, start: date, shares: Shares | None = None) -> list[Decision]:
    import lagcost1

    hist = cut(harness.load_history("train"), LAST)
    return lagcost1.scheduled(live_strategy(name, shares), hist, start, LAST, gym.DECIDE_AT, 0)


def live_run(variant: str, decs: list[Decision], hist: History) -> harness.Run:
    res = gym.simulate(decs, hist, costs=PROTO, universe=harness.UNIVERSE)
    sc = report.score(f"{IDEA}/{variant}", res)
    days, equity = harness._calendar(res.equity)
    expo = float(np.mean([sum(d.weights.values()) for d in decs]))
    return harness.Run(IDEA, variant, "train", sc, days, equity, expo, decs)


# --- monthly share tables (from one full-window sleeve; checked against the decisions) ---


def live_share_table(hist: History, kind: str, start: date) -> Shares:
    sleeve = ov.Sleeve(hist)
    out: Shares = {}
    for m in months(start, LAST):
        if kind == "live-noprior":
            sh = ov.plan(live_sigmas(sleeve, m), ov.month(m), TARGET, ())[0]
        elif kind == "live-replay":
            sh = ov.plan(live_sigmas(sleeve, m), ov.month(m), TARGET, ov.PRIOR)[0]
        elif kind == "live-prioraware":
            sh = prioraware_share(sleeve, m)
        else:
            raise KeyError(kind)
        out[(m.year, m.month)] = sh
    return out


def implied_shares(decs: list[Decision], base: list[Decision]) -> dict[date, float]:
    """Per decision day: sum of weights over the full-size sleeve's (days with a sleeve)."""
    out = {}
    for d, b in zip(decs, base, strict=True):
        sb = sum(b.weights.values())
        if sb > 0:
            out[d.time.date()] = sum(d.weights.values()) / sb
    return out


def table_check(table: Shares, implied: dict[date, float]) -> dict[str, float]:
    """Days whose decision-implied share differs from its month's table share by > 1e-6. The
    first decision of a month may already see the new month (crypto bar closing at 00:00 UTC)."""
    bad = 0
    for d, x in implied.items():
        nxt = d + timedelta(days=1)
        if all(abs(x - table.get((m.year, m.month), TARGET)) > 1e-6 for m in (d, nxt)):
            bad += 1
    return {"days": len(implied), "mismatch": bad}


# --- research engine ---


def research_run(
    variant: str, shares: Shares | None, hist: History, start: date, log: bool
) -> harness.Run:
    import combo3

    strat = combo3.tsmom() if shares is None else combo3.overlay(combo3.tsmom(), shares)
    return harness.run(
        IDEA,
        variant,
        strat,
        kind="robustness",
        history=hist,
        start=start,
        end=LAST,
        costs=PROTO,
        log=log and not DRY,
    )


# --- measures ---


def describe(run: harness.Run, shares: Shares | None) -> dict[str, float]:
    r = run.rets
    out = {
        "sharpe": stats.sharpe(r),
        "mdd": stats.max_drawdown(r),
        "cagr": stats.cagr(r),
        "vol": stats.vol(r),
        "exposure": run.exposure,
        "turnover": run.score.turnover,
        "since03": stats.sharpe(run.rets_between(date(2003, 1, 1), run.days[-1])),
    }
    if shares:
        out["mean_share"] = float(np.mean(list(shares.values())))
    return out


def share_diff(a: Shares, b: Shares) -> dict[str, float]:
    keys = sorted(set(a) & set(b))
    d = np.array([a[k] - b[k] for k in keys])
    return {
        "months": len(keys),
        "mean_abs": float(np.abs(d).mean()),
        "max_abs": float(np.abs(d).max()),
        "over_5pt": int((np.abs(d) > 0.05).sum()),
        "mean": float(d.mean()),
    }


def corr(a: harness.Run, b: harness.Run) -> float:
    n = min(len(a.rets), len(b.rets))
    return float(np.corrcoef(a.rets[-n:], b.rets[-n:])[0, 1])


def main() -> None:
    import combo3

    start = LAST - timedelta(days=200) if DRY else START
    hist = cut(harness.load_history("train"), LAST)

    # research form first: its share table feeds one live-engine run
    r_t = research_run("research-tsmom12", None, hist, start, log=False)  # re-score, hedge-books-1
    r_sh = combo3.ov_shares(r_t)
    r_sh = {k: v for k, v in r_sh.items() if date(*k, 1) <= LAST}

    names = [
        "live-replay",
        "fixed70",
        "live-sleeve100",
        "live-prioraware",
        "live-noprior",
        "live-engine-research-shares",
    ]
    with ProcessPoolExecutor(max_workers=3) as ex:
        futs = {
            n: ex.submit(
                live_decisions, n, start, r_sh if n == "live-engine-research-shares" else None
            )
            for n in names
        }
        decs = {n: f.result() for n, f in futs.items()}

    tables: dict[str, Shares] = {
        k: live_share_table(hist, k, start)
        for k in ("live-replay", "live-prioraware", "live-noprior")
    }
    tables["fixed70"] = {k: TARGET for k in tables["live-noprior"]}
    tables["live-engine-research-shares"] = r_sh
    checks = {
        k: table_check(tables[k], implied_shares(decs[k], decs["live-sleeve100"])) for k in tables
    }

    runs: dict[str, harness.Run] = {n: live_run(n, decs[n], hist) for n in names}
    runs["research-tsmom12"] = r_t
    runs["research-ov"] = research_run("research-ov", r_sh, hist, start, log=True)
    runs["research-engine-noprior-shares"] = research_run(
        "research-engine-noprior-shares", tables["live-noprior"], hist, start, log=True
    )
    runs["research-engine-prioraware-shares"] = research_run(
        "research-engine-prioraware-shares", tables["live-prioraware"], hist, start, log=True
    )
    runs["research-engine-fixed70"] = research_run(
        "research-engine-fixed70", tables["fixed70"], hist, start, log=True
    )
    tables["research-ov"] = r_sh
    tables["research-engine-noprior-shares"] = tables["live-noprior"]
    tables["research-engine-prioraware-shares"] = tables["live-prioraware"]
    tables["research-engine-fixed70"] = tables["fixed70"]

    # combo-3's own number, exactly as it ran (gym default costs, to TRAIN_END): a re-score
    full = harness.load_history("train")
    c3_t = harness.run(
        "combo-3",
        "tsmom12",
        combo3.tsmom(),
        history=full,
        start=start,
        end=harness.TRAIN_END,
        log=False,
    )
    c3_ov = harness.run(
        "combo-3",
        "ov-tsmom12",
        combo3.overlay(combo3.tsmom(), combo3.ov_shares(c3_t)),
        history=full,
        start=start,
        end=harness.TRAIN_END,
        log=False,
    )

    rep = runs["live-replay"].rets
    out: dict[str, object] = {
        "window": [str(start), str(LAST)],
        "measures": {n: describe(r, tables.get(n)) for n, r in runs.items()},
        "combo3_rescore": {"tsmom12": describe(c3_t, None), "ov-tsmom12": describe(c3_ov, None)},
        "replay_vs_fixed70_max_abs_daily_diff": float(np.abs(rep - runs["fixed70"].rets).max()),
        "replay_shares_not_target": sum(
            abs(v - TARGET) > 1e-9 for v in tables["live-replay"].values()
        ),
        "share_checks": checks,
        "share_diffs": {
            "noprior_vs_research": share_diff(tables["live-noprior"], r_sh),
            "prioraware_vs_research": share_diff(tables["live-prioraware"], r_sh),
            "noprior_vs_prioraware": share_diff(tables["live-noprior"], tables["live-prioraware"]),
        },
        "corr_vs_research_ov": {n: corr(r, runs["research-ov"]) for n, r in runs.items()},
        "shares": {
            n: {f"{y}-{m:02d}": v for (y, m), v in sorted(t.items())}
            for n, t in tables.items()
            if n in ("live-noprior", "live-prioraware", "research-ov")
        },
    }
    if not DRY:
        for n in names:
            harness._log(runs[n], "robustness", start, LAST)
    path = harness.RESEARCH / "results" / (f"{IDEA}.dry.json" if DRY else f"{IDEA}.json")
    path.write_text(json.dumps(out, indent=1, default=str) + "\n")
    m = out["measures"]
    assert isinstance(m, dict)
    for n, d in m.items():
        print(
            f"{n:36s} sharpe {d['sharpe']:.3f} mdd {d['mdd']:.1%} cagr {d['cagr']:.1%} "
            f"share {d.get('mean_share', math.nan):.2f}"
        )
    print(
        json.dumps(
            {
                k: out[k]
                for k in (
                    "combo3_rescore",
                    "replay_vs_fixed70_max_abs_daily_diff",
                    "replay_shares_not_target",
                    "share_checks",
                    "share_diffs",
                )
            },
            indent=1,
        )
    )


if __name__ == "__main__":
    main()
