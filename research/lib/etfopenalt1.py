"""Fidelity of open proxies for the runner's four ETFs (etf-open-alternatives-1).

Reads only files already in the cache; no network. Prints statistics only, never a price row.
- ETF side: the held price bars of the old price host (P0), dividend-adjusted closes
  (`p0-held/2026-11-13T0543Z/adj/`), read-only, as a one-off fidelity diagnostic.
- TLT proxy: constant-maturity par bond rebuilt daily from the US Treasury daily par yield
  curve (20-year; variant: mean of 20- and 30-year), `long_x.bond_returns` (method fixed on
  the record before any number).
- GLD proxy: World Bank Pink Sheet monthly gold (CC BY 4.0), a monthly AVERAGE price.
- SPY / QQQ proxy: Ken French daily US market return (Mkt-RF + RF) and, for QQQ, the
  value-weighted HiTec industry of the 10-industry file; published with a lag of a month or
  more, so a backtest proxy only.
Every window ends at `long_x.LAST` (2025-10-31): the held-out year is not read.

Run: uv run python research/lib/etfopenalt1.py
"""

from __future__ import annotations

import csv
import io
import math
import sys
import zipfile
from collections.abc import Sequence
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from long_x import LAST, bond_returns, parse_pink, stats_pair, xlsx_rows  # noqa: E402

from grimstrade.cache import cache_root  # noqa: E402

P0 = "p0-held/2026-11-13T0543Z/adj"
CURVE = "treasury/2026-11-12"
FRENCH = "french/2026-11-12"
PINK = "data-long-3/worldbank/2026-12-07/CMO-Historical-Data-Monthly.xlsx"
RUNNER_START = date(2024, 12, 2)  # first month of the runner's stored bars
BLEND_START = date(2006, 2, 9)  # the 30-year par yield is absent 2002-02 to 2006-02

Series = list[tuple[date, float]]


def etf_tr(root: Path, sym: str) -> Series:
    out: Series = []
    with (root / P0 / f"{sym}.csv").open() as f:
        for r in csv.DictReader(f):
            d = date.fromisoformat(r["date"])
            if d <= LAST:
                out.append((d, float(r["close"])))
    return out


def log_returns(px: Series) -> dict[date, float]:
    return {d1: math.log(p1 / p0) for (_, p0), (d1, p1) in zip(px, px[1:], strict=False)}


def par_yields(root: Path, col: str) -> Series:
    rows: dict[date, float] = {}
    for p in sorted((root / CURVE).glob("yield-curve-*.csv")):
        with p.open() as f:
            for r in csv.DictReader(f):
                v = (r.get(col) or "").strip()
                if not v or v.upper() == "N/A":
                    continue
                d = datetime.strptime(r["Date"].strip(), "%m/%d/%Y").date()
                if d <= LAST:
                    rows[d] = float(v)
    return sorted(rows.items())


def french_daily(root: Path, zname: str, cols: Sequence[str]) -> dict[str, dict[date, float]]:
    """First block of a French daily csv: {column: {date: log return}} (file gives percent)."""
    with zipfile.ZipFile(root / FRENCH / zname) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    out: dict[str, dict[date, float]] = {c: {} for c in cols}
    header: list[str] | None = None
    for row in csv.reader(io.StringIO(text)):
        cells = [c.strip() for c in row]
        if header is None:
            if len(cells) > 1 and cells[0] == "" and all(c in cells for c in cols if c != "MKT"):
                header = cells
            continue
        if not cells or not cells[0].isdigit() or len(cells[0]) != 8:
            if header is not None and any(out[c] for c in out):
                break
            continue
        d = datetime.strptime(cells[0], "%Y%m%d").date()
        if d > LAST:
            continue
        rec = dict(zip(header, cells, strict=False))
        for c in cols:
            v = float(rec["Mkt-RF"]) + float(rec["RF"]) if c == "MKT" else float(rec[c])
            out[c][d] = math.log1p(v / 100.0)
    return out


def paired(
    a: dict[date, float], b: dict[date, float], start: date, end: date = LAST
) -> tuple[list[float], list[float]]:
    days = sorted(d for d in a.keys() & b.keys() if start <= d <= end)
    return [a[d] for d in days], [b[d] for d in days]


def to_monthly(r: dict[date, float]) -> dict[date, float]:
    out: dict[date, float] = {}
    for d, v in r.items():
        k = date(d.year, d.month, 1)
        out[k] = out.get(k, 0.0) + v
    return out


def common_daily_returns(px: Series, other: Series) -> tuple[dict[date, float], dict[date, float]]:
    """Log returns of two level series over the same steps (their common dates)."""
    a, b = dict(px), dict(other)
    days = sorted(a.keys() & b.keys())
    ra = {d1: math.log(a[d1] / a[d0]) for d0, d1 in zip(days, days[1:], strict=False)}
    rb = {d1: math.log(b[d1] / b[d0]) for d0, d1 in zip(days, days[1:], strict=False)}
    return ra, rb


