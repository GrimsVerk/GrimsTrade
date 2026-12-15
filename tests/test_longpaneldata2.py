"""Offline tests of the longpanel-data-2 helpers (toy inputs only; no cache, no market data)."""

from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import longpaneldata2 as lp  # type: ignore[import-not-found]  # noqa: E402


def _zip(names: list[str]) -> zipfile.ZipFile:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n in names:
            z.writestr(n, b"x")
    buf.seek(0)
    return zipfile.ZipFile(buf)


def test_safe_members_accepts_flat_names() -> None:
    got = [i.filename for i in lp.safe_members(_zip(["a.tab", "_Readme.docx"]))]
    assert got == ["a.tab", "_Readme.docx"]


@pytest.mark.parametrize("bad", ["../evil.py", "/abs.txt", "sub/dir.txt"])
def test_safe_members_refuses_paths(bad: str) -> None:
    with pytest.raises(ValueError):
        lp.safe_members(_zip(["ok.txt", bad]))


def test_pooled_scale_needs_about_155_years() -> None:
    assert pytest.approx(3.209, abs=1e-3) == lp.Z
    assert lp.years_for(0.70) == pytest.approx(155, abs=2)
    assert lp.analytic_power(0.30, lp.years_for(0.70)) == pytest.approx(0.70, abs=1e-9)
    assert lp.analytic_power(0.30, 100, z=3.4) < lp.analytic_power(0.30, 100)


def test_windows_outside_p1() -> None:
    w = (0, 0)
    assert lp.in_window(1850, w) and lp.in_window(1950, w)
    assert not lp.in_window(1900, w) and not lp.in_window(1995, w)
    assert lp.in_window(1870, (1870, 1926)) and not lp.in_window(1927, (1870, 1926))


def test_series_cover_treats_zero_as_missing() -> None:
    years = [2000, 2001, 2002, 2003]
    cols: dict[str, list[float | None]] = {"a": [0.0, 1.0, None, 2.0], "b": [1.0, 1.0, 1.0, 1.0]}
    res = lp.series_cover(years, cols)
    assert res["series"]["a"] == {"first": 2001, "last": 2003, "n": 2, "gaps": 1}
    assert res["years_with_k_series"][1] == [4, 2000, 2003]
    assert res["years_with_k_series"][5] == [0, None, None]
    assert lp.repeat_counts(years, cols) == {"a": 0, "b": 3}


def test_synthetic_dose_follows_the_mask() -> None:
    mask = np.ones((40, 3), dtype=bool)
    mask[:10, 0] = False
    x = lp.synthetic_dose(mask, rho=0.5, cg=0.3, seed=1)
    assert np.isnan(x[:10, 0]).all()
    assert np.isfinite(x[mask]).all()
    assert np.array_equal(x, lp.synthetic_dose(mask, rho=0.5, cg=0.3, seed=1), equal_nan=True)


def test_implied_sharpe_equal_weight_per_period() -> None:
    # two periods, two markets, one draw: P_t = sum x y / sum |x|
    zz = np.array([[[1.0], [-1.0]], [[2.0], [0.0]]])
    y = np.array([[[1.0], [-1.0]], [[0.5], [3.0]]])
    p = np.array([1.0, 0.5])
    want = p.mean() / p.std(ddof=1) * np.sqrt(12)
    assert lp.implied_sharpe(zz, y, 12)[0] == pytest.approx(want)


def test_power_at_and_lower() -> None:
    assert lp.power_at([0.0, 0.5, 1.0], [0.0, 0.2, 0.4], 0.30) == pytest.approx(0.75)
    assert np.isnan(lp.power_at([0.0, 0.5], [0.0, 0.2], 0.30))
    assert lp.lower(0.7, 0.6) == 0.6 and lp.lower(float("nan"), 0.6) == 0.6


def test_both_scales_agree_on_an_even_panel() -> None:
    mask = np.ones((60, 8), dtype=bool)
    dose = lp.synthetic_dose(mask, rho=0.0, cg=0.3, seed=3)
    r = lp.both_scales(dose, 1, 2, 3.3, draws=200, batch=100, grid=(0.0, 0.2, 0.4, 0.6))
    assert r["crit"] == pytest.approx(3.3)
    assert r["ir_mean_t"][0] == 0.0 and r["ir_direct"][0] == 0.0
    # balanced panel, iid noise: the two pooled readings are close
    assert r["ir_direct"][-1] == pytest.approx(r["ir_mean_t"][-1], rel=0.25)
    assert r["0.3"]["lower"] <= r["0.3"]["mean_t"]
