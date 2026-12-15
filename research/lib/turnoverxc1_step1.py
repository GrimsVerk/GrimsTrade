"""turnover-xc-1 step 1: coverage, as-known dating, dose persistence and analytic power.

Reads only the cached World Bank API files (`turnoverxc1_fetch.py`) and, from the JKP country
market file, the `location` and `date` columns of rows that carry a return (the return value
itself is never parsed). Prints statistics only: no raw data row is printed or written.
No outcome (return) statistic is computed anywhere in this file.

    python3 research/lib/turnoverxc1_step1.py > <scratch>/turnover-xc-1-step1.txt
"""

from __future__ import annotations

import csv
import io
import json
import math
import statistics as st
import zipfile
from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path

from snaps import DW3_JKP_PIN
from turnoverxc1_fetch import cache_root

Panel = dict[str, dict[int, float]]  # market (ISO3) -> year -> turnover ratio (%)

JKP_PIN = f"{DW3_JKP_PIN}/all_countries_mkt_monthly_vw_cap.zip"
LOOKBACK = 5  # trailing years for the dose's own past mean
LAG = 2  # dose year t against the return of year t + LAG (R106's timing)
FIRST_DOSE, LAST_RET = 1990, 2025


def phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def z_bar(m: int) -> float:
    """One-sided z of p = 0.10 / m (bisection on the normal tail)."""
    p = 0.10 / m
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - phi(mid) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def power(ir: float, n_eff: float, z: float) -> float:
    """triage-2/3 analytic power: Phi(IR sqrt(N_eff) / 1.08 - z)."""
    return phi(ir * math.sqrt(max(n_eff, 0.0)) / 1.08 - z)


# --- readers ---


def read_indicator(path: Path) -> Panel:
    """`/country/all/indicator/...` json -> panel (aggregates dropped: ISO3 empty)."""
    j = json.loads(path.read_text())
    out: Panel = defaultdict(dict)
    for r in j[1] or []:
        iso3 = r.get("countryiso3code") or ""
        if r["value"] is None or len(iso3) != 3:
            continue
        out[iso3][int(r["date"])] = float(r["value"])
    return dict(out)


def read_archive(path: Path) -> Panel:
    """`/sources/57/...` json -> panel."""
    j = json.loads(path.read_text())
    src = j.get("source") or {}
    data = src.get("data", []) if isinstance(src, dict) else src[0].get("data", [])
    out: Panel = defaultdict(dict)
    for r in data:
        if r["value"] is None:
            continue
        v = {x["concept"]: x["id"] for x in r["variable"]}
        out[v["Country"]][int(v["Time"][2:])] = float(r["value"])
    return dict(out)


def jkp_years(root: Path) -> dict[str, set[int]]:
    """Market (ISO3, upper case) -> calendar years with 12 monthly returns present."""
    months: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    with zipfile.ZipFile(root / JKP_PIN) as z, z.open(z.namelist()[0]) as f:
        for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8")):
            if row["ret"] and row["freq"] == "monthly":
                months[row["location"].upper()][int(row["date"][:4])] += 1
    return {m: {y for y, n in ys.items() if n == 12} for m, ys in months.items()}


# --- dose ---


def dose(series: Mapping[int, float], t: int) -> float | None:
    """log TR_t minus the mean of log TR over t-5..t-1 (all five needed); past values only."""
    need = [t, *range(t - LOOKBACK, t)]
    if any(series.get(y) is None or series[y] <= 0 for y in need):
        return None
    past = st.fmean(math.log(series[y]) for y in range(t - LOOKBACK, t))
    return math.log(series[t]) - past


def year_demean(d: Panel) -> Panel:
    by_year: dict[int, list[float]] = defaultdict(list)
    for s in d.values():
        for y, v in s.items():
            by_year[y].append(v)
    mu = {y: st.fmean(v) for y, v in by_year.items()}
    return {m: {y: v - mu[y] for y, v in s.items()} for m, s in d.items()}


def pooled_acf1(d: Panel) -> float:
    num = den = 0.0
    for s in d.values():
        ys = sorted(s)
        if len(ys) < 3:
            continue
        mu = st.fmean(s.values())
        den += sum((s[y] - mu) ** 2 for y in ys)
        num += sum((s[y] - mu) * (s[y + 1] - mu) for y in ys if y + 1 in s)
    return num / den if den else float("nan")


