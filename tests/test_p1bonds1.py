"""p1-bonds-1 (private dataset P1): row filter, coupon parse, country index, pool calendar."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "p1bonds1.py"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    spec = importlib.util.spec_from_file_location("p1bonds1_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def row(**kw: str) -> dict[str, str]:
    base = {
        "NewID": "1",
        "Name": "Ruritania 5.00% Bond",
        "Year": "1880",
        "Month": "1",
        "ISO": "RUR",
        "Type": "Government Bond",
        "Currency": "GBP",
        "CapitalPar": "100",
        "PriceMonthLate": "90",
        "YieldInvt": "5.5",
    }
    return {**base, **kw}


def test_coupon_parse(m: ModuleType) -> None:
    assert m.coupon_of("Venezuela 1.50% Bond") == 1.5
    assert m.coupon_of("Chile 4 % Loan 1886") == 4.0
    assert m.coupon_of("Austria Anglo-Austrian Committee's Certificates") is None


def test_row_filter_keeps_sterling_government_bonds_at_par_100(m: ModuleType) -> None:
    assert m.keep_row(row())
    assert m.keep_row(row(CapitalPar=""))
    assert not m.keep_row(row(Currency="USD"))
    assert not m.keep_row(row(CapitalPar="20"))
    assert not m.keep_row(row(Type="Corporate Bond"))
    assert not m.keep_row(row(ISO="GBR"))
    assert not m.keep_row(row(ISO=""))


def test_parse_rows_window_coupon_and_price(m: ModuleType) -> None:
    rows = [
        row(),
        row(Year="1868"),  # before the window
        row(Year="1927"),  # after the window
        row(Name="No coupon here"),
        row(PriceMonthLate=""),
        row(PriceMonthLate="0"),
        row(YieldInvt=""),
    ]
    qs = m.parse_rows(rows)
    assert len(qs) == 2
    assert qs[0].has_yield and not qs[1].has_yield
    assert qs[0].coupon == 5.0 and qs[0].price == 90.0


def q(
    m: ModuleType, sid: str, month: int, price: float, coupon: float = 6.0, has_yield: bool = True
) -> object:
    return m.Quote(sid, "RUR", month, price, coupon, has_yield)


def test_country_index_is_chained_median_of_total_returns(m: ModuleType) -> None:
    t0 = m.ym(1880, 1)
    quotes = [q(m, s, t0 + k, 100.0) for s in "abc" for k in (0, 1)]
    quotes += [q(m, "a", t0 + 2, 99.5), q(m, "b", t0 + 2, 100.0), q(m, "c", t0 + 2, 120.0)]
    lev, nsec = m.country_levels(quotes)
    assert nsec == {"RUR": 3}
    # the first counted month (t0+1) is the run's base; then the median of (P_t + 0.5) / 100
    # over 1.000, 1.005 and 1.205: security b's 1.005
    assert sorted(lev["RUR"]) == [t0 + 1, t0 + 2]
    assert lev["RUR"][t0 + 1] == 100.0
    assert math.isclose(lev["RUR"][t0 + 2], 100.5)
    lev_p, _ = m.country_levels(quotes, income="none")
    assert math.isclose(lev_p["RUR"][t0 + 2], 100.0)  # median price change (b): 0
    up = [q(m, s, t0 + k, 100.0, has_yield=False) for s in "abc" for k in (0, 1, 2)]
    lev_y, _ = m.country_levels(up, income="yield")
    assert math.isclose(lev_y["RUR"][t0 + 2], 100.0)  # no printed yield: no coupon credited
    lev_c, _ = m.country_levels(up)
    assert math.isclose(lev_c["RUR"][t0 + 2], 100.5)  # nominal coupon: 6 / 12 a month


def test_thin_month_breaks_the_series(m: ModuleType) -> None:
    t0 = m.ym(1880, 1)
    quotes = []
    for k in range(5):
        n = 2 if k == 2 else 3  # month t0+2: only two securities priced
        quotes += [q(m, s, t0 + k, 100.0 + k) for s in "abc"[:n]]
    lev, _ = m.country_levels(quotes)
    # t0+1 counted (base of run 1); t0+2 too thin; t0+3 has two pairs only (c has no price at
    # t0+2); t0+4 is the base of run 2, never consecutive with run 1
    assert sorted(lev["RUR"]) == [t0 + 1, t0 + 4]


def test_link_months_is_single_linkage(m: ModuleType) -> None:
    groups = m.link_months([(10, 15), (12, 20), (21, 25), (3, 5)])
    assert groups == [[(3, 5)], [(10, 15), (12, 20)], [(21, 25)]]


def test_threshold_rule_picks_largest_rung_with_enough_clusters(m: ModuleType) -> None:
    mk = [m.Count(d, 0, n, 0, 0) for d, n in zip(m.LADDER, (5, 9, 10, 20, 30, 40), strict=True)]
    assert m.LADDER[m.choose(mk)] == 0.15
    few = [m.Count(d, 0, 1, 0, 0) for d in m.LADDER]
    assert m.LADDER[m.choose(few)] == 0.05


def test_book_view_averages_scored_countries(m: ModuleType) -> None:
    i17 = sys.modules["insure1709"]  # loaded by the module under test

    a = i17.Seg("A", [0, 1, 2], np.array([0.0, 0.10, -0.10]), np.ones(3), np.zeros(3))
    b = i17.Seg("B", [1, 2], np.array([0.0, 0.20]), np.zeros(2), np.zeros(2))
    bv = m.book_view([a, b])
    assert bv.months == [1, 2]
    assert np.allclose(bv.hold, [0.10, 0.05])
    assert np.allclose(bv.rule, [0.10, -0.05])


def test_p1_location_comes_from_the_private_registry(m: ModuleType, tmp_path: Path) -> None:
    cfg = tmp_path / "repo" / "local.toml"
    cfg.parent.mkdir()
    cfg.write_text('private_dir = "../private"\n[cache]\nroot = "/tmp/cache"\n')
    with pytest.raises(SystemExit, match="private registry not found"):
        m.p1_bonds(cfg)
    (tmp_path / "private").mkdir()
    reg = tmp_path / "private" / "datasets.toml"
    reg.write_text('[P1]\nbonds_zip = "some/dir/file.zip"\n')
    with pytest.raises(SystemExit, match="bonds_member"):
        m.p1_bonds(cfg)
    reg.write_text('[P1]\nbonds_zip = "some/dir/file.zip"\nbonds_member = "inner.csv"\n')
    assert m.p1_bonds(cfg) == ("some/dir/file.zip", "inner.csv")
    with pytest.raises(SystemExit, match="missing"):
        m.p1_bonds(tmp_path / "nowhere" / "local.toml")
