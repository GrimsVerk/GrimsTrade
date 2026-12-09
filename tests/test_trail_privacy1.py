"""trail-privacy-1: the one-off privacy migration of the research record's keys.

A recorded research variant that holds a video link becomes `src-<12 hex of sha256>`; the
append-only check accepts exactly that change and nothing else; the count of tries does not move;
the daily run applies it once and logs it. Every link below is made up."""

import hashlib
import json
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import pytest

from grimstrade import ledger, run_daily

NOW = datetime(2026, 12, 9, 4, 0, tzinfo=UTC)
LINKED = "from a talk: youtu.be/aaaaaaaaaaa at 12:00, rule x"
LINKED2 = "see https://www.youtube.com/watch?v=bbbbbbbbbbb (made up)"
PLAIN = "plain variant, no link"


def git(repo: Path, *args: str) -> str:
    out = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )
    return out.stdout.decode().strip()


def line(idea: str, variant: str | None, sharpe: float | None = None) -> str:
    entry = {"idea": idea, "variant": variant, "sharpe": sharpe, "seen": "2026-11-19T03:00:00Z"}
    return json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n"


def sid(variant: str) -> str:
    return "src-" + hashlib.sha256(variant.encode()).hexdigest()[:12]


@pytest.fixture(autouse=True)
def _commits_before_now(monkeypatch: pytest.MonkeyPatch) -> None:
    """Commit at a fixed time before NOW, so the record checks do not depend on the real clock."""
    monkeypatch.setenv("GIT_AUTHOR_DATE", "2026-12-09T03:00:00+00:00")
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2026-12-09T03:00:00+00:00")


@pytest.fixture
def trail(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "paper-trail")
    (tmp_path / "ledger").mkdir()
    rows = [line("abc", PLAIN, 0.5), line("abc", LINKED), line("abc", None), line("xyz", LINKED2)]
    (tmp_path / ledger.RESEARCH_FLOOR).write_text("".join(rows))
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "day 1")
    return tmp_path


def test_the_id_is_the_sha_of_the_variant_and_plain_variants_stay() -> None:
    assert ledger.opaque_variant(LINKED) == sid(LINKED)
    assert ledger.opaque_variant(PLAIN) == PLAIN
    assert ledger.opaque_variant(None) is None
    assert ledger.opaque_variant("vimeo.com/123") == sid("vimeo.com/123")
    # A host name inside another word or a bare mention without a path is not a link.
    assert ledger.opaque_variant("notyoutu.be/x") == "notyoutu.be/x"
    assert ledger.opaque_variant("youtube.com") == "youtube.com"


def test_only_the_variant_bytes_change_and_twice_is_once(trail: Path) -> None:
    before = (trail / ledger.RESEARCH_FLOOR).read_bytes()
    assert ledger.migrate_research_floor(trail) == 2
    after = (trail / ledger.RESEARCH_FLOOR).read_bytes()
    old, new = before.split(b"\n"), after.split(b"\n")
    assert len(old) == len(new)
    for a, b in zip(old, new, strict=True):
        if a == b:
            continue
        ra, rb = json.loads(a), json.loads(b)
        assert rb["variant"] == sid(ra["variant"])
        assert {k: v for k, v in ra.items() if k != "variant"} == {
            k: v for k, v in rb.items() if k != "variant"
        }
        # Byte for byte: the line is the old one with the variant's JSON string swapped.
        old_token, new_token = (json.dumps(r["variant"]).encode() for r in (ra, rb))
        assert b == a.replace(old_token, new_token)
    assert b"youtu" not in after
    assert ledger.migrate_research_floor(trail) == 0
    assert (trail / ledger.RESEARCH_FLOOR).read_bytes() == after


