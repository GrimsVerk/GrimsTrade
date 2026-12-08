"""Offline tests for research/lib/policycal1.py (lane policy-calendar-1): the Record of Policy
Actions release calendar and the text-layer checks. Synthetic pages and texts only."""

from __future__ import annotations

import csv
import importlib
import sys
from datetime import date
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
pc: Any = importlib.import_module("policycal1")


def test_month_names_tolerate_ocr_and_abbreviations() -> None:
    assert pc.month_number("Arpil") == 4  # one swap
    assert pc.month_number("Sept.") == 9
    assert pc.month_number("June") == 6 and pc.month_number("July") == 7
    assert pc.month_number("Ma") is None
    assert pc.month_number("Policy") is None


def test_find_dates_reads_period_and_line_break() -> None:
    ds = [d for _, d in pc.find_dates("For Use at 4:00 p.m. January 20. 1978 and May 3,\n 1979")]
    assert ds == [date(1978, 1, 20), date(1979, 5, 3)]


def test_bracketed_corrections_are_applied() -> None:
    out, fixed = pc.apply_corrections("For Use at 4:30 p.m. Arpil 3, [April] 1987")
    assert fixed and "April 3, 1987" in out
    out, fixed = pc.apply_corrections("at its meeting on January 11[16], 1972.")
    assert fixed and "January 16, 1972" in out
    assert pc.apply_corrections("March 29, 1985")[1] is False


def test_phrase_dates_take_range_end_and_following_year() -> None:
    assert pc.phrase_dates("November 25 and December 16-17, 1969") == [
        date(1969, 11, 25),
        date(1969, 12, 17),
    ]
    assert pc.phrase_dates("December 16, 1969 and January 15, 1970") == [
        date(1969, 12, 16),
        date(1970, 1, 15),
    ]


COVER_1985 = """FEDERAL RESERVE press release
      For Use at 4:30 p.m.                                March 29, 1985
                   The Federal Reserve Board and the Federal Open Market
      Committee today released the attached record of policy actions
      taken by the Federal Open Market Committee at its meeting on
      February 12-13, 1985.
      Attachment
                         RECORD OF POLICY ACTIONS
                  OF THE FEDERAL OPEN MARKET COMMITTEE
                       Meeting held on February 12-13, 1985
"""

COVER_UNDATED = """FEDERAL RESERVE press release
For immediate release
          The Board of Governors of the Federal Reserve System and
the Federal Open Market Committee today released the attached
record of policy actions taken by the Federal Open Market Committee
at its meeting on September 9, 1969.
                        RECORD OF POLICY ACTIONS
"""


def test_parse_cover_release_time_and_meeting() -> None:
    cv = pc.parse_cover(COVER_1985)
    assert cv.release == date(1985, 3, 29)
    assert cv.release_time == "16:30"
    assert cv.meetings == (date(1985, 2, 13),)
    # the lower-case "record of policy actions" in the release text does not cut the cover
    assert cv.release_basis == "release line"


def test_parse_cover_without_printed_date() -> None:
    cv = pc.parse_cover(COVER_UNDATED)
    assert cv.release is None and cv.release_time == "-"
    assert cv.meetings == (date(1969, 9, 9),)


def test_header_dates() -> None:
    assert pc.header_dates("June 30-July 1 Meeting - 1982") == (date(1982, 6, 30), date(1982, 7, 1))
    assert pc.header_dates("October 21, 22, and 30  Conference Calls - 1987") == (
        date(1987, 10, 21),
        date(1987, 10, 30),
    )


def _page(blocks: list[tuple[str, str]]) -> str:
    return "".join(f"<h5>{t}</h5><div>{body}</div>" for t, body in blocks)


def _link(d: str) -> str:
    href = f"/monetarypolicy/files/fomcropa{d}.pdf"
    return f'<p><a href="{href}">Record of Policy Actions (1 KB PDF)</a></p>'


def _cover(release: str, meeting: str, time: str = "For Use at 4:10 p.m.") -> str:
    return (
        f"FEDERAL RESERVE press release\n{time}    {release}\n"
        "Committee today released the attached record of policy actions\n"
        f"taken by the Committee at its meeting on\n{meeting}.\n"
        "RECORD OF POLICY ACTIONS\nThe information reviewed at this meeting suggests"
        " that infla\ntionary pressures rose.\nVotes for this action: A.\n"
    )


