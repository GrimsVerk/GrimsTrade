"""Lane ledger-consistency-1: recount the research record's headline counts from its own files,
and list leftovers (duplicates, orphans, broken links). Report-only: reads, never writes.

What it recounts (`research/gate-null.md` is the only input for the counts):

- Gates: every row of the verdict table ("| Gate (run, branch) |", the 79 gates through W79
  and R64, plus the one-row tables later gate PRs append under their own "## W<n>" heading),
  every gate id named in a "## Count after <ids> (...)" heading that is not in a table, and
  every gate id of a recount-1 style step table (R106b). Unused ids never get a row
  or a heading, so they are not counted.
- Mechanisms: from an anchor the record states (summary-6, #191: 101 mechanisms, 29 tested by a
  strategy, 28 gates, the first 28 table rows), +1 for every later gate whose classification is
  "new", +1 for every strategy-only mechanism step of the recount-1 table (a step with no gate id
  that moves "Tested by a strategy"). Classification, first match wins: the recount-1 table
  (lead's calls), the gate's own "Count after" heading, the verdict-table row ("counted under"),
  the section text ("<id> was counted since"); a replication (R..) or a "<id>n" side gate is
  never new; otherwise new.
- Kill-only passes: gates whose own verdict in gate-null.md is a pass (table: "pass
  (kill-only)"; sections: the first verdict word after the gate's id).

A gate's tries.md rows are found by the id the row carries (`row_gate_id`): the Variant cell
starts with the gate id ("W123 (card label ...", "R114, ...", "gate W113 ..."), or with a short
card label whose parenthesis opens with it ("PX1 (W121, ..."; ledger-consistency-2). Rows after
`TRIES_CUTOFF` that look like a gate row must carry the id that way (`unparsed_gate_rows`).

    uv run python -I research/lib/ledgerconsistency1.py      # prints the audit tables

Stdlib only; no data, no statistic.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = ROOT / "research"

GATE_ID = re.compile(r"\b([WR]\d+[a-z]?)\b")  # W41n side gate, R106b second replication
TABLE_HEADER = "| Gate (run, branch) |"
RECOUNT_HEADER = "| Step | PR (lane) | Classification (lead's call) |"
COUNT_HEADING = re.compile(r"^## Count after (?P<ids>[^(]*?)\s*\((?P<paren>.*)\)\s*$")
# Anchor: summary-6's corrected count (#191), the first 28 rows of the verdict table.
ANCHOR = {"mechanisms": 101, "tested": 29, "gates": 28}
# Labels of the table rows that carry no W/R id (first cell's leading word).
EARLY_LABELS = ("ann-1", "critical-slowing", "seasonal-20y", "weather-1", "weather-2")
PASS_WORDS = re.compile(
    r"\*\*pass(?:es)?\b|\bpass(?:es)? (?:the )?kill-only|\bpass \(kill-only\)|\bPASS\b"
    r"|\bkill-only pass\b|\bpass(?:es)? its kill-only"
)
# A verdict-table row's pass: "pass (kill-only)", or "kill-only PASS" (W123's row, #495).
TABLE_PASS = re.compile(r"\bpass \(kill-only\)|\bkill-only PASS\b")
FAIL_WORDS = re.compile(r"\*\*fails\b|\b[Ff]ails\b|\bFAIL\b|\bclean kill\b|\bfailed\b")
# Records also say "dead" or "wrong sign" for a gate that failed.
RECORD_FAIL = re.compile(FAIL_WORDS.pattern + r"|\bdead\b|\bwrong sign\b|\bmiss(?:es|ed)?\b")


@dataclass
class Gate:
    key: str  # W3, R32, W41n, or an early label
    lane: str  # the run named in the table row or the heading
    source: str  # "table" or "section"
    text: str  # the table row, or the heading plus body of its count section
    cards: list[str] = field(default_factory=list)  # card paths named in the row


@dataclass(frozen=True)
class Counts:
    mechanisms: int
    tested: int
    gates: int
    kill_only: int


# ---------------------------------------------------------------- parsing helpers


def cells(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def tables_after(text: str, header: str) -> list[list[str]]:
    """Rows (cells) of every markdown table whose header line starts with `header`, in order
    (later PRs append a fresh table with the same header instead of extending the old one)."""
    lines = text.splitlines()
    rows: list[list[str]] = []
    for i, line in enumerate(lines):
        if line.startswith(header):
            for row in lines[i + 2 :]:
                if not row.startswith("|"):
                    break
                rows.append(cells(row))
    return rows


def row_key(first: str) -> str:
    """The gate a verdict-table row stands for: its leading W/R id, else its early label."""
    s = first.lstrip("`")
    m = re.match(r"([WR]\d+[a-z]?)\b", s)
    if m:
        return m.group(1)
    for label in EARLY_LABELS:
        if s.startswith(label):
            return label
    return s.split()[0].strip("`")


def lane_candidates(first: str) -> list[str]:
    """Run names in a table row's first cell: the first word of each parenthesis, in order."""
    out = [m.strip().strip("`") for m in re.findall(r"\(([^),;]+)", first)]
    return [c for c in out if c and not c.startswith("#")]


