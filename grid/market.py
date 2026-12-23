"""Country-wide inputs: average weather over all stations, and tomorrow's power price forecast at 06:00.

Prices for day D come out around noon on D-1, after the 06:00 issue time, so they may not be used.
Solar and wind parks switch off when prices go negative, so we forecast the price instead: from the
country's weather, the calendar and the prices already known, refitted every week on past days only.
"""

from __future__ import annotations

import lightgbm as lgb
import numpy as np
import pandas as pd

from gridlib import CACHE, RAW, issue_time, known_at_issue, provider

MAIN = ["shortwave_radiation", "wind_speed_80m", "temperature_2m", "cloud_cover"]


def country_weather(tp) -> pd.DataFrame:
    seen, tot, n = set(), None, 0
    for t in tp.get_targets():
        place = (round(t.latitude, 2), round(t.longitude, 2))
        if place in seen:
            continue
        seen.add(place)
        w = known_at_issue(tp.get_weather_for_target(t))[MAIN]
        w = w[~w.index.duplicated()].resample("15min").first()
        tot, n = (w if tot is None else tot.add(w)), n + 1
    return (tot / n).add_prefix("x_nl_")


def main() -> None:
    e = pd.read_parquet(RAW / "EPEX.parquet")
    e = e.set_index("timestamp") if "timestamp" in e else e
    w = country_weather(provider())
    idx = pd.date_range(w.index.min().ceil("D"), w.index.max().floor("D"), freq="h", inclusive="left")
    iss = issue_time(idx)
    f = w.reindex(idx)
    p = e["EPEX_NL"].reindex(idx)
    seen_at = e["available_at"].reindex(idx)
    for k in (1, 2, 7):
        v = p.shift(24 * k)
        v[~(seen_at.shift(24 * k) <= iss)] = np.nan
        f[f"p{k}"] = v
        for c in ("shortwave_radiation", "wind_speed_80m"):
            f[f"d{k}_{c}"] = f[f"x_nl_{c}"] - f[f"x_nl_{c}"].shift(24 * k)
    f["p1min"] = f["p1"].groupby(idx.floor("D")).transform("min")
    f["rad_day"] = f["x_nl_shortwave_radiation"].groupby(idx.floor("D")).transform("mean")
    f["hour"], f["dow"] = idx.tz_convert("Europe/Amsterdam").hour, idx.dayofweek
    y = p.to_numpy()
    out = np.full((len(idx), 2), np.nan)
    par = dict(objective="quantile", learning_rate=0.05, num_leaves=15, min_child_samples=30,
               feature_fraction=0.7, bagging_fraction=0.7, bagging_freq=1,
               num_threads=1, verbosity=-1)  # fmt: skip
    days = pd.date_range(idx[0] + pd.Timedelta(days=21), idx[-1], freq="7D")
    known = pd.DatetimeIndex(seen_at).as_unit("ns").asi8
    for d in days:
        now = d - pd.Timedelta(hours=18)
        tr = np.flatnonzero((known > 0) & (known <= now.as_unit("ns").value) & np.isfinite(y))
        te = np.flatnonzero((idx >= d) & (idx < d + pd.Timedelta(days=7)))
        for j, a in enumerate((0.2, 0.5)):
            m = lgb.train({**par, "alpha": a}, lgb.Dataset(f.iloc[tr], label=y[tr]), 150)
            out[te, j] = m.predict(f.iloc[te])
    r = pd.DataFrame(out, idx, ["x_price_low", "x_price_mid"])
    r["x_price_yday"] = f["p1"]
    r["x_price_vday"] = r["x_price_mid"] - r["x_price_mid"].groupby(idx.floor("D")).transform("mean")
    r = pd.concat([r, f[[c for c in f if c.startswith("x_nl_")]]], axis=1)
    full = pd.date_range(idx[0], idx[-1] + pd.Timedelta(minutes=45), freq="15min")
    r.reindex(full, method="ffill").astype("f4").to_parquet(CACHE / "market.parquet")
    ok = np.isfinite(out[:, 1]) & np.isfinite(y)
    neg = y[ok] < 0
    print(
        "price error", np.abs(out[ok, 1] - y[ok]).mean().round(1),
        "yesterday's price", np.nanmean(np.abs(f["p1"].to_numpy()[ok] - y[ok])).round(1),
        "negative hours", int(neg.sum()),
        "caught when the low forecast is below 5:", round(float((out[ok, 0][neg] < 5).mean()), 2),
        "false alarms", round(float((out[ok, 0][~neg] < 5).mean()), 3),
    )  # fmt: skip


if __name__ == "__main__":
    main()
