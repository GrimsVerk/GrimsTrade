"""Fund twins: names, near misses, matching, costs, luck test, zip reading and the sealed split."""

from __future__ import annotations

import io
import math
import urllib.request
import zipfile
from http.client import HTTPMessage
from pathlib import Path

import numpy as np
import pytest

from fundtwins import (
    annual,
    build,
    cost,
    fetch,
    later,
    luck,
    match,
    outcome,
    panel,
    sealed,
    sweden,
    tables,
    yardstick,
)
from fundtwins.index_names import find_index, key, near_miss

cases = pytest.mark.parametrize


@cases(
    ("text", "want"),
    [
        (
            "The Trust seeks to provide investment results that, before expenses, correspond "
            "generally to the price and yield performance of the S&P 500&#174; Index (the Index).",
            "s&p 500",
        ),
        (
            "The Fund seeks to track the performance of the CRSP US Total Market Index that "
            "measures the investment return of the overall stock market.",
            "crsp us total market",
        ),
        (
            "The iShares MSCI EAFE ETF seeks to track the investment results of the MSCI EAFE "
            "Index (the “Underlying Index”), which has been developed by MSCI Inc.",
            "msci eafe",
        ),
        ("The manager picks companies it believes are undervalued.", None),
    ],
)
def test_index_name_is_read_from_the_prospectus(text: str, want: str | None) -> None:
    assert key(find_index(text)) == want


def test_spelling_variants_of_one_index_share_a_key() -> None:
    assert key("NASDAQ-100 Index®") == key("Nasdaq 100 Index")
    assert key("Bloomberg U.S. Aggregate Bond Index") == key(
        "Bloomberg Barclays US Aggregate Bond Index"
    )
    assert key("MSCI ACWI ex USA Index") != key("MSCI ACWI Index")


def test_near_miss_words() -> None:
    assert near_miss("iShares MSCI EAFE ETF", "iShares Currency Hedged MSCI EAFE ETF") == [
        "currency hedged"
    ]
    assert near_miss("S&P 500 Fund", "Core S&P 500 ETF") == []


def _fund(id: str, fee: float, **k: object) -> match.Fund:
    rng = np.random.default_rng(1)
    base = rng.normal(0.8, 4, 60)
    noise = np.random.default_rng(len(id)).normal(0, 0.02, 60)
    d: dict[str, object] = {
        "id": id,
        "name": id,
        "fee": fee,
        "assets": 1e9,
        "kind": "shares",
        "weights": {"A": 0.5, "B": 0.5},
        "countries": {"US": 1.0},
        "returns": {i: float(v) for i, v in enumerate(base + noise - fee * 100 / 12)},
    }
    d.update(k)
    return match.Fund(**d)  # type: ignore[arg-type]


def test_cheapest_real_copy_wins() -> None:
    a = _fund("a", 0.0009)
    got = match.best(a, [a, _fund("bb", 0.0003), _fund("ccc", 0.0002)])
    assert got is not None and got[0].id == "ccc"
    assert got[1].overlap == pytest.approx(1)


def test_canada_is_not_europe_and_asia() -> None:
    a = _fund("a", 0.0032, weights={"JP": 0.9, "UK": 0.1}, countries={"JP": 0.9, "GB": 0.1})
    w = {"JP": 0.82, "UK": 0.09, "RY": 0.09}
    b = _fund("bb", 0.0004, weights=w, countries={"JP": 0.82, "GB": 0.09, "CA": 0.09})
    v = match.judge(a, b)
    assert not v.ok and any("country" in r for r in v.reasons)


def test_alike_returns_with_other_holdings_are_no_twin() -> None:
    v = match.judge(_fund("a", 0.005), _fund("bb", 0.0003, weights={"C": 1.0}))
    assert not v.ok and any("holdings" in r for r in v.reasons)


def test_a_fee_added_back_leaves_no_drift() -> None:
    t = match.tracking(_fund("a", 0.0100), _fund("bb", 0.0010), 36)
    assert t is not None
    assert abs(t.drift) < 0.1
    assert t.realised == pytest.approx(0.9, abs=0.1)


