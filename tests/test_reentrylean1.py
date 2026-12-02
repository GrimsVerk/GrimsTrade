"""reentry-lean-1 (research/lib/reentrylean1.py; card research/cards/reentry-lean-1.md).

- A re-entry needs the card's flat spell (4 flat weeks on daily steps, 1 flat month on monthly
  steps); the phase covers 182 days from the re-entry week's Monday, or 6 months.
- Drawdown is measured from the running maximum at each step's start.
- The per-month aggregates reproduce the direct phase / other Sharpe gap.
- Bootstrap draws resample exactly T months.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def rl() -> Any:
    pytest.importorskip("numpy")
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("reentrylean1", LIB / "reentrylean1.py")
    assert spec and spec.loader
    mod: ModuleType = importlib.util.module_from_spec(spec)
    sys.modules["reentrylean1"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_monthly_window(rl: Any) -> None:
    np = pytest.importorskip("numpy")
    held = np.array([1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1], dtype=bool)
    m, n = rl.monthly_window(held)
    assert n == 2
    assert m.tolist() == [False] * 3 + [True] * 6 + [False] * 3 + [True]
    # no flat month before: the first invested month is not a re-entry
    m2, n2 = rl.monthly_window(np.ones(5, dtype=bool))
    assert n2 == 0 and not m2.any()


def test_daily_window(rl: Any) -> None:
    np = pytest.importorskip("numpy")
    mon = date(2001, 1, 1).toordinal()  # a Monday
    assert (mon - 1) % 7 == 0
    o = np.array([mon + 7 * w + d for w in range(60) for d in range(5)], dtype=np.int64)
    week = (o - mon) // 7
    held = (week < 2) | (week >= 6)  # weeks 2-5 flat (4 weeks): week 6 is a re-entry
    m, n = rl.daily_window(o, held)
    assert n == 1
    first = mon + 6 * 7
    assert m.tolist() == ((o >= first) & (o < first + 182)).tolist()
    held3 = (week < 2) | (week >= 5)  # only 3 flat weeks
    _, n3 = rl.daily_window(o, held3)
    assert n3 == 0


def test_drawdown(rl: Any) -> None:
    np = pytest.importorskip("numpy")
    dd = rl.drawdown(np.array([1.0, 2.0, 1.0, 1.5, 3.0]))
    assert dd.tolist() == [0.0, 0.0, -0.5, -0.25, 0.0]


def test_aggregate_matches_direct(rl: Any) -> None:
    np = pytest.importorskip("numpy")
    rng = np.random.default_rng(1)
    months = [date(1900 + i // 12, i % 12 + 1, 1) for i in range(240)]
    o = np.array([m.toordinal() for m in months], dtype=np.int64)
    x = rng.normal(0.005, 0.04, 240)
    held = rng.random(240) > 0.3
    win, n = rl.monthly_window(held)
    s = rl.Series("t", "P4", 12.0, o, x * held, held, win, np.zeros(240), x, n)
    m0 = int(rl.month_of(o[:1])[0])
    A = rl.aggregate(s, m0, 240)
    st = rl.stats(A.sum(axis=0), 12.0)
    ph, ot = held & win, held & ~win
    sr = [float(v.mean() / v.std(ddof=1) * math.sqrt(12)) for v in (x[ph], x[ot])]
    assert st["a"] == pytest.approx(sr[0] - sr[1])
    # one depth bin (all drawdowns 0): g_dep equals g_raw
    assert st["g_dep"] == pytest.approx(st["g_raw"])


def test_draws_counts(rl: Any) -> None:
    C = rl.draws_counts(30, 5, 12, 0)
    assert C.shape == (5, 30)
    assert (C.sum(axis=1) == 30).all()


@pytest.fixture(scope="module")
def rb(rl: Any) -> Any:
    spec = importlib.util.spec_from_file_location("reentrylean1_b", LIB / "reentrylean1_b.py")
    assert spec and spec.loader
    mod: ModuleType = importlib.util.module_from_spec(spec)
    sys.modules["reentrylean1_b"] = mod
    spec.loader.exec_module(mod)
    return mod


def _sleeve(rb: Any, n: int = 60) -> Any:
    np = pytest.importorskip("numpy")
    o = np.array([date(1900 + i // 12, i % 12 + 1, 1).toordinal() for i in range(n)])
    sig = np.where(np.arange(n) >= 3, 0.10 + 0.05 * (np.arange(n) % 3), np.nan)
    reset = np.ones(n, dtype=bool)
    reset[0] = False
    win = np.zeros(n, dtype=bool)
    win[30:36] = True
    x = np.full(n, 0.01)
    return rb.Sleeve("t", "P4", "m", o, x, np.ones(n), reset, sig, win, 0.0, 1)


def test_rule_x_uses_only_earlier_sigmas_after_a_year(rb: Any) -> None:
    np = pytest.importorskip("numpy")
    s = _sleeve(rb)
    k = rb.k_rule_x(s.o, s.reset, s.sigma, 0.66)
    first = 3  # first finite sigma
    assert np.isnan(k[: first + 12]).all()  # a year of warm-up (365 days after month 3)
    i = first + 13
    assert k[i] == pytest.approx(rb.rl_solve(list(s.sigma[first:i]), 0.66))


def test_lean_book_full_share_in_phase_only(rb: Any) -> None:
    s = _sleeve(rb)
    k = rb.k_rule_x(s.o, s.reset, s.sigma, 0.66)
    _, sh_t = rb.book(s, k, False)
    _, sh_l = rb.book(s, k, True)
    assert (sh_l[30:36] == 1.0).all()
    assert sh_l[:30].tolist() == sh_t[:30].tolist()
    assert sh_l[36:].tolist() == sh_t[36:].tolist()
