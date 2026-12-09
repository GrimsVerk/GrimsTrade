"""Open proxies for the runner's four ETFs: P0-free checks (etf-open-alternatives-1).

Reads only open files already in the cache; no network; no ETF price file of any kind (the
only ETF closes held are frozen for reproduction, CoS 2026-12-08, so fidelity to the ETFs is
not measured here). Prints statistics and dates only, never a data row.
- TLT proxy model sensitivity: the 20-year Treasury par bond against the 20/30-year blend
  (both from the US Treasury daily par yield curve, `long_x.bond_returns`).
- How far apart the two equity proxies are: Ken French daily US market (Mkt-RF + RF) against
  the value-weighted HiTec industry of the 10-industry file.
- Publication lag seen in the cached snapshots: newest row against the fetch time.
Every statistic window ends at `long_x.LAST` (2025-10-31): the held-out year is not read.

Run: uv run python research/lib/etfopenalt1.py
"""

from __future__ import annotations

import csv
import io
import json
import math
import sys
import zipfile
from collections.abc import Sequence
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from long_x import LAST, bond_returns, stats_pair  # noqa: E402
from snaps import FRENCH_PIN, TREASURY_CURVE_PIN  # noqa: E402

from grimstrade.cache import cache_root  # noqa: E402

CURVE = TREASURY_CURVE_PIN
FRENCH = FRENCH_PIN
FACTORS = "F-F_Research_Data_Factors_daily_CSV.zip"
INDUSTRY = "10_Industry_Portfolios_daily_CSV.zip"
BLEND_START = date(2006, 2, 9)  # the 30-year par yield is absent 2002-02 to 2006-02
RECENT = date(2024, 12, 2)

Series = list[tuple[date, float]]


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


def newest_curve_day(root: Path) -> date:
    days = []
    for p in (root / CURVE).glob("yield-curve-*.csv"):
        with p.open() as f:
            days += [
                datetime.strptime(r["Date"].strip(), "%m/%d/%Y").date() for r in csv.DictReader(f)
            ]
    return max(days)


def french_text(root: Path, zname: str) -> str:
    with zipfile.ZipFile(root / FRENCH / zname) as z:
        return z.read(z.namelist()[0]).decode("latin-1")


def french_daily(text: str, col: str) -> dict[date, float]:
    """First block of a French daily csv: {date: log return} (the file gives percent)."""
    out: dict[date, float] = {}
    header: list[str] | None = None
    for row in csv.reader(io.StringIO(text)):
        cells = [c.strip() for c in row]
        if header is None:
            if len(cells) > 1 and cells[0] == "":
                header = cells
            continue
        if not cells or not cells[0].isdigit() or len(cells[0]) != 8:
            if out:
                break
            continue
        d = datetime.strptime(cells[0], "%Y%m%d").date()
        if d > LAST:
            continue
        rec = dict(zip(header, cells, strict=False))
        v = float(rec["Mkt-RF"]) + float(rec["RF"]) if col == "MKT" else float(rec[col])
        out[d] = math.log1p(v / 100.0)
    return out


def newest_french_day(text: str) -> date:
    days = [r[0].strip() for r in csv.reader(io.StringIO(text)) if r and r[0].strip().isdigit()]
    return max(datetime.strptime(d, "%Y%m%d").date() for d in days if len(d) == 8)


def fetched_at(root: Path, rel: str) -> datetime:
    with (root / "manifest.jsonl").open() as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("path") == rel:
                return datetime.fromisoformat(rec["fetched_at"].replace("Z", "+00:00"))
    raise SystemExit(f"{rel}: not in the cache manifest")


def bond_log_returns(yields: Series) -> dict[date, float]:
    return {d: math.log1p(r) for d, r in bond_returns(yields, 20.0)}


def paired(
    a: dict[date, float], b: dict[date, float], start: date
) -> tuple[list[float], list[float]]:
    days = sorted(d for d in a.keys() & b.keys() if start <= d <= LAST)
    return [a[d] for d in days], [b[d] for d in days]


def to_monthly(r: dict[date, float]) -> dict[date, float]:
    out: dict[date, float] = {}
    for d, v in r.items():
        k = date(d.year, d.month, 1)
        out[k] = out.get(k, 0.0) + v
    return out


def beta(a: Sequence[float], b: Sequence[float]) -> float:
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    cov = sum((x - ma) * (y - mb) for x, y in zip(a, b, strict=True))
    return cov / sum((y - mb) ** 2 for y in b)


def row(name: str, a: dict[date, float], b: dict[date, float], start: date, per_year: int) -> str:
    x, y = paired(a, b, start)
    days = sorted(d for d in a.keys() & b.keys() if start <= d <= LAST)
    s = stats_pair(x, y, per_year)
    return (
        f"| {name} | {days[0]:%Y-%m} to {days[-1]:%Y-%m} | {int(s['n'])} | {s['corr']:.3f} | "
        f"{100 * s['te']:.2f}% | {100 * s['gap']:+.2f}% | {beta(x, y):.2f} |"
    )


def main() -> None:
    root = cache_root()
    print("| Pair (first minus second) | Window | Steps | Corr | TE a year | Gap a year | Beta |")
    print("|---|---|---:|---:|---:|---:|---:|")

    y20 = par_yields(root, "20 Yr")
    y30 = dict(par_yields(root, "30 Yr"))
    yb = [(d, (v + y30[d]) / 2.0) for d, v in y20 if d in y30 and d >= BLEND_START]
    b20 = {d: v for d, v in bond_log_returns(y20).items() if d > BLEND_START}
    bbl = bond_log_returns(yb)
    print(row("20/30y blend vs 20y par bond, daily", bbl, b20, BLEND_START, 252))
    print(
        row(
            "20/30y blend vs 20y par bond, monthly",
            to_monthly(bbl),
            to_monthly(b20),
            date(2006, 3, 1),
            12,
        )
    )

    ftxt, itxt = french_text(root, FACTORS), french_text(root, INDUSTRY)
    mkt, hitec = french_daily(ftxt, "MKT"), french_daily(itxt, "HiTec")
    for start, label in ((date(1999, 4, 1), "1999-04 on"), (RECENT, "2024-12 on")):
        print(row(f"HiTec vs US market, daily ({label})", hitec, mkt, start, 252))
    print(
        row("HiTec vs US market, monthly", to_monthly(hitec), to_monthly(mkt), date(1999, 5, 1), 12)
    )

    print()
    print("| Snapshot | Newest row | Fetched (UTC) | Days from newest row to fetch |")
    print("|---|---|---|---:|")
    for rel, newest in (
        (f"{FRENCH}/{FACTORS}", newest_french_day(ftxt)),
        (f"{FRENCH}/{INDUSTRY}", newest_french_day(itxt)),
        (f"{CURVE}/yield-curve-2026.csv", newest_curve_day(root)),
    ):
        t = fetched_at(root, rel)
        print(f"| `{rel}` | {newest} | {t:%Y-%m-%d %H:%M} | {(t.date() - newest).days} |")
    with zipfile.ZipFile(root / FRENCH / FACTORS) as z:
        built = datetime(*z.infolist()[0].date_time[:6])
    print(f"\nFrench daily factors file inside the zip dated {built:%Y-%m-%d} (build day).")


if __name__ == "__main__":
    main()
