"""append-redact-4: stage 4 of `ledger.REDACTED_KEYS`, one documented one-off (CoS ruling
2026-12-15 15:10): a data-error note row that quoted values of a series whose terms let no series
be republished. Its key is listed by hash (record and register keep the opaque id); its row of
`research/tries.md` keeps the note with each removed value replaced by a marker
(`redactions.LOG_TEXTS`, `redactions.LOG_ROWS_4`, `register.clean_line`). No test prints a
removed value: they are read from the tree at run time (held state) and only compared."""

import dataclasses
import hashlib
import json
import re
import subprocess
from pathlib import Path

import pytest

from grimstrade import ledger, redactions, register

ROOT = Path(__file__).resolve().parents[1]
MARK = redactions.VALUE_REMOVED
S4 = [r for r in ledger.REDACTED_KEYS if r.stage == 4]


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def removed(old: str, text: str) -> tuple[str, ...] | None:
    """The values `text` (a listed cell) removed from `old`, or None if `old` is not `text` with
    numbers where the markers stand."""
    pat = "([0-9]+(?:\\.[0-9]+)?)".join(re.escape(p) for p in text.split(MARK))
    m = re.fullmatch(pat, old)
    return m.groups() if m else None


# --- the shipped lists ---


def test_stage_4_is_one_listed_key_with_its_text_and_row() -> None:
    assert ledger.STAGES == (0, 1, 2, 3, 4)
    assert len(S4) == len(redactions.STAGE_4) == 1
    assert {r.key for r in S4}.isdisjoint({r.key for r in ledger.REDACTED_KEYS if r.stage < 4})
    for key, row, redacted in redactions.STAGE_4:
        assert len(key) == len(redacted) == 64 and set(key + redacted) <= set("0123456789abcdef")
        assert register.REDACTIONS[row].key == key
    assert set(ledger.LOG_TEXTS) == {r.key for r in S4}
    assert not set(ledger.LOG_TEXTS) & set(ledger.LOG_HEADS)
    assert len(redactions.LOG_ROWS_4) == 1
    assert not {n for n, _, _ in redactions.LOG_ROWS_4} & {n for n, _, _ in redactions.LOG_ROWS}
    for _, before, after in redactions.LOG_ROWS_4:
        assert len(before) == len(after) == 64 and before != after
        assert register.LOG_ALIASES[after] == before[:16]
    for text in ledger.LOG_TEXTS.values():
        assert text.count(MARK) == 3 and "|" not in text and text == text.strip()


def test_the_listed_text_is_keyed_exactly_and_only_from_stage_4() -> None:
    """The cleaned cell maps to the listed key's id by its exact SHA-256 (no pattern), and only
    from stage 4 on: a record or branch carrying it before then keeps it as it is."""
    (r,) = S4
    cell = ledger.LOG_TEXTS[r.key].lower()
    assert ledger.opaque_variant(cell) == r.id
    assert ledger.opaque_variant(cell, 4) == r.id
    assert ledger.opaque_variant(cell, 3) == cell
    # one character off, a value put back in place of a marker, or the marker's case: not keyed
    assert ledger.opaque_variant(cell + ".") == cell + "."
    back = cell.replace(MARK.lower(), "4.8", 1)
    assert ledger.opaque_variant(back) == back
    assert ledger.opaque_variant(cell.upper()) == cell.upper()
    assert ledger.opaque_variant(r.id) == r.id  # an id stays an id


def test_values_only_removed() -> None:
    old = "a spike 1857-10 (4.81, 5.2, 4.9 $/x): acf -0.1"
    new = f"a spike 1857-10 ({MARK}, {MARK}, {MARK} $/x): acf -0.1"
    assert register.values_only_removed(old, new)
    assert not register.values_only_removed(old, new.replace("acf", "ACF"))  # other change
    assert not register.values_only_removed(old.replace("4.81", "high"), new)  # a word removed
    assert not register.values_only_removed(old, old)  # no marker
    assert not register.values_only_removed(old, f"a spike 1857-10 ({MARK} $/x): acf -0.1")


# --- made-up rows ---

