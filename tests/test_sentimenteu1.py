"""Offline tests of research/lib/sentimenteu1.py (gate SE1, Schmeling 2009 out of sample)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import sentimenteu1 as se  # type: ignore[import-not-found]  # noqa: E402

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"


def test_excel_month_and_sheet() -> None:
    assert se.excel_month(31078) == se.mi(1985, 1)  # 1985-01-31
    xml = (
        f'<worksheet xmlns="{M}"><sheetData>'
        '<row r="1"><c r="B1" t="s"><v>0</v></c><c r="C1" t="s"><v>1</v></c></row>'
        '<row r="2"><c r="A2"><v>31078</v></c><c r="B2"><v>-10.5</v></c></row>'
        '<row r="3"><c r="A3"><v>31106</v></c><c r="B3"><v>2</v></c><c r="C3"><v>3</v></c></row>'
        '<row r="4"><c r="A4" t="s"><v>2</v></c><c r="B4"><v>9</v></c></row>'
        "</sheetData></worksheet>"
    ).encode()
    out = se.parse_sheet(xml, ["X.CONS", "Y.CONS", "note"])
    assert out["X.CONS"] == {se.mi(1985, 1): -10.5, se.mi(1985, 2): 2.0}
    assert out["Y.CONS"] == {se.mi(1985, 2): 3.0}


def test_french_block_and_eurostat() -> None:
    text = "\n".join(
        [
            "",
            "     Value-Weight Dollar Returns      All 4 Data Items Not Reqd",
            "  hdr",
            "        Mkt  High",
            "198501   9.00  1.0",
            "",
            "     Value-Weight Local  Returns      All 4 Data Items Not Reqd",
            "  hdr",
            "        Mkt  High",
            "198501   1.50  1.0",
            "198502 -99.99  1.0",
            "198503  -2.00  1.0",
            "",
        ]
    )
    assert se.parse_french_block(text, se.LOCAL) == {se.mi(1985, 1): 1.5, se.mi(1985, 3): -2.0}
    assert se.parse_french_block(text, se.DOLLAR) == {se.mi(1985, 1): 9.0}
    csv_lines = [
        "DATAFLOW,LAST UPDATE,freq,geo,TIME_PERIOD,OBS_VALUE,OBS_FLAG",
        "E,x,M,AT,2006-01,1.5,",
        "E,x,M,AT,2006-02,,",
        "E,x,M,DE,2006-01,2.0,",
    ]
    assert se.parse_eurostat(csv_lines) == {
        "AT": {se.mi(2006, 1): 1.5},
        "DE": {se.mi(2006, 1): 2.0},
    }


def test_old_cci_inverts_unemployment_and_needs_all_four() -> None:
    q = {1: 4.0, 2: 0.0}
    d = se.old_cci(q, {1: 8.0, 2: 0.0}, {1: 20.0, 2: 0.0}, {1: 0.0})
    assert d == {1: (4 + 8 - 20 + 0) / 4}


def test_drop_filled() -> None:
    d = {se.mi(2023, 1): 1.0, se.mi(2023, 2): 2.0, se.mi(2024, 7): 3.0, se.mi(2024, 8): 4.0}
    assert sorted(se.drop_filled(d, "IE")) == [se.mi(2023, 1), se.mi(2024, 8)]
    assert se.drop_filled(d, "FR") == d


def test_fwd_mean_starts_next_month() -> None:
    r = {1: 100.0, 2: 1.0, 3: 3.0}
    assert se.fwd_mean(r, 1, 2) == 2.0
    assert se.fwd_mean(r, 2, 2) is None


def test_controls_timing() -> None:
    m = 100
    hicp = {m - 1: 2.0, m: 99.0}
    ip = {m - 2: 110.0, m - 14: 100.0, m - 1: 999.0}
    lt = {m: 4.0}
    st = {m: 3.0, **{m - j: 1.0 for j in range(1, 7)}}
    rw = {m - j: 1.0 for j in range(12)}
    rx = {m - j: 0.75 for j in range(12)}
    c = se.controls_at(m, hicp, ip, lt, st, rw, rx)
    assert c is not None
    assert c["infl"] == 2.0
    assert math.isclose(c["ipg"], 10.0)
    assert c["term"] == 1.0
    assert math.isclose(c["dp"], 3.0)
    assert c["str"] == 2.0
    del st[m - 6]
    assert se.controls_at(m, hicp, ip, lt, st, rw, rx) is None


def test_make_rows_window_and_shift() -> None:
    doses = {"A": {m: float(m) for m in range(0, 40)}}
    rets = {"A": {m: 1.0 for m in range(0, 40)}}
    rows = se.make_rows(doses, rets, None, 3, 10, 30, ["A"])
    assert [r[1] for r in rows] == list(range(10, 28))
    sh = se.make_rows(doses, rets, None, 3, 10, 30, ["A"], shift=5)
    assert sh[0][3] == 5.0


def test_fit_recovers_planted_negative_slope() -> None:
    rng = np.random.default_rng(0)
    rows: list[se.Row] = []
    for c, off in (("A", 0.0), ("B", 5.0), ("C", -3.0)):
        x = rng.normal(size=300)
        for m in range(300):
            y = off - 0.5 * x[m] + rng.normal(scale=0.5)
            rows.append((c, m, y, 10 * x[m] + 7, {}))
    b, t, n = se.fit(rows, (), 2)
    assert n == 900
    assert -0.6 < b < -0.4
    assert t < -10


def test_zscore_within_and_mean_series() -> None:
    z = se.zscore_within(np.array([1.0, 3.0, 10.0, 30.0]), ["a", "a", "b", "b"])
    assert np.allclose(z, [-1 / math.sqrt(2), 1 / math.sqrt(2)] * 2)
    rows: list[se.Row] = [
        ("a", 24, 1.0, 1.0, {}),
        ("a", 25, 3.0, 3.0, {}),
        ("b", 24, 5.0, 10.0, {}),
    ]
    rows.append(("b", 25, 7.0, 30.0, {}))
    ds, xs, ys = se.mean_series(rows)
    assert ds == [date(2, 1, 1), date(2, 2, 1)]
    assert np.allclose(xs, [-1 / math.sqrt(2), 1 / math.sqrt(2)])
    assert ys == [3.0, 5.0]


def test_participation_and_rank() -> None:
    a = {m: float(m % 7) for m in range(100)}
    assert math.isclose(se.participation([a, dict(a)]), 1.0)
    rng = np.random.default_rng(1)
    b = {m: float(v) for m, v in enumerate(rng.normal(size=2000))}
    c = {m: float(v) for m, v in enumerate(rng.normal(size=2000))}
    assert se.participation([b, c]) > 1.9
    assert se.neg_rank(-3.0, [-1.0, -4.0, math.nan]) == 2
