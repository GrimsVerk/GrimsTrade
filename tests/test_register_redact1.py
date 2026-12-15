"""register-redact-1: research keys listed by hash (`ledger.REDACTED_KEYS`) get trail-privacy-1's
opaque id in the record and in the generated register.

The list holds hashes only. The record (`paper-trail`'s research floor) replaces a listed variant
by `src-<12 hex>` in the same migration as the video links, in stages the append-only check
accepts in full; the register keeps the row's id and replaces its text at regeneration; a branch
that still shows the old text maps to the same id. Every text below is made up."""

import hashlib
import json
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from grimstrade import ledger, register, run_daily

NOW = datetime(2026, 12, 9, 4, 0, tzinfo=UTC)
NAMED = "rule from made-up source qqq, window 20"  # stands for a variant that names a source
LINKED = "from a talk: youtu.be/aaaaaaaaaaa at 12:00, rule x"
PLAIN = "plain variant, no link"
HEAD = (
    "| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return | MaxDD | Turn |\n"
    "|---|---|---|---|---|---|---|---:|---:|---:|---:|\n"
)
OLD_ROW = f"| 2026-12-08 22:20 | made-up idea | {NAMED} | note | - | - | - | - | - | - | - |"
OTHER = "| 2026-12-08 22:30 | made-up idea | other | variant | train | 2000-01-01 | 2020-12-31 | 0.4 | 1 | 2 | 3 |"  # noqa: E501
# A misshapen row (a literal bar in the variant): the record keys it by its whole line.
BAR_ROW = "| 2026-12-08 22:40 | bar idea | qqq says abs|t| big | note | - | - | - | - | - | - | - |"


def git(repo: Path, *args: str) -> str:
    out = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    return out.stdout.decode().strip()


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def sid(s: str) -> str:
    return "src-" + sha(s)[:12]


def entry(row_line: str, stage: int = 1) -> ledger.Redaction:
    """The list entry for `row_line` as its first occurrence, computed as a lane would."""
    t = register.parse(row_line, 1)
    assert t is not None
    key = ledger.register_key_variant(t.line, t.variant)
    stub = ledger.Redaction(sha(key), t.id, "", stage)
    new = register.Try(
        t.id,
        "| " + " | ".join([t.time, t.idea, stub.id, t.kind, t.period, t.start, t.end,
                          register.cells(t.line)[7], "-", "-", "-"]) + " |",
        t.time, t.idea, stub.id, t.kind, t.period, t.start, t.end, t.sharpe,
    )  # fmt: skip
    return ledger.Redaction(sha(key), t.id, sha(new.to_json()), stage)


@pytest.fixture(autouse=True)
def _commits_before_now(monkeypatch: pytest.MonkeyPatch) -> None:
    """Commit at a fixed time before NOW, so the record checks do not depend on the real clock."""
    monkeypatch.setenv("GIT_AUTHOR_DATE", "2026-12-09T03:00:00+00:00")
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2026-12-09T03:00:00+00:00")


