"""Offline tests for research/lib/fedrecord1.py (lane fed-record-tone-1)."""

from __future__ import annotations

import importlib
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
fr: Any = importlib.import_module("fedrecord1")
pc: Any = importlib.import_module("policycal1")
ft: Any = importlib.import_module("fedtext1")
ps: Any = importlib.import_module("polsurp1")

VOCAB = {"inflationary", "transactions", "the", "and", "rate", "rose"}


def test_rejoin_lines_matches_policycal1_and_keeps_punctuation() -> None:
    text = "Prices were infla\ntionary; trans\n  -5-\n\factions rose.\nThe rate rose.\n"
    lines, joined = fr.rejoin_lines(text, VOCAB)
    ref = pc.rejoin(text, VOCAB)
    assert joined == list(ref.joined) == ["inflationary", "transactions"]
    toks = pc.tokens("\n".join(ln.text for ln in lines))
    assert toks == pc.layer_tokens(ref)
    flat = "\n".join(ln.text for ln in lines)
    # the joined word sits on the first line; the punctuation after the moved part stays, so
    # the sentence still ends before "transactions"
    assert re.search(r"inflationary\s*;\s*transactions", flat) and "rose." in flat
    # the letterless furniture line is dropped; the page counter moves at the form feed
    assert [ln.page for ln in lines] == [0, 0, 1, 1]


def test_rejoin_lines_leaves_known_pairs_alone() -> None:
    lines, joined = fr.rejoin_lines("the rate\nrose and\nthe end", VOCAB)
    assert joined == []
    assert [ln.text for ln in lines] == ["the rate", "rose and", "the end"]


def _layout(body: list[tuple[int, str]]) -> list[Any]:
    return [fr.Line(" " * ind + s, ind, 0) for ind, s in body]


PARA1 = [
    (0, "the Committee issued the following domestic policy directive to the Bank:"),
    (10, "The information reviewed at this meeting suggests that inflation rose and"),
    (5, "output increased further in the quarter, and growth of real output was strong"),
    (5, "in the period just ended, while unemployment declined a little further."),
    (10, "Growth of the monetary aggregates slowed in recent weeks, and rates rose."),
    (5, "Votes for this action: all members."),
]


def test_directive_unit_is_the_first_paragraph() -> None:
    u = fr.directive_unit(_layout(PARA1))
    assert u is not None and u.end == "paragraph" and u.leadin == "primary" and u.colon
    toks = ft.TOKEN.findall(u.text.lower())
    assert toks[0] == "the" and toks[-1] == "further" and "aggregates" not in toks
    assert u.tokens == len(toks)


def test_directive_unit_stops_at_the_vote_line_without_a_break() -> None:
    body = [(i, s) for i, s in PARA1]
    body[4] = (5, body[4][1])  # no indent: no paragraph break
    u = fr.directive_unit(_layout(body))
    assert u is not None and u.end == "vote"
    assert "aggregates" in u.text and "Votes" not in u.text


def test_directive_unit_needs_a_lead_in_and_20_tokens() -> None:
    assert fr.directive_unit(_layout(PARA1[1:])) is None
    short = [PARA1[0], (10, "Inflation rose."), (10, "More text here.")]
    assert fr.directive_unit(_layout(short)) is None
    # a foreign-currency "following directive" is not a fallback lead-in
    foreign = [(0, "the following directive for foreign currency operations:")] + PARA1[1:4]
    assert fr.directive_unit(_layout(foreign)) is None


def test_directive_unit_last_picks_the_last_lead_in() -> None:
    two = PARA1[:4] + [(0, "Later the following economic policy directive was issued:")]
    two += [(10, "Spending weakened " + "and demand fell " * 8 + "sharply.")]
    u = fr.directive_unit(_layout(two), last=True)
    assert u is not None and "Spending" in u.text and "inflation" not in u.text
    first = fr.directive_unit(_layout(two))
    assert first is not None and first.end == "leadin" and "Spending" not in first.text


def _row(f: str, meet: str, rel: str, ev: str, kind: str = "meeting") -> dict[str, str]:
    return {
        "record_file": f,
        "meeting_date": meet,
        "release_date": rel,
        "evidence_type": ev,
        "kind": kind,
    }


def test_meeting_files_and_rule_derived_dating() -> None:
    rows = [
        _row("fomcropa19690812.pdf", "1969-08-12", "1969-11-10", "printed: Board"),
        _row("fomcropa19690909.pdf", "1969-09-09", "1969-12-08", "rule-derived"),
        _row("fomcropa19691007.pdf", "1969-10-07", "1970-01-05", "printed: Board"),
        _row("fomcropa19681001.pdf", "1968-10-01", "1968-12-01", "printed", "conference call"),
        _row("fomcropa19691007.pdf", "1969-10-06", "1970-01-05", "printed: holds this call"),
    ]
    items = fr.meeting_files(rows)
    assert [i[0] for i in items] == [
        "fomcropa19690812.pdf",
        "fomcropa19690909.pdf",
        "fomcropa19691007.pdf",
    ]
    rel = fr.date_rule_derived(items)
    assert rel["fomcropa19690909.pdf"] == date(1970, 1, 5)  # the later neighbour bound
    assert rel["fomcropa19690812.pdf"] == date(1969, 11, 10)


