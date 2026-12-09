"""country-risk-xc-1 step 1: coverage, as-known dating, revisions, dose N_eff and analytic power.

Reads only the cached World Bank API files (`countryriskxc1_fetch.py`) and, from the JKP country
market file, the `location`, `date` and `freq` columns and whether `ret` is present (the return
value itself is never parsed; `turnoverxc1_step1.jkp_years`). Prints statistics only: no raw data
row is printed or written. No outcome (return) statistic is computed anywhere in this file.
Card: `research/cards/country-risk-xc-1.md`.

    uv run python -I research/lib/p8audit.py research/lib/countryriskxc1_step1.py
"""

from __future__ import annotations

import json
import math
import statistics as st
from collections import defaultdict
from collections.abc import Mapping
from pathlib import Path

from countryriskxc1_fetch import SERIES, cache_root
from turnoverxc1_step1 import (
    Panel,
    jkp_years,
    mean_pair_corr,
    n_eff,
    pooled_acf1,
    power,
    read_archive,
    z_bar,
)

PAST = 3  # previous data years in the dose's own-past mean
LAST_RET = 2025  # last full JKP return year
UNTOUCHED_FROM = 2016  # card: return years after Zaremba's 1999-2015 sample
MECHANISMS = 150  # a re-test adds no mechanism
GUARD = {"W27": 0.74, "W41": 0.70}  # card, fixed before any number


def read_current(path: Path) -> Panel:
    """`/country/all/indicator/...?source=3` json -> panel (entries without an ISO3 code dropped)."""
    j = json.loads(path.read_text())
    out: Panel = defaultdict(dict)
    for r in j[1] or []:
        iso3 = r.get("countryiso3code") or ""
        if r["value"] is None or len(iso3) != 3:
            continue
        out[iso3][int(r["date"])] = float(r["value"])
    return dict(out)


def composite(parts: list[Panel]) -> Panel:
    """G(m, t): mean of the six estimates, only where all six exist."""
    out: Panel = defaultdict(dict)
    for m in set.intersection(*(set(p) for p in parts)):
        years = set.intersection(*(set(p[m]) for p in parts))
        for t in years:
            out[m][t] = st.fmean(p[m][t] for p in parts)
    return dict(out)


def dose_of(g: Mapping[int, float], t: int) -> float | None:
    """G(t) minus the mean of G over the PAST previous data years the series holds."""
    prev = sorted(y for y in g if y < t)[-PAST:]
    if t not in g or len(prev) < PAST:
        return None
    return g[t] - st.fmean(g[y] for y in prev)


def dose_panel(g: Panel) -> Panel:
    out: Panel = {}
    for m, s in g.items():
        d = {t: x for t in s if (x := dose_of(s, t)) is not None}
        if d:
            out[m] = d
    return out


def neff_bound(r: Mapping[str, float]) -> float:
    """N_eff, or when the formula cannot be evaluated (too few years for a pair correlation or an
    acf1) its upper bound: every row independent (c = 0, rho = 0), i.e. the row count."""
    ne = r["n_eff"]
    return float(r["rows"]) if math.isnan(ne) else ne


def neff_at_corr(d: Panel, c: float) -> float:
    """N_eff with the mean pairwise correlation set to c (sensitivity)."""
    r = n_eff(d)
    m = r["markets"]
    eff = m / (1 + (m - 1) * c)
    cap = r["cap"] if not math.isnan(r["cap"]) else float(r["rows"])
    return min(r["years"] * eff, cap)


def report(name: str, d: Panel, z: float) -> dict[str, float]:
    r = n_eff(d)
    print(f"-- {name}")
    print(
        "   "
        + ", ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items())
    )
    ne = neff_bound(r)
    tag = "" if ne == r["n_eff"] else f" (formula not defined; upper bound N_eff = rows = {ne:.0f})"
    print(
        f"   power IR 0.15 / 0.30 / 0.50{tag}: "
        + " / ".join(f"{power(ir, ne, z):.3f}" for ir in (0.15, 0.30, 0.50))
    )
    for c in (0.10, 0.18):
        ne = neff_at_corr(d, c)
        print(
            f"   sensitivity c={c:.2f}: N_eff {ne:.0f}, power IR 0.15 / 0.30: "
            f"{power(0.15, ne, z):.3f} / {power(0.30, ne, z):.3f}"
        )
    ys = sorted({y for s in d.values() for y in s})
    if ys:
        print(
            f"   return years {ys[0]}-{ys[-1]}; markets per year: "
            + " ".join(f"{y}:{sum(1 for s in d.values() if y in s)}" for y in ys)
        )
    return r


