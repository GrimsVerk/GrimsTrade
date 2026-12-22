"""Builds every verdict, near-copy and page file from the reduced filings.

Usage: python -m fundtwins.site --data DIR --out DIR
"""

from __future__ import annotations

import argparse
import csv
import pickle
import sys
from collections import Counter
from collections.abc import Sequence
from pathlib import Path

from fundtwins import annual, build, tables
from fundtwins.assemble import by_ticker, kinds, names, records
from fundtwins.build import Record
from fundtwins.pipeline import CUT

# The yardstick shelf, fixed before any result was seen: cheap, large, plain index funds, all
# alive over the whole window. Nobody needs skill to buy these.
SHELF_GROUPS = (
    "VTI VUG VTV VO VB VBR VBK USMV MTUM QUAL",  # US shares
    "VGT VHT VFH VDE VPU VDC VCR VIS VAW VOX VNQ",  # US sectors
    "VEA VWO VSS VGK VPL EWJ MCHI VNQI",  # abroad
    "BND BSV BIV BLV VGIT VGLT VCSH VCIT VCLT VMBS SCHP USHY",  # US bonds
    "MUB SUB BNDX VWOB FLOT PFF CWB BKLN",  # other income
)
SHELF = [t for group in SHELF_GROUPS for t in group.split()]
CASH = "BIL"
FIRST_FULL = 2019 * 12 + 8  # 2019-09: from here every fund's monthly filings are public
FEATURED = ("SPY", "QQQ", "GLD")


def pick(rs: Sequence[Record], ticker: str) -> Record:
    found = [r for r in rs if r.ticker == ticker]
    if not found:
        raise LookupError(ticker)
    return max(found, key=lambda r: (len(r.returns), r.assets))


def money(x: float) -> str:
    if x >= 1e12:
        return f"${x / 1e12:.1f} trillion"
    return f"${x / 1e9:.1f} billion" if x >= 1e9 else f"${x / 1e6:.0f} million"


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    cut = tables.month(CUT)
    assert cut is not None
    rs = records(a.data)
    print("classes", len(rs), "funds", len({r.series for r in rs}), flush=True)
    with (a.data / "records.pickle").open("wb") as f:
        pickle.dump(rs, f)  # for looking into single pairs afterwards
    shelf = []
    for t in SHELF:
        try:
            r = pick(rs, t)
        except LookupError:
            print("yardstick missing:", t)
            continue
        if set(range(FIRST_FULL, cut + 1)) <= set(r.returns):
            shelf.append(r)
        else:
            print("yardstick too short:", t, len(r.returns))
    rated = build.rate_all(rs, shelf, pick(rs, CASH), cut)
    print("rated", len(rated), flush=True)
    ticks = by_ticker(a.data)
    fund_name, class_name = names(a.data)
    years = annual.read(sorted((a.data / "rr").glob("*_num.csv")))
    known = {
        s: (fund_name.get(s, ""), *class_name.get(annual.longest(c)[0], ("", "")))
        for s, c in years.items()
    }
    series_ticker = {
        ticks[t][0]: t for t in [*annual.SHELF, annual.CASH] if t in ticks and ticks[t][0] in years
    }
    print("yearly shelf", len(series_ticker), "of", len(annual.SHELF) + 1, flush=True)
    build.add_years(rs, rated, years, series_ticker, known, kinds(a.data), cut)
    print("rated with yearly returns too", len(rated), flush=True)
    twins = build.find_twins(rs, cut)
    over = build.overpaid(rs, twins)
    rep = build.representative(rs, rated)
    by = {r.id: r for r in rs}
    tally = Counter(rated[i].verdict for i in rated if i in rep)
    closed = sum(1 for i in rated if i in rep and by[i].closed)
    total, held = sum(over.values()), 0.0
    held = sum({r.series: r.assets for r in rs if r.series in over}.values())
    funds = sum(tally.values())
    print(tally, "closed", closed, "twins", len(twins), "funds overpaying", len(over))
    print("overpaid", money(total), "on", money(held))
    meta: dict[str, object] = {
        "featured": [pick(rs, t).id for t in FEATURED],
        "cut": CUT,
        "counts": dict(tally),
        "rated": funds,
        "closed": closed,
        "twins": len(over),
        "overpaid": round(total),
        "assets": round(held),
    }
    build.write(a.out, rs, rated, twins, meta)
    cheapest: dict[str, str] = {}
    for i in sorted(twins, key=lambda i: (by[i].fee or 0, i)):
        if by[i].series in over:
            cheapest.setdefault(by[i].series, i)
    with (a.data / "pairs.csv").open("w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(["id", "twin", "name", "grade", "fee", "twin_fee", "over", "counted"])
        for i, (j, v) in sorted(twins.items()):
            x, y = by[i], by[j]
            w.writerow(
                [i, j, f"{x.ticker or x.name} {x.label} to {y.ticker}", v.grade, x.fee, y.fee,
                 round(over.get(x.series, 0)), int(cheapest.get(x.series) == i)]
            )  # fmt: skip


if __name__ == "__main__":
    main(sys.argv[1:])