def mean_pair_corr(d: Panel, min_overlap: int = 10) -> tuple[float, int]:
    ms = sorted(d)
    cs: list[float] = []
    for i, a in enumerate(ms):
        for b in ms[i + 1 :]:
            ys = sorted(set(d[a]) & set(d[b]))
            if len(ys) < min_overlap:
                continue
            xa = [d[a][y] for y in ys]
            xb = [d[b][y] for y in ys]
            try:
                cs.append(st.correlation(xa, xb))
            except st.StatisticsError:
                continue
    return (st.fmean(cs) if cs else float("nan")), len(cs)


def n_eff(d: Panel) -> dict[str, float]:
    years = sorted({y for s in d.values() for y in s})
    m = len(d)
    rows = sum(len(s) for s in d.values())
    rbar, npairs = mean_pair_corr(d)
    eff_m = m / (1 + (m - 1) * max(rbar, 0.0))
    rho = pooled_acf1(d)
    cap = rows * (1 - rho) / (1 + rho) if rho > 0 else float(rows)
    raw = len(years) * eff_m
    return {
        "markets": m,
        "rows": rows,
        "years": len(years),
        "mean_pair_corr": rbar,
        "pairs": npairs,
        "eff_markets": eff_m,
        "acf1": rho,
        "years_x_eff": raw,
        "cap": cap,
        "n_eff": min(raw, cap),
    }


# --- as-known ---


def first_vintages(vint: Mapping[str, Panel]) -> dict[tuple[str, int], str]:
    """(market, year) -> id of the first annual vintage that holds a value for it."""
    first: dict[tuple[str, int], str] = {}
    for v in sorted(vint):
        for m, s in vint[v].items():
            for y in s:
                first.setdefault((m, y), v)
    return first


def as_known_dose(vint: Mapping[str, Panel], first: Mapping[tuple[str, int], str]) -> Panel:
    """Dose of (m, t) computed entirely inside the first vintage that holds year t."""
    out: Panel = defaultdict(dict)
    for (m, t), v in first.items():
        x = dose(vint[v].get(m, {}), t)
        if x is not None:
            out[m][t] = x
    return dict(out)


