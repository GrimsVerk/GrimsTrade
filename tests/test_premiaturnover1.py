"""bsv-turnover-1 pure functions on synthetic numbers (offline; no cached data)."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
m: Any = importlib.import_module("premiaturnover1")


def test_turnover_of_one_flip_a_year() -> None:
    # one instrument, +1 for 6 months, -1 for 6 months, repeated: 2 flips of size 2 a year
    w = np.array([[1.0 if (t // 6) % 2 == 0 else -1.0] for t in range(120)])
    live = np.ones(120, dtype=bool)
    months = np.arange(2000 * 12, 2000 * 12 + 120)
    res = m.turnover(w, live, months, warmup=0)
    # flips at t = 6, 12, ...: 19 flips of |dw| 2 over 119 months, gross 1 each month
    assert res["T"] == pytest.approx(12 * 19 * 2 / 119)
    assert math.isnan(res["T_pre1981"])


def test_turnover_constant_book_is_zero_and_scale_free() -> None:
    w = np.full((60, 3), 0.5)
    live = np.ones(60, dtype=bool)
    months = np.arange(60)
    assert m.turnover(w, live, months, warmup=0)["T"] == 0.0
    w2 = np.random.default_rng(1).normal(size=(60, 3))
    a = m.turnover(w2, live, months, warmup=0)["T"]
    assert m.turnover(3 * w2, live, months, warmup=0)["T"] == pytest.approx(a)


def test_past_return_skips_last_month() -> None:
    r = np.zeros((14, 1))
    r[12, 0] = 0.5  # month t-1 for t = 13
    r[13, 0] = -0.9  # month t, skipped by 12-1
    out = m.past_return(r)
    assert out[13, 0] == pytest.approx(0.5)
    assert np.isnan(out[9, 0])
    assert m.past_return(r, skip=0, length=12)[13, 0] == pytest.approx(1.5 * 0.1 - 1)


def test_seasonal_uses_same_calendar_month() -> None:
    r = np.zeros((25 * 12, 2))
    r[np.arange(5, 25 * 12, 12), 0] = 0.1  # every June-like month (index 5 mod 12)
    out = m.seasonal_signal(r)
    t = 24 * 12 + 4  # t + 1 is index 5 mod 12
    assert out[t, 0] == pytest.approx(0.1)
    assert out[t, 1] == 0.0
    assert out[t + 1, 0] == 0.0


def test_positions_rank_and_sign() -> None:
    sig = np.array([[1.0, 2.0, 3.0], [-1.0, 0.5, np.nan]])
    vol = np.full((2, 3), 0.10)
    p = m.positions(sig, vol, "rank")
    assert p[0].sum() == pytest.approx(0.0)
    assert p[0, 2] > 0 > p[0, 0]
    s = m.positions(sig, vol, "sign")
    assert list(np.sign(s[1])) == [-1.0, 1.0, 0.0]
    bab = m.positions(np.array([[0.5, 1.0, 1.5]]), np.array([[0.5, 1.0, 1.5]]), "bab")
    assert bab[0, 0] > 0 > bab[0, 2]


def test_vol_floor_applies() -> None:
    sig = np.array([[1.0, 1.0]])
    vol = np.array([[0.001, 0.2]])
    p = m.positions(sig, vol, "sign")
    assert p[0, 0] == pytest.approx(1 / max(np.quantile([0.001, 0.2], 0.1), m.VOL_FLOOR))


def test_reversal_signs() -> None:
    lv = np.vstack([np.full((60, 1), 100.0), np.full((10, 1), 200.0)])
    out = m.reversal(lv, log=True)
    assert out[66, 0] == pytest.approx(-math.log(2.0))
    y = m.reversal(lv, log=False)
    assert y[66, 0] == pytest.approx(100.0)


def test_drag_rule_matches_bsvbar1_at_the_prior() -> None:
    b = m.b
    for f in b.FACTORS:
        for c in b.CLASSES:
            for mon in (1900 * 12, 2000 * 12):
                assert m.drag_sr(b.TURNOVER[f], c, mon) == pytest.approx(b.drag_sr(f, c, mon))


def test_t_table_falls_back_to_prior() -> None:
    tt = m.t_table({("Trend", "EQ"): 2.5, ("Value", "EQ"): math.nan}, prior_mult=2.0)
    assert tt[("Trend", "EQ")] == 2.5
    assert tt[("Value", "EQ")] == 2.0
    assert tt[("Carry", "FX")] == 4.0


def test_month_end_returns() -> None:
    d = {date(2000, 1, 3): 1.0, date(2000, 1, 31): 2.0, date(2000, 2, 28): 3.0}
    lv, r = m.month_end_returns(d)
    assert lv[2000 * 12] == 2.0
    assert r[2000 * 12 + 1] == pytest.approx(0.5)


def test_tries_rows_eleven_cells() -> None:
    c = {
        "d": 0.3, "se": 0.1, "z": 3.0, "d_new": 0.2, "d_repl": 0.4, "first": 1880 * 12 + 2,
        "last": 2016 * 12 + 11, "sr_cand": 1.4, "maxdd_cand": 0.06,
    }  # fmt: skip
    res = {
        "main": {"a": c, "a-no-seasonal": c},
        "breakeven_c_multiplier": {"pick": 0.3, "mech": 0.9},
    }
    rows = m.tries_rows(res, "2026-12-08 06:00")
    assert len(rows) == 3
    assert all(r.count("|") == 12 for r in rows)
    assert "POST HOC" in rows[1] and "robustness" in rows[0]
    assert "fail" in rows[0]
