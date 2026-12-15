"""Offline tests for the record's counting script (lane ledger-consistency-1,
`research/lib/ledgerconsistency1.py`). Synthetic gate-null texts, plus one check on the real file:
the mechanical recount is never below its latest stated count."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
lc: Any = importlib.import_module("ledgerconsistency1")

HEADER = (
    "| Gate (run, branch) | Placebos | Backward shift? | True statistic | Could the verdict flip? |\n"  # noqa: E501
    "|---|---|---|---|---|\n"
)


def table(n: int, passes: tuple[int, ...] = ()) -> str:
    rows = []
    for i in range(1, n + 1):
        stat = "t +3.1, rank 1: **pass (kill-only)**" if i in passes else "t +0.2"
        rows.append(f"| W{i} `idea-{i}` (wide-{i}) | shifts | no | {stat} | no |")
    return HEADER + "\n".join(rows) + "\n"


def synthetic() -> str:
    """28 anchor rows (W1..W28, W3 passed) and R3, then four later gates in count sections."""
    rows = table(28, passes=(3,)).rstrip("\n").split("\n")
    rows.insert(
        5, "| R3, replication of W3 (wide-3, `cards/wide-3b.md`) | shifts | no | t +0.1 | no |"
    )
    # 29 table rows; the anchor is the first 28 of them
    return (
        "# Gate null\n\n## Method change\n\n" + "\n".join(rows) + "\n\nW42 is unused.\n\n"
        "## Count after W30 and W31 (wide-30, 2026-12-01; W30 new, W31 under W30's mechanism, "
        "lead's call)\n\n"
        "W30 `a` **fails**: t +0.1. W31 `b` **fails**: t -0.2.\n\n"
        "## Count after W32 (wide-31, 2026-12-01; counted under W5's mechanism)\n\n"
        "## Count after W32 (wide-31, 2026-12-01; on main after W31)\n\n"
        "W32 `c` **passes kill-only**: t +2.9, rank 1.\n\n"
        "## Count after R32 (r32-1, 2026-12-02; replication of W32)\n\n"
        "R32 **fails**: t +0.3. **W32 is dead.**\n"
    )


def test_gates_come_from_the_table_and_the_count_headings() -> None:
    gs = lc.gates(synthetic())
    keys = [g.key for g in gs]
    assert keys[:5] == ["W1", "W2", "W3", "R3", "W4"]
    assert keys[-4:] == ["W30", "W31", "W32", "R32"]
    assert len(gs) == 33  # 29 table rows + 4 later gates; the duplicate W32 heading is one gate
    assert "W42" not in keys  # an unused id has no row and no heading
    assert gs[3].cards == ["cards/wide-3b.md"]


def test_recount_from_the_anchor() -> None:
    counts, calls = lc.recount(synthetic())
    # anchor 101 mechanisms / 29 tested / 28 gates (rows W1..W27 and R3 sorted in file order);
    # after it: W28 (table, new), W30 new, W31 under, W32 under (its first heading), R32 under
    assert dict(calls) == {
        "W28": "new",
        "W30": "new",
        "W31": "under",
        "W32": "under",
        "R32": "under",
    }
    assert counts.gates == 33
    assert counts.mechanisms == 101 + 2
    assert counts.tested == 29
    assert (
        counts.kill_only == 2
    )  # W3 in the table, W32 in its section (the empty heading is merged)


def test_lead_calls_in_the_recount_table_win_and_strategy_steps_count() -> None:
    text = synthetic().replace(
        "## Count after W30",
        "## Current counts\n\n"
        "| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |\n"  # noqa: E501
        "|---|---|---|---:|---:|---:|\n"
        "| anchor | #1 | after W28 | 102 | 29 | 29 |\n"
        "| W31 | #2 | new mechanism (lead's call; card: under) | 103 | 29 | 30 |\n"
        "| BAB | #3 | new mechanism, tested by a strategy; no gate | 104 | 30 | 30 |\n\n"
        "## Count after W30",
    )
    counts, calls = lc.recount(text)
    assert dict(calls)["W31"] == "new"
    assert counts.tested == 30
    assert counts.mechanisms == 101 + 3 + 1  # W28, W30, W31 new; BAB by a strategy


def test_classify_wordings() -> None:
    text = (
        HEADER + "| W1 `a` (wide-1) | s | no | t 0 | no |\n\n"
        "## Count after W86 and W87 (wide-53, 2026; W86 and W87 under W22's mechanism, lead's call)\n\n"  # noqa: E501
        "## Count after W82 and W83 (wide-51, 2026; two new mechanisms by the card's call)\n\n"
        "## Count after W43 and W18 (wide-26, 2026)\n\nOne more mechanism (W43; W18 was\n"
        "counted since wide-8).\n\n"
        "## Count after W41n (w41-neg-1, 2026)\n\n"
    )
    gs = {g.key: g for g in lc.gates(text)}
    calls = {k: lc.classify(g, text, []) for k, g in gs.items()}
    assert calls["W86"] == calls["W87"] == "under"
    assert calls["W82"] == calls["W83"] == "new"
    assert calls["W43"] == "new" and calls["W18"] == "under"
    assert calls["W41n"] == "under"


def test_verdict_words() -> None:
    assert lc.first_verdict("W99 `x` **passes kill-only**: t +2.7; W100 **fails**", "W99") == "pass"
    assert (
        lc.first_verdict("W99 `x` **passes kill-only**: t +2.7; W100 **fails**", "W100") == "fail"
    )
    assert lc.first_verdict("W105 `x` ... **Fails**: b +0.01", "W105") == "fail"
    assert lc.first_verdict("no mention here", "W1") == ""
    row = "| 2026-12-08 05:34 | n | W111, n-1: t +2.41: PASS (kill-only); EMV fails F2 | note | train | - | - | - | - | - | - |"  # noqa: E501
    assert lc.tries_verdict(row) == "pass"  # the first upper-case word decides, not a later cell
    assert lc.record_verdict("W108 `s`: t +0.02; dead. " + "x" * 300 + " passes", "W108") == "fail"


def test_tries_rows_duplicates_and_gate_rows() -> None:
    line = "| 2026-12-08 00:47 | idea | W105, lane-1 (run): t +0.00: FAIL | note | train | - | - | - | - | - | - |"  # noqa: E501
    shown = "| 2026-12-08 00:48 | idea | W105 shown: cell t +0.6 | robustness | train | - | - | - | - | - | - |"  # noqa: E501
    other = "| 2026-12-08 00:49 | idea | W1050 is not W105 | note | train | - | - | - | - | - | - |"
    text = "\n".join(["# Tries", line, shown, line, other, line])
    rows = lc.tries_rows(text)
    assert [i for i, _ in lc.gate_rows(rows, "W105")] == [2, 4, 6]
    assert lc.duplicate_lines(text) == [(line, [2, 4, 6])]
    named = lc.name_rows(rows, "idea")
    assert [i for i, _ in named] == [2, 4, 5, 6]  # the shown robustness cell is not a gate row


def test_headings_entries_and_links(tmp_path: Path) -> None:
    gn = "## A\n\n## Count after W5 (x, 1)\n\n## Count after W5 (x, 2)\n\nbody\n\n## A\n"
    assert lc.empty_sections(gn) == [(1, "## A"), (3, "## Count after W5 (x, 1)")]
    assert lc.same_gate_headings(gn) == [("W5", [3, 5])]
    assert lc.duplicate_headings(gn) == [("## A", [1, 9])]
    entry = "- DONE lane-1: " + "a long enough entry text " * 4 + "\n  - WIDER: more"
    steps = f"# Next\n\n{entry}\n\n- DONE other: short\n\n{entry}\n"
    assert lc.duplicate_entries(steps) == [(entry, [3, 8])]
    (tmp_path / "cards").mkdir()
    (tmp_path / "cards" / "ok.md").write_text("x")
    md = tmp_path / "rec.md"
    md.write_text("[a](cards/ok.md) [b](cards/missing.md#s) [c](https://x.org/y) [d](#top)")
    assert lc.broken_links(md, tmp_path) == ["cards/missing.md#s"]


def test_gates_from_an_appended_step_table_and_unlisted_gates() -> None:
    step_table = (
        "| Step | PR (lane) | Classification (lead's call) | Mechanisms | Tested by a strategy | Gates |\n"  # noqa: E501
        "|---|---|---|---:|---:|---:|\n"
    )
    text = (
        synthetic()
        + "\n"
        + step_table
        + "| R32b | #9 (r32b-1) | replication: one gate, no mechanism; clean kill | 103 | 29 | 35 |\n"  # noqa: E501
    )
    gs = {g.key: g for g in lc.gates(text)}
    assert gs["R32b"].source == "step" and gs["R32b"].lane == "r32b-1"
    assert lc.gate_null_verdict(gs["R32b"]) == "fail"
    counts, calls = lc.recount(text)
    assert dict(calls)["R32b"] == "under" and counts.gates == 34
    tries = "\n".join(
        [
            "| 2026-12-08 17:02 | x | W33 x (lead's call: new) | screen | train | - | - | - | - | - | - |",  # noqa: E501
            "| 2026-12-08 17:03 | x | W33 shown: t +1 | note | train | - | - | - | - | - | - |",
            "| 2026-12-08 17:04 | y | R7 bonds only: IR +0.4 | robustness | train | - | - | - | - | - | - |",  # noqa: E501
            "| 2026-12-08 17:05 | z | W30 again | note | train | - | - | - | - | - | - |",
        ]
    )
    assert lc.unlisted_gates(text, "# Tries\n" + tries) == [("W33", 2)]
    # a later gate appended as its own one-row verdict table under a "## W<n>" heading
    text += (
        "\n## W33 `m` (m-1)\n\n"
        + HEADER
        + "| W33 `m` (m-1; counted under W5's mechanism) | s | no | t 0 | no |\n"
    )  # noqa: E501
    counts, calls = lc.recount(text)
    assert dict(calls)["W33"] == "under" and counts.gates == 35
    assert lc.unlisted_gates(text, "# Tries\n" + tries) == []


def test_the_real_record_recount_is_a_tool_not_a_gate() -> None:
    """Gate PRs may land with only a gate row and leave the count section to a summary lane, so
    the recount may run ahead of the last stated count; it must never fall behind it."""
    text = (LIB.parent / "gate-null.md").read_text(encoding="utf-8")
    counts, _ = lc.recount(text)
    m, t, g = lc.stated_counts(text)[-1]
    diff = (counts.mechanisms - m, counts.tested - t, counts.gates - g)
    print("recount - last stated (mechanisms, tested, gates):", diff)
    assert min(diff) >= 0


# ---------------------------------------------------------------- gate ids in tries rows (lane
# ledger-consistency-2): built from the real rows on main, which are frozen (append-only).

TRIES = LIB.parent / "tries.md"
GATE_NULL = LIB.parent / "gate-null.md"


def real_row(time: str, idea: str, start: str) -> str:
    """The Variant cell of the one real tries.md row with this time, idea and Variant start."""
    hits = [
        c[2]
        for _, _, c in lc.tries_rows(TRIES.read_text(encoding="utf-8"))
        if len(c) > 2 and c[0] == time and c[1] == idea and c[2].startswith(start)
    ]
    assert len(hits) == 1, (time, idea, start, len(hits))
    return str(hits[0])


def test_gate_ids_in_the_house_formats_of_real_rows() -> None:
    cases = [
        # leading id
        ("2026-12-08 22:26", "news-pessimism-day", "W123 (", "W123"),
        ("2026-12-08 05:34", "news-uncertainty", "W111, ", "W111"),
        ("2026-12-08 00:50", "money-growth", "R106, ", "R106"),
        ("2026-12-08 22:16", "tally-7", "methods note", None),
        # the word gate, then the id
        ("2026-12-08 16:53", "survey-mfg", "gate W113 ", "W113"),
        # card label, then the id as the first token of the parenthesis (summary-30's misses)
        ("2026-12-08 22:07", "partisan-xc", "PX1 (W121, ", "W121"),
        ("2026-12-08 22:06", "tankan-xc", "TK1 (W122, ", "W122"),
        # card label, parenthesis without the gate's own id: no id (W114 would be wrong)
        ("2026-12-08 17:25", "ec-industry", "EI1 (W number", None),
        # suffixed run names and shown cells are not a gate's id
        ("2026-12-08 16:53", "money-growth", "R106-AK, ", None),
        ("2026-12-08 22:02", "tankan-xc", "pick note", None),
    ]
    for time, idea, start, want in cases:
        assert lc.row_gate_id(real_row(time, idea, start)) == want, (time, idea, start)
    assert lc.row_gate_id("W44 shown: dose in levels") is None
    assert lc.row_gate_id("`W80` `output-variability`, wide-49") == "W80"
    assert lc.row_gate_id("R32 replication of W32: 10-year yield") == "R32"  # one id: the first


def test_every_parsed_id_is_a_gate_and_every_gate_has_a_row() -> None:
    """Each real row parses to at most one id, and that id is a gate in gate-null.md; each gate
    has a row carrying its id, except the frozen rows listed here (logged before the id
    convention: by the idea's name, under a renumbered id, or under a suffixed run name)."""
    gate_null = GATE_NULL.read_text(encoding="utf-8")
    rows = lc.tries_rows(TRIES.read_text(encoding="utf-8"))
    keys = [g.key for g in lc.gates(gate_null)]
    parsed = {lc.row_gate_id(c[2]) for _, _, c in rows if len(c) > 3 and c[3] != "robustness"}
    assert parsed - {None} <= set(keys)
    no_row = [k for k in keys if not lc.gate_rows(rows, k)]
    frozen = [
        *("ann-1", "critical-slowing", "seasonal-20y", "weather-1", "weather-2"),  # labels
        *("W3", "W12", "W13", "W14", "W15", "W16", "W17", "W19"),  # by the idea's name
        *("W20", "W21", "W22", "W23", "W24", "W25", "W26", "W27", "W28", "W29", "W30", "W31"),
        "W35",  # logged as wide-21's W34 and renumbered at merge (renumber note, 2026-11-25)
        "R106b",  # logged as "R106-AK, money-asknown-1"
    ]
    assert sorted(no_row) == sorted(frozen)


def test_label_rows_are_no_longer_missed() -> None:
    """summary-30: W121 and W122 had tries rows (PX1, TK1) but no gate-null entry, and the
    check did not list them. On gate-null.md cut before W121's entry they are listed now."""
    gate_null = GATE_NULL.read_text(encoding="utf-8")
    cut = gate_null[: gate_null.index("## W121 `partisan-xc`")]
    unlisted = lc.unlisted_gates(cut, TRIES.read_text(encoding="utf-8"))
    # R123 (news-pessimism-rep-1), W125 (invest-rate-xc-1) and W126 (policy-rate-xc-1) have a
    # tries row and their gate-null entry after the cut; so do W127 (turnover-xc-2) and W128
    # (top-share-xc-2), W132 (drought-uk-short-1-step2) and W133 (cabinet-uk-short-1-step2)
    unlisted_ids = [k for k, _ in unlisted]
    assert unlisted_ids == [
        *("W121", "W122", "W123", "R123", "W125", "W126", "W127", "W128", "W132", "W133")
    ]


def test_real_rows_that_look_like_gate_rows_without_an_id() -> None:
    """Frozen rows before the cut-off that look like a gate row but carry no parseable id."""
    tries = TRIES.read_text(encoding="utf-8")
    got = [v[:41] for _, v in lc.unparsed_gate_rows(tries)]
    assert got == ["EI1 (W number by the lead; proposed under"]  # W117's row (ec-industry-1)


def test_new_gate_rows_carry_their_gate_id() -> None:
    """Rows appended after the cut-off (the last row on main on 2026-12-09) that look like a
    gate's own row must carry the gate id where the check reads it."""
    tries = TRIES.read_text(encoding="utf-8")
    bad = lc.unparsed_gate_rows(tries, after=lc.cutoff_line(tries))
    assert not bad, (
        "tries.md rows after the cut-off look like gate rows but carry no parseable gate id; "
        "start the Variant cell with the gate id ('W130 (card label ...', 'R130, lane-1 ...') "
        "or put it first in the label's parenthesis ('AB1 (W130, card label ...'); if the row "
        "is not a gate's row, say 'not a gate' in it. Rows: "
        + "; ".join(f"line {i}: {v[:80]}" for i, v in bad)
    )


def test_new_row_check_on_synthetic_rows() -> None:
    def row(t: str, variant: str, kind: str = "note") -> str:
        return f"| 2026-12-09 {t} | idea | {variant} | {kind} | train | - | - | - | - | - | - |"

    cutoff = ("2026-12-09 10:00", "idea", "W1 (")
    lines = [
        "# Tries",
        row("09:00", "XY1 (W number by the lead; under W5's mechanism): t +0.1"),  # before
        row("10:00", "W1 (card label W-new): t 0"),
        row("10:01", "AB1 (W130, card label W-new; +1 gate): t 0"),  # parses
        row("10:02", "W131 (card label W-new; number given by the lead): t 0"),  # parses
        row("10:03", "CD1 (card label W-new; +1 gate), lane-2: t 0"),  # claims, no id
        row("10:04", "EF1 (proposed under W114's mechanism): t 0"),  # label paren, late id
        row("10:05", "count note (not a try): +1 gate after W130"),  # disclaimer
        row("10:06", "CD1 (card label W-new; +1 gate): shown cell", "robustness"),  # kind
    ]
    text = "\n".join(lines)
    after = lc.cutoff_line(text, cutoff)
    assert after == 3
    assert [i for i, _ in lc.unparsed_gate_rows(text, after)] == [6, 7]
    assert [i for i, _ in lc.unparsed_gate_rows(text)] == [2, 6, 7]
    # the W104-W111 house style without its leading id is flagged too
    late = row("10:07", "insider-tell-2 (card: new mechanism; reviewer option W46's): t 1")
    assert [i for i, _ in lc.unparsed_gate_rows(text + "\n" + late, after)] == [6, 7, 10]
    try:
        lc.cutoff_line(text + "\n" + lines[2], cutoff)
    except ValueError as e:
        assert "2 times" in str(e)
    else:
        raise AssertionError("a duplicated cut-off row must be refused")


def test_table_pass_wordings() -> None:
    text = (
        HEADER + "| W1 `a` (wide-1) | s | no | t +2.1, rank 1: **pass (kill-only)** | no |\n"
        "| W2 `b` (b-1) | s | no | b -8 bp, t -2.11, rank 2 of 41: kill-only PASS, unreplicated | yes |\n"  # noqa: E501
        "| W3 `c` (c-1) | s | no | t +0.4, rank 20 | no |\n"
    )
    assert [lc.gate_null_verdict(g) for g in lc.gates(text)] == ["pass", "pass", "fail"]
