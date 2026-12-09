"""Offline tests for lane carbon-xc-1 step 1 (synthetic data, no cache, no network)."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import carbonxc1 as cx  # type: ignore[import-not-found]  # noqa: E402


def _rec(series: str, country: str, year: int, value: float | None) -> dict[str, object]:
    return {
        "value": value,
        "variable": [
            {"concept": "Country", "id": country},
            {"concept": "Series", "id": series},
            {"concept": "Time", "id": f"YR{year}"},
            {"concept": "Version", "id": "200012"},
        ],
    }


def test_parse_vintage_keeps_series_apart_and_drops_nulls() -> None:
    doc = {
        "source": {
            "data": [
                _rec(cx.CO2_OLD, "AAA", 1999, 10.0),
                _rec(cx.GDP, "AAA", 1999, 5.0),
                _rec(cx.GDP, "AAA", 2000, None),
            ]
        }
    }
    v = cx.parse_vintage([doc])
    assert v[cx.CO2_OLD] == {"AAA": {1999: 10.0}}
    assert v[cx.GDP] == {"AAA": {1999: 5.0}}


def _vin(co2: dict[int, float], gdp: dict[int, float], code: str = cx.CO2_OLD) -> cx.Vintage:
    return {code: {"AAA": co2}, cx.GDP: {"AAA": gdp}}


def test_intensity_change_is_log_change_of_co2_per_gdp() -> None:
    v = _vin({1999: 100.0, 2000: 120.0}, {1999: 10.0, 2000: 11.0})
    got = cx.intensity_change(v, "AAA", 2000)
    assert got is not None
    assert math.isclose(got, math.log(1.2) - math.log(1.1))


def test_intensity_change_never_mixes_the_two_co2_series() -> None:
    v: cx.Vintage = {
        cx.CO2_OLD: {"AAA": {2000: 120.0}},  # legacy lacks 1999
        cx.CO2_NEW: {"AAA": {1999: 1.0, 2000: 1.1}},
        cx.GDP: {"AAA": {1999: 10.0, 2000: 10.0}},
    }
    got = cx.intensity_change(v, "AAA", 2000)
    assert got is not None
    assert math.isclose(got, math.log(1.1))  # the EDGAR series alone


def test_first_publication_and_rows_use_the_first_vintage_only() -> None:
    v2001 = _vin({1999: 100.0, 2000: 120.0}, {1999: 10.0, 2000: 10.0})
    # the 2002 vintage revises 2000 and adds 2001
    v2002 = _vin({1999: 100.0, 2000: 150.0, 2001: 150.0}, {1999: 10.0, 2000: 10.0, 2001: 10.0})
    vints = {2001: v2001, 2002: v2002}
    first = cx.first_publication(vints)
    assert first[("AAA", 2000)] == 2001
    assert first[("AAA", 2001)] == 2002
    rows = cx.as_known_rows(vints, first)
    assert [(w.r, w.t) for w in rows] == [(2002, 2000), (2003, 2001)]
    assert math.isclose(rows[0].dose, math.log(1.2))  # first-published, not the revision
    assert math.isclose(rows[1].dose, 0.0)


def test_one_row_per_market_and_return_year_keeps_the_latest_data_year() -> None:
    v = _vin({1998: 1.0, 1999: 2.0, 2000: 4.0}, {1998: 1.0, 1999: 1.0, 2000: 1.0})
    rows = cx.as_known_rows({2001: v}, cx.first_publication({2001: v}))
    assert [(w.r, w.t) for w in rows] == [(2002, 2000)]


def test_gate_rows_apply_the_card_filters() -> None:
    def row(r: int, t: int, fuel: float | None = 1.0) -> cx.Row:
        return cx.Row("AAA", r, t, r - 1, 0.1, fuel, 0.0)

    jkp = {"AAA": set(range(1990, 2026))}
    rows = [row(2000, 1998), row(2025, 2023), row(2010, 2002), row(2001, 1984)]
    rows.append(row(2003, 2001, None))
    assert [(w.r, w.t) for w in cx.gate_rows(rows, jkp)] == [(2000, 1998)]
    assert cx.gate_rows([row(1991, 1989)], {"AAA": {1991}}) == []  # needs R - 1 too


def test_n_eff_cap_and_effective_markets() -> None:
    # two markets moving together: c = 1, one effective market
    d = {m: {y: float(y % 3) for y in range(2000, 2012)} for m in ("A", "B")}
    r = cx.n_eff(d)
    assert math.isclose(r["mean_pair_corr"], 1.0)
    assert math.isclose(r["eff_markets"], 1.0)
    assert r["n_eff"] <= r["years_x_eff"]


def test_power_and_bar() -> None:
    assert math.isclose(cx.z_bar(151), 3.2106, abs_tol=1e-3)
    assert cx.power(0.30, 200, cx.z_bar(151)) > cx.power(0.30, 150, cx.z_bar(151))


def test_w29_reference_reads_gate_power_grid() -> None:
    ref = cx.w29_reference(0.30)
    assert 0.5 < ref["r_at_ir"] < 1.0
    assert 0.27 < ref["gp2_rule_b"] < 0.407
    assert ref["analytic_years"] < 0.1


def _sim_panel() -> tuple[list[str], list[int], "cx.np.ndarray", "cx.np.ndarray", "cx.np.ndarray"]:
    rng = cx.np.random.default_rng(7)
    mk = [f"M{i:02d}" for i in range(30) for _ in range(12)]
    yr = [2000 + j + (2 if j >= 6 else 0) for _ in range(30) for j in range(12)]  # a 2-year gap
    zd = cx.zscore(rng.standard_normal(len(mk)).tolist())
    return mk, yr, zd, rng.uniform(0, 50, len(mk)), rng.normal(0.03, 0.02, len(mk))


def test_sim_dk_null_is_centred_and_planted_effect_is_found() -> None:
    mk, yr, zd, fuel, g = _sim_panel()
    for noise in ("central", "iid"):
        _, t0 = cx.sim_dk(mk, yr, zd, fuel, g, 0.0, 60, 1, noise)
        b1, t1 = cx.sim_dk(mk, yr, zd, fuel, g, 0.5, 60, 2, noise)
        assert abs(float(t0.mean())) < 0.6
        assert float(t1.mean()) > 4.0 and bool((b1 > 0).all())


def test_sim_dk_is_seeded() -> None:
    mk, yr, zd, fuel, g = _sim_panel()
    a = cx.sim_dk(mk, yr, zd, fuel, g, 0.3, 5, 11)
    b = cx.sim_dk(mk, yr, zd, fuel, g, 0.3, 5, 11)
    assert (a[1] == b[1]).all()
