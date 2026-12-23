"""The frozen design, and the one look at the held-back stations.

    python grid/final.py forecast            # writes the four runs for all 55 stations; prints no score
    python grid/final.py rehearse            # the table, on the 19 development stations only
    python grid/final.py look --go COMMIT    # all 55, the 36 and the 30 never seen. Once.

Design: the equal average of four forecasts by Chronos-3 small (as published; with extra weather and
calendar; with 120 days of history; with neighbours' load), then one tree model per quantile that learns the
correction walk-forward, every 28 days, from outcomes of all 55 stations published by then. With tilt and
without. `look` stops unless the coordinator's go for that commit is in CRITIC.md, the code is
that commit's and the forecasts have the SHA-256 written down with it. It runs once.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import subprocess
import sys

import numpy as np
import pandas as pd

from gain import compare
from gridlib import CACHE, DATA, HERE, QCOLS, RUNS, dev_keys, fast_scores, key, log_try, provider
from stack import load_tables

ZS = ["c3s-gpu", "c3s-wide", "c3s-c120", "c3s-nb"]
TREES = ["--step", "60", "--every", "28", "--rounds", "200"]
ROWS = {
    "Chronos-3 small, as published": "zs-c3s-gpu",
    "Chronos-3 small, tilted": "zs-c3s-gpu-lean",
    "ours, without tilt": "final-flat",
    "ours, tilted": "final-lean",
}
# Six held-back stations were seen by the first session, for Chronos-3 tiny only (HANDOVER.md).
SEEN = ("SS Harlingen", "OS Doetinchem", "RS Surhuisterveen", "Dronten", "Leeuwarden", "Arnhem Nijmegen")


def forecast() -> None:
    py = [sys.executable, "-W", "ignore"]
    subprocess.run([*py, str(HERE / "zscore.py"), "save", ZS[0]], check=True)
    for lean, name in ((1, "final-lean"), (0, "final-flat")):
        cmd = [*py, str(HERE / "train.py"), "--zs", *ZS, "--lean", str(lean), "--name", name, *TREES]
        subprocess.run([*cmd, "--dev", "--note", "frozen design, trained on all 55"], check=True)
    complete()


def complete() -> str:
    """Every scored quarter-hour of all 55 stations has all four forecasts. No score; gives their SHA-256."""
    ts, rows, digest = provider().get_targets(), 0, hashlib.sha256()
    for k in sorted(key(t) for t in ts):
        d = pd.read_parquet(CACHE / "table" / f"{k}.parquet", columns=["scored"])
        for run in ROWS.values():
            f = pd.read_parquet(RUNS / run / "backtest" / k / "predictions.parquet")[QCOLS]
            q = f.reindex(d.index[d["scored"]]).to_numpy()
            if not np.isfinite(q).all():
                raise SystemExit(f"{run} lacks scored quarter-hours of {k}")
            digest.update(q.astype("f4").tobytes())
        rows += int(d["scored"].sum())
    print(
        f"{len(ts)} stations, {rows} quarter-hours, all four forecasts complete; SHA-256 {digest.hexdigest()}"
    )
    return digest.hexdigest()


def seen_before(k: str) -> bool:
    """Whether a held-back station is one of the six. Solar Leeuwarden is a development station."""
    return any(s in k for s in SEEN) and not k.startswith("solar_park/")


def table(groups: dict[str, list[str]], who: str) -> None:
    df = load_tables(["y", "scored", "key"], {k for ks in groups.values() for k in ks})
    df = df[df["scored"]]
    rows = []
    for label, run in ROWS.items():
        for k, d in df.groupby("key", observed=True):
            f = pd.read_parquet(RUNS / run / "backtest" / str(k) / "predictions.parquet")
            q = f[QCOLS].reindex(pd.DatetimeIndex(d["t"], tz="UTC")).to_numpy()
            if not np.isfinite(q).all():
                raise SystemExit(f"{run} lacks scored quarter-hours of a station: no score")
            rows.append({"row": label, "key": k, **fast_scores(d["y"].to_numpy(), q)})
    r = pd.DataFrame(rows)
    for g, ks in groups.items():
        print(f"\n{g}: {len(ks)} stations")
        for label, run in ROWS.items():
            m = r[(r["row"] == label) & r["key"].isin(ks)][["w", "u", "mae"]].mean()
            print(f"  {label:32} peak-weighted {m['w']:.5f}  unweighted {m['u']:.5f}")
            log_try(run, who, m.to_dict(), f"final table, {g}", n=len(ks))
    for g, ks in groups.items():
        print()
        compare("final-lean", "zs-c3s-gpu-lean", ks, 5000, f"[{g}] ")
        compare("final-flat", "zs-c3s-gpu", ks, 5000, f"[{g}] ")


def frozen(commit: str) -> None:
    """Stop unless the code is the frozen commit's and the forecasts are the ones written down with it."""
    code = [":(glob)grid/*.py"]
    if subprocess.run(["git", "diff", "--quiet", commit, "--", *code], cwd=HERE.parent).returncode:
        raise SystemExit("the code differs from the frozen commit")
    cmd = ["git", "status", "--porcelain", "--", *code]
    if subprocess.run(cmd, cwd=HERE.parent, capture_output=True, text=True, check=True).stdout:
        raise SystemExit("grid/*.py holds uncommitted changes")
    line = re.search(
        rf"^FROZEN {re.escape(commit)} SHA-256 ([0-9a-f]{{64}})$", (HERE / "PROGRESS.md").read_text(), re.M
    )
    if not line:
        raise SystemExit("PROGRESS.md has no line FROZEN with this commit and a SHA-256")
    if complete() != line[1]:
        raise SystemExit("the forecasts on disk are not the frozen ones")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=["forecast", "rehearse", "look"])
    p.add_argument("--go", help="the frozen commit named in the coordinator's go")
    a = p.parse_args()
    ts = provider().get_targets()
    dev = sorted(dev_keys(ts))
    if a.what == "forecast":
        return forecast()
    if a.what == "rehearse":
        return table({"development": dev}, "dev")
    go = re.search(rf"^\W*GO\W+{re.escape(a.go or '-')}\b", (HERE / "CRITIC.md").read_text(), re.M)
    if not a.go or len(a.go) < 7 or not go:
        raise SystemExit("no go for this commit in CRITIC.md: the 36 stay closed")
    done = DATA / "final-look"
    if done.exists():
        raise SystemExit(f"the look was already taken: {done.read_text()}")
    held = sorted({key(t) for t in ts} - set(dev))
    fresh = [k for k in held if not seen_before(k)]
    if (len(held), len(fresh)) != (36, 30):
        raise SystemExit(f"expected 36 and 30 stations, found {len(held)} and {len(fresh)}")
    frozen(a.go)
    done.write_text(f"{pd.Timestamp.now('UTC')} for {a.go}")
    table({"all 55": dev + held, "held back 36": held, "never seen 30": fresh}, "final")


if __name__ == "__main__":
    main()
