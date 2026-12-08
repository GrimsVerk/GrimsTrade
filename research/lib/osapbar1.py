"""osap-bar-1: pure functions for scoring published long-short portfolios at the pick bar.

Card: research/cards/osap-bar-1.md. No file access here; `osapbar1_run.py` reads the cache.

- `cost_class(portfolio_period, cat_data)` and `HAIRCUT`: the card's monthly cost haircut.
- `windows(year, last)`: the post-publication window from the publication year.
- `jk_memmel(r, t)`: Sharpe difference d (annual), its Jobson-Korkie-Memmel SE and z.
- `boot_se_diff(r, t)`: circular block bootstrap SE of d (12-month blocks), the cautious check.
- `diff_score(r, t)`: the deciding z (the larger SE when the JK z is >= 3).
- `combine(series, windows, group, min_active)`: the fixed equal-weight combinations C1 / C2.
- `count_at(zs, thresholds)`, `quantiles(zs)`: the calibration table's cells.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from datetime import date

import numpy as np

PER_YEAR = 12
BLOCK = 12
DRAWS = 2000
SEED = 20261208
BOOT_FROM = 3.0  # bootstrap check for every series with JK z at or above this
THRESHOLDS = (1.645, 3.27, 4.72)
MIN_MONTHS = 60
HAIRCUT = {"low": 0.0010, "mid": 0.0025, "high": 0.0060}  # a month, decimal
HIGH_DATA = {"Price", "Trading", "Options"}

Monthly = Mapping[date, float]


def cost_class(portfolio_period: float | None, cat_data: str | None) -> str:
    """low: holding period >= 12 months; high: price/trading/options data rebalanced monthly
    (period <= 1 or missing); mid: everything else."""
    pp = (
        None
        if portfolio_period is None or portfolio_period != portfolio_period
        else portfolio_period
    )
    if pp is not None and pp >= 12:
        return "low"
    if (cat_data or "") in HIGH_DATA and (pp is None or pp <= 1):
        return "high"
    return "mid"


def post_pub_start(year: int) -> date:
    """First month surely after publication: January of the year after the publication year."""
    return date(year + 1, 1, 1)


def in_window(m: date, lo: date | None, hi: date) -> bool:
    return (lo is None or m >= lo) and m <= hi


def aligned(r: Monthly, t: Monthly, lo: date | None, hi: date) -> tuple[np.ndarray, np.ndarray]:
    """Common months (both finite) inside [lo, hi], in time order."""
    ms = sorted(
        m
        for m in set(r) & set(t)
        if in_window(m, lo, hi) and math.isfinite(r[m]) and math.isfinite(t[m])
    )
    return np.array([r[m] for m in ms], dtype=float), np.array([t[m] for m in ms], dtype=float)


def sharpe(x: np.ndarray) -> float:
    sd = float(x.std(ddof=1))
    return float(x.mean()) / sd * math.sqrt(PER_YEAR) if sd > 0 else 0.0


def jk_memmel(r: np.ndarray, t: np.ndarray) -> dict[str, float]:
    """d = SR(r) - SR(t), annual; SE by Jobson-Korkie with Memmel's correction; z = d / SE."""
    n = len(r)
    s1 = float(r.mean() / r.std(ddof=1))
    s2 = float(t.mean() / t.std(ddof=1))
    rho = float(np.corrcoef(r, t)[0, 1])
    var = (2 - 2 * rho + 0.5 * (s1**2 + s2**2 - 2 * s1 * s2 * rho**2)) / n
    se = math.sqrt(max(var, 0.0)) * math.sqrt(PER_YEAR)
    d = (s1 - s2) * math.sqrt(PER_YEAR)
    return {
        "d": d,
        "se_jk": se,
        "z_jk": d / se if se > 0 else 0.0,
        "sr_r": s1 * math.sqrt(PER_YEAR),
        "sr_t": s2 * math.sqrt(PER_YEAR),
        "rho": rho,
        "n": float(n),
    }


