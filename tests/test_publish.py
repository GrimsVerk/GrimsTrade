"""data-exit-2: private record mode's pieces (`grimstrade.publish`), offline, synthetic rows.
The whole daily cycle is in test_private_record.py."""

import hashlib
import hmac
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest

from grimstrade import data, ledger, publish, rates, run_daily

SECRET = "KEYID123:SECRETXYZ"
BARS = Path("data/bars/SPY.csv")
HEAD = b"date,open,high,low,close,volume\n2026-12-03,1.0,1.0,1.0,1.0,0.0\n"
DAY4 = b"2026-12-04,2.0,2.0,2.0,2.0,0.0\n"
DAY7 = b"2026-12-07,3.0,3.0,3.0,3.0,0.0\n"


def git(repo: Path, *args: str) -> None:
    cmd = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
    stamp = "2026-12-07T22:30:00Z"  # before the fixed clocks below
    env = {**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    subprocess.run([*cmd, *args], cwd=repo, check=True, capture_output=True, env=env)


@pytest.fixture
def trail(tmp_path: Path) -> Path:
    """A record branch checkout whose bar file was frozen on the switch day."""
    root = tmp_path / "trail"
    (root / BARS).parent.mkdir(parents=True)
    (root / BARS).write_bytes(HEAD)
    git(root, "init", "-q")
    commit(root)
    return root


def commit(root: Path) -> None:
    git(root, "add", "-A")
    git(root, "commit", "-qm", "run")


def refetch(root: Path, *lines: bytes) -> None:
    """What a run does: append the re-fetched rows after the frozen public file."""
    with (root / BARS).open("ab") as f:
        f.write(b"".join(lines))


def test_split_leaves_keyed_digests_by_day_and_puts_the_file_back(trail: Path) -> None:
    refetch(trail, DAY4)
    assert publish.split(trail, SECRET, [BARS]) == {BARS.as_posix(): 1}
    assert (trail / BARS).read_bytes() == HEAD
    assert publish.guard(trail, [BARS]) == []
    key = hashlib.sha256(publish.LABEL + SECRET.encode()).digest()
    mac = hmac.new(key, DAY4.rstrip(b"\n"), hashlib.sha256).hexdigest()
    assert (trail / publish.digest_path(BARS)).read_text() == f"2026-12-04 {mac}\n"
    assert hashlib.sha256(DAY4.rstrip(b"\n")).hexdigest() not in mac  # keyed, not a plain hash
    commit(trail)
    # The next run re-fetches day 4 and adds day 7: only day 7 gets a digest line.
    refetch(trail, DAY4, DAY7)
    assert publish.compare(trail, SECRET, [BARS]) == []
    assert publish.split(trail, SECRET, [BARS]) == {BARS.as_posix(): 1}
    assert len((trail / publish.digest_path(BARS)).read_text().splitlines()) == 2


def test_compare_names_revised_and_dropped_days_without_numbers(trail: Path) -> None:
    refetch(trail, DAY4, DAY7)
    publish.split(trail, SECRET, [BARS])
    commit(trail)
    refetch(trail, DAY4.replace(b"2.0,2.0,2.0,2.0", b"2.0,2.5,2.0,2.4"), DAY7)
    assert publish.compare(trail, SECRET, [BARS]) == [
        "SPY 2026-12-04: the source's row differs from the one the record used before (digest "
        "differs); this run uses today's"
    ]
    (trail / BARS).write_bytes(HEAD + b"2026-12-08,4.0,4.0,4.0,4.0,0.0\n")
    lines = publish.compare(trail, SECRET, [BARS])
    assert [x.split(":")[0] for x in lines] == ["SPY 2026-12-04", "SPY 2026-12-07"]
    assert all("no longer lists" in x for x in lines)


def test_a_new_key_is_one_line_not_a_flood(trail: Path) -> None:
    refetch(trail, DAY4, DAY7, b"2026-12-08,4.0,4.0,4.0,4.0,0.0\n")
    publish.split(trail, SECRET, [BARS])
    commit(trail)
    refetch(trail, DAY4, DAY7, b"2026-12-08,4.0,4.0,4.0,4.0,0.0\n")
    lines = publish.compare(trail, "NEW:KEY", [BARS])
    assert len(lines) == 1 and "PRIVATE_SALT_KEY changed" in lines[0]


def test_a_run_that_rewrites_a_published_line_is_refused(trail: Path) -> None:
    (trail / BARS).write_bytes(HEAD.replace(b"1.0,1.0", b"9.0,1.0") + DAY4)
    with pytest.raises(publish.StoreRefused, match="changed lines"):
        publish.split(trail, SECRET, [BARS])


def test_guard_names_a_private_file_left_in_the_checkout_and_a_detailed_state(
    trail: Path,
) -> None:
    refetch(trail, DAY4)
    assert publish.guard(trail, [BARS]) == [BARS.as_posix()]
    (trail / BARS).write_bytes(HEAD)
    (trail / "state").mkdir()
    (trail / "state" / "portfolio.json").write_text('{"b": {"cash": 1.0, "fills": 0}}')
    assert publish.guard(trail, [BARS]) == ["state/portfolio.json (holds cash, units or equity)"]


def test_guard_refuses_every_path_outside_the_allowlist(trail: Path) -> None:
    """Review of #427: `git add -A` would commit a new file anywhere, under `data/` included;
    the guard allows only the run's own files and the private files' digests."""
    refetch(trail, DAY4)
    publish.split(trail, SECRET, [BARS])
    (trail / "ledger").mkdir()
    (trail / ledger.DECISIONS).write_text("{}\n")
    (trail / data.SOURCES_LOG).write_text("{}\n")
    (trail / "reports").mkdir()
    (trail / "reports" / "weekly.md").write_text("week\n")
    assert publish.guard(trail, [BARS]) == []
    (trail / "data" / "bars" / "SPY-copy.csv").write_bytes(HEAD + DAY4)
    (trail / "data" / "new" / "rows.csv").parent.mkdir()
    (trail / "data" / "new" / "rows.csv").write_bytes(DAY4)
    (trail / "notes.txt").write_text("x\n")
    refused = " (not a path a private-mode commit may touch)"
    assert publish.guard(trail, [BARS]) == [
        f"data/bars/SPY-copy.csv{refused}",
        f"data/new/rows.csv{refused}",
        f"notes.txt{refused}",
    ]


def test_the_allowlist_is_the_runs_own_files_and_the_digests() -> None:
    allowed = publish.allowed_paths()
    assert {"ledger/decisions.jsonl", "ledger/state-digests.jsonl", "state/portfolio.json",
            "reports/weekly.md", "data/sources.jsonl",
            "data/digests/data__bars__SPY.csv.sha256"} <= allowed  # fmt: skip
    assert not {p.as_posix() for p in publish.PRIVATE} & allowed
    assert all(p.startswith(("ledger/", "state/", "reports/", "data/digests/"))
               or p == "data/sources.jsonl" for p in allowed)  # fmt: skip


def test_a_new_private_file_is_wholly_private(trail: Path) -> None:
    rel = Path("data/bars/ETH.csv")
    (trail / rel).write_bytes(b"date,open,high,low,close,volume\n" + DAY4)
    assert publish.split(trail, SECRET, [rel]) == {rel.as_posix(): 1}
    assert not (trail / rel).exists()
    assert publish.guard(trail, [rel]) == []


def test_rates_keep_the_time_they_were_first_seen(trail: Path) -> None:
    (trail / rates.RATES).write_text("date,rate,seen\n2026-12-04,3.9,2026-12-04T22:30:00+00:00\n")
    assert publish.split(trail, SECRET, [rates.RATES]) == {rates.RATES.as_posix(): 1}
    assert publish.first_seen(trail) == {
        datetime(2026, 12, 4).date(): datetime(2026, 12, 4, 22, 30, tzinfo=UTC)
    }


def test_the_private_files_are_every_downloaded_record_file() -> None:
    names = {p.as_posix() for p in publish.PRIVATE}
    assert {"data/bars/SPY.csv", "data/bars/BTC.csv", "data/dividends.csv",
            "data/revisions.jsonl", "data/rates.csv"} <= names  # fmt: skip
    assert "ledger/decisions.jsonl" not in names and "data/sources.jsonl" not in names


def test_the_daily_check_refuses_a_digest_file_that_shrank(trail: Path) -> None:
    refetch(trail, DAY4)
    publish.split(trail, SECRET, [BARS])
    commit(trail)
    (trail / publish.digest_path(BARS)).write_text("")
    with pytest.raises(ledger.LedgerTampered, match="digests"):
        run_daily.check_record(trail, datetime(2026, 12, 8, 3, 45, tzinfo=UTC))


def test_public_state_keeps_no_cash_units_equity_or_fill_count() -> None:
    row = {"cash": 1.5, "positions": {"SPY": 2.0}, "equity": 9.0, "marked_on": "x", "fills": 3}
    assert publish.public_state({"b": row}) == {"b": {"marked_on": "x"}}


@pytest.mark.parametrize(
    ("text", "want"),
    [
        ("SPY 2026-12-04: open 612.34 is +45% from the previous close 420.1 (2026-12-03)",
         "SPY 2026-12-04: open <n> is <n> from the previous close <n> (2026-12-03)"),
        ("ts momentum 12m: SPY +5% in (vol 14%)", "ts momentum 12m: SPY <n> in (vol <n>)"),
        ("reconcile b: fill at 95000 vs 94,000.5", "reconcile b: fill at <n> vs <n>"),
        ("no new bar for 3 sessions (newest stored: 2026-12-01)",
         "no new bar for 3 sessions (newest stored: 2026-12-01)"),
        ("run at 2026-12-08T03:43:00Z, own_vol_70, sha256, tsmom12",
         "run at 2026-12-08T03:43:00Z, own_vol_70, sha<n>, tsmom12"),
        # Glued to a letter, an underscore or a dot, a number is still a number (review of #427).
        ("SPY512.34 px_512.34 x.512 BTC95000 close=612 a-1.5",
         "SPY<n> px_<n> x<n> BTC<n> close=<n> a<n>"),
        ("now shows prices 0.12% away", "now shows prices <n> away"),
    ],
)  # fmt: skip
def test_scrub_keeps_dates_names_and_small_counts_only(text: str, want: str) -> None:
    assert publish.scrub(text) == want


def test_the_scrubbed_log_stream_scrubs_whole_lines(capsys: pytest.CaptureFixture[str]) -> None:
    import sys

    s = publish.Scrubbed(sys.stdout)
    s.write("SPY close 61")
    s.write("2.5 stored\nnext ")
    s.flush()
    assert capsys.readouterr().out == "SPY close <n> stored\nnext "


def test_bars_path_matches_the_private_list() -> None:
    assert data.bars_path(Path(), "SPY") in publish.PRIVATE
