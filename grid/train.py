"""Train the pooled correction walk-forward and save its forecasts.

    python grid/train.py --zs c3s-base c3s-wx+cal --name v1 [--dev] [--lean 1] [--every 14]

`--dev` scores the development stations only (training still uses every station's past).
"""

from __future__ import annotations

import argparse
import time

import lightgbm as lgb
import numpy as np
import pandas as pd

from gridlib import DATA, QS, dev_keys, key, log_try, provider
from stack import has_zeroshot, load_tables, recent_errors, save_run, score_frame, zeroshot_on
from stack import lean as lean_quantiles

LOADLIKE = [
    "h_last", "h_2", "h_7", "h_14", "h_m3", "h_m7", "h_m28", "h_wd4", "h_min14", "h_max14", "h_day2",
]  # fmt: skip
WIDE = np.r_[0.01, 0.025, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.975, 0.99]
PARAMS = dict(
    learning_rate=0.03,
    num_leaves=31,
    min_child_samples=400,
    feature_fraction=0.5,
    bagging_fraction=0.5,
    bagging_freq=1,
    lambda_l2=5.0,
    max_bin=127,
    num_threads=1,
    verbosity=-1,
)
ROUNDS = 250


def features(df: pd.DataFrame, zs: list[str], partial: bool = False):
    """Zero-shot blend, its spread per member, and every feature in units of the station's range."""
    members = []
    keys = df.groupby("key", observed=True).indices
    for name in zs:
        z = np.full((len(df), len(WIDE)), np.nan, "f8")
        for k, g in keys.items():
            z[g] = zeroshot_on(pd.DatetimeIndex(df["t"].to_numpy()[g], tz="UTC"), name, k, WIDE)
        members.append(z)
    z = np.mean(members, axis=0)
    lost = df["scored"].to_numpy() & ~np.isfinite(z).all(axis=1)
    if lost.any() and not partial:
        raise SystemExit(f"{lost.sum()} scored quarter-hours have no zero-shot forecast in {zs}")
    rng = (df["s_hi"] - df["s_lo"]).to_numpy()
    med = z[:, 7]
    X = {}
    for c in df.columns:
        if c.startswith(("x_", "c_")):
            X[c] = df[c].to_numpy("f4")
        elif c in LOADLIKE:
            X[c] = ((df[c].to_numpy() - med) / rng).astype("f4")
        elif c in ("h_sd14", "h_shift", "h_day2v7"):
            X[c] = (df[c].to_numpy() / rng).astype("f4")
    X["z_level"] = (med / df["s_abs"].to_numpy()).astype("f4")
    X["z_lo"] = ((med - df["s_lo"].to_numpy()) / rng).astype("f4")
    for j in (0, 2, 3, 5, 9, 11, 12, 14):
        X[f"z_q{j}"] = ((z[:, j] - med) / rng).astype("f4")
    for i, m in enumerate(members):
        if len(members) > 1:
            X[f"z_m{i}"] = ((m[:, 7] - med) / rng).astype("f4")
    X.update(recent_errors(df, med, rng))
    X["z_sign"] = (df["s_lo"].to_numpy() / df["s_abs"].to_numpy()).astype("f4")
    grp = df["key"].astype(str).str.split("/").str[0].astype("category").cat.codes
    X["g"] = grp.to_numpy("f4")
    return pd.DataFrame(X), z, rng


def ns(s: pd.Series) -> np.ndarray:
    return pd.DatetimeIndex(s).as_unit("ns").asi8


