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


def words(
    funds: int,
    closed: int,
    over: int,
    total: float,
    held: float,
    tally: Counter[str],
    loose: tuple[int, int],
) -> dict[str, object]:
    """Every sentence on the page that holds a number, so that text and data cannot disagree."""
    n = f"{funds:,}"
    won, lost = tally["S"], tally["W"]
    return {
        "lead": f"{n} US funds with five or more years of results, {closed:,} of them closed, "
        "each judged from its own public filings.",
        "line": "Figures up to 30 June 2025. Newer filings are being kept aside unread, to test "
        "whether the copies named here really kept up.",
        "tally": f"Of {n} funds, {won or 'none'} showed skill",
        "tallynote": f"{lost:,} did worse than bad luck can explain. For the rest that try to beat "
        "the market, the record is too short or too bumpy to say. A looser test on the monthly "
        f"results, where about one name in ten is wrong, lists {loose[0]:,} funds that did better "
        f"and {loose[1]:,} that did worse.",
        "top": f"{over:,} funds have a cheaper near-copy, worth {money(total)} a year",
        "topnote": f"Their owners hold {money(held)}. The total counts every fund once, at its "
        "cheapest share class, so the real figure is higher. Not all of it is waste: selling can "
        "trigger tax, and big traders pay for easy trading.",
        "how": [
            ["Where the numbers come from", "Fees, holdings, returns and closed funds come from "
             "filings with the US Securities and Exchange Commission (SEC), which may be copied "
             "and shared. The SEC has not checked or approved this page."],
            ["How skill is judged", "Each fund is set against the mix of up to four cheap index "
             "funds that moves most like it. What is left, after fees, is its edge. With this "
             "many funds, some win by chance, so the bar is set so high that the chance of even "
             "one false winner in the whole list is about 5%."],
            ["Why so many say cannot tell", "Fund results swing a lot and five or six years is "
             "short. A fund can be good and still not prove it: in a trial with made-up funds, the "
             "test found only about one in seven that truly beat the market by 4% a year. Cannot "
             "tell does not mean bad."],
            ["Funds with calendar years only", "Monthly results are public from late 2019. "
             "Older and closed funds are judged on calendar years from their prospectuses. "
             "That is rougher, and funds that closed before five full years are not judged."],
            ["How a near-copy is found", "Holdings and index come first. Two share funds "
             "on one index must share 80% of their holdings, others 90%. No country "
             "may differ by more than 2 points, or 5 on one index. Then three years "
             "of returns must move together. "
             "Similar returns alone never make a copy."],
            ["What is not judged", "Savings-like funds, funds built to multiply daily moves, "
             "funds that hold only gold, silver or coins, and funds whose managers price their "
             "own private loans. They can be looked up all the same."],
            ["Still practice", "The rules were written down first, but some were changed after "
             "seeing early results, and every change is listed with the code. The real test is "
             "the year kept aside. If more than one copy in ten fails it, this method has failed."],
        ],
    }  # fmt: skip


def spare(path: Path, rs: Sequence[Record], pairs: dict[str, str], only: set[str]) -> None:
    """The rival's pairs, in the same form as ours, for the same check on the sealed year."""
    by = {r.id: r for r in rs}
    with path.open("w", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        w.writerow(["id", "twin", "name", "grade", "fee", "twin_fee", "over", "counted"])
        for i, j in sorted(pairs.items()):
            x, y = by[i], by[j]
            w.writerow([i, j, f"{x.ticker or x.name} {x.label} to {y.ticker}", "same group",
                        x.fee, y.fee, 0, int(i in only)])  # fmt: skip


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
    loose = [i for i in rated if i in rep and rated[i].pick and rated[i].verdict != "I"]
    up = sum(rated[i].edge.yearly > 0 for i in loose)
    print("looser list, one in ten false:", up, "better,", len(loose) - up, "worse")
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
    meta |= words(funds, closed, len(over), total, held, tally, (up, len(loose) - up))
    meta["looser"] = [up, len(loose) - up]
    build.write(a.out, rs, rated, twins, meta, pick(rs, CASH))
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

    rival = build.same_group(rs, shelf, cut)
    spare(a.data / "rivals.csv", rs, rival, set(cheapest.values()))
    print("the rival names a fund for", len({by[i].series for i in rival}), "funds")


if __name__ == "__main__":
    main(sys.argv[1:])
