"""aqr-century-bar-1: AQR century style premia after publication against AQR TSMOM at the bar.

    uv run python -I research/lib/aqrcentury1.py            # score, write results (no rows)
    uv run python -I research/lib/aqrcentury1.py --log      # the same, and append the tries rows

Card: research/cards/aqr-century-bar-1.md (fixed before any number). Data (licensed, AQR data
library: local research use, no redistribution): "Century of Factor Premia, monthly" (Ilmanen,
Israel, Lee, Moskowitz and Thapar 2021, updated by AQR) from data-wide-3's pin, and "Time Series
Momentum: Factors, Monthly" (Moskowitz, Ooi and Pedersen 2012, updated by AQR) from survey-5's
cache. This module prints and writes statistics only, never a raw row.

Pure functions (parsing, publication windows, costs, combinations, the difference statistic)
are tested offline in tests/test_aqrcentury1.py on synthetic numbers.
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import datawide2  # noqa: E402
import snaps  # noqa: E402
import xs_century as xc  # noqa: E402

IDEA = "aqr-century-bar-1"
CENTURY_FILE = "Century-of-Factor-Premia-Monthly.xlsx"
CENTURY_SHEET = "Century of Factor Premia"
TSMOM_REL = "downloads/survey-5/aqr/tsmom.xlsx"  # survey-5's cache (not a dated folder)
TSMOM_SHEET = "TSMOM Factors"


def ym(y: int, m: int) -> int:
    """Months since year 0 (January = 0)."""
    return y * 12 + m - 1


LAST = ym(2025, 10)  # nothing after 2025-10 enters (held-out year starts 2025-11-11)
YARD_FIRST = ym(1985, 1)  # the yardstick's first month
R1 = (ym(2017, 1), LAST)  # post-2016 (not in BSV)
R2 = (ym(2019, 1), LAST)  # post-paper
R3 = (YARD_FIRST, LAST)  # full overlap, in-sample

BASE = ("US", "Intl", "EQ", "FI", "FX", "COM")
STOCKS = ("US", "Intl")
MACRO = ("EQ", "FI", "FX", "COM")
AGG = ("AllSS", "AllMacro", "All")
SCOPES = BASE + AGG
STYLES = ("Value", "Momentum", "Carry", "Defensive")
FAMILIES = (*STYLES, "Multi-style")
LABEL = {
    "US": "US Stock Selection",
    "Intl": "Intl Stock Selection",
    "EQ": "Equity indices",
    "FI": "Fixed income",
    "FX": "Currencies",
    "COM": "Commodities",
    "AllSS": "All Stock Selection",
    "AllMacro": "All Macro",
    "All": "All asset classes",
}
AGG_SCOPE = {"AllSS": STOCKS, "AllMacro": MACRO, "All": BASE}

# Publication year of the first journal paper per (style, class) (card table).
PUB: dict[tuple[str, str], int] = {
    ("Value", "US"): 1980,  # Stattman
    ("Value", "Intl"): 1993,  # Capaul, Rowley and Sharpe
    ("Value", "EQ"): 1997,  # Asness, Liew and Stevens
    ("Value", "FI"): 2013,  # Asness, Moskowitz and Pedersen
    ("Value", "FX"): 2013,
    ("Value", "COM"): 2013,
    ("Momentum", "US"): 1993,  # Jegadeesh and Titman
    ("Momentum", "Intl"): 1998,  # Rouwenhorst
    ("Momentum", "EQ"): 1997,  # Asness, Liew and Stevens
    ("Momentum", "FI"): 2013,  # AMP
    ("Momentum", "FX"): 2003,  # Okunev and White
    ("Momentum", "COM"): 2006,  # Erb and Harvey
    ("Carry", "EQ"): 2018,  # Koijen, Moskowitz, Pedersen and Vrugt
    ("Carry", "FI"): 2018,
    ("Carry", "FX"): 1984,  # Fama
    ("Carry", "COM"): 2006,  # Erb and Harvey
    ("Defensive", "US"): 1972,  # Black, Jensen and Scholes
    ("Defensive", "Intl"): 2014,  # Frazzini and Pedersen
    ("Defensive", "EQ"): 2014,
    ("Defensive", "FI"): 2014,
}

# Costs (card). Macro: one-way cost per unit notional, gross-1 book vol, one-way turnover a year.
COST = {"EQ": 0.0005, "FI": 0.0003, "COM": 0.0010, "FX": 0.0003}
BOOK_VOL = {"EQ": 0.10, "FI": 0.04, "COM": 0.12, "FX": 0.06}
TURNOVER = {"Trend": 3.0, "Momentum": 4.0, "Value": 1.0, "Carry": 2.0, "Defensive": 2.0}
STOCK_DRAG = {"Value": 0.05, "Momentum": 0.50, "Defensive": 0.20}  # annual Sharpe units

TSMOM_COLS = {
    "TSMOM": "All",
    "TSMOM^CM": "COM",
    "TSMOM^EQ": "EQ",
    "TSMOM^FI": "FI",
    "TSMOM^FX": "FX",
}
COMPARATOR = {
    "US": "TSMOM^EQ",
    "Intl": "TSMOM^EQ",
    "EQ": "TSMOM^EQ",
    "AllSS": "TSMOM^EQ",
    "FI": "TSMOM^FI",
    "FX": "TSMOM^FX",
    "COM": "TSMOM^CM",
    "AllMacro": "TSMOM",
    "All": "TSMOM",
}

ENTRY_MONTHS = 24
IV_WINDOW = 36
BOOT_DRAWS = 2000
BOOT_BLOCK = 12.0
SEED = 20261208
PICK_Z = 4.72
ONC_Z = 3.27
MECH_Z = 3.18
CLOSE_EDGE = 0.31
Z_LINES = (1.645, MECH_Z, PICK_Z)

RESULT_MD = REPO / "research" / "results" / "aqr-century-bar-1.md"
RESULT_JSON = REPO / "research" / "results" / "aqr-century-bar-1.json"
TRIES = REPO / "research" / "tries.md"


# ------------------------------------------------------------------ the series list


@dataclass(frozen=True)
class Spec:
    name: str  # the Century column label
    family: str  # Value, Momentum, Carry, Defensive, Multi-style
    scope: str  # one of SCOPES

    @property
    def comparator(self) -> str:
        return COMPARATOR[self.scope]


def singles(scopes: Sequence[str]) -> list[tuple[str, str]]:
    """(style, class) pairs that exist in the given base classes."""
    return [(s, c) for c in scopes for s in STYLES if (s, c) in PUB]


def components(family: str, scope: str) -> list[tuple[str, str]]:
    """Class-level single-style components of a series (itself if it is one)."""
    base = AGG_SCOPE.get(scope, (scope,))
    if family == "Multi-style":
        return singles(base)
    return [(family, c) for c in base if (family, c) in PUB]


def pub_year(family: str, scope: str) -> int:
    """Publication year: the latest of the components' years (card rule)."""
    return max(PUB[k] for k in components(family, scope))