def row_lane(first: str, research: Path | None = None) -> str:
    """The run of a verdict-table row: the first parenthesised name with a record file (or the
    first one, without `research`), else the row's own key."""
    cands = lane_candidates(first)
    if research is not None:
        for c in cands:
            if (research / f"{c}.md").exists():
                return c
    return cands[0] if cands else row_key(first)


def gate_name(text: str, key: str) -> str:
    """The backticked short name right after the gate's id ('W80 `output-variability`')."""
    m = re.search(rf"(?<![\w-]){re.escape(key)}(?![\w-]),? `([\w@.-]+)`", text)
    return m.group(1) if m else ""


def sections(text: str) -> list[tuple[str, str]]:
    """(heading, body) for every level-2 section, in file order."""
    out: list[tuple[str, str]] = []
    head, body = "", []  # type: ignore[var-annotated]
    for line in text.splitlines():
        if line.startswith("## "):
            if head:
                out.append((head, "\n".join(body)))
            head, body = line, []
        elif head:
            body.append(line)
    if head:
        out.append((head, "\n".join(body)))
    return out


def heading_ids(heading: str) -> list[str]:
    m = COUNT_HEADING.match(heading)
    return GATE_ID.findall(m.group("ids")) if m else []


def heading_lane(heading: str) -> str:
    m = COUNT_HEADING.match(heading)
    return re.split(r"[,;]", m.group("paren"))[0].strip() if m else ""


# ---------------------------------------------------------------- gates and counts


def gates(gate_null: str, research: Path | None = None) -> list[Gate]:
    """Every gate of the family count, verdict-table rows first, then count-section ids."""
    out: list[Gate] = []
    seen: set[str] = set()
    for c in tables_after(gate_null, TABLE_HEADER):  # later gates append one-row tables
        key = row_key(c[0])
        if key in seen:
            continue
        seen.add(key)
        row = " | ".join(c)
        cards = re.findall(r"cards/[\w.-]+\.md", row)
        out.append(Gate(key, row_lane(c[0], research), "table", row, cards))
    secs = sections(gate_null)
    for heading, _ in secs:
        for gid in heading_ids(heading):
            if gid in seen:
                continue
            seen.add(gid)
            # every section naming this gate (a merge can leave an empty duplicate heading)
            bodies = [b for h, b in secs if gid in heading_ids(h)]
            out.append(
                Gate(gid, heading_lane(heading), "section", heading + "\n" + "\n".join(bodies))
            )
    # gates that landed with only a row in a recount-1 style table (no count section yet)
    for s in recount_steps(gate_null):
        if s["step"] in seen or not GATE_ID.fullmatch(s["step"]):
            continue
        seen.add(s["step"])
        lane = lane_candidates(s.get("pr", ""))
        out.append(Gate(s["step"], lane[0] if lane else "", "step", " | ".join(s.values())))
    return out


def recount_steps(gate_null: str) -> list[dict[str, str]]:
    keys = ("step", "pr", "classification", "mechanisms", "tested", "gates")
    return [dict(zip(keys, c, strict=False)) for c in tables_after(gate_null, RECOUNT_HEADER)]


