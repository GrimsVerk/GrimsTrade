"""The open audit widened to P0, P2 and the key files (restricted-audit-2, DECISIONS 2026-12-09).

The hook of p8-audit-ci (research/lib/p8audit.py) now also refuses:
- P0 paths (held, frozen, reproduction only) unless GRIMSTRADE_P0_REPRODUCE names a gate or
  replication run before the ruling or a lane that read the held versions; runner-written P0 copies
  only for a replay or reconciliation of that run;
- P10 paths (held, frozen, reproduction only) unless GRIMSTRADE_P10_REPRODUCE names a gate or lane
  that read P10 before its ruling;
- P2 row files and what is built from them, copies of unknown writer, and the key and salt files:
  no flag opens them.
Offline: synthetic paths under a temporary root, so this runs in CI (no cache, no registry).
"""

from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest

REPO = Path(__file__).resolve().parents[1]
LIB = REPO / "research" / "lib"
P0 = "GRIMSTRADE_P0_REPRODUCE"
P8 = "GRIMSTRADE_P8_REPRODUCE"
P10 = "GRIMSTRADE_P10_REPRODUCE"


@pytest.fixture(autouse=True)
def _no_flags(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(P0, raising=False)
    monkeypatch.delenv(P8, raising=False)
    monkeypatch.delenv(P10, raising=False)


def _write(path: Path, data: bytes = b"x") -> Path:
    """Write a synthetic file while no root is watched (writing is an open too)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


@pytest.mark.parametrize(
    "rel",
    [
        "p0-held/2026-11-13T0138Z/adj/SPY.csv",
        "p0-held/manifest.jsonl",
    ],
)
def test_p0_paths_open_only_for_a_record_before_the_ruling(
    rel: str, tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    f = _write(tmp_path / rel)
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for flag in (None, "W112", "R200", "W0", "W42", "R89", "runner-faults-2", "new-lane", ""):
            if flag is None:
                monkeypatch.delenv(P0, raising=False)
            else:
                monkeypatch.setenv(P0, flag)
            with pytest.raises(p8audit.P0AuditError) as err:
                f.read_bytes()
            assert str(tmp_path) not in str(err.value) and "SPY" not in str(err.value)
        monkeypatch.setenv(P8, "W27")  # the P8 flag does not open P0
        monkeypatch.delenv(P0)
        with pytest.raises(p8audit.P0AuditError):
            f.read_bytes()
        for flag in ("W27", "W112, W111", "R36", "ideas-1", "eu-3"):
            monkeypatch.setenv(P0, flag)
            assert f.read_bytes() == b"x"
    assert len(got) == 10
    assert all(g.endswith("(P0)") and g.startswith("<P0 ") for g in got)


def test_p0_held_folder_listing_refused(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    d = _write(tmp_path / "p0-held" / "2026-11-18" / "bars" / "A.csv").parent
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for lister in (os.listdir, os.scandir, lambda p: list(Path(p).glob("*"))):
            with pytest.raises(p8audit.P0AuditError):
                lister(tmp_path / "p0-held")
        with pytest.raises(p8audit.P0AuditError):
            os.listdir(d)
        assert sorted(os.listdir(tmp_path)) == ["p0-held"]  # the root itself is open
        monkeypatch.setenv(P0, "W27")
        assert os.listdir(d) == ["A.csv"]
    assert got == ["<P0 held copy> (P0)"] * 4


def test_in_place_folders_come_from_the_manifest(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A folder the P0 manifest marks "held in place" is P0; its open neighbours are not."""
    rows = [
        {"path": "snap-x/2026-11-12/A.json", "status": "held in place (not copied), frozen"},
        {"path": "p0-held/2026-11-18/bars/B.csv", "status": "held, frozen, reproduction only"},
    ]
    _write(tmp_path / "p0-held" / "manifest.jsonl", "\n".join(map(json.dumps, rows)).encode())
    held = _write(tmp_path / "snap-x" / "2026-11-12" / "A.json")
    later = _write(tmp_path / "snap-x" / "2026-11-12" / "C.json")  # not in the manifest: P0 too
    other = _write(tmp_path / "snap-x" / "open-2026" / "A.json")
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for f in (held, later):
            with pytest.raises(p8audit.P0AuditError):
                f.read_bytes()
        with pytest.raises(p8audit.P0AuditError):
            os.listdir(held.parent)
        assert other.read_bytes() == b"x"
        assert sorted(os.listdir(tmp_path / "snap-x")) == ["2026-11-12", "open-2026"]
        monkeypatch.setenv(P0, "W20")
        assert held.read_bytes() == b"x"
    assert got == ["<P0 held in place> (P0)"] * 3
    with p8audit.watching(tmp_path / "elsewhere"):  # the rule leaves with its root
        assert held.read_bytes() == b"x"


@pytest.mark.parametrize(
    "rel",
    [
        "private-ledger/runs/2026-12-09T0715Z/data/x.csv",
        "derived/micro-1/days.csv",
        "p2x/1m/A.json",
    ],
)
def test_p2_paths_never_open(
    rel: str, tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """P2 rows (the registry's row folder, here a synthetic one), the private ledger and the table
    built from P2 rows: refused whatever the flags name; the message holds no path or value."""
    f = _write(tmp_path / rel, b"512.34")
    monkeypatch.setenv(P0, "W27")
    monkeypatch.setenv(P8, "W53 W63")
    with (
        p8audit.watching(tmp_path, {"p2x": ("P2", "<P2 rows>")}),
        p8audit.expected() as got,
    ):
        with pytest.raises(p8audit.P2AuditError) as err:
            f.read_bytes()
        with pytest.raises(p8audit.P2AuditError):
            os.listdir(f.parent)
    msg = str(err.value)
    assert "512" not in msg and str(tmp_path) not in msg and rel.split("/")[0] not in msg
    assert "No flag opens it" in msg
    assert len(got) == 2 and all(g.endswith("(P2)") for g in got)


def test_swallowed_p2_refusal_is_recorded(tmp_path: Path, p8audit: ModuleType) -> None:
    with (
        p8audit.watching(tmp_path),
        p8audit.expected() as got,
        contextlib.suppress(Exception),
    ):
        (tmp_path / "private-ledger" / "state.json").read_text()
    assert got == ["<private ledger> (P2)"]


@contextlib.contextmanager
def _key_file(p8audit: ModuleType, path: Path) -> Iterator[None]:
    p8audit._abs_files[str(path)] = ("keys", "<key or salt file>")
    p8audit._rewatch()
    try:
        yield
    finally:
        del p8audit._abs_files[str(path)]
        p8audit._rewatch()


def test_key_files_never_open(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A key or salt file named in local.toml (here a synthetic one) and the key folder: refused
    without any flag that could open them."""
    key = _write(tmp_path / "md.env", b"SECRET=abc")
    monkeypatch.setenv(P0, "W27")
    with _key_file(p8audit, key), p8audit.expected() as got:
        with pytest.raises(p8audit.KeyFileAuditError) as err:
            key.read_text()
        assert _write(tmp_path / "md.env.example").read_bytes() == b"x"  # a neighbour is open
        with pytest.raises(p8audit.KeyFileAuditError):
            p8audit.check(os.path.expanduser("~/.config/grimstrade/any.key"))
    assert "abc" not in str(err.value) and str(tmp_path) not in str(err.value)
    assert got == ["<key or salt file> (keys)"] * 2


def test_old_lane_copies_of_the_bars_are_p0(p8audit: ModuleType) -> None:
    """A worktree's old `research/data/{bars,adj}/` (P0 as fetched) is P0; the rest of
    `research/data/` (outputs, runs) is not. `check` decides from the path alone."""
    with p8audit.expected() as got:
        for sub in ("bars", "adj"):
            with pytest.raises(p8audit.P0AuditError):
                p8audit.check(REPO / "research" / "data" / sub / "SPY.csv")
        with pytest.raises(p8audit.P0AuditError):
            p8audit.check(str(REPO / "research" / "data" / "bars"))
        p8audit.check(REPO / "research" / "data" / "runs" / "x.json")
        p8audit.check(REPO / "research" / "data" / "barsx" / "x.csv")
    assert got == ["<P0 old lane copy> (P0)"] * 3


def test_one_table_and_the_names_it_relies_on(p8audit: ModuleType) -> None:
    from grimstrade import data, desktop

    assert set(p8audit.COINS) == {k for k, v in data.UNIVERSE.items() if v == data.CRYPTO}

    assert set(p8audit.SOURCES) == {"P8", "P0", "P10", "P2", "keys"}
    assert p8audit.SOURCES["P2"].flag is None and p8audit.SOURCES["keys"].flag is None
    assert p8audit.ORIGINS["private-ledger"][0] == "P2"
    assert desktop.LEDGER_DIR == "private-ledger"
    assert '"derived" / "micro-1"' in (LIB / "micro1_days.py").read_text()
    s = p8audit._snaps
    assert s.P0_REPRODUCE_ENV == P0 and s.P10_REPRODUCE_ENV == P10
    names = ("W1", "W111", "R111", "W112", "R112", "W0", "W", "x1", "W42", "W94", "R89", "R93")
    assert [g for g in names if s.p0_allowed(g)] == ["W1", "W111", "R111"]
    assert len(s.P0_RECORDS) == 106 + 10 and not s.P0_RECORDS & s.P0_UNUSED
    assert not [g for g in (*s.P0_RECORDS, *s.P0_LANES) if s.p0_allowed(g, "runner")]
    assert all(s.p0_allowed(g, "runner") and not s.p0_allowed(g) for g in s.P0_RUNNER_RECORDS)
    assert [g for g in ("W93", "insure-3", "W94", "W27", "R93") if s.p10_allowed(g)] == [
        "W93",
        "insure-3",
    ]


def _run(tmp_path: Path, flag: str | None) -> subprocess.CompletedProcess[str]:
    target = REPO / "research" / "data" / "bars" / "NO-SUCH-FILE.csv"
    code = f"try:\n    open({str(target)!r})\nexcept Exception as e:\n    print(type(e).__name__)\n"
    env = {k: v for k, v in os.environ.items() if k not in (P0, P8)}
    if flag is not None:
        env[P0] = flag
    return subprocess.run(
        [sys.executable, "-I", str(LIB / "p8audit.py"), "-c", code],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=False, timeout=120,
    )  # fmt: skip


def test_lane_run_refuses_p0_without_the_flag(tmp_path: Path) -> None:
    out = _run(tmp_path, None)
    assert (out.returncode, out.stdout.strip()) == (3, "P0AuditError")
    assert "1 restricted path(s) refused: <P0 old lane copy> (P0)" in out.stderr
    out = _run(tmp_path, "W27")
    assert (out.returncode, out.stdout.strip()) == (0, "FileNotFoundError")


RESCUE = "actions-cache-rescue/intraday-1-1"


@pytest.mark.parametrize(
    ("rel", "label"),
    [
        ("reconcile-x/pt/data/bars/SPY.csv", "<P0 runner copy>"),
        ("reconcile-x/pt/data/rates.csv", "<P0 runner copy>"),
        ("reconcile-x/pt/data/revisions.jsonl", "<P0 runner copy>"),
        ("faults-x/intraday/etf-1h/GLD.csv", "<P0 ETF hours>"),
        (f"{RESCUE}/store/etf-1h/SPY.csv", "<P0 ETF hours>"),
        (f"{RESCUE}/store/revisions.jsonl", "<P0 ETF hours>"),
        (f"{RESCUE}/_rescue/store.tar.enc", "<P0 ETF hours>"),
        ("held-x/s/data-exit-2-dry/C2-desktop/data/bars/TLT.csv", "<P0 runner copy>"),
    ],
)
def test_runner_written_p0_opens_only_for_a_replay_of_that_run(
    rel: str, label: str, tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ETF and index bars, rates and revisions written by the daily runner or copied from
    paper-trail (CoS ruling 2026-12-09 23:25 UTC): a gate's or held lane's flag does not open them,
    only a replay or reconciliation of that run does."""
    f = _write(tmp_path / rel)
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for flag in (None, "W27", "R111", "ideas-1", "eu-3", "replay-x"):
            if flag is None:
                monkeypatch.delenv(P0, raising=False)
            else:
                monkeypatch.setenv(P0, flag)
            with pytest.raises(p8audit.P0AuditError) as err:
                f.read_bytes()
            assert "P0_RUNNER_RECORDS" in str(err.value) and str(tmp_path) not in str(err.value)
        for flag in ("runner-faults-2", "W27 reconcile-reuse-1", "review-444", "data-exit-2"):
            monkeypatch.setenv(P0, flag)
            assert f.read_bytes() == b"x"
    assert got == [f"{label} (P0)"] * 6


@pytest.mark.parametrize(
    "rel",
    [
        "reconcile-x/pt/data/bars/BTC.csv",
        "reconcile-x/pt/data/bars/ETH.csv",
        "reconcile-x/pt/data/sources.jsonl",
        "reconcile-x/pt/ledger/2026-11.jsonl",
        f"{RESCUE}/store/crypto-1h/BTC-USD.csv",
        f"{RESCUE}/store/funding/PF_XBTUSD.csv",
        f"{RESCUE}/_rescue/MANIFEST.txt",
        "held-x/s/data-exit-1-dry/private/data/bars/ETH.csv",
        "held-x/s/data-exit-1-dry/sideA/crypto-1h/BTC-USD.csv",
    ],
)
def test_coin_bars_and_metadata_beside_runner_copies_stay_open(
    rel: str, tmp_path: Path, p8audit: ModuleType
) -> None:
    f = _write(tmp_path / rel)
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        assert f.read_bytes() == b"x"
    assert got == []


@pytest.mark.parametrize(
    "rel",
    [
        "research-data-held/s/data-exit-1-dry/private/data/bars/SPY.csv",
        "research-data-held/s/data-exit-1-rev/private/data/revisions.jsonl",
        "intraday-desktop/keyed/SPY.csv",  # outside the store's origin table (intraday-origin-1)
    ],
)
def test_unknown_writer_and_desktop_store_are_p2(
    rel: str, tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A copy whose writer is not established, and a desktop-store file of no known writer: P2,
    no flag."""
    f = _write(tmp_path / rel)
    monkeypatch.setenv(P0, "W27 runner-faults-2 reconcile-reuse-1 data-exit-2")
    monkeypatch.setenv(P10, "W93")
    with (
        p8audit.watching(tmp_path),
        p8audit.expected() as got,
        pytest.raises(p8audit.P2AuditError) as err,
    ):
        f.read_bytes()
    assert "No flag opens it" in str(err.value) and "SPY" not in str(err.value)
    assert len(got) == 1 and got[0].endswith("(P2)")


@pytest.mark.parametrize(
    "rel", ["actions-cache-rescue/_keys-intraday-1-1/priv.pem", f"{RESCUE}/_rescue/aes.key.enc"]
)
def test_rescued_key_material_never_opens(
    rel: str, tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    f = _write(tmp_path / rel, b"-----BEGIN")
    monkeypatch.setenv(P0, "runner-faults-2")
    with (
        p8audit.watching(tmp_path),
        p8audit.expected() as got,
        pytest.raises(p8audit.KeyFileAuditError),
    ):
        f.read_bytes()
    assert got == ["<key or salt file> (keys)"]


def test_p10_opens_only_for_a_record_that_read_it(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """P10's snapshot folders and its lane sub-folder (synthetic names: CI has no registry)."""
    origin = ("P10", "<P10 held files>")
    snap = _write(tmp_path / "p10x" / "2026-11-12" / "A.csv")
    lane = _write(tmp_path / "insure-x" / "raw-2026-11-24" / "p10y" / "B.csv")
    other = _write(tmp_path / "insure-x" / "raw-2026-11-24" / "open" / "B.csv")
    with (
        p8audit.watching(tmp_path, {"p10x": origin}, {"p10y": origin}),
        p8audit.expected() as got,
    ):
        for flag in (None, "W27", "W94", "R93", "new-lane"):
            if flag is None:
                monkeypatch.delenv(P10, raising=False)
            else:
                monkeypatch.setenv(P10, flag)
            for f in (snap, lane):
                with pytest.raises(p8audit.P10AuditError) as err:
                    f.read_bytes()
                assert str(tmp_path) not in str(err.value)
        monkeypatch.delenv(P10)
        monkeypatch.setenv(P0, "W93")  # the P0 flag does not open P10
        with pytest.raises(p8audit.P10AuditError):
            os.listdir(lane.parent)
        assert other.read_bytes() == b"x"
        for flag in ("W93", "insure-3", "W1 survey-6"):
            monkeypatch.setenv(P10, flag)
            assert snap.read_bytes() == lane.read_bytes() == b"x"
    assert got == ["<P10 held files> (P10)"] * 11