def post_start(family: str, scope: str) -> int:
    """First post-publication month: January after the publication year, clipped to 1985-01."""
    return max(ym(pub_year(family, scope) + 1, 1), YARD_FIRST)


def spec_list() -> list[Spec]:
    out: list[Spec] = []
    for fam in FAMILIES:
        for sc in SCOPES:
            if components(fam, sc):
                out.append(Spec(f"{LABEL[sc]} {fam}", fam, sc))
    return out


def column_name(style: str, cls: str) -> str:
    return f"{LABEL[cls]} {style}"


# ------------------------------------------------------------------ parsing

_MDY = re.compile(r"^\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*$")


def parse_month(x: object) -> int | None:
    """Month of a date cell: 'MM/DD/YYYY' text, an ISO date text, or an Excel serial."""
    if isinstance(x, datetime | date):
        return ym(x.year, x.month)
    if isinstance(x, int | float) and 3000 < x < 80000:
        d = datawide2.excel_serial(float(x))
        return ym(d.year, d.month)
    if isinstance(x, str):
        m = _MDY.match(x)
        if m:
            return ym(int(m.group(3)), int(m.group(1)))
        try:
            d = date.fromisoformat(x.strip()[:10])
        except ValueError:
            return None
        return ym(d.year, d.month)
    return None


def _num(x: object) -> float:
    if isinstance(x, int | float):
        return float(x)
    if isinstance(x, str):
        try:
            return float(x.strip())
        except ValueError:
            return math.nan
    return math.nan


