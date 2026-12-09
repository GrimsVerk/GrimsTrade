"""demography-xc-1 step 1: dose-side checks only (no return value is read).

1. Coverage of the dose, MY(i, t) = population aged 40-49 / population aged 20-29 (both sexes,
   1 July; Favero, Gozluklu and Tamoni 2011's ratio), from the UN World Population Prospects 2024
   (current estimates, annual, 1950-2023) for the JST countries.
2. Gate rows by presence of cells only (JST R6 `eq_tr`, `bill_rate`, `eq_dp`; `cpi` only for the
   house hyperinflation drop rule): outcome years T with the dose of T - 2, as the JST house
   gates time annual doses.
3. Persistence of the dose (pooled lag-1 acf within country, and after removing country and year
   means), effective independent markets M / (1 + (M - 1) * mean pairwise correlation), and
   ideas-triage-3's analytic power at IR 0.15 / 0.30 / 0.50 (z 3.205, DK inflation 1.08).
4. Revision size: the same ratio in the oldest edition with CSV files (WPP 1998, five-year
   steps 1950-1995 as estimates) against WPP 2024, on the common years.

Prints counts, correlations and power only. No return, control or outcome value is read: the JST
return columns are tested for presence (non-empty), never used as numbers.

Usage: uv run python -I research/lib/demographyxc1_step1.py
"""

from __future__ import annotations

import contextlib
import csv
import gzip
import io
import itertools
import math
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import jstgates1 as jg  # noqa: E402
import long_macro_build as lmb  # noqa: E402
import long_x as lx  # noqa: E402
from partisanxc1 import demean_fe  # noqa: E402

# UN M49 codes of the JST countries (same LocID in every WPP edition).
M49 = {
    "AUS": 36,
    "BEL": 56,
    "CAN": 124,
    "CHE": 756,
    "DEU": 276,
    "DNK": 208,
    "ESP": 724,
    "FIN": 246,
    "FRA": 250,
    "GBR": 826,
    "IRL": 372,
    "ITA": 380,
    "JPN": 392,
    "NLD": 528,
    "NOR": 578,
    "PRT": 620,
    "SWE": 752,
    "USA": 840,
}
ISO = {v: k for k, v in M49.items()}
MID = ("40-44", "45-49")
YOUNG = ("20-24", "25-29")
LAG = 2
FIRST, LAST = 1952, 2020  # outcome years (dose 1950 .. 2018)
Z_BAR = 3.205
DK_INFL = 1.08
DATE = "2026-12-09"

Panel = dict[str, dict[int, float]]


def data_dir() -> Path:
    import long_x_fetch as lxf

    return lxf.cache_root() / "demography-xc-1" / DATE / "raw"


def my_from_rows(rows, loc_col: str, time_col: str, age_col: str, tot_col: str) -> Panel:
    acc: dict[tuple[str, int], dict[str, float]] = {}
    for r in rows:
        try:
            loc = int(float(r[loc_col]))
        except (ValueError, KeyError):
            continue
        if loc not in ISO:
            continue
        a = r[age_col].strip()
        if a not in MID + YOUNG:
            continue
        if r.get("Variant", "Medium").strip() not in ("Medium", "Estimates"):
            continue
        t = int(float(r[time_col]))
        acc.setdefault((ISO[loc], t), {})[a] = float(r[tot_col])
    out: Panel = {}
    for (i, t), g in acc.items():
        if all(a in g for a in MID + YOUNG):
            out.setdefault(i, {})[t] = sum(g[a] for a in MID) / sum(g[a] for a in YOUNG)
    return out


def load_wpp2024() -> Panel:  # pragma: no cover - needs the cache
    p = data_dir() / "wpp2024" / "WPP2024_PopulationByAge5GroupSex_Medium.csv.gz"
    with gzip.open(p, "rt", encoding="utf-8-sig", newline="") as f:
        my = my_from_rows(csv.DictReader(f), "LocID", "Time", "AgeGrp", "PopTotal")
    return {i: {t: v for t, v in s.items() if t <= 2023} for i, s in my.items()}  # estimates


def load_wpp1998() -> Panel:  # pragma: no cover - needs the cache
    p = data_dir() / "wpp1998" / "WPP1998-CSV-data.zip"
    with zipfile.ZipFile(p) as z, z.open("WPP1998_PopulationByAgeSex_Medium.csv") as f:
        rd = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig", newline=""))
        my = my_from_rows(rd, "LocID", "Time", "AgeGrp", "PopTotal")
    return {i: {t: v for t, v in s.items() if t <= 1995} for i, s in my.items()}  # estimates