@pytest.fixture
def listed(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    def use(*entries: ledger.Redaction) -> None:
        monkeypatch.setattr(ledger, "REDACTED_KEYS", entries)
        monkeypatch.setattr(ledger, "_LISTED", {r.key: r for r in entries})
        monkeypatch.setattr(ledger, "STAGES", tuple(sorted({0} | {r.stage for r in entries})))
        monkeypatch.setattr(register, "REDACTIONS", {r.row: r for r in entries})

    return use


def floor_line(idea: str, variant: str | None, sharpe: float | None = None) -> str:
    e = {"idea": idea, "variant": variant, "sharpe": sharpe, "seen": "2026-11-19T03:00:00Z"}
    return json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n"


NAMED_KEY = NAMED.lower()  # the variant as the record keys it


@pytest.fixture
def trail(tmp_path: Path, listed: Callable[..., None]) -> Path:
    listed(entry(OLD_ROW))
    root = tmp_path / "trail"
    root.mkdir()
    git(root, "init", "-q", "-b", "paper-trail")
    (root / "ledger").mkdir()
    rows = [floor_line("abc", PLAIN, 0.5), floor_line("abc", LINKED)]
    rows += [floor_line("made-up idea", NAMED_KEY), floor_line("abc", None)]
    (root / ledger.RESEARCH_FLOOR).write_text("".join(rows))
    git(root, "add", "-A")
    git(root, "commit", "-qm", "day 1")
    return root


# --- the list and the id ------------------------------------------------------------------------


def test_the_shipped_list_holds_hashes_only() -> None:
    assert ledger.REDACTED_KEYS, "register-redact-1 ships one entry"
    for r in ledger.REDACTED_KEYS:
        assert len(r.key) == 64 and set(r.key) <= set("0123456789abcdef")
        assert len(r.redacted) == 64 and set(r.redacted) <= set("0123456789abcdef")
        head, occurrence = r.row.rsplit("-", 1)
        assert len(head) == 16 and set(head) <= set("0123456789abcdef") and int(occurrence) >= 1
        assert r.stage >= 1  # stage 0 is the video links
    # One entry per register row; a key on several (duplicate) rows repeats with the same stage,
    # and two keys never share an id (register-redact-2).
    assert len({r.row for r in ledger.REDACTED_KEYS}) == len(ledger.REDACTED_KEYS)
    stage = {r.key: r.stage for r in ledger.REDACTED_KEYS}
    assert all(stage[r.key] == r.stage for r in ledger.REDACTED_KEYS)
    assert len({r.id for r in ledger.REDACTED_KEYS}) == len(stage)


def test_the_committed_register_keeps_listed_rows_redacted_and_distinct() -> None:
    path = Path(__file__).resolve().parents[1] / register.REGISTER
    tries = register.read_register(path.read_text(), str(register.REGISTER))
    by_id = {t.id: t for t in tries}
    variants = [t.variant for t in tries]
    # Stage 4 (append-redact-4) reaches the register in its held commit, after a daily run
    # (research/append-redact-4.md): until then all of its rows are in their old form, never
    # some; `tests/test_append_redact4.py` ties that to the clean-up of research/tries.md.
    # Stage 3 (register-redact-3) has landed: its rows are redacted, strictly.
    held = [r for r in ledger.REDACTED_KEYS if r.stage == 4 and by_id[r.row].variant != r.id]
    assert len(held) in (0, sum(r.stage == 4 for r in ledger.REDACTED_KEYS))
    for r in ledger.REDACTED_KEYS:
        if r in held:
            continue
        t = by_id[r.row]
        assert t.variant == r.id and r.id in t.line
        assert sha(t.to_json()) == r.redacted
        # Only the rows listed with the same key share its id: no key merged.
        assert variants.count(r.id) == sum(e.key == r.key for e in ledger.REDACTED_KEYS)


def test_a_listed_variant_gets_the_sha_id_by_stage(listed: Callable[..., None]) -> None:
    listed(entry(OLD_ROW))
    assert ledger.opaque_variant(NAMED_KEY) == sid(NAMED_KEY)
    assert ledger.opaque_variant(NAMED_KEY, 1) == sid(NAMED_KEY)
    assert ledger.opaque_variant(NAMED_KEY, 0) == NAMED_KEY  # stage 0: video links only
    assert ledger.opaque_variant(LINKED, 0) == sid(LINKED)
    assert ledger.opaque_variant(PLAIN) == PLAIN
    assert ledger.opaque_variant(NAMED.upper()) == NAMED.upper()  # exact recorded text only
    assert ledger.opaque_variant(sid(NAMED_KEY)) == sid(NAMED_KEY)  # an id stays an id


# --- the record (paper-trail's research floor) --------------------------------------------------


def test_the_migration_replaces_video_and_listed_and_twice_is_once(trail: Path) -> None:
    before = (trail / ledger.RESEARCH_FLOOR).read_bytes()
    assert ledger.migrate_research_floor(trail) == 2
    after = (trail / ledger.RESEARCH_FLOOR).read_bytes()
    assert after == before.replace(
        json.dumps(NAMED_KEY).encode(), json.dumps(sid(NAMED_KEY)).encode()
    ).replace(json.dumps(LINKED).encode(), json.dumps(sid(LINKED)).encode())
    assert b"qqq" not in after and b"youtu" not in after
    assert ledger.migrate_research_floor(trail) == 0


def test_the_count_of_tries_does_not_move(trail: Path, tmp_path: Path) -> None:
    repo = tmp_path / "code"
    repo.mkdir()
    n, keys = ledger.research_tries(repo, trail), set(ledger._recorded_research(trail))
    ledger.migrate_research_floor(trail)
    assert ledger.research_tries(repo, trail) == n == 3
    assert set(ledger._recorded_research(trail)) == keys


def test_stage_by_stage_and_at_once_are_both_accepted(trail: Path) -> None:
    """The video links first (what trail-privacy-1's code writes), the listed key at a later
    run (this code); or both in one run. Each commit passes the check with this code."""
    path = trail / ledger.RESEARCH_FLOOR
    one = ledger.opaque_floor(path.read_bytes(), 0)[0]
    both = ledger.opaque_floor(path.read_bytes())[0]
    git(trail, "checkout", "-q", "-b", "at-once")
    path.write_bytes(both)
    git(trail, "commit", "-qam", "both stages")
    assert ledger.check_append_only(path) == 2
    git(trail, "checkout", "-q", "paper-trail")
    path.write_bytes(one)
    ledger.check_append_only(path)
    git(trail, "commit", "-qam", "stage 0 (video links)")
    assert ledger.migrate_research_floor(trail) == 1
    with path.open("a") as f:
        f.write(floor_line("new", "a later append"))
    git(trail, "commit", "-qam", "stage 1 (listed key) and a daily append")
    assert ledger.check_append_only(path) == 3
    assert path.read_bytes().startswith(both)


@pytest.mark.parametrize(
    "edit",
    [
        # stage 1 without stage 0: the listed key replaced, the video link left
        lambda b: b.replace(json.dumps(NAMED_KEY).encode(), json.dumps(sid(NAMED_KEY)).encode()),
        # the listed key given another id
        lambda b: ledger.opaque_floor(b)[0].replace(sid(NAMED_KEY).encode(), b"src-000000000000"),
        # a plain variant hidden by the same rule
        lambda b: ledger.opaque_floor(b)[0].replace(PLAIN.encode(), sid(PLAIN).encode()),
        # another field changed on the redacted line
        lambda b: ledger.opaque_floor(b)[0].replace(
            b'"sharpe":null,"variant":"' + sid(NAMED_KEY).encode(),
            b'"sharpe":1.0,"variant":"' + sid(NAMED_KEY).encode(),
        ),
        # the listed line dropped instead of redacted
        lambda b: ledger.opaque_floor(b, 0)[0].replace(
            floor_line("made-up idea", NAMED_KEY).encode(), b""
        ),
    ],
)
def test_any_other_change_is_still_refused(trail: Path, edit: Callable[[bytes], bytes]) -> None:
    path = trail / ledger.RESEARCH_FLOOR
    edited = edit(path.read_bytes())
    assert edited != path.read_bytes()
    path.write_bytes(edited)
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)
    git(trail, "commit", "-qam", "tampered")
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)


