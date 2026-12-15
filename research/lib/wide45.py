"""Lane wide-45: gate W73 `contraction-prevalence-monthly` (research/cards/wide-45.md; rule
pushed before this script's first run).

Is world equity's excess return over the US bill higher over the twelve months after a larger
share of developed economies had higher unemployment than a year earlier, as known in real
time? Dose B(m): share of 17 economies whose publisher A harmonised unemployment rate (P8
copy, `snaps.UNEMP_HARMONISED`) is strictly higher than twelve months earlier; from 2013-06 the
P8 vintage of the last day of month m (L = its last month), before that the first vintage
(2013-06-03) with L = m - 4. Outcome: each of the 21 French markets' USD log excess over the US
bill in months m+1..m+12, pooled with market dummies, Driscoll-Kraay t by month (18 lags).

Descriptive only: no strategy, no backtest. Nothing after 2025-10 (returns) or 2025-11-30
(vintages) is used. The cached files are untrusted downloads: run with `python -I`.

    FETCH=1 uv run python -I research/lib/wide45.py  # P8 vintages -> cache (2.5 s apart)
    DRY=1 uv run python -I research/lib/wide45.py    # counts, acf, rho_k, regime line only
    uv run python -I research/lib/wide45.py          # the one real run -> results/
    R73=1 uv run python -I research/lib/wide45.py    # replication, only if W73 passes

Pure functions are tested offline in tests/test_wide45.py.
"""

from __future__ import annotations

import calendar
import csv
import io
import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull2  # noqa: E402
import gatenull6  # noqa: E402
import gatepower as gp  # noqa: E402
import hhcredit1 as hh  # noqa: E402
import paneldksize1 as pds  # noqa: E402
import panelnull  # noqa: E402
from snaps import (
    UNEMP_HARMONISED,  # noqa: E402
    UNEMP_REGISTERED,  # noqa: E402
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_series,  # noqa: E402
    p8path,  # noqa: E402
)
from wide25 import excess, mi, null_stats, wsum, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
FETCH = bool(os.environ.get("FETCH"))
R73 = bool(os.environ.get("R73"))
P8V_DIR = p8path("wide-45/<P8V>/2026-12-03")
URL = "https://p8.invalid/vintages.csv?id={ids}&vintage_date={dates}"
BATCH = 12

ECON = ("AT", "AU", "BE", "CA", "DE", "DK", "ES", "FI", "FR", "GB", "IE", "IT", "JP", "NL", "NO",
        "SE", "US")  # fmt: skip
FIXED12 = ("AU", "BE", "CA", "DK", "FR", "GB", "IE", "IT", "JP", "NL", "SE", "US")
R73_HUR = ("US", "CA", "JP", "AU")
R73_REG = ("AT", "GB", "DE", "CH", "DK", "BE")
MARKETS = hh.MARKETS

FIRST_VINTAGE = "2013-06-03"
LATEST = "2025-11-30"
ASKNOWN_FIRST = mi(2013, 6)
GATE_FIRST, GATE_LAST = mi(1984, 1), mi(2024, 10)
HALF = mi(2004, 8)
LAG = 4  # months, fixed-lag regime
STALE = 6  # as-known regime: flag undefined if m - L > STALE
WIN = 12  # months: twelve-month change
MIN_FLAGS = 12
H = 12
LAGS = 18
SHIFTS = tuple(range(13, 53))
N_SURR = 40
SEED = 7373
S_SEED = 7374
N_S = 1000
R73_FIRST, R73_LAST = mi(1971, 5), mi(1983, 5)
R73_MIN = 6
R73_SEED = 7375
TOL = 1e-9

Series = dict[int, float]  # month index -> value
Dose = dict[str, dict[int, float]]  # market -> month -> dose
Row = tuple[str, int, float, float, float]  # (market, m, y, c12, c36)
Stat = Callable[[Mapping[int, float], int, int], float | None]


def month_end(m: int) -> str:
    y, mo = m // 12, m % 12 + 1
    return f"{y}-{mo:02d}-{calendar.monthrange(y, mo)[1]:02d}"


