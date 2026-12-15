"""append-redact-4: stage 4 of `ledger.REDACTED_KEYS`, one documented one-off (CoS rulings
2026-12-15): a data-error note row that quoted values of a series whose terms let no series be
republished. Everything is keyed on the CLEANED form (`redactions.STAGE_4_TEXTS`: the note with
each removed value replaced by a marker): the listed key, the opaque id and the register row's id
come from public text only, never from a hash of the old text (a hash of three short numbers is as
good as the numbers). No test prints the old row: checks on it are bools computed first, so a
failure shows a fixed message only."""

import dataclasses
import hashlib
import json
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


# --- the shipped lists: public text and hashes of public text only ---


def test_stage_4_is_one_key_derived_from_its_cleaned_text() -> None:
    assert ledger.STAGES == (0, 1, 2, 3, 4)
    assert len(S4) == len(redactions.STAGE_4) == len(redactions.STAGE_4_TEXTS) == 1
    ((text, count),) = redactions.STAGE_4_TEXTS
    (r,) = S4
    assert count == text.count(MARK) == 3 and "|" not in text and text == text.strip()
    assert r.key == sha(text.lower()) and r.id == ledger.OPAQUE_PREFIX + sha(text.lower())[:12]
    assert set(ledger.STAGE_4_KEYS) == {r.key}
    assert {r.key for r in S4}.isdisjoint({r.key for r in ledger.REDACTED_KEYS if r.stage < 4})
    assert register.REDACTIONS[r.row] is r
    ((n, after),) = redactions.LOG_ROWS_4
    assert r.row == after[:16] + "-1"  # the register id is the cleaned line's own hash
    assert not {n} & {m for m, _, _ in redactions.LOG_ROWS}
    assert len(after) == len(r.redacted) == 64
    assert set(after + r.redacted) <= set("0123456789abcdef")
    assert after not in register.LOG_ALIASES  # stage 4 needs no alias to an old id
    assert not set(ledger.STAGE_4_KEYS) & set(ledger._CLEANED_KEYS.values())


def test_values_only_removed_counts_the_values() -> None:
    f = ledger.values_only_removed
    old = "a spike 1857-10 (4.81, 5.2, 4.9 $/x): acf -0.1"
    new = f"a spike 1857-10 ({MARK}, {MARK}, {MARK} $/x): acf -0.1"
    assert f(old, new, MARK, 3)
    assert not f(old, new, MARK, 2) and not f(old, new, MARK, 4)  # the count is checked
    assert not f(old, new.replace("acf", "ACF"), MARK, 3)  # any other change
    assert not f(old.replace("4.81", "high"), new, MARK, 3)  # a word, not a number
    assert not f(old.replace("4.81", "-4.81"), new, MARK, 3)  # a sign
    assert not f(old.replace("4.81", "4.81, 1"), new, MARK, 3)  # two numbers in a slot
    assert not f(old, old, MARK, 3)  # no marker


def test_the_cleaned_text_is_keyed_exactly_and_only_from_stage_4() -> None:
    (r,) = S4
    ((text, _),) = redactions.STAGE_4_TEXTS
    cell = text.lower()
    assert ledger.opaque_variant(cell) == r.id == ledger.opaque_variant(cell, 4)
    assert ledger.opaque_variant(cell, 3) == cell
    filled = cell.replace(MARK.lower(), "4.8")  # made-up numbers in all three slots
    assert ledger.opaque_variant(filled) == r.id and ledger.opaque_variant(filled, 3) == filled
    assert ledger.listed_key(filled) == ledger.listed_key(cell) == r.key
    two = cell.replace(MARK.lower(), "4.8", 2)  # two values and one marker: neither form
    assert ledger.opaque_variant(two) == two
    for other in (cell + ".", cell.upper(), filled.replace("acf", "ACF")):
        assert ledger.opaque_variant(other) == other
    assert ledger.opaque_variant(r.id) == r.id  # an id stays an id


# --- made-up rows ---

TEXT = f"note: spike ({MARK}, {MARK} $/x), acf -0.1"
NOTE = "| 2026-11-25 23:27 | fx-peg-9 | note: spike (4.81, 5.2 $/x), acf -0.1 | note | train | - | - | - | - | - | - |"  # noqa: E501
CLEAN = NOTE.replace("4.81, 5.2", f"{MARK}, {MARK}")


