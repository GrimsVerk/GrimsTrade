"""Walk-forward correction of zero-shot forecasts with one boosted model for all stations.

Every refit uses only outcomes known at the first issue time it serves. Each quantile model starts
from the zero-shot quantile (score 0 = no change) and learns the correction, in units of the
station's own past range, under the metric's own sample weight (`lean=1`) or without it (`lean=0`).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from gridlib import CACHE, DATA, QCOLS, QS, RUNS, fast_scores, key, provider

NS_DAY = 86_400_000_000_000


def load_zeroshot(name: str, k: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One folder with every day, or parts NAME.0, NAME.1, ... that each hold every n-th day."""
    found = [p / f"{k}.npz" for p in sorted((DATA / "zeroshot").glob(f"{name}*"))
             if p.name == name or p.name.rsplit(".", 1)[0] == name]  # fmt: skip
    z = [np.load(f) for f in found if f.exists()]
    iss = np.concatenate([x["issues"] for x in z])
    o = np.argsort(iss)
    return iss[o], z[0]["q"], np.concatenate([x["y"] for x in z])[o]


def hidden_on(days: np.ndarray, name: str, k: str) -> np.ndarray:
    """(len(days), 7, width): the network's inner state for the seven 4-hour patches touching each day.

    `days` are midnights in nanoseconds; rows are zero where the run saved nothing.
    """
    parts = [p / f"{k}.npz" for p in sorted((DATA / "zeroshot").glob(f"{name}*"))
             if p.name == name or p.name.rsplit(".", 1)[0] == name]  # fmt: skip
    out = None
    for f in parts:
        if not f.exists():
            continue
        z = np.load(f)
        if "h" not in z:
            continue
        h = z["h"]
        if out is None:
            out = np.zeros((len(days), *h.shape[1:]), "f2")
        at = {d: i for i, d in enumerate(z["issues"] + 18 * 3_600_000_000_000)}
        for i, d in enumerate(days):
            if d in at:
                out[i] = h[at[d]]
    if out is None:
        raise ValueError(f"no inner states saved for {name}")
    return out


def has_zeroshot(names: list[str], k: str) -> bool:
    try:
        return all(len(load_zeroshot(n, k)[0]) > 0 for n in names)
    except (ValueError, IndexError):
        return False


def zeroshot_on(index: pd.DatetimeIndex, name: str, k: str, taus=QS) -> np.ndarray:
    """(len(index), len(taus)) quantiles for day D from the forecast issued at D-1 06:00."""
    iss, q, y = load_zeroshot(name, k)
    day0 = iss + 18 * 3_600_000_000_000
    ns = index.as_unit("ns").asi8
    day = ns // NS_DAY * NS_DAY
    slot = (ns - day) // 900_000_000_000
    pos = np.searchsorted(day0, day)
    ok = (pos < len(day0)) & (day0[np.minimum(pos, len(day0) - 1)] == day)
    out = np.full((len(index), len(taus)), np.nan)
    yy = y[pos[ok], :, slot[ok]]  # (n, native)
    for j, tau in enumerate(taus):
        i = np.clip(np.searchsorted(q, tau), 1, len(q) - 1)
        f = np.clip((tau - q[i - 1]) / (q[i] - q[i - 1]), 0, 1)
        out[ok, j] = yy[:, i - 1] * (1 - f) + yy[:, i] * f
    return out


FINE = np.r_[0.005, 0.01, 0.025, np.arange(0.05, 0.951, 0.05), 0.975, 0.99, 0.995]


def lean(qv: np.ndarray, levels: np.ndarray, scale: np.ndarray, taus=QS) -> np.ndarray:
    """Quantiles of the forecast distribution after weighting it by the metric's sample weight.

    `scale` is the station's past 99th percentile of |load|; no outcome is used.
    """
    n, m = qv.shape
    u = np.linspace(0.0025, 0.9975, 200)
    lv = np.asarray(levels)
    i = np.clip(np.searchsorted(lv, u), 1, m - 1)
    f = np.clip((u - lv[i - 1]) / (lv[i] - lv[i - 1]), 0, 1)
    s = qv[:, i - 1] * (1 - f) + qv[:, i] * f  # (n, 200) equally likely points, ascending
    w = np.clip(np.abs(s) / scale[:, None], 0.1, 1.0)
    c = np.cumsum(w, axis=1) - 0.5 * w
    c /= w.sum(axis=1, keepdims=True)
    out = np.empty((n, len(taus)))
    for j, tau in enumerate(taus):
        k = np.clip((c < tau).sum(axis=1), 1, 199)
        r = np.arange(n)
        g = np.clip((tau - c[r, k - 1]) / (c[r, k] - c[r, k - 1] + 1e-12), 0, 1)
        out[:, j] = s[r, k - 1] * (1 - g) + s[r, k] * g
    return out


def load_tables(columns: list[str] | None = None, keys: set[str] | None = None) -> pd.DataFrame:
    parts = []
    for t in provider().get_targets():
        if keys is None or key(t) in keys:
            d = pd.read_parquet(CACHE / "table" / f"{key(t)}.parquet", columns=columns)
            parts.append(d.reset_index(names="t"))
    df = pd.concat(parts, ignore_index=True)
    df["key"] = df["key"].astype("category")
    return df


def score_frame(df: pd.DataFrame, q: np.ndarray) -> pd.DataFrame:
    rows = []
    for k, g in df.groupby("key", observed=True).indices.items():
        m = g[df["scored"].to_numpy()[g] & np.isfinite(q[g]).all(axis=1)]
        rows.append({"key": k, "n": len(m), **fast_scores(df["y"].to_numpy()[m], q[m])})
    return pd.DataFrame(rows)


def save_run(name: str, df: pd.DataFrame, q: np.ndarray) -> None:
    """Write forecasts where the benchmark's own scorer reads them."""
    q = np.sort(q, axis=1)
    for k, g in df.groupby("key", observed=True).indices.items():
        m = g[np.isfinite(q[g]).all(axis=1) & df["served"].to_numpy()[g]]
        out = pd.DataFrame(q[m], columns=QCOLS, index=pd.DatetimeIndex(df["t"].to_numpy()[m], tz="UTC"))
        out.index.name = "timestamp"
        out["available_at"] = pd.DatetimeIndex(df["issue"].to_numpy()[m], tz="UTC")
        out.attrs["sample_interval"] = "PT15M"
        p = RUNS / name / "backtest" / k / "predictions.parquet"
        p.parent.mkdir(parents=True, exist_ok=True)
        out.to_parquet(p)
