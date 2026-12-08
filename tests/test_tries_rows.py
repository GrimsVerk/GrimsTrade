"""Every row of `research/tries.md` has the table's eleven cells (Lane queue 5 (h)).

The register and the daily count split a row at every `|`. A literal `|` inside a cell
(`|t| < 1.3`, `|mean exp(i theta)|`) therefore splits the cell, and every later cell is read a
column off per bar: the Kind, Period and Sharpe of such a row are wrong in
`research/register/tries.jsonl`. Sixteen rows of 2026-12-02 (fifteen notes and one screen) were
logged that way before this test existed. Rows are never edited, so they stay as logged and are
listed below by the hash part of their register id; none has a Sharpe, so the count N and the bar
are unaffected.

The test reads the working tree's `research/tries.md` only. The register also holds fourteen
misshapen rows that are not in that file (panel-tdrop-1, stamped 2026-12-02 22:30); the test does
not see them.

In a new row write `abs(t)` (or words) instead of `|t|`. A backslash does not help: the parsers
split `\\|` too. If a misshapen row has already been pushed, do not edit it: add its id here with
the reason.
"""

from __future__ import annotations

from pathlib import Path

from grimstrade import register

ROOT = Path(__file__).resolve().parents[1]
TRIES = ROOT / register.TRIES_MD

GOOD = "| 2026-11-12 01:46 | baselines | bh-spy | baseline | train | 1994-02-01 | 2025-11-09 | 0.63 | +2395.7% | 55.2% | 0.01 |"  # noqa: E501

# Hash part of the register id (first 16 hex digits of the stripped line's SHA-256) of each
# misshapen row that was pushed before this test, with the text that holds the `|`.
LOGGED_MISSHAPEN: dict[str, str] = {
    "07292d37170ff6ea": "news-pessimism-day-1 pick note: one extra `-` cell (twelve cells)",
    "286209d1c6895130": "cycle-sync W62 (wide-36): `|mean exp(i theta)|` and `|t| < 1.3`",
    "3973c59b83195fde": "panel-tdrop-1 W53: `|t_true|/2`",
    "30ee389bcd79b510": "panel-tdrop-1 W56: `|t_true|/2`",
    "f895260cbcd2c2b6": "panel-tdrop-1 W57: `|t_true|/2`",
    "20435348c7f1336c": "panel-tdrop-1 W38: `|t_true|/2`",
    "42efe346e37a9099": "panel-tdrop-1 W41: `|t_true|/2`",
    "883a3bf4d26e5751": "panel-tdrop-1 W55: `|t_true|/2`",
    "3083c4a848403044": "panel-tdrop-1 W41n: `|t_true|/2`",
    "bdd767d7df2ce9bf": "panel-tdrop-1 W54: `|t_true|/2`",
    "edfac250cc4d3f24": "panel-tdrop-1 R53: `|t_true|/2`",
    "6c36c901606d1245": "panel-tdrop-1 W63: `|t_true|/2`",
    "9295481de90050ef": "panel-tdrop-1 W64: `|t_true|/2`",
    "a105ecec8f241cae": "panel-tdrop-1 W50: `|t_true|/2`",
    "cbdd95993d9273e9": "panel-tdrop-1 W59: `|t_true|/2`",
    "5907819b2c99496f": "panel-tdrop-1 W39: `|t_true|/2` and `largest |t|`",
    "f94cae031a7bab3f": "panel-dk-size-1 post hoc note: `|t|` beyond the S null's 95% quantile",
}


def data_rows() -> list[tuple[int, str]]:
    """(line number, stripped line) of each table line but the header and its separator. Wider
    than the register's `| 20` rows: the daily count (`ledger._table_rows`) reads any line that
    starts with `|` once stripped, so an indented row or one without the space counts too."""
    out = []
    for n, raw in enumerate(TRIES.read_text().splitlines(), 1):
        line = raw.strip()
        if not line.startswith("|") or line.startswith("| UTC time"):
            continue
        if all(c and set(c) <= set("-: ") for c in register.cells(line)):
            continue  # the |---| separator
        out.append((n, line))
    return out


def test_a_pipe_inside_a_cell_makes_the_row_misshapen() -> None:
    assert not register.misshapen(GOOD)
    assert register.misshapen(GOOD.replace("bh-spy", "bh-spy, |t| < 1.3"))
    assert register.misshapen(GOOD.replace("bh-spy", "bh-spy, \\|t\\| < 1.3"))  # no escapes
    assert register.misshapen(GOOD.replace(" | 0.01 |", " |"))  # a cell short


def test_the_header_has_the_tables_cell_count() -> None:
    header = next(ln for ln in TRIES.read_text().splitlines() if ln.startswith("| UTC time"))
    assert len(register.cells(header)) == register.COLUMNS
    assert register.cells(header)[7] == "Sharpe"  # the cell `register.parse` reads as the Sharpe


def test_every_row_has_the_tables_cell_count() -> None:
    bad = [
        f"research/tries.md:{n}: {len(register.cells(line))} cells, id {register.line_hash(line)}"
        for n, line in data_rows()
        if register.misshapen(line) and register.line_hash(line) not in LOGGED_MISSHAPEN
    ]
    assert not bad, (
        f"{len(bad)} row(s) do not have {register.COLUMNS} cells (a literal | inside a cell? "
        "write abs(t) or words; if the row is already pushed, list its id in LOGGED_MISSHAPEN "
        "instead of editing it):\n" + "\n".join(bad)
    )


def test_the_listed_rows_are_still_there_and_still_misshapen() -> None:
    by_id = {register.line_hash(line): line for _, line in data_rows()}
    gone = sorted(set(LOGGED_MISSHAPEN) - set(by_id))
    assert not gone, f"listed rows no longer in research/tries.md (rows are never edited): {gone}"
    fine = sorted(i for i in LOGGED_MISSHAPEN if not register.misshapen(by_id[i]))
    assert not fine, f"listed rows that have the right cell count: {fine}"
