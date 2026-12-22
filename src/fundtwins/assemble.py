"""Joins the reduced filings into one record per share class, as known at the cut-off."""

from __future__ import annotations

import csv
import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from pathlib import Path

from fundtwins import panel, tables
from fundtwins.build import Record
from fundtwins.index_names import key, near_miss
from fundtwins.pipeline import CUT, HOLDINGS_FROM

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
COINS = {"bitcoin", "ether"}
DEBT = ("DBT", "ABS", "LON", "SN")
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
            if v is None or not r["class"] or not 0 <= v < 0.2:
                continue
            k = (r["class"], r["acc"])
            got[k][tag] = v
            if tag == "expensesoverassets":
                best[r["class"]] = max(best.get(r["class"], ("", "")), (r["filed"], r["acc"]))
    out = {}
    for c, (_, acc) in best.items():
        g = got[(c, acc)]
        out[c] = min(g["expensesoverassets"], g.get("netexpensesoverassets", 1.0))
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
    issuer = {c: n.most_common(1)[0][0] for c, n in lei.items()}
    del lei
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
            if acc not in wanted or w is None or cat in CASHLIKE or r["derivative_cat"]:
                continue
            c = code(r)
            if cat in ("EC", "EP") and not fund:
                k = issuer.get(c) or (r["issuer_lei"] if valid(r["issuer_lei"], 20) else c)
                part = "shares"
            else:
                k = c
                part = "funds" if fund else "bonds" if cat.startswith(DEBT) else "other"
            k = k or f"{r['issuer_name']}|{r['issuer_title']}".lower()
            weights[acc][k] += w
            places[acc][r["investment_country"]] += w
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


def trusts(data: Path) -> list[Record]:
    """Gold, silver and coin trusts: quarter-end value per share gives quarterly returns."""
    out = []
    cut = tables.month(CUT)
    for tick, (name, thing) in METALS.items():
        nav: dict[int, tuple[str, float]] = {}
        net: dict[int, tuple[str, float]] = {}
        paid: dict[int, tuple[str, float]] = {}
        for r in _csv(data / "trusts" / f"{tick}.csv"):
            m, v = tables.month(r["end"]), tables.number(r["value"])
            if m is None or v is None:
                continue
            tag = r["tag"]
            if tag == "NetAssetValuePerShare" and v > 0:
                nav[m] = max(nav.get(m, ("", 0.0)), (r["filed"], v))
            elif tag in ("AssetsNet", "StockholdersEquity") and v > 0:
                net[m] = max(net.get(m, ("", 0.0)), (r["filed"], v))
            elif tag == "SponsorFees" and r["start"]:
                s = tables.month(r["start"])
                if s is not None and m - s == 2:
                    paid[m] = max(paid.get(m, ("", 0.0)), (r["filed"], v))
        ret = {}
        for m in nav:
            if m - 3 in nav:
                x = nav[m][1] / nav[m - 3][1] - 1
                if -0.45 < x < 0.95:  # a share split shows as a halving or doubling
                    ret[m] = x * 100
        months = [m for m in sorted(paid) if m in net and m - 3 in net][-2:]
        fee = None
        if months:
            base = sum((net[m][1] + net[m - 3][1]) / 2 for m in months)
            fee = 4 * sum(paid[m][1] for m in months) / base
        what = f"price of {thing}"
        out.append(
            Record(
                id=tick, series=tick, name=name, ticker=tick, family=name.split()[0], fee=fee,
                assets=net[max(net)][1] if net else 0.0, index=thing, index_name=what,
                kind="coin" if thing in COINS else "metal", follows=True, exchange_traded=True,
                weights={thing: 1.0}, countries={}, returns=ret, per_year=4,
                closed="" if nav and cut and max(nav) >= cut - 2 else "unknown",
            )
        )  # fmt: skip
    return out


def records(data: Path) -> list[Record]:
    cut = tables.month(CUT)
    assert cut is not None
    raw = panel.read(sorted((data / "nport").glob("*_return.csv")))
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
    weights, places, sort, price = holdings(
        data, {v[1] for s, v in newest.items() if s in alive and v[0] >= cut - 5}
    )
    market = raw.get("C0000884394", {})
    fund_of: dict[str, list[str]] = defaultdict(list)
    for c, s in series_of.items():
        fund_of[s].append(c)
    out = []
    for c, r0 in raw.items():
        s = series_of[c]
        mates = [k for k in fund_of[s] if k != c]
        peer = raw[max(mates, key=lambda k: len(raw[k]))] if mates else None
        ret = panel.clean(r0, peer)
        if not ret:
            continue
        if panel.fractions(ret, market):
            ret = {m: v * 100 for m, v in ret.items()}
        ret = {m: ret[m] for m in panel.longest_run(ret)}
        _, acc, f = newest.get(s, (0, "", {}))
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
        last = max(ret)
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
                price=price.get(tick) if exchange(tick, label, etf) else None,
                returns=ret, weights=weights.get(acc, {}), countries=places.get(acc, {}),
            )
        )  # fmt: skip
    return [*out, *trusts(data)]
