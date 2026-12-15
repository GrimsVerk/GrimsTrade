"""Lane irish-dose-1 (research/cards/irish-dose-1.md; card pushed before any number).

Descriptive only, no gate: is Ireland's weight in W53 `hh-credit`'s (k 27-33) and W54
`corp-credit`'s (k 24-37) leaning shifted bands an artefact of Ireland's 2015 GDP level jump?
Ireland's BIS credit-to-GDP ratios (households and non-financial corporations, P8 copies, every
P8 vintage) are
rescaled to a denominator without the jump: ratio_alt(t) = ratio(t) * GDP4(t) / DEN(t), with
GDP4 the four-quarter sum of Ireland's nominal GDP (Eurostat, P8 copy, the vintage of
the same date as the ratio's vintage) and DEN one of three variants (card):

- V1 (primary) GNI* splice: DEN = GDP4 up to 2014Q4; after, GDP4(2014Q4) times the growth of
  modified GNI (CSO PxStat NA001, latest release, annual, spread over four-quarter sums).
- V2 GDP trend: DEN = GDP4 up to 2014Q4; after, GDP4(2014Q4) grown at the vintage's own
  2004Q4-2014Q4 annual GDP4 growth (fully as-known).
- V3 GNI* throughout: DEN = GNI* four-quarter sum in every quarter (level change, latest GNI*).

The other 20 markets are untouched; Ireland's new x re-enters the cross-market demeaning.
Statistics and drops reuse `hhcredit1`, `panelnull`, `panelepisodes1`, `w54lomo1` (imported, not
edited). The cached files are untrusted downloads: run with `python -I`.

    FETCH=1 uv run python -I research/lib/irishdose1.py  # GDP vintages + NA001 -> cache
    uv run python -I research/lib/irishdose1.py          # -> results/irish-dose-1.md
"""

from __future__ import annotations

import csv
import io
import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hhcredit1 as hc  # noqa: E402
import w54lomo1 as wl  # noqa: E402
from snaps import BIS_CORP_CREDIT, BIS_HH_CREDIT, IE_GDP, p8_series  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
OUT_DIR = "irish-dose-1/2026-12-02"
GDP_KEY = IE_GDP  # P8's own id via snaps.p8_series (private registry)
CSO_URL = "https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/NA001/CSV/1.0/en"
GNI_ITEM = "10. Modified gross national income at current market prices"
SPLICE = hc.qi(2014, 4)
TREND_YEARS = 10
VARIANTS = ("V0", "V1", "V2", "V3")
LABEL = {
    "V0": "V0 BIS as recorded",
    "V1": "V1 GNI* splice (primary)",
    "V2": "V2 GDP 2004-14 trend",
    "V3": "V3 GNI* throughout",
}
ARTEFACT = 0.5  # V1 share below this fraction of the V0 share: "artefact"
PARTLY = 0.75  # below this (and not below ARTEFACT): "partly"


@dataclass(frozen=True)
class GateDef:
    name: str
    series: str  # public key of the ratio (P8 vintage id prefix: snaps.p8_series)
    folder: str
    band: tuple[int, ...]
    check: tuple[float, float, float, int, int]  # t, shifted median, SD, rank, rows (record)
    drops: tuple[tuple[str, ...], ...]  # the record's k-market drop cells that involve IE


GATES = (
    GateDef(
        "W53",
        BIS_HH_CREDIT,
        hc.P8V_DIR,
        tuple(range(27, 34)),
        (-2.71, -0.91, 1.20, 1, 3114),
        (
            ("IE",),
            ("IE", "NO"),
            ("IE", "NO", "US"),
            ("IE", "NO", "US", "BE"),
            ("IE", "NO", "US", "BE", "ES"),
            ("HK", "IE"),
            ("HK", "ES", "IE"),
        ),
    ),
    GateDef(
        "W54",
        BIS_CORP_CREDIT,
        wl.W54_DIR,
        wl.BAND,
        wl.CHECK,
        (("IE",), ("HK", "ES", "IE"), ("HK", "ES", "IE", "NL", "US")),
    ),
)


# ------------------------------------------------------------------ pure functions


def four_q(s: Mapping[int, float]) -> dict[int, float]:
    """Four-quarter sums t-3..t where all four quarters are present."""
    return {t: sum(s[t - j] for j in range(4)) for t in s if all(t - j in s for j in range(4))}