def parse_table(
    rows: Sequence[Sequence[object]], first_label: str, first: int, last: int
) -> dict[str, np.ndarray]:
    """Columns of a sheet on the month grid first..last (NaN where empty). The header row is the
    first row whose second cell is `first_label`; data rows below have a date in column A."""
    hi = next(i for i, r in enumerate(rows) if len(r) > 1 and r[1] == first_label)
    hdr = rows[hi]
    n = last - first + 1
    cols = {
        j: str(h).strip() for j, h in enumerate(hdr) if j > 0 and isinstance(h, str) and h.strip()
    }
    out = {name: np.full(n, np.nan) for name in cols.values()}
    for r in rows[hi + 1 :]:
        if not r:
            continue
        m = parse_month(r[0])
        if m is None or m < first or m > last:
            continue
        for j, name in cols.items():
            out[name][m - first] = _num(r[j]) if j < len(r) else math.nan
    return out


def to_decimal(series: Mapping[str, np.ndarray]) -> tuple[dict[str, np.ndarray], float]:
    """Divide by 100 when the file is in percent (median absolute monthly value above 0.2)."""
    allv = np.concatenate([v[np.isfinite(v)] for v in series.values()])
    scale = 100.0 if float(np.median(np.abs(allv))) > 0.2 else 1.0
    return {k: v / scale for k, v in series.items()}, scale


# ------------------------------------------------------------------ statistics


def sharpe(x: np.ndarray) -> float:
    """Annual Sharpe of monthly (excess) returns: mean / SD x sqrt(12)."""
    sd = float(np.std(x, ddof=1))
    return float(np.mean(x)) / sd * math.sqrt(12) if sd > 0 else 0.0


def jk_se(a: np.ndarray, b: np.ndarray) -> float:
    """Jobson-Korkie / Memmel SE of SR(a) - SR(b), annual units, iid normal returns."""
    n = len(a)
    sa = float(np.mean(a) / np.std(a, ddof=1))
    sb = float(np.mean(b) / np.std(b, ddof=1))
    rho = float(np.corrcoef(a, b)[0, 1])
    var = (2 - 2 * rho + 0.5 * (sa**2 + sb**2 - 2 * sa * sb * rho**2)) / n
    return math.sqrt(max(var, 0.0) * 12)


def stationary_indices(n: int, draws: int, block: float, seed: int) -> np.ndarray:
    """Politis-Romano stationary bootstrap indices (draws x n), circular, mean block `block`."""
    rng = np.random.default_rng(seed)
    idx = np.empty((draws, n), dtype=np.int64)
    idx[:, 0] = rng.integers(0, n, draws)
    new = rng.random((draws, n)) < 1.0 / block
    starts = rng.integers(0, n, (draws, n))
    for t in range(1, n):
        idx[:, t] = np.where(new[:, t], starts[:, t], (idx[:, t - 1] + 1) % n)
    return idx


def _sr_rows(x: np.ndarray) -> np.ndarray:
    sd = x.std(axis=1, ddof=1)
    return np.where(sd > 0, x.mean(axis=1) / np.where(sd > 0, sd, 1.0), 0.0) * math.sqrt(12)


def boot_se(a: np.ndarray, b: np.ndarray, idx: np.ndarray) -> float:
    """SD of the paired bootstrap distribution of SR(a) - SR(b)."""
    return float(np.std(_sr_rows(a[idx]) - _sr_rows(b[idx]), ddof=1))


def max_dd(x: np.ndarray) -> float:
    w = np.cumprod(1 + x)
    peak = np.maximum.accumulate(np.concatenate([[1.0], w]))[1:]
    return float(np.max(1 - w / peak))


def compare(a: np.ndarray, b: np.ndarray, first: int, idx: np.ndarray | None) -> dict[str, float]:
    """The card's difference statistic on two aligned arrays with no NaN; `first` = month of
    element 0 (for the record)."""
    d = sharpe(a) - sharpe(b)
    se_jk = jk_se(a, b)
    se_b = boot_se(a, b, idx) if idx is not None else 0.0
    se = max(se_jk, se_b)
    al = xc.alpha(a, b)
    return {
        "n": len(a),
        "first": first,
        "last": first + len(a) - 1,
        "sr_cand": sharpe(a),
        "sr_comp": sharpe(b),
        "rho": float(np.corrcoef(a, b)[0, 1]),
        "d": d,
        "se_jk": se_jk,
        "se_boot": se_b,
        "se": se,
        "z": d / se if se > 0 else 0.0,
        "upper95": d + 1.645 * se,
        "alpha_ir": al["ir"],
        "alpha_t": al["a"] / al["se_nw"] if al["se_nw"] > 0 else 0.0,
        "maxdd_cand": max_dd(a),
    }


