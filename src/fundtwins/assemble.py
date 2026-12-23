"""Joins the reduced filings into one record per share class, as known at the cut-off."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from pathlib import Path

from fundtwins import annual, panel, tables
from fundtwins.build import Record
from fundtwins.index_names import key, near_miss
from fundtwins.luck import F
from fundtwins.pipeline import CUT, HOLDINGS_FROM
from fundtwins.pipeline import newest as last_holdings

# Unit trusts do not tag their fees. Read by hand from each one's own prospectus in force at the
# cut-off (filed 2025-01-27, 01-27, 02-25 and 01-28).
UNIT_TRUSTS: dict[str, tuple[str, str, float, str]] = {
    "C0000884394": ("SPY", "SPDR S&P 500 ETF Trust", 0.000945, "S&P 500 Index"),
    "C0001067839": ("QQQ", "Invesco QQQ Trust, Series 1", 0.0020, "NASDAQ-100 Index"),
    "C0001041130": ("DIA", "SPDR Dow Jones Industrial Average ETF Trust", 0.0016,
                    "Dow Jones Industrial Average"),
    "C0000936958": ("MDY", "SPDR S&P MidCap 400 ETF Trust", 0.0023, "S&P MidCap 400 Index"),
}  # fmt: skip
METALS: dict[str, tuple[str, str]] = {
    "GLD": ("SPDR Gold Shares", "gold"),
    "GLDM": ("SPDR Gold MiniShares", "gold"),
    "IAU": ("iShares Gold Trust", "gold"),
    "IAUM": ("iShares Gold Trust Micro", "gold"),
    "SGOL": ("abrdn Physical Gold Shares ETF", "gold"),
    "BAR": ("GraniteShares Gold Trust", "gold"),
    "AAAU": ("Goldman Sachs Physical Gold ETF", "gold"),
    "OUNZ": ("VanEck Merk Gold ETF", "gold"),
    "SLV": ("iShares Silver Trust", "silver"),
    "SIVR": ("abrdn Physical Silver Shares ETF", "silver"),
    "PPLT": ("abrdn Physical Platinum Shares ETF", "platinum"),
    "PLTM": ("GraniteShares Platinum Trust", "platinum"),
    "PALL": ("abrdn Physical Palladium Shares ETF", "palladium"),
    "GLTR": ("abrdn Physical Precious Metals Basket Shares ETF", "metal basket"),
    "GBTC": ("Grayscale Bitcoin Trust ETF", "bitcoin"),
    "BTC": ("Grayscale Bitcoin Mini Trust ETF", "bitcoin"),
    "IBIT": ("iShares Bitcoin Trust ETF", "bitcoin"),
    "FBTC": ("Fidelity Wise Origin Bitcoin Fund", "bitcoin"),
    "BITB": ("Bitwise Bitcoin ETF", "bitcoin"),
    "HODL": ("VanEck Bitcoin ETF", "bitcoin"),
    "BRRR": ("CoinShares Bitcoin ETF", "bitcoin"),
    "EZBC": ("Franklin Bitcoin ETF", "bitcoin"),
    "BTCO": ("Invesco Galaxy Bitcoin ETF", "bitcoin"),
    "BTCW": ("WisdomTree Bitcoin Fund", "bitcoin"),
    "ETHE": ("Grayscale Ethereum Trust ETF", "ether"),
    "ETH": ("Grayscale Ethereum Mini Trust ETF", "ether"),
    "ETHA": ("iShares Ethereum Trust ETF", "ether"),
    "FETH": ("Fidelity Ethereum Fund", "ether"),
    "ETHW": ("Bitwise Ethereum ETF", "ether"),
    "ETHV": ("VanEck Ethereum ETF", "ether"),
    "EZET": ("Franklin Ethereum ETF", "ether"),
    "QETH": ("Invesco Galaxy Ethereum ETF", "ether"),
}
# These trusts do not tag their fee; read by hand from each one's 10-Q for June 2025.
HAND_FEES = {
    "BTCW": 0.0025, "GLTR": 0.0060, "PALL": 0.0060, "PPLT": 0.0060, "SGOL": 0.0017,
    "SIVR": 0.0030, "HODL": 0.0020, "ETHV": 0.0020,
}  # fmt: skip
# The filing data rounds fees to 0.01%. Finer fees, read in the prospectus of every fund in a pair.
FINE_FEES = {
    "C000100043": 0.00025,  # FXNAX
    "C000103365": 0.00055,  # FSGGX
    "C000173239": 0.00045,  # OGFAX
    "C000014159": 0.00157,  # SVSPX
    "C000143852": 0.00025,  # SSAFX
}
COINS = {"bitcoin", "ether"}
DEBT = ("DBT", "ABS", "LON", "SN")
NAV_TAGS = {"NetAssetValuePerShare", "TemporaryEquityRedemptionPricePerShare"}
NET_TAGS = {"AssetsNet", "StockholdersEquity", "FairValueNetAssetLiability"}
FEE_TAGS = {
    "InvestmentCompanyExpenseRatioBeforeIncentiveAllocation",
    "InvestmentCompanyExpenseRatioAfterIncentiveAllocation",
    "InvestmentCompanyExpenseRatioIncludingIncentiveFee",
    "InvestmentCompanyExpenseRatioIncludingVoluntaryFeeWaiver",
    "RelatedPartyTransactionRate", "ManagementAndServiceFeesRate",
    "ManagementAndServiceFeesBaseRate",
}  # fmt: skip
CASHLIKE = {"STIV", "RA"}
Weights = dict[str, dict[str, float]]


def _csv(path: Path) -> Iterator[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def nice(name: str) -> str:
    """Fund names shouted in capitals, made readable."""
    name = re.sub(r"\s+", " ", name).strip()
    if name.isupper():
        keep = {"ETF", "US", "U.S.", "S&P", "USA", "MSCI", "ESG", "II", "III", "IV", "TIPS", "LLC"}
        name = " ".join(w if w in keep else w.capitalize() for w in name.split())
    return name


def exchange(ticker: str, label: str, etf: bool) -> bool:
    """Bought on an exchange: mutual fund tickers have five letters and end in X."""
    if not ticker or (len(ticker) == 5 and ticker.endswith("X")):
        return False
    return etf or "ETF" in label.upper() or "EXCHANGE" in label.upper()


def fees(data: Path) -> dict[str, float]:
    """Yearly cost per share class from its newest prospectus, after waivers in force."""
    best: dict[str, tuple[str, str]] = {}
    got: dict[tuple[str, str], dict[str, float]] = defaultdict(dict)
    for p in sorted((data / "rr").glob("*_num.csv")):
        for r in _csv(p):
            tag = r["tag"].lower()
            if tag not in ("expensesoverassets", "netexpensesoverassets"):
                continue
            v = tables.number(r["value"])
            cls = tables.owner(r)[1]
            if v is None or not cls or not 0 <= v < 0.2:
                continue
            k = (cls, r["acc"])
            got[k][tag] = v
            if tag == "expensesoverassets":
                best[cls] = max(best.get(cls, ("", "")), (r["filed"], r["acc"]))
    out = {}
    for c, (_, acc) in best.items():
        g = got[(c, acc)]
        out[c] = min(g["expensesoverassets"], g.get("netexpensesoverassets", 1.0))
        fine = FINE_FEES.get(c, out[c])
        if abs(fine - out[c]) < 0.000051:  # a fee that has changed since is left alone
            out[c] = fine
    return out


def names(data: Path) -> tuple[dict[str, str], dict[str, tuple[str, str]]]:
    """series: name, and class: (label, ticker), newest first."""
    series: dict[str, tuple[str, str]] = {}
    classes: dict[str, tuple[str, str, str]] = {}
    for p in sorted((data / "rr").glob("*_names.csv")):
        for r in _csv(p):
            if r["name"] and r["filed"] >= series.get(r["series"], ("", ""))[0]:
                series[r["series"]] = (r["filed"], nice(r["name"]))
            old = classes.get(r["class"], ("", "", ""))
            if r["filed"] >= old[0]:
                tick = r["ticker"].upper().strip() or old[2]
                classes[r["class"]] = (r["filed"], r["label"].strip(), tick)
    return {k: v[1] for k, v in series.items()}, {k: v[1:] for k, v in classes.items()}


def by_ticker(data: Path) -> dict[str, tuple[str, str, str]]:
    """Any ticker a class ever had: (series, class, label), the newest use of it."""
    out: dict[str, tuple[str, str, str, str]] = {}
    for p in sorted((data / "rr").glob("*_names.csv")):
        for r in _csv(p):
            t = r["ticker"].upper().strip()
            if t and r["filed"] >= out.get(t, ("",))[0]:
                out[t] = (r["filed"], r["series"], r["class"], r["label"])
    return {k: v[1:] for k, v in out.items()}


def indexes(data: Path) -> dict[str, str]:
    """series: the index named in its newest prospectus (objective first, then strategy)."""
    best: dict[str, tuple[str, int, str]] = {}
    for p in sorted((data / "rr").glob("*_index.csv")):
        for r in _csv(p):
            if not r["index"] or not r["series"]:
                continue
            rank = 1 if r["tag"].lower().startswith("objective") else 0
            new = (r["filed"], rank, r["index"])
            if new[:2] > best.get(r["series"], ("", -1, ""))[:2]:
                best[r["series"]] = new
    return {k: v[2] for k, v in best.items()}


def kinds(data: Path) -> dict[str, dict[str, str]]:
    """series: its newest yearly report."""
    best: dict[str, tuple[int, dict[str, str]]] = {}
    for p in sorted((data / "ncen").glob("*_fund_reported_info.csv")):
        for r in _csv(p):
            m = int(r["period"])
            if m >= best.get(r["series_id"], (0, {}))[0]:
                best[r["series_id"]] = (m, r)
    return {k: v[1] for k, v in best.items()}


def valid(code: str, length: int) -> bool:
    return len(code) == length and code.isalnum() and bool(code.strip("0")) and code != "N/A"


def holdings(
    data: Path, wanted: set[str]
) -> tuple[
    dict[str, dict[str, float]], dict[str, dict[str, float]], dict[str, str], dict[str, float]
]:
    """Weights, countries and kind per filing, and month-end prices of exchange-traded funds.

    Shares are matched by issuer (its LEI), since filers disagree on share codes; bonds by code.
    """
    isin: dict[str, tuple[str, str]] = {}
    for q in HOLDINGS_FROM:
        p = data / "holdings" / f"{q}_isin.csv"
        if p.exists():
            for r in _csv(p):
                isin[r["holding_id"]] = (r["isin"], r["ticker"])
    lei: dict[str, Counter[str]] = defaultdict(Counter)
    home: dict[str, Counter[str]] = defaultdict(Counter)

    def code(r: dict[str, str]) -> str:
        c = r["issuer_cusip"]
        if valid(c, 9):
            return c
        i = isin.get(r["holding_id"], ("", ""))[0]
        if valid(i, 12):
            return i[2:11] if i[:2] in ("US", "CA") else i
        return ""

    paths = [data / "holdings" / f"{q}.csv" for q in HOLDINGS_FROM]
    for p in paths:
        for r in _csv(p):
            c = code(r)
            if c and r["asset_cat"] in ("EC", "EP") and valid(r["issuer_lei"], 20):
                lei[c][r["issuer_lei"]] += 1
            if c and r["asset_cat"] in ("EC", "EP"):
                home[c][r["investment_country"]] += 1
    issuer = {c: n.most_common(1)[0][0] for c, n in lei.items()}
    # Filers put one company in different countries (where it is run, or where it is registered).
    # The most common choice is used for all, so that only real differences remain.
    place = {c: n.most_common(1)[0][0] for c, n in home.items()}
    del lei, home
    weights: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    places: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    parts: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
    seen: dict[str, list[float]] = defaultdict(list)
    for p in paths:
        for r in _csv(p):
            acc, cat = r["accession_number"], r["asset_cat"]
            w = tables.number(r["percentage"])
            fund = r["issuer_type"] == "RF"
            if fund:
                tick = isin.get(r["holding_id"], ("", ""))[1].upper().strip()
                n, v = tables.number(r["balance"]), tables.number(r["currency_value"])
                if tick and n and v and n > 0 and v > 0 and r["currency_code"] == "USD":
                    seen[tick].append(v / n)
            bill = cat == "STIV" and r["issuer_type"] == "UST"  # Treasury bills are holdings
            if acc not in wanted or w is None or r["derivative_cat"]:
                continue
            if cat in CASHLIKE and not bill:
                continue
            c = code(r)
            if cat in ("EC", "EP") and not fund:
                k = issuer.get(c) or (r["issuer_lei"] if valid(r["issuer_lei"], 20) else c)
                part = "shares"
            else:
                k = c
                part = "funds" if fund else "bonds" if bill or cat.startswith(DEBT) else "other"
            k = k or f"{r['issuer_name']}|{r['issuer_title']}".lower()
            weights[acc][k] += w
            places[acc][place.get(c, r["investment_country"])] += w
            parts[acc][part] += abs(w)
    kind = {}
    for acc, c2 in parts.items():
        total = sum(c2.values()) or 1.0
        top, share = max(((k, v / total) for k, v in c2.items()), key=lambda x: x[1])
        kind[acc] = top if share >= 0.85 and top in ("shares", "bonds") else "mixed"
        for d in (weights[acc], places[acc]):
            s = sum(d.values())
            for k in d:
                d[k] = d[k] / s if s > 0 else 0.0
    price = {t: sorted(v)[len(v) // 2] for t, v in seen.items() if len(v) >= 2}
    return dict(weights), dict(places), kind, price


def per_share(paths: list[Path]) -> dict[int, float]:
    """Value of one share at each quarter-end, from the newest filing."""
    nav: dict[int, tuple[str, float]] = {}
    for p in paths:
        if not p.exists():
            continue
        for r in _csv(p):
            m, v = tables.month(r["end"]), tables.number(r["value"])
            if r["tag"] in NAV_TAGS and m is not None and v is not None and v > 0:
                nav[m] = max(nav.get(m, ("", 0.0)), (r["filed"], v))
    return {m: v for m, (_, v) in nav.items()}


def quarterly(paths: list[Path]) -> dict[int, float]:
    """Percent change of the value per share from one quarter-end to the next."""
    nav = per_share(paths)
    out = {}
    for m in nav:
        if m - 3 in nav:
            x = nav[m] / nav[m - 3] - 1
            if -0.45 < x < 0.95:  # a share split shows as a halving or doubling
                out[m] = x * 100
    return out


def trusts(data: Path) -> list[Record]:
    """Gold, silver and coin trusts: quarter-end value per share gives quarterly returns."""
    out = []
    cut = tables.month(CUT)
    for tick, (name, thing) in METALS.items():
        net: dict[int, tuple[str, float]] = {}
        paid: dict[int, tuple[str, float]] = {}
        said: dict[int, float] = {}
        for r in _csv(data / "trusts" / f"{tick}.csv"):
            m, v = tables.month(r["end"]), tables.number(r["value"])
            if m is None or v is None:
                continue
            tag = r["tag"]
            if tag in NET_TAGS and v > 0:
                net[m] = max(net.get(m, ("", 0.0)), (r["filed"], v))
            elif tag in FEE_TAGS and 0 < v < 0.03:
                said[m] = max(said.get(m, 0.0), v)  # before waivers, which end
            elif tag == "SponsorFees" and r["start"]:
                s = tables.month(r["start"])
                if s is not None and m - s == 2:
                    paid[m] = max(paid.get(m, ("", 0.0)), (r["filed"], v))
        ret = quarterly([data / "trusts" / f"{tick}.csv"])
        nav = per_share([data / "trusts" / f"{tick}.csv"])
        months = [m for m in sorted(paid) if m in net and m - 3 in net][-2:]
        fee = None
        if months:
            base = sum((net[m][1] + net[m - 3][1]) / 2 for m in months)
            # paid over average size, to the nearest 0.01%: how these trusts state their fee
            fee = round(4 * sum(paid[m][1] for m in months) / base, 4)
        fee = HAND_FEES.get(tick) or (said[max(said)] if said else fee)
        what = f"price of {thing}"
        out.append(
            Record(
                id=tick, series=tick, name=name, ticker=tick, family=name.split()[0], fee=fee,
                assets=net[max(net)][1] if net else 0.0, index=thing, index_name=what,
                kind="coin" if thing in COINS else "metal", follows=True, exchange_traded=True,
                weights={thing: 1.0}, countries={}, returns=ret, per_year=4,
                price=nav[max(nav)] if nav else None,
                closed="" if ret and cut and max(ret) >= cut - 2 else "unknown",
            )
        )  # fmt: skip
    return out


def current_tickers(data: Path) -> dict[str, str]:
    """class: today's ticker, so that a reader can find the fund. Only a label, never a result."""
    p = data / "raw" / "tickers_mf.json"
    if not p.exists():
        return {}
    return {row[2]: row[3].upper() for row in json.loads(p.read_text())["data"] if row[3]}