def classify(g: Gate, gate_null: str, steps: list[dict[str, str]]) -> str:
    """'new', 'under' (an existing mechanism) for one gate; see the module docstring."""
    if g.key.startswith("R") or g.key.endswith("n"):
        return "under"
    for s in steps:
        if s["step"] == g.key:
            return "new" if s["classification"].startswith("new") else "under"
    for heading, body in sections(gate_null):
        ids = heading_ids(heading)
        if g.key not in ids:
            continue
        paren = COUNT_HEADING.match(heading).group("paren")  # type: ignore[union-attr]
        k = re.escape(g.key)
        if re.search(rf"\b{k}(?: and [WR]\d+n?)? (?:counted )?under\b", paren):
            return "under"
        if re.search(rf"\b{k} (?:counted )?(?:new|a new mechanism)\b", paren):
            return "new"
        if len(ids) == 1 and "counted under" in paren:
            return "under"
        if re.search(r"\b(?:a|two) new mechanisms?\b", paren):
            return "new"
        if re.search(rf"\b{k}\s+was\s+counted\s+since\b", body):
            return "under"
    if g.source == "table" and "counted under" in g.text.split(" | ")[0]:
        return "under"
    return "new"


def gate_null_verdict(g: Gate) -> str:
    """'pass' or 'fail' as gate-null.md states it for this gate."""
    if g.source == "table":
        rest = " | ".join(g.text.split(" | ")[1:])
        return "pass" if TABLE_PASS.search(rest) else "fail"
    if g.source == "step":
        return first_verdict(g.text, g.key)
    body = g.text.split("\n", 1)[1] if "\n" in g.text else ""
    return first_verdict(body, g.key)


def first_verdict(
    text: str, key: str, window: int | None = None, fail: re.Pattern[str] = FAIL_WORDS
) -> str:
    """The first pass/fail word after the first mention of `key` ('' if none); with `window`,
    only within that many characters, trying each mention in turn."""
    for m in re.finditer(rf"(?<![\w-]){re.escape(key)}(?![\w-])", text):
        tail = text[m.end() :] if window is None else text[m.end() : m.end() + window]
        v = _verdict_in(tail, fail)
        if v or window is None:
            return v
    return ""


def _verdict_in(tail: str, fail: re.Pattern[str] = FAIL_WORDS) -> str:
    p, f = PASS_WORDS.search(tail), fail.search(tail)
    if p and (not f or p.start() < f.start()):
        return "pass"
    return "fail" if f else ""


def recount(gate_null: str) -> tuple[Counts, list[tuple[str, str]]]:
    """The four headline counts from gate-null.md alone, and each gate's classification."""
    gs = gates(gate_null)
    steps = recount_steps(gate_null)
    after = gs[ANCHOR["gates"] :]
    calls = [(g.key, classify(g, gate_null, steps)) for g in after]
    strategy_only = 0
    prev_tested: int | None = None
    for s in steps:
        tested = int(s["tested"]) if s["tested"].isdigit() else None
        if (
            tested is not None
            and prev_tested is not None
            and tested > prev_tested
            and not GATE_ID.fullmatch(s["step"])
        ):
            strategy_only += tested - prev_tested
        prev_tested = tested if tested is not None else prev_tested
    mech = ANCHOR["mechanisms"] + sum(1 for _, c in calls if c == "new") + strategy_only
    tested_total = ANCHOR["tested"] + strategy_only
    kill = sum(1 for g in gs if gate_null_verdict(g) == "pass")
    return Counts(mech, tested_total, len(gs), kill), calls


HEADLINE = re.compile(
    r"(\d+) mechanisms,\s+(\d+)\s+tested by a strategy,\s+none passed;\s+(\d+)\s+gates"
)


def unlisted_gates(gate_null: str, tries_md: str) -> list[tuple[str, int]]:
    """Gate ids that have their own tries.md row but no entry in gate-null.md (no verdict-table
    row, no count heading, no recount-table step): (id, first tries line). Such a gate is missing
    from the recount and from every count stated in gate-null.md that predates its entry."""
    known = {g.key for g in gates(gate_null)}
    out: dict[str, int] = {}
    for i, _, c in tries_rows(tries_md):
        gid = row_gate_id(c[2]) if len(c) > 3 and c[3] != "robustness" else None
        if gid and gid not in known and gid not in out:
            out[gid] = i
    return list(out.items())


