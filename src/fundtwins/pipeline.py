"""Download and reduce the filing data sets, one table at a time, sealed months set apart.

Usage: python -m fundtwins.pipeline STEP --data DIR --sealed DIR
Steps: nport, holdings, rr, ncen. Every step can be stopped and started again.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

from fundtwins import tables
from fundtwins.fetch import Client, RemoteZip, size_of
from fundtwins.index_names import clean, find_index

BASE = "https://www.sec.gov"
CUT = "2025-06-30"
HOLDINGS_FROM = ("2025q3", "2025q2", "2025q1")  # reports dated up to the cut-off are in these
TEXT_FROM = ("2023", "2024", "2025q1", "2025q2")  # prospectuses in force at the cut-off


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


def fetch_holdings(client: Client, data: Path, q: str) -> str:
    """The two large tables of one quarter, still packed: hardly any work but the network."""
    z = open_zip(client, nport_url(q))
    for t in ("fund_reported_holding", "identifiers"):
        z.keep(f"{t}.tsv", data / "raw" / f"{q}_{t}.packed")
    return "fetched"


def holdings(client: Client, data: Path, q: str, keep: set[str]) -> str:
    """Holdings of the filings in ``keep`` only (all dated up to the cut-off)."""
    done = data / "holdings" / f"{q}.done"
    if done.exists():
        return "had"
    done.parent.mkdir(parents=True, exist_ok=True)
    z = open_zip(client, nport_url(q))
    kept = [data / "raw" / f"{q}_{t}.packed" for t in ("fund_reported_holding", "identifiers")]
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
        table = z.stream("fund_reported_holding.tsv", kept=kept[0])
        for r in tables.rows(table, cols):
            if r[0] in keep:
                w.writerow(r)
                n += 1
                if r[13] == "RF" or not any(c not in "0N/A" for c in r[5]):
                    wanted.add(r[1])
    with (data / "holdings" / f"{q}_isin.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["holding_id", "isin", "ticker"])
        for hid, isin, tick in tables.rows(
            z.stream("identifiers.tsv", kept=kept[1]),
            ["holding_id", "identifier_isin", "identifier_ticker"],
        ):
            if hid in wanted and (isin or tick):
                w.writerow([hid, isin, tick])
    done.write_text(json.dumps({"holdings": n}))
    for p in kept:
        p.unlink(missing_ok=True)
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


def rr(client: Client, data: Path, sealed: Path, q: str, url: str, text: bool = True) -> str:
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
    names = (data / "rr" / f"{q}_names.csv").open("w", newline="", encoding="utf-8")
    with names:
        w = csv.writer(names)
        w.writerow(["filed", "series", "name", "class", "label", "ticker"])
        for acc, *rest in tables.rows(
            z.stream("scn.tsv"),
            ["adsh", "seriesid", "seriesname", "classid", "classname", "ticker"],
        ):
            if acc in filed and filed[acc][0] <= cut:
                w.writerow([filed[acc][0], *rest])
    if not text:
        done.write_text(json.dumps({"num": out.counts[0]}))
        return done.read_text()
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
            words = clean(value)
            row_ = [acc, when, series, cls, tag, find_index(words) or "", words[:1500]]
            txt.write(when, row_)
    txt.close()
    done.write_text(json.dumps({"num": out.counts[0], "text": txt.counts[0]}))
    return done.read_text()


NCEN_FUND = [
    "fund_id", "accession_number", "fund_name", "series_id", "is_etf", "is_index",
    "is_multi_inverse_index", "is_interval", "is_fund_of_fund", "is_master_feeder",
    "is_money_market", "is_target_date", "return_b4_fees_and_expenses",
    "return_aftr_fees_and_expenses", "stdv_b4_fees_and_expenses", "stdv_aftr_fees_and_expenses",
    "nav_per_share", "monthly_avg_net_assets", "is_underlying_fund",
]  # fmt: skip
NCEN_ETF = [
    "fund_id", "series_id", "fund_name", "annual_diff_b4_fee_expense",
    "annual_diff_after_fee_expense", "annual_stdv_b4_fee_expense",
    "annual_stdv_after_fee_expense",
]  # fmt: skip


def ncen(client: Client, data: Path, sealed: Path, q: str, url: str) -> str:
    """What kind of fund each one is, by its own yearly report."""
    done = data / "ncen" / f"{q}.done"
    if done.exists():
        return "had"
    cut = tables.month(CUT)
    assert cut is not None
    z = open_zip(client, url)
    when: dict[str, tuple[int, str, str]] = {}
    for acc, cik, period, filed in tables.rows(
        z.stream("submission.tsv"),
        ["accession_number", "cik", "report_ending_period", "filing_date"],
    ):
        m = tables.month(period)
        if m is not None:
            when[acc] = (m, cik, filed)
    family = {
        r[0]: r[1:]
        for r in tables.rows(
            z.stream("registrant.tsv"),
            ["accession_number", "registrant_name", "family_investment_company_name",
             "investment_company_type", "is_last_filing"],
        )
    }  # fmt: skip
    counts = []
    for table, cols in (("fund_reported_info", NCEN_FUND), ("etf", NCEN_ETF)):
        out = tables.Split(
            data / "ncen" / f"{q}_{table}.csv",
            sealed / "ncen" / f"{q}_{table}.csv",
            ["period", "cik", "filed", "registrant", "family", "type", "last", *cols],
            cut,
        )
        for r in tables.rows(z.stream(f"{table}.tsv"), cols):
            acc = r[1] if table == "fund_reported_info" else r[0].split("_")[0]
            if acc in when:
                m, cik, filed = when[acc]
                out.write(m, [m, cik, filed, *family.get(acc, [""] * 4), *r])
        out.close()
        counts.append(out.counts[0])
    done.write_text(json.dumps(counts))
    return done.read_text()


# Metal and coin trusts are not investment companies: they file company reports instead.
TRUSTS = {
    "GLD": 1222333, "GLDM": 1618181, "IAU": 1278680, "IAUM": 1759124, "SGOL": 1450923,
    "BAR": 1690437, "AAAU": 1708646, "OUNZ": 1546652, "SLV": 1330568, "SIVR": 1450922,
    "PPLT": 1460235, "PLTM": 1690842, "PALL": 1459862, "GLTR": 1483386, "GBTC": 1588489,
    "BTC": 2015034, "IBIT": 1980994, "FBTC": 1852317, "BITB": 1763415, "HODL": 1838028,
    "BRRR": 1841175, "EZBC": 1992870, "BTCO": 1855781, "BTCW": 1850391, "ETHE": 1725210,
    "ETH": 2020455, "ETHA": 2000638, "FETH": 2000046, "ETHW": 2013744, "ETHV": 1860788,
    "EZET": 2011535, "QETH": 1995569,
}  # fmt: skip


def trust(client: Client, data: Path, sealed: Path, ticker: str) -> str:
    """Every tagged number of one metal or coin trust, later dates sealed unread."""
    out_path = data / "trusts" / f"{ticker}.csv"
    if out_path.exists():
        return "had"
    cut = tables.month(CUT)
    assert cut is not None
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{TRUSTS[ticker]:010d}.json"
    facts = json.loads(client.get(url))["facts"]
    out = tables.Split(
        out_path,
        sealed / "trusts" / f"{ticker}.csv",
        ["tag", "unit", "start", "end", "filed", "form", "value"],
        cut,
    )
    for space in facts.values():
        for tag, body in space.items():
            for unit, items in body["units"].items():
                for x in items:
                    m = tables.month(x["end"])
                    if m is not None:
                        out.write(m, [tag, unit, x.get("start", ""), x["end"], x["filed"],
                                      x["form"], x["val"]])  # fmt: skip
    out.close()
    return str(out.counts[0])


def links(client: Client, data: Path, page: str, name: str) -> list[str]:
    """Data-set addresses listed on one of the site's own index pages, read afresh each time."""
    (data / "raw" / name).unlink(missing_ok=True)
    html = client.save(page, data / "raw" / name).read_text(encoding="utf-8", errors="replace")
    return sorted({BASE + m for m in re.findall(r'href="(/files/dera/data/[^"]+\.zip)"', html)})


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("step", choices=["nport", "holdings", "rr", "ncen", "trusts", "fetch"])
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--sealed", type=Path, required=True)
    ap.add_argument("--only", default="", help="holdings: one quarter, such as 2025q2")
    ap.add_argument("--since", default="", help="nport and rr: the oldest file wanted")
    a = ap.parse_args(argv)
    client = Client(a.data / "contact.txt")

    def say(q: str, what: str) -> None:
        print(q, what, client.requests, "requests", client.bytes >> 20, "MB", flush=True)

    index = f"{BASE}/data-research/sec-markets-data"
    if a.step == "nport":
        for u in links(client, a.data, f"{index}/form-n-port-data-sets", "nport.htm"):
            q = u.split("/")[-1].split("_")[0]
            if q < a.since:
                continue
            say(q, nport(client, a.data, a.sealed, q))
    elif a.step == "ncen":
        for u in links(client, a.data, f"{index}/form-n-cen-data-sets", "ncen.htm"):
            q = u.split("/")[-1].split("_")[0]
            say(q, ncen(client, a.data, a.sealed, q, u))
    elif a.step == "trusts":
        for t in TRUSTS:
            say(t, trust(client, a.data, a.sealed, t))
    elif a.step == "rr":
        page = f"{index}/mutual-fund-prospectus-riskreturn-summary-data-sets"
        for u in links(client, a.data, page, "rr.htm"):
            q = u.split("/")[-1].split("_")[0]
            if q < a.since:
                continue
            say(q, rr(client, a.data, a.sealed, q, u, text=q in TEXT_FROM))
    elif a.step == "fetch":
        for q in HOLDINGS_FROM:
            say(q, fetch_holdings(client, a.data, q))
    else:
        for q in [a.only] if a.only else HOLDINGS_FROM:
            keep = set(newest(a.data).values())
            say(q, holdings(client, a.data, q, keep))


def newest(data: Path) -> dict[str, str]:
    """series: the last holdings report up to the cut-off, as first filed: amendments made
    after it are in later files, which are not opened for holdings."""
    best: dict[str, tuple[int, str]] = {}
    for q in HOLDINGS_FROM:
        with (data / "nport" / f"{q}_fund.csv").open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                m = tables.month(r["report"])
                k = r["series"]
                if m is not None and (k not in best or (m, r["acc"]) > best[k]):
                    best[k] = (m, r["acc"])
    return {k: acc for k, (_, acc) in best.items()}


if __name__ == "__main__":
    main(sys.argv[1:])