def listed_note(monkeypatch: pytest.MonkeyPatch, pin: int = 3) -> ledger.Redaction:
    """NOTE listed at stage 4 (after a made-up stage-3 key) by its cleaned form only."""
    key = sha(TEXT.lower())
    rid = ledger.OPAQUE_PREFIX + key[:12]
    t = register.parse(CLEAN, 1)
    assert t is not None
    row = sha(CLEAN)[:16] + "-1"
    cells = [t.time, t.idea, rid, t.kind, t.period, t.start, t.end, "-", "-", "-", "-"]
    new = register.Try(
        row, "| " + " | ".join(cells) + " |", t.time, t.idea, rid, t.kind, t.period, t.start,
        t.end, t.sharpe,
    )  # fmt: skip
    r = ledger.Redaction(key, row, sha(new.to_json()), 4)
    three = ledger.Redaction(sha("other key"), "0000000000000000-1", sha("x"), 3)
    listed = [three, r]
    monkeypatch.setattr(ledger, "REDACTED_KEYS", tuple(listed))
    monkeypatch.setattr(ledger, "_LISTED", {e.key: e for e in listed})
    monkeypatch.setattr(ledger, "STAGES", (0, 3, 4))
    monkeypatch.setattr(ledger, "STAGE_4_KEYS", {key: (TEXT.lower(), MARK.lower(), 2)})
    monkeypatch.setattr(ledger, "LOG_HEADS", {})
    monkeypatch.setattr(ledger, "_CLEANED_KEYS", {})
    monkeypatch.setattr(redactions, "STAGE_4_TEXTS", ((TEXT, 2),))
    monkeypatch.setattr(redactions, "LOG_ROWS", ())
    monkeypatch.setattr(redactions, "LOG_ROWS_4", ((pin, sha(CLEAN)),))
    monkeypatch.setattr(register, "LOG_ALIASES", {})
    monkeypatch.setattr(register, "REDACTIONS", {e.row: e for e in listed})
    return r


def test_both_forms_are_one_try_with_the_cleaned_line_id(monkeypatch: pytest.MonkeyPatch) -> None:
    r = listed_note(monkeypatch)
    old, new = register.parse(NOTE, 1), register.parse(CLEAN, 1)
    assert old is not None and new is not None
    assert old.id == new.id == r.row  # neither is the old line's own hash
    assert old.id != register.line_hash(NOTE) + "-1"
    assert register.clean4_line(NOTE) == CLEAN == register.clean4_line(CLEAN)
    assert register.clean_line(NOTE) == CLEAN
    # another time, or a third number, is not this row
    assert register.clean4_line(NOTE.replace("23:27", "23:28")) is None
    assert register.clean4_line(NOTE.replace("5.2 $", "5.2, 6 $")) is None
    # the register keeps the bare id, from either form
    for t in (old, new):
        red = register.redact(t)
        assert red.variant == r.id and sha(red.to_json()) == r.redacted


def test_an_old_register_row_is_read_under_the_cleaned_id(monkeypatch: pytest.MonkeyPatch) -> None:
    r = listed_note(monkeypatch)
    t = register.parse(NOTE, 1)
    assert t is not None
    written = dataclasses.replace(t, id=register.line_hash(NOTE) + "-1").to_json()
    (read,) = register.read_register(written + "\n", "reg")
    assert read.id == r.row and read.line == NOTE
    forged = written.replace("fx-peg-9", "fx-peg-8")  # a hand edit under the old id
    with pytest.raises(register.RegisterError):
        register.read_register(forged + "\n", "reg")
    red = register.redact(read).to_json()
    assert register.read_register(red + "\n", "reg")[0].id == r.row