def load_jst_presence() -> tuple[
    dict[str, set[int]], dict[str, set[int]], dict[str, frozenset[int]]
]:
    """(years with eq_tr and bill_rate present, years with eq_dp present, hyperinflation years).
    Presence only for the return columns; cpi values only for the house drop rule."""
    rows = lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1")
    head = rows[0]
    ix = {c: head.index(c) for c in ("year", "iso", "eq_tr", "bill_rate", "eq_dp", "cpi")}
    yr: dict[str, set[int]] = {}
    dp: dict[str, set[int]] = {}
    cpi: dict[str, dict[int, float]] = {}
    for r in rows[1:]:
        if not r or not r[ix["year"]]:
            continue
        g = {c: (r[j].strip() if j < len(r) else "") for c, j in ix.items()}
        i, t = g["iso"], int(float(g["year"]))
        if g["eq_tr"] not in ("", "NA") and g["bill_rate"] not in ("", "NA"):
            yr.setdefault(i, set()).add(t)
        if g["eq_dp"] not in ("", "NA"):
            dp.setdefault(i, set()).add(t)
        with contextlib.suppress(ValueError):
            cpi.setdefault(i, {})[t] = float(g["cpi"])
    return yr, dp, {i: jg.hyper_years(c) for i, c in cpi.items()}


def keys(d: Panel, yr, dp, hy, lag: int = LAG) -> list[tuple[str, int]]:
    out = []
    for i in sorted(d):
        ys, ps = yr.get(i, set()), dp.get(i, set())
        for t in range(FIRST, LAST + 1):
            if jg.dropped(i, t, hy.get(i, frozenset())) or t not in ys or t - lag not in d[i]:
                continue
            if not all(u in ys for u in (t - 3, t - 2, t - 1)) or t - 1 not in ps:
                continue
            out.append((i, t))
    return out


def acf_within(by: Panel) -> float:
    num = den = 0.0
    for s in by.values():
        m = float(np.mean(list(s.values())))
        num += sum((s[u] - m) * (s[u - 1] - m) for u in s if u - 1 in s)
        den += sum((x - m) ** 2 for x in s.values())
    return num / den


def twoway(by: Panel) -> Panel:
    pts = sorted((i, u) for i, s in by.items() for u in s)
    v = np.array([by[i][u] for i, u in pts])
    ci = np.unique([i for i, _ in pts], return_inverse=True)[1]
    yi = np.array([u for _, u in pts])
    e = demean_fe(v, [ci, yi])[:, 0]
    out: Panel = {}
    for (i, u), x in zip(pts, e, strict=True):
        out.setdefault(i, {})[u] = float(x)
    return out


def acf_raw(by: Panel) -> float:
    num = sum(s[u] * s[u - 1] for s in by.values() for u in s if u - 1 in s)
    den = sum(x * x for s in by.values() for x in s.values())
    return num / den


def m_eff(by: Panel, min_common: int = 20) -> tuple[float, float, int]:
    cs = sorted(by)
    cors = []
    for a, b in itertools.combinations(cs, 2):
        com = sorted(set(by[a]) & set(by[b]))
        if len(com) >= min_common:
            cors.append(np.corrcoef([by[a][u] for u in com], [by[b][u] for u in com])[0, 1])
    rbar = float(np.mean(cors))
    m = len(cs)
    return m / (1 + (m - 1) * rbar), rbar, len(cors)


def power(ir: float, n_eff: float) -> float:
    return 0.5 * math.erfc(-(ir * math.sqrt(n_eff) / DK_INFL - Z_BAR) / math.sqrt(2))


def cap(n_rows: int, rho: float) -> float:
    return n_rows * (1 - rho) / (1 + rho)


def diff(by: Panel, k: int = 1) -> Panel:
    return {i: {u: s[u] - s[u - k] for u in s if u - k in s} for i, s in by.items()}


