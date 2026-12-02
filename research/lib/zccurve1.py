"""Lane zc-curve-1: keyless month-end government yield curves (2y, 5y, 10y and a short rate) for
JP, GB, CH, CA, DE, SE, NO and the US, and the duration-neutral curve trades built from them.

Sources (all keyless public files, robots.txt checked 2026-12-02; record research/zc-curve-1.md):

- US: Federal Reserve, Guerkaynak-Sack-Wright (2007) curve `feds200628.csv` (daily Svensson
  parameters, zero yields continuously compounded, 1961-).
- GB: Bank of England GLC nominal month-end spot curves (`glcnominalmonthedata.zip`, three
  .xlsx, 0.5-25 years by 0.5, 1970-; short end in months).
- CH: SNB data portal cube `rendopar` (daily Svensson parameters of the Confederation spot
  curve, 1988-); the monthly cube `rendoblim` holds monthly averages, so month-ends come from
  the parameters.
- CA: Bank of Canada zero-coupon curves (daily, 0.25-30 years by 0.25, decimals, 1986-).
- JP: Ministry of Finance JGB yields `jgbcme_all.csv` (daily par yields 1-40 years; 10y from
  1986-07).
- SE: Riksbank SWEA API (government bond benchmarks 2/5/10 years, T-bills 1/3 months; daily).
- DE: Riksbank SWEA API foreign benchmarks DEGVB5Y / DEGVB10Y (par-like benchmark yields; no
  2y; Bundesbank's own curve sits behind a bot challenge and was not fetched).
- NO: Norges Bank synthetic par yields 3/5/10 years (`government-bonds-synthetic-business-day
  .xlsx`, 1985-2021-06), then generic yields (API `GOVT_GENERIC_RATES`, 2019-); zero-coupon
  yields 2015- (API `GOVT_ZEROCOUPON`).

The raw files live under `<cache root>/zc-curve-1/<SNAPSHOT>/<cc>/` (cache root from
`local.toml`, see `local.toml.example`); nothing here is committed. Parsers are pure functions
of file text or sheet rows and are tested offline (`tests/test_zccurve1.py`).

Month index: `wide27.mi`, y * 12 + month - 1. Yields are in percent.

    uv run python -I research/lib/zccurve1.py   # coverage table from the cache
"""

from __future__ import annotations

import csv
import io
import json
import math
import sys
import zipfile
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import long_x as lx  # noqa: E402
from wide27 import mi, ym  # noqa: E402

SNAPSHOT = "2026-12-02"
COUNTRIES = ("CA", "CH", "DE", "GB", "JP", "NO", "SE", "US")
ONE = 1.0 / 12.0
TENORS = (2.0, 5.0, 10.0)
# zero curves also get each tenor minus one month (roll-down of a held zero)
ZERO_GRID = (2.0 - ONE, 2.0, 5.0 - ONE, 5.0, 10.0 - ONE, 10.0)
NO_SPLICE = mi(2019, 1)  # Norway: synthetic par yields before, generic yields from here

Curve = dict[int, dict[float, float]]  # month -> {maturity in years: yield %}


# ------------------------------------------------------------------ pure helpers


def nss(p: Sequence[float], n: float) -> float:
    """Svensson zero yield at maturity n from (b0, b1, b2, b3, tau1, tau2)."""
    b0, b1, b2, b3, t1, t2 = p
    a, c = n / t1, n / t2
    f1 = (1.0 - math.exp(-a)) / a
    f2 = f1 - math.exp(-a)
    f3 = (1.0 - math.exp(-c)) / c - math.exp(-c)
    return b0 + b1 * f1 + b2 * f2 + b3 * f3


def month_end[T](daily: Mapping[date, T]) -> dict[int, T]:
    """Last observation of each calendar month, keyed by month index."""
    out: dict[int, T] = {}
    last: dict[int, date] = {}
    for d, v in daily.items():
        m = mi(d.year, d.month)
        if m not in last or d > last[m]:
            last[m], out[m] = d, v
    return dict(sorted(out.items()))


