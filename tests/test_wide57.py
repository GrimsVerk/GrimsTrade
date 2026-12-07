"""Offline tests of wide-57's dose helpers (no cache, no network)."""

import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide53 as w  # type: ignore[import-not-found]  # noqa: E402
import wide57  # type: ignore[import-not-found]  # noqa: E402


def test_hill_recovers_pareto_exponent() -> None:
    rng = np.random.default_rng(0)
    x = rng.pareto(2.0, 200_000) + 1.0  # tail exponent 2 -> Hill index 0.5
    assert abs(wide57.hill(x, 5000) - 0.5) < 0.03


def test_hill_ignores_non_positive_and_needs_k_plus_one() -> None:
    assert math.isnan(wide57.hill([1.0, -2.0, 0.0], 2))
    assert wide57.hill([4.0, 2.0, 1.0, -5.0], 2) == (math.log(4) + math.log(2)) / 2


def test_daily_stat_uses_only_past_bars() -> None:
    days = [date(2020, 1, 1) + timedelta(days=i) for i in range(40)]
    c = list(np.exp(np.cumsum(np.linspace(-0.01, 0.02, 40))))
    full = wide57.daily_stat(w.Px(days, c), lambda r: float(r[-1]), win=5)
    cut = wide57.daily_stat(w.Px(days[:30], c[:30]), lambda r: float(r[-1]), win=5)
    assert all(full[d] == cut[d] for d in cut)
    assert abs(full[days[10]] - math.log(c[10] / c[9])) < 1e-12


def test_weekly_keeps_last_bar_of_week() -> None:
    fri, thu = date(2024, 1, 5), date(2024, 1, 4)
    d, when = wide57.weekly({thu: 1.0, fri: 2.0})
    assert d == {w.wk(fri): 2.0} and when == {w.wk(fri): fri}