def hur_id(c: str) -> str:
    """P8's own id of economy `c`'s harmonised rate (file names of the P8 copies)."""
    return p8_series(UNEMP_HARMONISED, c)


def reg_id(c: str) -> str:
    """P8's own id of economy `c`'s registered rate (file names of the P8 copies)."""
    return p8_series(UNEMP_REGISTERED, c)


# --- parsing ---


def _month(d: str) -> int:
    return mi(int(d[:4]), int(d[5:7]))


def parse_vintages(text: str) -> dict[str, Series]:
    """P8 vintage CSV with columns <ID>_yyyymmdd -> {yyyy-mm-dd: {month: value}}."""
    rows = list(csv.reader(io.StringIO(text)))
    out: dict[str, Series] = {}
    for j, name in enumerate(rows[0][1:], start=1):
        tag = name.rsplit("_", 1)[-1]
        col: Series = {}
        for r in rows[1:]:
            if len(r) > j and r[j].strip() not in ("", "."):
                col[_month(r[0])] = float(r[j])
        out[f"{tag[:4]}-{tag[4:6]}-{tag[6:8]}"] = col
    return out


# --- dose ---


def flag(s: Mapping[int, float], last: int, win: int = WIN) -> float | None:
    """1 if u(last) > u(last - win) (strictly, same vintage), 0 if not, None if either missing."""
    if last in s and last - win in s:
        return 1.0 if s[last] > s[last - win] + TOL else 0.0
    return None


def change(s: Mapping[int, float], last: int, win: int = WIN) -> float | None:
    if last in s and last - win in s:
        return s[last] - s[last - win]
    return None


def flags_asknown(
    vint: Mapping[str, Mapping[int, float]],
    first: Mapping[int, float],
    m0: int,
    m1: int,
    lag: int = LAG,
    win: int = WIN,
    stat: Stat = flag,
) -> dict[int, float]:
    """f(m) for m0 <= m <= m1: from ASKNOWN_FIRST the vintage of the last day of m at its last
    month L (None if m - L > STALE); before, the first vintage at L = m - lag."""
    out: dict[int, float] = {}
    for m in range(m0, m1 + 1):
        if m >= ASKNOWN_FIRST:
            s = vint.get(month_end(m))
            if not s:
                continue
            last = max(s)
            v = stat(s, last, win) if 0 <= m - last <= STALE else None
        else:
            last = m - lag
            v = stat(first, last, win) if first and last <= max(first) else None
        if v is not None:
            out[m] = v
    return out


def flags_fixed(
    s: Mapping[int, float], m0: int, m1: int, lag: int = LAG, win: int = WIN, stat: Stat = flag
) -> dict[int, float]:
    """f(m) from one vintage with L = m - lag for every m."""
    out: dict[int, float] = {}
    for m in range(m0, m1 + 1):
        v = stat(s, m - lag, win)
        if v is not None:
            out[m] = v
    return out


def asknown_lags(vint: Mapping[str, Mapping[int, float]], m0: int, m1: int) -> dict[int, int]:
    """Distribution of m - L over the as-known months of one economy."""
    out: dict[int, int] = {}
    for m in range(max(m0, ASKNOWN_FIRST), m1 + 1):
        s = vint.get(month_end(m))
        if s:
            out[m - max(s)] = out.get(m - max(s), 0) + 1
    return out


def prevalence(
    flags: Mapping[str, Mapping[int, float]], min_n: int = MIN_FLAGS
) -> tuple[dict[int, float], dict[int, int]]:
    """(B, n): B(m) = mean of the defined flags (or changes) at m, n(m) their count; months with
    fewer than min_n left out of B (n is kept for every month)."""
    months = sorted({m for s in flags.values() for m in s})
    b: dict[int, float] = {}
    n: dict[int, int] = {}
    for m in months:
        v = [s[m] for s in flags.values() if m in s]
        n[m] = len(v)
        if len(v) >= min_n:
            b[m] = sum(v) / len(v)
    return b, n


def common(b: Mapping[int, float], markets: Sequence[str] = MARKETS) -> Dose:
    """The common dose as a per-market dict (one shared copy)."""
    d = dict(b)
    return {i: d for i in markets}


# --- design ---