def main() -> None:  # pragma: no cover - needs the cache
    root = cache_root()
    api = root / "country-risk-xc-1" / "2026-12-09" / "api"
    z = z_bar(MECHANISMS)
    print(f"z at 0.10/{MECHANISMS} = {z:.3f}")
    jk = jkp_years(root)
    print(f"JKP markets with full return years: {len(jk)}; last full year {LAST_RET}")

    cur_parts = [read_current(api / f"cur_{s}.json") for s in SERIES]
    for s, p in zip(SERIES, cur_parts, strict=True):
        ys = sorted({y for v in p.values() for y in v})
        print(f"current {s}: {len(p)} economies, years {ys[0]}-{ys[-1]}")
    cur = composite(cur_parts)
    cys = sorted({y for v in cur.values() for y in v})
    print(
        f"current G: {len(cur)} economies, {sum(len(v) for v in cur.values())} values, "
        f"data years {' '.join(map(str, cys))}; with JKP returns: {sum(1 for m in cur if m in jk)}"
    )

    # archive vintages holding all six series
    vids = sorted(
        p.stem.split("_")[1]
        for p in api.glob("wda_*_GE.EST.json")
        if all((api / f"wda_{p.stem.split('_')[1]}_{s}.json").exists() for s in SERIES)
    )
    vint: dict[str, Panel] = {}
    print("== archive vintages with all six series (last vintage of each calendar year)")
    for v in vids:
        g = composite([read_archive(api / f"wda_{v}_{s}.json") for s in SERIES])
        if not g:
            continue
        vint[v] = g
        ys = sorted({y for s in g.values() for y in s})
        latest = max(ys)
        n_latest = sum(1 for s in g.values() if latest in s)
        print(
            f"  {v}: {len(g)} economies, data years {ys[0]}-{latest} ({len(ys)}), "
            f"latest data year {latest} held by {n_latest}; lag {int(v[:4]) - latest} years"
        )

    print("== revisions: archive vintage against the current release (same market, data year)")
    cur_d = dose_panel(cur)
    sd_cur_d = st.pstdev([x for s in cur_d.values() for x in s.values()])
    print(f"  SD of D in the current release (all rows): {sd_cur_d:.3f}")
    for v, g in vint.items():
        pairs = [(g[m][t], cur[m][t]) for m in g if m in cur for t in g[m] if t in cur[m]]
        a, b = zip(*pairs, strict=True)
        diff = [abs(x - y) for x, y in pairs]
        gd = dose_panel(g)
        dp = [(gd[m][t], cur_d[m][t]) for m in gd if m in cur_d for t in gd[m] if t in cur_d[m]]
        da, db = zip(*dp, strict=True)
        dd = [x - y for x, y in dp]
        print(
            f"  {v} vs current, G: n {len(pairs)}, corr {st.correlation(a, b):.4f}, "
            f"median abs diff {st.median(diff):.3f}, p90 {st.quantiles(diff, n=10)[-1]:.3f}; "
            f"D: n {len(dp)}, corr {st.correlation(da, db):.3f}, "
            f"SD of revision {st.pstdev(dd):.3f} (SD of D {st.pstdev(db):.3f})"
        )
    vs = list(vint)
    for v1, v2 in zip(vs, vs[1:], strict=False):
        g1, g2 = vint[v1], vint[v2]
        d1, d2 = dose_panel(g1), dose_panel(g2)
        dp = [(d1[m][t], d2[m][t]) for m in d1 if m in d2 for t in d1[m] if t in d2[m]]
        da, db = zip(*dp, strict=True)
        print(f"  D {v1} vs {v2}: n {len(dp)}, corr {st.correlation(da, db):.3f}")

    print("== designs (rows: market x return year with a full JKP year)")
    # A1: as-known. Last vintage of year Y, latest data year of each market, return year Y + 1.
    a1: Panel = defaultdict(dict)
    for v, g in vint.items():
        ry = int(v[:4]) + 1
        for m, s in g.items():
            t = max(s)
            x = dose_of(s, t)
            if x is not None and ry <= LAST_RET and ry in jk.get(m, set()):
                a1[m][ry] = x
    r_a1 = report("A1 as-known (archive vintage of Y, return year Y + 1)", dict(a1), z)
    p_a1 = power(0.30, neff_bound(r_a1), z) if r_a1["rows"] else 0.0
    for mech, line in GUARD.items():
        verdict = "passes" if p_a1 >= line else "fails"
        print(f"   guard under {mech} (line {line:.2f}): power at IR 0.30 {p_a1:.3f}: {verdict}")

    # A2: current release, data year t, return year t + 2 (size only, not as-known).
    a2: Panel = defaultdict(dict)
    for m, s in cur_d.items():
        for t, x in s.items():
            ry = t + 2
            if ry <= LAST_RET and ry in jk.get(m, set()):
                a2[m][ry] = x
    report("A2 current release, return year t + 2 (NOT as-known; size only)", dict(a2), z)
    a2u = {
        m: {y: x for y, x in s.items() if y >= UNTOUCHED_FROM}
        for m, s in a2.items()
        if any(y >= UNTOUCHED_FROM for y in s)
    }
    report(f"A2 untouched leg (return years {UNTOUCHED_FROM}-{LAST_RET})", a2u, z)
    a2a = {
        m: {y: x for y, x in s.items() if y >= 2005}
        for m, s in a2.items()
        if any(y >= 2005 for y in s)
    }
    report("A2 annual data years only (data 2003 on, return years 2005 on)", a2a, z)
    print(
        "   check: pooled acf1 of G (current, JKP markets): "
        f"{pooled_acf1({m: s for m, s in cur.items() if m in jk}):.3f}; "
        f"mean pair corr of G: {mean_pair_corr({m: s for m, s in cur.items() if m in jk})[0]:.3f}"
    )


if __name__ == "__main__":  # pragma: no cover
    main()
