"""How much better one saved run is than another, with a 90% range.

    python grid/gain.py RUN RIVAL [RUN RIVAL ...] --dev [--draws 5000]

The range comes from drawing whole weeks and stations again, both with replacement and in the same draw.
A week keeps the errors of all stations together, because weather hits them at the same time. Both runs are
scored on the quarter-hours that both have. A gain above zero means RUN is better.
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from gridlib import CACHE, DATA, QCOLS, RUNS, dev_keys, fast_scores, provider, wcrps_rows


def weekly(y: np.ndarray, q: np.ndarray, week: np.ndarray, full: np.ndarray, weeks: int) -> np.ndarray:
    """(4, weeks): weighted error, weight, error, count. Their sums give both scores of the station."""
    rng = np.quantile(full, 0.99) - np.quantile(full, 0.01)
    w = np.clip(np.abs(y / np.quantile(np.abs(full), 0.99)), 0.1, 1.0)
    c = wcrps_rows(y, q) / rng
    return np.stack([np.bincount(week, v, minlength=weeks) for v in (w * c, w, c, np.ones(len(y)))])


def scores(s: np.ndarray, times: np.ndarray) -> np.ndarray:
    """(stations, 2) from (stations, 4, weeks), with each week counted `times` times."""
    t = s @ times
    return np.stack([t[:, 0] / t[:, 1], t[:, 2] / t[:, 3]], axis=1)


def redraw(a: np.ndarray, b: np.ndarray, draws: int, seed: int = 0) -> np.ndarray:
    """(draws, 2): the relative gain of `a` over `b`, peak-weighted and unweighted."""
    rng = np.random.default_rng(seed)
    n, _, weeks = a.shape
    out = np.empty((draws, 2))
    for d in range(draws):
        times = np.bincount(rng.integers(weeks, size=weeks), minlength=weeks).astype(float)
        who = rng.integers(n, size=n)
        out[d] = 1 - np.nanmean(scores(a, times)[who], axis=0) / np.nanmean(scores(b, times)[who], axis=0)
    return out


def compare(run: str, rival: str, ks: list[str], draws: int, label: str = "", skip: str = "") -> None:
    sums, check = [], []
    for k in ks:
        d = pd.read_parquet(CACHE / "table" / f"{k}.parquet", columns=["y", "scored"])
        d = d[d["scored"]]
        q = [
            pd.read_parquet(RUNS / r / "backtest" / k / "predictions.parquet")[QCOLS].reindex(d.index)
            for r in (run, rival)
        ]
        m = np.isfinite(q[0]).all(axis=1).to_numpy() & np.isfinite(q[1]).all(axis=1).to_numpy()
        if skip:  # leave out the days that this folder of zero-shot forecasts holds
            used = np.load(DATA / "zeroshot" / skip / f"{k}.npz")["issues"] + 18 * 3_600_000_000_000
            m &= ~np.isin(d.index.floor("D").as_unit("ns").asi8, used)
        y, full = d["y"].to_numpy()[m], d["y"].to_numpy()
        week = ((d.index[m] - pd.Timestamp("2024-01-01", tz="UTC")).days // 7).to_numpy()
        sums.append([weekly(y, x.to_numpy()[m], week, full, 54) for x in q])
        check.append([list(fast_scores(y, x.to_numpy()[m], full=full).values())[:2] for x in q])
    s = np.array(sums)
    s = s[..., s[:, 0, 3].sum(axis=0) > 0]  # weeks that hold anything
    one = np.ones(s.shape[-1])
    mean = np.array([scores(s[:, i], one).mean(axis=0) for i in (0, 1)])
    assert np.allclose(mean, np.mean(check, axis=0)), "the weekly sums do not give the usual scores"
    g = redraw(s[:, 0], s[:, 1], draws)
    print(f"{label}{run} against {rival}: {len(ks)} stations, {s.shape[-1]} weeks")
    for j, lab in enumerate(("peak-weighted", "unweighted")):
        lo, hi = np.quantile(g[:, j], [0.05, 0.95])
        better = (scores(s[:, 0], one)[:, j] < scores(s[:, 1], one)[:, j]).sum()
        print(
            f"  {lab:14} {mean[0, j]:.5f} against {mean[1, j]:.5f}: "
            f"gain {1 - mean[0, j] / mean[1, j]:+.1%}, "
            f"90% range {lo:+.1%} to {hi:+.1%}, better on {better} of {len(ks)}"
        )


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("runs", nargs="+")
    p.add_argument("--dev", action="store_true", help="development stations only")
    p.add_argument("--draws", type=int, default=5000)
    p.add_argument("--skip", default="", help="zero-shot folder whose days are left out, as c3s-wide.0")
    a = p.parse_args()
    if not a.dev:
        raise SystemExit("the held-back stations are closed: use --dev, or final.py after the go")
    if len(a.runs) % 2:
        raise SystemExit("give runs in pairs: RUN RIVAL")
    ks = sorted(dev_keys(provider().get_targets()))
    for run, rival in zip(a.runs[::2], a.runs[1::2], strict=True):
        compare(run, rival, ks, a.draws, skip=a.skip)


if __name__ == "__main__":
    main()