def boot_se_diff(r: np.ndarray, t: np.ndarray, draws: int = DRAWS, seed: int = SEED) -> float:
    """Circular block bootstrap (12-month blocks) SE of the annual Sharpe difference."""
    rng = np.random.default_rng(seed)
    n = len(r)
    nb = -(-n // BLOCK)
    out = []
    for chunk in range(0, draws, 250):
        k = min(250, draws - chunk)
        starts = rng.integers(0, n, size=(k, nb))
        idx = (starts[:, :, None] + np.arange(BLOCK)[None, None, :]).reshape(k, -1)[:, :n] % n
        rs_, ts_ = r[idx], t[idx]
        sr = rs_.mean(1) / rs_.std(1, ddof=1)
        st = ts_.mean(1) / ts_.std(1, ddof=1)
        out.append((sr - st) * math.sqrt(PER_YEAR))
    return float(np.concatenate(out).std(ddof=1))


def diff_score(r: np.ndarray, t: np.ndarray, draws: int = DRAWS) -> dict[str, float]:
    """The card's deciding statistic: JK-Memmel z, and for JK z >= 3 the larger of the JK and
    bootstrap SEs decides."""
    out = jk_memmel(r, t)
    se = out["se_jk"]
    out["se_boot"] = float("nan")
    if out["z_jk"] >= BOOT_FROM:
        out["se_boot"] = boot_se_diff(r, t, draws)
        se = max(se, out["se_boot"])
    out["z"] = out["d"] / se if se > 0 else 0.0
    return out


def combine(
    series: Mapping[str, Monthly],
    starts: Mapping[str, date],
    last: date,
    group: Mapping[str, str] | None = None,
    min_active: int = 20,
) -> tuple[dict[date, float], dict[date, int]]:
    """Equal-weight combination of each series from its start month to `last`. With `group`,
    equal weight within each group first, then across the groups active that month. The
    combination starts at the first month with at least `min_active` active series and then
    runs every month with at least one. Returns (returns, active counts)."""
    months = sorted({m for s in series.values() for m in s if m <= last})
    ret: dict[date, float] = {}
    active: dict[date, int] = {}
    started = False
    for m in months:
        vals: dict[str, float] = {}
        for k, s in series.items():
            v = s.get(m)
            if m >= starts[k] and v is not None and math.isfinite(v):
                vals[k] = v
        if not started and len(vals) < min_active:
            continue
        if not vals:
            continue
        started = True
        if group is None:
            ret[m] = float(np.mean(list(vals.values())))
        else:
            by: dict[str, list[float]] = {}
            for k, v in vals.items():
                by.setdefault(group[k], []).append(v)
            ret[m] = float(np.mean([np.mean(v) for v in by.values()]))
        active[m] = len(vals)
    return ret, active


def count_at(zs: Sequence[float], thresholds: Sequence[float] = THRESHOLDS) -> list[int]:
    return [sum(1 for z in zs if z >= h) for h in thresholds]


def quantiles(zs: Sequence[float]) -> dict[str, float]:
    a = np.array(zs, dtype=float)
    if len(a) == 0:
        return {}
    q = np.quantile(a, [0.5, 0.9, 0.95, 0.99])
    return {"p50": q[0], "p90": q[1], "p95": q[2], "p99": q[3], "max": float(a.max())}


def n_eff(n: int, rho: float) -> float:
    """Appendix A.3 of Bailey and Lopez de Prado (2014): rho + (1 - rho) N."""
    return rho + (1 - rho) * n


def expected_max_normal(n: float) -> float:
    """E[max of n standard normals] (Bailey and Lopez de Prado 2014, eq. for SR0)."""
    from statistics import NormalDist

    nd = NormalDist()
    g = 0.5772156649015329
    if n <= 1:
        return 0.0
    return (1 - g) * nd.inv_cdf(1 - 1 / n) + g * nd.inv_cdf(1 - 1 / (n * math.e))


def bar_z(n: float) -> float:
    """z needed for a deflated Sharpe of 0.95 in the difference form: 1.645 + E[max]."""
    return 1.6448536269514722 + expected_max_normal(n)
