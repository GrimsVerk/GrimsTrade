"""Offline tests for rule (b)'s helper `gatenull6.regime_step_check` (lane eng-stepflag-1;
DECISIONS.md 2026-12-08). Synthetic series only, seeded."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
g6: Any = importlib.import_module("gatenull6")
r2: Any = importlib.import_module("regimenull2")
r4: Any = importlib.import_module("regimenull4")


def months(y0: int, m0: int, n: int) -> list[date]:
    return [date(y0 + (m0 - 1 + i) // 12, (m0 - 1 + i) % 12 + 1, 28) for i in range(n)]


def weeks(first: date, n: int) -> list[date]:
    return [first + timedelta(days=7 * i) for i in range(n)]


def ar1(n: int, phi: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    e = rng.standard_normal(n)
    x = np.empty(n)
    x[0] = e[0]
    for i in range(1, n):
        x[i] = phi * x[i - 1] + math.sqrt(1 - phi * phi) * e[i]
    return x


def series(
    dates: list[date], step_at: date, dx: float, dy: float, seed: int, phi: float = 0.9
) -> tuple[np.ndarray, np.ndarray]:
    """Persistent dose with a mean step of `dx` (in units of its noise SD) from `step_at`, and
    an outcome shifted by `dy` from 2009-01-01."""
    after = np.array([d >= step_at for d in dates], dtype=float)
    post = np.array([d >= g6.CUT for d in dates], dtype=float)
    x = ar1(len(dates), phi, seed) * 0.3 + dx * after
    y = np.random.default_rng(seed + 1).standard_normal(len(dates)) + dy * post
    return x, y


M_ROWS = months(1995, 1, 360)  # 168 rows before 2009, 192 from it


def test_monthly_step_and_flag_kill_only_a_sq_both_pass() -> None:
    x, y = series(M_ROWS, g6.CUT, -1.0, 0.6, 1)
    sc = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 3, sq_both=True)
    assert sc.in_scope and sc.acf1 >= 0.9 and (sc.n_pre, sc.n_post) == (168, 192)
    assert sc.step and sc.flag and sc.delta_x <= -0.5 and sc.delta_y >= 0.1
    assert sc.break_date == date(2009, 1, 28) and sc.break_steps == 0
    assert sc.verdict == g6.B_KILLS
    assert g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 12).verdict == g6.B_KILLS_IF
    # kill-only: a gate that already fails stays a fail, never "passes"
    assert g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 3, False).verdict == g6.B_NO_ACT


def test_step_false_when_dose_shift_is_small() -> None:
    _, y = series(M_ROWS, g6.CUT, 0.0, 0.6, 2)
    post = np.array([d >= g6.CUT for d in M_ROWS], dtype=float)
    x = np.sin(2 * np.pi * np.arange(len(M_ROWS)) / 60) - 0.2 * post  # slow cycle, small step
    sc = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 3, sq_both=True)
    assert sc.in_scope
    assert 0.25 <= abs(sc.delta_x) < 0.5, sc.delta_x
    assert sc.break_steps is not None and abs(sc.break_steps) <= 24  # only the size fails
    assert sc.flag and not sc.step
    assert sc.verdict == g6.B_NO_ACT


def test_step_false_when_the_break_is_far_from_2009() -> None:
    # a big dose step in 2013 still shows as a post-2009 shift, but the break is 60 months out
    x, y = series(M_ROWS, date(2014, 1, 1), -1.5, 0.6, 3)
    sc = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 3, sq_both=True)
    assert sc.in_scope and abs(sc.delta_x) >= 0.5 and sc.flag
    assert sc.break_steps is not None and sc.break_steps > 24
    assert not sc.step and sc.verdict == g6.B_NO_ACT


def test_flag_false_on_the_wrong_side_or_a_flat_outcome() -> None:
    x, y = series(M_ROWS, g6.CUT, -1.0, 0.6, 4)
    sc = g6.regime_step_check(x, y, M_ROWS, 1, "monthly", 3, sq_both=True)
    assert sc.step and not sc.flag and sc.favoured == -1
    assert sc.verdict == g6.B_NO_ACT
    x2, y2 = series(M_ROWS, g6.CUT, -1.0, 0.0, 5)
    y2 = y2 - np.where(np.array([d >= g6.CUT for d in M_ROWS]), y2[168:].mean(), y2[:168].mean())
    sc2 = g6.regime_step_check(x2, y2, M_ROWS, -1, "monthly", 3, sq_both=True)
    assert sc2.step and abs(sc2.delta_y) < 1e-9 and not sc2.flag
    assert sc2.verdict == g6.B_NO_ACT


def test_scope_rules() -> None:
    x, y = series(M_ROWS, g6.CUT, -1.5, 0.6, 6)
    # monthly 1- or 6-month outcomes stay on SQ-both; STEP and FLAG are still shown
    for h in (1, 6):
        sc = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", h, sq_both=True)
        assert not sc.in_scope and sc.verdict == g6.B_OUT
        assert sc.step and sc.flag and f"{h}-month" in sc.why_out
    # a fast dose (acf1 < 0.9)
    xf = np.random.default_rng(7).standard_normal(len(M_ROWS))
    sc = g6.regime_step_check(xf, y, M_ROWS, -1, "monthly", 3, sq_both=True)
    assert sc.acf1 < 0.9 and sc.verdict == g6.B_OUT and "acf1" in sc.why_out
    # 23 rows before 2009 (one short), and 24 (enough)
    for n_pre, ok in ((23, False), (24, True)):
        k0 = 12 * 2009 - n_pre  # month index of the first row
        rows = months(k0 // 12, k0 % 12 + 1, n_pre + 120)
        assert sum(d < g6.CUT for d in rows) == n_pre
        xs, ys = series(rows, g6.CUT, -1.0, 0.6, 8, phi=0.97)
        sc = g6.regime_step_check(xs, ys, rows, -1, "monthly", 12, sq_both=True)
        assert sc.in_scope is ok and (sc.n_pre, sc.n_post) == (n_pre, 120)
        if not ok:
            assert sc.verdict == g6.B_OUT and not sc.step and not sc.flag  # r4: n/a -> False


def test_weekly_any_horizon_and_the_104_week_window() -> None:
    rows = weeks(date(2002, 1, 1), 1000)  # Tuesdays, 365 before 2009
    x, y = series(rows, date(2010, 6, 1), -1.0, 0.6, 9, phi=0.98)
    for h in (1, 4, 13):
        sc = g6.regime_step_check(x, y, rows, -1, "weekly", h, sq_both=True)
        assert sc.in_scope and sc.step and sc.flag and sc.verdict == g6.B_KILLS
    assert 70 <= sc.break_steps <= 104  # 2010-06 is about 74 weeks after the cut
    # the same calendar step read as months (17 months) is also within 24
    # a step about 2.5 years after 2009: inside 24 months? no; inside 104 weeks? no
    x2, y2 = series(rows, date(2011, 6, 1), -1.0, 0.6, 10, phi=0.98)
    sc2 = g6.regime_step_check(x2, y2, rows, -1, "weekly", 4, sq_both=True)
    assert sc2.break_steps > 104 and not sc2.step and sc2.verdict == g6.B_NO_ACT


def test_break_segment_minimum_keeps_weekly_rows_from_2008_out_of_reach() -> None:
    # D88's shape (regime-null-5): 886 weekly rows from 2008-06, 28 before 2009. The 15% trim
    # (133 rows) puts the earliest break past the 104-week window, so STEP never fires even on
    # a step exactly at 2009-01.
    rows = weeks(date(2008, 6, 17), 886)
    assert sum(d < date(2008, 12, 27) for d in rows) == 28
    x, y = series(rows, g6.CUT, -2.0, 0.6, 11, phi=0.98)
    sc = g6.regime_step_check(x, y, rows, -1, "weekly", 4, sq_both=True)
    assert sc.in_scope and abs(sc.delta_x) >= 0.5 and sc.flag
    assert sc.break_date is not None and sc.break_date >= rows[math.ceil(0.15 * 886)]
    assert sc.break_steps > 104 and not sc.step and sc.verdict == g6.B_NO_ACT
    # without the trim the same dose breaks at the cut: the trim, not the step, rules it out
    # (row 29, 2009-01-06, is the first row dated from 2009-01-01)
    assert int(r4.ls_break(np.asarray(x)[:, None], trim=0.01)[0]) == 29


def test_monthly_trim_edge() -> None:
    # 40 monthly rows: trim ceil(0.15 * 40) = 6, so a step 3 rows from the start cannot be the
    # break; the break lands on the first allowed row (row 6) or later.
    rows = months(2008, 9, 40)
    x = np.r_[np.zeros(3), np.ones(37)] + 0.01 * np.arange(40)
    sc = g6.regime_step_check(x, x, rows, 1, "monthly", 3)
    assert sc.break_date is not None and sc.break_date >= rows[6]


def test_equals_regimenull4_masks_on_random_designs() -> None:
    """The helper's STEP, FLAG and (b) equal regime-null-4's `masks` (the sized simulation code)
    on the gate grid built the way regime-null-4/5 build it (r2.mi / r2.wk, cut 2009-01)."""
    rng = np.random.default_rng(42)
    for weekly in (False, True):
        rows = weeks(date(2004, 1, 6), 700) if weekly else months(1990, 1, 420)
        c = np.array([r2.wk(d) if weekly else r2.mi(d.year, d.month) for d in rows])
        cut = r2.wk(date(2009, 1, 1)) if weekly else r2.mi(2009, 1)
        win = r4.STEP_WINDOW_W if weekly else r4.STEP_WINDOW_M
        s = 120
        step_rows = rng.integers(len(rows) // 5, 4 * len(rows) // 5, s)
        xs = np.empty((len(rows), s))
        ys = np.empty((len(rows), s))
        for j in range(s):
            xs[:, j] = ar1(len(rows), 0.97, 1000 + j) * 0.5
            xs[step_rows[j] :, j] += rng.choice([-1.0, 0.0, 1.0])
            ys[:, j] = rng.standard_normal(len(rows)) + rng.normal(0, 0.3) * (c >= cut)
        post = c >= cut
        r = {
            "t": np.full(s, -3.0),
            "F0": np.zeros((s, 40)),
            "PH": np.zeros((s, 40)),
            "IA": np.zeros((s, 40)),
            "acf1": np.full(s, 0.95),
            "egap": np.zeros(s),
            "BP": np.zeros((s, 399)),
            "dx": r4.delta_cols(xs, post),
            "dy": r4.delta_cols(ys, post),
            "brk": r4.ls_break(xs),
        }
        for sign in (-1, 1):
            r["t"] = np.full(s, 3.0 * sign)
            m = r4.masks(r, sign, c, cut, win)
            assert m["SQ-both"].all()
            got = [
                g6.regime_step_check(
                    xs[:, j],
                    ys[:, j],
                    rows,
                    sign,
                    "weekly" if weekly else "monthly",
                    3,
                    sq_both=True,
                )  # fmt: skip
                for j in range(s)
            ]
            assert [g.step for g in got] == list(m["STEP"])
            assert [g.flag for g in got] == list(m["FLAG"])
            b_pass = [g.verdict != g6.B_KILLS for g in got]
            assert b_pass == list(m["B"])
            assert np.allclose([g.delta_x for g in got], r["dx"])
        assert 0 < int((~m["B"]).sum()) < s  # both outcomes occur


def test_flag_and_delta_equal_regime_flag_on_monthly_rows() -> None:
    x, y = series(M_ROWS, g6.CUT, -0.8, 0.4, 12)
    sc = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 3)
    rf = g6.regime_flag(M_ROWS, x, y, -1)
    assert abs(sc.delta_x - rf.delta_x) < 1e-12 and abs(sc.delta_y - rf.delta_y) < 1e-12
    assert sc.flag is rf.flag and sc.favoured == rf.favoured


def test_weekly_rows_use_the_grid_week_of_the_cut() -> None:
    # as in regime-null-4/5's code (c >= wk(2009-01-01)): a Tuesday 2008-12-30 row sits in the
    # cut's week (Saturday 2008-12-27 .. Friday 2009-01-02) and counts as "from 2009"
    rows = weeks(date(2004, 1, 6), 600)
    x, y = series(rows, g6.CUT, -1.0, 0.6, 13, phi=0.98)
    sc = g6.regime_step_check(x, y, rows, -1, "weekly", 4)
    assert date(2008, 12, 30) in rows
    assert sc.n_pre == sum(d < date(2008, 12, 27) for d in rows)
    assert sc.n_pre == sum(d < g6.CUT for d in rows) - 1


def test_order_nan_and_input_checks() -> None:
    x, y = series(M_ROWS, g6.CUT, -1.0, 0.6, 14)
    base = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 3, sq_both=True)
    perm = np.random.default_rng(0).permutation(len(M_ROWS))
    shuf = g6.regime_step_check(
        x[perm], y[perm], [M_ROWS[i] for i in perm], -1, "monthly", 3, sq_both=True
    )
    assert shuf == base
    xn = x.copy()
    xn[[0, 200]] = np.nan
    sc = g6.regime_step_check(xn, y, M_ROWS, -1, "monthly", 3)
    assert sc.n_rows == len(M_ROWS) - 2 and not math.isnan(sc.delta_x)
    with pytest.raises(ValueError):
        g6.regime_step_check(x, y, M_ROWS, -1, "daily", 3)
    with pytest.raises(ValueError):
        g6.regime_step_check(x, y, M_ROWS, 0, "monthly", 3)
    with pytest.raises(ValueError):
        g6.regime_step_check(x[:-1], y, M_ROWS, -1, "monthly", 3)
    dup = [*M_ROWS[:-1], M_ROWS[-2]]
    with pytest.raises(ValueError):
        g6.regime_step_check(x, y, dup, -1, "monthly", 3)


def test_dry_run_line_appends_the_step_sentence_only_when_given() -> None:
    x, y = series(M_ROWS, g6.CUT, -1.0, 0.6, 15)
    rf = g6.regime_flag(M_ROWS, x, y, -1)
    plain = g6.dry_run_line("W999", rf, -1)
    sc = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 3)
    line = g6.dry_run_line("W999", rf, -1, step=sc)
    assert line.startswith(plain + " Regime-step check (rule (b)")
    assert "in scope" in line and "STEP yes" in line and "FLAG yes" in line
    assert "dose break 2009-01-28" in line and line.endswith(f"verdict: {g6.B_KILLS_IF}.")
    out = g6.regime_step_check(x, y, M_ROWS, -1, "monthly", 1)
    assert "out of scope (monthly 1-month outcome" in g6.step_check_text(out)
    few = g6.regime_step_check(x[168:], y[168:], M_ROWS[168:], -1, "monthly", 3)
    assert "STEP, FLAG n/a" in g6.step_check_text(few) and few.verdict == g6.B_OUT
