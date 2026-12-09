"""Lane patent-gate-1: gate W50 `patent-surge` (research/cards/patent-gate-1.md; rule pushed
before this script's first run).

Descriptive only: no strategy, no backtest. Nothing after 2025-10 is used. The cached files
(P8 graph CSVs per country of P8's patent release (P14 data), Ken French international country
returns) are
untrusted downloads: run with `python -I`.

Gate W50:  `uv run python -I research/lib/patentgate1.py`   (DRY=1: counts only)
Output:    research/results/patent-surge.md

The pure functions (parsing, growth, dose, rows, statistic, surrogates) are tested offline in
tests/test_patentgate1.py.
"""

from __future__ import annotations

import csv
import io
import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull2  # noqa: E402
import gatepower as gp  # noqa: E402
import p8resource2 as p8r2  # noqa: E402
from snaps import DATA_LONG4_FRENCH_PIN, PATENT_GRANTS, p8_copy, p8path  # noqa: E402
from wide25 import excess, mi, null_stats, parse_block, wsum, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
P8_DIR = p8path("patent-gate-1/<P8>/2026-12-02")
FRENCH_INTL = f"{DATA_LONG4_FRENCH_PIN}/F-F_International_Countries.zip"

MARKETS = {
    "AU": "Austrlia.Dat", "AT": "Austria.Dat", "BE": "Belgium.Dat", "CA": "Canada.Dat",
    "DK": "Denmark.Dat", "FI": "Finland.Dat", "FR": "France.Dat", "DE": "Germany.Dat",
    "HK": "HongKong.Dat", "IE": "Ireland.Dat", "IT": "Italy.Dat", "JP": "Japan.Dat",
    "MY": "Malaysia.Dat", "NL": "Nethrlnd.Dat", "NZ": "NewZland.Dat", "NO": "Norway.Dat",
    "SG": "Singapor.Dat", "ES": "Spain.Dat", "SE": "Sweden.Dat", "CH": "Swtzrlnd.Dat",
    "GB": "UK.Dat",
}  # fmt: skip

MIN_PREV = 100  # P(i, t - lag) must be at least this
T0, T1 = 1993, 2020  # signal years of the gate
SHIFTS = tuple(range(2, 14))  # 12 earlier-dose calendars, k years
N_SURR = 40
SEED = 5050
LAGS = 1

Counts = dict[str, dict[int, float]]
Dose = dict[str, dict[int, float]]
# (country, signal year t, y, c12, c36)
Row = tuple[str, int, float, float, float]


# --- parsing and dose ---


def parse_p8(text: str) -> dict[int, float]:
    """{year: value} from a P8 graph CSV (header `observation_date,<id>`); '.' or empty
    values are missing."""
    out: dict[int, float] = {}
    rd = csv.reader(io.StringIO(text))
    next(rd, None)
    for r in rd:
        if len(r) < 2 or not r[1].strip() or r[1].strip() == ".":
            continue
        out[int(r[0][:4])] = float(r[1])
    return out


def growth(p: Counts, lag: int = 1, min_prev: float = MIN_PREV) -> Dose:
    """g(i, t) = ln P(i, t) - ln P(i, t - lag), defined when P(i, t - lag) >= min_prev and
    P(i, t) >= 1."""
    out: Dose = {}
    for i, s in p.items():
        out[i] = {
            t: math.log(v) - math.log(s[t - lag])
            for t, v in s.items()
            if t - lag in s and s[t - lag] >= min_prev and v >= 1
        }
    return out


def demean(g: Dose) -> Dose:
    """D(i, t) = g(i, t) minus the mean of g(j, t) over the countries with g defined in t."""
    years = sorted({t for s in g.values() for t in s})
    mean = {}
    for t in years:
        v = [s[t] for s in g.values() if t in s]
        mean[t] = sum(v) / len(v)
    return {i: {t: v - mean[t] for t, v in s.items()} for i, s in g.items()}


