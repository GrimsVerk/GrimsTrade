"""tax-wedge-xc-1 step 1: edition parsing, as-known dating and dose rows (synthetic, offline)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import taxwedgexc1_step1 as tw  # type: ignore[import-not-found]  # noqa: E402

CSV = (
    '"","iso_2","iso_3","continent","country","2017","2018","2018.1","2019"\n'
    '"1","AA","aaa","EU","A","30","30","31","25"\n'
    '"2","BB","BBB","AS","B","NA",".","20","20 -- 18"\n'
    '"3","","x","AS","bad code","1","1","1","1"\n'
)


def test_parse_rates_reads_wide_rows_and_counts_oddities() -> None:
    panel, clash, bad = tw.parse_rates(CSV)
    assert set(panel) == {"AAA", "BBB"}  # upper-cased ISO3; row without a 3-letter code dropped
    assert panel["AAA"] == {2017: 30.0, 2018: 30.0, 2019: 25.0}  # first of the duplicate wins
    assert panel["BBB"] == {2018: 20.0}  # missing cells skipped; duplicate fills the gap
    assert clash == 1  # AAA 2018: 30 against 31
    assert bad == 1  # "20 -- 18" is not a number


def test_first_edition_and_return_year() -> None:
    eds = {2019: {"AAA": {2018: 1.0, 2019: 2.0}}, 2020: {"AAA": {2018: 9.0, 2019: 2.0, 2020: 3.0}}}
    first = tw.first_edition(eds)
    assert first[("AAA", 2018)] == 2019 and first[("AAA", 2020)] == 2020
    assert tw.return_year(2010, 2019) == 2011  # backfill: law in force, R = t + 1
    assert tw.return_year(2020, 2020) == 2021  # first printed in its own year's edition
    assert tw.return_year(2020, 2022) == 2023  # printed late: R moves later, never earlier
    assert tw.return_year(2025, 2025) == 2027  # the 2025 edition became public in 2026


def test_doses_use_one_edition_and_one_row_per_return_year() -> None:
    eds = {
        2019: {"AAA": {2015: 30.0, 2016: 30.0, 2018: 25.0, 2019: 25.0}},
        2020: {"AAA": {2015: 40.0, 2016: 30.0, 2017: 28.0, 2018: 25.0, 2019: 25.0, 2020: 20.0}},
        2021: {"AAA": {2017: 28.0, 2020: 20.0, 2021: 20.0}},
    }
    first = tw.first_edition(eds)
    d = tw.doses(eds, first, 3)
    assert d["AAA"][2019] == 25.0 - 30.0  # t 2018: both values from edition 2019
    assert d["AAA"][2020] == 25.0 - 30.0  # t 2019: edition 2019 (not 2020's revised 2016)
    assert d["AAA"][2021] == 20.0 - 28.0  # t 2020: edition 2020
    assert 2018 not in d["AAA"]  # t 2017 first in edition 2020, which has no 2014
    assert 2022 not in d["AAA"]  # t 2021 first in edition 2021, which has no 2018


def test_gate_panel_needs_full_years_and_window() -> None:
    full = {y: (12, 12) for y in range(1980, 2026)}
    cov = {"AAA": full, "BBB": {**full, 2010: (12, 3)}}
    d = {"AAA": {1983: 1.0, 1990: 1.0, 2025: 1.0}, "BBB": {2010: 1.0, 2011: 2.0}}
    g = tw.gate_panel(d, cov)
    assert g["AAA"] == {1990: 1.0}  # 1983 before FIRST_R, 2025 after LAST_R
    assert g["BBB"] == {2011: 2.0}  # 2010: too few stocks in the return year
    assert tw.gate_panel(d, cov, [2011]) == {"BBB": {2011: 2.0}}


def test_demean_and_zero_share() -> None:
    d = {"A": {1: 1.0, 2: 0.0}, "B": {1: 3.0, 2: 0.0}}
    dm = tw.demean_by_year(d)
    assert dm == {"A": {1: -1.0, 2: 0.0}, "B": {1: 1.0, 2: 0.0}}
    assert tw.zero_share(d) == 0.5


def test_gate_arrays_demean_and_zscore() -> None:
    g = {"A": {2000: 1.0, 2001: 0.0}, "B": {2000: 3.0, 2001: 2.0}}
    mk, yr, zd = tw.gate_arrays(g)
    assert mk == ["A", "A", "B", "B"] and yr == [2000, 2001, 2000, 2001]
    assert abs(float(zd.mean())) < 1e-12 and abs(float(zd.std()) - 1.0) < 1e-12
    assert zd[0] < 0 < zd[2]  # A below B within 2000


def test_sim_dk_size_and_power_on_a_small_panel() -> None:
    import numpy as np

    rng = np.random.default_rng(0)
    mk = [f"M{i}" for i in range(30) for _ in range(20)]
    yr = [y for _ in range(30) for y in range(1990, 2010)]
    zd = tw.zscore(rng.standard_normal(600).tolist())
    b0, t0 = tw.sim_dk(mk, yr, zd, 0.0, 200, 1)
    b3, t3 = tw.sim_dk(mk, yr, zd, 0.30, 200, 2)
    assert float(np.mean(t0 >= 2)) < 0.15  # roughly sized under the null
    assert float(np.mean(t3)) > float(np.mean(t0)) + 3  # a planted effect moves t
    b1, t1 = tw.sim_dk(mk, yr, zd, 0.30, 5, 2)
    assert np.allclose(t1, t3[:5])  # seeded: reproducible


def test_pooled_ir_is_mean_over_sd_of_year_sums() -> None:
    import numpy as np

    year = np.array([1, 1, 2, 2, 3, 3])
    xd = np.array([1.0, -1.0, 1.0, -1.0, 1.0, -1.0])
    ctrl = np.zeros((6, 1))
    y = np.array([1.0, 0.0, 2.0, 0.0, 3.0, 0.0])  # year sums 1, 2, 3
    assert abs(tw.pooled_ir(xd, ctrl, y, year) - 2.0) < 1e-12  # mean 2, SD 1