@dataclass(frozen=True)
class Spec:
    m0: int = GATE_FIRST
    m1: int = GATE_LAST
    h: int = H
    lags: int = LAGS
    controls: bool = True
    dummies: bool = True


def base_rows(e: Mapping[str, Mapping[int, float]], dose: Dose, spec: Spec) -> list[Row]:
    """(market, m, y, c12, c36) for every (i, m) with D(i, m) defined, m0 <= m <= m1, and every
    month of the outcome (m+1 .. m+h) and controls (m-35 .. m) present."""
    out: list[Row] = []
    for i in sorted(dose):
        if i not in e:
            continue
        ei = e[i]
        for m in sorted(dose[i]):
            if not spec.m0 <= m <= spec.m1:
                continue
            y = wsum(ei, m + 1, m + spec.h)
            c12 = wsum(ei, m - 11, m)
            c36 = wsum(ei, m - 35, m)
            if any(math.isnan(v) for v in (y, c12, c36)):
                continue
            out.append((i, m, y, c12, c36))
    return out


def fit(
    rows: Sequence[Row],
    dose: Mapping[str, Mapping[int, float]],
    spec: Spec,
    shift: int = 0,
    extra: Mapping[int, float] | None = None,
) -> tuple[float, float, int]:
    """(b in % over h months per unit of D, Driscoll-Kraay t by month, rows) of
    100 y ~ D(i, m - shift) [+ c12 + c36] [+ extra(m)] [+ market dummies | + constant]; rows
    whose shifted dose (or extra) is undefined are dropped."""
    keep = [
        r for r in rows if r[1] - shift in dose.get(r[0], {}) and (extra is None or r[1] in extra)
    ]
    if len(keep) < 10:
        return math.nan, math.nan, len(keep)
    cs = sorted({r[0] for r in keep})
    ci = {c: j for j, c in enumerate(cs)}
    nc = 1 + (2 if spec.controls else 0) + (1 if extra is not None else 0)
    nd = len(cs) if spec.dummies else 1
    x = np.zeros((len(keep), nc + nd))
    y = np.empty(len(keep))
    per = np.empty(len(keep), dtype=int)
    for n, (i, m, yy, c12, c36) in enumerate(keep):
        x[n, 0] = dose[i][m - shift]
        j = 1
        if spec.controls:
            x[n, 1:3] = (c12, c36)
            j = 3
        if extra is not None:
            x[n, j] = extra[m]
        x[n, nc + (ci[i] if spec.dummies else 0)] = 1.0
        y[n] = 100.0 * yy
        per[n] = m
    b, tt = gp.dk_fit(x, y, per, spec.lags, 0)
    return b, tt, len(keep)


def contiguous(b: Mapping[int, float], m0: int, m1: int) -> list[int]:
    ms = sorted(m for m in b if m0 <= m <= m1)
    if not ms or ms != list(range(ms[0], ms[-1] + 1)):
        raise ValueError("dose months not contiguous")
    return ms


def filled(b: Mapping[int, float], m0: int, m1: int) -> tuple[dict[int, float], list[int]]:
    """(B on every month from its first to its last defined month in m0..m1, with an undefined
    month carrying the last defined value forward; those months). Used only as the contiguous
    grid of the surrogate and S nulls (fix after the dry run, before any b or t: the real-time
    vintages of 2014-07 .. 2014-10 are stale, so B is undefined there); every fit keeps only the
    months where B itself is defined."""
    ms = sorted(m for m in b if m0 <= m <= m1)
    out: dict[int, float] = {}
    last = b[ms[0]]
    for m in range(ms[0], ms[-1] + 1):
        last = b.get(m, last)
        out[m] = last
    return out, list(range(ms[0], ms[-1] + 1))


def only(sd: Mapping[int, float], b: Mapping[int, float]) -> dict[int, float]:
    return {m: v for m, v in sd.items() if m in b}


def iaaft_doses(b: Mapping[int, float], months: Sequence[int], m: int, seed: int) -> list[Series]:
    x = np.array([b[k] for k in months])
    s = gatenull2.iaaft_surrogates(np.random.default_rng(seed), x, m)
    return [dict(zip(months, s[:, j].tolist(), strict=True)) for j in range(m)]