# --- design ---


@dataclass(frozen=True)
class Spec:
    entry_month: int = 7  # outcome starts in this month of year t + entry_year
    entry_year: int = 1
    h: int = 12
    t0: int = T0
    t1: int = T1
    controls: bool = True
    dummies: bool = True
    lags: int = LAGS


def entry(t: int, spec: Spec) -> int:
    """Month index of the first outcome month for signal year t."""
    return mi(t + spec.entry_year, spec.entry_month)


def base_rows(e: Mapping[str, Mapping[int, float]], dose: Dose, spec: Spec) -> list[Row]:
    """(country, t, y, c12, c36) for every (i, t) with D(i, t) defined, t0 <= t <= t1, and every
    e(i, m) of the outcome (entry .. entry + h - 1) and of the controls (entry - 36 .. entry - 1)
    present."""
    out: list[Row] = []
    for i in sorted(dose):
        if i not in e:
            continue
        ei = e[i]
        for t in sorted(dose[i]):
            if not spec.t0 <= t <= spec.t1:
                continue
            m = entry(t, spec)
            y = wsum(ei, m, m + spec.h - 1)
            c12 = wsum(ei, m - 12, m - 1)
            c36 = wsum(ei, m - 36, m - 1)
            if any(math.isnan(v) for v in (y, c12, c36)):
                continue
            out.append((i, t, y, c12, c36))
    return out


def fit(rows: Sequence[Row], dose: Dose, spec: Spec, shift: int = 0) -> tuple[float, float, int]:
    """(b in % over the outcome per unit of dose, Driscoll-Kraay t by signal year, rows) of
    100 y ~ D(i, t - shift) [+ c12 + c36] [+ country dummies | + constant]; rows whose shifted
    dose is undefined are dropped."""
    keep = [r for r in rows if r[1] - shift in dose.get(r[0], {})]
    if len(keep) < 10:
        return math.nan, math.nan, len(keep)
    cs = sorted({r[0] for r in keep})
    ci = {c: j for j, c in enumerate(cs)}
    nc = 3 if spec.controls else 1
    nd = len(cs) if spec.dummies else 1
    x = np.zeros((len(keep), nc + nd))
    y = np.empty(len(keep))
    per = np.empty(len(keep), dtype=int)
    for n, (i, t, yy, c12, c36) in enumerate(keep):
        x[n, 0] = dose[i][t - shift]
        if spec.controls:
            x[n, 1:3] = (c12, c36)
        x[n, nc + (ci[i] if spec.dummies else 0)] = 1.0
        y[n] = 100.0 * yy
        per[n] = t
    b, tt = gp.dk_fit(x, y, per, spec.lags, 0)
    return b, tt, len(keep)


def fama_macbeth(rows: Sequence[Row], dose: Dose) -> tuple[float, float, int]:
    """Mean over signal years of the cross-sectional slope of 100 y on D (with a constant), its
    t (SD / sqrt(years)), and the number of years with at least 5 rows."""
    by: dict[int, list[tuple[float, float]]] = {}
    for i, t, yy, _, _ in rows:
        by.setdefault(t, []).append((dose[i][t], 100.0 * yy))
    sl = []
    for _, v in sorted(by.items()):
        if len(v) < 5:
            continue
        a = np.array(v)
        xc = a[:, 0] - a[:, 0].mean()
        sl.append(float(xc @ (a[:, 1] - a[:, 1].mean()) / (xc @ xc)))
    s = np.array(sl)
    return float(s.mean()), float(s.mean() / (s.std(ddof=1) / math.sqrt(len(s)))), len(s)


