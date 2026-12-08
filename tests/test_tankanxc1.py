"""Offline tests of research/lib/tankanxc1.py (gate TK1, TANKAN business conditions in Japan)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import tankanxc1 as tk  # type: ignore[import-not-found]  # noqa: E402


def test_quarter_labels() -> None:
    assert tk.q_of_label("197402") == 1974 * 4 + 1
    assert tk.q_label(tk.q_of_label(202603)) == "2026 Q3"


def test_known_month_archive_and_rule() -> None:
    rel = {"2004-03": "2004-04-01", "2010-09": "2010-09-30", "2005-12": "2005-12-15"}
    # archive dates from 2004 Q1
    assert tk.known_month(tk.q_of_label("200401"), rel) == (tk.mi(2004, 4), True)
    assert tk.known_month(tk.q_of_label("201003"), rel) == (tk.mi(2010, 9), True)
    assert tk.known_month(tk.q_of_label("200504"), rel) == (tk.mi(2005, 12), True)
    # before 2004: the month after the quarter's last month (Q4 -> January)
    assert tk.known_month(tk.q_of_label("200304"), rel) == (tk.mi(2004, 1), False)
    assert tk.known_month(tk.q_of_label("197902"), rel) == (tk.mi(1979, 7), False)
    # a 2004+ survey missing from the archive falls back to the rule
    assert tk.known_month(tk.q_of_label("200402"), rel) == (tk.mi(2004, 7), False)


def test_trailing_dose_window_and_minimum() -> None:
    di = {q: float(q) for q in range(100)}
    d = tk.trailing_dose(di, win=40, min_n=20)
    assert min(d) == 20  # needs 20 previous surveys
    # q 20: mean of 0..19 = 9.5
    assert d[20] == 20 - 9.5
    # q 60: previous 40 = 20..59, mean 39.5
    assert d[60] == 60 - 39.5
    # a gap stops the look-back
    di2 = {q: 1.0 for q in range(40) if q != 10}
    assert min(tk.trailing_dose(di2, win=40, min_n=20)) == 31


def test_hold_newest_known() -> None:
    known = {0: 5, 1: 8, 2: 8}
    h = tk.hold(known, 4, 9)
    assert 4 not in h
    assert h[5] == 0 and h[7] == 0
    assert h[8] == 2 and h[9] == 2


def test_month_end_yields_and_controls() -> None:
    rows = [["Date", "1Y"], ["1986/6/2", "1.0"] + ["-"] * 9]
    for mo in range(1, 13):
        rows.append([f"1990/{mo}/1", "9.9"] + ["-"] * 9)
        rows.append([f"1990/{mo}/28", str(float(mo))] + ["0"] * 7 + ["5.0", "6.0"])
    yl = tk.month_end_yields(rows)
    assert yl["1"][tk.mi(1990, 3)] == 3.0  # last row of the month
    assert yl["10"][tk.mi(1990, 3)] == 6.0
    rw = {tk.mi(1990, mo): 2.0 for mo in range(1, 13)}
    rx = {tk.mi(1990, mo): 1.5 for mo in range(1, 13)}
    c = tk.controls_at(tk.mi(1990, 12), yl, rw, rx)
    assert c is not None
    assert c["dp"] == 12 * 0.5
    assert c["term"] == 6.0 - 12.0
    assert c["str"] == 12.0 - (6 + 7 + 8 + 9 + 10 + 11) / 6.0
    assert tk.controls_at(tk.mi(1990, 6), yl, rw, rx) is None  # dp needs 12 months


def test_make_rows_shift_and_outcome() -> None:
    held = {m: m // 3 for m in range(0, 60)}
    dose = {q: float(q) for q in range(20)}
    ret = {m: 1.0 for m in range(0, 80)}
    ctrl = {m: {"dp": 0.0} for m in range(0, 60)}
    rows = tk.make_rows(dose, held, ret, ctrl, 12, 0, 59, shift=3)
    assert rows[0].m == 3 and rows[0].q == 0
    assert all(r.y == 1.0 for r in rows)


def test_fit_recovers_slope() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=300)
    c = rng.normal(size=300)
    rows = [
        tk.Row(i, i // 3, -0.5 * x[i] + rng.normal() * 0.1, x[i], {"dp": c[i]}) for i in range(300)
    ]
    b, t, n = tk.fit(rows, ("dp",), 4)
    assert n == 300
    assert abs(b / x.std() + 0.5) < 0.05
    assert t < -10


def test_neg_rank() -> None:
    assert tk.neg_rank(-3.0, [-1.0, 0.0, float("nan")]) == 1
    assert tk.neg_rank(0.5, [-1.0, 0.0, 1.0]) == 3