def report() -> None:  # pragma: no cover - needs the cache
    my = load_wpp2024()
    print(f"WPP 2024: countries with MY {len(my)}: {', '.join(sorted(my))}")
    yrs = sorted({t for s in my.values() for t in s})
    print(f"  years {yrs[0]}-{yrs[-1]} (estimates only)")
    yr, dp, hy = load_jst_presence()
    ks = keys(my, yr, dp, hy)
    cs = sorted({i for i, _ in ks})
    per = {i: sum(1 for k in ks if k[0] == i) for i in cs}
    oy = sorted({t for _, t in ks})
    print(
        f"gate rows (presence only) {len(ks)}; countries {len(cs)}; outcome years "
        f"{oy[0]}-{oy[-1]} ({len(oy)} distinct)"
    )
    print("  per country: " + ", ".join(f"{i} {n}" for i, n in per.items()))
    rows_in_ks = {}
    for i, t in ks:
        rows_in_ks.setdefault(i, {})[t - LAG] = my[i][t - LAG]

    lines = []
    for name, dose in (
        ("MY level", rows_in_ks),
        (
            "MY 1-year change",
            {
                i: {u: my[i][u] - my[i][u - 1] for u in s if u - 1 in my[i]}
                for i, s in rows_in_ks.items()
            },
        ),
        (
            "MY 5-year change",
            {
                i: {u: my[i][u] - my[i][u - 5] for u in s if u - 5 in my[i]}
                for i, s in rows_in_ks.items()
            },
        ),
    ):
        n = sum(len(s) for s in dose.values())
        r1 = acf_within(dose)
        tw = twoway(dose)
        r2 = acf_raw(tw)
        me, rbar, npair = m_eff(dose)
        me2, rbar2, _ = m_eff(tw)
        ny = len({u for s in dose.values() for u in s})
        print(f"\n{name}: rows {n}, dose years {ny}")
        print(f"  lag-1 acf within country {r1:+.3f}; after country and year means {r2:+.3f}")
        print(
            f"  effective markets (levels within country): M_eff {me:.2f} (mean pairwise corr "
            f"{rbar:+.3f}, {npair} pairs); on two-way residuals M_eff {me2:.2f} (corr {rbar2:+.3f})"
        )
        for lab, rho in (("within acf", r1), ("two-way acf", r2)):
            c = cap(n, rho)
            for lab2, mm in (("M_eff levels", me), ("M_eff two-way", me2)):
                ne = min(ny * mm, c)
                lines.append((name, lab, lab2, rho, c, ny * mm, ne))
                print(
                    f"  {lab} {rho:.3f} -> cap {c:.1f}; years x {lab2} {ny * mm:.0f}; "
                    f"N_eff {ne:.1f}: power IR 0.15 / 0.30 / 0.50 = {power(0.15, ne):.3f} / "
                    f"{power(0.30, ne):.3f} / {power(0.50, ne):.3f}"
                )
        # N_eff needed for 0.70 at IR 0.30
    need = ((Z_BAR + 0.5244) * DK_INFL / 0.30) ** 2
    print(f"\nN_eff needed for power 0.70 at IR 0.30: {need:.0f}")

    # Revision check WPP 1998 vs 2024 (dose only).
    old = load_wpp1998()
    com = [(i, t) for i in sorted(old) for t in sorted(old[i]) if t in my.get(i, {})]
    a = np.array([old[i][t] for i, t in com])
    b = np.array([my[i][t] for i, t in com])
    rel = np.abs(np.log(a / b))
    print(
        f"\nRevision WPP 1998 -> 2024, MY on common estimate years: cells {len(com)}, countries "
        f"{len({i for i, _ in com})}, years {sorted({t for _, t in com})}"
    )
    print(
        f"  corr of levels {np.corrcoef(a, b)[0, 1]:+.4f}; "
        f"|log revision| median {np.median(rel):.4f}, "
        f"90th pct {np.quantile(rel, 0.9):.4f}, max {rel.max():.4f}"
    )
    po = {i: {t: old[i][t] for t in old[i] if t in my.get(i, {})} for i in old}
    pn = {i: {t: my[i][t] for t in po[i]} for i in po}
    to, tn = twoway(po), twoway(pn)
    x = np.array([to[i][t] for i, t in com])
    y = np.array([tn[i][t] for i, t in com])
    print(
        f"  corr of two-way residuals (the variation a two-way panel uses) "
        f"{np.corrcoef(x, y)[0, 1]:+.4f}; residual SD 1998 {x.std():.4f}, 2024 {y.std():.4f}, "
        f"SD of their difference {(x - y).std():.4f}"
    )
    d5o, d5n = diff(po, 5), diff(pn, 5)
    c5 = [(i, t) for i in d5o for t in d5o[i] if t in d5n.get(i, {})]
    c5r = np.corrcoef([d5o[i][t] for i, t in c5], [d5n[i][t] for i, t in c5])[0, 1]
    print(f"  corr of 5-year changes {c5r:+.4f} ({len(c5)} cells)")


if __name__ == "__main__":  # pragma: no cover
    report()