def test_break_even() -> None:
    assert cost.yearly_saving(10_000, 0.000945, 0.0002) == pytest.approx(7.45)
    assert cost.break_even_years(0.003, 0.0, 0.15, 0.0) == 0.0
    never_sell = cost.break_even_years(0.003, 0.5, 0.15, 0.0, later_rate=0.0)
    sells = cost.break_even_years(0.003, 0.5, 0.15, 0.0)
    assert never_sell is not None and sells is not None
    # 7.5% of tax against roughly 0.3% a year
    assert 24 < never_sell < 32
    assert sells < never_sell
    assert cost.break_even_years(0.0, 0.5, 0.15, 0.0) is None


def test_luck_finds_real_skill_and_ignores_noise() -> None:
    rng = np.random.default_rng(3)
    n, k = 72, 300
    market = rng.normal(0.8, 4.5, n)
    resid = rng.normal(0, 0.8, (n, k))
    edges = [
        luck.edge(market + resid[:, i] + (0.6 if i == 0 else 0), market[:, None]) for i in range(k)
    ]
    t = np.array([e.t for e in edges])
    null = luck.null_t(resid - resid.mean(axis=0), 400, seed=1)
    win = luck.stepdown(t, null)
    assert win[0]
    assert win.sum() <= 2
    assert edges[0].yearly == pytest.approx(7.2, abs=2.5)


def test_luck_false_alarm_rate_is_about_the_level() -> None:
    rng = np.random.default_rng(5)
    hits = 0
    for run in range(60):
        n, k = 72, 60
        common = rng.normal(0, 0.5, (n, 1))
        resid = rng.standard_t(5, (n, k)) * 0.7 + common
        market = rng.normal(0.8, 4.5, n)
        t = np.array([luck.edge(market + resid[:, i], market[:, None]).t for i in range(k)])
        hits += bool(luck.stepdown(t, luck.null_t(resid - resid.mean(0), 200, seed=run)).any())
    assert hits <= 12


def test_bh() -> None:
    p = np.array([0.0001, 0.001, 0.2, 0.5, 0.9])
    assert luck.bh(p, 0.1).tolist() == [True, True, False, False, False]
    assert luck.years_needed(5.4, 1.0) == pytest.approx(228.6, abs=1)


class _Memory(fetch.Client):
    def __init__(self, blob: bytes) -> None:
        super().__init__(gap=0)
        self.blob = blob

    def span(self, url: str, start: int, end: int) -> bytes:
        return self.blob[start : end + 1]


def test_one_table_is_read_out_of_a_remote_zip() -> None:
    buf = io.BytesIO()
    body = "ID\tVALUE\n" + "\n".join(f"{i}\t{i * i}" for i in range(50_000))
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("other.tsv", "x" * 100_000)
        z.writestr("data/WANTED.tsv", body)
    blob = buf.getvalue()
    rz = fetch.RemoteZip(_Memory(blob), "u", len(blob))
    got = list(tables.rows(rz.stream("wanted.tsv", piece=10_000), ["value", "nothere", "id"]))
    assert len(got) == 50_000
    assert got[-1] == [str(49_999**2), "", "49999"]


def test_later_months_go_to_the_sealed_folder_only(tmp_path: Path) -> None:
    cut = tables.month("2025-06-30")
    assert cut is not None
    s = tables.Split(tmp_path / "open.csv", tmp_path / "sealed" / "s.csv", ["m"], cut)
    for d in ("30-JUN-2025", "2025-07-31", "20250501"):
        m = tables.month(d)
        assert m is not None
        s.write(m, [tables.month_name(m)])
    s.close()
    assert (tmp_path / "open.csv").read_text().split() == ["m", "2025-06", "2025-05"]
    assert (tmp_path / "sealed" / "s.csv").read_text().split() == ["m", "2025-07"]


def test_month_names() -> None:
    assert [tables.month(f"01-{m}-2025") for m in ("JAN", "SEP", "DEC")] == [
        24300,
        24308,
        24311,
    ]


def test_bad_numbers_and_dates() -> None:
    assert tables.number("N/A") is None
    assert tables.number("nan") is None
    assert tables.month("soon") is None
    assert math.isclose(cost.tick_spread(50.0), 0.0002)


def test_yardstick_picks_the_right_mix_and_not_the_edge() -> None:
    rng = np.random.default_rng(11)
    x = rng.normal(0.6, 4, (72, 12))
    cash = np.full(72, 0.2)
    y = cash + 0.7 * (x[:, 3] - cash) + 0.3 * (x[:, 8] - cash) - 0.05 + rng.normal(0, 0.1, 72)
    y[:6] = np.nan
    e, cols, resid = yardstick.rate(y, x, cash)
    assert set(cols) >= {3, 8} and len(cols) <= 3
    assert e.yearly == pytest.approx(-0.6, abs=0.3)
    assert e.months == 66 and np.isnan(resid[:6]).all()
    _, again, _ = yardstick.rate(y + 5.0, x, cash)
    assert again == cols