def surrogates(dose: Dose, m: int = N_SURR, seed: int = SEED) -> list[Dose]:
    """m surrogate doses: each country's dose over its own defined years (in time order)
    replaced by an IAAFT surrogate (same values, same amplitude spectrum); one generator,
    countries in sorted order."""
    rng = np.random.default_rng(seed)
    out: list[Dose] = [{} for _ in range(m)]
    for i in sorted(dose):
        yrs = sorted(dose[i])
        if not yrs:
            for j in range(m):
                out[j][i] = {}
            continue
        x = np.array([dose[i][t] for t in yrs])
        s = gatenull2.iaaft_surrogates(rng, x, m) if len(x) >= 4 else np.tile(x, (m, 1)).T
        for j in range(m):
            out[j][i] = dict(zip(yrs, s[:, j].tolist(), strict=True))
    return out


def pooled_acf(dose: Dose, lag: int) -> float:
    """Pooled lag-`lag` autocorrelation of D within country (each country demeaned)."""
    num = den = 0.0
    for s in dose.values():
        if len(s) < 3:
            continue
        mu = sum(s.values()) / len(s)
        num += sum((s[t] - mu) * (s[t - lag] - mu) for t in s if t - lag in s)
        den += sum((v - mu) ** 2 for v in s.values())
    return num / den


def rank_high(true: float, others: Sequence[float]) -> int:
    return 1 + sum(o > true for o in others if not math.isnan(o))


def passes(b: float, t: float, r_shift: int, r_surr: int) -> bool:
    """The card's gate: b > 0, t >= 2, rank 1 of 13 shifted, rank <= 2 of 41 surrogates."""
    return b > 0 and t >= 2 and r_shift == 1 and r_surr <= 2


# --- run ---


def cache() -> Path:
    return Path(os.environ.get("GRIMSTRADE_CACHE", "~/data/grimstrade")).expanduser()


def load_counts() -> Counts:
    """P8 copies (quarantined: reproduction of W50 only, p8-resource-2; no open copy yet)."""
    p8r2.require_p8("utility patent grants")
    d = cache() / P8_DIR
    return {c: parse_p8((d / f"{p8_copy(PATENT_GRANTS, c=c)}.csv").read_text()) for c in MARKETS}


def load_rets(block: int = 0) -> dict[str, dict[int, float]]:
    with zipfile.ZipFile(cache() / FRENCH_INTL) as z:
        return {c: parse_block(z.read(f).decode("latin-1"), block) for c, f in MARKETS.items()}