# Sold to other funds of the same house only, so nobody can switch out of them.
NOT_FOR_SALE = {"S000025158"}  # Vanguard Total Bond Market II


def insurance(info: dict[str, str], tickers: bool, name: str = "", ticker: str = "") -> bool:
    """Held inside an insurance contract or plan, so its owner cannot simply buy another fund.
    Real fund tickers have at most five letters; insurers file longer codes of their own."""
    label = re.search(r"\bv\.?[ip]\.?\b|\bvip\b|\bvariable\b|\binsurance\b", name, re.I)
    return info.get("is_underlying_fund") == "Y" or not tickers or bool(label) or len(ticker) > 5


RULER_TEXT = "VTI VUG VTV VB VEA VWO BND BIV BLV USHY MUB VNQ VGT VHT VDE VFH VGK EWJ"
RULER = RULER_TEXT.split()


def measure(
    raw: dict[str, dict[int, float]], class_name: dict[str, tuple[str, str]]
) -> tuple[F, int]:
    """Months by plain index funds, to see whether another fund's months are in order."""
    by = {t: c for c, (_, t) in class_name.items() if t in RULER and c in raw}
    ids = [by[t] for t in RULER if t in by]
    first = min(min(raw[c]) for c in ids)
    return panel.matrix(raw, ids, first, max(max(raw[c]) for c in ids)), first


