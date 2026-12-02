"""ownvol-invested-1 (research/lib/ownvolinv1.py): own-vol's sigma from invested weeks.

- On a sleeve that is never flat, inv52 and inv-cal equal sigma52 exactly.
- Flat weeks (zeros) lower sigma52 but leave inv52 at the std of the 52 invested weeks.
- No look-ahead: changing returns or positions after step j leaves every sigma through j alone.
- A week with one held return day is invested; a week with only an exit cost is not.
- inv-cal uses the trailing calendar window when it holds >= 13 invested weeks, else the last
  13 invested weeks.
- sigma52 reproduces vol-reset-1's session sigma52; the calendar-grid and session forms agree.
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


def load(name: str, file: str) -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location(name, LIB / file)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def ov() -> ModuleType:
    return load("ownvolinv1", "ownvolinv1.py")


@pytest.fixture(scope="module")
def vr() -> ModuleType:
    return load("volreset1", "volreset1.py")


MON = date(2001, 1, 1)  # a Monday


def grid(weeks: int) -> np.ndarray:
    return np.array([(MON + timedelta(days=i)).toordinal() for i in range(weeks * 7)])


def week_sums(o: np.ndarray, x: np.ndarray) -> np.ndarray:
    w = (o - o[0]) // 7
    out = np.zeros(int(w[-1]) + 1)
    np.add.at(out, w, x)
    return out


def sd52(v: np.ndarray) -> float:
    return float(np.std(v, ddof=1) * math.sqrt(52))


def test_never_flat_equal(ov: ModuleType) -> None:
    o = grid(160)
    rng = np.random.default_rng(1)
    x = rng.normal(0, 0.01, len(o))
    held = np.ones(len(o))
    sg = ov.week_sigmas(o, x, held, 0)
    fin = np.isfinite(sg.s52)
    assert fin.sum() > 300
    assert np.allclose(sg.inv[fin], sg.s52[fin], rtol=0, atol=1e-12)
    assert np.allclose(sg.cal[fin], sg.s52[fin], rtol=0, atol=1e-12)
    j = len(o) - 1  # a Sunday: the last 52 weeks are the last 52 week sums
    assert sg.s52[j] == pytest.approx(sd52(week_sums(o, x)[-52:]), abs=1e-12)


def test_flat_weeks_dropped(ov: ModuleType) -> None:
    o = grid(200)
    rng = np.random.default_rng(2)
    x = rng.normal(0, 0.01, len(o))
    held = np.ones(len(o))
    wk = (o - o[0]) // 7
    flat = (wk >= 140) & (wk < 170)
    x[flat] = 0.0
    held[flat] = 0.0
    sg = ov.week_sigmas(o, x, held, 0)
    j = len(o) - 1
    ws = week_sums(o, x)
    inv_w = [w for w in range(200) if not (140 <= w < 170)]
    want = sd52(ws[inv_w[-52:]])
    assert sg.inv[j] == pytest.approx(want, abs=1e-12)
    assert sg.s52[j] < sg.inv[j]
    # inv-cal: 30 invested weeks (170..199) in the last 52 (>= 13), so it uses only those
    assert sg.cal[j] == pytest.approx(sd52(ws[170:200]), abs=1e-12)


def test_cal_falls_back_to_last_13(ov: ModuleType) -> None:
    o = grid(200)
    rng = np.random.default_rng(3)
    x = rng.normal(0, 0.01, len(o))
    held = np.ones(len(o))
    wk = (o - o[0]) // 7
    flat = (wk >= 150) & (wk < 195)  # 5 invested weeks in the last 52
    x[flat] = 0.0
    held[flat] = 0.0
    sg = ov.week_sigmas(o, x, held, 0)
    ws = week_sums(o, x)
    inv_w = [w for w in range(200) if not (150 <= w < 195)]
    assert sg.cal[-1] == pytest.approx(sd52(ws[inv_w[-13:]]), abs=1e-12)


def test_no_lookahead(ov: ModuleType) -> None:
    o = grid(180)
    rng = np.random.default_rng(4)
    x = rng.normal(0, 0.01, len(o))
    held = (rng.random(len(o) // 7) > 0.3).repeat(7).astype(float)
    x = x * held
    a = ov.week_sigmas(o, x, held, 0)
    j = 900
    x2, h2 = x.copy(), held.copy()
    x2[j + 1 :] = rng.normal(0, 0.05, len(o) - j - 1)
    h2[j + 1 :] = 1.0 - h2[j + 1 :]
    b = ov.week_sigmas(o, x2, h2, 0)
    for f in ("s52", "inv", "cal"):
        u, v = getattr(a, f)[: j + 1], getattr(b, f)[: j + 1]
        assert np.allclose(u, v, equal_nan=True, rtol=0, atol=0)


def test_invested_flag(ov: ModuleType) -> None:
    o = grid(10)
    x = np.zeros(len(o))
    held = np.zeros(len(o))
    held[7 * 3 + 4] = 1.0  # one held day in week 3
    x[7 * 5] = -0.0002  # exit cost in week 5, nothing held
    sg = ov.week_sigmas(o, x, held, 0)
    assert sg.invested[3]
    assert not sg.invested[5]
    assert sg.invested.sum() == 1


def sessions(n: int, first: date = date(2001, 1, 3)) -> np.ndarray:
    out: list[int] = []
    d = first
    while len(out) < n:
        if d.weekday() < 5 and d.toordinal() % 37 != 0:
            out.append(d.toordinal())
        d += timedelta(days=1)
    return np.array(out)


def test_sessions_match_volreset_and_grid(ov: ModuleType, vr: ModuleType) -> None:
    d = sessions(1200)
    rng = np.random.default_rng(5)
    held = (rng.random(len(d)) > 0.02).astype(float)
    held = np.repeat(held[::25], 25)[: len(d)]
    x = rng.normal(0, 0.01, len(d)) * held
    start = 10
    sg = ov.week_sigmas(d, x, held, start)
    ref = vr.session_sigma52(d, x, start)
    assert np.allclose(sg.s52, ref, equal_nan=True, rtol=0, atol=1e-12)
    # the same data on a calendar grid (non-session days: return 0, position carried)
    o = np.arange(int(d[0]), int(d[-1]) + 1)
    pos = np.searchsorted(d, o, side="right") - 1
    xg = np.where(np.isin(o, d), x[pos], 0.0)
    hg = np.where(np.isin(o, d), held[pos], 0.0)
    sgg = ov.week_sigmas(o, xg, hg, int(np.searchsorted(o, d[start])))
    at = np.searchsorted(o, d)
    for f in ("s52", "inv", "cal"):
        assert np.allclose(getattr(sg, f), getattr(sgg, f)[at], equal_nan=True, rtol=0, atol=1e-12)


def test_reentries(ov: ModuleType) -> None:
    o = grid(30)
    held = np.ones(len(o))
    wk = (o - o[0]) // 7
    held[(wk >= 5) & (wk < 9)] = 0.0  # 4 flat weeks: re-entry at week 9
    held[(wk >= 15) & (wk < 18)] = 0.0  # 3 flat weeks: not a re-entry
    sg = ov.week_sigmas(o, np.zeros(len(o)), held, 0)
    assert ov.reentries(sg) == [9]
