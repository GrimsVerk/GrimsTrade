"""One row per target and quarter-hour: everything known at the issue time (D-1 06:00 UTC).

python grid/table.py            # writes cache/table/<group>/<name>.parquet
"""

from __future__ import annotations

import sys

import holidays
import numpy as np
import pandas as pd

from gridlib import CACHE, OLDER, issue_time, key, known_at_issue, provider

NL = holidays.country_holidays("NL", years=[2023, 2024, 2025])
D = 96
STEP = pd.Timedelta("15min")
MAIN = ("shortwave_radiation", "wind_speed_80m", "temperature_2m")


def sun_elevation(idx: pd.DatetimeIndex, lat: float, lon: float) -> np.ndarray:
    doy = idx.day_of_year.to_numpy() + idx.hour.to_numpy() / 24
    decl = np.deg2rad(23.44) * np.sin(2 * np.pi * (doy - 81) / 365.25)
    b = 2 * np.pi * (doy - 81) / 365.25
    eot = (9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)) / 60
    h = idx.hour.to_numpy() + idx.minute.to_numpy() / 60 + 0.125 + lon / 15 + eot
    ang = np.deg2rad(15 * (h - 12))
    la = np.deg2rad(lat)
    return np.sin(la) * np.sin(decl) + np.cos(la) * np.cos(decl) * np.cos(ang)


def load_frame(tp, t) -> pd.DataFrame:
    """Load on a full 15-minute grid, with the time each value became known."""
    d = tp.get_measurements_for_target(t).data_parts[0].data
    d = d[~d.index.duplicated(keep="first")]
    idx = pd.date_range(d.index.min().floor("D"), d.index.max().ceil("D"), freq="15min")
    if len(idx) % D == 1:
        idx = idx[:-1]
    return d.reindex(idx)


def weather_near(tp, ts: list, t, known: dict, n: int = 6) -> pd.DataFrame:
    dist = {key(o): (o.latitude - t.latitude) ** 2 + (0.61 * (o.longitude - t.longitude)) ** 2 for o in ts}
    seen, frames = set(), []
    for o in sorted(ts, key=lambda o: dist[key(o)]):
        place = (o.latitude, o.longitude)
        if place in seen or place == (t.latitude, t.longitude):
            continue
        seen.add(place)
        if key(o) not in known:
            w = known_at_issue(tp.get_weather_for_target(o))[list(MAIN)]
            known[key(o)] = w[~w.index.duplicated()].astype("f4")
        frames.append(known[key(o)])
        if len(frames) == n:
            break
    return pd.concat(frames).groupby(level=0).mean()