def test_clean_log_pins_line_and_cleaned_hash(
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
    keys = ledger.tree_research_keys(tmp_path)[register.TRIES_MD]
    assert keys == [("fx-peg-9", r.id)]
    assert register.clean_log(tmp_path) == 1
    assert path.read_text() == head + CLEAN + "\n"
    assert register.clean_log(tmp_path) == 0
    assert ledger.tree_research_keys(tmp_path)[register.TRIES_MD] == keys
    path.write_text(head + NOTE.replace("acf", "ACF") + "\n")  # neither form
    with pytest.raises(register.RegisterError):
        register.clean_log(tmp_path)
    path.write_text(head + "| 2026-01-01 00:00 | x | y | note | train | - | - | - | - | - | - |\n")
    with pytest.raises(register.RegisterError):  # the pinned line holds another row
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


# --- the real tree (bools only on the old row: no failure prints it) ---


def real_row() -> tuple[int, str, str]:
    ((n, after),) = redactions.LOG_ROWS_4
    line = (ROOT / register.TRIES_MD).read_text().split("\n")[n - 1].strip()
    return n, line, after


def old_derived(line: str) -> list[str]:
    """Every hash of the old row a careless design would publish (and its id prefixes)."""
    t = register.parse(line, 1)
    assert t is not None
    variant = ledger.register_key_variant(line, t.variant)
    out = []
    for h in (sha(variant), sha(line), register.line_hash(line)):
        out += [h, h[:12], h[:16]]
    return out


def test_the_real_row_is_old_or_cleaned_and_agrees_with_the_register() -> None:
    """The stage-4 row of `research/tries.md` is in its old or its cleaned form (it cleans to
    the pinned hash), never a third; it is cleaned exactly when the register holds its row
    redacted (both land in the held commit, research/append-redact-4.md)."""
    _, line, after = real_row()
    (r,) = S4
    cleaned = register.clean4_line(line)
    found = cleaned is not None and sha(cleaned) == after
    assert found, "research/tries.md: the stage-4 row is in neither form"
    assert cleaned is not None
    is_clean = cleaned == line
    t = register.parse(line, 1)
    parsed = t is not None and t.id == r.row
    assert parsed, "stage-4 row: not parsed to the cleaned line's id"
    assert t is not None
    keyed = ledger.opaque_variant(ledger.register_key_variant(line, t.variant)) == r.id
    assert keyed, "stage-4 row: not keyed as the listed id"
    regs = {x.id: x for x in register.read_register((ROOT / register.REGISTER).read_text(), "r")}
    redacted = regs[r.row].variant == r.id
    assert is_clean == redacted, "tries.md and register must go together"
    source = (ROOT / "src/grimstrade/redactions.py").read_text()
    leaked = any(h in source for h in old_derived(line)) if not is_clean else False
    assert not leaked, "redactions.py holds a hash derived from the old row"


def test_held_step_on_a_copy_leaves_nothing_derived_from_the_values(tmp_path: Path) -> None:
    """The held step simulated on a copy of the real tree: `clean_log` and the register's
    regeneration of its rows (read, redact, write). Afterwards neither log holds the removed
    values nor any hash or id derived from the old row; the research keys and register ids are
    the same; and the private-name guard's matcher finds nothing in either whole log (no start
    line) nor in any research key (allow list only, not the dated `existing` note): the P8-form
    codes went with register-redact-3's held step."""
    import test_no_downloaded_data as guard

    reg = guard.private_registry()
    n, line, after = real_row()
    (r,) = S4
    for rel in (register.TRIES_MD, register.REGISTER.as_posix(), ledger.RESEARCH_IDEAS):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes((ROOT / rel).read_bytes())
    old_form = register.clean4_line(line) != line
    probes: list[str] = []
    if old_form:
        t = register.parse(line, 1)
        assert t is not None
        text = redactions.STAGE_4_TEXTS[0][0]
        parts = text.split(MARK)
        rest = t.variant[len(parts[0]) : len(t.variant) - len(parts[-1])]
        for mid in parts[1:-1]:
            rest = rest.replace(mid, "\n", 1)
        values = rest.split("\n")
        three = len(values) == 3  # never shown on failure
        assert three, "stage-4 row: not three values"
        probes = [f"({', '.join(values)} $/", *old_derived(line)]
    keys = ledger.tree_research_keys(tmp_path)
    old_tries = (tmp_path / register.TRIES_MD).read_text().split("\n")
    changed = register.clean_log(tmp_path)
    assert changed == (1 if old_form else 0)
    new_tries = (tmp_path / register.TRIES_MD).read_text().split("\n")
    differ = [i + 1 for i, (a, b) in enumerate(zip(old_tries, new_tries, strict=True)) if a != b]
    assert differ == ([n] if old_form else [])
    pinned = sha(new_tries[n - 1].strip()) == after
    assert pinned, "stage-4 row: not in its pinned cleaned form"
    rpath = tmp_path / register.REGISTER
    old_reg = register.read_register(rpath.read_text(), "register")
    new_reg = [register.redact(t) for t in old_reg]
    rpath.write_text("".join(t.to_json() + "\n" for t in new_reg))
    assert [t.id for t in new_reg] == [t.id for t in old_reg]
    moved = [t.id for t, u in zip(old_reg, new_reg, strict=True) if t != u]
    assert moved == ([r.row] if old_form else [])
    reread = register.read_register(rpath.read_text(), "register") == new_reg
    assert reread, "the regenerated register does not read back"
    same_keys = ledger.tree_research_keys(tmp_path) == keys
    assert same_keys, "the held step changed a research key"
    for rel in (register.TRIES_MD, register.REGISTER.as_posix()):
        after_text = (tmp_path / rel).read_text()
        still = any(p in after_text for p in probes)
        assert not still, f"{rel}: a removed value or an old-derived hash is still there"
    if probes:
        seen = probes[0] in (ROOT / register.TRIES_MD).read_text()
        assert seen, "the value check would not have seen the values"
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
