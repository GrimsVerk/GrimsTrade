"""Download and reduce the filing data sets, one table at a time, sealed months set apart.

Usage: python -m fundtwins.pipeline STEP --data DIR --sealed DIR
Steps: terms, nport, holdings, rr, ncen. Every step can be stopped and started again.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from fundtwins import tables
from fundtwins.fetch import Client, RemoteZip, size_of
from fundtwins.index_names import clean, find_index

BASE = "https://www.sec.gov"
CUT = "2025-06-30"
FIRST = (2019, 4)
LAST = (2026, 4)


def quarters(first: tuple[int, int], last: tuple[int, int]) -> list[str]:
    return [
        f"{y}q{q}"
        for y in range(first[0], last[0] + 1)
        for q in range(1, 5)
        if first <= (y, q) <= last
    ]


def nport_url(q: str) -> str:
    return f"{BASE}/files/dera/data/form-n-port-data-sets/{q}_nport.zip"


def open_zip(client: Client, url: str) -> RemoteZip:
    return RemoteZip(client, url, size_of(client, url))


def nport(client: Client, data: Path, sealed: Path, q: str) -> str:
    """Monthly returns and fund sizes of one quarter's filings."""
    done = data / "nport" / f"{q}.done"
    if done.exists():
        return "had"
    cut = tables.month(CUT)
    assert cut is not None
    z = open_zip(client, nport_url(q))
    filing = {
        r[0]: (r[1], r[2], r[3], r[4])
        for r in tables.rows(
            z.stream("submission.tsv"),
            ["accession_number", "filing_date", "sub_type", "report_date", "is_last_filing"],
        )
    }
    who = {
        r[0]: (r[1], r[2])
        for r in tables.rows(
            z.stream("registrant.tsv"), ["accession_number", "cik", "registrant_name"]
        )
    }
    info = tables.Split(
        data / "nport" / f"{q}_fund.csv",
        sealed / "nport" / f"{q}_fund.csv",
        ["acc", "filed", "sub", "report", "last", "cik", "registrant", "series", "name", "net"],
        cut,
    )
    series: dict[str, str] = {}
    for acc, name, sid, net in tables.rows(
        z.stream("fund_reported_info.tsv"),
        ["accession_number", "series_name", "series_id", "net_assets"],
    ):
        if acc not in filing:
            continue
        filed, sub, report, last = filing[acc]
        m = tables.month(report)
        if m is None:
            continue
        cik, reg = who.get(acc, ("", ""))
        series[acc] = sid or f"C{cik}"
        info.write(m, [acc, filed, sub, report, last, cik, reg, series[acc], name, net])
    info.close()
    ret = tables.Split(
        data / "nport" / f"{q}_return.csv",
        sealed / "nport" / f"{q}_return.csv",
        ["acc", "filed", "series", "class", "month", "ret"],
        cut,
    )
    names = [f"monthly_total_return{i}" for i in (1, 2, 3)]
    for acc, cls, *vals in tables.rows(
        z.stream("monthly_total_return.tsv"), ["accession_number", "class_id", *names]
    ):
        if acc not in series:
            continue
        m = tables.month(filing[acc][2])
        assert m is not None
        for back, v in zip((2, 1, 0), vals, strict=True):
            if tables.number(v) is not None:
                ret.write(m - back, [acc, filing[acc][0], series[acc], cls, m - back, v])
    ret.close()
    done.write_text(json.dumps({"fund": info.counts[0], "return": ret.counts[0]}))
    return done.read_text()


