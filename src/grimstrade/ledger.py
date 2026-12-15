"""The forward-test ledger: append-only JSONL, committed before outcomes exist.

- `ledger/decisions.jsonl`: one line per decision (UTC time, strategy, weights, prices seen,
  last bar date seen per asset, reason, commit of the code that decided).
- `ledger/tries.jsonl`: one line per strategy ever tried, live or dead (for the deflated Sharpe).
- `ledger/problems.jsonl`: one line per run that reported problems, with what they were.
- `ledger/corrections.jsonl`: one line per correction from `corrections/` on main the runner
  applied to the record's data (`grimstrade.corrections`), dated, with its source and outcome.
- `ledger/research_tries.jsonl`: every research-lane try ever seen (idea, variant, Sharpe), so none
  can disappear from the count.

Git history is the tamper evidence: `check_append_only` fails if any committed line was changed.
"""

from __future__ import annotations

import bisect
import contextlib
import functools
import hashlib
import json
import math
import os
import re
import subprocess
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from grimstrade import redactions
from grimstrade.data import History, ends_mid_line

DECISIONS = Path("ledger/decisions.jsonl")
TRIES = Path("ledger/tries.jsonl")
RESEARCH_FLOOR = Path("ledger/research_tries.jsonl")
PROBLEMS = Path("ledger/problems.jsonl")
CORRECTIONS = Path("ledger/corrections.jsonl")
# Rewrites of the record branch that a person accepted (scripts/check-trail-activity.sh), and
# what the last run could check of the branch's history (not append-only: one line, rewritten).
ACCEPTED_REWRITES = Path("ledger/acknowledged-rewrites.txt")
WITNESS = Path("state/witness.txt")
APPEND_ONLY = (DECISIONS, TRIES, RESEARCH_FLOOR, PROBLEMS, ACCEPTED_REWRITES, CORRECTIONS)


class LedgerTampered(Exception):
    pass


