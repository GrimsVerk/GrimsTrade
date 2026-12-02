"""Offline tests of wide-34's pure functions (research/lib/wide34.py, gate W59)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import hhcredit1 as h  # type: ignore[import-not-found]  # noqa: E402
import houseval1 as hv  # type: ignore[import-not-found]  # noqa: E402
import wide34 as w  # type: ignore[import-not-found]  # noqa: E402


def rel(name: str, mod: str, s: dict[str, dict[int, float]]) -> w.Rel:
    return w.Rel(name, hv.label_of(name), mod, s)


def test_growth_needs_both_quarters() -> None:
    s = {q: 2.0 * q for q in range(10, 20)}
    assert w.growth(s, 19) == pytest.approx(8.0)
    assert w.growth(s, 13) is None


def test_surprise_is_growth_minus_mean_of_five_earlier_annual_growths() -> None:
    s = {q: float(q) ** 2 / 10 for q in range(0, 40)}
    g = [w.growth(s, 39 - 4 * j) for j in range(6)]
    assert all(v is not None for v in g)
    exp = g[0] - sum(g[1:]) / 5
    assert w.surprise(s, 39) == pytest.approx(exp)
    assert w.surprise(s, 20) is None


def test_doses_use_known_release_then_fallback_with_extra_lag() -> None:
    series = {q: float(q) for q in range(h.qi(1975, 1), h.qi(2011, 3))}
    first = rel("hp1102", "2013-11-21", {c: dict(series) for c in w.MARKETS})
    later = {q: 3.0 * q for q in range(h.qi(1975, 1), h.qi(2013, 3))}
    rels = [first, rel("hp1302", "2013-11-21", {c: dict(later) for c in w.MARKETS})]
    d = h.qi(2005, 1)
    out = w.doses(rels, first, d0=d, d1=h.qi(2014, 1), extra={"BE": 4})
    assert out["US"][d] == pytest.approx(4.0)  # fallback: L = d - 3 on hp1102
    assert out["BE"][d] == pytest.approx(4.0)  # linear: same growth with L = d - 7
    assert h.qi(2012, 3) not in out["US"]  # hp1102 ran out, hp1302 not yet dated
    assert out["US"][h.qi(2013, 4)] == pytest.approx(12.0)  # hp1302 known from 2013Q4


def test_fallback_extra_lag_moves_the_quarter() -> None:
    series = {q: float(q) ** 2 for q in range(h.qi(1975, 1), h.qi(2011, 3))}
    first = rel("hp1102", "2013-11-21", {c: dict(series) for c in w.MARKETS})
    d = h.qi(2000, 1)
    out = w.doses([first], first, d0=d, d1=d, extra={"BE": 4})
    assert out["US"][d] == pytest.approx(w.growth(series, d - 3))
    assert out["BE"][d] == pytest.approx(w.growth(series, d - 7))


def test_real_wage_growth() -> None:
    wage = {"USA": {1900: 100.0, 1901: 110.0, 1903: 120.0}}
    cpi = {"USA": {1900: 50.0, 1901: 50.0, 1903: 60.0}}
    g = w.real_wage_growth(wage, cpi)
    assert g["USA"] == {1901: pytest.approx(100.0 * math.log(1.1))}
