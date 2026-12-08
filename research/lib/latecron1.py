"""eng-latecron-1: the four late daily runs vs the same decisions made in the usual window.

Offline, on a copy of the paper-trail branch (no network). For each late run: what it saw and
where it filled, and what a run at 03:30 UTC the same day (the usual start) would have seen and
filled. Then the record replayed twice: as recorded, and with the late runs' decisions replaced by
the 03:30 ones (weights recomputed with today's strategy code on the stored bars).
"""

from __future__ import annotations

import sys
from collections import defaultdict
from datetime import UTC, datetime, time
from pathlib import Path

from grimstrade import data, gym, ledger, rates
from grimstrade.strategies import LIVE

LATE = ["2026-12-01T11:02", "2026-12-02T17:41", "2026-12-03T21:40", "2026-12-04T11:09"]


def first_open_after(history: data.History, sym: str, t: datetime) -> datetime | None:
    cls = data.UNIVERSE[sym]
    opens = [data.open_time(cls, b.date) for b in history[sym] if data.open_time(cls, b.date) > t]
    return min(opens) if opens else None


def differs(w: dict[str, float], wrote: dict[str, float]) -> bool:
    return any(abs(w.get(s, 0) - wrote.get(s, 0)) > 1e-9 for s in set(w) | set(wrote))


def through(history: data.History, t: datetime) -> dict[str, str]:
    seen = data.visible_history(history, t)
    return {s: b[-1].date.isoformat() for s, b in seen.items() if b}


def main(root: Path) -> None:
    history = data.load_all(root)
    rows = ledger.decisions(root)
    by_run: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_run[r["time"][:16]].append(r)

    swap: dict[str, datetime] = {}
    mismatch = 0
    for key in LATE:
        rs = by_run[key]
        t_late = ledger.parse_time(rs[0]["time"])
        t_win = datetime.combine(t_late.date(), time(3, 30), tzinfo=UTC)
        swap[key] = t_win
        print(f"\nlate run {rs[0]['time']} ({len(rs)} decisions)")
        for label, t in (("record", t_late), ("03:30", t_win)):
            th = through(history, t)
            fills = {s: first_open_after(history, s, t) for s in ("BTC", "SPY")}
            print(
                f"  {label:6} sees BTC/ETH {th['BTC']}, ETFs {th['SPY']};"
                f" fills crypto {fills['BTC']:%m-%d %H:%M}, ETFs {fills['SPY']:%m-%d %H:%M}"
            )
        # today's code reproduces the recorded weights?
        seen = data.visible_history(history, t_late)
        for r in rs:
            if r["strategy"] in LIVE:
                w, _ = LIVE[r["strategy"]](seen)
                mismatch += differs(w, r["weights"])
    print(f"\nrecomputed weights differing from the record at the late times: {mismatch}")

    cash = rates.steps(rates.load(root), live=True)
    divs = data.load_dividends(root)
    rec: dict[str, list[gym.Decision]] = defaultdict(list)
    alt: dict[str, list[gym.Decision]] = defaultdict(list)
    changed: dict[str, int] = defaultdict(int)
    for r in rows:
        t = ledger.parse_time(r["time"])
        name = r["strategy"]
        rec[name].append(gym.Decision(t, r["weights"]))
        key = r["time"][:16]
        if key in swap and name in LIVE:
            tw = swap[key]
            w, _ = LIVE[name](data.visible_history(history, tw))
            alt[name].append(gym.Decision(tw, w))
            changed[name] += differs(w, r["weights"])
        else:
            alt[name].append(gym.Decision(t, r["weights"]))

    print(
        "\nstrategy | weights changed (of 4) | equity record | equity 03:30 | diff (bp of equity)"
        " | fills record/03:30"
    )
    tot = []
    for name in sorted(rec):
        a = gym.simulate(rec[name], history, dividends=divs, rates=cash)
        b = gym.simulate(alt[name], history, dividends=divs, rates=cash)
        ea, eb = a.equity[-1][1], b.equity[-1][1]
        d = (ea / eb - 1) * 1e4
        tot.append(d)
        fills = f"{len(a.fills)}/{len(b.fills)}"
        print(f"{name} | {changed[name]} | {ea:.2f} | {eb:.2f} | {d:+.1f} | {fills}")
    print(f"(equity at the end of {a.equity[-1][0]}, the last marked day)")
    tot.sort()
    print(
        f"\nmedian {tot[len(tot) // 2]:+.1f} bp, min {tot[0]:+.1f}, max {tot[-1]:+.1f}, "
        f"mean |diff| {sum(abs(x) for x in tot) / len(tot):.1f} bp"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))  # a copy of the paper-trail branch (git archive origin/paper-trail)
