"""vol-reset-1 (research/lib/volreset1.py): reset-frequency masks and the session sigma52.

- Masks: daily = every step; weekly = Fridays (calendar) or the last session of each
  Monday-Sunday week; monthly = the 1st (calendar) or the first session of each month.
- The session sigma52 equals a brute-force recomputation from pooled-1's definition, and is
  nan until 52 complete weeks after the start exist.
- No look-ahead: changing returns after session j leaves sigma52 through j alone.
- The constant-k match gives the card's mean share T = 0.66 for every frequency.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def vr() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("volreset1", LIB / "volreset1.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["volreset1"] = mod
    spec.loader.exec_module(mod)
    return mod


def sessions(n: int, first: date = date(2001, 1, 3)) -> np.ndarray:
    """Weekday sessions with a few holidays."""
    out: list[int] = []
    d = first
    while len(out) < n:
        if d.weekday() < 5 and d.toordinal() % 37 != 0:
            out.append(d.toordinal())
        d += timedelta(days=1)
    return np.array(out)


def brute_sigma(d: np.ndarray, x: np.ndarray, j: int, start: int) -> float:
    dj = date.fromordinal(int(d[j]))
    last_sun = dj - timedelta(days=(dj.weekday() + 1) % 7)
    mon0 = last_sun - timedelta(days=52 * 7 - 1)
    if mon0.toordinal() < int(d[start]):
        return math.nan
    wk = np.zeros(52)
    for o, v in zip(d[start:], x[start:], strict=True):
        if mon0.toordinal() <= o <= last_sun.toordinal():
            wk[(o - mon0.toordinal()) // 7] += v
    return float(wk.std(ddof=1) * math.sqrt(52))


def test_day_masks(vr: ModuleType) -> None:
    days = [date(2020, 1, 1) + timedelta(days=i) for i in range(70)]
    m = vr.day_masks(days)
    assert m["d"].all()
    assert [d for d, f in zip(days, m["w"], strict=True) if f][0] == date(2020, 1, 3)
    assert [d for d, f in zip(days, m["m"], strict=True) if f] == [
        date(2020, 1, 1), date(2020, 2, 1), date(2020, 3, 1)
    ]  # fmt: skip


def test_session_masks(vr: ModuleType) -> None:
    d = sessions(300)
    m = vr.session_masks(d)
    dd = [date.fromordinal(int(o)) for o in d]
    for i in range(len(d) - 1):
        same_week = dd[i].isocalendar()[:2] == dd[i + 1].isocalendar()[:2]
        assert m["w"][i] == (not same_week)
        assert m["m"][i + 1] == (dd[i].month != dd[i + 1].month)
    assert m["w"][-1] and not m["m"][0]


def test_session_sigma_matches_brute_force(vr: ModuleType) -> None:
    rng = np.random.default_rng(1)
    d = sessions(600)
    x = rng.normal(0, 0.01, len(d))
    start = 5
    sig = vr.session_sigma52(d, x, start)
    for j in range(0, len(d), 7):
        b = brute_sigma(d, x, j, start)
        if math.isnan(b):
            assert math.isnan(sig[j])
        else:
            assert sig[j] == pytest.approx(b, rel=1e-9)
    assert np.isfinite(sig).sum() > 200


def test_no_look_ahead(vr: ModuleType) -> None:
    rng = np.random.default_rng(2)
    d = sessions(500)
    x = rng.normal(0, 0.01, len(d))
    j = 400
    y = x.copy()
    y[j + 1 :] *= 5
    a, b = vr.session_sigma52(d, x, 0), vr.session_sigma52(d, y, 0)
    np.testing.assert_array_equal(a[: j + 1], b[: j + 1])


def test_matched_share(vr: ModuleType) -> None:
    rng = np.random.default_rng(3)
    d = sessions(900)
    x = rng.normal(0.0003, 0.01, len(d)) * (1 + (np.arange(len(d)) // 100 % 3))
    g = np.ones(len(d))
    s0, books, ks = vr.market_books(d, x, g, 0)
    for n in ("ov-d", "ov-w", "ov-m"):
        assert books[n].share[s0:].mean() == pytest.approx(vr.T, abs=1e-3)
    assert books["ov-d"].traded.sum() >= books["ov-m"].traded.sum() * 0.5
    assert set(ks) >= {"ov-d-c15", "ov-m-b0"}