def annual_to_4q(a: Mapping[int, float]) -> dict[int, float]:
    """Four-quarter sum of an annual flow at each quarter: quarter q of year Y takes
    ((4 - q) A(Y-1) + q A(Y)) / 4 (Q4 = A(Y)); needs both years."""
    out: dict[int, float] = {}
    for y in a:
        for q in range(1, 5):
            if q == 4:
                out[hc.qi(y, 4)] = a[y]
            elif y - 1 in a:
                out[hc.qi(y, q)] = ((4 - q) * a[y - 1] + q * a[y]) / 4.0
    return out


def den_splice(g4: Mapping[int, float], idx: Mapping[int, float], splice: int = SPLICE) -> dict:
    """GDP4 up to the splice; after it, GDP4(splice) * idx(t) / idx(splice)."""
    out = {t: v for t, v in g4.items() if t <= splice}
    if splice in g4 and splice in idx:
        for t, v in idx.items():
            if t > splice:
                out[t] = g4[splice] * v / idx[splice]
    return out


def den_trend(g4: Mapping[int, float], splice: int = SPLICE, years: int = TREND_YEARS) -> dict:
    """GDP4 up to the splice; after it, GDP4(splice) grown at the annual growth of GDP4 over the
    `years` before the splice, for every quarter GDP4 has."""
    out = {t: v for t, v in g4.items() if t <= splice}
    if splice in g4 and splice - 4 * years in g4:
        g = (g4[splice] / g4[splice - 4 * years]) ** (1.0 / years)
        for t in g4:
            if t > splice:
                out[t] = g4[splice] * g ** ((t - splice) / 4.0)
    return out


def factor(g4: Mapping[int, float], den: Mapping[int, float]) -> dict[int, float]:
    """F(t) = GDP4(t) / DEN(t) where both exist."""
    return {t: g4[t] / den[t] for t in g4 if t in den and den[t] > 0}


def adjust(ratio: Mapping[int, float], f: Mapping[int, float]) -> dict[int, float]:
    """ratio(t) * F(t); quarters after F's last quarter take F's last value, quarters before its
    first take its first value (both stated on the card)."""
    if not f:
        return dict(ratio)
    lo, hi = min(f), max(f)
    return {t: v * f[min(max(t, lo), hi)] for t, v in ratio.items()}


def variant_factor(
    name: str, gdp: Mapping[int, float], gni4: Mapping[int, float]
) -> dict[int, float]:
    """F for one GDP vintage (quarterly levels) and the GNI* four-quarter sums."""
    g4 = four_q(gdp)
    if name == "V0":
        return {}
    if name == "V1":
        return factor(g4, den_splice(g4, gni4))
    if name == "V2":
        return factor(g4, den_trend(g4))
    if name == "V3":
        return factor(g4, gni4)
    raise ValueError(name)


def nearest_vintage(vint: Mapping[str, Mapping[int, float]], date: str) -> Mapping[int, float]:
    """The GDP vintage of `date`, else the latest one on or before it, else the earliest."""
    if date in vint:
        return vint[date]
    before = [d for d in vint if d <= date]
    return vint[max(before)] if before else vint[min(vint)]


def adjust_vintages(
    ratio_v: Mapping[str, Mapping[int, float]],
    gdp_v: Mapping[str, Mapping[int, float]],
    gni4: Mapping[int, float],
    name: str,
) -> dict[str, dict[int, float]]:
    """Every ratio vintage rescaled with the factor from the GDP vintage of the same date."""
    if name == "V0":
        return {d: dict(s) for d, s in ratio_v.items()}
    return {
        d: adjust(s, variant_factor(name, nearest_vintage(gdp_v, d), gni4))
        for d, s in ratio_v.items()
    }


def parse_na001(text: str, item: str = GNI_ITEM) -> dict[int, float]:
    """{year: EUR million} for one item of CSO table NA001 (CSV export)."""
    out: dict[int, float] = {}
    rd = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    for r in rd:
        if r.get("Item") == item and r.get("VALUE", "").strip():
            out[int(r["Year"])] = float(r["VALUE"])
    return out


