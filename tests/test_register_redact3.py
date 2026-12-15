"""register-redact-3: stage 3, the last, of `ledger.REDACTED_KEYS`, the idea-level ids
(`ledger.REDACTED_IDEAS`) and the one-off clean-up of `research/tries.md` (`redactions.LOG_ROWS`,
`register.clean_log`). Hashes only in the code; every text below is made up."""

import dataclasses
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

import pytest

from grimstrade import ledger, redactions, register

ROOT = Path(__file__).resolve().parents[1]
HEAD = (
    "| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return | MaxDD | "
    "Turnover/yr |\n|---|---|---|---|---|---|---|---:|---:|---:|---:|\n"
)
A = "| 2026-11-20 10:00 | qqq-call-1 | leg on qqq index | variant | train | 1994-02-01 | 2025-11-09 | 0.41 | +12.0% | 30.1% | 2.0 |"  # noqa: E501
B = "| 2026-11-20 10:01 | qqq-call-1 | leg two on qqq | variant | train | 1994-02-01 | 2025-11-09 | 0.38 |  +9.0% | 31.0% | 2.0 |"  # noqa: E501
C = "| 2026-11-21 09:00 | screen-9 | qqq30 h=4w (ic 0.1) | screen | train | - | - | - | - | - | - |"
PLAIN = "| 2026-11-21 09:05 | screen-9 | plain h=4w | screen | train | - | - | - | - | - | - |"


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def entry(line: str, stage: int, idea_id: str | None = None) -> ledger.Redaction:
    """The list entry a lane computes for a register row of `line` (occurrence 1)."""
    t = register.parse(line, 1)
    assert t is not None
    key = sha(ledger.register_key_variant(t.line, t.variant))
    rid = ledger.OPAQUE_PREFIX + key[:12]
    idea = idea_id or t.idea
    cells = [t.time, idea, rid, t.kind, t.period, t.start, t.end, register.cells(line)[7]]
    new = register.Try(
        t.id, "| " + " | ".join([*cells, "-", "-", "-"]) + " |", t.time, idea, rid, t.kind,
        t.period, t.start, t.end, t.sharpe,
    )  # fmt: skip
    return ledger.Redaction(key, t.id, sha(new.to_json()), stage)


IDEA = ledger.IdeaRedaction(sha("qqq-call-1"), 3)


@pytest.fixture
def use(monkeypatch: pytest.MonkeyPatch):  # type: ignore[no-untyped-def]
    def apply(listed: list[ledger.Redaction], ideas: list[ledger.IdeaRedaction]) -> None:
        monkeypatch.setattr(ledger, "REDACTED_KEYS", tuple(listed))
        monkeypatch.setattr(ledger, "_LISTED", {r.key: r for r in listed})
        monkeypatch.setattr(ledger, "REDACTED_IDEAS", tuple(ideas))
        monkeypatch.setattr(ledger, "_LISTED_IDEAS", {r.key: r for r in ideas})
        stages = {0} | {r.stage for r in listed} | {r.stage for r in ideas}
        monkeypatch.setattr(ledger, "STAGES", tuple(sorted(stages)))
        monkeypatch.setattr(register, "REDACTIONS", {r.row: r for r in listed})

    return apply


def three(use) -> list[ledger.Redaction]:  # type: ignore[no-untyped-def]
    """A stage-2 key (C) and a stage-3 idea with its two variant keys (A, B)."""
    listed = [entry(C, 2), entry(A, 3, IDEA.id), entry(B, 3, IDEA.id)]
    use(listed, [IDEA])
    return listed


# --- the shipped lists ---


def test_stage_3_is_shipped_and_holds_hashes_only() -> None:
    assert ledger.STAGES == (0, 1, 2, 3, 4)  # stage 4: append-redact-4
    s3 = [r for r in ledger.REDACTED_KEYS if r.stage == 3]
    assert len(s3) == len(redactions.STAGE_3) == 77 and len({r.key for r in s3}) == 77
    assert {r.key for r in s3}.isdisjoint({r.key for r in ledger.REDACTED_KEYS if r.stage < 3})
    assert len({r.row for r in ledger.REDACTED_KEYS}) == len(ledger.REDACTED_KEYS)
    for key, row, redacted in redactions.STAGE_3:
        assert len(key) == len(redacted) == 64 and set(key + redacted) <= set("0123456789abcdef")
        assert register.REDACTIONS[row].key == key
    assert [r.stage for r in ledger.REDACTED_IDEAS] == [3] and len(redactions.IDEAS_STAGE_3) == 1
    assert all(len(k) == 64 for k in redactions.IDEAS_STAGE_3)
    ids = [r.id for r in ledger.REDACTED_KEYS] + [r.id for r in ledger.REDACTED_IDEAS]
    assert all(i.startswith((ledger.OPAQUE_PREFIX, ledger.IDEA_PREFIX)) for i in ids)


