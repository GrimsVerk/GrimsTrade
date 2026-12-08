"""data-exit-1: private record files with public digests (`grimstrade.publish`), offline."""

import hashlib
import hmac
import os
import subprocess
from pathlib import Path

import pytest

from grimstrade import publish

BARS = Path("data/bars/SPY.csv")
HEAD = b"date,open,high,low,close,volume\n2026-12-03,1.0,1.0,1.0,1.0,0.0\n"
DAY4 = b"2026-12-04,2.0,2.0,2.0,2.0,0.0\n"
DAY7 = b"2026-12-07,3.0,3.0,3.0,3.0,0.0\n"


def git(repo: Path, *args: str) -> None:
    cmd = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
    # Commits dated before the fixed clocks below, not by the real one (the record's check
    # refuses a commit dated after its `now`).
    stamp = "2026-12-07T22:30:00Z"
    env = {**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    subprocess.run([*cmd, *args], cwd=repo, check=True, capture_output=True, env=env)


@pytest.fixture
def trail(tmp_path: Path) -> Path:
    """A record branch checkout whose bar file was frozen on the switch day."""
    root = tmp_path / "trail"
    (root / BARS).parent.mkdir(parents=True)
    (root / BARS).write_bytes(HEAD)
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "switch day")
    return root


def commit(root: Path) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-qm", "run")


def run(root: Path, *lines: bytes) -> None:
    with (root / BARS).open("ab") as f:
        f.write(b"".join(lines))


def test_a_day_moves_vendor_rows_to_the_store_and_leaves_digests(
    trail: Path, tmp_path: Path
) -> None:
    store = tmp_path / "private"
    assert publish.overlay(trail, store, [BARS]) == {}  # first day: nothing stored yet
    run(trail, DAY4)
    assert publish.split(trail, store, [BARS]) == {BARS.as_posix(): 1}
    # The public file is back as the branch has it; only the digest is new.
    assert (trail / BARS).read_bytes() == HEAD
    assert publish.guard(trail, [BARS]) == []
    digest = (trail / publish.digest_path(BARS)).read_text()
    key = bytes.fromhex((store / publish.KEY).read_text())
    assert digest == hmac.new(key, DAY4.rstrip(b"\n"), hashlib.sha256).hexdigest() + "\n"
    assert digest != hashlib.sha256(DAY4.rstrip(b"\n")).hexdigest() + "\n"  # keyed
    assert b"2026-12-04" not in digest.encode()
    assert (store / BARS).read_bytes() == HEAD + DAY4
    commit(trail)
    # Next day: the run sees every bar again, and adds one more.
    assert publish.overlay(trail, store, [BARS]) == {BARS.as_posix(): 1}
    assert (trail / BARS).read_bytes() == HEAD + DAY4
    run(trail, DAY7)
    assert publish.split(trail, store, [BARS]) == {BARS.as_posix(): 1}
    assert len((trail / publish.digest_path(BARS)).read_text().split()) == 2
    assert (store / BARS).read_bytes() == HEAD + DAY4 + DAY7


def stored_one_day(trail: Path, store: Path) -> None:
    publish.overlay(trail, store, [BARS])
    run(trail, DAY4)
    publish.split(trail, store, [BARS])
    commit(trail)


def test_a_lost_store_stops_the_record(trail: Path, tmp_path: Path) -> None:
    store = tmp_path / "private"
    stored_one_day(trail, store)
    (store / BARS).unlink()
    with pytest.raises(publish.StoreRefused, match="no copy"):
        publish.overlay(trail, store, [BARS])


def test_a_lost_key_stops_the_record(trail: Path, tmp_path: Path) -> None:
    store = tmp_path / "private"
    stored_one_day(trail, store)
    (store / publish.KEY).unlink()
    with pytest.raises(publish.StoreRefused, match="no digest key"):
        publish.overlay(trail, store, [BARS])
    with pytest.raises(publish.StoreRefused, match="no digest key"):
        publish.split(trail, store, [BARS])


def test_a_changed_or_short_store_stops_the_record_before_writing(
    trail: Path, tmp_path: Path
) -> None:
    store = tmp_path / "private"
    stored_one_day(trail, store)
    (store / BARS).write_bytes(HEAD + DAY4.replace(b"2.0", b"2.5"))
    with pytest.raises(publish.StoreRefused, match="line 1 .* digest"):
        publish.overlay(trail, store, [BARS])
    assert (trail / BARS).read_bytes() == HEAD  # nothing written
    (store / BARS).write_bytes(HEAD)
    with pytest.raises(publish.StoreRefused, match="0 lines"):
        publish.overlay(trail, store, [BARS])
    (store / BARS).write_bytes(HEAD.replace(b"1.0", b"9.0") + DAY4)
    with pytest.raises(publish.StoreRefused, match="does not continue"):
        publish.overlay(trail, store, [BARS])


def test_lines_no_digest_vouches_for_are_dropped(trail: Path, tmp_path: Path) -> None:
    """The store was saved, then the push failed: its newest line was never anchored."""
    store = tmp_path / "private"
    stored_one_day(trail, store)
    (store / BARS).write_bytes(HEAD + DAY4 + DAY7)
    assert publish.overlay(trail, store, [BARS]) == {BARS.as_posix(): 1}
    assert (trail / BARS).read_bytes() == HEAD + DAY4


def test_a_run_that_rewrites_a_published_line_is_refused(trail: Path, tmp_path: Path) -> None:
    (trail / BARS).write_bytes(HEAD.replace(b"1.0", b"9.0") + DAY4)
    with pytest.raises(publish.StoreRefused, match="already has"):
        publish.split(trail, tmp_path / "private", [BARS])


def test_guard_names_a_private_file_left_in_the_checkout(trail: Path) -> None:
    run(trail, DAY4)
    assert publish.guard(trail, [BARS]) == [BARS.as_posix()]


def test_a_new_private_file_is_wholly_private(trail: Path, tmp_path: Path) -> None:
    rel = Path("data/revisions.jsonl")
    (trail / rel).write_bytes(b'{"a": 1}\n')
    assert publish.split(trail, tmp_path / "private", [rel]) == {rel.as_posix(): 1}
    assert not (trail / rel).exists()
    assert publish.guard(trail, [rel]) == []


def test_the_private_files_are_the_ones_with_vendor_numbers() -> None:
    names = {p.as_posix() for p in publish.PRIVATE}
    assert {"data/bars/SPY.csv", "data/bars/BTC.csv", "data/dividends.csv",
            "data/revisions.jsonl"} <= names  # fmt: skip
    assert "data/rates.csv" not in names  # US Treasury: public domain
    assert "ledger/decisions.jsonl" not in names


def test_the_daily_check_refuses_a_digest_file_that_shrank(trail: Path, tmp_path: Path) -> None:
    from datetime import UTC, datetime

    from grimstrade import ledger, run_daily

    store = tmp_path / "private"
    stored_one_day(trail, store)
    (trail / publish.digest_path(BARS)).write_text("")
    with pytest.raises(ledger.LedgerTampered, match="digests"):
        run_daily.check_record(trail, datetime(2026, 12, 8, 3, 45, tzinfo=UTC))