def ie_share(rows: Sequence[hc.Row], dose: hc.Dose, band: Sequence[int]) -> float:
    """Ireland's share of the band's summed slope (exact FWL split, w54lomo1.fwl_parts)."""
    tot = ie = 0.0
    for k in band:
        bk, parts = wl.fwl_parts(rows, dose, k, lambda r: r[0])
        tot += bk
        ie += parts.get("IE", 0.0)
    return ie / tot if tot != 0 else math.nan


def label(base_share: float, share: float) -> str:
    """The card's reading of Ireland's band share under a variant."""
    if math.isnan(share) or math.isnan(base_share) or base_share <= 0:
        return "n/a"
    if share < ARTEFACT * base_share:
        return "artefact"
    if share < PARTLY * base_share:
        return "partly"
    return "not an artefact"


# ------------------------------------------------------------------ cache and run


def fetch() -> None:  # pragma: no cover - network
    import subprocess
    import time

    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(hc.URL)

    out = hc.cache() / OUT_DIR
    out.mkdir(parents=True, exist_ok=True)
    dates = hc.vintage_dates()
    gdp_id = p8_series(GDP_KEY)
    for k in range(0, len(dates), hc.BATCH):
        chunk = dates[k : k + hc.BATCH]
        path = out / f"{gdp_id}_{chunk[0]}_{chunk[-1]}.csv"
        if path.exists():
            continue
        url = hc.URL.format(ids=",".join([gdp_id] * len(chunk)), dates=",".join(chunk))
        subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", str(path), url], check=True)
        print(path.name, path.stat().st_size, flush=True)
        time.sleep(2.5)
    na = out / "NA001.csv"
    if not na.exists():
        subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", str(na), CSO_URL], check=True)


def load_gdp() -> dict[str, dict[int, float]]:  # pragma: no cover - needs the cache
    v: dict[str, dict[int, float]] = {}
    for p in sorted((hc.cache() / OUT_DIR).glob(f"{p8_series(GDP_KEY)}_20*.csv")):
        v.update(hc.parse_vintages(p.read_text()))
    return v


def load_gni4() -> dict[int, float]:  # pragma: no cover - needs the cache
    return annual_to_4q(parse_na001((hc.cache() / OUT_DIR / "NA001.csv").read_text()))


def load_ratio_vintages(g: GateDef) -> dict[str, dict[str, hc.Series]]:  # pragma: no cover
    out: dict[str, dict[str, hc.Series]] = {}
    for c in hc.MARKETS:
        prefix = p8_series(g.series, c)
        v: dict[str, hc.Series] = {}
        for p in sorted((hc.cache() / g.folder).glob(f"{prefix}_*.csv")):
            v.update(hc.parse_vintages(p.read_text()))
        out[c] = v
    return out


def x_of(vint: Mapping[str, Mapping[str, hc.Series]]) -> dict[str, dict[int, float]]:
    return {
        c: hc.dose_asknown(v, v.get(hc.FIRST_VINTAGE, {}), 0, hc.LAST_D) for c, v in vint.items()
    }


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


HEAD = (
    "| Variant | rows | b | true t | rank of 41 | shifted median (SD) | band median | "
    "band t<=-2 | IE band share | IE share / V0 | reading |"
)
SEP = "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|"


def run(g: GateDef, x: Mapping[str, Mapping[int, float]], ex: hc.Dose) -> tuple:  # pragma: no cover
    dose = hc.demean(x)
    spec = hc.Spec()
    rows = hc.base_rows(ex, dose, spec)
    s, ts = wl.run_cell(rows, dose, spec)
    s = wl.stats(s.b, s.t, s.rows, ts, hc.SHIFTS, g.band)
    return dose, rows, s, ts


