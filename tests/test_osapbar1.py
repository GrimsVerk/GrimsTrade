"""osap-bar-1: cost classes, windows, Sharpe-difference z, bootstrap check, fixed combinations."""

from __future__ import annotations

import importlib.util
import math
import sys
from datetime import date
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

PATH = Path(__file__).resolve().parents[1] / "research" / "lib" / "osapbar1.py"


@pytest.fixture(scope="module")
def ob() -> ModuleType:
    spec = importlib.util.spec_from_file_location("osapbar1_under_test", PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_cost_class(ob: ModuleType) -> None:
    assert ob.cost_class(12.0, "Accounting") == "low"
    assert ob.cost_class(36.0, "Price") == "low"
    assert ob.cost_class(1.0, "Price") == "high"
    assert ob.cost_class(None, "Trading") == "high"
    assert ob.cost_class(float("nan"), "Options") == "high"
    assert ob.cost_class(1.0, "Accounting") == "mid"
    assert ob.cost_class(3.0, "Price") == "mid"
    assert ob.cost_class(None, None) == "mid"


def test_post_pub_start_is_the_next_january(ob: ModuleType) -> None:
    assert ob.post_pub_start(1993) == date(1994, 1, 1)


def test_aligned_drops_missing_and_out_of_window(ob: ModuleType) -> None:
    r = {date(2000, m, 1): float(m) for m in range(1, 13)}
    r[date(2000, 5, 1)] = float("nan")
    t = {date(2000, m, 1): 0.0 for m in range(3, 13)}
    a, b = ob.aligned(r, t, date(2000, 4, 1), date(2000, 10, 1))
    assert list(a) == [4.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    assert len(b) == 6


def test_jk_memmel_matches_formula_and_signs(ob: ModuleType) -> None:
    rng = np.random.default_rng(1)
    t = rng.normal(0.004, 0.04, 600)
    r = rng.normal(0.010, 0.03, 600)
    out = ob.jk_memmel(r, t)
    s1, s2 = r.mean() / r.std(ddof=1), t.mean() / t.std(ddof=1)
    rho = np.corrcoef(r, t)[0, 1]
    var = (2 - 2 * rho + 0.5 * (s1**2 + s2**2 - 2 * s1 * s2 * rho**2)) / 600
    assert out["d"] == pytest.approx((s1 - s2) * math.sqrt(12))
    assert out["se_jk"] == pytest.approx(math.sqrt(var * 12))
    assert out["z_jk"] > 0
    assert ob.jk_memmel(t, r)["z_jk"] == pytest.approx(-out["z_jk"])


def test_jk_se_under_null_is_about_right(ob: ModuleType) -> None:
    # Two independent series with the same Sharpe: the z's spread is close to 1.
    rng = np.random.default_rng(7)
    zs = [ob.jk_memmel(rng.normal(0.005, 0.04, 360), rng.normal(0.005, 0.04, 360))["z_jk"]
          for _ in range(400)]  # fmt: skip
    assert 0.85 < float(np.std(zs)) < 1.15


def test_diff_score_uses_the_larger_se_only_when_z_is_large(ob: ModuleType) -> None:
    rng = np.random.default_rng(3)
    t = rng.normal(0.0, 0.04, 400)
    weak = ob.diff_score(rng.normal(0.001, 0.04, 400), t, draws=200)
    assert math.isnan(weak["se_boot"]) and weak["z"] == weak["z_jk"]
    strong = ob.diff_score(rng.normal(0.03, 0.03, 400), t, draws=200)
    assert not math.isnan(strong["se_boot"])
    assert strong["z"] == pytest.approx(strong["d"] / max(strong["se_jk"], strong["se_boot"]))


def test_combine_entry_minimum_and_groups(ob: ModuleType) -> None:
    ms = [date(2000, m, 1) for m in range(1, 7)]
    series = {"a": {m: 1.0 for m in ms}, "b": {m: 3.0 for m in ms}, "c": {m: 5.0 for m in ms}}
    starts = {"a": ms[0], "b": ms[2], "c": ms[4]}
    ret, act = ob.combine(series, starts, ms[-1], min_active=2)
    assert sorted(ret) == ms[2:]  # starts when two are active
    assert ret[ms[2]] == 2.0 and ret[ms[4]] == 3.0 and act[ms[4]] == 3
    grp = {"a": "x", "b": "x", "c": "y"}
    ret2, _ = ob.combine(series, starts, ms[-1], group=grp, min_active=1)
    assert ret2[ms[0]] == 1.0
    assert ret2[ms[4]] == pytest.approx((2.0 + 5.0) / 2)  # mean of group means
    # no signal enters before its start, and months after `last` are ignored
    ret3, _ = ob.combine(series, starts, ms[3], min_active=1)
    assert max(ret3) == ms[3] and ret3[ms[1]] == 1.0


def test_counts_and_bar(ob: ModuleType) -> None:
    assert ob.count_at([0.0, 2.0, 3.5, 5.0]) == [3, 2, 1]
    assert ob.bar_z(539) == pytest.approx(4.72, abs=0.005)  # BAR.md at N_eff 539
    assert ob.bar_z(11) == pytest.approx(3.27, abs=0.005)
    assert ob.n_eff(1000, 0.5) == pytest.approx(500.5)
