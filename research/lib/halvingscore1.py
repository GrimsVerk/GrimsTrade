"""halving-score-1: the one forward score of BTC's 2025-10-19..2026-10-18 halving window
(card `research/cards/halving-score-1.md`).

    DRY=1 GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/halvingscore1.py  # no returns
    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/halvingscore1.py        # the one run

Primary data: the Coin Metrics snapshot cached for halving-2 (cut moved to 2026-11-12).
Cross-check: cached Coinbase BTC-USD 1-minute candles. Idea `halving`, period `heldout`: the
harness refuses a second held-out variant row of the idea.
"""

from __future__ import annotations

import math
import os
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import common as c  # noqa: E402
import halving2  # noqa: E402  (registers BTC in the research universe)
import halving2_core as h  # noqa: E402
import halvingscore1_core as k  # noqa: E402
import harness  # noqa: E402
import macro  # noqa: E402
import numpy as np  # noqa: E402

from grimstrade.data import Bar  # noqa: E402

IDEA = "halving"
DRY = bool(os.environ.get("DRY"))


def cm_bars(root: Path) -> tuple[dict[date, float], list[Bar]]:
    rows = h.load_rows(root, "BTC")
    px = h.prices_from_rows(rows, last=k.DATA_LAST)
    return px, h.bars(px, h.volumes_from_rows(rows, last=k.DATA_LAST))


def cb_bars(root: Path) -> tuple[dict[date, float], list[Bar]]:
    first = k.RUN_START - timedelta(days=400)
    px = k.coinbase_daily_closes(k.load_coinbase_candles(root, first, k.DATA_LAST))
    px = {d: v for d, v in px.items() if first <= d <= k.DATA_LAST}
    return px, h.bars(px)


def strategies() -> dict[str, tuple[str, c.ResearchStrategy]]:
    btc = {"BTC": h.CALENDARS["BTC"]}
    return {
        "halving-alone": ("variant", halving2.alone(btc)),
        "tsmom12": ("baseline", c.weekly(c.slots(c.tsmom_signal))),
        "bh": ("baseline", c.equal_weight),
    }


def run_all(tag: str, bars: list[Bar], robust: bool) -> dict[str, harness.Run]:
    hist = {"BTC": [b for b in bars if b.date <= k.WIN_LAST]}
    pan = harness.Panel(hist)
    out = {}
    for name, (kind, strat) in strategies().items():
        out[name] = harness.run(
            IDEA,
            f"{name}@{tag}",
            strat,
            kind="robustness" if robust else kind,
            period="heldout",
            panel=pan,
            history=hist,
            start=k.RUN_START,
            end=k.WIN_LAST,
            log=not DRY,
        )
    return out


def peak_day(px: dict[date, float]) -> tuple[date, int]:
    span = {d: v for d, v in px.items() if k.HALVING <= d <= k.WIN_LAST}
    d = max(span, key=lambda x: span[x])
    return d, (d - k.HALVING).days


