"""Offline tests for research/lib/gatenull6.py (lane gate-null-6)."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
g6: Any = importlib.import_module("gatenull6")
w11: Any = importlib.import_module("wide11_events")


def test_regime_flag_step_and_sign() -> None:
    dates = [date(2005, 1, 5) + timedelta(days=7 * i) for i in range(400)]
    post = np.array([d >= g6.CUT for d in dates], dtype=float)
    rng = np.random.default_rng(0)
    dose = -1.0 * post + 0.5 * rng.standard_normal(400)  # dose low after 2008
    y = 1.0 * post + rng.standard_normal(400)  # outcome high after 2008
    rf = g6.regime_flag(dates, dose, y, sign=-1)
    assert rf.delta_x < -0.25 and rf.delta_y > 0.1
    assert rf.favoured == -1 and rf.flag is True
    assert g6.regime_flag(dates, dose, y, sign=1).flag is False
    p = rf.n_post / (rf.n_pre + rf.n_post)
    assert math.isclose(rf.r_break, p * (1 - p) * rf.delta_x * rf.delta_y)
    assert "FLAG" in g6.dry_run_line("Wx", rf, -1)


def test_regime_flag_small_shift_and_na() -> None:
    dates = [date(2005, 1, 5) + timedelta(days=7 * i) for i in range(400)]
    post = np.array([d >= g6.CUT for d in dates], dtype=float)
    dose = 0.1 * post + np.sin(np.arange(400))
    y = post + np.cos(np.arange(400))
    assert g6.regime_flag(dates, dose, y, sign=1).flag is False  # |Delta_x| < 0.25
    late = [date(2008, 12, 3) + timedelta(days=7 * i) for i in range(100)]
    rf = g6.regime_flag(late, np.arange(100.0), np.arange(100.0), sign=1)
    assert rf.flag is None and "n/a" in g6.dry_run_line("Wy", rf, 1)


def test_trailing_demean() -> None:
    lv = np.arange(60.0)[:, None]
    x = g6.trailing_demean(lv, window=4)
    assert np.isnan(x[3, 0])
    assert x[4, 0] == 4 - (0 + 1 + 2 + 3) / 4
    assert np.allclose(x[4:, 0], 2.5)


def test_iaaft_batch_keeps_values() -> None:
    rng = np.random.default_rng(3)
    x = np.cumsum(rng.standard_normal((128, 2)), axis=0)
    s, used = g6.iaaft_batch(rng, x, 5, iters=50)
    assert s.shape == (128, 2, 5) and 1 <= used <= 50
    for j in range(2):
        for m in range(5):
            assert np.allclose(np.sort(s[:, j, m]), np.sort(x[:, j]))


def test_episodes_and_shift_index() -> None:
    e = g6.episodes(np.array([[2], [5]]), 8, 2.0, tau=1.0)
    assert e[1, 0] == 0 and e[2, 0] == 2.0 and math.isclose(e[3, 0], 2 * math.exp(-1))
    assert math.isclose(e[5, 0], 2 * math.exp(-3) + 2.0)
    ds = [date(2000, 1, 5) + timedelta(days=7 * i) for i in range(10)]
    idx = g6.shift_index(ds, ds[5:], 3)
    assert list(idx) == [2, 3, 4, 5, 6]
    assert list(g6.shift_index(ds, ds[:2], 3)) == [-1, -1]


def test_design_stats_match_gate_fit() -> None:
    rng = np.random.default_rng(5)
    nd = 160
    dates = [date(2000, 1, 5) + timedelta(days=7 * i) for i in range(nd)]
    rows = dates[60:150]
    y = rng.standard_normal(len(rows))
    z = np.column_stack([np.ones(len(rows)), rng.standard_normal((len(rows), 2))])
    wk = np.arange(len(rows)) + 7
    des = g6.Design(
        dates,
        y,
        z,
        wk,
        np.arange(60, 150),
        [g6.shift_index(dates, rows, k) for k in (27, 61)],
        dates[0],
    )
    x = rng.standard_normal((nd, 2))
    t0, ts, b = g6.design_stats(des, x)
    for j in range(2):
        cols = [x[60:150, j], *z.T]
        beta, tt, _ = w11.ols_dk(cols, y, wk, 4)
        assert abs(beta[0] - b[j]) < 1e-10 and abs(tt[0] - t0[j]) < 1e-8
        for q, k in enumerate((27, 61)):
            xs = np.array([x[i - k, j] if i - k >= 0 else np.nan for i in range(60, 150)])
            _, tk, _ = w11.ols_dk([xs, *z.T], y, wk, 4)
            assert abs(tk[0] - ts[j, q]) < 1e-8


def test_summarise_lean_and_pass() -> None:
    ts = np.zeros((2, 40))
    ts[0, :5] = -2.5  # five of 40 at or below -2: a W58-like lean toward b < 0
    t0 = np.array([-3.0, 0.5])
    r = {"t": t0, "ts": ts, "tu": np.zeros((2, 40)), "acf": np.zeros(2)}
    o = g6.summarise(r)
    assert o["lean_n_neg"] == 50.0 and o["lean_n_pos"] == 0.0
    assert o["shift_neg"] == 50.0 and o["both_neg"] == 50.0  # -3.0 ranks 1 of 41
    assert o["pass_lean_neg"] == 100.0 and o["pass_nolean_neg"] == 0.0


# ------------------------------------------------------------------ pre-window line (#360)


def _rf(flag: bool | None) -> Any:
    return g6.RegimeFlag(150, 250, -0.61, 0.42, -0.0613, -1, flag)


def test_dry_run_line_without_pre_is_the_272_line() -> None:
    # The exact #272 text, so every existing caller prints what it printed before.
    want = (
        "Wz regime check: dose post-2008 shift -0.61 SD, outcome +0.42 SD, r_break -0.061; "
        "favours b < 0, predicted b < 0: FLAG (easy side)."
    )
    assert g6.dry_run_line("Wz", _rf(True), -1) == want
    assert g6.dry_run_line("Wz", _rf(True), -1, pre=None) == want
    na = g6.RegimeFlag(10, 90, math.nan, math.nan, math.nan, 0, None)
    assert g6.dry_run_line("Wn", na, 1) == (
        "Wn regime check: n/a (10 rows before 2009-01-01, 90 from it; needs 24 a side)."
    )


def test_rotate_pos_and_rotated_doses() -> None:
    assert [g6.rotate_pos(m, 2, 10, 14) for m in range(10, 15)] == [13, 14, 10, 11, 12]
    dose = {m: float(m) for m in range(0, 20) if m != 12}  # a gap at 12
    rot = g6.rotated_doses(dose, range(10, 15), (2,))
    # Row 12 has no dose (the gate drops it too); row 14 rotates onto 12: left out.
    assert rot == [{10: 13.0, 11: 14.0, 13: 11.0}]


def test_pre_window_gap_and_medians() -> None:
    dose = {m: 0.0 for m in range(0, 10)} | {m: float(m % 2) for m in range(10, 30)}
    pw = g6.pre_window(dose, range(10, 30), (3, 5), [-1.0, math.nan, -3.0], [0.5, 1.5])
    on = np.array([float(m % 2) for m in range(10, 30)])
    assert pw.span == 5 and pw.n_pre == 5 and pw.n_rows == 20
    assert math.isclose(pw.gap_sd, (0.0 - on.mean()) / on.std(ddof=1))
    assert pw.med_shift == -2.0 and pw.med_rot == 1.0 and pw.n_rot == 2
    txt = g6.pre_window_text(pw, favoured=-1)
    assert "dose gap -0.97 SD" in txt and "1 SD or more" not in txt
    assert "shifted median on the side the regime shifts favour" in txt
    assert "against" in g6.pre_window_text(pw, favoured=1)
    assert "side" not in g6.pre_window_text(pw, favoured=0)
    late = g6.pre_window({m: float(m % 3) for m in range(10, 30)}, range(10, 30), (5,), [], [])
    assert math.isnan(late.gap_sd) and "n/a (0 dose values" in g6.pre_window_text(late)


def _synthetic_gate_inputs(
    seed: int,
) -> tuple[dict[int, tuple[float, dict[str, float]]], dict[int, float]]:
    """400 weekly rows (positions 300..699); the dose is an AR(1) from position 0 sitting
    about 3 SD high before the window (a W86-like pre-window regime), the outcome noise."""
    rng = np.random.default_rng(seed)
    n = 700
    x = np.empty(n)
    x[0] = 0.0
    for i in range(1, n):
        x[i] = 0.9 * x[i - 1] + rng.standard_normal() * math.sqrt(1 - 0.81)
    x[:300] += 3.0
    dose = {m: float(x[m]) for m in range(n) if m not in (450, 451)}  # a two-week gap
    rows = {
        m: (
            float(rng.standard_normal()),
            {k: float(rng.standard_normal()) for k in ("rv4", "rv52", "c4", "c52")},
        )
        for m in range(300, n)
    }
    return rows, dose


def test_pre_window_line_leaves_two_gates_verdicts_byte_identical() -> None:
    """The line is print-only: on two existing gates' own verdict code (wide53 W86/W87 shape,
    wide55 W90 shape), the full result dict, and the report's verdict lines, are byte-identical
    whether or not the pre-window line is computed and printed."""
    import copy

    w53: Any = importlib.import_module("wide53")
    w55: Any = importlib.import_module("wide55")
    w28: Any = importlib.import_module("wide28")
    from datetime import date

    rows, dose = _synthetic_gate_inputs(11)
    shifts = tuple(range(27, 106, 2))
    gates = [
        (
            w53,
            w53.Gate("Wa", "synthetic-a", rows, dose, 9101, [], shifts),
            w53.SPEC,
            1,
        ),
        (
            w55,
            w55.Gate(
                "Wb", "synthetic-b", rows, dose, 9102, shifts, w53.SPEC, -1, str,
                lambda m: date(2000, 1, 1) + timedelta(days=7 * m),
            ),
            w53.SPEC,
            -1,
        ),
    ]  # fmt: skip
    for mod, g, spec, sign in gates:
        rows0, dose0 = copy.deepcopy(g.rows), copy.deepcopy(g.dose)
        before = repr(mod.run_gate(g))
        res = mod.run_gate(g)
        ms = sorted(m for m in g.rows if m in g.dose)
        dates = [date(2005, 1, 5) + timedelta(days=7 * (m - 300)) for m in ms]
        rf = g6.regime_flag(dates, [g.dose[m] for m in ms], [g.rows[m][0] for m in ms], sign)
        plain = g6.dry_run_line(g.gid, rf, sign)

        def fit_t(d: Any, g: Any = g, spec: Any = spec) -> float:
            return float(w28.fit(g.rows, d, spec)[1])

        pw = g6.pre_window_check(g.dose, g.rows, g.shifts, res["ts_shift"], fit_t)
        full = g6.dry_run_line(g.gid, rf, sign, pre=pw)
        after = repr(mod.run_gate(g))
        assert before == after  # every verdict field, bit for bit
        assert g.rows == rows0 and g.dose == dose0  # inputs untouched
        assert full.startswith(plain + " Pre-window check (descriptive): ")
        assert pw.gap_sd > 1 and "1 SD or more" in full  # the planted import is seen
        assert pw.n_rot == 40 and not math.isnan(pw.med_rot)
        if mod is w53:  # the report: only the dry-run line itself differs
            unit = "log return"
            r1 = w53.report(w53.Gate(g.gid, g.name, rows, dose, g.seed, [plain], shifts),
                            res, [], unit, "not run")  # fmt: skip
            r2 = w53.report(w53.Gate(g.gid, g.name, rows, dose, g.seed, [full], shifts),
                            res, [], unit, "not run")  # fmt: skip
            d1 = [ln for ln in r1.splitlines() if ln != f"- {plain}"]
            d2 = [ln for ln in r2.splitlines() if ln != f"- {full}"]
            assert d1 == d2 and any("Pass: " in ln for ln in d1)
