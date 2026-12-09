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