def test_log_rows_are_pinned_in_order() -> None:
    rows = redactions.LOG_ROWS
    assert len(rows) == 141
    assert [n for n, _, _ in rows] == sorted({n for n, _, _ in rows})
    assert all(len(b) == len(a) == 64 and b != a for _, b, a in rows)
    # append-redact-4's stage-4 rows (`redactions.LOG_ROWS_4`) are aliased the same way
    assert len(register.LOG_ALIASES) == len({a for _, _, a in (*rows, *redactions.LOG_ROWS_4)})
    heads = redactions.LOG_HEADS
    assert len(heads) == len(ledger.LOG_HEADS) == 32
    head = re.compile(r"(?:[WR]\d+(?: PASS| FAIL)?|PASS|FAIL|wide-\d+ candidate)")
    assert all(head.fullmatch(h) and k in ledger._LISTED for h, k in heads)
    # append-redact-4 adds its listed texts (stage 4) to the same keyed cells
    assert len(ledger._CLEANED_KEYS) == 32 + len(ledger.LOG_TEXTS)
    assert set(ledger._CLEANED_KEYS.values()) == set(ledger.LOG_HEADS) | set(ledger.LOG_TEXTS)


def test_tries_md_rows_are_all_old_or_all_cleaned_and_agree_with_the_register() -> None:
    """The one-off clean-up is all or nothing: each pinned row of `research/tries.md` is in its
    old or its cleaned form, never a third, all in the same form; and they are cleaned exactly
    when the register holds the stage-3 rows redacted (both land in the held commit). Once
    cleaned, a row can never change again: only these two hashes are accepted."""
    lines = (ROOT / register.TRIES_MD).read_text().split("\n")
    forms = set()
    for n, before, after in redactions.LOG_ROWS:
        digest = sha(lines[n - 1].strip())
        assert digest in (before, after), f"research/tries.md:{n}: pinned row changed"
        forms.add(digest == after)
    assert len(forms) == 1, "research/tries.md: the clean-up is applied to only some rows"
    reg = {}
    for raw in (ROOT / register.REGISTER).read_text().splitlines():
        d = json.loads(raw)
        reg[d["id"]] = d["variant"]
    s3 = [r for r in ledger.REDACTED_KEYS if r.stage == 3]
    redacted = {reg.get(r.row) == r.id for r in s3}
    assert len(redacted) == 1, "register: stage 3 redacted on only some rows"
    assert forms == redacted, "research/tries.md cleaned and register redacted must go together"


# --- idea-level ids ---