def stated_counts(text: str) -> list[tuple[int, int, int]]:
    """Every '<m> mechanisms, <t> tested by a strategy, none passed; <g> gates' in a text."""
    flat = re.sub(r"\s+", " ", text.replace("*", ""))
    return [(int(a), int(b), int(c)) for a, b, c in HEADLINE.findall(flat)]


# ---------------------------------------------------------------- tries.md


def tries_rows(tries_md: str) -> list[tuple[int, str, list[str]]]:
    """(line number, raw line, cells) of every dated row."""
    return [
        (i, line, cells(line))
        for i, line in enumerate(tries_md.splitlines(), 1)
        if line.startswith("| 20")
    ]


GATE_KINDS = ("screen", "note", "control")

# Where the house formats put a gate row's id (ledger-consistency-2), first match wins:
#   leading id      "W123 (card label W-new; ...", "R114, sentiment-eu-rep-1 ...", "`W80` ...",
#                   also after the word gate: "gate W113 survey-mfg ...";
#   label + paren   "PX1 (W121, card label W-new; ...": a short card label, then the gate id as
#                   the FIRST token of the first parenthesis.
# Only the first token of the parenthesis counts: "EI1 (W number by the lead; proposed under
# W114's mechanism)" is W117's row, so the first id anywhere in the parenthesis (W114) would be
# wrong; such a row has no parseable id. Not a gate row's id: "W44 shown: ..." (a shown cell)
# and "R106-AK, ..." / "W114-AP, ..." (a suffixed run name).
LEADING_ID = re.compile(r"^(?:gate )?`?([WR]\d+[a-z]?)`?(?![\w-])(?! shown)")
LABEL_PAREN_ID = re.compile(r"^`?[A-Z][A-Za-z]{0,3}\d*[a-z]?`? \(`?([WR]\d+[a-z]?)`?(?![\w-])")


def row_gate_id(variant: str) -> str | None:
    """The gate id a tries row's Variant cell carries in a house format, else None."""
    m = LEADING_ID.match(variant) or LABEL_PAREN_ID.match(variant)
    return m.group(1) if m else None


# A row that claims to be a gate row (for the new-row check): a gate-count or card-label marker
# in its Variant, and no "not a try" / "not gating" / "no gate" disclaimer.
GATE_MARKER = re.compile(
    r"\+1 gate|card label|gate id|\b[WR] number\b|number given by the lead"
    r"|lead's call: (?:new mechanism|under)\b|\breplication of [WR]\d+"
    r"|\bcard: (?:proposed )?(?:new mechanism|under)\b|\b[WR]-new\b"  # W104-W111 style
)
GATE_DISCLAIMER = re.compile(
    r"not a try|not gating|not a gate|no gate\b|\bshown\b|^(?:methods|count note|superseding"
    r"|pick|renumber|candidate|wide-\d+ (?:candidate|scoring))",
    re.IGNORECASE,
)


def claims_gate(c: list[str]) -> bool:
    """True if a dated row (its cells) looks like a gate's own row: kind screen/note/control,
    a gate marker in the Variant and no disclaimer."""
    return (
        len(c) > 3
        and c[3] in GATE_KINDS
        and bool(GATE_MARKER.search(c[2]))
        and not GATE_DISCLAIMER.search(c[2])
    )


# The last tries.md row on main when the gate-id convention was written down (2026-12-09,
# ledger-consistency-2): (time, idea, start of the Variant). Rows after it are "new" and every
# new row that claims to be a gate row must carry its gate id in a house format.
TRIES_CUTOFF = ("2026-12-08 22:26", "news-pessimism-day", "W123 (card label W-new")


def cutoff_line(tries_md: str, cutoff: tuple[str, str, str] = TRIES_CUTOFF) -> int:
    """The line number of the cut-off row (ValueError unless it occurs exactly once)."""
    hits = [
        i
        for i, _, c in tries_rows(tries_md)
        if len(c) > 2 and (c[0], c[1]) == cutoff[:2] and c[2].startswith(cutoff[2])
    ]
    if len(hits) != 1:
        raise ValueError(f"tries.md cut-off row {cutoff} found {len(hits)} times, expected once")
    return hits[0]