def window(
    cand: np.ndarray, comp: np.ndarray, grid0: int, lo: int, hi: int
) -> tuple[np.ndarray, np.ndarray, int] | None:
    """Both series on months lo..hi where both have a return; contiguous from the first such
    month (a gap inside would be an error in these files). None if under 24 months."""
    i0, i1 = lo - grid0, hi - grid0 + 1
    a, b = cand[i0:i1], comp[i0:i1]
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 24:
        return None
    k = int(np.argmax(ok))
    j = len(ok) - int(np.argmax(ok[::-1]))
    if not ok[k:j].all():
        raise ValueError("gap inside a window")
    return a[k:j], b[k:j], lo + k


def verdict(z: float, d_r1: float) -> str:
    if z >= PICK_Z and d_r1 > 0:
        return "PASS"
    if z >= MECH_Z:
        return "near"
    return "fail"


def negative_label(upper95: float) -> str:
    if upper95 < 0:
        return "strong cleaner negative"
    if upper95 < CLOSE_EDGE:
        return "cleaner negative"
    return "undecided"


# ------------------------------------------------------------------ costs


def single_drag_sr(style: str, cls: str) -> float:
    """Annual Sharpe drag of a class-level series (card)."""
    if cls in STOCKS:
        return STOCK_DRAG[style]
    return TURNOVER[style] * COST[cls] / BOOK_VOL[cls]


def return_drag(sr_drag: float, x: np.ndarray) -> np.ndarray:
    """Monthly return drag: Sharpe drag x SD of the series' full span / sqrt(12)."""
    sd = float(np.nanstd(x, ddof=1))
    return np.where(np.isfinite(x), sr_drag * sd / math.sqrt(12), np.nan)


def composite_drag(
    comp: np.ndarray, parts: Sequence[np.ndarray], drags: Sequence[np.ndarray]
) -> np.ndarray:
    """Mean of the available components' return drags x SD(composite) / SD(equal-weight mean of
    the components), on the months both exist (bsv-bar-1's MA rule)."""
    c = np.vstack(parts)
    dr = np.vstack(drags)
    have = np.isfinite(c)
    cnt = have.sum(axis=0)
    ew = np.where(cnt > 0, np.where(have, c, 0.0).sum(axis=0) / np.maximum(cnt, 1), np.nan)
    md = np.where(cnt > 0, np.where(have, dr, 0.0).sum(axis=0) / np.maximum(cnt, 1), np.nan)
    ok = np.isfinite(comp) & np.isfinite(ew)
    ratio = float(np.std(comp[ok], ddof=1) / np.std(ew[ok], ddof=1))
    return np.where(np.isfinite(comp), md * ratio, np.nan)


# ------------------------------------------------------------------ combinations


def combine_iv(
    series: Sequence[np.ndarray],
    drags: Sequence[np.ndarray],
    entry: Sequence[int],
    min_series: int,
) -> tuple[np.ndarray, np.ndarray]:
    """(gross return, return drag) of an inverse-volatility combination, month by month.

    Series i may be held in month t (grid index) when t >= entry[i], it has a return in t and at
    least ENTRY_MONTHS returns before t; weight 1 / SD of its last IV_WINDOW returns before t,
    normalised to sum to 1 over the held series. A month needs `min_series` held series."""
    x = np.vstack(series)
    dr = np.vstack(drags)
    k, n = x.shape
    gross = np.full(n, np.nan)
    drag = np.full(n, np.nan)
    hist: list[list[float]] = [[] for _ in range(k)]
    for t in range(n):
        w = np.zeros(k)
        for i in range(k):
            if t >= entry[i] and len(hist[i]) >= ENTRY_MONTHS and np.isfinite(x[i, t]):
                sd = float(np.std(hist[i][-IV_WINDOW:], ddof=1))
                w[i] = 1.0 / sd if sd > 0 else 0.0
        if (w > 0).sum() >= min_series:
            w = w / w.sum()
            on = w > 0
            gross[t] = float(np.sum(w[on] * x[on, t]))
            drag[t] = float(np.sum(w[on] * dr[on, t]))
        for i in range(k):
            if np.isfinite(x[i, t]):
                hist[i].append(float(x[i, t]))
    return gross, drag


# ------------------------------------------------------------------ build


Series = tuple[np.ndarray, np.ndarray]  # (gross monthly returns, monthly return drag)


@dataclass
class Pair:
    name: str
    comparator: str
    family: str  # a style family or "Combination"
    p_first: int  # first month of window P