def test_the_count_of_tries_does_not_move(trail: Path, tmp_path: Path) -> None:
    repo = tmp_path / "code"  # no research files: only the record counts
    repo.mkdir()
    n, sharpes = ledger.research_tries(repo, trail), ledger.research_sharpes(repo, trail)
    keys = set(ledger._recorded_research(trail))
    ledger.migrate_research_floor(trail)
    assert ledger.research_tries(repo, trail) == n == 3
    assert ledger.research_sharpes(repo, trail) == sharpes
    assert set(ledger._recorded_research(trail)) == keys


def test_a_branch_still_showing_the_old_text_adds_nothing(trail: Path, tmp_path: Path) -> None:
    """A research table that still holds a linked variant maps to the recorded id: no second
    key, and the runner never writes the old text back."""
    ledger.migrate_research_floor(trail)
    repo = tmp_path / "code"
    (repo / "research").mkdir(parents=True)
    table = "| Idea | Variant | Sharpe |\n|---|---|---|\n| abc | " + LINKED + " | |\n"
    (repo / ledger.RESEARCH_TRIES).write_text(table)
    n = ledger.research_tries(repo, trail)
    assert ledger.record_research(trail, repo, NOW) == 0
    assert ledger.research_tries(repo, trail) == n
    # A new linked variant is recorded by its id only.
    (repo / ledger.RESEARCH_TRIES).write_text(table + "| new | watch at vimeo.com/42 | |\n")
    assert ledger.record_research(trail, repo, NOW) == 1
    text = (trail / ledger.RESEARCH_FLOOR).read_text()
    assert "vimeo" not in text and sid("watch at vimeo.com/42") in text


def test_the_append_only_check_accepts_the_migration_commit(trail: Path) -> None:
    ledger.migrate_research_floor(trail)
    ledger.check_append_only(trail / ledger.RESEARCH_FLOOR)  # on disk, before the commit
    with (trail / ledger.RESEARCH_FLOOR).open("a") as f:
        f.write(line("new", "a later append"))
    git(trail, "add", "-A")
    git(trail, "commit", "-qm", "daily run with the migration")
    assert ledger.check_append_only(trail / ledger.RESEARCH_FLOOR) == 2


@pytest.mark.parametrize(
    "edit",
    [
        lambda s: s.replace(sid(LINKED), "src-000000000000"),  # a wrong id
        lambda s: s.replace(PLAIN, "src-" + "1" * 12),  # a plain variant hidden
        lambda s: s.replace(
            '"sharpe":null,"variant":"' + sid(LINKED), '"sharpe":9.0,"variant":"' + sid(LINKED)
        ),  # another field changed on a migrated line
        lambda s: s.replace(line("abc", None), ""),  # a line dropped along the way
    ],
)
def test_any_other_change_is_still_refused(trail: Path, edit: Callable[[str], str]) -> None:
    path = trail / ledger.RESEARCH_FLOOR
    ledger.migrate_research_floor(trail)
    edited = edit(path.read_text())
    assert edited != path.read_text()
    path.write_text(edited)
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)
    git(trail, "add", "-A")
    git(trail, "commit", "-qm", "tampered")
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)


def test_other_record_files_get_no_such_exception(trail: Path) -> None:
    path = trail / ledger.TRIES
    path.write_text(line("abc", LINKED))
    git(trail, "add", "-A")
    git(trail, "commit", "-qm", "tries")
    path.write_bytes(ledger.opaque_floor(path.read_bytes())[0])
    with pytest.raises(ledger.LedgerTampered):
        ledger.check_append_only(path)


def test_the_daily_step_logs_once(trail: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_SHA", "c0ffee")
    assert run_daily.privacy_migration(trail, NOW) == 2
    (row,) = ledger.corrections(trail)
    assert row["kind"] == run_daily.PRIVACY_KIND and row["count"] == 2 and row["code"] == "c0ffee"
    assert row["file"] == ledger.RESEARCH_FLOOR.as_posix()
    assert "youtu" not in json.dumps(row)
    assert run_daily.privacy_migration(trail, NOW) == 0
    assert len(ledger.corrections(trail)) == 1
    run_daily.check_record(trail, NOW)  # every record check passes on the migrated tree
