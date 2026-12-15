"""short-rate-uk-long-1 step 1: the as-known short rate and the dose rule (offline, synthetic)."""

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
s: Any = importlib.import_module("shortrateuklong1")


def ym(y: int, m: int) -> int:
    return y * 12 + m - 1


def test_m9_columns_reads_year_and_month_rows_only() -> None:
    rows = [
        {0: "Description", 2: "text"},
        {0: "1800", 1: "Jan", 14: "4.5", 4: "4.5"},
        {0: "1800.0", 1: "Feb", 14: "n/a"},
        {1: "Mar", 14: "4.0"},
    ]
    out = s.m9_columns(rows, [14, 4])
    assert out[14] == {ym(1800, 1): 4.5}
    assert out[4] == {ym(1800, 1): 4.5}


def test_source_matching_fills_runs_between_one_source() -> None:
    # quarter-end source: observations in Mar and Jun; the spliced column fills Apr and May
    spl = {ym(1790, 3): 4.0, ym(1790, 4): 4.1, ym(1790, 5): 4.2, ym(1790, 6): 4.3, ym(1790, 7): 3.0}
    srcs = {4: {ym(1790, 3): 4.0, ym(1790, 6): 4.3}, 6: {ym(1790, 7): 3.0}}
    src = s.source_of(spl, srcs)
    assert [src[m] for m in sorted(src)] == [4, 4, 4, 4, 6]
    assert s.segments(src) == [(4, ym(1790, 3), ym(1790, 6)), (6, ym(1790, 7), ym(1790, 7))]


def test_as_known_uses_only_quarter_end_and_april_observations() -> None:
    months = range(ym(1790, 1), ym(1791, 12) + 1)
    spl = {m: float(m % 97) for m in months}  # interpolated-looking values that change monthly
    q_src = {m: s.QUARTER_END for m in months}
    r, seg = s.as_known(spl, q_src)
    assert ym(1790, 1) not in r and ym(1790, 2) not in r  # before the first quarter end
    assert r[ym(1790, 4)] == spl[ym(1790, 3)] and r[ym(1790, 5)] == spl[ym(1790, 3)]
    assert r[ym(1790, 6)] == spl[ym(1790, 6)]
    a_src = {m: s.APRIL_ONLY for m in months}
    r2, _ = s.as_known(spl, a_src)
    assert r2[ym(1791, 3)] == spl[ym(1790, 4)]  # the next April is never used early
    assert r2[ym(1791, 4)] == spl[ym(1791, 4)]
    assert set(seg.values()) == {0}


def test_relative_dose_drops_splice_windows_and_the_usury_ceiling() -> None:
    lo, hi = ym(1830, 1), ym(1836, 12)
    months = range(lo - 24, hi + 1)
    r = {m: (5.0 if m < ym(1831, 1) else 3.0) + 0.01 * (m % 5) for m in months}
    seg = {m: (0 if m < ym(1834, 1) else 1) for m in months}
    d = s.relative(r, seg, lo, hi)
    # usury: before 1833-08 a window holding a rate >= 4.95 leaves the gate
    assert d.usury_drop and max(d.usury_drop) < s.USURY_END
    assert all(max(r[x] for x in range(m - 11, m + 1)) >= s.USURY_CAP for m in d.usury_drop)
    # splice at 1834-01: the eleven months whose window straddles it leave the gate
    assert d.splice_drop == list(range(ym(1834, 1), ym(1834, 12)))
    m = ym(1835, 6)
    assert abs(d.d[m] - (r[m] - sum(r[x] for x in range(m - 11, m + 1)) / 12)) < 1e-12
    assert set(d.rows).isdisjoint(d.splice_drop + d.usury_drop)


def test_residualise_removes_constant_and_level() -> None:
    rng = np.random.default_rng(0)
    z = rng.standard_normal((200, 1))
    x = 2.0 + 3.0 * z + rng.standard_normal((200, 1))
    x[5, 0] = np.nan
    e = s.residualise(x, z)
    ok = np.isfinite(e[:, 0])
    assert np.isnan(e[5, 0]) and ok.sum() == 199
    assert abs(e[ok, 0].mean()) < 1e-10 and abs((e[ok, 0] * z[ok, 0]).sum()) < 1e-8


def test_guard_uses_the_lowest_reading_and_twice_the_best_earlier() -> None:
    def res(a: float, b: float) -> list[dict[str, Any]]:
        return [{"readings": [{"pooled_ir": 0.30, "t_power_crit": a, "s_power_crit": b}]}]

    o = {
        "power": {
            "main 1781-2005 (gate)": res(0.90, 0.85),
            "unseen part (1781-1875, 1914-1951)": res(0.6, 0.55),
        },
        "earlier": {"x": res(0.20, 0.18), "y": res(0.10, 0.30)},
    }
    g = s.guard_of(o)
    assert g["new"] == 0.85 and g["best_earlier"] == 0.18 and g["best_earlier_name"] == "x"
    assert g["passes"] and g["unseen"] == 0.55
    o["earlier"]["z"] = res(0.45, 0.50)
    assert not s.guard_of(o)["passes"]