def interp(curve: Mapping[float, float], n: float) -> float | None:
    """Linear interpolation of a yield curve at n; None outside its range (no extrapolation)."""
    ks = sorted(curve)
    if not ks or n < ks[0] - 1e-9 or n > ks[-1] + 1e-9:
        return None
    for k0, k1 in zip(ks, ks[1:], strict=False):
        if k0 - 1e-9 <= n <= k1 + 1e-9:
            if k1 == k0:
                return curve[k0]
            w = (n - k0) / (k1 - k0)
            return curve[k0] + w * (curve[k1] - curve[k0])
    return curve[ks[0]]


def zero_return(y0: float, y1: float, n: float) -> float:
    """One-month return (decimal) of an n-year zero bought at yield y0 (%, continuously
    compounded) and sold a month later at y1, the (n - 1/12)-year yield then."""
    return math.exp(n * y0 / 100.0 - (n - ONE) * y1 / 100.0) - 1.0


def par_duration(y: float, n: float) -> float:
    """Modified duration of an n-year par bond at yield y (%, semiannual)."""
    yd = y / 100.0
    if abs(yd) < 1e-9:
        return n
    return (1.0 - (1.0 + yd / 2.0) ** (-2.0 * n)) / yd


def trade(
    curve: Curve, kind: str, long_n: float, short_n: float, short_rate: Mapping[int, float]
) -> dict[int, float]:
    """Monthly excess return (%) of the duration-neutral curve trade dated by the month it ends:
    long one unit of the long_n bond, short h units of the short_n bond, h = duration ratio at
    the start of the month, the cash (h - 1) earning the short rate of the start month:
    (R_long - rf) - h (R_short - rf). `kind` 'zero': zero bonds, h = long_n / short_n, roll-down
    from the (n - 1/12) yield when the curve has it (else the n yield); 'par': constant-maturity
    par bonds repriced at the next month's yield (`long_x.bond_step`, no roll-down), h = ratio of
    par modified durations."""
    out: dict[int, float] = {}
    for m in sorted(curve):
        a, b = curve.get(m - 1), curve[m]
        if a is None or m - 1 not in short_rate:
            continue
        if long_n not in a or short_n not in a or long_n not in b or short_n not in b:
            continue
        rf = short_rate[m - 1] / 100.0 / 12.0
        if kind == "zero":
            rl = zero_return(a[long_n], b.get(long_n - ONE, b[long_n]), long_n)
            rs = zero_return(a[short_n], b.get(short_n - ONE, b[short_n]), short_n)
            h = long_n / short_n
        elif kind == "par":
            rl = lx.bond_step(a[long_n], b[long_n], long_n, ONE)
            rs = lx.bond_step(a[short_n], b[short_n], short_n, ONE)
            h = par_duration(a[long_n], long_n) / par_duration(a[short_n], short_n)
        else:
            raise ValueError(kind)
        out[m] = 100.0 * ((rl - rf) - h * (rs - rf))
    return out


def on_grid(curve: Mapping[float, float], grid: Sequence[float] = ZERO_GRID) -> dict[float, float]:
    """A month's zero curve read (interpolated) at the grid points it covers."""
    out = {}
    for n in grid:
        v = interp(curve, n)
        if v is not None:
            out[n] = v
    return out


# ------------------------------------------------------------------ parsers (pure)


def _float(s: str) -> float | None:
    s = s.strip()
    if s in ("", "-", "na", "NA", "NaN", "ND", "."):
        return None
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return None


def parse_gsw(text: str) -> dict[date, tuple[float, ...]]:
    """Daily Svensson parameters (BETA0..3, TAU1, TAU2) from feds200628.csv; rows with any NA
    dropped."""
    lines = text.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith("Date,"))
    rd = csv.reader(lines[i:])
    hdr = next(rd)
    cols = [hdr.index(c) for c in ("BETA0", "BETA1", "BETA2", "BETA3", "TAU1", "TAU2")]
    out: dict[date, tuple[float, ...]] = {}
    for r in rd:
        if not r or len(r) < len(hdr):
            continue
        vals = [_float(r[c]) for c in cols]
        if any(v is None for v in vals):
            continue
        p = tuple(float(v) for v in vals if v is not None)
        if p[4] <= 0 or (p[5] <= 0 and p[3] != 0):
            continue
        out[date.fromisoformat(r[0])] = p if p[5] > 0 else (*p[:5], 1.0)
    return out


