"""Lane hh-credit-1: gate W53 `hh-credit` (research/cards/hh-credit-1.md; rule pushed before
this script's first run).

Does a country's market lag its peers over the twelve months after its households borrowed
faster than theirs? Dose: three-year change of BIS household credit to GDP (P8 copy,
`snaps.BIS_HH_CREDIT`), as known at the end of decision quarter d (P8 vintages from 2016Q2;
before that the first vintage 2016-06-06 with L = d - 3), demeaned across markets by quarter.
Outcome: the country's French USD market minus the other markets' mean, twelve months after d.

Descriptive only: no strategy, no backtest. Nothing after 2025-10 is used. The cached files are
untrusted downloads: run with `python -I`.

    FETCH=1 uv run python -I research/lib/hhcredit1.py  # P8 vintages -> cache (2.5 s apart)
    DRY=1 uv run python -I research/lib/hhcredit1.py    # counts, acf, rows per shift only
    uv run python -I research/lib/hhcredit1.py          # the one real run -> results/hh-credit.md

Pure functions (parsing, dose, rows, statistic, surrogates) are tested offline in
tests/test_hhcredit1.py.
"""

from __future__ import annotations

import calendar
import csv
import io
import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull2  # noqa: E402
import gatepower as gp  # noqa: E402
import p8resource2 as p8r2  # noqa: E402
from snaps import (  # noqa: E402
    BIS_HH_CREDIT,
    DATA_LONG4_FRENCH_PIN,
    FRENCH_PIN,
    p8_guard,
    p8_series,
    p8path,  # noqa: E402
)
from wide25 import excess, mi, null_stats, parse_block, wsum, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
FETCH = bool(os.environ.get("FETCH"))
P8V_DIR = p8path("hh-credit-1/<P8V>/2026-12-02")
FRENCH_INTL = f"{DATA_LONG4_FRENCH_PIN}/F-F_International_Countries.zip"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
URL = "https://p8.invalid/vintages.csv?id={ids}&vintage_date={dates}"
BATCH = 12  # P8 vintage CSV returns at most 12 series per request (wide-32)

# The 20 French markets with credit rows (Malaysia left out: returns end 2001-10, credit
# starts 2006) plus the US (French US factors).
FRENCH = {
    "AU": "Austrlia.Dat", "AT": "Austria.Dat", "BE": "Belgium.Dat", "CA": "Canada.Dat",
    "DK": "Denmark.Dat", "FI": "Finland.Dat", "FR": "France.Dat", "DE": "Germany.Dat",
    "HK": "HongKong.Dat", "IE": "Ireland.Dat", "IT": "Italy.Dat", "JP": "Japan.Dat",
    "NL": "Nethrlnd.Dat", "NZ": "NewZland.Dat", "NO": "Norway.Dat", "SG": "Singapor.Dat",
    "ES": "Spain.Dat", "SE": "Sweden.Dat", "CH": "Swtzrlnd.Dat",
    "GB": "UK.Dat",
}  # fmt: skip
MARKETS = (*FRENCH, "US")

LAST_MONTH = mi(2025, 10)
FIRST_VINTAGE = "2016-06-06"
LATEST = "2025-11-30"
FALLBACK_LAG = 3  # quarters, before the first vintage
USUAL_LAG = 2  # quarters, latest-vintage cell
WINDOW = 12  # quarters: three-year change
H = 12  # outcome months
LAGS = 6  # Driscoll-Kraay lags (quarters)
SHIFTS = tuple(range(13, 53))  # 40 earlier-dose calendars, k quarters
N_SURR = 40
SEED = 5353

Series = dict[int, float]  # quarter index -> value
Dose = dict[str, dict[int, float]]  # market -> decision quarter -> dose
Row = tuple[str, int, float, float, float]  # (market, d, y, c12, c36)


def qi(y: int, q: int) -> int:
    """Quarter index y * 4 + q - 1 (q = 1..4)."""
    return y * 4 + q - 1