def unparsed_gate_rows(tries_md: str, after: int = 0) -> list[tuple[int, str]]:
    """(line, Variant) of rows after line `after` that look like a gate's own row but carry no
    parseable gate id: they claim a gate (`claims_gate`), or they open with a card label and a
    parenthesis that names a W/R id later than its first token ("EI1 (W number by the lead;
    proposed under W114's mechanism)")."""
    out = []
    for i, _, c in tries_rows(tries_md):
        if i <= after or len(c) < 4 or c[3] == "robustness" or row_gate_id(c[2]):
            continue
        m = re.match(r"^`?[A-Z][A-Za-z]{0,3}\d*[a-z]?`? \(([^)]*)", c[2])
        if claims_gate(c) or (m and GATE_ID.search(m.group(1))):
            out.append((i, c[2]))
    return out


def gate_rows(rows: list[tuple[int, str, list[str]]], key: str) -> list[tuple[int, str]]:
    """The gate's own rows: Variant cell carrying its id in a house format (`row_gate_id`)."""
    return [(i, line) for i, line, c in rows if len(c) > 2 and row_gate_id(c[2]) == key]


NOT_GATE = re.compile(
    r"^(?:shown|renumber|pick|count|candidate|survey|card|merge|superseding|wide-\d+ candidate)",
    re.IGNORECASE,
)


def name_rows(rows: list[tuple[int, str, list[str]]], name: str) -> list[tuple[int, str]]:
    """Rows logged under the gate's short name as Idea (older gates had no id in the Variant):
    kind screen/note/control, not a shown cell, pick, count or renumber note."""
    if not name:
        return []
    return [
        (i, line)
        for i, line, c in rows
        if len(c) > 3
        and c[1] == name
        and c[3] in GATE_KINDS
        and not NOT_GATE.match(c[2])
        and " shown" not in c[2][:12]
    ]


def duplicate_lines(text: str, prefix: str = "| 20") -> list[tuple[str, list[int]]]:
    """Lines starting with `prefix` that occur more than once, with their line numbers."""
    where: dict[str, list[int]] = {}
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith(prefix):
            where.setdefault(line.strip(), []).append(i)
    return [(k, v) for k, v in where.items() if len(v) > 1]


# ---------------------------------------------------------------- headings, entries, links


def duplicate_headings(text: str) -> list[tuple[str, list[int]]]:
    where: dict[str, list[int]] = {}
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("#"):
            where.setdefault(line.strip(), []).append(i)
    return [(k, v) for k, v in where.items() if len(v) > 1]


def empty_sections(text: str) -> list[tuple[int, str]]:
    """Headings followed (after blank lines) directly by another heading of the same level."""
    lines = text.splitlines()
    out = []
    for i, line in enumerate(lines):
        if not line.startswith("## "):
            continue
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        if j < len(lines) and lines[j].startswith("## "):
            out.append((i + 1, line))
    return out


def same_gate_headings(text: str) -> list[tuple[str, list[int]]]:
    """'Count after' headings naming the same gate ids more than once."""
    where: dict[str, list[int]] = {}
    for i, line in enumerate(text.splitlines(), 1):
        ids = heading_ids(line)
        if ids:
            where.setdefault(" ".join(ids), []).append(i)
    return [(k, v) for k, v in where.items() if len(v) > 1]


def entries(text: str) -> list[tuple[int, str]]:
    """Top-level list entries ('- ' at column 0 with their indented continuation lines)."""
    out: list[tuple[int, str]] = []
    cur: list[str] = []
    start = 0
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("- "):
            if cur:
                out.append((start, "\n".join(cur)))
            cur, start = [line], i
        elif cur and line.startswith("  "):
            cur.append(line)
        else:
            if cur:
                out.append((start, "\n".join(cur)))
            cur = []
    if cur:
        out.append((start, "\n".join(cur)))
    return out


def duplicate_entries(text: str, min_len: int = 80) -> list[tuple[str, list[int]]]:
    where: dict[str, list[int]] = {}
    for start, e in entries(text):
        if len(e) >= min_len:
            where.setdefault(e, []).append(start)
    return [(k, v) for k, v in where.items() if len(v) > 1]


LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def broken_links(md: Path, repo: Path) -> list[str]:
    """Relative markdown link targets of `md` that do not exist (anchors and URLs skipped)."""
    out = []
    for target in LINK.findall(md.read_text(encoding="utf-8")):
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        path = target.split("#", 1)[0]
        if not path:
            continue
        p = (md.parent / path).resolve() if not path.startswith("/") else repo / path[1:]
        if not p.exists():
            out.append(target)
    return out


