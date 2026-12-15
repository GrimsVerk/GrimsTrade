"""cabinet-uk-long-1 step 1: event rule, position and stale cell (offline, synthetic)."""

import datetime as dt
import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
c: Any = importlib.import_module("cabinetuklong1")
D = dt.date


def test_window_rule_polling_meeting_and_death() -> None:
    e = (1841, D(1841, 6, 29), None)
    assert c.window_status(D(1841, 6, 1), False, *e) == "out"  # before the first polling day
    assert c.window_status(D(1841, 8, 30), False, *e) == "in"  # within 90 days of polling
    assert c.window_status(D(1841, 8, 30), True, *e) == "out"  # outgoing head died
    assert c.window_status(D(1843, 1, 1), False, *e) == "out"  # two years on
    e2 = (1830, D(1830, 7, 29), D(1830, 10, 26))
    assert c.window_status(D(1830, 11, 22), False, *e2) == "in"  # 27 days after first meeting
    assert c.window_status(D(1831, 1, 25), False, *e2) == "out"  # 91 days after
    assert c.window_status(D(1831, 1, 24), False, *e2) == "in"  # exactly 90
    assert c.window_status(D(1830, 12, 1), False, 1830, D(1830, 7, 29), None) == "unknown"


def test_classify_raises_when_a_needed_date_is_missing() -> None:
    with pytest.raises(ValueError):
        c.classify(D(1755, 3, 1), False, [(1754, None, None)])
    assert c.classify(D(1755, 3, 1), True, [(1754, None, None)]) == "event"
    assert c.classify(D(1757, 3, 1), False, [(1754, None, None)]) == "event"


def test_transcribed_list_classifies_without_missing_dates() -> None:
    dm, table = c.event_months()
    cls = {r["date"]: r["class"] for r in table}
    assert cls["1742-02-16"] == "election" and cls["1807-03-31"] == "event"
    assert cls["1865-10-29"] == "event" and cls["1866-06-28"] == "event"
    assert cls["1835-04-18"] == "election" and cls["1895-06-25"] == "event"
    assert all(v == 1 for v in dm.values())  # no month holds two events


def test_position_counts_event_months_two_to_seven_back() -> None:
    dm = {c.ym(1800, 1): 1, c.ym(1800, 3): 1}
    assert c.position(dm, c.ym(1800, 2)) == 0.0  # t-2 is 1799-12
    assert c.position(dm, c.ym(1800, 3)) == 1.0
    assert c.position(dm, c.ym(1800, 5)) == 2.0
    assert c.position(dm, c.ym(1800, 8)) == 2.0  # t-7 = 1800-01
    assert c.position(dm, c.ym(1800, 9)) == 1.0
    assert math.isnan(c.position(dm, c.ym(1716, 3)))  # dose undefined before 1716-01
    assert math.isnan(c.position(dm, c.ym(1960, 1), shift=200))  # in the 1921-1949 gap


def test_grid_rows_are_the_untouched_leg() -> None:
    dm, _ = c.event_months()
    g = c.grid(dm, c.LEG)
    ok = np.isfinite(g[:, 0])
    assert ok.sum() == 2400 + 192
    lo = c.GRID[0]
    assert not ok[c.ym(1940, 6) - lo] and ok[c.ym(1960, 1) - lo] and ok[c.ym(1721, 1) - lo]


def test_stale_cell_switches_noise_on_flagged_rows_only() -> None:
    rows = np.zeros(400, dtype=bool)
    rows[:200] = True
    c.set_stale(rows)
    try:
        rng = np.random.default_rng(3)
        e = c.pc.synth_noise(rng, 400, 1, 300, c.pc.Cell("h", 0.4, 0.0))
    finally:
        c.set_stale(None)
    assert c.pc.synth_noise is c._ORIG_SYNTH

    def acf1(x: np.ndarray) -> float:
        return float(np.mean([np.corrcoef(x[:-1, j], x[1:, j])[0, 1] for j in range(x.shape[1])]))

    assert abs(acf1(e[:200, 0, :]) - c.STALE_PHI) < 0.05
    assert abs(acf1(e[200:, 0, :])) < 0.05


def test_guard_needs_both_floors() -> None:
    def res(v: float) -> dict[str, Any]:
        return {
            "power": {
                "guard": [
                    {"readings": [{"pooled_ir": 0.30, "t_power_crit": v, "s_power_crit": v + 0.1}]}
                ]
            }
        }

    assert c.guard_of(res(0.71))["go"] and not c.guard_of(res(0.69))["go"]