NOTE = "| 2026-11-25 23:27 | fx-peg-9 | note: spike (4.81, 5.2 $/x), acf -0.1 | note | train | - | - | - | - | - | - |"  # noqa: E501
TEXT = f"note: spike ({MARK}, {MARK} $/x), acf -0.1"


def listed_note(monkeypatch: pytest.MonkeyPatch) -> ledger.Redaction:
    """NOTE listed at stage 4 (after a made-up stage-3 key) with TEXT as its cleaned cell."""
    t = register.parse(NOTE, 1)
    assert t is not None
    key = sha(ledger.register_key_variant(t.line, t.variant))
    rid = ledger.OPAQUE_PREFIX + key[:12]
    cells = [t.time, t.idea, rid, t.kind, t.period, t.start, t.end, "-", "-", "-", "-"]
    new = register.Try(
        t.id, "| " + " | ".join(cells) + " |", t.time, t.idea, rid, t.kind, t.period, t.start,
        t.end, t.sharpe,
    )  # fmt: skip
    r = ledger.Redaction(key, t.id, sha(new.to_json()), 4)
    three = ledger.Redaction(sha("other key"), "0000000000000000-1", sha("x"), 3)
    listed = [three, r]
    monkeypatch.setattr(ledger, "REDACTED_KEYS", tuple(listed))
    monkeypatch.setattr(ledger, "_LISTED", {e.key: e for e in listed})
    monkeypatch.setattr(ledger, "STAGES", (0, 3, 4))
    monkeypatch.setattr(ledger, "LOG_TEXTS", {key: TEXT})
    monkeypatch.setattr(ledger, "LOG_HEADS", {})
    monkeypatch.setattr(ledger, "_CLEANED_KEYS", {sha(TEXT.lower()): key})
    monkeypatch.setattr(register, "REDACTIONS", {e.row: e for e in listed})
    return r


def test_clean_line_keeps_the_note_less_its_values(monkeypatch: pytest.MonkeyPatch) -> None:
    r = listed_note(monkeypatch)
    new = register.clean_line(NOTE)
    assert register.cells(new)[2] == TEXT
    assert [c for i, c in enumerate(register.cells(new)) if i != 2] == [
        c for i, c in enumerate(register.cells(NOTE)) if i != 2
    ]
    assert "4.81" not in new and "5.2 " not in new
    t = register.parse(new, 1)
    assert t is not None
    assert ledger.opaque_variant(t.variant.strip().lower()) == r.id
    # the register keeps the bare id for the row, from the old line and from the cleaned one
    old_t = register.parse(NOTE, 1)
    assert old_t is not None
    assert register.redact(old_t).variant == r.id
    assert sha(register.redact(old_t).to_json()) == r.redacted
    aliased = dataclasses.replace(t, id=r.row)  # the cleaned line keeps the old id
    assert register.redact(aliased).variant == r.id


def test_clean_line_refuses_a_text_that_changes_more_than_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    listed_note(monkeypatch)
    monkeypatch.setattr(ledger, "LOG_TEXTS", {k: TEXT + " more" for k in ledger.LOG_TEXTS})
    with pytest.raises(register.RegisterError):
        register.clean_line(NOTE)


def test_clean_log_pins_the_row_and_keeps_its_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    r = listed_note(monkeypatch)
    head = (
        "| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return | MaxDD | "
        "Turnover/yr |\n|---|---|---|---|---|---|---|---:|---:|---:|---:|\n"
    )
    (tmp_path / "research").mkdir()
    path = tmp_path / register.TRIES_MD
    path.write_text(head + NOTE + "\n")
    cleaned = register.clean_line(NOTE)
    pinned = ((3, sha(NOTE), sha(cleaned)),)
    monkeypatch.setattr(redactions, "LOG_ROWS", ())
    monkeypatch.setattr(redactions, "LOG_ROWS_4", pinned)
    monkeypatch.setattr(register, "LOG_ALIASES", {sha(cleaned): sha(NOTE)[:16]})
    keys = ledger.tree_research_keys(tmp_path)[register.TRIES_MD]
    assert keys == [("fx-peg-9", r.id)]
    assert register.clean_log(tmp_path) == 1
    assert register.clean_log(tmp_path) == 0
    assert ledger.tree_research_keys(tmp_path)[register.TRIES_MD] == keys
    t = register.parse(cleaned, 1)
    assert t is not None and t.id == r.row  # same register id: no new try
    path.write_text(head + NOTE.replace("acf", "ACF") + "\n")
    with pytest.raises(register.RegisterError):
        register.clean_log(tmp_path)