def main() -> None:
    root = macro.cache_root()
    cm_px, cm = cm_bars(root)
    cb_px, cb = cb_bars(root)
    for name, b in (("Coin Metrics", cm), ("Coinbase", cb)):
        print(f"{name}: {len(b)} bars {b[0].date}..{b[-1].date}")
    if DRY:
        print("DRY: decisions only, no return printed, nothing logged")
        runs = run_all("BTC-fwd", cm, robust=False)
        for name, r in runs.items():
            flips = [
                d.time.date()
                for i, d in enumerate(r.decisions)
                if i == 0 or d.weights != r.decisions[i - 1].weights
            ]
            print(
                f"{name}: {len(r.decisions)} decisions; weight changes on {flips}; "
                f"equity days {r.days[0]}..{r.days[-1]}"
            )
        return

    res = {"cm": run_all("BTC-fwd", cm, robust=False), "cb": run_all("BTC-fwd-cb", cb, robust=True)}
    w = {
        s: {n: k.window_score(r.days, list(r.equity)) for n, r in rs.items()}
        for s, rs in res.items()
    }
    verdicts = {}
    for s in res:
        f1 = w[s]["halving-alone"] >= w[s]["tsmom12"]
        f2 = w[s]["halving-alone"] >= w[s]["bh"]
        verdicts[s] = (f1, f2)
    out = [
        "# halving-score-1: forward score of BTC's 2025-10-19..2026-10-18 window",
        "",
        "Script `lib/halvingscore1.py`; card `cards/halving-score-1.md`. Window score = equity "
        "at the close of 2026-10-18 over the close of 2025-10-18, minus 1 (gym fees, cash 0).",
        "",
        "| Source | Rule | Window score | Run Sharpe | Run max DD | Mean exposure |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for s, label in (("cm", "Coin Metrics"), ("cb", "Coinbase")):
        for n, r in res[s].items():
            mdd = float((1 - r.equity / np.maximum.accumulate(r.equity)).max())
            out.append(
                f"| {label} | {n} | {w[s][n]:+.1%} | {halving2.sharpe(r):.2f} | "
                f"{mdd:.1%} | {r.exposure:.0%} |"
            )
    out += ["", "## Pass line (card)", ""]
    for s, label in (("cm", "Coin Metrics (primary)"), ("cb", "Coinbase (cross-check)")):
        f1, f2 = verdicts[s]
        out.append(
            f"- {label}: F1 rule >= tsmom12 {'PASS' if f1 else 'FAIL'} "
            f"({w[s]['halving-alone'] - w[s]['tsmom12']:+.1%}); F2 rule >= bh "
            f"{'PASS' if f2 else 'FAIL'} ({w[s]['halving-alone'] - w[s]['bh']:+.1%})"
        )
    ok = {s: all(v) for s, v in verdicts.items()}
    verdict = (
        "source-dependent (no support)"
        if ok["cm"] != ok["cb"]
        else "not contradicted"
        if ok["cm"]
        else "contradicted"
    )
    out += ["", f"**Verdict: {verdict}.**", "", "## Shown: BTC over the window", ""]
    for label, px in (("Coin Metrics", cm_px), ("Coinbase", cb_px)):
        win = [px[k.WIN_FIRST - timedelta(days=1) + timedelta(days=i)] for i in range(366)]
        pd, pdays = peak_day(px)
        out.append(
            f"- {label}: close 2025-10-18 {win[0]:,.0f}, close 2026-10-18 {win[-1]:,.0f}; "
            f"log return {math.log(win[-1] / win[0]):+.3f}; max drawdown in the window "
            f"{k.max_drawdown(win):.1%}; highest close 2024-04-19..2026-10-18 on {pd} "
            f"({pdays} days after the halving; folklore 365-548)"
        )
    out += [
        "",
        "## Source differences (Coinbase against Coin Metrics, daily closes)",
        "",
        "| Span | Common days | Median close gap | Largest abs gap | Daily return corr | "
        "Log return CM / CB |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    spans = [
        ("train days both cover, 2024-09-13..2025-11-10", date(2024, 9, 13), date(2025, 11, 10)),
        ("window 2025-10-18..2026-10-18", k.WIN_FIRST - timedelta(days=1), k.WIN_LAST),
        ("held-out year and after, 2025-11-11..2026-11-12", date(2025, 11, 11), k.DATA_LAST),
    ]
    for label, a, b in spans:
        d = k.differences(cm_px, cb_px, a, b)
        out.append(
            f"| {label} | {d['days']:.0f} | {d['gap_median']:+.3%} | {d['gap_max_abs']:.3%} | "
            f"{d['ret_corr']:.4f} | {d['logret_a']:+.4f} / {d['logret_b']:+.4f} |"
        )
    c.write_result("halving-score-1", "\n".join(out))


if __name__ == "__main__":
    main()