def parse_snb_params(text: str) -> dict[date, tuple[float, ...]]:
    """Daily Svensson parameters (b0..b3, t1, t2) from SNB cube rendopar (csv, ';')."""
    by: dict[date, dict[str, float]] = {}
    for r in csv.reader(io.StringIO(text.lstrip("﻿")), delimiter=";"):
        if len(r) != 3 or len(r[0]) != 10 or r[0] == "Date":
            continue
        v = _float(r[2])
        if v is None:
            continue
        by.setdefault(date.fromisoformat(r[0]), {})[r[1]] = v
    keys = ("b0", "b1", "b2", "b3", "t1", "t2")
    return {
        d: tuple(p[k] for k in keys)
        for d, p in sorted(by.items())
        if all(k in p for k in keys) and p["t1"] > 0 and p["t2"] > 0
    }


def parse_boc(text: str) -> dict[date, dict[float, float]]:
    """Bank of Canada zero curves: daily {maturity: yield %} (file holds decimals; 'na' gaps)."""
    rd = csv.reader(io.StringIO(text), skipinitialspace=True)
    hdr = next(rd)
    # ZC025YR -> 0.25; a trailing empty column gets None
    mats = [int(h.strip()[2:-2]) / 100.0 if h.strip().startswith("ZC") else None for h in hdr[1:]]
    out: dict[date, dict[float, float]] = {}
    for r in rd:
        if not r or not r[0].strip():
            continue
        c = {}
        for n, s in zip(mats, r[1:], strict=False):
            v = _float(s)
            if n is not None and v is not None:
                c[n] = 100.0 * v
        if c:
            out[date.fromisoformat(r[0].strip())] = c
    return out


def parse_mof(text: str) -> dict[date, dict[float, float]]:
    """MoF JGB par yields: daily {maturity: yield %} ('-' gaps); dates like 1974/9/24."""
    out: dict[date, dict[float, float]] = {}
    hdr: list[float] | None = None
    for r in csv.reader(io.StringIO(text.lstrip("﻿"))):
        if r and r[0] == "Date":
            hdr = [float(h.rstrip("Y")) for h in r[1:] if h.strip()]
            continue
        if hdr is None or not r or "/" not in r[0]:
            continue
        y, mo, dd = (int(x) for x in r[0].split("/"))
        c = {}
        for n, s in zip(hdr, r[1:], strict=False):
            v = _float(s)
            if v is not None:
                c[n] = v
        if c:
            out[date(y, mo, dd)] = c
    return out


def parse_swea(text: str) -> dict[date, float]:
    """Riksbank SWEA observations JSON: [{date, value}, ...]."""
    return {
        date.fromisoformat(o["date"]): float(o["value"])
        for o in json.loads(text)
        if o.get("value") is not None
    }


def parse_nb_csv(text: str, tenor: str) -> dict[date, float]:
    """Norges Bank API csv (';'): one tenor's daily observations (TIME_PERIOD, OBS_VALUE)."""
    rd = csv.reader(io.StringIO(text.lstrip("﻿")), delimiter=";")
    hdr = next(rd)
    it, ip, iv = hdr.index("TENOR"), hdr.index("TIME_PERIOD"), hdr.index("OBS_VALUE")
    out: dict[date, float] = {}
    for r in rd:
        if len(r) <= iv or r[it] != tenor or len(r[ip]) != 10:
            continue
        v = _float(r[iv])
        if v is not None:
            out[date.fromisoformat(r[ip])] = v
    return out


