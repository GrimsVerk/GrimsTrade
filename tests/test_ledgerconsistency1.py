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