# ---------------------------------------------------------------- the audit


def first_cell_lane_files(g: Gate, research: Path) -> tuple[list[str], list[str]]:
    """(existing card paths, existing record paths) for a gate's lane."""
    lane = g.lane
    cards = [c for c in [f"cards/{lane}.md", *g.cards] if (research / c).exists()]
    records = [r for r in [f"{lane}.md"] if (research / r).exists()]
    return sorted(set(cards)), records


def record_verdict(record: str, key: str) -> str:
    """Heuristic: the first pass/fail word within 160 characters after a mention of the gate."""
    return first_verdict(record, key, window=160, fail=RECORD_FAIL)


def tries_verdict(line: str) -> str:
    """A gate row's verdict: its first upper-case PASS/FAIL word, else its first pass/fail word
    (later words are often about shown cells or other filters)."""
    c = cells(line)
    variant = c[2] if len(c) > 2 else line
    m = re.search(r"\b(PASS|FAIL)\b", variant)
    if m:
        return m.group(1).lower()
    p, f = PASS_WORDS.search(variant), FAIL_WORDS.search(variant)
    if p and (not f or p.start() < f.start()):
        return "pass"
    return "fail" if f else ""


def audit(research: Path = RESEARCH) -> dict[str, object]:
    gate_null = (research / "gate-null.md").read_text(encoding="utf-8")
    tries_md = (research / "tries.md").read_text(encoding="utf-8")
    rows = tries_rows(tries_md)
    counts, calls = recount(gate_null)
    per_gate = []
    for g in gates(gate_null, research):
        cards, records = first_cell_lane_files(g, research)
        trows = gate_rows(rows, g.key)
        name = gate_name(g.text, g.key)
        nrows = [r for r in name_rows(rows, name) if r not in trows]
        rec_v = ""
        if records:
            rec_v = record_verdict((research / records[0]).read_text(encoding="utf-8"), g.key)
        per_gate.append(
            {
                "gate": g.key,
                "lane": g.lane,
                "name": name,
                "gate_null": gate_null_verdict(g),
                "tries": [(i, tries_verdict(line)) for i, line in trows],
                "name_rows": [(i, tries_verdict(line)) for i, line in nrows],
                "row_ideas": sorted({cells(line)[1] for _, line in trows}),
                "cards": cards,
                "records": records,
                "record_verdict": rec_v,
            }
        )
    return {
        "counts": counts,
        "calls": calls,
        "stated": stated_counts(gate_null),
        "unlisted": unlisted_gates(gate_null, tries_md),
        "unparsed": unparsed_gate_rows(tries_md),
        "per_gate": per_gate,
        "dup_rows": duplicate_lines(tries_md),
        "dup_headings": duplicate_headings(gate_null),
        "same_gate_headings": same_gate_headings(gate_null),
        "empty_sections": empty_sections(gate_null),
    }


def main() -> None:  # pragma: no cover - prints the audit of the checked-out repo
    a = audit()
    print("recount:", a["counts"])
    c, last = a["counts"], a["stated"][-1]  # type: ignore[index]
    print(
        "last stated (mechanisms, tested, gates):",
        last,
        "difference recount - stated:",
        (c.mechanisms - last[0], c.tested - last[1], c.gates - last[2]),  # type: ignore[attr-defined]
    )
    print("gates with a tries row but no gate-null entry:", a["unlisted"])
    print("rows that look like gate rows but carry no parseable gate id:")
    for i, v in a["unparsed"]:  # type: ignore[attr-defined]
        print("  ", i, v[:120])
    print("calls (after the anchor):", " ".join(f"{k}:{c}" for k, c in a["calls"]))  # type: ignore[attr-defined]
    for p in a["per_gate"]:  # type: ignore[attr-defined]
        print(p)
    for k in ("dup_rows", "dup_headings", "same_gate_headings", "empty_sections"):
        print(k)
        for item in a[k]:  # type: ignore[attr-defined]
            print("  ", str(item)[:200])
    print(Counter(len(p["tries"]) for p in a["per_gate"]))  # type: ignore[attr-defined]


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