def records(data: Path) -> list[Record]:
    cut = tables.month(CUT)
    assert cut is not None
    raw, ends = panel.read(sorted((data / "nport").glob("*_return.csv")))
    series_of: dict[str, str] = {}
    for p in sorted((data / "nport").glob("*_return.csv")):
        for r in _csv(p):
            series_of[r["class"] or r["series"]] = r["series"]
    newest: dict[str, tuple[int, str, dict[str, str]]] = {}
    for p in sorted((data / "nport").glob("*_fund.csv")):
        for r in _csv(p):
            m = tables.month(r["report"])
            if m is not None and (m, r["acc"]) > newest.get(r["series"], (0, "", {}))[:2]:
                newest[r["series"]] = (m, r["acc"], r)
    fee, (series_name, class_name) = fees(data), names(data)
    index, kind = indexes(data), kinds(data)
    alive = {s for c, s in series_of.items() if max(raw[c]) >= cut - 2}
    report = {s: acc for s, acc in last_holdings(data).items() if s in alive}
    weights, places, sort, price = holdings(data, set(report.values()))
    today = current_tickers(data)
    listed = {
        s for c, s in series_of.items() if today.get(c) or class_name.get(c, ("", ""))[1]
    } | set(UNIT_TRUSTS)
    market = raw.get("C0000884394", {})
    fund_of: dict[str, list[str]] = defaultdict(list)
    for c, s in series_of.items():
        fund_of[s].append(c)
    years = annual.read(sorted((data / "rr").glob("*_num.csv")))
    ruler, first = measure(raw, class_name)
    swapped: list[str] = []
    tidy: dict[str, dict[int, float]] = {}
    mended: set[str] = set()
    checked = wrong = fraction = 0
    for s, cs in fund_of.items():
        bars_of = years.get(s, {})
        group = {c: g for c in cs if (g := panel.clean(raw[c]))}
        group, on = panel.percent(group, ends, bars_of, fee, ruler, first)
        fraction += bool(on)
        group = {
            c: {m: v * 100 for m, v in g.items()} if panel.fractions(g, market) else g
            for c, g in group.items()
        }
        if not group:
            continue
        ref = panel.reference(group)
        if panel.backwards(group[ref], ends[ref], ruler, first)[1]:
            swapped.append(s)
            group = {c: panel.swap(g, ends[c]) for c, g in group.items()}
        group, fixed = panel.align({c: g for c, g in group.items() if g}, fee)
        mended |= fixed
        gaps = [
            gap
            for c, bars in bars_of.items()
            if c in group and (gap := panel.yearly_gap(group[c], bars)) is not None
        ]
        checked += bool(gaps)
        if gaps and min(gaps) > 0.5:
            wrong += 1  # the fund's own two reports disagree: its months are not used
            group = {c: {} for c in group}
        tidy |= group
    print("months checked against prospectus years:", checked, "funds,", wrong, "set aside;",
          len(mended), "classes had entry charges taken off every month,", len(swapped),
          "funds listed months backwards,", fraction, "wrote some months as fractions",
          flush=True)  # fmt: skip
    (data / "backwards.json").write_text(json.dumps(sorted(swapped)))
    out = []
    for c, r1 in tidy.items():
        s = series_of[c]
        ret = {m: r1[m] for m in panel.longest_run(r1)}
        _, _, f = newest.get(s, (0, "", {}))
        acc = report.get(s, "")
        info = kind.get(s, {})
        label, tick = class_name.get(c, ("", ""))
        name = series_name.get(s) or nice(f.get("name", "")) or nice(f.get("registrant", ""))
        etf = info.get("is_etf") == "Y"
        follows = info.get("is_index") == "Y"
        idx = index.get(s, "") if follows else ""
        cost = fee.get(c)
        if s in UNIT_TRUSTS:
            tick, name, cost, idx = UNIT_TRUSTS[s]
            etf = follows = True
        old = tick
        if today.get(c, tick) != tick:
            tick = today[c]
            if old:
                label = f"{label}, formerly {old}".strip(", ")
        last = max(ret or raw[c])
        geared = info.get("is_multi_inverse_index") == "Y" or (
            "leveraged or inverse" in near_miss(name, "")
        )
        out.append(
            Record(
                id=c, series=s, name=name, label="" if label == name else label, ticker=tick,
                family=nice(info.get("family", "")) if info.get("family") not in ("N/A", None)
                else "", fee=cost, assets=tables.number(f.get("net", "")) or 0.0,
                kind=sort.get(acc, "mixed"), index=key(idx), index_name=idx, follows=follows,
                leveraged=geared, exchange_traded=exchange(tick, label, etf),
                closed="" if last >= cut - 2 else tables.month_name(last),
                price=(price.get(old) or price.get(tick)) if exchange(tick, label, etf) else None,
                public=s in series_name or s in UNIT_TRUSTS,
                captive=s in NOT_FOR_SALE
                or insurance(info, s in listed, name, today.get(c) or tick),
                returns=ret, weights=weights.get(acc, {}), countries=places.get(acc, {}),
            )
        )  # fmt: skip
    return [*out, *trusts(data)]