def walk(df, X, z, rng, lean, every, params, rounds, seeds=1, min_days=21, verbose=True, step=30):
    base = lean_quantiles(z, WIDE, df["s_abs"].to_numpy()) if lean else z[:, [2, 3, 5, 7, 9, 11, 12]].copy()
    bad = ~np.isfinite(df["s_abs"].to_numpy()) & np.isfinite(z[:, 7])
    base[bad] = z[bad][:, [2, 3, 5, 7, 9, 11, 12]]
    out = base.copy()
    y = df["y"].to_numpy()
    issue = df["issue"]
    known = ns(df["avail"])  # an outcome may be learned from only once it is published
    good = (
        np.isfinite(y) & np.isfinite(base).all(axis=1) & np.isfinite(rng) & (rng > 0)
        & df["served"].to_numpy()  # not `scored`: which hours are scored is only known afterwards
    )  # fmt: skip
    w = np.ones(len(y))
    if lean:
        w = np.clip(np.abs(y) / df["s_abs"].to_numpy(), 0.1, 1.0)
        w = np.where(np.isfinite(w), w, 0)
    lo, hi = issue[good].min().as_unit("ns"), issue.max()
    start = lo + pd.Timedelta(days=min_days)
    R = (y[:, None] - base) / rng[:, None]
    iss = ns(issue)
    xv = X.to_numpy("f4")
    since = (ns(df["t"]) // 60_000_000_000) % 1440  # minutes since midnight
    shift = (ns(df["t"]) // 86_400_000_000_000) % max(1, step // 15) * 15
    even = (since + shift) % step == 0  # every step minutes, starting later each day
    while start <= hi:
        end = start + pd.Timedelta(days=every)
        tr = np.flatnonzero(good & even & (known < start.value))
        te = np.flatnonzero(
            (iss >= start.value) & (iss < end.value) & np.isfinite(base).all(axis=1) & np.isfinite(rng)
        )
        t0 = time.time()
        if len(tr) and len(te):
            n_rounds = int(rounds * min(1.0, 0.3 + 0.7 * (start - lo).days / 150))
            ds = lgb.Dataset(xv[tr], label=R[tr, 0], weight=w[tr], free_raw_data=False,
                             params={"max_bin": params["max_bin"], "verbosity": -1})  # fmt: skip
            for j, tau in enumerate(QS):
                acc = 0
                for s in range(seeds):
                    ds.set_label(R[tr, j])
                    m = lgb.train(
                        {**params, "objective": "quantile", "alpha": tau, "seed": s,
                         "boost_from_average": False},
                        ds, n_rounds,
                    )  # fmt: skip
                    acc = acc + m.predict(xv[te])
                out[te, j] = base[te, j] + acc / seeds * rng[te]
        if verbose:
            print(
                f"{start.date()} train {len(tr)} serve {len(te)} {time.time() - t0:.0f}s",
                flush=True,
            )
        start = end
    return np.sort(base, axis=1), np.sort(out, axis=1)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--zs", nargs="+", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--dev", action="store_true")
    p.add_argument("--devtrain", action="store_true", help="train on development stations only")
    p.add_argument("--ready", action="store_true", help="only stations whose zero-shot runs exist")
    p.add_argument("--lean", type=int, default=1)
    p.add_argument("--step", type=int, default=30, help="minutes between training rows")
    p.add_argument("--every", type=int, default=14)
    p.add_argument("--rounds", type=int, default=ROUNDS)
    p.add_argument("--seeds", type=int, default=1)
    p.add_argument("--set", nargs="*", default=[])
    p.add_argument("--drop", nargs="*", default=[])
    p.add_argument("--note", default="")
    a = p.parse_args()
    dk = dev_keys(provider().get_targets())
    use = {key(t) for t in provider().get_targets() if not a.ready or has_zeroshot(a.zs, key(t))}
    df = load_tables(keys=use & dk if a.devtrain else use)
    df = df[df["issue"] >= df.loc[df["served"], "issue"].min()].reset_index(drop=True)
    X, z, rng = features(df, a.zs)
    X = X.drop(columns=[c for c in X if any(c.startswith(d) for d in a.drop)])
    params = {
        **PARAMS,
        **{k: float(v) if "." in v else int(v) for k, v in (s.split("=") for s in a.set)},
    }
    base, out = walk(df, X, z, rng, a.lean, a.every, params, a.rounds, a.seeds, step=a.step)
    np.save(DATA / "cache" / f"walk-{a.name}.npy", out)
    save_run(a.name, df, out)
    who = "dev" if a.dev else "all"
    for label, q in (("zero-shot" + (" leaned" if a.lean else ""), base), (a.name, out)):
        s = score_frame(df, q)
        s = s[s["key"].isin(dk)] if a.dev else s
        m = s[["w", "u", "mae"]].mean()
        s["group"] = s["key"].str.split("/").str[0]
        print(label, who, len(s), "stations", s["n"].sum(), "rows", m.round(5).to_dict())
        print(s.groupby("group")[["w", "u"]].mean().round(4).T.to_string())
        if q is out:
            log_try(a.name, who, m.to_dict(), f"zs={a.zs} lean={a.lean} {a.set} {a.note}", n=len(s))


if __name__ == "__main__":
    main()
