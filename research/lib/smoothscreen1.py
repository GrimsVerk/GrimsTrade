"""smooth-screen-1: screen statistics and classes (smoothing, averaging, interpolation, staleness).

Pure functions over numpy arrays: no I/O, no project loader (card
`research/cards/smooth-screen-1.md`). A series is a dense array of levels on consecutive periods
(NaN where an observation is missing); a change never spans a missing observation.

Classes (card, first match wins): ``smoothed`` (smoothed or interpolated), ``stale``, ``mild``
(mildly averaged or lagged), ``raw``; ``short`` when the period has too few changes.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np

Z95 = 1.96
LAGS = (1, 2)
VR_Q = (2, 3, 6)
MIN_CHANGES = 24
MIN_CHANGES_ANNUAL = 20
ZERO_TOL = 1e-12
REL_TOL = 1e-9
SHUFFLE_SEED = 0

# Card thresholds (fixed before any number).
SMOOTH_ACF1 = 0.50
PERSIST_ACF1 = 0.30
PERSIST_ACF2 = 0.20
SMOOTH_VR6 = 2.0
STEP_SHARE = 0.25
STEP_BASE_X = 3.0
LEAD_MIN = 0.20
STALE_ZERO = 0.05
STALE_RUN = 3
MILD_ACF1 = 0.10
MILD_LO = 0.05
LAG_MIN = 0.20
WORKING = 0.25

CLASSES = ("smoothed", "stale", "mild", "raw", "short")
LABEL = {
    "smoothed": "smoothed or interpolated",
    "stale": "stale",
    "mild": "mildly averaged / lagged",
    "raw": "raw",
    "short": "too short",
}


def working_rho(m: int) -> float:
    """Lag-1 autocorrelation of changes of an m-point average of a random walk (Working 1960)."""
    return (m * m - 1) / (2 * (2 * m * m + 1))


def changes(levels: Sequence[float] | np.ndarray, kind: str = "price") -> np.ndarray:
    """Changes between consecutive observations; NaN where either side is missing.

    kind ``price``: log change; ``yield``: first difference; ``return``: input already holds
    simple returns per period, converted to ``log(1 + r)``.
    """
    a = np.asarray(levels, dtype=float)
    if kind == "return":
        return np.log1p(a)
    if kind == "price":
        with np.errstate(divide="ignore", invalid="ignore"):
            la = np.where(a > 0, np.log(np.where(a > 0, a, 1.0)), np.nan)
        return np.diff(la)
    if kind == "yield":
        return np.diff(a)
    raise ValueError(f"unknown kind {kind}")


def _pairs(x: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    a, b = x[k:], x[:-k]
    ok = np.isfinite(a) & np.isfinite(b)
    return a[ok], b[ok]


@dataclass
class Acf:
    rho: float
    se: float
    bartlett: float
    pairs: int

    @property
    def lo(self) -> float:
        return self.rho - Z95 * self.se

    @property
    def hi(self) -> float:
        return self.rho + Z95 * self.se


def acf(x: np.ndarray, k: int) -> Acf:
    """Lag-k autocorrelation of demeaned changes, with a heteroskedasticity-robust SE."""
    f = x[np.isfinite(x)]
    n = len(f)
    if n < 3 or len(x) <= k:
        return Acf(float("nan"), float("nan"), float("nan"), 0)
    d = x - f.mean()
    a, b = _pairs(d, k)
    m = len(a)
    if m < 2:
        return Acf(float("nan"), float("nan"), float("nan"), m)
    denom = float(np.sum(d[np.isfinite(d)] ** 2)) / n * m
    if denom <= 0:
        return Acf(float("nan"), float("nan"), float("nan"), m)
    rho = float(np.sum(a * b)) / denom
    se = float(np.sqrt(np.sum(a * a * b * b))) / denom
    return Acf(rho, se, 1.0 / np.sqrt(m), m)


def variance_ratio(x: np.ndarray, q: int) -> tuple[float, float]:
    """Lo-MacKinlay (1988) overlapping VR(q), bias-corrected, and its robust z*.

    Windows of q changes count only when all q are present. Returns (nan, nan) when too short.
    """
    f = x[np.isfinite(x)]
    n = len(f)
    if n < 2 * q + 2:
        return float("nan"), float("nan")
    mu = f.mean()
    var_a = float(np.sum((f - mu) ** 2)) / (n - 1)
    if var_a <= 0:
        return float("nan"), float("nan")
    d = x - mu
    c = np.convolve(np.nan_to_num(d, nan=0.0), np.ones(q), mode="valid")
    okw = np.convolve(np.isfinite(d).astype(float), np.ones(q), mode="valid") == q
    w = int(okw.sum())
    if w < 2:
        return float("nan"), float("nan")
    m = q * w * (1.0 - q / n)
    var_c = float(np.sum(c[okw] ** 2)) / m
    vr = var_c / var_a
    s2 = float(np.sum(d[np.isfinite(d)] ** 2))
    theta = 0.0
    for j in range(1, q):
        a, b = _pairs(d, j)
        delta = n * float(np.sum(a * a * b * b)) / (s2 * s2)
        theta += (2.0 * (q - j) / q) ** 2 * delta
    z = np.sqrt(n) * (vr - 1.0) / np.sqrt(theta) if theta > 0 else float("nan")
    return vr, float(z)


def zeros(x: np.ndarray) -> tuple[float, int]:
    """Share of changes that are exactly zero, and the longest run of zeros (gaps break runs)."""
    f = np.isfinite(x)
    if not f.any():
        return float("nan"), 0
    z = f & (np.abs(np.nan_to_num(x, nan=1.0)) < ZERO_TOL)
    best = run = 0
    for t in range(len(x)):
        run = run + 1 if z[t] else 0
        best = max(best, run)
    return float(z.sum()) / int(f.sum()), best


def tick(levels: np.ndarray) -> float:
    """Smallest positive gap between distinct levels (the series' rounding unit, at most).

    For float series without a real tick this gap can be tiny; step_share then relies on its
    REL_TOL * median-level floor for the equality tolerance.
    """
    v = np.unique(levels[np.isfinite(levels)])
    if len(v) < 2:
        return 0.0
    g = np.diff(v)
    g = g[g > 0]
    return float(g.min()) if len(g) else 0.0


def _step_share(d: np.ndarray, dl: np.ndarray, tol: float) -> float:
    a, b = d[1:], d[:-1]
    la, lb = dl[1:], dl[:-1]
    ok = np.isfinite(a) & np.isfinite(b) & (np.abs(a) > ZERO_TOL) & (np.abs(b) > ZERO_TOL)
    if ok.sum() < 2:
        return float("nan")
    same = np.abs(a - b) <= tol
    with np.errstate(invalid="ignore"):
        lsame = np.abs(la - lb) <= REL_TOL * np.maximum(np.abs(la), 1e-300)
    hit = ok & (same | (np.isfinite(la) & np.isfinite(lb) & lsame))
    return float(hit.sum()) / int(ok.sum())


def step_share(
    levels: Sequence[float] | np.ndarray, seed: int = SHUFFLE_SEED
) -> tuple[float, float]:
    """Share of consecutive equal non-zero level steps (interpolation), and a shuffled baseline.

    Equal = the arithmetic step equals the previous one within 1.001 ticks (or 1e-9 relative),
    or the log step equals the previous one within 1e-9 relative. The baseline applies the same
    test after a fixed-seed permutation of the steps (gaps stay where they are).
    """
    lev = np.asarray(levels, dtype=float)
    d = np.diff(lev)
    with np.errstate(divide="ignore", invalid="ignore"):
        dl = np.diff(np.where(lev > 0, np.log(np.where(lev > 0, lev, 1.0)), np.nan))
    fin = lev[np.isfinite(lev)]
    scale = float(np.median(np.abs(fin))) if len(fin) else 0.0
    tol = max(1.001 * tick(lev), REL_TOL * scale)
    obs = _step_share(d, dl, tol)
    idx = np.flatnonzero(np.isfinite(d))
    rng = np.random.default_rng(seed)
    perm = rng.permutation(idx)
    d2, dl2 = d.copy(), dl.copy()
    d2[idx], dl2[idx] = d[perm], dl[perm]
    return obs, _step_share(d2, dl2, tol)


def corr_at(x: np.ndarray, ref: np.ndarray, k: int) -> tuple[float, int]:
    """corr(x_t, ref_{t+k}) over periods where both are present (arrays share one index)."""
    n = len(x)
    if k >= 0:
        a, b = x[: n - k], ref[k:]
    else:
        a, b = x[-k:], ref[: n + k]
    ok = np.isfinite(a) & np.isfinite(b)
    m = int(ok.sum())
    if m < 3:
        return float("nan"), m
    a, b = a[ok], b[ok]
    if a.std() == 0 or b.std() == 0:
        return float("nan"), m
    return float(np.corrcoef(a, b)[0, 1]), m


@dataclass
class Ref:
    name: str
    point: bool  # the reference is point-sampled (month-end close, year-end value)
    c0: float
    lead: float  # corr(x_t, ref_{t+1})
    lag: float  # corr(x_{t+1}, ref_t) = corr(x_t, ref_{t-1})
    n: int

    @property
    def half(self) -> float:
        return Z95 / np.sqrt(self.n) if self.n > 0 else float("nan")


def reference(x: np.ndarray, ref: np.ndarray, name: str, point: bool) -> Ref:
    c0, n = corr_at(x, ref, 0)
    lead, _ = corr_at(x, ref, 1)
    lag, _ = corr_at(x, ref, -1)
    return Ref(name, point, c0, lead, lag, n)


@dataclass
class Screen:
    n: int
    acf1: Acf
    acf2: Acf
    vr: dict[int, tuple[float, float]]
    zero: float
    zrun: int
    step: float
    step_base: float
    sd: float
    refs: list[Ref] = field(default_factory=list)
    annual: bool = False

    @property
    def working(self) -> bool:
        a = self.acf1
        return bool(a.lo <= WORKING <= a.hi and a.lo > 0)


def screen(
    levels: Sequence[float] | np.ndarray,
    kind: str = "price",
    annual: bool = False,
    x: np.ndarray | None = None,
) -> Screen:
    """All card statistics of one series period. ``x`` overrides the changes (return series)."""
    lev = np.asarray(levels, dtype=float)
    if x is None:
        x = changes(lev, kind)
    if kind == "return":
        lev = np.exp(np.nancumsum(np.nan_to_num(x, nan=0.0)))
        lev = np.concatenate([[1.0], lev])
        step, base = float("nan"), float("nan")
    else:
        step, base = step_share(lev)
    f = x[np.isfinite(x)]
    z, run = zeros(x)
    return Screen(
        n=len(f),
        acf1=acf(x, 1),
        acf2=acf(x, 2),
        vr={q: variance_ratio(x, q) for q in VR_Q},
        zero=z,
        zrun=run,
        step=step,
        step_base=base,
        sd=float(f.std(ddof=1)) if len(f) > 1 else float("nan"),
        annual=annual,
    )


def _usable(r: Ref, v: float) -> bool:
    return bool(r.point and r.n >= MIN_CHANGES and np.isfinite(v))


def flags(s: Screen) -> list[str]:
    """Every card flag that fires, as short codes (1a..1e, 2, 3a, 3b)."""
    out: list[str] = []
    a1, a2 = s.acf1.rho, s.acf2.rho
    vr6 = s.vr.get(6, (float("nan"), 0.0))[0]
    if a1 >= SMOOTH_ACF1:
        out.append("1a")
    if a1 >= PERSIST_ACF1 and a2 >= PERSIST_ACF2:
        out.append("1b")
    if vr6 >= SMOOTH_VR6:
        out.append("1c")
    if (
        np.isfinite(s.step)
        and s.step >= STEP_SHARE
        and s.step >= STEP_BASE_X * max(s.step_base if np.isfinite(s.step_base) else 0.0, 1e-12)
    ):
        out.append("1d")
    for r in s.refs:
        lead_ok = r.lead >= LEAD_MIN and r.lead - r.half > 0 and r.lead >= 0.5 * r.c0
        if _usable(r, r.lead) and lead_ok:
            out.append("1e")
            break
    if s.zero >= STALE_ZERO or s.zrun >= STALE_RUN:
        out.append("2")
    if a1 >= MILD_ACF1 and s.acf1.lo >= MILD_LO:
        out.append("3a")
    for r in s.refs:
        if _usable(r, r.lag) and r.lag >= LAG_MIN and r.lag - r.half > 0:
            out.append("3b")
            break
    return out


def classify(s: Screen) -> tuple[str, list[str]]:
    """Card class (first match wins) and the list of flags that fired."""
    if s.n < (MIN_CHANGES_ANNUAL if s.annual else MIN_CHANGES):
        return "short", []
    fl = flags(s)
    if any(f.startswith("1") for f in fl):
        return "smoothed", fl
    if "2" in fl:
        return "stale", fl
    if any(f.startswith("3") for f in fl):
        return "mild", fl
    return "raw", fl


def centred_ma(x: np.ndarray, w: int) -> np.ndarray:
    """Centred moving average of odd width w (NaN at the ends): a two-sided smoother."""
    if w % 2 != 1:
        raise ValueError("width must be odd")
    h = w // 2
    out = np.full(len(x), np.nan)
    c = np.convolve(x, np.ones(w) / w, mode="valid")
    out[h : len(x) - h] = c
    return out


def period_average(fine: np.ndarray, m: int) -> np.ndarray:
    """Average of each block of m consecutive fine observations (Working's time average)."""
    k = len(fine) // m
    return fine[: k * m].reshape(k, m).mean(axis=1)