def build_target(tp, t, near: pd.DataFrame | None = None) -> pd.DataFrame:
    lf = load_frame(tp, t)
    idx = lf.index
    y = lf["load"].to_numpy("f8")
    n_days = len(idx) // D
    out = pd.DataFrame(index=idx)
    out["y"] = y
    iss = issue_time(idx)
    out["issue"] = iss

    # --- weather, prices and profiles as known at issue time
    known = known_at_issue(tp.get_predictors_for_target(t))
    known = known[~known.index.duplicated()].reindex(idx)
    num = known.select_dtypes("number")
    for c in num.columns:
        if num[c].notna().any() and num[c].nunique() > 1:
            out[f"x_{c}"] = num[c].to_numpy("f4")
    for c in MAIN:
        s = known[c]
        for k in (-8, -4, -2, 2, 4, 8):
            # neighbours in time, all from forecasts known at their own day's issue time or
            # earlier; a look into the next day would use a later issue, so it is blanked
            v = np.array(s.shift(-k).to_numpy("f4"))
            if k > 0:
                v[iss != issue_time(idx + k * STEP)] = np.nan
            out[f"x_{c}_s{k}"] = v
        m = s.to_numpy("f8").reshape(n_days, D)
        with np.errstate(all="ignore"):
            import warnings

            warnings.simplefilter("ignore")
            out[f"x_{c}_day"] = np.repeat(np.nanmean(m, axis=1), D).astype("f4")
            out[f"x_{c}_daymax"] = np.repeat(np.nanmax(m, axis=1), D).astype("f4")
        out[f"x_{c}_prev"] = np.repeat(np.r_[np.nan, np.nanmean(m, axis=1)[:-1]], D).astype("f4")

    # --- the run a day older (a big change between runs means an uncertain forecast), and the
    # average over the nearest other stations' weather, both known at the same issue time
    older = known_at_issue(tp.get_predictors_for_target(t), OLDER)
    older = older[~older.index.duplicated()].reindex(idx)
    for c in MAIN:
        out[f"x_{c}_old"] = older[c].to_numpy("f4")
        if near is not None:
            out[f"x_{c}_near"] = near[c].reindex(idx).to_numpy("f4")

    # --- calendar
    loc = idx.tz_convert("Europe/Amsterdam")
    dates = pd.Index(loc.date)
    free = np.array([d in NL for d in dates])
    out["c_tod"] = (loc.hour * 4 + loc.minute // 15).astype("f4")
    out["c_dow"] = loc.day_of_week.astype("f4")
    out["c_free"] = free.astype("f4")
    out["c_offday"] = (free | (loc.day_of_week >= 5)).astype("f4")
    nxt = pd.Index(loc.date + pd.Timedelta(days=1).to_pytimedelta())
    prv = pd.Index(loc.date - pd.Timedelta(days=1).to_pytimedelta())
    out["c_bridge"] = (
        np.array([d in NL for d in nxt]) * 1.0 + np.array([d in NL for d in prv]) * 2.0
    ).astype("f4")
    out["c_doy"] = idx.day_of_year.astype("f4")
    out["c_sun"] = sun_elevation(idx, t.latitude, t.longitude).astype("f4")
    out["x_clear"] = (
        known["shortwave_radiation"].to_numpy() / (1100 * np.clip(out["c_sun"], 0.05, 1))
    ).astype("f4")
    out["c_lead"] = ((idx - iss) / pd.Timedelta("1h")).astype("f4")

    # --- load history, only values already known at the issue time
    Y = y.reshape(n_days, D)
    avail = pd.DatetimeIndex(lf["available_at"])
    issue_of_day = idx[::D] - pd.Timedelta(hours=18)

    def back(k: int) -> np.ndarray:
        z = np.full_like(Y, np.nan)
        if k < n_days:
            z[k:] = Y[:-k]
        return z

    # each lagged value counts only if it was published before the issue time (parks: two days late);
    # the value stamped exactly 06:00 may cover 06:00 to 06:15, so it is left out
    b = {}
    for k in range(1, 30):
        seen = np.zeros(len(idx), bool)
        seen[k * D :] = np.asarray(avail[: -k * D] < iss[k * D :])
        b[k] = np.where(seen.reshape(n_days, D), back(k), np.nan)
    b1 = b[1]
    last = b[1]
    for k in range(2, 6):
        last = np.where(np.isfinite(last), last, b[k])
    import warnings

    warnings.simplefilter("ignore")
    f = {
        "h_last": last,
        "h_2": b[2],
        "h_7": b[7],
        "h_14": b[14],
        "h_m3": np.nanmean([b[k] for k in range(2, 5)], axis=0),
        "h_m7": np.nanmean([b[k] for k in range(2, 9)], axis=0),
        "h_m28": np.nanmean([b[k] for k in range(2, 29)], axis=0),
        "h_wd4": np.nanmean([b[k] for k in (7, 14, 21, 28)], axis=0),
        "h_sd14": np.nanstd([b[k] for k in range(2, 16)], axis=0),
        "h_min14": np.nanmin([b[k] for k in range(2, 16)], axis=0),
        "h_max14": np.nanmax([b[k] for k in range(2, 16)], axis=0),
    }
    # level of the last known 6 hours against the same hours of the week before
    early = b1[:, :24]
    ref = np.nanmean([b[k][:, :24] for k in range(2, 9)], axis=0)
    f["h_shift"] = np.repeat(np.nanmean(early - ref, axis=1)[:, None], D, 1)
    f["h_day2"] = np.repeat(np.nanmean(b[2], axis=1)[:, None], D, 1)
    f["h_day2v7"] = np.repeat(np.nanmean(b[2] - f["h_m7"], axis=1)[:, None], D, 1)
    for k, v in f.items():
        out[k] = v.reshape(-1).astype("f4")

    # --- how large this station is, from the past only
    ok = np.isfinite(y)
    cols = {c: np.full(n_days, np.nan) for c in ("s_lo", "s_hi", "s_abs", "s_n")}
    for d in range(n_days):
        cut = issue_of_day[d]
        i = max(0, (d - 1) * D + 24)
        past = y[:i][ok[:i] & np.asarray(avail[:i] < cut)]
        cols["s_n"][d] = len(past)
        if len(past) >= 14 * D:
            cols["s_lo"][d], cols["s_hi"][d] = np.quantile(past, [0.01, 0.99])
            cols["s_abs"][d] = np.quantile(np.abs(past), 0.99)
    for c, v in cols.items():
        out[c] = np.repeat(v, D)

    mask = tp.get_evaluation_mask_for_target(t)
    start, end = pd.Timestamp(t.benchmark_start), pd.Timestamp(t.benchmark_end)
    out["served"] = (iss >= start) & (idx <= end)
    out["scored"] = out["served"].to_numpy() & idx.isin(mask) & ok
    out["avail"] = avail
    out["key"] = key(t)
    return out


def main() -> None:
    tp = provider()
    ts, known = tp.get_targets(), {}
    for t in ts:
        if len(sys.argv) > 1 and sys.argv[1] not in key(t):
            continue
        p = CACHE / "table" / t.group_name / f"{t.name}.parquet"
        p.parent.mkdir(parents=True, exist_ok=True)
        df = build_target(tp, t, weather_near(tp, ts, t, known))
        df.to_parquet(p)
        print(key(t), df.shape, int(df["scored"].sum()), flush=True)


if __name__ == "__main__":
    main()