def s_doses(b: Mapping[int, float], months: Sequence[int], m: int, seed: int) -> np.ndarray:
    """(G, m) shared-phase (S) draws of the common dose (#284; one market, not demeaned)."""
    grid = np.array([[b[k]] for k in months])
    mask = np.ones_like(grid, dtype=bool)
    return pds.shared_phase(np.random.default_rng(seed), grid, mask, m, demeaned=False)[:, 0, :]


def acf(b: Mapping[int, float], months: Sequence[int], lag: int) -> float:
    x = np.array([b[k] for k in months])
    x = x - x.mean()
    return float(x[lag:] @ x[:-lag] / (x @ x))


def rank_high(true: float, others: Sequence[float]) -> int:
    """1 + number of placebo t strictly above the true t."""
    return 1 + sum(o > true for o in others if not math.isnan(o))


def s95(ts: Sequence[float]) -> float:
    a = np.abs(np.array([t for t in ts if not math.isnan(t)]))
    return float(np.quantile(a, 0.95))


def passes(b: float, t: float, r_shift: int, r_surr: int | None, s_q95: float) -> bool:
    """The card's gate: b > 0, t >= 2, rank <= 2 of 41 shifted (and IAAFT when it gates), and
    t above the S null's 95% |t| (#284)."""
    return b > 0 and t >= 2 and r_shift <= 2 and (r_surr is None or r_surr <= 2) and t > s_q95


def clean_offset(k: int, h: int = H, win: int = WIN, lag: int = LAG) -> bool:
    """Placebo k pairs dose month s with outcome months s+k+1..s+k+h: after s's own real window
    (s+1..s+h), and with the placebo's input window [s - lag - win, s - lag] disjoint from the
    real one at the same row (fixed lag)."""
    s = 0
    real_out = set(range(s + 1, s + h + 1))
    plac_out = set(range(s + k + 1, s + k + h + 1))
    m = s + k  # the row
    real_in = set(range(m - lag - win, m - lag + 1))
    plac_in = set(range(s - lag - win, s - lag + 1))
    return not (real_out & plac_out) and min(plac_out) > max(real_out) and not (real_in & plac_in)


def world_series(e: Mapping[str, Mapping[int, float]]) -> dict[str, dict[int, float]]:
    """{'W': mean over markets with a value in month k of e(i, k)}."""
    months = sorted({k for s in e.values() for k in s})
    w = {}
    for k in months:
        v = [s[k] for s in e.values() if k in s]
        w[k] = sum(v) / len(v)
    return {"W": w}


def mean_by_month(rows: Sequence[Row], col: int) -> dict[int, float]:
    by: dict[int, list[float]] = {}
    for r in rows:
        by.setdefault(r[1], []).append(float(r[col]))
    return {m: sum(v) / len(v) for m, v in by.items()}


def relative_dose(flags: Mapping[str, Mapping[int, float]], b: Mapping[int, float]) -> Dose:
    """D(i, m) = f(i, m) - B(m) where both are defined."""
    return {i: {m: v - b[m] for m, v in s.items() if m in b} for i, s in flags.items()}


def window(m: int) -> tuple[int, int]:
    return m + 1, m + H


# --- cache and run ---


def cache() -> Path:
    return hh.cache()


def vintage_dates() -> list[str]:
    return [FIRST_VINTAGE] + [month_end(m) for m in range(ASKNOWN_FIRST, GATE_LAST + 1)] + [LATEST]


def _get(sid: str, dates: Sequence[str], out: Path) -> None:  # pragma: no cover - network
    import subprocess
    import time

    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(URL)

    for k in range(0, len(dates), BATCH):
        chunk = dates[k : k + BATCH]
        path = out / f"{sid}_{chunk[0]}_{chunk[-1]}.csv"
        if path.exists():
            continue
        url = URL.format(ids=",".join([sid] * len(chunk)), dates=",".join(chunk))
        subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", str(path), url], check=True)
        print(path.name, path.stat().st_size, flush=True)
        time.sleep(2.5)