def build(
    grid0: int, century: Mapping[str, np.ndarray], tsmom: Mapping[str, np.ndarray]
) -> tuple[dict[str, Series], list[Pair]]:
    """Every scored series (name -> (gross, drag)) and the candidate/comparator pairs."""
    ser: dict[str, Series] = {}
    sdrag: dict[tuple[str, str], np.ndarray] = {}
    for st, cl in singles(BASE):
        x = century[column_name(st, cl)]
        sdrag[(st, cl)] = return_drag(single_drag_sr(st, cl), x)
    pairs: list[Pair] = []
    for sp in spec_list():
        x = century[sp.name]
        comps = components(sp.family, sp.scope)
        if comps == [(sp.family, sp.scope)]:
            dr = sdrag[(sp.family, sp.scope)]
        else:
            dr = composite_drag(
                x, [century[column_name(*c)] for c in comps], [sdrag[c] for c in comps]
            )
        ser[sp.name] = (x, dr)
        pairs.append(Pair(sp.name, sp.comparator, sp.family, post_start(sp.family, sp.scope)))
    tdr: dict[str, np.ndarray] = {}
    for col, cl in TSMOM_COLS.items():
        if cl != "All":
            tdr[col] = return_drag(TURNOVER["Trend"] * COST[cl] / BOOK_VOL[cl], tsmom[col])
            ser[col] = (tsmom[col], tdr[col])
    parts = [c for c in TSMOM_COLS if TSMOM_COLS[c] != "All"]
    ser["TSMOM"] = (
        tsmom["TSMOM"],
        composite_drag(tsmom["TSMOM"], [tsmom[c] for c in parts], [tdr[c] for c in parts]),
    )
    # combinations
    c1_keys = singles(BASE)
    c1g, c1d = combine_iv(
        [century[column_name(*k)] for k in c1_keys],
        [sdrag[k] for k in c1_keys],
        [post_start(*k) - grid0 for k in c1_keys],
        4,
    )
    ser["C1 styles-iv"] = (c1g, c1d)
    c2_keys = [f"All asset classes {s}" for s in STYLES]
    c2g, c2d = combine_iv(
        [ser[k][0] for k in c2_keys],
        [ser[k][1] for k in c2_keys],
        [post_start(s, "All") - grid0 for s in STYLES],
        2,
    )
    ser["C2 aggregates-iv"] = (c2g, c2d)
    c3g, c3d = combine_iv([ser["TSMOM"][0], c1g], [ser["TSMOM"][1], c1d], [0, 0], 2)
    ser["C3 trend-plus-styles"] = (c3g, c3d)
    for name in ("C1 styles-iv", "C2 aggregates-iv", "C3 trend-plus-styles"):
        g = ser[name][0]
        first = grid0 + int(np.argmax(np.isfinite(g)))
        pairs.append(Pair(name, "TSMOM", "Combination", max(first, YARD_FIRST)))
    return ser, pairs


def net(s: Series, mult: float) -> np.ndarray:
    return s[0] - mult * s[1]


# ------------------------------------------------------------------ run (needs the cache)


def ym_str(m: int) -> str:
    return f"{m // 12:04d}-{m % 12 + 1:02d}"


def load() -> tuple[
    int, dict[str, np.ndarray], dict[str, np.ndarray], float, float
]:  # pragma: no cover
    try:
        from grimstrade.cache import cache_root

        base = cache_root()
    except (SystemExit, KeyError, ImportError):
        base = Path("~/data/grimstrade").expanduser()
    grid0 = ym(1926, 7)
    rows = datawide2.read_xlsx_rows(base / snaps.DW3_AQR_PIN / CENTURY_FILE, CENTURY_SHEET)
    cen, s1 = to_decimal(parse_table(rows, "US Stock Selection Value", grid0, LAST))
    rows = datawide2.read_xlsx_rows(base / TSMOM_REL, TSMOM_SHEET)
    ts, s2 = to_decimal(parse_table(rows, "TSMOM", grid0, LAST))
    return grid0, cen, ts, s1, s2