# --- the append-only check: stage 4 in full, after stage 3 ---


@pytest.fixture
def trail(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, ledger.Redaction]:
    r = listed_note(monkeypatch)
    root = tmp_path / "trail"
    (root / "ledger").mkdir(parents=True)
    git(root, "init", "-q", "-b", "paper-trail")
    key = ledger.register_key_variant(NOTE, register.cells(NOTE)[2])
    lines = [
        {"idea": "fx-peg-9", "variant": key, "sharpe": None, "seen": "s"},
        {"idea": "other", "variant": "other key", "sharpe": None, "seen": "s"},
        {"idea": "plain", "variant": "plain", "sharpe": None, "seen": "s"},
    ]
    text = "".join(json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n" for e in lines)
    (root / ledger.RESEARCH_FLOOR).write_text(text)
    git(root, "add", "-A")
    git(root, "commit", "-qm", "day 1")
    return root, r


def test_stage_4_after_stage_3_or_at_once_passes(trail: tuple[Path, ledger.Redaction]) -> None:
    root, r = trail
    path = root / ledger.RESEARCH_FLOOR
    original = path.read_bytes()
    assert ledger.opaque_floor_counts(original, 3)[1:] == (1, 0)
    path.write_bytes(ledger.opaque_floor(original, 3)[0])
    git(root, "commit", "-qam", "stage 3")
    new, variants, ideas = ledger.opaque_floor_counts(path.read_bytes())
    assert (variants, ideas) == (1, 0) and r.id.encode() in new and b"4.81" not in new
    path.write_bytes(new + b'{"appended":1}\n')
    git(root, "commit", "-qam", "stage 4 and a new line")
    assert ledger.check_append_only(path) == 3
    git(root, "reset", "-q", "--hard", "HEAD~2")
    assert ledger.migrate_research_floor_counts(root) == (2, 0)  # both stages at once
    git(root, "commit", "-qam", "all")
    assert ledger.check_append_only(path) == 2
    assert ledger.migrate_research_floor(root) == 0


def test_stage_4_before_stage_3_is_refused(trail: tuple[Path, ledger.Redaction]) -> None:
    root, r = trail
    path = root / ledger.RESEARCH_FLOOR
    data = path.read_bytes()
    key = ledger.register_key_variant(NOTE, register.cells(NOTE)[2])
    new = data.replace(json.dumps(key).encode(), json.dumps(r.id).encode())
    assert new != data
    path.write_bytes(new)
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)


# --- the real tree ---


def real_row() -> tuple[int, str, str, str]:
    ((n, before, after),) = redactions.LOG_ROWS_4
    line = (ROOT / register.TRIES_MD).read_text().split("\n")[n - 1].strip()
    return n, line, before, after


def test_the_real_row_is_old_or_cleaned_and_agrees_with_the_register() -> None:
    """The stage-4 row of `research/tries.md` is in its old or its cleaned form, never a third;
    it is cleaned exactly when the register holds its row redacted (both land in the held
    commit, research/append-redact-4.md)."""
    _, line, before, after = real_row()
    digest = sha(line)
    assert digest in (before, after), "research/tries.md: the stage-4 row changed"
    reg = {}
    for raw in (ROOT / register.REGISTER).read_text().splitlines():
        d = json.loads(raw)
        reg[d["id"]] = d["variant"]
    (r,) = S4
    assert (digest == after) == (reg.get(r.row) == r.id), "tries.md and register must go together"
    # Every check on the real row is a bool computed first: on failure pytest would otherwise
    # print the old row (and the removed values) into a public CI log (review-608 F1).
    t = register.parse(line, 1)
    parsed = t is not None and t.id == r.row
    assert parsed, "stage-4 row: not parsed to its register id"
    assert t is not None
    variant = ledger.register_key_variant(line, t.variant)
    keyed = ledger.opaque_variant(variant) == r.id
    assert keyed, "stage-4 row: not keyed as the listed id"
    if digest == before:
        listed = sha(variant) == r.key
        assert listed, "stage-4 row: key mismatch"
        cleaned = register.clean_line(line)
        pinned = cleaned != line and sha(cleaned) == after
        assert pinned, "stage-4 row: clean_line does not give the pinned row"
        found = removed(t.variant, ledger.LOG_TEXTS[r.key])
        three = found is not None and len(found) == 3  # never shown on failure
        assert three, "stage-4 row: not three values removed"
    else:
        text = t.variant == ledger.LOG_TEXTS[r.key]
        assert text, "stage-4 row: cleaned cell is not the listed text"