SECOND = "another made-up named thing, window 3"  # a second listed key, at stage 2


@pytest.fixture
def two_stages(tmp_path: Path, listed: Callable[..., None]) -> Path:
    """Review of register-redact-1: two listed keys at stages 1 and 2, the first on two lines."""
    second_row = f"| 2026-12-08 22:50 | made-up idea | {SECOND} | note |" + " - |" * 7
    listed(entry(OLD_ROW, 1), entry(second_row, 2))
    root = tmp_path / "trail2"
    root.mkdir()
    git(root, "init", "-q", "-b", "paper-trail")
    (root / "ledger").mkdir()
    rows = [floor_line("abc", PLAIN, 0.5), floor_line("abc", LINKED)]
    rows += [floor_line("made-up idea", NAMED_KEY), floor_line("other idea", NAMED_KEY)]
    rows += [floor_line("made-up idea", SECOND)]
    (root / ledger.RESEARCH_FLOOR).write_text("".join(rows))
    git(root, "add", "-A")
    git(root, "commit", "-qm", "day 1")
    return root


def test_three_stages_one_by_one_pass(two_stages: Path) -> None:
    path = two_stages / ledger.RESEARCH_FLOOR
    original = path.read_bytes()
    for k in (0, 1, 2):
        path.write_bytes(ledger.opaque_floor(path.read_bytes(), k)[0])
        git(two_stages, "commit", "-qam", f"stage {k}")
    assert ledger.check_append_only(path) == 4
    assert path.read_bytes() == ledger.opaque_floor(original)[0]