def run(log: bool) -> None:  # pragma: no cover - needs the cache
    grid0, cen, ts, s1, s2 = load()
    ser, pairs = build(grid0, cen, ts)
    idx_cache: dict[int, np.ndarray] = {}

    def idx_for(n: int) -> np.ndarray:
        if n not in idx_cache:
            idx_cache[n] = stationary_indices(n, BOOT_DRAWS, BOOT_BLOCK, SEED)
        return idx_cache[n]

    res: list[dict[str, object]] = []
    for p in pairs:
        row: dict[str, object] = {
            "candidate": p.name,
            "comparator": p.comparator,
            "family": p.family,
        }
        for wname, lo, hi in (("P", p.p_first, LAST), ("R1", *R1), ("R2", *R2), ("R3", *R3)):
            out: dict[str, object] = {}
            for label, mult in (("gross", 0.0), ("x1", 1.0), ("x2", 2.0)):
                if wname != "P" and label != "x1":
                    continue
                w = window(net(ser[p.name], mult), net(ser[p.comparator], mult), grid0, lo, hi)
                if w is None:
                    continue
                a, b, first = w
                out[label] = compare(a, b, first, idx_for(len(a)))
            row[wname] = out
        pw = row["P"]
        r1 = row["R1"]
        assert isinstance(pw, dict) and isinstance(r1, dict)
        c = pw["x1"]
        d_r1 = r1["x1"]["d"] if "x1" in r1 else math.nan
        row["verdict"] = verdict(c["z"], d_r1)
        row["negative"] = negative_label(c["upper95"])
        res.append(row)
    base: list[dict[str, object]] = []
    for name in TSMOM_COLS:
        x = net(ser[name], 1.0)
        lo, hi = R3[0] - grid0, R3[1] - grid0 + 1
        xx = x[lo:hi]
        ok = np.isfinite(xx)
        base.append(
            {
                "name": name,
                "first": R3[0] + int(np.argmax(ok)),
                "last": R3[1],
                "n": int(ok.sum()),
                "sr_x1": sharpe(xx[ok]),
                "sr_gross": sharpe(ser[name][0][lo:hi][ok]),
                "maxdd": max_dd(xx[ok]),
            }
        )
    payload = {
        "idea": IDEA,
        "pin": snaps.DW3_AQR_PIN,
        "tsmom_file": TSMOM_REL,
        "unit_scale": {"century": s1, "tsmom": s2},
        "last_month": ym_str(LAST),
        "pairs": res,
        "baselines": base,
        "families": family_summary(res),
        "bars": {"pick_z": PICK_Z, "onc_z": ONC_Z, "mech_z": MECH_Z, "close_edge": CLOSE_EDGE},
    }
    RESULT_JSON.write_text(json.dumps(payload, indent=1) + "\n")
    RESULT_MD.write_text(render(payload))
    if log:
        append_rows(payload)
    print(summary(payload))


def family_summary(res: Sequence[Mapping[str, object]]) -> dict[str, dict[str, object]]:
    """Per style family: N, counts at the z lines (1x, gross, 2x, window P), best z, labels."""
    out: dict[str, dict[str, object]] = {}
    for fam in FAMILIES:
        rows = [r for r in res if r["family"] == fam]
        if not rows:
            continue
        d: dict[str, object] = {"n": len(rows)}
        for label in ("x1", "gross", "x2"):
            zs = [r["P"][label]["z"] for r in rows]  # type: ignore[index]
            d[f"counts_{label}"] = [sum(z >= line for z in zs) for line in Z_LINES]
        best = max(rows, key=lambda r: r["P"]["x1"]["z"])  # type: ignore[index]
        d["best"] = best["candidate"]
        d["best_z"] = best["P"]["x1"]["z"]  # type: ignore[index]
        d["best_d"] = best["P"]["x1"]["d"]  # type: ignore[index]
        for lab in ("strong cleaner negative", "cleaner negative", "undecided"):
            d[lab] = sum(r["negative"] == lab for r in rows)
        d["verdicts"] = {v: sum(r["verdict"] == v for r in rows) for v in ("PASS", "near", "fail")}
        d["r1_pos"] = sum(
            1
            for r in rows
            if "x1" in r["R1"] and r["R1"]["x1"]["d"] > 0  # type: ignore[index,operator]
        )
        firsts = [r["P"]["x1"]["first"] for r in rows]  # type: ignore[index]
        d["first"] = min(firsts)
        d["last"] = LAST
        out[fam] = d
    return out


def _f(x: object, nd: int = 2, sign: bool = True) -> str:
    v = float(x)  # type: ignore[arg-type]
    return f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"


def _dz(w: Mapping[str, object]) -> str:
    c = w.get("x1")
    if not isinstance(c, dict):
        return "-"
    return f"{_f(c['d'])} ({_f(c['z'])})"