def test_newest_filing_wins_and_bad_months_go(tmp_path: Path) -> None:
    p = tmp_path / "r.csv"
    p.write_text(
        "acc,filed,series,class,month,ret\n"
        "1,30-NOV-2024,S1,C1,24296,1.5\n"
        "2,15-DEC-2024,S1,C1,24296,1.7\n"
        "3,01-DEC-2024,S1,C1,24295,N/A\n"
        "4,01-DEC-2024,S2,,24295,0.4\n"
    )
    got, ends = panel.read([p])
    assert got == {"C1": {24296: 1.7}, "S2": {24295: 0.4}}
    assert ends["S2"] == {24295: 24297}
    r = {0: 0.0, 1: 0.0, 2: 0.0, 3: 1.0, 4: 0.0, 5: 900.0, 6: 2.0, 7: 0.0}
    assert panel.clean(r) == {3: 1.0, 4: 0.0, 6: 2.0, 7: 0.0}
    assert panel.longest_run({1: 0, 2: 0, 9: 0, 10: 0, 12: 0}) == [9, 10, 12]


def test_returns_written_as_fractions_are_spotted() -> None:
    m = {i: float(v) for i, v in enumerate(np.random.default_rng(2).normal(1, 4, 40))}
    assert panel.fractions({i: v / 100 for i, v in m.items()}, m)
    assert not panel.fractions({i: v * 0.9 for i, v in m.items()}, m)


def test_records_to_page_files(tmp_path: Path) -> None:
    """Made-up funds, only to find bugs: a skilled one, an index pair, noise and a closed fund."""
    rng = np.random.default_rng(4)
    first, n = 24240, 66
    cut = first + n - 1
    cash = np.full(n, 0.2)
    market, bonds = rng.normal(0.9, 4.5, n), rng.normal(0.3, 1.5, n)

    def rec(id: str, y: np.ndarray, **k: object) -> build.Record:
        r = {first + i: float(v) for i, v in enumerate(y)}
        base: dict[str, object] = {"series": f"S{id}", "name": f"Fund {id}", "returns": r}
        return build.Record(id=id, **{**base, **k})  # type: ignore[arg-type]

    shares = {"kind": "shares", "index": "big", "follows": True, "exchange_traded": True}
    shares |= {"weights": {"A": 1.0}, "countries": {"US": 1.0}, "assets": 1e10}
    sticks = [
        rec("VTI", market - 0.002, ticker="VTI", fee=0.0003),
        rec("BND", bonds - 0.002, ticker="BND", fee=0.0003),
    ]
    dear = rec("DEAR", market - 0.05 + rng.normal(0, 0.01, n), fee=0.006, ticker="DEAR", **shares)
    cheap = rec("LOW", market + rng.normal(0, 0.01, n), fee=0.0002, ticker="LOW", **shares)
    star = rec("STAR", market + 1.2 + rng.normal(0, 0.8, n), fee=0.01)
    shut = rec("SHUT", market - 0.9 + rng.normal(0, 0.8, n), fee=0.01, closed="2025-06")
    noise = [rec(f"N{i}", market + rng.normal(0, 1, n), fee=0.01) for i in range(30)]
    everyone = [*sticks, dear, cheap, star, shut, *noise]
    rated = build.rate_all(everyone, sticks, rec("CASH", cash), cut)
    twins = build.find_twins(everyone, cut)
    assert rated["STAR"].verdict == "S"
    assert rated["SHUT"].verdict == "W"
    assert rated["DEAR"].verdict == "I"
    assert sum(rated[f"N{i}"].verdict == "C" for i in range(30)) >= 29
    assert {k: v[0] for k, v in twins.items()} == {"DEAR": "LOW"}
    assert build.overpaid(everyone, twins) == {"SDEAR": pytest.approx(1e10 * 0.0058)}
    build.write(tmp_path, everyone, rated, twins, {"featured": ["DEAR"]})
    rows = (tmp_path / "funds.csv").read_text().splitlines()
    assert len(rows) == len(everyone) + 1
    assert all(r.count("\t") == len(build.COLUMNS) - 1 for r in rows)