@pytest.mark.parametrize(
    "edit",
    [
        # stage 2 without stage 1: the second key replaced, the first left
        lambda b: ledger.opaque_floor(b, 0)[0].replace(
            json.dumps(SECOND).encode(), json.dumps(sid(SECOND)).encode()
        ),
        # stage 1 in part: one of the two lines with the same listed key
        lambda b: ledger.opaque_floor(b, 0)[0].replace(
            json.dumps(NAMED_KEY).encode(), json.dumps(sid(NAMED_KEY)).encode(), 1
        ),
    ],
)
def test_a_skipped_or_partial_stage_is_refused(
    two_stages: Path, edit: Callable[[bytes], bytes]
) -> None:
    path = two_stages / ledger.RESEARCH_FLOOR
    path.write_bytes(edit(path.read_bytes()))
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)


def test_reverting_a_redaction_is_refused(two_stages: Path) -> None:
    path = two_stages / ledger.RESEARCH_FLOOR
    original = path.read_bytes()
    path.write_bytes(ledger.opaque_floor(original)[0])
    git(two_stages, "commit", "-qam", "every stage")
    path.write_bytes(original)
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)


def test_the_daily_step_logs_once_without_text(
    trail: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GITHUB_SHA", "c0ffee")
    assert run_daily.privacy_migration(trail, NOW) == 2
    (row,) = ledger.corrections(trail)
    assert row["count"] == 2 and "qqq" not in json.dumps(row) and "youtu" not in json.dumps(row)
    assert run_daily.privacy_migration(trail, NOW) == 0
    run_daily.check_record(trail, NOW)


def test_old_text_on_a_branch_or_in_a_register_adds_no_key(trail: Path, tmp_path: Path) -> None:
    """Before or after the migration: a table or a register that still shows the old text, and
    the redacted register row, all map to the recorded id; the old text is never written."""
    repo = tmp_path / "code"
    (repo / "research" / "register").mkdir(parents=True)
    (repo / ledger.RESEARCH_TRIES).write_text(HEAD + OLD_ROW + "\n" + OLD_ROW.upper() + "\n")
    t = register.parse(OLD_ROW, 1)
    assert t is not None
    red = register.redact(t)
    (repo / ledger.RESEARCH_REGISTER).write_text(t.to_json() + "\n" + red.to_json() + "\n")
    n = ledger.research_tries(repo, trail)
    assert ledger.record_research(trail, repo, NOW) == 0  # the key is already recorded
    ledger.migrate_research_floor(trail)
    assert ledger.research_tries(repo, trail) == n
    assert ledger.record_research(trail, repo, NOW) == 0
    assert b"qqq" not in (trail / ledger.RESEARCH_FLOOR).read_bytes()


def test_a_key_not_yet_recorded_arrives_as_its_id(
    tmp_path: Path, listed: Callable[..., None]
) -> None:
    listed(entry(OLD_ROW), entry(BAR_ROW))
    root, repo = tmp_path / "trail", tmp_path / "code"
    (root / "ledger").mkdir(parents=True)
    (repo / "research").mkdir(parents=True)
    (repo / ledger.RESEARCH_TRIES).write_text(HEAD + OLD_ROW + "\n" + BAR_ROW + "\n")
    assert ledger.record_research(root, repo, NOW) == 2
    text = (root / ledger.RESEARCH_FLOOR).read_text()
    assert "qqq" not in text
    assert sid(NAMED_KEY) in text and sid(BAR_ROW.lower()) in text  # bar row: its whole line


# --- the register ------------------------------------------------------------------------------


def push(repo: Path, branch: str, rows: list[str], register_text: str | None = None) -> None:
    git(repo, "checkout", "-q", "--detach", "main")
    (repo / "research" / "register").mkdir(parents=True, exist_ok=True)
    (repo / register.TRIES_MD).write_text(HEAD + "".join(r + "\n" for r in rows))
    if register_text is not None:
        (repo / register.REGISTER).write_text(register_text)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", branch)
    git(repo, "update-ref", f"refs/remotes/origin/{branch}", "HEAD")
    git(repo, "checkout", "-q", "main")


@pytest.fixture
def code(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "commit", "-q", "--allow-empty", "-m", "start")
    push(repo, "main", [OTHER])
    push(repo, "lane-1", [OTHER, OLD_ROW, BAR_ROW])  # a lane that still shows the old text
    git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
    return repo


def test_regeneration_redacts_by_id_and_counts_the_same(
    code: Path, listed: Callable[..., None]
) -> None:
    listed()
    plain = register.regenerate(code)
    before = (code / register.REGISTER).read_text()
    listed(entry(OLD_ROW), entry(BAR_ROW))
    s = register.regenerate(code)
    after = (code / register.REGISTER).read_text()
    assert s == plain  # every count and the bar
    assert "qqq" not in after
    old_rows, new_rows = before.splitlines(), after.splitlines()
    assert [json.loads(x)["id"] for x in old_rows] == [json.loads(x)["id"] for x in new_rows]
    assert sum(a != b for a, b in zip(old_rows, new_rows, strict=True)) == 2
    # Stable: a second run (old text still on the lane, redacted rows on disk) changes nothing.
    register.regenerate(code)
    assert (code / register.REGISTER).read_text() == after
    # The redacted rows key the record like the old text does: one key each.
    variants = {r["variant"].strip().lower() for r in ledger._register_rows(code)}
    assert {sid(NAMED_KEY), sid(BAR_ROW.lower())} <= variants


def test_an_old_register_on_another_branch_is_redacted_too(
    code: Path, listed: Callable[..., None]
) -> None:
    listed()
    register.regenerate(code)
    old = (code / register.REGISTER).read_text()
    (code / register.REGISTER).unlink()
    push(code, "old-register", [OTHER], old)
    git(code, "update-ref", "-d", "refs/remotes/origin/lane-1")  # the text only in that register
    listed(entry(OLD_ROW), entry(BAR_ROW))
    s = register.regenerate(code)
    after = (code / register.REGISTER).read_text()
    assert "qqq" not in after and s.tries == 3


def test_a_hand_edit_of_a_redacted_row_is_refused(listed: Callable[..., None]) -> None:
    listed(entry(OLD_ROW))
    t = register.parse(OLD_ROW, 1)
    assert t is not None
    good = register.redact(t).to_json()
    assert register.read_register(good, "x")[0].id == t.id
    for bad in (good.replace('"sharpe":null', '"sharpe":3.0'), good.replace("note", "variant")):
        with pytest.raises(register.RegisterError):
            register.read_register(bad, "x")


def test_a_list_entry_that_does_not_match_its_row_stops_the_register(
    listed: Callable[..., None],
) -> None:
    e = entry(OLD_ROW)
    listed(ledger.Redaction(sha("something else"), e.row, e.redacted, 1))
    t = register.parse(OLD_ROW, 1)
    assert t is not None
    with pytest.raises(register.RegisterError):
        register.redact(t)