def qs(d: int) -> str:
    return f"{d // 4}Q{d % 4 + 1}"


def qend_month(d: int) -> int:
    """Month index (wide25.mi) of quarter d's last month."""
    return d * 3 + 2


def qend_date(d: int) -> str:
    y, m = d // 4, (d % 4) * 3 + 3
    return f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"


FIRST_D = qi(2016, 2)  # first decision quarter with an as-known vintage
LAST_D = qi(2025, 3)  # last quarter-end vintage (dose series end)
ROW_FIRST, ROW_LAST = qi(1978, 1), qi(2024, 3)
GFC = (qi(2007, 1), qi(2010, 3))  # outcome window overlaps 2008-01 .. 2010-12
HALF = qi(2001, 1)


# --- parsing ---


def _quarter(date: str) -> int:
    y, m = int(date[:4]), int(date[5:7])
    return qi(y, (m - 1) // 3 + 1)


def parse_p8(text: str) -> Series:
    """{quarter: value} from a P8's graph CSV (dates are the quarter's first day)."""
    out: Series = {}
    rd = csv.reader(io.StringIO(text))
    next(rd, None)
    for r in rd:
        if len(r) >= 2 and r[1].strip() not in ("", "."):
            out[_quarter(r[0])] = float(r[1])
    return out


def parse_vintages(text: str) -> dict[str, Series]:
    """P8 vintage CSV with columns <ID>_yyyymmdd -> {yyyy-mm-dd: {quarter: value}}."""
    rows = list(csv.reader(io.StringIO(text)))
    out: dict[str, Series] = {}
    for j, name in enumerate(rows[0][1:], start=1):
        tag = name.rsplit("_", 1)[-1]
        col: Series = {}
        for r in rows[1:]:
            if len(r) > j and r[j].strip() not in ("", "."):
                col[_quarter(r[0])] = float(r[j])
        out[f"{tag[:4]}-{tag[4:6]}-{tag[6:8]}"] = col
    return out


def parse_factors(text: str, last: int = LAST_MONTH) -> tuple[dict[int, float], dict[int, float]]:
    """(Mkt-RF, RF) monthly, decimal, from the French factors CSV, months <= last."""
    mkt: dict[int, float] = {}
    rf: dict[int, float] = {}
    for line in io.StringIO(text):
        p = [x.strip() for x in line.strip().split(",")]
        if mkt and "Annual" in line:
            break
        if len(p) == 5 and len(p[0]) == 6 and p[0].isdigit():
            k = mi(int(p[0][:4]), int(p[0][4:]))
            if k <= last:
                mkt[k] = float(p[1]) / 100.0
                rf[k] = float(p[4]) / 100.0
    return mkt, rf


# --- dose ---


def change(s: Mapping[int, float], last: int, window: int = WINDOW) -> float | None:
    """HH(last) - HH(last - window), both from one vintage s."""
    if last in s and last - window in s:
        return s[last] - s[last - window]
    return None


def dose_asknown(
    vint: Mapping[str, Mapping[int, float]], first: Mapping[int, float], d0: int, d1: int
) -> dict[int, float]:
    """x(d) for d0 <= d <= d1: from FIRST_D on, the vintage of the last day of d at its last
    quarter; before, the first vintage at L = d - FALLBACK_LAG."""
    out: dict[int, float] = {}
    for d in range(d0, d1 + 1):
        if d >= FIRST_D:
            s = vint.get(qend_date(d))
            v = change(s, max(s)) if s else None
        else:
            last = d - FALLBACK_LAG
            v = change(first, last) if first and last <= max(first) else None
        if v is not None:
            out[d] = v
    return out


def dose_fixed(s: Mapping[int, float], d0: int, d1: int, lag: int = USUAL_LAG) -> dict[int, float]:
    """x(d) from one vintage with L = d - lag for every d."""
    out: dict[int, float] = {}
    for d in range(d0, d1 + 1):
        v = change(s, d - lag)
        if v is not None:
            out[d] = v
    return out


def demean(x: Mapping[str, Mapping[int, float]]) -> Dose:
    """D(i, d) = x(i, d) minus the mean of x(j, d) over the markets with x defined at d."""
    qs_ = sorted({d for s in x.values() for d in s})
    mean = {}
    for d in qs_:
        v = [s[d] for s in x.values() if d in s]
        mean[d] = sum(v) / len(v)
    return {i: {d: v - mean[d] for d, v in s.items()} for i, s in x.items()}


# --- design ---


@dataclass(frozen=True)
class Spec:
    d0: int = ROW_FIRST
    d1: int = ROW_LAST
    controls: bool = True
    dummies: bool = True
    lags: int = LAGS
    drop: tuple[int, int] | None = None  # decision quarters dropped (inclusive)


def base_rows(e: Mapping[str, Mapping[int, float]], dose: Dose, spec: Spec) -> list[Row]:
    """(market, d, y, c12, c36) for every (i, d) with D(i, d) defined, d0 <= d <= d1, not in
    `drop`, and every month of the outcome (me+1 .. me+12) and controls (me-35 .. me) present."""
    out: list[Row] = []
    for i in sorted(dose):
        if i not in e:
            continue
        ei = e[i]
        for d in sorted(dose[i]):
            if not spec.d0 <= d <= spec.d1:
                continue
            if spec.drop and spec.drop[0] <= d <= spec.drop[1]:
                continue
            m = qend_month(d)
            y = wsum(ei, m + 1, m + H)
            c12 = wsum(ei, m - 11, m)
            c36 = wsum(ei, m - 35, m)
            if any(math.isnan(v) for v in (y, c12, c36)):
                continue
            out.append((i, d, y, c12, c36))
    return out


def fit(rows: Sequence[Row], dose: Dose, spec: Spec, shift: int = 0) -> tuple[float, float, int]:
    """(b in % over twelve months per pp of D, Driscoll-Kraay t by decision quarter, rows) of
    100 y ~ D(i, d - shift) [+ c12 + c36] [+ market dummies | + constant]; rows whose shifted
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
    for n, (i, d, yy, c12, c36) in enumerate(keep):
        x[n, 0] = dose[i][d - shift]
        if spec.controls:
            x[n, 1:3] = (c12, c36)
        x[n, nc + (ci[i] if spec.dummies else 0)] = 1.0
        y[n] = 100.0 * yy
        per[n] = d
    b, tt = gp.dk_fit(x, y, per, spec.lags, 0)
    return b, tt, len(keep)


def fama_macbeth(rows: Sequence[Row], dose: Dose, lags: int = 4) -> tuple[float, float, int]:
    """Mean over decision quarters (>= 5 rows) of the cross-sectional slope of 100 y on D
    (constant), its Newey-West (Bartlett, `lags`) t, and the number of quarters."""
    by: dict[int, list[tuple[float, float]]] = {}
    for i, d, yy, _, _ in rows:
        by.setdefault(d, []).append((dose[i][d], 100.0 * yy))
    sl = []
    for _, v in sorted(by.items()):
        if len(v) < 5:
            continue
        a = np.array(v)
        xc = a[:, 0] - a[:, 0].mean()
        if xc @ xc > 0:
            sl.append(float(xc @ (a[:, 1] - a[:, 1].mean()) / (xc @ xc)))
    s = np.array(sl)
    u = s - s.mean()
    n = len(s)
    var = float(u @ u) / n
    for lag in range(1, lags + 1):
        var += 2 * (1 - lag / (lags + 1)) * float(u[lag:] @ u[:-lag]) / n
    return float(s.mean()), float(s.mean() / math.sqrt(var / n)), n


def surrogates(dose: Dose, m: int = N_SURR, seed: int = SEED) -> list[Dose]:
    """m surrogate doses: each market's D over its own defined quarters (time order) replaced
    by an IAAFT surrogate; one generator, markets in sorted order; not re-demeaned."""
    rng = np.random.default_rng(seed)
    out: list[Dose] = [{} for _ in range(m)]
    for i in sorted(dose):
        ds = sorted(dose[i])
        if len(ds) < 4:
            for j in range(m):
                out[j][i] = dict(dose[i])
            continue
        x = np.array([dose[i][d] for d in ds])
        s = gatenull2.iaaft_surrogates(rng, x, m)
        for j in range(m):
            out[j][i] = dict(zip(ds, s[:, j].tolist(), strict=True))
    return out


def pooled_acf(dose: Dose, lag: int = 1) -> float:
    """Pooled lag-`lag` autocorrelation of D within market (each market demeaned)."""
    num = den = 0.0
    for s in dose.values():
        if len(s) < 3:
            continue
        mu = sum(s.values()) / len(s)
        num += sum((s[d] - mu) * (s[d - lag] - mu) for d in s if d - lag in s)
        den += sum((v - mu) ** 2 for v in s.values())
    return num / den


def rank_low(true: float, others: Sequence[float]) -> int:
    """Rank of -t among -t's: 1 + number of placebo t strictly below the true t."""
    return 1 + sum(o < true for o in others if not math.isnan(o))


def passes(b: float, t: float, r_shift: int, r_surr: int) -> bool:
    """The card's gate: b < 0, t <= -2, -t among the 2 highest of 41 in both families."""
    return b < 0 and t <= -2 and r_shift <= 2 and r_surr <= 2


def usd_excess(rets: Mapping[str, Mapping[int, float]], rf: Mapping[int, float]) -> Dose:
    """ln(1 + r) - ln(1 + RF) per market-month (shown cell, not relative)."""
    return {
        c: {k: math.log1p(v) - math.log1p(rf[k]) for k, v in s.items() if k in rf}
        for c, s in rets.items()
    }


# --- cache and run ---


def cache() -> Path:
    return Path(os.environ.get("GRIMSTRADE_CACHE", "~/data/grimstrade")).expanduser()


def sid(c: str) -> str:
    """P8's own id of market `c`'s series (file names of the P8 copies; private registry)."""
    return p8_series(BIS_HH_CREDIT, c)


def vintage_dates() -> list[str]:
    return [FIRST_VINTAGE] + [qend_date(d) for d in range(FIRST_D, LAST_D + 1)] + [LATEST]


def fetch() -> None:  # pragma: no cover - network
    import subprocess
    import time

    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(URL)

    out = cache() / P8V_DIR
    out.mkdir(parents=True, exist_ok=True)
    dates = vintage_dates()
    for c in MARKETS:
        for k in range(0, len(dates), BATCH):
            chunk = dates[k : k + BATCH]
            path = out / f"{sid(c)}_{chunk[0]}_{chunk[-1]}.csv"
            if path.exists():
                continue
            url = URL.format(ids=",".join([sid(c)] * len(chunk)), dates=",".join(chunk))
            subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", str(path), url], check=True)
            print(path.name, path.stat().st_size, flush=True)
            time.sleep(2.5)


def load_vintages() -> dict[str, dict[str, Series]]:  # pragma: no cover - needs the cache
    p8_guard(P8V_DIR, "W53")  # P8-origin: reproduction of W53 only (p8-slip-2)
    out: dict[str, dict[str, Series]] = {}
    for c in MARKETS:
        v: dict[str, Series] = {}
        for p in sorted((cache() / P8V_DIR).glob(f"{sid(c)}_*.csv")):
            v.update(parse_vintages(p.read_text()))
        out[c] = v
    return out


def load_open() -> dict[str, Series]:  # pragma: no cover - needs the cache
    """Household credit to GDP per market from the BIS total credit bulk file (open copy, one
    current vintage; p8-resource-2). A dose built from it is a latest-vintage dose, not W53's
    as-known dose. Cite the BIS."""
    return p8r2.load_open("hh", MARKETS)


def load_rets(block: int = 0) -> tuple[dict[str, dict[int, float]], dict[int, float]]:
    """({market: {month: decimal return}}, RF): French block (0 USD, 1 local); the US is
    Mkt-RF + RF from the US factors in both."""
    with zipfile.ZipFile(cache() / FRENCH_INTL) as z:
        rets = {c: parse_block(z.read(f).decode("latin-1"), block) for c, f in FRENCH.items()}
    with zipfile.ZipFile(cache() / FACTORS) as z:
        name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        mkt, rf = parse_factors(z.read(name).decode("latin-1"))
    rets["US"] = {k: v + rf[k] for k, v in mkt.items()}
    return rets, rf


def fmt(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def spread(ns: Mapping[str, float]) -> str:
    return (
        f"SD {ns['sd']:.2f}, share |t| >= 2 {ns['share2']:.0%}, 5/50/95% {ns['q05']:+.2f} / "
        f"{ns['q50']:+.2f} / {ns['q95']:+.2f}, extremes {ns['min']:+.2f} / {ns['max']:+.2f}"
    )


def main() -> None:  # pragma: no cover - needs the cache
    if FETCH:
        fetch()
        return
    vint = load_vintages()
    x = {}
    lags_seen: dict[int, int] = {}
    for c in MARKETS:
        v = vint[c]
        x[c] = dose_asknown(v, v[FIRST_VINTAGE], 0, LAST_D)
        for d in range(FIRST_D, LAST_D + 1):
            s = v.get(qend_date(d))
            if s:
                lags_seen[d - max(s)] = lags_seen.get(d - max(s), 0) + 1
    dose = demean(x)
    rets, rf = load_rets(0)
    e = excess(rets)
    spec = Spec()
    rows = base_rows(e, dose, spec)
    sd_d = float(np.std([dose[r[0]][r[1]] for r in rows], ddof=1))
    lines = [f"# W53 `hh-credit` (hh-credit-1), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"]
    lines += ["", "## Counts (dry run)", ""]
    lines.append(
        "Vintage lag d - L over market-quarters 2016Q2 .. 2025Q3: "
        + ", ".join(f"{k} quarters: {n}" for k, n in sorted(lags_seen.items()))
        + "."
    )
    fv = {c: vint[c][FIRST_VINTAGE] for c in MARKETS}
    lines += ["", "| Market | first-vintage quarters | dose quarters | rows | first-last row d |"]
    lines.append("|---|---|---:|---:|---|")
    for c in MARKETS:
        rr = [r[1] for r in rows if r[0] == c]
        span = f"{qs(min(rr))}-{qs(max(rr))}" if rr else "-"
        f = fv[c]
        fs = f"{qs(min(f))}-{qs(max(f))}" if f else "-"
        lines.append(f"| {c} | {fs} | {len(dose[c])} | {len(rr)} | {span} |")
    asknown = sum(1 for r in rows if r[1] >= FIRST_D)
    lines += [
        "",
        f"Rows {len(rows)} (d {qs(min(r[1] for r in rows))} .. {qs(max(r[1] for r in rows))}; "
        f"{asknown} as-known, {len(rows) - asknown} from the lagged first vintage); SD of D over "
        f"rows {sd_d:.3f} pp; pooled acf of D lag 1 {pooled_acf(dose, 1):+.3f}, lag 4 "
        f"{pooled_acf(dose, 4):+.3f}.",
        "",
        "Rows per earlier-dose shift k: "
        + ", ".join(f"k {k}: {sum(1 for r in rows if r[1] - k in dose[r[0]])}" for k in SHIFTS)
        + ".",
        "",
    ]
    if DRY:
        print("\n".join(lines))
        return

    b, t, n = fit(rows, dose, spec)
    pl = [fit(rows, dose, spec, k) for k in SHIFTS]
    pt = [p[1] for p in pl]
    r_shift = rank_low(t, pt)
    st = [fit(rows, s, spec)[1] for s in surrogates(dose)]
    r_surr = rank_low(t, st)
    ok = passes(b, t, r_shift, r_surr)
    lines += ["## Gate", ""]
    lines.append(
        f"**b {fmt(b, 3)}% over twelve months per pp of D ({fmt(b * sd_d, 3)}% per SD of D, "
        f"SD {sd_d:.2f} pp), DK t {fmt(t)}, rows {n}; -t rank {r_shift} of {1 + len(pt)} "
        f"earlier-dose calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates; gate "
        f"{'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(f"Earlier-dose null (k = 13..52 quarters): {spread(null_stats(pt))}.")
    lines.append(f"IAAFT surrogate null (seed {SEED}): {spread(null_stats(st))}.")
    lines += ["", "| k (quarters) | b | t | rows |", "|---:|---:|---:|---:|"]
    for k, p in zip(SHIFTS, pl, strict=True):
        lines.append(f"| {k} | {fmt(p[0], 3)} | {fmt(p[1])} | {p[2]} |")
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, n)]
    sp = Spec(drop=GFC)
    cells.append(
        ("Without rows whose outcome overlaps 2008-2010 (d 2007Q1-2010Q3)",
         *fit(base_rows(e, dose, sp), dose, sp))
    )  # fmt: skip
    sp = Spec(d0=FIRST_D)
    cells.append(("As-known rows only (d 2016Q2-2024Q3)", *fit(base_rows(e, dose, sp), dose, sp)))
    xl = {c: dose_fixed(vint[c][LATEST], 0, LAST_D) for c in MARKETS}
    dl = demean(xl)
    cells.append(
        ("Latest-vintage dose (2025-11-30), L = d - 2", *fit(base_rows(e, dl, spec), dl, spec))
    )
    el = excess(load_rets(1)[0])
    cells.append(("Local-currency returns", *fit(base_rows(el, dose, spec), dose, spec)))
    eu = usd_excess(rets, rf)
    cells.append(("USD excess over US bill (not relative)", *fit(base_rows(eu, dose, spec), dose,
                                                                  spec)))  # fmt: skip
    cells.append(("No controls", *fit(rows, dose, replace(spec, controls=False))))
    cells.append(("No market dummies (constant)", *fit(rows, dose, replace(spec, dummies=False))))
    for a, z in ((ROW_FIRST, HALF - 1), (HALF, ROW_LAST)):
        sp = Spec(d0=a, d1=z)
        cells.append((f"d {qs(a)}-{qs(z)}", *fit(base_rows(e, dose, sp), dose, sp)))
    fb, ft, fq = fama_macbeth(rows, dose)
    lines += ["## Shown cells (not gating)", ""]
    lines += ["| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {fmt(bb, 3)} | {fmt(tt)} | {nn} |")
    lines.append(
        f"| Fama-MacBeth (quarterly slope, constant only, NW 4; n = quarters) | {fmt(fb, 3)} | "
        f"{fmt(ft)} | {fq} |"
    )
    lines.append("")
    if ok:
        lines += ["## Drop one (pass only)", "", "| Dropped | b | t |", "|---|---:|---:|"]
        for c in MARKETS:
            sub = [r for r in rows if r[0] != c]
            bb, tt, _ = fit(sub, dose, spec)
            lines.append(f"| {c} | {fmt(bb, 3)} | {fmt(tt)} |")
        for yr in range(ROW_FIRST // 4, ROW_LAST // 4 + 1):
            sub = [r for r in rows if r[1] // 4 != yr]
            bb, tt, _ = fit(sub, dose, spec)
            lines.append(f"| year {yr} | {fmt(bb, 3)} | {fmt(tt)} |")
        lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "hh-credit.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"outcome months {ym(qend_month(ROW_FIRST) + 1)} .. {ym(qend_month(ROW_LAST) + H)}")


if __name__ == "__main__":
    main()