def _append(path: Path, entry: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # A file that lost its final newline (a write cut short, a hand edit) would glue the new line
    # onto the last one, and that can't be repaired later without "rewriting" the record.
    start = "\n" if ends_mid_line(path) else ""
    with path.open("a") as f:
        f.write(start + json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n")


def _read(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def iso(t: datetime) -> str:
    if t.tzinfo is None:  # astimezone() would silently read it as this machine's local time
        raise ValueError("a time written to the record must carry its time zone")
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def write_decision(
    root: Path,
    time: datetime,
    strategy: str,
    weights: Mapping[str, float],
    seen: History,
    reason: str,
    code_hash: str | None = None,
    prices: bool = True,
) -> dict[str, Any]:
    """Append one decision line. `prices=False` (the market-data secret is set, data-exit-1):
    the line leaves out the closes it saw, which are vendor numbers; `data_through` and the
    digests on the record branch say which bars they were."""
    entry: dict[str, Any] = {
        "time": iso(time),
        "strategy": strategy,
        "weights": dict(weights),
        "prices": {s: b[-1].close for s, b in seen.items() if b},
        "data_through": {s: b[-1].date.isoformat() for s, b in seen.items() if b},
        "reason": reason,
    }
    if not prices:
        del entry["prices"]
    # Which code decided: the commit the daily job runs (GitHub sets GITHUB_SHA). A strategy can
    # change under the same name; this is what lets a reader see where its record really starts.
    code = os.environ.get("GITHUB_SHA")
    if code:
        entry["code"] = code
    # ...and a fingerprint of the strategy's own code (`run_daily.fingerprint`): the commit changes
    # with every merge, this only when the strategy does. The scoreboard flags such a change.
    if code_hash:
        entry["code_hash"] = code_hash
    _append(root / DECISIONS, entry)
    return entry


def write_private_decision(
    root: Path,
    time: datetime,
    strategy: str,
    seen: History,
    commitment: str,
    kind: str,
    state: str | None = None,
    code_hash: str | None = None,
) -> dict[str, Any]:
    """Append one private-mode decision line (CoS ruling 2026-12-08, docs/data-sources.md,
    "Private-mode publishing"): no weights, prices or reason, only the salted commitment of the
    full record (`publish.decision_record`), the book's `kind` (`discrete` / `continuous`) and,
    for a discrete book, its state label. The weights reach the replay through `open_records`."""
    entry: dict[str, Any] = {
        "time": iso(time),
        "strategy": strategy,
        "kind": kind,
        "data_through": {s: b[-1].date.isoformat() for s, b in seen.items() if b},
        "commitment": commitment,
    }
    if state is not None:
        entry["state"] = state
    code = os.environ.get("GITHUB_SHA")
    if code:
        entry["code"] = code
    if code_hash:
        entry["code_hash"] = code_hash
    _append(root / DECISIONS, entry)
    return entry


# Private mode: commitment -> the full decision record it commits to, put here by
# `publish.reopen` (which checks each against its commitment) and by the run for its own new
# decisions. `in_force` takes a private line's weights from here; a line with no opened record
# is left out of the replay (the run says so in a problem line).
_OPENED: dict[str, dict[str, Any]] = {}


def open_records(records: Mapping[str, Mapping[str, Any]]) -> None:
    _OPENED.update({c: dict(r) for c, r in records.items()})


def forget_records() -> None:
    """Empty the opened records (the run does, before its books decide: inverting review 3)."""
    _OPENED.clear()


def decisions(root: Path, strategy: str | None = None) -> list[dict[str, Any]]:
    rows = _read(root / DECISIONS)
    return [r for r in rows if strategy is None or r["strategy"] == strategy]


def register_try(
    root: Path,
    name: str,
    note: str,
    now: datetime,
    *,
    weeks: int | None = None,
    skew: float | None = None,
    excess_kurtosis: float | None = None,
) -> bool:
    """Count a strategy as tried. Returns False if it was already counted.

    Optional, for the deflated Sharpe (record length T and the shape of the returns): `weeks`,
    the length of the record the try was judged on, in weeks, and the `skew` and
    `excess_kurtosis` (0 for normal returns) of its weekly returns. Written only when given, so
    older lines and callers stay valid; a line never gains them later (append-only)."""
    if any(r["name"] == name for r in _read(root / TRIES)):
        return False
    entry: dict[str, Any] = {"name": name, "first_tried": iso(now), "note": note}
    if weeks is not None:
        if isinstance(weeks, bool) or not isinstance(weeks, int) or weeks < 1:
            raise ValueError(f"weeks must be a positive whole number, not {weeks!r}")
        entry["weeks"] = weeks
    for key, value in (("skew", skew), ("excess_kurtosis", excess_kurtosis)):
        if value is not None:
            if not math.isfinite(value):
                raise ValueError(f"{key} must be finite, not {value!r}")
            entry[key] = float(value)
    _append(root / TRIES, entry)
    return True


def try_moments(root: Path) -> dict[str, dict[str, float]]:
    """The optional record length and shape fields of each counted strategy that has any."""
    keys = ("weeks", "skew", "excess_kurtosis")
    out = {}
    for r in _read(root / TRIES):
        got = {k: r[k] for k in keys if k in r}
        if got:
            out[r["name"]] = got
    return out


def record_problems(root: Path, now: datetime, problems: Iterable[str]) -> None:
    """Keep a run's problems (a source that failed, a strategy that raised, stale or revised
    data) in the record itself. Otherwise they exist only in that run's log, and later "held its
    position", "crashed" and "had no data" all look the same."""
    found = list(problems)
    if found:
        _append(root / PROBLEMS, {"time": iso(now), "problems": found})


def record_correction(root: Path, entry: Mapping[str, Any]) -> None:
    """One dated line in `ledger/corrections.jsonl` (`grimstrade.corrections`)."""
    _append(root / CORRECTIONS, entry)


def corrections(root: Path) -> list[dict[str, Any]]:
    return _read(root / CORRECTIONS)


def problem_runs(root: Path) -> list[dict[str, Any]]:
    return _read(root / PROBLEMS)


def tries(root: Path) -> int:
    return len(_read(root / TRIES))


# --- the research lane's tries (research/ on every branch, and the committed register) ---

RESEARCH_TRIES = "research/tries.md"
RESEARCH_IDEAS = "research/ideas.md"
# Every try ever seen on any branch, one JSON line each (`grimstrade.register` writes it).
RESEARCH_REGISTER = "research/register/tries.jsonl"
# Every local and remote branch. Research lanes are named freely (`carry-2`, `eu-4`, ...): a list
# of name patterns stopped counting the moment lanes stopped using it (dsr-1, 2026-11-18).
_RESEARCH_REFS = ("refs/heads", "refs/remotes")
RECORD_BRANCH = "paper-trail"  # the record itself, never a research branch


def research_refs(repo: Path, prefixes: Iterable[str] = _RESEARCH_REFS) -> list[str]:
    """Every local and remote branch of `repo` (or those under `prefixes`) except the record
    branch and symbolic refs (`origin/HEAD`). [] outside git."""
    try:
        out = _git(repo, "for-each-ref", "--format=%(refname) %(symref)", *prefixes)
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []
    refs = []
    for line in out.decode().splitlines():
        ref, _, symref = line.partition(" ")
        if ref and not symref and ref.rsplit("/", 1)[-1] != RECORD_BRANCH:
            refs.append(ref)
    return refs


def _research_texts(repo: Path, rel: str) -> list[str]:
    """`rel` from the working tree and every branch (`research_refs`), each distinct text once."""
    texts = []
    if (repo / rel).exists():
        texts.append((repo / rel).read_text(errors="replace"))
    refs = research_refs(repo)
    try:
        # Branches share files through their history: read each distinct version once.
        blobs = {b for b, _ in _blobs(repo, refs, rel).values() if b} if refs else set()
        # Any branch is read, so a stray non-UTF-8 byte must not stop the daily run.
        texts += [_git(repo, "cat-file", "blob", b).decode(errors="replace") for b in sorted(blobs)]
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    return list(dict.fromkeys(texts))


def _register_rows(repo: Path) -> list[dict[str, str]]:
    """The committed register's tries, in the shape of a `research/tries.md` table row. A line
    that is not a JSON object with an idea is skipped: the tables are still read, and a bad line
    must not stop the daily run."""
    return [
        r for text in _research_texts(repo, RESEARCH_REGISTER) for r in _register_text_rows(text)
    ]


def _register_text_rows(text: str) -> list[dict[str, str]]:
    """`_register_rows` for one register text."""
    rows = []
    for line in text.splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not isinstance(r, dict) or not isinstance(r.get("idea"), str):
            continue
        sharpe = r.get("sharpe")
        row_line = r.get("line")
        variant = str(r.get("variant") or "")
        if isinstance(row_line, str) and _split_by_a_bar(row_line):
            variant = row_line.strip()  # its key is its whole line, as in `_table_rows`
        rows.append(
            {
                "idea": r["idea"],
                "variant": variant,
                "kind": str(r.get("kind") or "variant"),
                "period": str(r.get("period") or "train"),
                "sharpe": "" if sharpe is None else str(sharpe),
            }
        )
    return rows


def tree_research_keys(repo: Path) -> dict[str, list[tuple[str, str]]]:
    """The research keys (idea, variant) the record would take from `repo`'s working tree alone,
    as `_visible_research` keys them (stripped, lower case, video-link and listed variants and
    listed ideas as their opaque ids), by file: `research/tries.md` rows, register rows, and
    every idea named in `research/ideas.md` (variant ""). Reads no branch. For the private-name
    guard test."""
    out: dict[str, list[tuple[str, str]]] = {}

    def text(rel: str) -> str:
        path = repo / rel
        return path.read_text(errors="replace") if path.exists() else ""

    rows = {
        RESEARCH_TRIES: _table_rows(text(RESEARCH_TRIES), tries=True),
        RESEARCH_REGISTER: _register_text_rows(text(RESEARCH_REGISTER)),
    }
    for rel, found in rows.items():
        out[rel] = [
            (
                opaque_idea(r.get("idea", "").strip().lower()),
                opaque_variant(r.get("variant", "").strip().lower()) or "",
            )
            for r in found
        ]
    out[RESEARCH_IDEAS] = [
        (opaque_idea(r.get("idea", "").strip().lower()), "")
        for r in _table_rows(text(RESEARCH_IDEAS))
    ]
    return out


def _split_by_a_bar(line: str) -> bool:
    """A register row with more cells than the tries table's eleven (`register.COLUMNS`): a
    literal `|` inside a cell. Only more: fewer cells cannot come from a bar, and a test fixture
    with a narrower table must keep its keys, as `_table_rows` does."""
    # Imported here: `register` imports this module (and reads its names) at its own top.
    from grimstrade import register

    return len(register.cells(line)) > register.COLUMNS


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _is_separator(cells: list[str]) -> bool:
    return all(c and set(c) <= set("-: ") for c in cells)


def _table_rows(text: str, tries: bool = False) -> list[dict[str, str]]:
    """Data rows of every markdown table, keyed by lower-cased header. A header is the row just
    above a `|---|` separator; it stays in force across blank lines until the next header.

    `tries`: the table is `research/tries.md`'s. A row with more cells than its header (a literal
    `|` inside a cell; every such row on record is `register.misshapen`, none has fewer) gets its
    whole stripped line as its variant: its cells are read a column off from that bar on, and two
    distinct such rows whose variants agree up to the bar must not merge into one try
    (docs/DECISIONS.md, 2026-12-07). Well-formed rows keep their (idea, variant)."""
    lines = [line.strip() for line in text.splitlines()]
    rows: list[dict[str, str]] = []
    header: list[str] | None = None
    for i, s in enumerate(lines):
        if not s.startswith("|"):
            continue
        cells = _cells(s)
        if _is_separator(cells):
            continue
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if nxt.startswith("|") and _is_separator(_cells(nxt)):
            header = [c.lower() for c in cells]
        elif header is not None:
            row = dict(zip(header, cells, strict=False))
            if tries and len(cells) > len(header):
                row["variant"] = s
            rows.append(row)
    return rows


def _variant_rows(repo: Path) -> list[dict[str, str]]:
    tables = [r for t in _research_texts(repo, RESEARCH_TRIES) for r in _table_rows(t, tries=True)]
    return tables + _register_rows(repo)


Key = tuple[str, str | None]  # (idea, variant); variant None = an idea tried without a logged row

# --- opaque ids for research keys that point at a video (trail-privacy-1, docs/DECISIONS.md) ---
# A research variant that holds a link to a video host can name a private source (owner privacy
# rule). Such a variant is kept in the record as an opaque id: `src-` and the first 12 hex digits
# of the SHA-256 of the variant as recorded. The id does not show the text; it is unsalted, so
# whoever holds the old text can recompute it (the append-only check does exactly that). Main
# carries such keys in a cleaned form of its own; this id is distinct from it, so each recorded
# try stays one distinct key and the count of tries does not move. Keys whose text names a source
# that became private later are listed by hash in `REDACTED_KEYS` and get the same kind of id.
VIDEO_LINK = re.compile(
    r"(?<![a-z0-9.-])(?:www\.|m\.)?(?:youtube(?:-nocookie)?\.com|youtu\.be|vimeo\.com)/", re.I
)
OPAQUE_PREFIX = "src-"
# The one change to `ledger/research_tries.jsonl` that is not an append (see `opaque_floor`).
REDACTED = (RESEARCH_FLOOR,)


@dataclass(frozen=True)
class Redaction:
    """A research key kept only as an opaque id although it holds no video link: its text names
    a source that is private now (owner privacy rule; register-redact-1). Listed by hashes only,
    never by its text.

    `key`: SHA-256 (hex) of the variant as the record keys it (`register_key_variant`: stripped,
    lower case; a row split by a literal bar is keyed by its whole line). Its id is the video-link
    id's rule: `src-` + the first 12 hex of that hash, so a branch that still shows the old text
    maps to the same id and adds no second key.
    `row`: the register id of the row that carries it (`register.line_hash` of the old line and
    its occurrence); the register keeps that id and replaces the row's text (`register.redact`).
    `redacted`: SHA-256 of that register line after the redaction, so a hand edit is caught.
    `stage`: the migration it belongs to. Stage 0 is the video links (trail-privacy-1); the
    append-only check accepts a record that applies all of stages 0..k at once, for any k."""

    key: str
    row: str
    redacted: str
    stage: int

    @property
    def id(self) -> str:
        return OPAQUE_PREFIX + self.key[:12]


REDACTED_KEYS: tuple[Redaction, ...] = (
    # register-redact-1: a note row (2026-12-08) whose Variant named a source later made private.
    Redaction(
        key="e5cc396fdfefc2ad349846b27e3ea03ad6c589179006758c0bc770c4f2a599e2",
        row="07292d37170ff6ea-1",
        redacted="16d0b50e199371c6b1abd4e820d48827f4a09dca2639c18a793def0516428088",
        stage=1,
    ),
    # register-redact-2: every key whose text matches a guard name of the private registry,
    # matched case-insensitively (the record keeps variants in lower case); one entry per register
    # row, so a key on three duplicate rows has three entries (same key, same id).
    *(Redaction(key, row, redacted, 2) for key, row, redacted in redactions.STAGE_2),
    # register-redact-3, the last stage: every key whose text holds a name of the private
    # registry's guard matched as a substring (names-pass-4's matcher with the registry's allow
    # list), one entry per register row; the rows of the one idea below are among them.
    *(Redaction(key, row, redacted, 3) for key, row, redacted in redactions.STAGE_3),
    # append-redact-4: one documented one-off, a data-error note that quoted values of a series
    # whose terms let no series be republished (CoS 2026-12-15); one key on one register row.
    # Keyed on the CLEANED text (`stage4_text`): no hash of the old text is listed anywhere.
    *(Redaction(key, row, redacted, 4) for key, row, redacted in redactions.STAGE_4),
)
_LISTED = {r.key: r for r in REDACTED_KEYS}

# --- opaque ids for idea names (register-redact-3) ---
# `REDACTED_KEYS` replaces only a key's variant. An idea whose own name holds a private source's
# name is kept as `idea-` + the first 12 hex of the SHA-256 of the idea as the record keys it
# (stripped, lower case), wherever the record and the register carry it: every record line of
# that idea (its variant-less line too), the register rows and the keys read from any branch.
# A prefix of its own, not `src-`: the record's `idea` field then never holds a variant id, and
# an id says which field it stands for.
IDEA_PREFIX = "idea-"


@dataclass(frozen=True)
class IdeaRedaction:
    """An idea name kept only as an opaque id: `key` is the SHA-256 of the idea as the record
    keys it (stripped, lower case), `stage` the migration it belongs to (with the variants of
    the same stage; the append-only check accepts stages only in full and in order)."""

    key: str
    stage: int

    @property
    def id(self) -> str:
        return IDEA_PREFIX + self.key[:12]


REDACTED_IDEAS: tuple[IdeaRedaction, ...] = tuple(
    IdeaRedaction(key, 3) for key in redactions.IDEAS_STAGE_3
)
_LISTED_IDEAS = {r.key: r for r in REDACTED_IDEAS}
STAGES = tuple(sorted({0} | {r.stage for r in REDACTED_KEYS} | {r.stage for r in REDACTED_IDEAS}))

# --- the public head a cleaned `research/tries.md` row keeps (register-redact-3 fix) ---
# The one-off clean-up (`register.clean_line`) sets a listed row's Variant cell to the key's
# opaque id; a key in `redactions.LOG_HEADS` keeps a short public head in front (its gate id and
# verdict word, e.g. `W48 FAIL src-...`), so the research tables read the row as before. That cell
# is keyed as the listed key's id (`opaque_variant`), so the clean-up changes no key, from the
# clean-up's stage on. Listed keys only, by the SHA-256 of the exact cleaned text: no pattern.
LOG_STAGE = 3
LOG_HEADS = {key: head for head, key in redactions.LOG_HEADS}
_CLEANED_KEYS = {
    hashlib.sha256(f"{head} {OPAQUE_PREFIX}{key[:12]}".lower().encode()).hexdigest(): key
    for key, head in LOG_HEADS.items()
}

# --- stage 4 (append-redact-4): keyed on the cleaned text, never on the old one ---
# A stage-4 key is the SHA-256 of a public cleaned text (`redactions.STAGE_4_TEXTS`: the old note
# with each removed value replaced by `redactions.VALUE_REMOVED`, and how many). A cell stands for
# that key if it is the text itself or the text with exactly that many numbers where the markers
# stand, every other character the same (`values_only_removed`). So nothing public is derived from
# the removed values: not the listed key, not the opaque id, not the register row's id.
_NUMBER = r"[0-9]+(?:\.[0-9]+)?"


def values_only_removed(old: str, new: str, marker: str, count: int) -> bool:
    """True if `new` is `old` with exactly `count` numbers each replaced by `marker` and every
    other character kept (append-redact-4)."""
    parts = new.split(marker)
    if count < 1 or len(parts) != count + 1:
        return False
    if not (old.startswith(parts[0]) and old.endswith(parts[-1])):  # cheap first test
        return False
    return re.fullmatch(_NUMBER.join(re.escape(p) for p in parts), old) is not None


# (text as the record keys it, marker as the record keys it, count) for each stage-4 key
STAGE_4_KEYS = {
    hashlib.sha256(text.lower().encode()).hexdigest(): (
        text.lower(),
        redactions.VALUE_REMOVED.lower(),
        count,
    )
    for text, count in redactions.STAGE_4_TEXTS
}


def stage4_text(variant: str) -> str | None:
    """The listed stage-4 cleaned text (as the record keys it, lower case) that `variant` (as the
    record keys it) stands for, or None."""
    for text, marker, count in STAGE_4_KEYS.values():
        if variant == text or values_only_removed(variant, text, marker, count):
            return text
    return None


def listed_key(variant: str) -> str:
    """The listed key (SHA-256) `variant` (as the record keys it) stands for: its own hash, a
    cleaned head row's key (`_CLEANED_KEYS`) or a stage-4 text's key; else its own hash."""
    digest = hashlib.sha256(variant.encode()).hexdigest()
    if digest in _LISTED:
        return digest
    if digest in _CLEANED_KEYS:
        return _CLEANED_KEYS[digest]
    text = stage4_text(variant) if STAGE_4_KEYS else None
    return hashlib.sha256(text.encode()).hexdigest() if text is not None else digest


def opaque_idea(idea: str, stage: int | None = None) -> str:
    """`idea` as the record keeps it: its opaque id if its SHA-256 is listed in `REDACTED_IDEAS`
    (at `stage` or earlier; None: every stage), else unchanged."""
    if not isinstance(idea, str):
        return idea
    listed = _LISTED_IDEAS.get(hashlib.sha256(idea.encode()).hexdigest())
    if listed is not None and (stage is None or listed.stage <= stage):
        return listed.id
    return idea


def register_key_variant(line: str, variant: str) -> str:
    """The variant the record keys a register row by, as `_register_rows` and
    `_visible_research` compute it: its whole line if a literal bar split it, else its Variant;
    stripped, lower case."""
    return (line.strip() if _split_by_a_bar(line) else variant).strip().lower()


def opaque_variant(variant: str | None, stage: int | None = None) -> str | None:
    """`variant` as the record keeps it: an opaque id if it holds a video link or its SHA-256 is
    listed in `REDACTED_KEYS` (at `stage` or earlier; None: every stage), the listed key's id if
    it is a cleaned row's `<head> <opaque id>` (`_CLEANED_KEYS`, from `LOG_STAGE` on) or stands
    for a stage-4 text (`stage4_text`, from stage 4 on), else unchanged."""
    if not isinstance(variant, str):
        return variant
    digest = hashlib.sha256(variant.encode()).hexdigest()
    listed = _LISTED.get(digest)
    if listed is None and digest in _CLEANED_KEYS and (stage is None or stage >= LOG_STAGE):
        listed = _LISTED.get(_CLEANED_KEYS[digest])
    if listed is None and STAGE_4_KEYS and (text := stage4_text(variant)) is not None:
        listed = _LISTED.get(hashlib.sha256(text.encode()).hexdigest())
    if listed is not None and (stage is None or listed.stage <= stage):
        return listed.id
    if VIDEO_LINK.search(variant):
        return OPAQUE_PREFIX + digest[:12]
    return variant


def opaque_floor(data: bytes, stage: int | None = None) -> tuple[bytes, int]:
    """`data` (the bytes of `ledger/research_tries.jsonl`) with every recorded variant that holds
    a video link or is listed in `REDACTED_KEYS`, and every idea listed in `REDACTED_IDEAS` (up to
    `stage`; None: all), replaced by its opaque id (`opaque_variant`, `opaque_idea`), and how many
    fields were replaced (`opaque_floor_counts` splits them). Only the field's own JSON string
    changes; every other byte of the file stays as it is, lines that are not JSON objects
    included. Applying it twice changes nothing more (an id holds no link and is not listed)."""
    new, variants, ideas = opaque_floor_counts(data, stage)
    return new, variants + ideas


def opaque_floor_counts(data: bytes, stage: int | None = None) -> tuple[bytes, int, int]:
    """`opaque_floor` with the count of variants and of ideas replaced, apart."""
    out, variants, ideas = [], 0, 0
    for raw in data.split(b"\n"):
        try:
            row = json.loads(raw) if raw.strip() else None
        except ValueError:
            row = None
        variant = row.get("variant") if isinstance(row, dict) else None
        new = opaque_variant(variant, stage)
        if isinstance(variant, str) and new != variant:
            old_token = b'"variant":' + json.dumps(variant).encode()
            new_token = b'"variant":' + json.dumps(new).encode()
            if raw.count(old_token) == 1:
                raw = raw.replace(old_token, new_token)
                variants += 1
            # A line written some other way (spaces, other escapes) is left for a person: no
            # guess at its bytes.
        idea = row.get("idea") if isinstance(row, dict) else None
        if isinstance(idea, str) and (new_idea := opaque_idea(idea, stage)) != idea:
            old_token = b'"idea":' + json.dumps(idea).encode()
            if raw.count(old_token) == 1:
                raw = raw.replace(old_token, b'"idea":' + json.dumps(new_idea).encode())
                ideas += 1
        out.append(raw)
    return b"\n".join(out), variants, ideas


def migrate_research_floor(root: Path) -> int:
    """Privacy migration of the record (trail-privacy-1, register-redact-1), run by the daily job
    before it writes anything: replace every recorded research variant that holds a video link or
    is listed in `REDACTED_KEYS`, and every idea listed in `REDACTED_IDEAS`, by its opaque id.
    Returns how many fields were replaced; 0 once applied (idempotent). The append-only check
    accepts exactly this change (`check_append_only`), nothing else."""
    return sum(migrate_research_floor_counts(root))


def migrate_research_floor_counts(root: Path) -> tuple[int, int]:
    """`migrate_research_floor`, returning (variants, ideas) replaced."""
    path = root / RESEARCH_FLOOR
    if not path.exists():
        return 0, 0
    data = path.read_bytes()
    new, variants, ideas = opaque_floor_counts(data)
    if variants or ideas:
        path.write_bytes(new)
    return variants, ideas


def _visible_research(repo: Path) -> dict[Key, float | None]:
    """The research tries visible now, each with its train Sharpe if logged.

    Distinct (idea, variant) rows of `research/tries.md` and of the register
    `research/register/tries.jsonl` (any kind: baselines and robustness runs count too), plus the
    ideas in `research/ideas.md` past status `new` (as (idea, None)). All are read from the
    working tree and every local and remote branch except the record's, and unioned.
    """
    out: dict[Key, float | None] = {}
    for r in _variant_rows(repo):
        variant = opaque_variant(r.get("variant", "").strip().lower())
        key: Key = (opaque_idea(r.get("idea", "").strip().lower()), variant)
        sharpe = None
        kind, period = r.get("kind", "variant").lower(), r.get("period", "train").lower()
        if kind == "variant" and period == "train":
            with contextlib.suppress(ValueError):
                sharpe = float(r.get("sharpe", ""))
            if sharpe is not None and not math.isfinite(sharpe):
                sharpe = None  # never write NaN/inf into the append-only record
        if out.get(key) is None:
            out[key] = sharpe
    for text in _research_texts(repo, RESEARCH_IDEAS):
        for r in _table_rows(text):
            status = r.get("status", "").strip().lower()
            idea = opaque_idea(r.get("idea", "").strip().lower())
            if idea and status and not status.startswith("new"):
                out.setdefault((idea, None), None)
    return out


def _recorded_research(root: Path) -> dict[Key, float | None]:
    out: dict[Key, float | None] = {}
    for r in _read(root / RESEARCH_FLOOR):
        # same key before the migration
        key: Key = (opaque_idea(r["idea"]), opaque_variant(r["variant"]))
        sharpe = r.get("sharpe")
        # json reads NaN and Infinity; one such line would switch off the spread of the tries'
        # Sharpes in the deflated Sharpe (max(x, nan) is x).
        if not isinstance(sharpe, int | float) or not math.isfinite(sharpe):
            sharpe = None
        if out.get(key) is None:
            out[key] = sharpe
    return out


def _research(repo: Path, root: Path | None) -> dict[Key, float | None]:
    seen = _recorded_research(root) if root is not None else {}
    for key, sharpe in _visible_research(repo).items():
        if seen.get(key) is None:
            seen[key] = sharpe
    return seen


def record_research(root: Path, repo: Path, now: datetime) -> int:
    """Append every research try (and newly logged Sharpe) not yet in
    `ledger/research_tries.jsonl`, so a deleted or unfetched branch can never hide a try. Returns
    how many lines were appended. The daily runner calls this; reports only read."""
    recorded = _recorded_research(root)
    added = 0
    for key, sharpe in sorted(_visible_research(repo).items(), key=str):
        if key in recorded and (sharpe is None or recorded[key] is not None):
            continue
        entry = {"idea": key[0], "variant": key[1], "sharpe": sharpe, "seen": iso(now)}
        _append(root / RESEARCH_FLOOR, entry)
        added += 1
    return added


def research_tries(repo: Path, root: Path | None = None) -> int:
    """How many strategy variants the research lane has tried (rule in docs/DECISIONS.md): every
    (idea, variant) visible now or recorded under `root`, plus tried ideas with no variant row."""
    keys = _research(repo, root)
    logged = {idea for idea, variant in keys if variant is not None}
    return sum(1 for idea, variant in keys if variant is not None or idea not in logged)


def research_sharpes(repo: Path, root: Path | None = None) -> list[float]:
    """Annualised train Sharpe of each research variant (Kind `variant`), visible or recorded."""
    return [s for s in _research(repo, root).values() if s is not None]


def total_tries(root: Path, repo: Path, also: Iterable[str] = ()) -> int:
    """Every strategy tried anywhere: the ledger's tries (plus any names in `also` not yet
    registered, e.g. live strategies before their first run) and the research lane's, visible or
    recorded. Read-only."""
    names = {r["name"] for r in _read(root / TRIES)} | set(also)
    # A name that only exists in the decisions (written by hand) gets a row: it is a try too.
    names |= {r["strategy"] for r in _read(root / DECISIONS)}
    return len(names) + research_tries(repo, root)


# --no-replace-objects: a replace ref in the checking clone must not show git another history.
_GIT = ("git", "--no-replace-objects")


def _git(cwd: Path, *args: str) -> bytes:
    return subprocess.run([*_GIT, *args], cwd=cwd, check=True, capture_output=True).stdout


# Clocks of two honest machines can differ a little (seconds).
SKEW = 300


def check_history(root: Path, now: datetime) -> None:
    """Raise LedgerTampered unless the record's history can be believed as a whole: it is one
    line of commits, no commit is dated before the one under it and none after `now`. (That all
    of it is there, not a shallow clone, is checked wherever git is asked: `_locate`.)

    The file checks below cannot see these. The daily job never merges, and a merge can carry a
    back-dated commit in beside the record: its file is a pure append to both parents, yet every
    line in it would count from the forged date. Commit dates are written by whoever commits;
    a date that runs backwards or lies in the future is a lie that shows from inside.

    Only for a folder that is the top of its own checkout (the paper-trail worktree)."""
    where = _locate(root / DECISIONS)
    if where is None or where[0] != root.resolve():
        return
    top = where[0]
    log = _git(top, "rev-list", "--parents", "--timestamp", "HEAD").decode().splitlines()
    rows = [r.split() for r in log if r]  # timestamp, commit, parents...
    made = {commit: int(stamp) for stamp, commit, *_ in rows}
    for stamp, commit, *parents in rows:
        if len(parents) > 1:
            raise LedgerTampered(f"history: {commit[:10]} is a merge; the record never merges")
        if int(stamp) > now.timestamp() + SKEW:
            raise LedgerTampered(f"history: {commit[:10]} is dated in the future")
        if any(int(stamp) < made[p] - SKEW for p in parents if p in made):
            raise LedgerTampered(f"history: {commit[:10]} is dated before the commit under it")


def refuse_links(root: Path, rel: Path) -> None:
    """Raise LedgerTampered if a record file, or a folder on the way to it, is a symbolic link.
    Every check would follow the link and vouch for the history of whatever it points at: one
    ordinary commit could swap a whole file for another that "only ever grew"."""
    for part in (rel, *rel.parents):
        if part != Path() and (root / part).is_symlink():
            raise LedgerTampered(f"{part.as_posix()}: is a symbolic link")


def check_lines(root: Path, rel: Path) -> None:
    """Raise LedgerTampered at a line of the JSON-lines record file `rel` that is not one whole
    JSON object: what a write cut short (a killed job, a full disk) leaves behind. Such a line
    stays for good, as the file is append-only, and every reader would crash on it part way
    through a run, after the bars were stored and before anything was decided."""
    path = root / rel
    if not path.exists():
        return
    try:
        lines = path.read_text().splitlines()  # as `_read` and the other readers split them
    except ValueError as e:  # not UTF-8
        raise LedgerTampered(f"{rel.as_posix()}: unreadable ({e})") from e
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            whole = isinstance(json.loads(line), dict)
        except ValueError:
            whole = False
        if not whole:
            raise LedgerTampered(
                f"{rel.as_posix()} line {n}: not one whole JSON object (a write cut short?)"
            )


def check_append_only(path: Path) -> int:
    """Raise LedgerTampered unless `path` only ever grew: in every commit reachable from HEAD its
    content must start with its content in each parent (merges included, so a rewrite can't hide
    on a side branch), and the file on disk must start with HEAD's. Returns how many commits
    changed the file (0 outside git)."""
    where = _locate(path)
    if where is None:
        return 0
    top, rel, head = where
    # Every commit with its parents. Not `git log -- file`: that skips one side of a merge.
    graph = [
        line.split() for line in _git(top, "rev-list", "--parents", "HEAD").decode().split("\n")
    ]
    graph = [g for g in graph if g]
    blob = {c: b for c, (b, _) in _blobs(top, [g[0] for g in graph], rel).items()}

    @functools.lru_cache(maxsize=4)  # a child's version is the next commit's parent version
    def read(blob_id: str) -> bytes:
        return _git(top, "cat-file", "blob", blob_id) if blob_id else b""  # "" = file absent

    # The one sanctioned non-append (trail-privacy-1, register-redact-1..3, append-redact-4): the
    # research record's video-link and listed variants and listed ideas replaced by their opaque
    # ids, which anyone can recompute from the parent's bytes. A child may start with the parent's
    # bytes or with exactly the redaction of them through some stage k (stages 0..k all applied,
    # each in full), nothing else.
    redacts = rel in {r.as_posix() for r in REDACTED}

    def grew(older: bytes, newer: bytes) -> bool:
        if newer.startswith(older):
            return True
        return redacts and any(newer.startswith(opaque_floor(older, k)[0]) for k in STAGES)

    changed = 0
    for commit, *parents in graph:
        if all(blob[commit] != blob[p] for p in parents) and blob[commit]:
            changed += 1
        for parent in parents:
            if blob[parent] != blob[commit] and not grew(read(blob[parent]), read(blob[commit])):
                raise LedgerTampered(
                    f"{rel}: earlier lines were changed or removed at {commit[:10]}"
                )
    on_disk = path.read_bytes() if path.exists() else b""
    if not grew(read(blob[head]), on_disk):
        raise LedgerTampered(f"{rel}: earlier lines were changed or removed at working tree")
    return changed


def _locate(path: Path) -> tuple[Path, str, str] | None:
    """(repo top, `path` relative to it, HEAD commit); None outside git or on a branch with no
    commits yet (the first run's fresh paper-trail)."""
    # Inside the checkout nothing on the way to the file may be a symbolic link (see
    # `refuse_links`); the checkout is the nearest folder above the file with a `.git` in it.
    lexical = Path(os.path.abspath(path))
    inside = next((p for p in lexical.parents if (p / ".git").exists()), None)
    if inside is not None:
        refuse_links(inside, lexical.relative_to(inside))
    cwd = path.resolve().parent
    while not cwd.exists():
        cwd = cwd.parent
    try:
        top = Path(_git(cwd, "rev-parse", "--show-toplevel").decode().strip()).resolve()
        head = _git(top, "rev-parse", "--verify", "-q", "HEAD").decode().strip()
        shallow = _git(top, "rev-parse", "--is-shallow-repository").strip() == b"true"
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None
    if shallow:  # git would vouch only for the commits it has, and date old lines to the oldest
        raise LedgerTampered("a shallow clone: the record's whole history is needed to check it")
    return top, path.resolve().relative_to(top).as_posix(), head


def _blobs(top: Path, commits: list[str], rel: str) -> dict[str, tuple[str, int]]:
    """(blob id, size in bytes) of `rel` in each commit, ("", 0) where the file is absent, in one
    git call."""
    query = "".join(f"{c}:{rel}\n" for c in commits).encode()
    out = subprocess.run(
        [*_GIT, "cat-file", "--batch-check"], cwd=top, check=True, capture_output=True, input=query
    ).stdout.decode()
    found = {}
    for commit, line in zip(commits, out.splitlines(), strict=True):
        fields = line.split()
        is_file = len(fields) == 3 and fields[1] == "blob"
        found[commit] = (fields[0], int(fields[2])) if is_file else ("", 0)
    return found


# --- when a decision counts from ---

# A decision that reaches the record later than this after its own timestamp is called late.
LATE = timedelta(minutes=30)


def _lines_recorded(path: Path, first_parent: bool = False) -> list[tuple[bytes, datetime | None]]:
    """Each non-blank line of `path` on disk with the time of the earliest commit that holds it
    (its committer time, or its parents' if that is later); None if it is not committed yet (or
    outside git). `first_parent`: walk HEAD's first-parent chain only, so a line merged in from a
    side branch counts from the merge, not from the (author-chosen) side commit; for files that
    live on a branch with merges (the decisions ledger has none: `check_history`). Relies on the
    file being
    append-only (`check_append_only`): a commit's new lines are the bytes past its parents'.

    Everything is counted in bytes and split at "\n" only, exactly as git stores the file. (Text
    mode reads "\r\n" as one character: padding with such lines then moved a line's position
    back into an older commit.)"""
    data = path.read_bytes() if path.exists() else b""
    lines, ends, pos = [], [], 0
    for chunk in data.split(b"\n"):
        if chunk.strip():
            lines.append(chunk)
            # Its last byte, not its newline: a line whose newline went missing is completed by
            # the next run's, and must not be re-dated to that run.
            ends.append(pos + len(chunk))
        pos += len(chunk) + 1
    times: list[datetime | None] = [None] * len(ends)
    where = _locate(path)
    if where is None:
        return list(zip(lines, times, strict=True))
    top, rel, _ = where
    walk = ["--first-parent"] if first_parent else []
    log = _git(top, "rev-list", *walk, "--topo-order", "--parents", "--timestamp", "HEAD")
    rows = [r.split() for r in log.decode().splitlines() if r]  # timestamp, commit, parents...
    if first_parent:  # only the chain's own parent: a merged side branch is not on the path
        rows = [r[:3] for r in rows]
    size = {c: n for c, (_, n) in _blobs(top, [r[1] for r in rows], rel).items()}
    # A commit's date is written by whoever commits, but a commit cannot be older than its
    # parents: it counts from the latest time on its path. A back-dated commit on top of the
    # record then gains nothing before the commit under it.
    made: dict[str, int] = {}
    for stamp, commit, *parents in reversed(rows):  # topo order lists children first
        made[commit] = max([int(stamp), *(made.get(p, 0) for p in parents)])
    # Bytes (lo, hi] of the file first appear in this commit.
    spans = []
    for _, commit, *parents in rows:
        lo = max((size[p] for p in parents), default=0)
        if size[commit] > lo:
            spans.append((made[commit], lo, size[commit]))
    for seconds, lo, hi in sorted(spans):  # earliest commit first: it wins
        for i in range(bisect.bisect_right(ends, lo), bisect.bisect_right(ends, hi)):
            if times[i] is None:  # (a date past year 9999 must not crash every reader)
                times[i] = datetime.fromtimestamp(min(seconds, 253402300799), tz=UTC)
    return list(zip(lines, times, strict=True))


def recorded_at(path: Path, first_parent: bool = False) -> list[datetime | None]:
    """When each non-blank line of `path` was first committed (None: not yet); `first_parent`
    as in `_lines_recorded`."""
    return [at for _, at in _lines_recorded(path, first_parent)]


def in_force(root: Path) -> tuple[list[tuple[datetime, dict[str, Any]]], int]:
    """Every decision that counts, with the time it counts from, and how many were late.

    The ledger's promise is "written before the outcome exists", and only the commit shows when
    a line was written. So a committed decision counts from its commit time if that is later than
    its own timestamp (in a normal run: seconds). A line appended afterwards with an old
    timestamp gains nothing: it takes effect when it reached the record. Lines not committed yet
    (today's run, before its commit) keep their timestamp. A decision is left out if a later
    line of the same strategy counts from the same moment or earlier: it was never provably in
    force. `late` = lines recorded more than LATE after their own timestamp."""
    refuse_links(root, DECISIONS)
    kept: dict[str, list[tuple[datetime, dict[str, Any]]]] = {}
    late = 0
    # Rows are parsed from the very bytes whose position gave `at`: no second way of splitting
    # the file into lines that could disagree with it.
    for raw, at in _lines_recorded(root / DECISIONS):
        row: dict[str, Any] = json.loads(raw)
        if row.get("kind") == "close":  # a closed book's final line: no decision
            continue
        if "weights" not in row:  # a private-mode line: its weights are in the opened record
            opened = _OPENED.get(row.get("commitment", ""))
            if opened is None:
                continue
            row = {**row, "weights": opened["weights"]}
        stamped = parse_time(row["time"])
        counts_from = max(stamped, at) if at is not None else stamped
        late += counts_from - stamped > LATE
        mine = kept.setdefault(row["strategy"], [])
        while mine and mine[-1][0] >= counts_from:
            mine.pop()
        mine.append((counts_from, row))
    return sorted((d for ds in kept.values() for d in ds), key=lambda d: d[0]), late
