"""Scores of saved zero-shot forecasts on the stations and days finished so far, plain and leaned.

    python grid/zscore.py c3s-base c3t-base [--common] [--dev] [--each]
    python grid/zscore.py save c3s-base [--dev]  # then: official.py score zs-c3s-base

With only every n-th day done, the station's range still comes from the full year, so the numbers
estimate the full-year score. `--common` keeps only station-days that every named run has.
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from gridlib import CACHE, dev_keys, fast_scores, key, log_try, provider
from stack import has_zeroshot, lean, load_tables, save_run, zeroshot_on
from train import WIDE


def save(name: str, dev: bool) -> None:
    """Write a zero-shot run, plain and leaned, where `official.py score` finds it."""
    ts = provider().get_targets()
    dk = dev_keys(ts) if dev else {key(t) for t in ts}
    have = {k for k in dk if has_zeroshot([name], k)}
    df = load_tables(["y", "issue", "served", "s_abs", "key"], have)
    q = np.full((len(df), len(WIDE)), np.nan)
    for k, g in df.groupby("key", observed=True).indices.items():
        q[g] = zeroshot_on(pd.DatetimeIndex(df["t"].to_numpy()[g], tz="UTC"), name, k, WIDE)
    plain = q[:, [2, 3, 5, 7, 9, 11, 12]]
    save_run(f"zs-{name}", df, plain)
    s = df["s_abs"].to_numpy()
    save_run(f"zs-{name}-lean", df, np.where(np.isfinite(s)[:, None], lean(q, WIDE, s), plain))


def main() -> None:
    if sys.argv[1] == "save":
        return save(sys.argv[2], "--dev" in sys.argv)
    if "--each" in sys.argv and "--dev" not in sys.argv:
        raise SystemExit("--each prints single stations: only with --dev while the others are closed")
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    ts = provider().get_targets()
    dk, rows = dev_keys(ts), []
    for t in ts:
        k = key(t)
        if "--dev" in sys.argv and k not in dk:
            continue
        d = pd.read_parquet(CACHE / "table" / f"{k}.parquet", columns=["y", "scored", "s_abs"])
        q = {}
        for n in names:
            try:
                q[n] = zeroshot_on(d.index, n, k, WIDE)
            except (ValueError, IndexError):
                continue
        if not q or ("--common" in sys.argv and len(q) < len(names)):
            continue
        y, ok = d["y"].to_numpy(), d["scored"].to_numpy()
        full = y[ok]
        both = np.all([np.isfinite(v).all(axis=1) for v in q.values()], axis=0)
        for n, v in q.items():
            m = ok & (both if "--common" in sys.argv else np.isfinite(v).all(axis=1))
            s = d["s_abs"].to_numpy()[m]
            plain = v[m][:, [2, 3, 5, 7, 9, 11, 12]]
            tilted = np.where(np.isfinite(s)[:, None], lean(v[m], WIDE, s), plain)  # no history: no tilt
            for lab, p in (("plain", plain), ("lean", tilted)):
                r = fast_scores(y[m], p, full=full)
                rows.append(
                    {
                        "run": n,
                        "how": lab,
                        "key": k,
                        "dev": k in dk,
                        "days": m.sum() / 96,
                        "of": ok.sum() / 96,
                        **r,
                    }
                )
    r = pd.DataFrame(rows)
    r["group"] = r["key"].str.split("/").str[0]
    g = r.groupby(["run", "how"])
    print(
        g[["w", "u", "mae"]]
        .mean()
        .round(5)
        .assign(stations=g.size(), days=g["days"].sum(), of=g["of"].sum())
        .to_string()
    )
    for (n, lab), x in g:
        note = f"zero-shot {lab}, {x['days'].sum():.0f} of {x['of'].sum():.0f} station-days"
        note += f", days shared by {names}" if "--common" in sys.argv else ""
        log_try(
            n, "dev" if "--dev" in sys.argv else "all", x[["w", "u", "mae"]].mean().to_dict(), note, n=len(x)
        )
    print(r.pivot_table(index=["run", "how"], columns="group", values="w").round(4).to_string())
    if "--each" in sys.argv:
        print(r.pivot_table(index="key", columns=["run", "how"], values="w").round(4).to_string())


if __name__ == "__main__":
    main()