def render(p: Mapping[str, object]) -> str:  # pragma: no cover - formatting
    lines = [
        "# aqr-century-bar-1 results (statistics only; written by `research/lib/aqrcentury1.py`)",
        "",
        "Card `research/cards/aqr-century-bar-1.md`. Data: AQR data library (licensed, local",
        "research use, no redistribution): Century of Factor Premia (Ilmanen, Israel, Lee,",
        "Moskowitz and Thapar 2021, updated by AQR) and Time Series Momentum factors (Moskowitz,",
        "Ooi and Pedersen 2012, updated by AQR). Every window ends 2025-10.",
        f"Bars: pick z >= {PICK_Z} (ONC end {ONC_Z}), mechanism z >= {MECH_Z}; cleaner negative:",
        f"d + 1.645 SE < +{CLOSE_EDGE} on window P. Annual Sharpe of monthly returns x sqrt(12).",
        "Window P = post-publication (decides); R1 2017-01..; R2 2019-01..; R3 1985-01.. (in",
        "sample). R columns: d (z) at 1x.",
        "",
        "## Candidates against AQR TSMOM of the same class (window P, 1x costs decide)",
        "",
        "| Candidate | Comparator | Months P | SR cand | SR comp | rho | d | SE | z (1x) | z gross"
        " | z 2x | d + 1.645 SE | alpha IR (NW t) | Verdict | Negative | R1 | R2 | R3 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---:|---:|",
    ]
    pairs = p["pairs"]
    assert isinstance(pairs, list)
    for r in pairs:
        pw = r["P"]
        c, g, x2 = pw["x1"], pw["gross"], pw["x2"]
        lines.append(
            f"| {r['candidate']} | {r['comparator']} | {c['n']} ({ym_str(c['first'])}..) | "
            f"{_f(c['sr_cand'])} | {_f(c['sr_comp'])} | {_f(c['rho'])} | {_f(c['d'])} | "
            f"{_f(c['se'], 3, False)} | {_f(c['z'])} | {_f(g['z'])} | {_f(x2['z'])} | "
            f"{_f(c['upper95'])} | {_f(c['alpha_ir'])} ({_f(c['alpha_t'])}) | {r['verdict']} | "
            f"{r['negative']} | {_dz(r['R1'])} | {_dz(r['R2'])} | {_dz(r['R3'])} |"
        )
    lines += [
        "",
        "## Families (window P)",
        "",
        "| Family | N | first P month | z >= 1.645 / 3.18 / 4.72 at 1x | gross | 2x | best (z, d) |"
        " strong cleaner neg. / cleaner neg. / undecided | R1 d > 0 |",
        "|---|---:|---|---|---|---|---|---|---:|",
    ]
    fams = p["families"]
    assert isinstance(fams, dict)
    for fam, d in fams.items():
        lines.append(
            f"| {fam} | {d['n']} | {ym_str(d['first'])} | "
            f"{'/'.join(map(str, d['counts_x1']))} | {'/'.join(map(str, d['counts_gross']))} | "
            f"{'/'.join(map(str, d['counts_x2']))} | {d['best']} ({_f(d['best_z'])}, "
            f"{_f(d['best_d'])}) | {d['strong cleaner negative']}/{d['cleaner negative']}/"
            f"{d['undecided']} | {d['r1_pos']} of {d['n']} |"
        )
    lines += [
        "",
        "## Comparators (1x costs, 1985-01..2025-10)",
        "",
        "| Series | Months | SR 1x | SR gross | Max DD |",
        "|---|---:|---:|---:|---:|",
    ]
    base = p["baselines"]
    assert isinstance(base, list)
    for b in base:
        lines.append(
            f"| {b['name']} | {b['n']} ({ym_str(b['first'])}..{ym_str(b['last'])}) | "
            f"{_f(b['sr_x1'])} | {_f(b['sr_gross'])} | {100 * b['maxdd']:.1f}% |"
        )
    return "\n".join(lines) + "\n"


def summary(p: Mapping[str, object]) -> str:  # pragma: no cover - formatting
    pairs = p["pairs"]
    assert isinstance(pairs, list)
    out = []
    for r in pairs:
        c = r["P"]["x1"]
        out.append(
            f"{r['candidate']:40s} {ym_str(c['first'])} n {c['n']:3d} d {c['d']:+.2f} "
            f"z {c['z']:+.2f} (gross {r['P']['gross']['z']:+.2f}, 2x {r['P']['x2']['z']:+.2f}) "
            f"up95 {c['upper95']:+.2f} R1 {_dz(r['R1'])} {r['verdict']} / {r['negative']}"
        )
    return "\n".join(out)