def parse_nb_rows(rows: Sequence[Sequence[str]]) -> dict[date, float]:
    """Norges Bank synthetic-yield sheet rows: ['', 'YYYY-MM-DD', value]."""
    out: dict[date, float] = {}
    for r in rows:
        if len(r) < 3 or len(r[1]) != 10 or r[1][4] != "-":
            continue
        v = _float(r[2])
        if v is not None:
            out[date.fromisoformat(r[1])] = v
    return out


def excel_date(serial: float) -> date:
    return date(1899, 12, 30) + timedelta(days=int(serial))


def parse_boe_rows(rows: Sequence[Sequence[str]]) -> dict[date, dict[float, float]]:
    """BoE GLC sheet rows: a 'years:' row of maturities, then rows of Excel-serial date + yields."""
    mats: list[float | None] | None = None
    out: dict[date, dict[float, float]] = {}
    for r in rows:
        if not r:
            continue
        if r[0].strip().lower().startswith("years"):
            mats = [_float(x) for x in r[1:]]
            continue
        d = _float(r[0])
        if mats is None or d is None or d < 1000:
            continue
        c = {}
        for n, s in zip(mats, r[1:], strict=False):
            v = _float(s)
            if n is not None and v is not None:
                c[round(n, 4)] = v
        if c:
            out[excel_date(d)] = c
    return out


# ------------------------------------------------------------------ cache (needs the files)


def root() -> Path:  # pragma: no cover - needs the cache
    """`<[cache] root of local.toml>/zc-curve-1/<SNAPSHOT>`; ~/data/grimstrade when local.toml
    or its [cache] section is missing (the lane rules' default)."""
    from grimstrade.cache import cache_root

    try:
        base = cache_root()
    except (SystemExit, KeyError):
        base = Path("~/data/grimstrade").expanduser()
    return base / "zc-curve-1" / SNAPSHOT


def _read(rel: str) -> str:  # pragma: no cover - needs the cache
    return (root() / rel).read_text(encoding="utf-8-sig", errors="replace")


def _boe() -> dict[date, dict[float, float]]:  # pragma: no cover - needs the cache
    out: dict[date, dict[float, float]] = {}
    z = root() / "gb" / "glcnominalmonthedata.zip"
    tmp = root() / "gb" / "x"
    with zipfile.ZipFile(z) as zf:
        names = sorted(n for n in zf.namelist() if n.endswith(".xlsx"))
        for n in names:
            p = tmp / n
            if not p.exists():
                zf.extract(n, tmp)
            spot = parse_boe_rows(lx.xlsx_rows(p, "4. spot curve"))
            short = parse_boe_rows(lx.xlsx_rows(p, "3. spot, short end"))
            for d, c in spot.items():
                s = short.get(d, {})
                out[d] = {**{k: v for k, v in s.items() if k < 0.5}, **c}
    return out