def test_idea_ids_cover_every_line_of_the_idea_in_one_stage(tmp_path: Path, use) -> None:  # type: ignore[no-untyped-def]
    listed = three(use)
    keys = [ledger.register_key_variant(x, register.cells(x)[2]) for x in (A, B, C)]
    lines = [{"idea": "qqq-call-1", "variant": k, "sharpe": 0.4, "seen": "s"} for k in keys[:2]]
    lines.append({"idea": "qqq-call-1", "variant": None, "sharpe": None, "seen": "s"})
    lines.append({"idea": "screen-9", "variant": keys[2], "sharpe": None, "seen": "s"})
    lines.append({"idea": "screen-9", "variant": "plain h=4w", "sharpe": None, "seen": "s"})
    data = "".join(json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n" for e in lines)
    root = tmp_path / "trail"
    (root / "ledger").mkdir(parents=True)
    (root / ledger.RESEARCH_FLOOR).write_text(data)
    before = ledger._recorded_research(root)
    new, variants, ideas = ledger.opaque_floor_counts(data.encode())
    assert (variants, ideas) == (3, 3)
    assert ledger.opaque_floor_counts(data.encode(), 2)[1:] == (1, 0)  # stage 2 alone
    assert ledger.opaque_floor_counts(new)[1:] == (0, 0)  # twice is once
    assert b"qqq-call-1" not in new and new.count(IDEA.id.encode()) == 3
    assert ledger.migrate_research_floor_counts(root) == (3, 3)
    assert ledger._recorded_research(root) == before  # same keys before and after
    assert ledger.migrate_research_floor(root) == 0
    assert {listed[1].id, listed[2].id} <= {k[1] for k in before}
    assert (IDEA.id, None) in before


def test_tree_and_branch_copies_key_the_idea_by_its_id(tmp_path: Path, use) -> None:  # type: ignore[no-untyped-def]
    three(use)
    (tmp_path / "research" / "register").mkdir(parents=True)
    (tmp_path / ledger.RESEARCH_TRIES).write_text(HEAD + "\n".join([A, B, C, PLAIN]) + "\n")
    (tmp_path / ledger.RESEARCH_IDEAS).write_text(
        "| Idea | Status |\n|---|---|\n| qqq-call-1 | dead |\n"
    )
    keys = ledger.tree_research_keys(tmp_path)
    assert {i for i, _ in keys[ledger.RESEARCH_TRIES][:2]} == {IDEA.id}
    assert keys[ledger.RESEARCH_IDEAS] == [(IDEA.id, "")]
    seen = ledger._visible_research(tmp_path)
    assert (IDEA.id, None) in seen and not any(i == "qqq-call-1" for i, _ in seen)


def test_register_redacts_the_idea_and_refuses_an_unlisted_row_of_it(use) -> None:  # type: ignore[no-untyped-def]
    listed = three(use)
    t = register.parse(A, 1)
    assert t is not None
    done = register.redact(t)
    assert done.idea == IDEA.id and done.variant == listed[1].id and done.id == t.id
    assert "qqq" not in done.line and register.redact(done) == done
    other = register.parse(A.replace("leg on", "third leg on"), 1)
    assert other is not None
    with pytest.raises(register.RegisterError):
        register.redact(other)


# --- the one-off clean-up of research/tries.md ---


def test_clean_line_changes_only_the_variant_and_a_listed_idea(use) -> None:  # type: ignore[no-untyped-def]
    listed = three(use)
    a, c = register.clean_line(A), register.clean_line(C)
    pa, pc = A.split("|"), C.split("|")
    assert a.split("|")[2].strip() == IDEA.id and a.split("|")[3].strip() == listed[1].id
    assert c.split("|")[2] == pc[2] and c.split("|")[3].strip() == listed[0].id
    for new, old in ((a, pa), (c, pc)):
        cells = new.split("|")
        assert len(cells) == len(old)
        assert [x for i, x in enumerate(cells) if i not in (2, 3)] == [
            x for i, x in enumerate(old) if i not in (2, 3)
        ]
    with pytest.raises(register.RegisterError):
        register.clean_line(PLAIN)


def test_clean_log_keeps_ids_keys_and_counts(tmp_path: Path, use, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    three(use)
    rows = [A, B, C, PLAIN, C]  # C twice: two register entries of one key
    text = HEAD + "\n".join(rows) + "\n"
    (tmp_path / "research" / "register").mkdir(parents=True)
    (tmp_path / ledger.RESEARCH_TRIES).write_text(text)
    first = 3  # line number of A
    pinned = tuple(
        (first + i, sha(x), sha(register.clean_line(x))) for i, x in enumerate(rows) if x != PLAIN
    )
    monkeypatch.setattr(redactions, "LOG_ROWS", pinned)
    monkeypatch.setattr(redactions, "LOG_ROWS_4", ())  # append-redact-4's row: not here
    monkeypatch.setattr(register, "LOG_ALIASES", {a: b[:16] for _, b, a in pinned})
    keys = ledger.tree_research_keys(tmp_path)
    census = register.census({"r": Counter(rows)})
    assert register.clean_log(tmp_path) == 4 and register.clean_log(tmp_path) == 0
    cleaned = (tmp_path / ledger.RESEARCH_TRIES).read_text()
    assert "qqq" not in cleaned and cleaned.count(PLAIN) == 1
    assert ledger.tree_research_keys(tmp_path) == keys
    new_rows = [ln for ln in cleaned.splitlines() if ln.startswith("| 20")]
    again = register.census({"r": Counter(new_rows)})
    assert sorted(t.id for t in again) == sorted(t.id for t in census)
    # A row in neither form stops it: no guess.
    (tmp_path / ledger.RESEARCH_TRIES).write_text(cleaned.replace("0.41", "0.42"))
    with pytest.raises(register.RegisterError):
        register.clean_log(tmp_path)


GATE = "| 2026-11-22 09:00 | screen-9 | W7, qqq lead leg h=4w (ic 0.2) **fails** | screen | train | - | - | - | - | - | - |"  # noqa: E501


def gated(use, monkeypatch: pytest.MonkeyPatch, head: str = "W7 FAIL") -> ledger.Redaction:  # type: ignore[no-untyped-def]
    """GATE listed at stage 2, its key pinned with `head` as the head its cleaned row keeps."""
    listed = entry(GATE, 2)
    use([listed], [])
    cleaned = sha(f"{head} {listed.id}".lower())
    monkeypatch.setattr(ledger, "LOG_HEADS", {listed.key: head})
    monkeypatch.setattr(ledger, "_CLEANED_KEYS", {cleaned: listed.key})
    return listed


def test_clean_line_keeps_the_gate_id_verdict_and_key(tmp_path: Path, use, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """runner-slot-1 and the review of 2026-12-15: a cleaned row keeps the gate id its Variant
    started with and its verdict word, so the research tables still find the gate's rows and
    read its outcome; the record and the register key the cleaned cell as the listed key's id,
    so the clean-up changes no key and no register row."""
    listed = gated(use, monkeypatch)
    new = register.clean_line(GATE)
    assert new.split("|")[3] == f" W7 FAIL {listed.id} " and "qqq" not in new
    assert [x for i, x in enumerate(new.split("|")) if i != 3] == [
        x for i, x in enumerate(GATE.split("|")) if i != 3
    ]
    cell = f"w7 fail {listed.id}"
    assert ledger.opaque_variant(cell) == ledger.opaque_variant(cell, 3) == listed.id
    assert ledger.opaque_variant(cell, 2) == cell  # from the clean-up's stage on only
    assert ledger.opaque_variant(f"w7 pass {listed.id}") == f"w7 pass {listed.id}"  # exact only
    old = register.parse(GATE, 1)
    t = register.parse(new, 1)
    assert old is not None and t is not None
    assert register.redact(dataclasses.replace(t, id=old.id)) == register.redact(old)
    (tmp_path / "research" / "register").mkdir(parents=True)
    (tmp_path / ledger.RESEARCH_TRIES).write_text(HEAD + "\n".join([GATE, PLAIN]) + "\n")
    keys = ledger.tree_research_keys(tmp_path)
    pinned = ((3, sha(GATE), sha(new)),)
    monkeypatch.setattr(redactions, "LOG_ROWS", pinned)
    monkeypatch.setattr(redactions, "LOG_ROWS_4", ())  # append-redact-4's row: not here
    monkeypatch.setattr(register, "LOG_ALIASES", {sha(new): sha(GATE)[:16]})
    assert register.clean_log(tmp_path) == 1
    assert ledger.tree_research_keys(tmp_path) == keys


def test_clean_line_refuses_a_gate_id_the_row_does_not_start_with(use, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    gated(use, monkeypatch, head="W70 FAIL")  # "W7," does not start with "W70"
    with pytest.raises(register.RegisterError):
        register.clean_line(GATE)


def test_clean_log_on_the_real_log_keeps_every_gate_row_and_every_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The clean-up applied to a copy of the real `research/tries.md` (141 rows in the held
    state, none once the held commit has landed): test_ledgerconsistency1's invariant (every
    parsed id is a gate, every gate has a row) holds after it, each pinned row parses to the same
    gate id and verdict before and after (27 carry a gate id), `ledgerconsistency1.audit` reads
    every gate the same (its rows, their verdicts, its name rows), and the file's research keys
    are unchanged. runner-slot-1 (2026-12-15) found the first clean-up dropped 27 rows' gate ids
    (24 gates without a row); the review of the fix found 25 gates' rows lost their verdict."""
    import test_ledgerconsistency1 as tlc

    lc = tlc.lc
    real = (ROOT / register.TRIES_MD).read_text()
    research = tmp_path / "research"
    research.mkdir()
    for entry_ in (ROOT / "research").iterdir():  # the audit reads gate-null.md, cards, records
        if entry_.name != "tries.md":
            (research / entry_.name).symlink_to(entry_)
    copy = tmp_path / register.TRIES_MD
    copy.write_text(real)

    def audit() -> dict[str, object]:
        a = lc.audit(research)
        a["dup_rows"] = sorted(where for _, where in a["dup_rows"])  # line numbers, not texts
        return dict(a)

    keys = ledger.tree_research_keys(tmp_path)
    before = audit()
    register.clean_log(tmp_path)
    assert audit() == before
    old, new = real.split("\n"), copy.read_text().split("\n")
    assert len(new) == len(old)
    gates = 0
    for n, _, after in redactions.LOG_ROWS:
        assert sha(new[n - 1].strip()) == after
        gate = lc.row_gate_id(register.cells(new[n - 1])[2])
        assert gate == lc.row_gate_id(register.cells(old[n - 1])[2])
        if gate is not None:
            assert lc.tries_verdict(new[n - 1]) == lc.tries_verdict(old[n - 1])
        gates += gate is not None
    assert gates == 27
    assert ledger.tree_research_keys(tmp_path) == keys
    monkeypatch.setattr(tlc, "TRIES", copy)
    tlc.test_every_parsed_id_is_a_gate_and_every_gate_has_a_row()


# --- the append-only check: stage 3 in full, in order ---


@pytest.fixture
def staged(tmp_path: Path, use) -> Path:  # type: ignore[no-untyped-def]
    three(use)
    root = tmp_path / "trail"
    (root / "ledger").mkdir(parents=True)
    git(root, "init", "-q", "-b", "paper-trail")
    keys = [ledger.register_key_variant(x, register.cells(x)[2]) for x in (A, B, C)]
    lines = [{"idea": "qqq-call-1", "variant": k, "sharpe": None, "seen": "s"} for k in keys[:2]]
    lines.append({"idea": "qqq-call-1", "variant": None, "sharpe": None, "seen": "s"})
    lines.append({"idea": "screen-9", "variant": keys[2], "sharpe": None, "seen": "s"})
    text = "".join(json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n" for e in lines)
    (root / ledger.RESEARCH_FLOOR).write_text(text)
    git(root, "add", "-A")
    git(root, "commit", "-qm", "day 1")
    return root


def test_stage_3_in_full_after_stage_2_passes(staged: Path) -> None:
    path = staged / ledger.RESEARCH_FLOOR
    original = path.read_bytes()
    path.write_bytes(ledger.opaque_floor(original, 2)[0])
    git(staged, "commit", "-qam", "stage 2")
    path.write_bytes(ledger.opaque_floor(path.read_bytes(), 3)[0] + b'{"appended":1}\n')
    git(staged, "commit", "-qam", "stage 3 and a new line")
    assert ledger.check_append_only(path) == 3
    git(staged, "reset", "-q", "--hard", "HEAD~2")
    path.write_bytes(ledger.opaque_floor(original)[0])  # all stages at once
    git(staged, "commit", "-qam", "all")
    assert ledger.check_append_only(path) == 2


@pytest.mark.parametrize("case", ["variants without the idea", "idea without variants",
                                  "stage 3 before stage 2", "idea on one line only"])  # fmt: skip
def test_part_of_stage_3_is_refused(staged: Path, case: str) -> None:
    path = staged / ledger.RESEARCH_FLOOR
    data = path.read_bytes()
    full3 = ledger.opaque_floor(data)[0]
    two = ledger.opaque_floor(data, 2)[0]
    if case == "variants without the idea":
        new = full3.replace(IDEA.id.encode(), b"qqq-call-1")
    elif case == "idea without variants":
        new = two.replace(b'"idea":"qqq-call-1"', f'"idea":"{IDEA.id}"'.encode())
    elif case == "stage 3 before stage 2":
        c = ledger.register_key_variant(C, register.cells(C)[2])
        new = full3.replace(json.dumps(ledger.opaque_variant(c)).encode(), json.dumps(c).encode())
    else:
        new = full3.replace(IDEA.id.encode(), b"qqq-call-1", 1)
    assert new != data and new != full3
    path.write_bytes(new)
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)