def holdings(client: Client, data: Path, q: str, keep: set[str]) -> str:
    """Holdings of the filings in ``keep`` only (all dated up to the cut-off)."""
    done = data / "holdings" / f"{q}.done"
    if done.exists():
        return "had"
    done.parent.mkdir(parents=True, exist_ok=True)
    z = open_zip(client, nport_url(q))
    wanted: set[str] = set()
    n = 0
    with (data / "holdings" / f"{q}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        cols = [
            "accession_number", "holding_id", "issuer_name", "issuer_lei", "issuer_title",
            "issuer_cusip", "balance", "unit", "currency_code", "currency_value", "percentage",
            "payoff_profile", "asset_cat", "issuer_type", "investment_country", "derivative_cat",
        ]  # fmt: skip
        w.writerow(cols)
        for r in tables.rows(z.stream("fund_reported_holding.tsv"), cols):
            if r[0] in keep:
                w.writerow(r)
                n += 1
                if not any(c not in "0N/A" for c in r[5]):
                    wanted.add(r[1])
    with (data / "holdings" / f"{q}_isin.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["holding_id", "isin", "ticker"])
        for hid, isin, tick in tables.rows(
            z.stream("identifiers.tsv"), ["holding_id", "identifier_isin", "identifier_ticker"]
        ):
            if hid in wanted and (isin or tick):
                w.writerow([hid, isin, tick])
    done.write_text(json.dumps({"holdings": n}))
    return done.read_text()


FEE_TAGS = {
    "managementfeesoverassets",
    "distributionandservice12b1feesoverassets",
    "acquiredfundfeesandexpensesoverassets",
    "expensesoverassets",
    "feewaiverorreimbursementoverassets",
    "netexpensesoverassets",
    "maximumsaleschargeimposedonpurchasesoverofferingprice",
    "maximumdeferredsaleschargeoverofferingprice",
    "maximumdeferredsaleschargeoverother",
    "portfolioturnoverrate",
    "expensesrestatedtoreflectcurrent",
}
TEXT_TAGS = {
    "objectiveprimarytextblock",
    "strategynarrativetextblock",
    "strategyheading",
    "riskreturnheading",
    "expensefootnotestextblock",
}


def rr_url(q: str) -> str:
    return (
        f"{BASE}/files/dera/data/mutual-fund-prospectus-risk/return-summary-data-sets/{q}_rr1.zip"
    )


def rr(client: Client, data: Path, sealed: Path, q: str, url: str) -> str:
    """Fees, yearly returns and the index named, from one quarter of prospectuses."""
    done = data / "rr" / f"{q}.done"
    if done.exists():
        return "had"
    cut = int(CUT.replace("-", ""))
    z = open_zip(client, url)
    filed: dict[str, tuple[int, str, str]] = {}
    for acc, cik, name, day in tables.rows(z.stream("sub.tsv"), ["adsh", "cik", "name", "filed"]):
        filed[acc] = (int(day.replace("-", "") or 0), cik, name)
    out = tables.Split(
        data / "rr" / f"{q}_num.csv",
        sealed / "rr" / f"{q}_num.csv",
        ["acc", "filed", "cik", "series", "class", "tag", "ddate", "measure", "dims", "value"],
        cut,
    )
    cols = ["adsh", "tag", "ddate", "series", "class", "measure", "otherdims", "value"]
    for acc, tag, ddate, series, cls, measure, dims, value in tables.rows(
        z.stream("num.tsv"), cols
    ):
        low = tag.lower()
        if acc not in filed or not value:
            continue
        if low in FEE_TAGS or "annualreturn" in low or "rtrpct" in low or "annlrtr" in low:
            when, cik, _ = filed[acc]
            out.write(when, [acc, when, cik, series, cls, tag, ddate, measure, dims, value])
    out.close()
    txt = tables.Split(
        data / "rr" / f"{q}_index.csv",
        sealed / "rr" / f"{q}_index.csv",
        ["acc", "filed", "series", "class", "tag", "index", "start"],
        cut,
    )
    for acc, tag, series, cls, value in tables.rows(
        z.stream("txt.tsv"), ["adsh", "tag", "series", "class", "value"]
    ):
        if acc in filed and tag.lower() in TEXT_TAGS:
            when = filed[acc][0]
            text = clean(value)
            txt.write(when, [acc, when, series, cls, tag, find_index(text) or "", text[:1500]])
    txt.close()
    done.write_text(json.dumps({"num": out.counts[0], "text": txt.counts[0]}))
    return done.read_text()


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=["terms", "nport", "holdings"])
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--sealed", type=Path, required=True)
    a = ap.parse_args(argv)
    client = Client()
    if a.step == "nport":
        for q in quarters(FIRST, LAST):
            print(q, nport(client, a.data, a.sealed, q), client.bytes >> 20, "MB", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