def main() -> None:  # pragma: no cover - needs the cache
    root = cache_root()
    api = root / "turnover-xc-1" / "2026-12-09" / "api"
    wdi = read_indicator(api / "wdi_current.json")
    gfdd = read_indicator(api / "gfdd_current.json")
    vint = {p.stem[4:]: read_archive(p) for p in sorted(api.glob("wda_*.json"))}
    jk = jkp_years(root)
    last_full = max(y for ys in jk.values() for y in ys)
    n_last = sum(1 for ys in jk.values() if last_full in ys)
    print(f"JKP last full return year: {last_full}; markets with it: {n_last}")
    print("== sources")
    for name, pnl in (("WDI current CM.MKT.TRNR", wdi), ("GFDD final GFDD.EM.01", gfdd)):
        ys = sorted({y for s in pnl.values() for y in s})
        print(
            f"{name}: {len(pnl)} economies, {sum(len(s) for s in pnl.values())} values, "
            f"years {ys[0]}-{ys[-1]}"
        )
        per = {y: sum(1 for s in pnl.values() if y in s) for y in ys}
        print(
            "  economies per year:",
            " ".join(f"{y}:{n}" for y, n in per.items() if y % 5 == 0 or y >= 2019),
        )
    print(f"JKP markets with full return years: {len(jk)}")
    for name, pnl in (("WDI", wdi), ("GFDD", gfdd)):
        both = {m for m in pnl if m in jk}
        print(f"{name} economies with JKP returns: {len(both)}")
    # overlap WDI vs GFDD on log scale (dose-side statistic)
    pairs = [
        (math.log(wdi[m][y]), math.log(gfdd[m][y]))
        for m in wdi
        if m in gfdd
        for y in wdi[m]
        if y in gfdd[m] and wdi[m][y] > 0 and gfdd[m][y] > 0
    ]
    if len(pairs) > 2:
        a, b = zip(*pairs, strict=True)
        print(
            f"log WDI vs log GFDD: n {len(pairs)}, corr {st.correlation(a, b):.3f}, "
            f"median abs diff {st.median(abs(x - y) for x, y in pairs):.3f}"
        )

    print("== vintages (WDI Database Archives, last vintage of each calendar year)")
    for v, pnl in vint.items():
        ys = sorted({y for s in pnl.values() for y in s})
        span = f"{ys[0]}-{ys[-1]}" if ys else "-"
        print(
            f"  {v}: {len(pnl)} economies, {sum(len(s) for s in pnl.values())} values, years {span}"
        )
    first = first_vintages(vint)
    lags: dict[int, list[int]] = defaultdict(list)
    for (_m, y), v in first.items():
        lags[y].append(int(v[:4]) - y)
    print("  publication lag (first annual vintage year - data year), by data year: median, min")
    print(
        "   ",
        " ".join(f"{y}:{st.median(L):.0f}/{min(L)}" for y, L in sorted(lags.items()) if y >= 1985),
    )
    rev = [
        abs(math.log(vint[first[(m, y)]][m][y]) - math.log(wdi[m][y]))
        for (m, y) in first
        if m in wdi and y in wdi[m] and wdi[m][y] > 0 and vint[first[(m, y)]][m][y] > 0
    ]
    if rev:
        q = st.quantiles(rev, n=10)
        print(
            f"  first-published vs current, abs log diff: n {len(rev)}, "
            f"median {st.median(rev):.3f}, "
            f"p90 {q[-1]:.3f}, share > 0.10: {sum(r > 0.10 for r in rev) / len(rev):.2f}"
        )
        for lo, hi in ((1989, 2014), (2015, 2025)):
            sub = [
                abs(math.log(vint[first[(m, y)]][m][y]) - math.log(wdi[m][y]))
                for (m, y) in first
                if lo <= y <= hi
                and m in wdi
                and y in wdi[m]
                and wdi[m][y] > 0
                and vint[first[(m, y)]][m][y] > 0
            ]
            if sub:
                print(
                    f"    data years {lo}-{hi}: n {len(sub)}, median {st.median(sub):.3f}, "
                    f"share > 0.10: {sum(r > 0.10 for r in sub) / len(sub):.2f}"
                )

    print("== dose (log TR minus trailing 5-year own mean), rows with a JKP return at t+2")
    z148, z149 = z_bar(148), z_bar(149)
    print(f"z at 0.10/148 = {z148:.3f}; at 0.10/149 = {z149:.3f}")

    def restrict(d: Panel) -> Panel:
        out = {
            m: {
                t: v
                for t, v in s.items()
                if FIRST_DOSE <= t <= LAST_RET - LAG and (t + LAG) in jk.get(m, set())
            }
            for m, s in d.items()
        }
        return {m: s for m, s in out.items() if s}

    designs = {
        "current WDI, own-past demeaned": restrict(
            {m: {t: x for t in s if (x := dose(s, t)) is not None} for m, s in wdi.items()}
        ),
        "as-known (first vintage), own-past demeaned": restrict(as_known_dose(vint, first)),
    }
    ak = as_known_dose(vint, first)
    late = {
        m: {
            t: v
            for t, v in s.items()
            if t >= FIRST_DOSE
            and (ry := max(t + LAG, int(first[(m, t)][:4]) + 1)) <= LAST_RET
            and ry in jk.get(m, set())
        }
        for m, s in ak.items()
    }
    designs["as-known, return year max(t+2, first vintage year + 1)"] = {
        m: s for m, s in late.items() if s
    }
    strict = {
        m: {t: v for t, v in s.items() if int(first[(m, t)][:4]) <= t + 1}
        for m, s in restrict(ak).items()
    }
    designs["as-known, only rows published by the end of t+1"] = {
        m: s for m, s in strict.items() if s
    }
    designs["as-known, plus year effects"] = year_demean(
        designs["as-known (first vintage), own-past demeaned"]
    )
    designs["current WDI, plus year effects"] = year_demean(
        designs["current WDI, own-past demeaned"]
    )
    for name, d in designs.items():
        r = n_eff(d)
        print(f"-- {name}")
        print(
            "   "
            + ", ".join(
                f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items()
            )
        )
        print(
            "   power at z(149) IR 0.15 / 0.30 / 0.50: "
            + " / ".join(f"{power(ir, r['n_eff'], z149):.3f}" for ir in (0.15, 0.30, 0.50))
        )
        ys = sorted({y for s in d.values() for y in s})
        print(
            f"   dose years {ys[0]}-{ys[-1]}; markets per year: "
            + " ".join(
                f"{y}:{sum(1 for s in d.values() if y in s)}"
                for y in ys
                if y % 5 == 0 or y == ys[-1]
            )
        )


if __name__ == "__main__":  # pragma: no cover
    main()