def _fixture(root: Path) -> None:
    pages = root / pc.IW1_PIN / "pages"
    pages.mkdir(parents=True)
    for y in range(pc.FIRST_YEAR, pc.LAST_YEAR + 1):
        (pages / f"{y}.htm").write_text("")
    (pages / "1972.htm").write_text(
        _page(
            [
                ("January 11 Meeting - 1972", _link("19720111")),
                ("April 17 Meeting - 1972", "<p>Agenda</p>"),
                ("April 18 Meeting - 1972", _link("19720418")),
            ]
        )
    )
    (pages / "1973.htm").write_text(_page([("January 16 Meeting - 1973", _link("19730116"))]))
    (pages / "1980.htm").write_text(
        _page(
            [
                ("November 18 Meeting - 1980", _link("19801118")),
                (
                    "December 5 Conference Call - 1980",
                    "<P>Record of Policy Actions: see November 18, 1980&nbsp;Record</P>",
                ),
                ("December 12 Conference Call - 1980", "<p>Minutes of Actions</p>"),
                ("December 19 Meeting - 1980", _link("19801219")),
            ]
        )
    )
    lay = root / pc.OUT_PIN / "layout"
    lay.mkdir(parents=True)
    (lay / "fomcropa19720111.txt").write_text(
        _cover("April 10, 1972", "January 11, 1972", "For immediate release")
    )
    # undated cover naming two meetings
    (lay / "fomcropa19720418.txt").write_text(
        "press release\nFor immediate release\nreleased the attached records of policy actions"
        " taken at its meetings of April 17 and April 18, 1972.\nRECORD OF POLICY ACTIONS\n"
    )
    # a cover scanned from another Record: printed date before this meeting
    (lay / "fomcropa19730116.txt").write_text(
        _cover("April 10, 1972", "January 11[16], 1972", "For immediate release")
    )
    (lay / "fomcropa19801118.txt").write_text(_cover("December 22, 1980", "November 18, 1980"))
    (lay / "fomcropa19801219.txt").write_text(_cover("February 6, 1981", "December 18-19, 1980"))


def test_build_calendar_evidence_types(tmp_path: Path) -> None:
    _fixture(tmp_path)
    rows = {(r.meeting.last, r.meeting.kind): r for r in pc.build(tmp_path)}
    jan72 = rows[(date(1972, 1, 11), "meeting")]
    assert jan72.release == date(1972, 4, 10)
    assert jan72.evidence == "printed: Board press release on the Record"
    assert jan72.release_time == "-"
    # undated cover: the 90-day rule, marked rule-derived, with the printed neighbours as bounds
    apr18 = rows[(date(1972, 4, 18), "meeting")]
    assert apr18.evidence == "rule-derived" and apr18.release == date(1972, 7, 17)
    assert any("neighbouring printed releases 1972-04-10 .. 1980-12-22" in n for n in apr18.notes)
    # a meeting with no year-page link, named on a cover, inherits that Record's date
    apr17 = rows[(date(1972, 4, 17), "meeting")]
    assert apr17.record_file == "fomcropa19720418.pdf" and apr17.evidence == "rule-derived"
    # a cover dated before its own meeting is not used
    jan73 = rows[(date(1973, 1, 16), "meeting")]
    assert jan73.evidence == "rule-derived" and jan73.release == date(1973, 4, 16)
    assert any("another Record's" in n for n in jan73.notes)
    # a call whose actions sit in an earlier Record (year-page "see" link)
    dec5 = rows[(date(1980, 12, 5), "conference call")]
    assert dec5.release == date(1980, 12, 22) and dec5.release_time == "16:10"
    assert dec5.evidence == "printed: release of the Record that holds this call"
    dec12 = rows[(date(1980, 12, 12), "conference call")]
    assert dec12.evidence == "no record listed" and dec12.release is None


def test_rule_dates_per_regime() -> None:
    assert pc.rule_date(date(1970, 1, 13), None) == date(1970, 4, 13)
    assert pc.rule_date(date(1975, 3, 18), None) == date(1975, 5, 2)
    assert pc.rule_date(date(1976, 4, 20), date(1976, 5, 18)) == date(1976, 5, 21)
    assert pc.rule_date(date(1985, 2, 13), None) is None


def test_written_calendar_has_digests(tmp_path: Path) -> None:
    _fixture(tmp_path)
    out = tmp_path / "cal.csv"
    pc.write_calendar(pc.build(tmp_path), out, {"fomcropa19801118.pdf": "ab" * 32})
    rows = list(csv.DictReader(out.open()))
    assert set(pc.COLUMNS) == set(rows[0])
    by = {(r["meeting_date"], r["kind"]): r for r in rows}
    assert by[("1980-11-18", "meeting")]["sha256"] == "ab" * 32
    assert by[("1980-11-18", "meeting")]["lag_days"] == "34"


def test_rejoin_line_break_splits() -> None:
    vocab = {"inflationary", "pressures", "rose", "the", "rate"}
    lay = pc.rejoin("infla\ntionary pressures rose\nthe\nrate", vocab)
    assert lay.joined == ("inflationary",)
    assert pc.layer_tokens(lay) == ["inflationary", "pressures", "rose", "the", "rate"]


def test_corpus_vocab_drops_line_edge_fragments() -> None:
    lays = [pc.Layer((("tion", "the", "x", "y"), ("a1", "repo", "tion")), ()) for _ in range(5)]
    v = pc.corpus_vocab(lays, min_docs=5)
    assert "x" in v and "repo" in v and "tion" not in v


def test_name_vocab_and_directive() -> None:
    texts = ["Messrs. Volcker and Coldwell voted"] * 3
    assert {"volcker", "coldwell", "messrs"} <= pc.name_vocab(texts)
    assert "voted" not in pc.name_vocab(texts)
    assert pc.has_directive(_cover("May 1, 1980", "March 18, 1980"))
    assert not pc.has_directive("The information reviewed at this meeting suggests growth.")