def curve(cc: str) -> tuple[str, Curve]:  # pragma: no cover - needs the cache
    """(kind, month-end curve) for one country; kind 'zero' or 'par'. Zero curves are read at
    ZERO_GRID plus their short end (0.25 or 1/12 where the source has it); par curves at
    2/5/10 years where present, plus a short bill rate under its own maturity where present."""
    if cc == "US":
        ps = month_end(parse_gsw(_read("us/feds200628.csv")))
        return "zero", {m: {n: nss(p, n) for n in ZERO_GRID} for m, p in ps.items()}
    if cc == "CH":
        ps = month_end(parse_snb_params(_read("ch/rendopar.csv")))
        return "zero", {m: {n: nss(p, n) for n in ZERO_GRID} for m, p in ps.items()}
    if cc == "CA":
        me = month_end(parse_boc(_read("ca/boc_zero_all.csv")))
        return "zero", {
            m: {**on_grid(c), **({0.25: c[0.25]} if 0.25 in c else {})} for m, c in me.items()
        }
    if cc == "GB":
        me = month_end(_boe())
        out: Curve = {}
        for m, c in me.items():
            g = on_grid({k: v for k, v in c.items() if k >= 0.5})
            one = c.get(round(ONE, 4))  # BoE short end: maturities rounded to 4 decimals
            if one is not None:
                g[ONE] = one
            if 0.25 in c:
                g[0.25] = c[0.25]
            out[m] = g
        return "zero", out
    if cc == "JP":
        me = month_end(parse_mof(_read("jp/jgbcme_all.csv")))
        return "par", {m: {n: c[n] for n in TENORS if n in c} for m, c in me.items()}
    if cc == "SE":
        ids = {
            2.0: "SEGVB2YC",
            5.0: "SEGVB5YC",
            10.0: "SEGVB10YC",
            ONE: "SETB1MBENCHC",
            0.25: "SETB3MBENCH",
        }
        return "par", _stack(
            {n: month_end(parse_swea(_read(f"se/{s}.json"))) for n, s in ids.items()}
        )
    if cc == "DE":
        ids = {5.0: "DEGVB5Y", 10.0: "DEGVB10Y"}
        return "par", _stack(
            {n: month_end(parse_swea(_read(f"se/{s}.json"))) for n, s in ids.items()}
        )
    if cc == "NO":
        p = root() / "no" / "government-bonds-synthetic-business-day.xlsx"
        syn = {n: month_end(parse_nb_rows(lx.xlsx_rows(p, f"{int(n)} years"))) for n in (5.0, 10.0)}
        gen_text = _read("no/gen_B.csv")
        gen = {n: month_end(parse_nb_csv(gen_text, f"{int(n)}Y")) for n in (5.0, 10.0)}
        bills = month_end(parse_nb_csv(gen_text, "3M"))
        tb = root() / "no" / "treasury-bills-synthetic-business-day.xlsx"
        bills_syn = month_end(parse_nb_rows(lx.xlsx_rows(tb, "3 months")))
        zc2 = month_end(parse_nb_csv(_read("no/zc_2Y.csv"), "2Y"))
        series: dict[float, dict[int, float]] = {}
        for n in (5.0, 10.0):
            series[n] = {
                **{m: v for m, v in syn[n].items() if m < NO_SPLICE},
                **{m: v for m, v in gen[n].items() if m >= NO_SPLICE},
            }
        series[0.25] = {
            **{m: v for m, v in bills_syn.items() if m < NO_SPLICE},
            **{m: v for m, v in bills.items() if m >= NO_SPLICE},
        }
        series[2.0] = zc2  # zero-coupon, 2015- only (not used in par trades)
        return "par", _stack(series)
    raise ValueError(cc)


def _stack(series: Mapping[float, Mapping[int, float]]) -> Curve:
    out: Curve = {}
    for n, s in series.items():
        for m, v in s.items():
            out.setdefault(m, {})[n] = v
    return dict(sorted(out.items()))


def span(c: Curve, n: float, first: int = mi(1985, 1)) -> str:
    """'YYYY-MM .. YYYY-MM (gaps g)' of the months (from `first`) where maturity n is present."""
    ms = [m for m, v in c.items() if n in v and m >= first]
    if not ms:
        return "-"
    gaps = (max(ms) - min(ms) + 1) - len(ms)
    return f"{ym(min(ms))} .. {ym(max(ms))}" + (f" ({gaps} gaps)" if gaps else "")


def coverage(curves: Mapping[str, tuple[str, Curve]]) -> list[str]:
    """Markdown coverage table: month-end spans per maturity and country."""
    out = [
        "| Country | kind | 2y | 5y | 10y | short end in the source |",
        "|---|---|---|---|---|---|",
    ]
    for cc in COUNTRIES:
        kind, c = curves[cc]
        sh = [f"{lab} {span(c, n)}" for n, lab in ((ONE, "1m"), (0.25, "3m")) if span(c, n) != "-"]
        out.append(
            f"| {cc} | {kind} | {span(c, 2.0)} | {span(c, 5.0)} | {span(c, 10.0)} | "
            f"{'; '.join(sh) or 'none (W66 cached 3m)'} |"
        )
    return out


def main() -> None:  # pragma: no cover - needs the cache
    curves = {cc: curve(cc) for cc in COUNTRIES}
    for s in coverage(curves):
        print(s)


if __name__ == "__main__":  # pragma: no cover
    main()