def fetch() -> None:  # pragma: no cover - network
    out = cache() / P8V_DIR
    out.mkdir(parents=True, exist_ok=True)
    for c in ECON:
        _get(hur_id(c), vintage_dates(), out)
    for c in R73_REG:
        _get(reg_id(c), [LATEST], out)


def load(sid: str) -> dict[str, Series]:  # pragma: no cover - needs the cache
    v: dict[str, Series] = {}
    for p in sorted(p8_guard(cache() / P8V_DIR, reader="wide45").glob(f"{sid}_*.csv")):
        v.update(parse_vintages(p.read_text()))
    return v


def fmt(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def spread(ns: Mapping[str, float]) -> str:
    return hh.spread(ns)


def gate_flags(
    vint: Mapping[str, Mapping[str, Series]], lag: int = LAG, win: int = WIN, stat: Stat = flag
) -> dict[str, dict[int, float]]:
    return {
        c: flags_asknown(vint[c], vint[c][FIRST_VINTAGE], 0, GATE_LAST, lag, win, stat)
        for c in ECON
    }


def run_r73() -> None:  # pragma: no cover - needs the cache
    s = {c: load(hur_id(c))[LATEST] for c in R73_HUR}
    s.update({c: load(reg_id(c))[LATEST] for c in R73_REG})
    fl = {c: flags_fixed(v, 0, R73_LAST) for c, v in s.items()}
    b, n = prevalence(fl, R73_MIN)
    months = contiguous(b, R73_FIRST, R73_LAST)
    rets, rf = hh.load_rets(0)
    eu = hh.usd_excess({"US": rets["US"]}, rf)
    spec = Spec(m0=R73_FIRST, m1=R73_LAST)
    dose = common(b, ("US",))
    rows = base_rows(eu, dose, spec)
    bb, t, nr = fit(rows, dose, spec)
    st = [fit(rows, common(sd, ("US",)), spec)[1] for sd in iaaft_doses(b, months, N_SURR,
                                                                        R73_SEED)]  # fmt: skip
    r = rank_high(t, st)
    ok = bb > 0 and t >= 2 and r <= 2
    lines = [
        f"# R73 (wide-45), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        f"Rows {nr} (m {ym(rows[0][1])} .. {ym(rows[-1][1])}); flags per month "
        f"{min(n[m] for m in months)}-{max(n[m] for m in months)}; acf1 "
        f"{acf(b, months, 1):+.3f}.",
        "",
        f"**b {fmt(bb, 3)}, NW t {fmt(t)}, rank {r} of {1 + len(st)} IAAFT; R73 "
        f"{'PASS' if ok else 'FAIL'}.** IAAFT null: {spread(null_stats(st))}.",
    ]
    (RESULTS / "contraction-prevalence-monthly-r73.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main() -> None:  # pragma: no cover - needs the cache
    if FETCH:
        fetch()
        return
    if R73:
        run_r73()
        return
    vint = {c: load(hur_id(c)) for c in ECON}
    fl = gate_flags(vint)
    b, nflags = prevalence(fl)
    bfill, months = filled(b, GATE_FIRST, GATE_LAST)
    gap = [m for m in months if m not in b]
    dose = common(b)
    rets, rf = hh.load_rets(0)
    eu = hh.usd_excess(rets, rf)
    spec = Spec()
    rows = base_rows(eu, dose, spec)
    bv = np.array([b[m] for m in months if m in b])
    sd_b = float(bv.std(ddof=1))
    a1, a12 = acf(bfill, months, 1), acf(bfill, months, 12)
    iaaft_gates = a1 >= 0.8
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# W73 `contraction-prevalence-monthly` (wide-45), run {now} UTC"]
    lines += ["", "## Dry run (counts, acf, rho_k, regime line; no b or t)", ""]
    lag_all: dict[int, int] = {}
    lag_lines = []
    for c in ECON:
        ld = asknown_lags(vint[c], ASKNOWN_FIRST, GATE_LAST)
        for k, v in ld.items():
            lag_all[k] = lag_all.get(k, 0) + v
        lag_lines.append(f"{c} " + "/".join(f"{k}:{v}" for k, v in sorted(ld.items())))
    lines.append(
        "As-known lag m - L (months: count) over 2013-06 .. 2024-10, all economies: "
        + ", ".join(f"{k}: {v}" for k, v in sorted(lag_all.items()))
        + ". Per economy: "
        + "; ".join(lag_lines)
        + "."
    )
    mk = sorted({r[0] for r in rows})
    lines += [
        "",
        f"Gate months {len(months) - len(gap)} ({ym(months[0])} .. {ym(months[-1])}; B undefined "
        f"in {len(gap)}: {', '.join(ym(m) for m in gap) or 'none'}, filled forward for the "
        "surrogate and S grids only); rows "
        f"{len(rows)} market-months, {len(mk)} markets; rows per market: "
        + ", ".join(f"{i} {sum(1 for r in rows if r[0] == i)}" for i in MARKETS)
        + ".",
        "",
        "Flags per month (each January): "
        + ", ".join(f"{ym(m)[:4]} {nflags[m]}" for m in months if m % 12 == 0)
        + f"; first B month {ym(min(b))}.",
        "",
        f"B over the defined gate months: mean {bv.mean():.3f}, SD {sd_b:.3f}; on the filled "
        f"grid lag-1 acf {a1:+.3f}, "
        f"lag-12 acf {a12:+.3f}; |end - start| / SD {abs(bv[-1] - bv[0]) / sd_b:.2f}. "
        f"**IAAFT family {'gates (acf1 >= 0.8)' if iaaft_gates else 'shown only (acf1 < 0.8)'}.**",
        "",
        "Shifted placebo rows and echo rho_k (within): "
        + ", ".join(
            f"k {r.k}: {r.n} / {fmt(r.within)}" for r in panelnull.rho_table(rows, dose, SHIFTS)
        )
        + ".",
        "",
        f"Clean offsets (fixed lag): {all(clean_offset(k) for k in SHIFTS)} for k = "
        f"{SHIFTS[0]}..{SHIFTS[-1]}.",
    ]
    ybar = mean_by_month(rows, 2)
    ms = sorted(ybar)
    rflag = gatenull6.regime_flag(
        [date(m // 12, m % 12 + 1, 1) for m in ms], [b[m] for m in ms], [ybar[m] for m in ms], 1
    )
    lines += ["", gatenull6.dry_run_line("W73", rflag, 1), ""]
    if DRY:
        print("\n".join(lines))
        return

    bt, t, n = fit(rows, dose, spec)
    pl = [fit(rows, dose, spec, k) for k in SHIFTS]
    pt = [p[1] for p in pl]
    r_shift = rank_high(t, pt)
    st = [
        fit(rows, common(only(sd, b)), spec)[1] for sd in iaaft_doses(bfill, months, N_SURR, SEED)
    ]
    r_surr = rank_high(t, st)
    sx = s_doses(bfill, months, N_S, S_SEED)
    s_t = []
    for j in range(N_S):
        sd = dict(zip(months, sx[:, j].tolist(), strict=True))
        s_t.append(fit(rows, common(only(sd, b)), spec)[1])
    sa = np.array(s_t)
    s_q = s95(s_t)
    s_pct = 100.0 * float(np.mean(sa <= t))
    s_p2 = 100.0 * float(np.mean(np.abs(sa) >= 2))
    ok = passes(bt, t, r_shift, r_surr if iaaft_gates else None, s_q)
    lines += ["## Gate", ""]
    lines.append(
        f"**b {fmt(bt, 3)}% over twelve months per unit of B ({fmt(bt * sd_b, 3)}% per SD of B, "
        f"SD {sd_b:.3f}), DK t {fmt(t)}, rows {n}; rank {r_shift} of {1 + len(pt)} earlier-dose "
        f"calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates "
        f"({'gating' if iaaft_gates else 'shown'}); S null (1,000 shared-phase draws): true t at "
        f"percentile {s_pct:.1f}, P(|t| >= 2) {s_p2:.1f}%, 95% |t| {s_q:.2f}; gate "
        f"{'PASS' if ok else 'FAIL'}.**"
    )
    lines += [
        "",
        f"Earlier-dose null (k = 13..52 months): {spread(null_stats(pt))}.",
        f"IAAFT surrogate null (seed {SEED}): {spread(null_stats(st))}.",
        f"S null (seed {S_SEED}): {spread(null_stats(s_t))}.",
        "",
        "| k (months) | b | t | rows |",
        "|---:|---:|---:|---:|",
    ]
    for k, p in zip(SHIFTS, pl, strict=True):
        lines.append(f"| {k} | {fmt(p[0], 3)} | {fmt(p[1])} | {p[2]} |")
    lines.append("")

    def cell(rr: Sequence[Sequence[object]]) -> tuple[float, list[float], int]:
        r2 = [tuple(x) for x in rr]
        t0 = fit(r2, dose, spec)  # type: ignore[arg-type]
        return t0[1], [fit(r2, dose, spec, k)[1] for k in SHIFTS], t0[2]  # type: ignore[arg-type]

    lines += panelnull.diagnostic_block(rows, dose, SHIFTS, cell, window)
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", bt, t, n)]

    def g(name: str, ee: Mapping[str, Mapping[int, float]], dd: Dose, sp: Spec) -> None:
        cells.append((name, *fit(base_rows(ee, dd, sp), dd, sp)))

    for h, lg in ((3, 6), (6, 9)):
        sp = Spec(h=h, lags=lg)
        g(f"1/2. Horizon {h} months (DK {lg})", eu, dose, sp)
    ew = world_series(eu)
    dw = common(b, ("W",))
    spw = replace(spec, dummies=False)
    g("3. One world series (equal-weight), NW 18", ew, dw, spw)
    b6, _ = prevalence(gate_flags(vint, win=6))
    d6 = common(b6)
    g("4. Dose window 6 months", eu, d6, spec)
    bc, _ = prevalence(gate_flags(vint, stat=change))
    dc = common(bc)
    cells.append(
        (
            "5. Dose: mean 12-month change of u (pp; b per pp)",
            *fit(base_rows(eu, dc, spec), dc, spec),
        )
    )
    bf, _ = prevalence({c: fl[c] for c in FIXED12}, len(FIXED12))
    df = common(bf)
    g("6. Dose: the fixed 12 economies (all 12 needed)", eu, df, spec)
    bl, _ = prevalence({c: flags_fixed(vint[c][LATEST], 0, GATE_LAST) for c in ECON})
    dl = common(bl)
    g("7. Dose: vintage 2025-11-30, L = m - 4", eu, dl, spec)
    b3, _ = prevalence(gate_flags(vint, lag=3))
    d3 = common(b3)
    g("8. Dose: fixed-regime lag 3 months", eu, d3, spec)
    sp = Spec(m0=ASKNOWN_FIRST)
    g("9. As-known rows only (m >= 2013-06)", eu, dose, sp)
    for a, z in ((GATE_FIRST, HALF - 1), (HALF, GATE_LAST)):
        sp = Spec(m0=a, m1=z)
        g(f"10. m {ym(a)} .. {ym(z)}", eu, dose, sp)
    cells.append(("11. No controls", *fit(rows, dose, replace(spec, controls=False))))
    cells.append(
        ("12. No market dummies (constant)", *fit(rows, dose, replace(spec, dummies=False)))
    )
    wc12 = mean_by_month(rows, 3)
    cells.append(
        ("13. Plus the world 12-month excess as a control", *fit(rows, dose, spec, extra=wc12))
    )
    er = excess(rets)
    dr = relative_dose(fl, b)
    g("14. Relative variant: own flag - B, relative outcome (another claim)", er, dr, spec)
    lines += ["## Shown cells (not gating)", "", "| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {fmt(bb, 3)} | {fmt(tt)} | {nn} |")
    cm = [m for m in months if m in wc12]
    corr = float(np.corrcoef([b[m] for m in cm], [wc12[m] for m in cm])[0, 1])
    lines += [
        "",
        f"15. corr(B(m), world 12-month excess at m) {corr:+.2f} over {len(cm)} months; B mean "
        f"{bv.mean():.3f}, SD {sd_b:.3f}.",
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "contraction-prevalence-monthly.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"outcome months {ym(min(r[1] for r in rows) + 1)} .. {ym(max(r[1] for r in rows) + H)}")


if __name__ == "__main__":
    main()
