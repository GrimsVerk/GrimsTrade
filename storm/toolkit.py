"""The strongest public rivals: entries published by the contest's own toolkit project (github.com/synthdataco/synth-bench, MIT).
NOT RUN yet: executing downloaded third-party entries needs the owner's approval first.
They run unchanged, on exactly the bars synth-lib's generate_predictions would hand them, plus a calendar of scheduled news in its format.
usage: toolkit.py fable52|gem7|gem6|kimi ASSET 1h|24h"""

import os, sys
import numpy as np, pandas as pd
from base import *
from rivals import NAME

WHERE = {"fable52": "campaign-7/fable-5-2", "gem7": "campaign-7/gemini-4-argon", "gem6": "campaign-6/gemini-4-argon", "kimi": "campaign-7/kimi-k3-1-pro"}


def write_calendar(path):
    rows = []
    ren = {"RETAIL": "RETAIL_SALES"}
    for k, t in cal.events().items():
        rows += [(int(x), ren.get(k, k), "all") for x in t]
    for a in cal.EARN:
        rows += [(int(x), "EARNINGS", NAME[a]) for x in cal.events(a)["EARN"]]
    stocks = "NVDAX,TSLAX,GOOGLX,AAPLX,SPCX,SP500"
    rows += [(int(x), "NYSE_CLOSED", stocks) for x in cal._mins(cal.CLOSED, "09:30")]
    rows += [(int(x), "NYSE_EARLY_CLOSE", stocks) for x in cal._mins(cal.EARLY, "13:00")]
    d = pd.DataFrame(sorted(rows), columns=["m", "event", "scope"])
    d["time_utc"] = pd.to_datetime(d.m * 60, unit="s", utc=True)
    d["source"] = "public"
    d[["time_utc", "event", "scope", "source"]].to_parquet(path)


class Entry:
    def __init__(self, name):
        folder = f"{DATA}/ext/synth-bench/campaign_results/{WHERE[name]}/champion_source/agent"
        c = f"{DATA}/px/calendar_{name}_{os.getpid()}.parquet"
        write_calendar(c)
        os.environ["SYNTH_BENCHMARK_CALENDAR"] = c
        os.environ["SYNTH_BENCHMARK_SEED"] = "0"
        sys.path.insert(0, folder)
        import modeling

        self.m = modeling
        self.days = getattr(modeling, "CONTEXT_DAYS", 7)

    def __call__(self, px, fmt, g):
        F = FMT[fmt]
        i1 = g - F["lag"] - px.t0 + 1
        i0 = max(0, i1 - self.days * 1440)
        ix = pd.DatetimeIndex((px.m[i0:i1] * 60).astype("datetime64[s]"), name="timestamp").tz_localize("UTC")
        ctx = pd.DataFrame(
            {"open": px.o[i0:i1], "high": px.h[i0:i1], "low": px.l[i0:i1], "close": px.c[i0:i1], "volume": px.v[i0:i1], "trade_count": px.cnt[i0:i1]}, index=ix
        )
        o = self.m.simulate(
            asset=NAME.get(px.asset, px.asset),
            start_time=stamp(g).isoformat(),
            time_increment=F["inc"] * 60,
            time_length=F["length"],
            num_simulations=1000,
            context_prices=ctx,
        )
        return np.asarray(o[2:], "f4")


if __name__ == "__main__":
    from board import board, run

    name, asset, fmt = sys.argv[1:4]
    px = Px(asset)
    g = board(px, fmt)
    if len(sys.argv) > 4:
        g = g[:: int(sys.argv[4])]
    run("tool-" + name, asset, fmt, Entry(name), px, g, out=len(sys.argv) <= 4)
