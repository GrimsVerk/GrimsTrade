"""Offline tests for research/lib/fedtext1.py and fedtext1_cal.py (lane fed-text-1, gate W110)."""

from __future__ import annotations

import importlib
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
ft: Any = importlib.import_module("fedtext1")
cal: Any = importlib.import_module("fedtext1_cal")
ps: Any = importlib.import_module("polsurp1")


def sessions(n: int, first: date = date(2001, 1, 1)) -> list[date]:
    out: list[date] = []
    d = first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_pairs_score_direction_times_target_sign() -> None:
    assert ft.pairs("Inflation has risen.") == (1, 0)
    assert ft.pairs("Inflation has moderated.") == (0, 1)
    # unemployment is a sign -1 target: down is hawkish, up is dovish
    assert ft.pairs("The unemployment rate declined.") == (1, 0)
    assert ft.pairs("Unemployment remains elevated.") == (0, 1)
    # two targets near one direction word: each counts
    assert ft.pairs("Economic growth slowed.") == (0, 2)


def test_pairs_window_sentence_and_tie_rules() -> None:
    # direction word five tokens away: outside the 4-token window
    assert ft.pairs("inflation a b c d rose") == (0, 0)
    assert ft.pairs("inflation a b c rose") == (1, 0)
    # a sentence boundary stops the window
    assert ft.pairs("Inflation. Rose") == (0, 0)
    # nearest word wins; a tie at the same distance counts nothing
    assert ft.pairs("rose inflation fell") == (0, 0)
    assert ft.pairs("rose a inflation fell") == (0, 1)
    # tokens are letter runs; no stemming beyond listed forms
    assert ft.pairs("inflation-rising") == (1, 0)
    assert ft.pairs("inflation skyrocketed") == (0, 0)


def test_tone_formula() -> None:
    assert ft.tone(3, 1) == 0.5
    assert ft.tone(0, 0) == 0.0
    assert ft.tone(0, 2) == -1.0


def test_statement_text_cuts_release_line_and_vote() -> None:
    raw = (
        "<html><head><script>var economy='growth up';</script></head><body><nav>Prices</nav>"
        "<p>Release Date: May 3, 2005</p><p>For immediate release</p>"
        "<p>The Committee decided today. Inflation rose.</p>"
        "<p>Voting for the FOMC monetary policy action were: A; B.</p>"
        "<p>2005 Monetary policy</p><p>Last update: May 3, 2005</p></body></html>"
    )
    assert ft.statement_text(raw) == "The Committee decided today. Inflation rose."
    raw2 = "<p>For release at 2:00 p.m. EDT</p><p>Growth slowed.</p><p>Implementation Note</p>"
    assert ft.statement_text(raw2) == "Growth slowed."


def test_calendar_parse_statements_minutes_and_correction() -> None:
    page = (
        '<p><a href="/newsevents/press/monetary/20070321a.htm">Statement</a></p>'
        '<p><a href="/fomc/minutes/20070321.htm">Minutes</a> (Released April 11, 2007)</p>'
        '<p><a href="/newsevents/press/monetary/20070618a.htm">Statement</a></p>'
        '<a href="/monetarypolicy/files/FOMC_LongerRunGoals_201201.pdf">Statement</a>'
        '<strong>Statement:</strong><br><a href="/monetarypolicy/files/monetary20260128a1.pdf">'
        'PDF</a> | <a href="/newsevents/pressreleases/monetary20260128a.htm">HTML</a>'
        '<a href="/newsevents/pressreleases/monetary20260128b.htm">Statement on Longer-Run '
        "Goals</a>"
    )
    docs = list(cal.page_docs("p.htm", page))
    st = [(d.meeting, d.url.rsplit("/", 1)[1]) for d in docs if d.kind == "statement"]
    assert st == [
        (date(2007, 3, 21), "20070321a.htm"),
        (date(2007, 6, 28), "20070618a.htm"),
        (date(2026, 1, 28), "monetary20260128a.htm"),
    ]
    mi = [d for d in docs if d.kind == "minutes"]
    assert len(mi) == 1 and mi[0].release == date(2007, 4, 11)
    assert mi[0].meeting == date(2007, 3, 21)


def test_release_time_parse() -> None:
    assert cal.release_time("<p>For release at 2:15 p.m. EST</p>") == "14:15"
    assert cal.release_time("For release at 8:00 a.m. EDT") == "08:00"
    assert cal.release_time("For immediate release") == "-"


def test_minutes_label_before_the_link() -> None:
    page = (
        "<p>Minutes (Released Feb 17, 2010):<br />"
        '<a href="/monetarypolicy/fomcminutes20100127.htm">'
        'HTML</a> | <a href="/monetarypolicy/files/fomcminutes20100127.pdf">253 KB PDF</a></p>'
        "<p>Minutes (Released April 6, 2010):<br />"
        '<a href="/monetarypolicy/fomcminutes20100316.htm">'
        "HTML</a></p>"
    )
    mi = [d for d in cal.page_docs("p.htm", page) if d.kind == "minutes"]
    assert [(d.meeting, d.release) for d in mi] == [
        (date(2010, 1, 27), date(2010, 2, 17)),
        (date(2010, 3, 16), date(2010, 4, 6)),
    ]


def test_weekday_pairs_match_w105_draws_and_carry_doses() -> None:
    days = sessions(1500, date(2000, 1, 3))
    true_pos = list(range(30, 1450, 45))
    ev = [(p, float(i)) for i, p in enumerate(true_pos) if p + ft.W1 < len(days)]
    draws, short = ft.weekday_pairs(ev, days, true_pos)
    ref, short_ref = ps.weekday_draws([p for p, _ in ev], days, true_pos, ft.N_R, ft.SEED_R)
    assert short == short_ref and len(draws) == ft.N_R
    for dr, rf in zip(draws, ref, strict=True):
        assert sorted(q for q, _ in dr) == rf
        for (q, dose), (p, d0) in zip(dr, ev, strict=True):
            assert dose == d0 and days[q].weekday() == days[p].weekday()


def test_shifted_pairs_keep_dose_with_event() -> None:
    true_pos = [50, 100, 150, 200]
    ev = [(50, 1.0), (100, 2.0), (150, 3.0)]
    out = ft.shifted_pairs(ev, 5, true_pos, 300)
    assert out == [(55, 1.0), (105, 2.0), (155, 3.0)]
    # a shift landing within 2 sessions of a true day0 drops that event only
    out = ft.shifted_pairs(ev, 49, true_pos, 300)
    assert out == []
    out = ft.shifted_pairs([(50, 1.0)], 25, true_pos, 300)
    assert out == [(75, 1.0)]


def test_stat_pairs_recovers_planted_slope() -> None:
    n = 400
    r = np.zeros(n)
    ev = []
    rng = np.random.default_rng(0)
    for i, p in enumerate(range(10, 370, 30)):
        x = float(rng.normal())
        r[p + 2 : p + 21] = -0.1 * x / 19 + 0.001 * (i % 3)
        ev.append((p, x))

    class D:
        c20 = ps.cumsum0(r)

    b, t, k = ft.stat_pairs(D(), ev)
    assert k == len(ev) and abs(b + 0.1) < 0.01 and t < -5