def test_sealed_score_counts_missing_apart() -> None:
    a = {m: 1.0 for m in range(100, 112)}
    good = {m: 1.01 for m in a}
    bad = {m: 1.0 + (-1) ** m for m in a}
    pairs = [
        {"id": "a", "twin": t, "name": t, "fee": "0.002", "twin_fee": "0.001"}
        for t in ("good", "bad", "gone", "dear")
    ]
    returns = {"a": a, "good": good, "bad": bad, "dear": good}
    got = sealed.score(pairs, returns, {"a": 0.002, "dear": 0.003}, 100)
    assert (got["scored"], got["passed"], got["missing"]) == (3, 1, ["gone"])
    assert got["fee_lost"] == ["dear"]
    assert got["verdict"] == "fail"


def test_sealed_folder_is_read_like_the_open_one(tmp_path: Path) -> None:
    data, shut = tmp_path / "data", tmp_path / "sealed"
    for d in (data, shut / "nport", shut / "rr", shut / "trusts"):
        d.mkdir(parents=True)
    first = 24306
    rows = ["acc,filed,series,class,month,ret"]
    for i in range(12):
        rows.append(f"1,01-SEP-2026,S1,C1,{first + i},{i % 3}")
        rows.append(f"2,01-SEP-2026,S2,C2,{first + i},{i % 3}.01")
    (shut / "nport" / "2026q3_return.csv").write_text("\n".join(rows) + "\n")
    (data / "pairs.csv").write_text(
        "id,twin,name,grade,fee,twin_fee,over,counted\n"
        "C1,C2,one to two,same index,0.002,0.001,5,1\n"
    )
    got = sealed.run(data, shut)
    assert got["counted pairs"]["passed"] == 1
    assert got["counted pairs"]["verdict"] == "pass"


def test_the_contact_goes_to_the_filings_site_only(tmp_path: Path) -> None:
    p = tmp_path / "contact.txt"
    p.write_text("Somebody contact@example.org\n")
    c = fetch.Client(p)
    assert c.agent("https://www.sec.gov/x") == "Somebody contact@example.org"
    for other in ("https://example.com/x", "http://www.sec.gov/x", "https://www.sec.gov.evil.org/"):
        assert c.agent(other) == fetch.AGENT
    ask = urllib.request.Request("https://www.sec.gov/a")
    move = fetch.SameHost().redirect_request
    none = HTTPMessage()
    assert move(ask, io.BytesIO(), 302, "", none, "https://example.com/a") is None
    assert move(ask, io.BytesIO(), 302, "", none, "https://www.sec.gov/b") is not None


def test_yearly_returns_are_judged_with_few_years() -> None:
    assert annual.tail(2.571, 5) == pytest.approx(0.05, abs=0.001)
    assert annual.tail(0.0, 9) == pytest.approx(1.0)
    assert annual.holm([0.001, 0.2, 0.02], 0.05) == [True, False, True]
    rng = np.random.default_rng(8)
    years = range(2005, 2019)
    market = {y: float(v) for y, v in zip(years, rng.normal(8, 17, 14), strict=True)}
    bonds = {y: float(v) for y, v in zip(years, rng.normal(4, 4, 14), strict=True)}
    shelf = {"M": market, "B": bonds, "CASH": dict.fromkeys(years, 1.0)}
    funds = {
        "bad": {y: market[y] - 4 + float(rng.normal(0, 0.5)) for y in years},
        "short": {y: market[y] for y in range(2005, 2009)},
    }
    got = annual.rate_all(funds, shelf, "CASH")
    assert set(got) == {"bad"}
    e, mix, p = got["bad"]
    assert mix[0][0] == "M" and e.yearly == pytest.approx(-4, abs=1) and p < 0.001


def test_entry_charges_taken_off_every_month_are_undone() -> None:
    base = {m: float(v) for m, v in enumerate(np.random.default_rng(6).normal(1, 4, 40), 24240)}
    classes = {
        "I": base,
        "C": {m: v - 0.08 for m, v in base.items()} | {24250: 99.0},
        "A": {m: v - 5.75 for m, v in base.items()},
    }
    got, mended = panel.align(classes, {"I": 0.005, "C": 0.015, "A": 0.0075})
    assert mended == {"A"}
    assert got["I"] == base
    assert 24250 not in got["C"] and len(got["C"]) == 39
    assert got["A"][24241] == pytest.approx(base[24241] - 0.25 / 12)