def test_held_step_on_a_copy_removes_the_values_and_names_nothing(tmp_path: Path) -> None:
    """The held step simulated on a copy of the real tree: `clean_log` and the register's
    redaction. Afterwards neither log holds the removed values (looked up from the old row at run
    time, compared only), the research keys are the same, and the private-name guard's matcher
    finds nothing in either whole log (no start line) nor in any research key (allow list only,
    not the dated `existing` note): the P8-form codes went with register-redact-3's held step."""
    import test_no_downloaded_data as guard

    reg = guard.private_registry()
    n, line, before, after = real_row()
    (r,) = S4
    for rel in (register.TRIES_MD, register.REGISTER.as_posix(), ledger.RESEARCH_IDEAS):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes((ROOT / rel).read_bytes())
    values: tuple[str, ...] = ()
    if sha(line) == before:
        t = register.parse(line, 1)
        assert t is not None
        values = removed(t.variant, ledger.LOG_TEXTS[r.key]) or ()
        three = len(values) == 3  # never shown on failure
        assert three
    quoted = f"({', '.join(values)} $/" if values else None
    keys = ledger.tree_research_keys(tmp_path)
    old_tries = (tmp_path / register.TRIES_MD).read_text().split("\n")
    changed = register.clean_log(tmp_path)
    assert changed == (1 if values else 0)
    new_tries = (tmp_path / register.TRIES_MD).read_text().split("\n")
    assert len(new_tries) == len(old_tries)
    differ = [i + 1 for i, (a, b) in enumerate(zip(old_tries, new_tries, strict=True)) if a != b]
    assert differ == ([n] if values else [])
    pinned = sha(new_tries[n - 1].strip()) == after  # bools only: no row text in a CI log
    assert pinned, "stage-4 row: not in its pinned cleaned form"
    rpath = tmp_path / register.REGISTER
    old_reg = register.read_register(rpath.read_text(), "register")
    new_reg = [register.redact(t) for t in old_reg]
    rpath.write_text("".join(t.to_json() + "\n" for t in new_reg))
    assert [t.id for t in new_reg] == [t.id for t in old_reg]
    moved = [t.id for t, u in zip(old_reg, new_reg, strict=True) if t != u]
    assert moved == ([r.row] if values else [])
    same_keys = ledger.tree_research_keys(tmp_path) == keys
    assert same_keys, "the held step changed a research key"
    for rel in (register.TRIES_MD, register.REGISTER.as_posix()):
        text = (tmp_path / rel).read_text()
        still = quoted is not None and quoted in text
        assert not still, f"{rel}: the removed values are still there"
        if quoted is not None:
            seen = quoted in (ROOT / rel).read_text()
            assert seen, f"{rel}: the check would not have seen the values"
    allow = guard.Excuses(guard.excuses(reg).runs)
    paths = [register.TRIES_MD, register.REGISTER.as_posix()]
    saved = dict(guard.LOG_CHECKED_FROM)
    try:
        guard.LOG_CHECKED_FROM.clear()
        bad = guard.named(paths, guard.name_patterns(reg), allow, root=tmp_path)
    finally:
        guard.LOG_CHECKED_FROM.update(saved)
    assert not bad, "lines of the cleaned logs hit the private matcher: " + ", ".join(bad)
    keys_bad = guard.named_keys(ledger.tree_research_keys(tmp_path), guard.key_patterns(reg), allow)
    assert not keys_bad, "research keys hit the private matcher: " + ", ".join(keys_bad)