def main() -> None:  # pragma: no cover - needs the cache
    if os.environ.get("FETCH"):
        fetch()
        return
    gdp_v = load_gdp()
    gni4 = load_gni4()
    rets, _ = hc.load_rets(0)
    ex = hc.excess(rets)
    out = [f"# irish-dose-1, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    out += data_lines(gdp_v, gni4)
    for g in GATES:
        out += gate_report(g, gdp_v, gni4, ex)
        print(g.name, "done", flush=True)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "irish-dose-1.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


def data_lines(gdp_v: Mapping[str, Mapping[int, float]], gni4: Mapping[int, float]) -> list[str]:
    latest = gdp_v[max(gdp_v)]
    g4 = four_q(latest)
    yrs = range(2012, 2019)
    out = [
        "## Data check: Ireland's GDP and GNI* (latest vintages)",
        "",
        f"GDP vintages read: {len(gdp_v)} ({min(gdp_v)} .. {max(gdp_v)}).",
        "",
        "| Year | GDP (Q4 four-quarter sum, EUR bn) | growth | GNI* (EUR bn) | growth |",
        "|---|---:|---:|---:|---:|",
    ]
    for y in yrs:
        t = hc.qi(y, 4)
        gg = g4[t] / g4[t - 4] - 1 if t in g4 and t - 4 in g4 else math.nan
        ng = gni4[t] / gni4[t - 4] - 1 if t in gni4 and t - 4 in gni4 else math.nan
        out.append(
            f"| {y} | {g4.get(t, math.nan) / 1e3:.1f} | {100 * gg:+.1f}% | "
            f"{gni4.get(t, math.nan) / 1e3:.1f} | {100 * ng:+.1f}% |"
        )
    out += [
        "",
        "2015 GDP4 growth (Q4 on Q4) per GDP vintage to 2017 (as-known check):",
        "",
    ]
    for d in sorted(gdp_v):
        if d > "2017-12-31":
            break
        s4 = four_q(gdp_v[d])
        t = hc.qi(2015, 4)
        if t in s4 and t - 4 in s4:
            out.append(f"- vintage {d}: {100 * (s4[t] / s4[t - 4] - 1):+.1f}%")
        else:
            out.append(f"- vintage {d}: 2015Q4 not yet in the vintage (last {hc.qs(max(s4))})")
    return out + [""]


def gate_report(
    g: GateDef,
    gdp_v: Mapping[str, Mapping[int, float]],
    gni4: Mapping[int, float],
    ex: hc.Dose,
) -> list[str]:  # pragma: no cover - needs the cache
    vint = load_ratio_vintages(g)
    base_x = x_of(vint)
    ie = g.series.replace("<cc>", "IE")
    out = [f"## {g.name} (band k {g.band[0]}-{g.band[-1]}, Ireland's series {ie})", ""]
    res: dict[str, tuple] = {}
    xs: dict[str, dict[str, dict[int, float]]] = {}
    for v in VARIANTS:
        x = dict(base_x)
        x["IE"] = x_of({"IE": adjust_vintages(vint["IE"], gdp_v, gni4, v)})["IE"]
        xs[v] = x
        res[v] = run(g, x, ex)
    s0 = res["V0"][2]
    t_, med_, sd_, rank_, n_ = g.check
    ok = (
        abs(s0.t - t_) < 0.006
        and abs(s0.med - med_) < 0.006
        and abs(s0.sd - sd_) < 0.006
        and s0.rank == rank_
        and s0.rows == n_
    )
    out.append(
        f"Reproduction of {g.name}'s record (t {t_:+.2f}, median {med_:+.2f}, SD {sd_:.2f}, "
        f"rank {rank_}, {n_} rows): **{'yes' if ok else 'NO'}** (t {f(s0.t)}, median "
        f"{f(s0.med)}, SD {s0.sd:.2f}, rank {s0.rank}, rows {s0.rows})."
    )
    out.append("")
    if not ok:
        return out
    # Ireland's raw dose path
    out += [
        "Ireland's raw dose x (three-year change of the ratio, pp, as used at decision quarter d):",
        "",
        "| d | " + " | ".join(VARIANTS) + " |",
        "|---|" + "---:|" * len(VARIANTS),
    ]
    for d in range(hc.qi(2013, 4), hc.qi(2020, 1), 2):
        out.append(
            f"| {hc.qs(d)} | "
            + " | ".join(f(xs[v]["IE"].get(d, math.nan), 1) for v in VARIANTS)
            + " |"
        )
    sd0 = float(np.std(list(base_x["IE"].values()), ddof=1))
    out += [
        "",
        f"SD of Ireland's x over all its quarters: V0 {sd0:.2f} pp; "
        + ", ".join(
            f"{v} {float(np.std(list(xs[v]['IE'].values()), ddof=1)):.2f}" for v in VARIANTS[1:]
        )
        + ".",
        "",
        "### Variants (full panel)",
        "",
        HEAD,
        SEP,
    ]
    shares: dict[str, float] = {}
    for v in VARIANTS:
        dose, rows, s, _ = res[v]
        shares[v] = ie_share(rows, dose, g.band)
    for v in VARIANTS:
        s = res[v][2]
        rel = shares[v] / shares["V0"] if shares["V0"] else math.nan
        out.append(
            f"| {LABEL[v]} | {s.rows} | {f(s.b, 3)} | {f(s.t)} | {s.rank} | {f(s.med)} "
            f"({s.sd:.2f}) | {f(s.band_med)} | {s.band_le2}/{len(g.band)} | "
            f"{100 * shares[v]:+.0f}% | {rel:.2f} | "
            f"{'' if v == 'V0' else label(shares['V0'], shares[v])} |"
        )
    out += [
        "",
        f"Band t_k per variant (k {g.band[0]}..{g.band[-1]}):",
        "",
        "| Variant | " + " | ".join(str(k) for k in g.band) + " |",
        "|---|" + "---:|" * len(g.band),
    ]
    for v in VARIANTS:
        ts = res[v][3]
        bt = [t for k, t in zip(hc.SHIFTS, ts, strict=True) if k in g.band]
        out.append(f"| {v} | " + " | ".join(f(t) for t in bt) + " |")
    # drop cells involving IE
    out += [
        "",
        "### The record's k-market drop cells that involve Ireland",
        "",
        "Half-way lines use each variant's own base: B0 (band median) and M0 (family median).",
        "",
        "| Drop | "
        + " | ".join(f"{v} band median (half-way?)" for v in VARIANTS)
        + " | V1 true t |",
        "|---|" + "---|" * len(VARIANTS) + "---:|",
    ]
    spec = hc.Spec()
    for combo in g.drops:
        cells = []
        t1 = math.nan
        for v in VARIANTS:
            dose, rows, s, _ = res[v]
            st, ts = wl.run_cell([r for r in rows if r[0] not in combo], dose, spec)
            st = wl.stats(st.b, st.t, st.rows, ts, hc.SHIFTS, g.band)
            hw = wl.half_way(s.band_med, s.med, st.band_med)
            cells.append(f"{f(st.band_med)} ({'yes' if hw else 'no'})")
            if v == "V1":
                t1 = st.t
        out.append(f"| {' + '.join(combo)} | " + " | ".join(cells) + f" | {f(t1)} |")
    # enumeration of every 1/2/3-market drop, V0 and V1
    out += [
        "",
        "### Every 1-, 2- and 3-market drop: share past the half-way line (V0 and V1)",
        "",
        "| Markets dropped | drops | V0: all | V0: with IE | V1: all | V1: with IE |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for size in (1, 2, 3):
        col: dict[str, tuple[list[bool], list[bool]]] = {}
        n = 0
        for v in ("V0", "V1"):
            dose, rows, s, _ = res[v]
            allc, iec = [], []
            n = 0
            for combo in combinations(hc.MARKETS, size):
                n += 1
                _st, ts = wl.run_cell([r for r in rows if r[0] not in combo], dose, spec)
                bm = float(
                    np.median([t for k, t in zip(hc.SHIFTS, ts, strict=True) if k in g.band])
                )
                hw = wl.half_way(s.band_med, s.med, bm)
                allc.append(hw)
                if "IE" in combo:
                    iec.append(hw)
            col[v] = (allc, iec)
        out.append(
            f"| {size} | {n} | "
            + " | ".join(
                f"{100 * float(np.mean(col[v][0])):.1f}% | "
                f"{100 * float(np.mean(col[v][1])):.1f}% ({sum(col[v][1])}/{len(col[v][1])})"
                for v in ("V0", "V1")
            )
            + " |"
        )
        print(g.name, "size", size, flush=True)
    rd = label(shares["V0"], shares["V1"])
    others = ", ".join(f"{v} {label(shares['V0'], shares[v])}" for v in ("V2", "V3"))
    out += [
        "",
        f"Reading (card's rule, V1): Ireland's band share {100 * shares['V0']:+.0f}% -> "
        f"{100 * shares['V1']:+.0f}%: **{rd}**; robustness: {others}.",
        "",
    ]
    return out


if __name__ == "__main__":
    main()