def test_months_are_checked_against_the_prospectus_year() -> None:
    r = {2023 * 12 + m: 1.0 for m in range(12)}
    assert panel.yearly_gap(r, {2023: 12.68, 2022: 5.0}) == pytest.approx(0, abs=0.01)
    assert panel.yearly_gap(r, {2021: 3.0}) is None


def test_months_listed_backwards_are_put_in_order() -> None:
    rng = np.random.default_rng(12)
    x = rng.normal(1, 4, (48, 3))
    right = {24240 + i: float(v) for i, v in enumerate(x[:, 0] + rng.normal(0, 0.3, 48))}
    end = {24240 + i: 24240 + i - i % 3 + 2 for i in range(48)}
    wrong = panel.swap(right, end)
    assert wrong != right and sum(wrong.values()) == pytest.approx(sum(right.values()))
    assert panel.backwards(wrong, end, x, 24240) == (right, True)
    assert panel.backwards(right, end, x, 24240) == (right, False)
    assert panel.swap({24240: 1.0, 24241: 2.0}, {24240: 24242, 24241: 24242}) == {24241: 2.0}


START = 2019 * 12 + 7  # August 2019: filings end in October, January, April and July


def fractioned(until: int) -> tuple[dict[int, float], dict[int, float], dict[int, int], np.ndarray]:
    """A made-up fund's true months, what it filed (fractions up to ``until``), where each month
    was filed, and its yardsticks."""
    rng = np.random.default_rng(8)
    x = rng.normal(0.8, 4, (65, 3))
    y = 0.7 * x[:, 0] + 0.3 * x[:, 1] + rng.normal(0, 0.3, 65)
    true = {START + i: float(v) for i, v in enumerate(y)}
    filed = {m: v / 100 if m <= until else v for m, v in true.items()}
    return true, filed, {m: START + (m - START) // 3 * 3 + 2 for m in true}, x


def repaired(
    filed: dict[int, float], end: dict[int, int], years: dict[str, dict[int, float]], x: np.ndarray
) -> dict[int, float]:
    fee = {"I": 0.005, "A": 0.0075}
    return panel.percent({"I": filed}, {"I": end}, years, fee, x, START)[0]["I"]


def year(r: dict[int, float], y: int) -> float:
    return panel.compound(r, range(y * 12, y * 12 + 12))


def test_fractions_in_filings_that_cross_calendar_quarters() -> None:
    true, filed, end, x = fractioned(2020 * 12 + 3)  # to April 2020
    calm = np.full(x.shape, np.nan)  # no yardstick to guess from: the year alone decides
    got = repaired(filed, end, {"I": {2020: year(true, 2020)}}, calm)
    assert year(got, 2020) == pytest.approx(year(true, 2020))


def test_fractions_when_only_a_sister_class_shows_its_years() -> None:
    true, filed, end, x = fractioned(2020 * 12 + 3)
    calm = np.full(x.shape, np.nan)
    got = repaired(filed, end, {"A": {2020: year(true, 2020) - 0.25}}, calm)
    assert year(got, 2020) == pytest.approx(year(true, 2020))


def test_fractions_in_2019_which_never_has_twelve_months() -> None:
    true, filed, end, x = fractioned(2019 * 12 + 9)  # to October 2019, before any whole year
    years = {"I": {y: year(true, y) for y in range(2020, 2024)}}
    assert repaired(filed, end, years, x) == pytest.approx(true)
    assert repaired(true, end, years, x) == true


def test_fractions_that_stop_in_the_middle_of_a_filing() -> None:
    true, filed, end, x = fractioned(2020 * 12 + 8)  # September 2020; the filing ends in October
    got = repaired(filed, end, {"I": {2020: year(true, 2020)}}, x)
    assert year(got, 2020) == pytest.approx(year(true, 2020), abs=0.5)


def prospectus(path: Path, rows: list[tuple[int, str, float]]) -> Path:
    path.write_text(
        "acc,filed,cik,series,class,tag,ddate,measure,dims,value\n"
        + "".join(f"{a},20150101,1,S1,C1,{tag},20150101,,,{v}\n" for a, tag, v in rows)
    )
    return path


def test_the_reading_that_fits_the_five_year_average_wins(tmp_path: Path) -> None:
    years = {2010: 0.10, 2011: -0.01, 2012: 0.02, 2014: 0.0371}
    rows = [(a, f"AnnualReturn{y}", v) for a in (1, 2, 3) for y, v in years.items()]
    rows += [(1, "AnnualReturn2013", 0.0751), (2, "AnnualReturn2013", 0.2022)]
    rows += [(3, "AnnualReturn2013", 0.2022), (3, "MaximumSalesChargeImposedOn"
              "PurchasesOverOfferingPrice", 0.0575)]  # fmt: skip
    true = (1.10 * 0.99 * 1.02 * 1.0751 * 1.0371 * (1 - 0.0575)) ** 0.2 - 1
    got = annual.read([prospectus(tmp_path / "n.csv", [*rows, (3, AVG5, round(true, 4))])])
    assert got["S1"]["C1"][2013] == pytest.approx(7.51)
    assert annual.read([prospectus(tmp_path / "m.csv", rows)])["S1"]["C1"][2013] == 20.22


AVG5 = "AverageAnnualReturnYear05"


def test_years_filed_under_the_wrong_label_are_moved(tmp_path: Path) -> None:
    true = {2016: 0.1053, 2017: 0.2326, 2018: -0.0375, 2019: 0.3213, 2020: 0.2040}
    text = "acc,filed,cik,series,class,tag,ddate,measure,dims,value\n"
    for y, v in true.items():
        text += f"1,20210901,1,S1,C1,AnnualReturn{y},,,,{v}\n"
    for y, v in (true | {2021: 0.2771}).items():  # filed in 2022, labelled a year early
        text += f"2,20220901,1,S1,C1,AnnualReturn{y - 1},,,,{v}\n"
    p = tmp_path / "x_num.csv"
    p.write_text(text)
    want = {y: 100 * v for y, v in (true | {2021: 0.2771}).items()}
    assert annual.read([p])["S1"]["C1"] == pytest.approx(want)


def test_a_year_the_fund_opened_in_is_not_a_whole_year(tmp_path: Path) -> None:
    rows = [(1, f"AnnualReturn{y}", 0.1) for y in range(2012, 2017)]
    rows += [(1, "AverageAnnualReturnYear01", 0.1), (1, "AverageAnnualReturnSinceInception", 0.1)]
    got = annual.read([prospectus(tmp_path / "n.csv", rows)])
    assert sorted(got["S1"]["C1"]) == [2013, 2014, 2015, 2016]
    got = annual.read([prospectus(tmp_path / "m.csv", [*rows, (1, AVG5, 0.1)])])
    assert sorted(got["S1"]["C1"]) == [2012, 2013, 2014, 2015, 2016]
    # an old fund that leaves the 5-year figure out once did not open again
    old = [(1, "AnnualReturn2011", 0.1), *rows]
    got = annual.read([prospectus(tmp_path / "o.csv", old)])
    assert sorted(got["S1"]["C1"]) == [2011, 2012, 2013, 2014, 2015, 2016]


def test_range_is_wider_when_years_are_few() -> None:
    assert annual.reach(3) == pytest.approx(3.182, abs=0.02)
    assert annual.reach(120) == pytest.approx(1.980, abs=0.02)


def test_rival_names_the_cheapest_fund_of_the_group() -> None:
    rng = np.random.default_rng(5)
    a, b = rng.normal(0, 4, 36), rng.normal(0, 4, 36)
    cut = 24305

    def rec(i: str, x: np.ndarray, fee: float, size: float = 1e9) -> build.Record:
        months = {cut - 35 + k: float(v) for k, v in enumerate(x)}
        return build.Record(
            i, f"S{i}", i, fee=fee, assets=size, exchange_traded=True, returns=months
        )

    sticks = [rec("A", a, 0.001), rec("B", b, 0.001)]
    dear = rec("DEAR", a + rng.normal(0, 2, 36), 0.01)
    small = rec("SMALL", a, 0.0001, 1e6)
    got = build.same_group([*sticks, dear, small], sticks, cut)
    assert got == {"DEAR": "A"}


def test_years_before_a_fund_existed_are_skipped(tmp_path: Path) -> None:
    p = tmp_path / "x_num.csv"
    p.write_text(
        "acc,filed,cik,series,class,tag,ddate,measure,dims,value\n"
        "1,20200101,1,S1,C1,AnnualReturn2017,20200101,,,0\n"
        "1,20200101,1,S1,C1,AnnualReturn2018,20200101,,,0.05\n"
    )
    assert annual.read([p]) == {"S1": {"C1": {2018: 5.0}}}


def test_a_number_belongs_to_the_fund_in_its_own_label() -> None:
    row = {"series": "S000000001", "class": "C000000001", "dims": ""}
    assert tables.owner(row) == ("S000000001", "C000000001")
    other = {**row, "dims": "LegalEntity=S000000002;ProspectusShareClass=C000000003;"}
    assert tables.owner(other) == ("S000000002", "C000000003")
    assert tables.owner({**row, "dims": "LegalEntity=S000000002;"}) == ("S000000002", "")


def test_waiting_file_holds_what_the_first_check_could_not_score(tmp_path: Path) -> None:
    path = Path(__file__).parents[1] / "research/results/fund-twins-waiting.json"
    first = later.unpack(path, tmp_path)
    counted = later.waiting([first], later.COUNTED)
    assert len(counted) == 43 and first[later.COUNTED]["passed"] == 67
    rows = later.pick(tmp_path / "pairs.csv", later.waiting([first], later.EVERY), False)
    assert {r["name"] for r in rows if r["counted"] == "1"} == counted
    assert len(later.pick(tmp_path / "rivals.csv", later.waiting([first], later.RIVAL), True)) == 26
    changed = tmp_path / "changed.json"
    changed.write_text(path.read_text().replace("0.0015", "0.0014", 1))
    with pytest.raises(SystemExit):
        later.unpack(changed, tmp_path)


def test_later_check_scores_only_what_was_missing(tmp_path: Path) -> None:
    data, shut = tmp_path / "data", tmp_path / "sealed"
    for d in (data / "nport", data / "rr", data / "trusts", shut / "nport", shut / "rr"):
        d.mkdir(parents=True)
    (shut / "trusts").mkdir()
    (data / "backwards.json").write_text("[]")
    first = 24306
    rows = ["acc,filed,series,class,month,ret"]
    for c in range(1, 5):
        rows += [f"{c},01-SEP-2026,S{c},C{c},{first + i},{i % 3}" for i in range(12)]
    (shut / "nport" / "2026q4_return.csv").write_text("\n".join(rows) + "\n")
    head = "id,twin,name,grade,fee,twin_fee,over,counted\n"
    old, new = "C1,C2,old,same index,0.002,0.001,5,1\n", "C3,C4,new,same index,0.002,0.001,5,1\n"
    (data / "pairs.csv").write_text(head + old + new)
    (data / "rivals.csv").write_text(head + old + new)
    part = {"scored": 1, "passed": 0, "missing": ["new"], "fee_lost": ["old"]}
    part["failed"] = ["old: wobble 1.60, copy minus original -0.70"]
    before = {k: part for k in (later.COUNTED, later.EVERY, later.RIVAL)}
    got = later.run(data, shut, [before])
    assert (got[later.COUNTED]["pairs"], got[later.COUNTED]["passed"]) == (1, 1)
    assert "old" not in str(got[later.EVERY])
    assert got["all checks together"][later.COUNTED]["scored"] == 2
    with pytest.raises(SystemExit):
        later.run(data, shut, [{**before, later.COUNTED: {**part, "missing": []}}])
    with pytest.raises(SystemExit):
        later.check_frozen(data, {"pairs.csv": "0" * 16})
    state = outcome.standing([before], later.EVERY)
    assert state["new"] == ("wait", "")
    assert state["old"][0] == "fail" and state["old"][1].count(" and ") == 2
    assert outcome.standing([before, got], later.EVERY).keys() == {"old"}


def swedish(fund: str, fees: dict[str, str], prices: dict[str, float], w: float = 100.0) -> str:
    """One made-up report in the regulator's format."""
    classes = "".join(
        f"<Förvaltningsavgift><Andelsklass_namn>{k}</Andelsklass_namn><Förvaltningsavgift_Typ>"
        f"<Förvaltningsavgift_fast>{v}</Förvaltningsavgift_fast></Förvaltningsavgift_Typ>"
        "</Förvaltningsavgift>"
        for k, v in fees.items()
    )
    held = "".join(
        "<FinansielltInstrument><Tillgångsslag_enligt_LVF_5_kap>ÖverlåtbartVärdepapper"
        f"</Tillgångsslag_enligt_LVF_5_kap><ISIN-kod_instrument>{k}</ISIN-kod_instrument>"
        "<Landkod_Emittent>SE</Landkod_Emittent><Nominellt_belopp />"
        f"<Kurs_som_använts_vid_värdering_av_instrumentet>{p}"
        "</Kurs_som_använts_vid_värdering_av_instrumentet>"
        "<Valutakurs_instrument>1.</Valutakurs_instrument><Andel_av_fondförmögenhet_instrument>"
        f"{w / len(prices)}</Andel_av_fondförmögenhet_instrument></FinansielltInstrument>"
        for k, p in prices.items()
    )
    return (
        '<?xml version="1.0" encoding="utf-8"?><VärdepappersfondInnehav xmlns="http://x/1">'
        "<Bolagsinformation><Fondbolag_namn>House</Fondbolag_namn></Bolagsinformation>"
        f"<Fondinformation><Fond_institutnummer>{fund}</Fond_institutnummer>"
        f"<Fond_namn>Fund {fund}</Fond_namn><Förvaltningsavgift><MedAndelsklasser>{classes}"
        "</MedAndelsklasser></Förvaltningsavgift><Fondförmögenhet>900000000</Fondförmögenhet>"
        "<Standardavvikelse_24_månader>12.5</Standardavvikelse_24_månader><Jämförelseindex>"
        "<Jämförelseindex>SIX Portfolio Return Index</Jämförelseindex></Jämförelseindex>"
        f"<FinansiellaInstrument>{held}</FinansiellaInstrument></Fondinformation>"
        "</VärdepappersfondInnehav>"
    )


def test_swedish_funds_from_file_to_score(tmp_path: Path) -> None:
    rng = np.random.default_rng(3)
    data, shut = tmp_path / "data", tmp_path / "sealed"
    (data / "se").mkdir(parents=True)
    shut.mkdir()
    codes = [f"SE000000{k}000" for k in range(10)]
    level = np.full(10, 100.0)
    quarters = [f"{y}Q{q}" for y in range(2022, 2027) for q in range(1, 5)]
    for q in [q for q in quarters if "2022Q3" <= q <= "2026Q3"]:
        level *= 1 + rng.normal(0.02, 0.08, 10)
        price = {c: round(float(p), 4) for c, p in zip(codes, level, strict=True)}
        some = dict(list(price.items())[:5])
        with zipfile.ZipFile((data / "se" if q <= "2025Q3" else shut) / f"{q}.zip", "w") as z:
            z.writestr(
                "a_1_X_2026-01-01 10.00.xml", swedish("1", {"A": "1,40", "B": "0.90"}, price)
            )
            z.writestr(
                "b_2_X_2026-01-01 10.00.xml", swedish("2", {"A": "0.30", "B": "0.20"}, price)
            )
            z.writestr("c_3_X_2026-01-01 10.00.xml", swedish("3", {"A": "0.10"}, some))
    sweden.pairs(data)
    found = (data / "se_candidates.csv").read_text().splitlines()
    assert [r.split(",")[:2] for r in found[1:]] == [["1", "2"]]
    got = sweden.score(data, shut)
    ours, rival = got["pairs"], got[sweden.RIVAL]
    assert isinstance(ours, dict) and isinstance(rival, dict)
    assert (ours["scored"], ours["passed"], ours["verdict"]) == (1, 1, "pass")
    assert (rival["scored"], rival["passed"]) == (1, 0)


def test_swedish_prices_that_jump_are_a_split() -> None:
    r = sweden.Report("1", "", "", "", {"": 1.0}, False, 1e9, 10.0, "", {"X": 0.95, "Y": 0.05})
    assert sweden.implied(r, {"X": 10, "Y": 10}, {"X": 11, "Y": 1}) == pytest.approx(10)
    assert sweden.implied(r, {"X": 10, "Y": 10}, {"X": 1, "Y": 11}) is None


def test_swedish_benchmarks_and_names_are_read_in_plain_words() -> None:
    assert sweden.index_key("Jämförelseindex saknas") == ""
    assert sweden.index_key("SIXPRX") == sweden.index_key("SIX Portfolio Return Index")
    assert "values screen" in near_miss(sweden.english("OMXSBESGGI"), "OMX Stockholm Benchmark")
    assert "size" in near_miss(sweden.english("Sverige Småbolag"), "Sverige")
    assert "growth" not in near_miss(sweden.english("Tillväxtmarknad"), "")


def test_swedish_screen_is_read_from_the_holdings() -> None:
    assert sweden.one_sided({"A": 0.9, "ARMS": 0.027}, {"A": 0.95}) == pytest.approx(0.027)
    assert sweden.one_sided({"A": 0.9}, {"A": 0.8}) == 0