def _rec(f: str, meet: date, rel: date, unit: bool = True, combined: bool = False) -> Any:
    u = fr.Unit("Inflation rose. " * 10, 20, "paragraph", "primary", True) if unit else None
    return fr.Record(f, meet, rel, "printed", combined, 0, u, 1, 0)


def test_release_latest_and_events() -> None:
    d0 = date(1970, 1, 2)
    days = [d0 + timedelta(days=i) for i in range(400) if (d0 + timedelta(days=i)).weekday() < 5]
    recs = [
        _rec("a", date(1970, 1, 5), date(1970, 3, 2)),
        _rec("b", date(1970, 2, 5), date(1970, 4, 6)),
        _rec("c", date(1970, 3, 5), date(1970, 4, 6), unit=False),
        _rec("d", date(1970, 4, 5), date(1970, 5, 4), unit=False),  # a release with no text
        _rec("e", date(1970, 5, 5), date(1970, 7, 4)),  # a Saturday: day 0 moves to Monday
    ]
    rels = fr.releases(recs)
    assert [len(r.records) for r in rels] == [1, 2, 1, 1]
    assert rels[1].latest is recs[1] and rels[2].latest is None
    data = fr.Data(days, {d: i for i, d in enumerate(days)}, *(np.zeros((2, len(days))),) * 3, None)
    dz = fr.build_design(recs, data)
    assert len(dz.events) == 2 and dz.moved == 1
    assert days[dz.events[1].pos] == date(1970, 7, 6)
    assert dz.events[1].n_records == 1 and dz.events[0].n_records == 2


def test_day0_and_overlaps_and_forward_shifts() -> None:
    days = [date(2000, 1, 3) + timedelta(days=i) for i in range(10)]
    assert fr.day0(days, date(2000, 1, 1)) == 0
    assert fr.day0(days, date(2000, 1, 5)) == 2
    assert fr.day0(days, date(2001, 1, 1)) is None
    assert fr.overlaps([0, 18, 60]) == 1  # window 2..20 meets window 20..38
    assert fr.overlaps([0, 19, 60]) == 0
    assert all(k > fr.W1 for k in fr.SHIFTS) and len(fr.SHIFTS) == 40
    ev = [(10, 1.0), (40, -1.0)]
    out = fr.shifted_pairs(ev, 21, [10, 40], 200)
    assert out == [(31, 1.0), (61, -1.0)]
    # 10 + 29 = 39 is within 2 sessions of the true day 0 at 40: dropped; 69 is kept
    assert fr.shifted_pairs(ev, 29, [10, 40], 200) == [(69, -1.0)]
    assert fr.shifted_pairs(ev, 29, [10, 40], 60) == []  # 69 + 20 is past the loaded sessions


def test_weekday_pairs_keep_dose_weekday_and_distance() -> None:
    days: list[date] = []
    d = date(1980, 1, 1)
    while len(days) < 600:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    ev = [(50, 0.5), (200, -0.3)]
    draws, short = fr.weekday_pairs(ev, days, [50, 200])
    assert len(draws) == fr.N_R and short == 0
    for dr in draws:
        assert [x for _, x in dr] == [0.5, -0.3]
        for (p, _), (q, _) in zip(ev, dr, strict=True):
            assert days[q].weekday() == days[p].weekday() and days[q].year == days[p].year
            assert min(abs(q - 50), abs(q - 200)) >= fr.NEAR_R


def test_nw_t_with_zero_lags_is_hc0_scaled() -> None:
    rng = np.random.default_rng(0)
    x = rng.normal(size=200)
    y = 0.3 * x + rng.normal(size=200)
    b0, t0, n0 = fr.nw_t(y, x, 0)
    b1, t1, _ = ps.ols_hc1(y, x)
    assert n0 == 200 and abs(b0 - b1) < 1e-12 and abs(t0 - t1) < 1e-9


def test_all_cached_records_rejoin_as_policycal1() -> None:
    try:
        root = pc.cache_root()
    except FileNotFoundError:
        pytest.skip("no local cache config")
    if not (root / pc.OUT_PIN / "layout").exists():
        pytest.skip("text layers not cached")
    import csv

    vocab = fr.vocab0(root)
    with pc.CALENDAR.open() as fh:
        items = fr.meeting_files(list(csv.DictReader(fh)))
    assert len(items) == 269
    for f, _, _, _ in items:
        t = pc.load_text(f, root)
        ref = pc.rejoin(t, vocab)
        lines, joined = fr.rejoin_lines(t, vocab)
        assert joined == list(ref.joined)
        assert pc.tokens("\n".join(ln.text for ln in lines)) == pc.layer_tokens(ref)