def _date_first(m: int) -> str:
    return date(m // 12, m % 12 + 1, 1).isoformat()


def _date_last(m: int) -> str:
    y, mo = m // 12, m % 12 + 1
    nxt = date(y + (mo == 12), mo % 12 + 1, 1)
    return date.fromordinal(nxt.toordinal() - 1).isoformat()


def tries_rows(p: Mapping[str, object], stamp: str) -> list[str]:
    """Eleven-cell rows, no vertical bar inside a cell."""
    rows: list[str] = []
    base, pairs, fams = p["baselines"], p["pairs"], p["families"]
    assert isinstance(base, list) and isinstance(pairs, list) and isinstance(fams, dict)
    for b in base:
        rows.append(
            f"| {stamp} | {IDEA} | {b['name']} (AQR TSMOM comparator, 1x costs, monthly x sqrt12)"
            f" | baseline | train | {_date_first(b['first'])} | {_date_last(b['last'])} | "
            f"{b['sr_x1']:.2f} | - | {100 * b['maxdd']:.1f}% | - |"
        )
    for fam, d in fams.items():
        rows.append(
            f"| {stamp} | {IDEA} | post-publication search, family {fam}: N = {d['n']} AQR "
            f"century series vs AQR TSMOM of the same class (counts as {d['n']} tries, "
            f"proposal); counts at z 1.645/3.18/4.72 1x {'/'.join(map(str, d['counts_x1']))}, "
            f"gross {'/'.join(map(str, d['counts_gross']))}, 2x "
            f"{'/'.join(map(str, d['counts_x2']))}; best {d['best']} z {d['best_z']:+.2f} d "
            f"{d['best_d']:+.2f}; strong cleaner negative {d['strong cleaner negative']}, "
            f"cleaner negative {d['cleaner negative']}, undecided {d['undecided']}; d > 0 on "
            f"2017-2025 in {d['r1_pos']} of {d['n']}; bar 4.72 cleared by "
            f"{d['counts_x1'][2]} | search | train | {_date_first(d['first'])} | "
            f"{_date_last(d['last'])} | - | - | - | - |"
        )
    for r in pairs:
        if r["family"] != "Combination":
            continue
        c = r["P"]["x1"]
        r1 = r["R1"].get("x1")
        r1s = f"d 2017-2025 {r1['d']:+.2f}" if isinstance(r1, dict) else "no 2017-2025 window"
        rows.append(
            f"| {stamp} | {IDEA} | {r['candidate']} vs {r['comparator']} (fixed inverse-vol "
            f"rule, post-publication entry, 1x costs, monthly x sqrt12): d {c['d']:+.2f} SE "
            f"{c['se']:.3f} z {c['z']:+.2f} (gross {r['P']['gross']['z']:+.2f}, 2x "
            f"{r['P']['x2']['z']:+.2f}); {r1s}; alpha IR {c['alpha_ir']:+.2f} t "
            f"{c['alpha_t']:+.2f}; {r['verdict']}, {r['negative']} | variant | train | "
            f"{_date_first(c['first'])} | {_date_last(c['last'])} | {c['sr_cand']:.2f} | - | "
            f"{100 * c['maxdd_cand']:.1f}% | - |"
        )
        for label, nm in (("gross", "gross (no costs)"), ("x2", "2x costs")):
            g = r["P"][label]
            rows.append(
                f"| {stamp} | {IDEA} | {r['candidate']} vs {r['comparator']}, {nm}: d "
                f"{g['d']:+.2f} z {g['z']:+.2f} | robustness | train | "
                f"{_date_first(g['first'])} | {_date_last(g['last'])} | {g['sr_cand']:.2f} | - | "
                f"{100 * g['maxdd_cand']:.1f}% | - |"
            )
    for row in rows:
        assert row.count("|") == 12, row
    return rows


def append_rows(p: Mapping[str, object]) -> None:  # pragma: no cover - writes the log
    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    text = TRIES.read_text()
    if not text.endswith("\n"):
        text += "\n"
    TRIES.write_text(text + "\n".join(tries_rows(p, stamp)) + "\n")


if __name__ == "__main__":  # pragma: no cover
    run(log="--log" in sys.argv[1:])
