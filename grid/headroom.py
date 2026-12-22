"""How many megawatts could a new customer be promised at each station, given a day-ahead forecast?

    python grid/headroom.py official-ensemble official-chronos-3-small ours

The offer. Each morning at 06:00 UTC the operator tells a new, flexible customer how much it may
draw in every quarter-hour of the next day: the station's limit minus a cautious forecast. The
cautious forecast is q50 + c * (q95 - q50). The multiplier c is set walk-forward: the smallest value
that would have kept misses at or below the budget over the past days of the station's own group.

Reported per station, for load going up (toward `upper_limit`) and feed-in going down
(toward `lower_limit`):
    firm   the megawatts available in every single quarter-hour of the year (hindsight, no forecast)
    r85    the megawatts the offer reaches in at least 85% of the quarter-hours
    mean   the average megawatts offered
    today  share of quarter-hours already beyond the limit
    after  the same share if the new customer always takes the full offer
Misses are quarter-hours where the offer pushes the station past a limit it was within.
`even` is the average offer when every forecast is held to exactly the same miss rate, chosen in
hindsight per group. It compares forecasts fairly; it is not something an operator could have run.

The limits in this dataset are not the stations' real ones: they are the 98th and 2nd percentile of
the year's load. So the megawatts show what a better forecast is worth, not real spare capacity.
Solar and wind parks are left out: their data has no megawatts.
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from gridlib import DATA, QCOLS, RUNS, key, provider

BUDGET = 0.001  # misses allowed: 0.1% of the time, about 9 hours a year
MIN_DAYS = 28


def load_run(name: str) -> dict:
    tp = provider()
    out = {}
    for t in tp.get_targets():
        p = RUNS / name / "backtest" / key(t) / "predictions.parquet"
        if not p.exists() or t.group_name.endswith("park"):
            continue
        q = pd.read_parquet(p)
        if "timestamp" in q:
            q = q.set_index("timestamp")
        cut = q.index.floor("D") - pd.Timedelta(hours=18)
        q = q[q["available_at"] <= cut].sort_values("available_at", ascending=False)
        q = q[~q.index.duplicated()].sort_index()
        y = tp.get_measurements_for_target(t).select_version().data["load"].dropna()
        mask = tp.get_evaluation_mask_for_target(t)
        idx = q.index.intersection(y.index).intersection(mask)
        out[key(t)] = (t, y.loc[idx] / 1e6, q.loc[idx, QCOLS] / 1e6)
    return out


def side(run: dict, sign: int, keys: list[str]) -> pd.DataFrame:
    """sign +1: load toward the upper limit; -1: feed-in toward the lower limit."""
    frames = []
    for k in keys:
        t, y, q = run[k]
        lim = t.upper_limit if sign > 0 else t.lower_limit
        if lim is None or lim * sign <= 0:
            continue
        lim /= 1e6
        hi = q[QCOLS[-1] if sign > 0 else QCOLS[0]] * sign
        mid = q[QCOLS[3]] * sign
        spread = np.maximum(hi - mid, 0.002 * abs(lim))
        frames.append(
            pd.DataFrame({"key": k, "y": y * sign, "mid": mid, "spread": spread, "limit": lim * sign})
        )
    df = pd.concat(frames)
    df["group"] = df["key"].str.split("/").str[0]
    df["day"] = df.index.floor("D")
    df["e"] = (df["y"] - df["mid"]) / df["spread"]
    df["c"] = np.nan
    for _, g in df.groupby("group"):
        days = np.sort(g["day"].unique())
        by_day = {d: x["e"].to_numpy() for d, x in g.groupby("day")}
        c_of = {}
        for i in range(0, len(days), 7):  # reset once a week, from outcomes two days old or more
            past = [by_day[d] for d in days[: max(0, i - 1)]]
            if len(past) >= MIN_DAYS:
                e = np.concatenate(past)
                c_of.update({d: np.quantile(e, 1 - BUDGET) for d in days[i : i + 7]})
        sel = df["group"] == g["group"].iloc[0]
        df.loc[sel, "c"] = df.loc[sel, "day"].map(c_of)
    df = df.dropna(subset=["c"])
    even = df.groupby("group")["e"].transform(lambda e: e.quantile(1 - BUDGET))
    df["even"] = np.clip(df["limit"] - (df["mid"] + even * df["spread"]), 0, None)
    df["offer"] = np.clip(df["limit"] - (df["mid"] + df["c"] * df["spread"]), 0, None)
    return df


def table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for k, g in df.groupby("key"):
        over = g["y"] > g["limit"]
        after = g["y"] + g["offer"] > g["limit"]
        rows.append(
            {
                "key": k,
                "limit": g["limit"].iloc[0],
                "firm": max(0.0, (g["limit"] - g["y"]).min()),
                "r85": g["offer"].quantile(0.15),
                "mean": g["offer"].mean(),
                "even": g["even"].mean(),
                "perfect": np.clip(g["limit"] - g["y"], 0, None).quantile(0.15),
                "today": over.mean(),
                "after": after.mean(),
                "miss": (after & ~over).mean(),
                "n": len(g),
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    names = sys.argv[1:]
    runs = {n: load_run(n) for n in names}
    keys = sorted(set.intersection(*[set(r) for r in runs.values()]))
    out = []
    for n, r in runs.items():
        for s, lab in ((1, "up"), (-1, "down")):
            d = table(side(r, s, keys))
            d.insert(0, "side", lab)
            d.insert(0, "run", n)
            out.append(d)
    res = pd.concat(out)
    res.to_csv(DATA / "headroom.csv", index=False)
    res["group"] = res["key"].str.split("/").str[0]
    cols = ["limit", "firm", "r85", "mean", "even", "perfect"]
    print(res.groupby(["side", "run"])[cols].sum().round(1).to_string())
    print(res.groupby(["side", "run"])[["today", "after", "miss"]].mean().round(5).to_string())


if __name__ == "__main__":
    main()