def fmt(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def spread(ns: Mapping[str, float]) -> str:
    return (
        f"SD {ns['sd']:.2f}, share |t| >= 2 {ns['share2']:.0%}, 5/50/95% {ns['q05']:+.2f} / "
        f"{ns['q50']:+.2f} / {ns['q95']:+.2f}, extremes {ns['min']:+.2f} / {ns['max']:+.2f}"
    )


def main() -> None:  # pragma: no cover - needs the cache
    counts = load_counts()
    dose = demean(growth(counts))
    e = excess(load_rets(0))
    spec = Spec()
    rows = base_rows(e, dose, spec)
    sd_d = float(np.std([dose[r[0]][r[1]] for r in rows], ddof=1))
    lines = [f"# W50 `patent-surge` (patent-gate-1), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"]
    lines += ["", "## Counts (dry run)", ""]
    lines.append("| Market | count years | dose years (P(t-1) >= 100) | rows | first-last row t |")
    lines.append("|---|---:|---:|---:|---|")
    for c in MARKETS:
        rr = [r[1] for r in rows if r[0] == c]
        span = f"{min(rr)}-{max(rr)}" if rr else "-"
        lines.append(f"| {c} | {len(counts[c])} | {len(dose[c])} | {len(rr)} | {span} |")
    lines.append("")
    lines.append(
        f"Rows {len(rows)} (signal years {min(r[1] for r in rows)} .. {max(r[1] for r in rows)}, "
        f"outcomes {ym(entry(min(r[1] for r in rows), spec))} .. "
        f"{ym(entry(max(r[1] for r in rows), spec) + 11)}); SD of D over rows {sd_d:.3f}; pooled "
        f"acf of D lag 1 {pooled_acf(dose, 1):+.3f}, lag 2 {pooled_acf(dose, 2):+.3f}."
    )
    lines.append("")
    lines.append(
        "Rows per earlier-dose shift k: "
        + ", ".join(f"k {k}: {sum(1 for r in rows if r[1] - k in dose[r[0]])}" for k in SHIFTS)
        + "."
    )
    lines.append("")
    if DRY:
        print("\n".join(lines))
        return

    b, t, n = fit(rows, dose, spec)
    pl = [fit(rows, dose, spec, k) for k in SHIFTS]
    pt = [p[1] for p in pl]
    r_shift = rank_high(t, pt)
    st = [fit(rows, s, spec)[1] for s in surrogates(dose)]
    r_surr = rank_high(t, st)
    ok = passes(b, t, r_shift, r_surr)
    lines += ["## Gate", ""]
    lines.append(
        f"**b {fmt(b, 3)}% over twelve months per unit of D ({fmt(b * sd_d, 3)}% per SD of D, "
        f"SD {sd_d:.3f}), DK t {fmt(t)}, rows {n}; rank {r_shift} of {1 + len(pt)} earlier-dose "
        f"calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates; gate "
        f"{'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(f"Earlier-dose null (k = 2..13 years): {spread(null_stats(pt))}.")
    lines.append(f"IAAFT surrogate null (seed {SEED}): {spread(null_stats(st))}.")
    lines += ["", "| k (years) | b | t | rows |", "|---:|---:|---:|---:|"]
    for k, p in zip(SHIFTS, pl, strict=True):
        lines.append(f"| {k} | {fmt(p[0], 3)} | {fmt(p[1])} | {p[2]} |")
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, n)]
    sp = Spec(entry_month=1, entry_year=2)
    cells.append(
        ("Usable from 1 January t+2 (Jan-Dec t+2)", *fit(base_rows(e, dose, sp), dose, sp))
    )
    d3 = demean(growth(counts, lag=3))
    sp = Spec(t0=1995)
    cells.append(("Three-year growth, t 1995-2020", *fit(base_rows(e, d3, sp), d3, sp)))
    sp = Spec(controls=False)
    cells.append(("No controls", *fit(rows, dose, sp)))
    sp = Spec(dummies=False)
    cells.append(("No country dummies (constant)", *fit(rows, dose, sp)))
    for a, z in ((1993, 2006), (2007, 2020)):
        sp = Spec(t0=a, t1=z)
        cells.append((f"Signal years {a}-{z}", *fit(base_rows(e, dose, sp), dose, sp)))
    el = excess(load_rets(1))
    cells.append(("Local-currency returns", *fit(base_rows(el, dose, spec), dose, spec)))
    fb, ft, fy = fama_macbeth(rows, dose)
    lines += ["## Shown cells (not gating)", ""]
    lines += ["| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {fmt(bb, 3)} | {fmt(tt)} | {nn} |")
    lines.append(f"| Fama-MacBeth (yearly slope, constant only; n = years) | {fmt(fb, 3)} | "
                 f"{fmt(ft)} | {fy} |")  # fmt: skip
    lines.append("")
    if ok:
        lines += ["## Drop one (pass only)", "", "| Dropped | b | t |", "|---|---:|---:|"]
        for c in MARKETS:
            sub = [r for r in rows if r[0] != c]
            lines.append(f"| {c} | {fmt(fit(sub, dose, spec)[0], 3)} | "
                         f"{fmt(fit(sub, dose, spec)[1])} |")  # fmt: skip
        for yr in range(T0, T1 + 1):
            sub = [r for r in rows if r[1] != yr]
            bb, tt, _ = fit(sub, dose, spec)
            lines.append(f"| year {yr} | {fmt(bb, 3)} | {fmt(tt)} |")
        lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "patent-surge.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