def bond_level(yields: Series, maturity: float) -> Series:
    lvl, out = 1.0, [(yields[0][0], 1.0)]
    for d, r in bond_returns(yields, maturity):
        lvl *= 1.0 + r
        out.append((d, lvl))
    return out


def beta(a: Sequence[float], b: Sequence[float]) -> float:
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b, strict=True))
    return cov / sum((y - mb) ** 2 for y in b)


def line(name: str, a: Sequence[float], b: Sequence[float], per_year: int, span: str) -> str:
    s = stats_pair(a, b, per_year)
    return (
        f"| {name} | {span} | {int(s['n'])} | {s['corr']:.3f} | {100 * s['te']:.2f}% | "
        f"{100 * s['gap']:+.2f}% | {beta(a, b):.2f} |"
    )


def span(a: dict[date, float], b: dict[date, float], start: date) -> str:
    days = sorted(d for d in a.keys() & b.keys() if start <= d <= LAST)
    return f"{days[0]:%Y-%m} to {days[-1]:%Y-%m}"


def main() -> None:
    root = cache_root()
    print(
        "| Proxy vs ETF (ETF minus proxy) | Window | Steps | Corr | TE a year | Gap a year | Beta |"
    )  # noqa: E501
    print("|---|---|---:|---:|---:|---:|---:|")

    # TLT: Treasury par yields, 20y and the 20/30 mean
    tlt = etf_tr(root, "TLT")
    y20 = par_yields(root, "20 Yr")
    y30 = dict(par_yields(root, "30 Yr"))
    yblend = [(d, (v + y30[d]) / 2.0) for d, v in y20 if d in y30 and d >= BLEND_START]
    for label, ys in (("TLT vs 20y par bond", y20), ("TLT vs 20/30y blend", yblend)):
        ra, rb = common_daily_returns(tlt, bond_level(ys, 20.0))
        first = date(2002, 8, 1) if ys is y20 else BLEND_START
        for start, per in ((first, "full"), (RUNNER_START, "runner era")):
            a, b = paired(ra, rb, start)
            print(line(f"{label}, daily ({per})", a, b, 252, span(ra, rb, start)))
        ma, mb = to_monthly(ra), to_monthly(rb)
        m0 = date(2002, 9, 1) if ys is y20 else date(2006, 3, 1)
        a, b = paired(ma, mb, m0)
        print(line(f"{label}, monthly", a, b, 12, span(ma, mb, m0)))

    # GLD: Pink Sheet monthly average gold
    gld = log_returns(etf_tr(root, "GLD"))
    pink = parse_pink(xlsx_rows(root / PINK, "Monthly Prices"))
    gold = next(v for k, v in pink.items() if k.strip().lower() == "gold")
    rgold = {d1: math.log(p1 / p0) for (_, p0), (d1, p1) in zip(gold, gold[1:], strict=False)}
    gm = to_monthly(gld)
    gm = {d: v for d, v in gm.items() if d > date(2004, 11, 1)}  # first full GLD month 2004-12
    a, b = paired(gm, rgold, date(2004, 12, 1))
    print(
        line(
            "GLD (month end) vs monthly-average gold", a, b, 12, span(gm, rgold, date(2004, 12, 1))
        )
    )
    # the averaging effect alone: GLD's own monthly average vs the same
    g_px = etf_tr(root, "GLD")
    avg: dict[date, list[float]] = {}
    for d, p in g_px:
        avg.setdefault(date(d.year, d.month, 1), []).append(p)
    gavg = sorted((k, sum(v) / len(v)) for k, v in avg.items() if k >= date(2004, 12, 1))
    rga = {d1: math.log(p1 / p0) for (_, p0), (d1, p1) in zip(gavg, gavg[1:], strict=False)}
    a, b = paired(rga, rgold, date(2005, 1, 1))
    print(
        line(
            "GLD (monthly average) vs monthly-average gold",
            a,
            b,
            12,
            span(rga, rgold, date(2005, 1, 1)),
        )
    )

    # SPY, QQQ: French daily market and HiTec
    ff = french_daily(root, "F-F_Research_Data_Factors_daily_CSV.zip", ["MKT"])["MKT"]
    ind = french_daily(root, "10_Industry_Portfolios_daily_CSV.zip", ["HiTec"])["HiTec"]
    for sym, start in (("SPY", date(1993, 2, 1)), ("QQQ", date(1999, 4, 1))):
        r = log_returns(etf_tr(root, sym))
        for pname, p in (("US market", ff), ("HiTec industry", ind)):
            if sym == "SPY" and pname != "US market":
                continue
            a, b = paired(r, p, start)
            print(line(f"{sym} vs {pname}, daily", a, b, 252, span(r, p, start)))
            a, b = paired(r, p, RUNNER_START)
            print(
                line(f"{sym} vs {pname}, daily (runner era)", a, b, 252, span(r, p, RUNNER_START))
            )
            mr, mp = to_monthly(r), to_monthly(p)
            ms = date(start.year, start.month + 1, 1) if start.month < 12 else start
            a, b = paired(mr, mp, ms)
            print(line(f"{sym} vs {pname}, monthly", a, b, 12, span(mr, mp, ms)))


if __name__ == "__main__":
    main()
