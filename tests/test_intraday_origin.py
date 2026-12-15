"""Origin table of the desktop's hourly store and the held P0 power draws (intraday-origin-1).

CoS ruling 2026-12-10: in `<cache root>/intraday-desktop/` the collector's coin rows are open, the
first-run seed of ETF hours is P0-origin, files written with the private feed's key are P2; a file
whose writer is not established is treated as P2 (the strictest class). And gate-power-4's held
folder `gate-power-4/p0-held-2026-12-15/` (#570) is P0. The open audit (research/lib/p8audit.py)
classes both by path, from the writer code. Offline: synthetic files under a temporary root.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import UTC, datetime
from pathlib import Path
from types import ModuleType
from typing import Any
from urllib.parse import urlparse

import pytest

from grimstrade import desktop, intraday, sources

P0 = "GRIMSTRADE_P0_REPRODUCE"
NOW = datetime(2026, 12, 15, 12, 0, tzinfo=UTC)
HOUR_TS = int(datetime(2026, 12, 15, 9, 0, tzinfo=UTC).timestamp())
KEYLESS = {"api.exchange.coinbase.com", "futures.kraken.com"}


@pytest.fixture(autouse=True)
def _no_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(P0, raising=False)


def _write(path: Path, data: bytes = b"x") -> Path:
    """Write a synthetic file while no root is watched (writing is an open too)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _fake_get(urls: list[str]) -> Any:
    """Synthetic answers of the keyless exchanges, one row each; records every URL asked."""

    def get(url: str) -> bytes:
        urls.append(url)
        if "coinbase" in url:
            return json.dumps([[HOUR_TS, 1.0, 3.0, 2.0, 2.5, 10.0]]).encode()
        if "historicalfundingrates" in url:
            return json.dumps(
                {
                    "rates": [
                        {
                            "timestamp": "2026-12-15T08:00:00Z",
                            "fundingRate": 0.1,
                            "relativeFundingRate": 0.001,
                        }
                    ]
                }  # fmt: skip
            ).encode()
        if "open-interest" in url:
            res = {"timestamp": [HOUR_TS], "data": [[1.0, 2.0, 0.5, 1.5]], "more": False}
            return json.dumps({"result": res}).encode()
        raise OSError(f"unexpected host {urlparse(url).hostname}")

    return get


def _rescued_store(root: Path) -> Path:
    """A synthetic rescued GitHub store in the runner's layout (intraday.collect, ETF hours on):
    BTC holds the 09:00 hour the fake exchange now shows with another close (a revision), the
    other series only their headers; plus ETF hours, the runner's revisions log and a stray file,
    none of which the seed may copy."""
    store = root / desktop.RESCUED / "intraday-100-1" / "store"
    header = ",".join(intraday.BAR_FIELDS) + "\n"
    hour = datetime.fromtimestamp(HOUR_TS, UTC)
    btc = header + ",".join(intraday._bar(hour, 2.0, 3.0, 1.0, 2.4, 10.0).values()) + "\n"
    _write(store / "crypto-1h" / "BTC-USD.csv", btc.encode())
    _write(store / "crypto-1h" / "ETH-USD.csv", header.encode())
    for t in intraday.ETFS:
        _write(store / "etf-1h" / f"{t}.csv", header.encode())
    for s in intraday.PERPS:
        _write(store / "funding" / f"{s}.csv", (",".join(intraday.FUNDING_FIELDS) + "\n").encode())
        _write(store / "open-interest" / f"{s}.csv", (",".join(intraday.OI_FIELDS) + "\n").encode())
    line = {"series": "etf-1h/SPY", "key": "k", "stored": {}, "source_now": {}, "seen_at": "t"}
    _write(store / intraday.REVISIONS, (json.dumps(line) + "\n").encode())
    _write(store / "crypto-1h" / "SOL-USD.csv", header.encode())  # not a collector series
    return store


def _tree(base: Path) -> dict[str, bytes]:
    return {p.relative_to(base).as_posix(): p.read_bytes() for p in base.rglob("*") if p.is_file()}


# What the writer code puts in the store (desktop-seed-coin-only-1): the seed copies only the coin
# series; the collector appends coin rows, its run log and its own coin revisions log. All open.
SEEDED = {
    *(f"crypto-1h/{p}.csv" for p in intraday.CRYPTO),
    *(f"funding/{s}.csv" for s in intraday.PERPS),
    *(f"open-interest/{s}.csv" for s in intraday.PERPS),
}
EXPECTED = {*SEEDED, "collect-log.jsonl", desktop.COIN_REVISIONS}


def test_the_seed_copies_only_the_coin_series(tmp_path: Path, p8audit: ModuleType) -> None:
    rescued = _rescued_store(tmp_path)
    before = _tree(rescued)
    base = tmp_path / p8audit.DESKTOP_STORE
    assert desktop.seed(base, rescued) == "intraday-100-1"
    got = _tree(base)
    assert set(got) == SEEDED == set(desktop.SEEDED)
    assert all(got[rel] == before[rel] for rel in got)  # byte copies
    assert not (base / "etf-1h").exists() and not (base / intraday.REVISIONS).exists()
    assert _tree(rescued) == before  # a copy: the rescue is untouched
    assert desktop.seed(base, rescued) is None  # only into an empty store
    assert desktop.seed(tmp_path / "other", None) is None
    empty = tmp_path / desktop.RESCUED / "intraday-101-1" / "store"
    _write(empty / "etf-1h" / "SPY.csv")
    _write(empty / intraday.REVISIONS)
    assert desktop.seed(tmp_path / "from-etf-only", empty) is None  # nothing to seed
    assert not (tmp_path / "from-etf-only").exists()


def test_the_seed_follows_no_link(tmp_path: Path) -> None:
    """Review of #606: a link anywhere on the path (a series folder, the store, the entry), a hard
    link, or a link in the destination never brings another file's bytes into the store."""
    p0 = _write(tmp_path / "held" / "BTC-USD.csv", b"P0 row\n")
    _write(tmp_path / "held" / "ETH-USD.csv", b"P0 row\n")
    # a symlinked series folder: its files are not copied, the plain folders are
    rescued = _rescued_store(tmp_path / "a")
    shutil.rmtree(rescued / "crypto-1h")
    (rescued / "crypto-1h").symlink_to(tmp_path / "held", target_is_directory=True)
    base = tmp_path / "a" / "intraday-desktop"
    assert desktop.seed(base, rescued) == "intraday-100-1"
    assert set(_tree(base)) == SEEDED - {f"crypto-1h/{p}.csv" for p in intraday.CRYPTO}
    # a hard link under a coin name: not copied
    rescued = _rescued_store(tmp_path / "b")
    (rescued / "crypto-1h" / "ETH-USD.csv").unlink()
    os.link(p0, rescued / "crypto-1h" / "ETH-USD.csv")
    base = tmp_path / "b" / "intraday-desktop"
    assert desktop.seed(base, rescued) == "intraday-100-1"
    assert "crypto-1h/ETH-USD.csv" not in _tree(base)
    assert all(b"P0" not in v for v in _tree(base).values())
    # a symlinked store or entry: never picked, never seeded from
    root = tmp_path / "c"
    plain = _rescued_store(root)  # intraday-100-1
    linked = root / desktop.RESCUED / "intraday-200-1"
    linked.mkdir(parents=True)
    (linked / "store").symlink_to(plain, target_is_directory=True)
    (root / desktop.RESCUED / "intraday-300-1").symlink_to(linked, target_is_directory=True)
    assert desktop.newest_rescue(root) == plain
    assert desktop.seed(tmp_path / "c" / "x", linked / "store") is None
    assert not (tmp_path / "c" / "x").exists()
    # a symlinked target folder in the destination: nothing seeded, the outside file untouched
    outside = _write(tmp_path / "outside" / "keep.txt", b"mine\n")
    base = tmp_path / "d" / "intraday-desktop"
    base.mkdir(parents=True)
    (base / "funding").symlink_to(outside.parent, target_is_directory=True)
    assert desktop.seed(base, plain) is None
    assert sorted(os.listdir(outside.parent)) == ["keep.txt"]
    assert sorted(os.listdir(base)) == ["funding"]


def test_the_seed_opens_each_file_once_through_no_link(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review of #606 (race): a source file or a series folder swapped for a link just before its
    open, and a link planted at the destination just before its creation, are never followed;
    `base` itself a link seeds nothing."""
    held = _write(tmp_path / "held" / "BTC-USD.csv", b"P0 row\n")
    outside = _write(tmp_path / "outside" / "ETH-USD.csv", b"mine\n")
    real_open = os.open
    swaps: dict[str, Any] = {}

    def racing_open(path: Any, flags: int, *args: Any, **kwargs: Any) -> int:
        hook = swaps.pop(str(path), None)
        if hook is not None:
            hook(kwargs.get("dir_fd"), flags)
        return real_open(path, flags, *args, **kwargs)

    def source_to_link(dir_fd: int, flags: int) -> None:
        assert not flags & os.O_CREAT
        os.unlink("BTC-USD.csv", dir_fd=dir_fd)
        os.symlink(held, "BTC-USD.csv", dir_fd=dir_fd)

    def folder_to_link(dir_fd: int, flags: int) -> None:
        os.rename("funding", "funding-moved", src_dir_fd=dir_fd, dst_dir_fd=dir_fd)
        os.symlink(tmp_path / "held", "funding", dir_fd=dir_fd)

    def destination_link(dir_fd: int, flags: int) -> None:
        if flags & os.O_CREAT:
            os.symlink(outside, "ETH-USD.csv", dir_fd=dir_fd)
        else:  # the source open comes first: wait for the create
            swaps["ETH-USD.csv"] = destination_link

    rescued = _rescued_store(tmp_path / "a")
    base = tmp_path / "a" / "intraday-desktop"
    monkeypatch.setattr(os, "open", racing_open)
    swaps.update({"BTC-USD.csv": source_to_link, "funding": folder_to_link})
    first = desktop.seed(base, rescued)
    assert not swaps  # both swaps happened, inside the seed
    rescued_b = _rescued_store(tmp_path / "b")
    base_b = tmp_path / "b" / "intraday-desktop"
    swaps["ETH-USD.csv"] = destination_link  # plants the link only at the create (O_CREAT)
    second = desktop.seed(base_b, rescued_b)
    monkeypatch.setattr(os, "open", real_open)
    assert first == "intraday-100-1"
    assert set(_tree(base)) == SEEDED - {"crypto-1h/BTC-USD.csv"} - {
        f"funding/{s}.csv" for s in intraday.PERPS
    }
    assert all(b"P0" not in v for v in _tree(base).values())
    assert not any(p.is_symlink() for p in base.rglob("*"))
    assert second == "intraday-100-1"
    assert (base_b / "crypto-1h" / "ETH-USD.csv").is_symlink()  # the planted link, not followed
    assert outside.read_bytes() == b"mine\n"
    assert not swaps
    assert _tree(base_b)["crypto-1h/ETH-USD.csv"] == b"mine\n"  # read through the planted link
    assert set(_tree(base_b)) == SEEDED  # the other five copied
    # `base` itself a link: nothing seeded, its target untouched
    target = tmp_path / "elsewhere"
    target.mkdir()
    (tmp_path / "c").mkdir()
    (tmp_path / "c" / "intraday-desktop").symlink_to(target, target_is_directory=True)
    assert desktop.seed(tmp_path / "c" / "intraday-desktop", rescued) is None
    assert os.listdir(target) == []


def test_every_file_the_desktop_collector_writes_is_open(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    rescued = _rescued_store(tmp_path)
    base = tmp_path / p8audit.DESKTOP_STORE
    urls: list[str] = []
    entry = desktop.collect(base, NOW, _fake_get(urls), rescued)  # unwatched: the writer's run
    assert entry["seeded_from"] == "intraday-100-1"
    assert not any(r.startswith("error") for r in entry["results"].values()), entry["results"]
    assert entry["results"]["crypto-1h/BTC-USD"] == "+0"  # stored hour kept as stored
    assert entry["results"]["crypto-1h/ETH-USD"] == "+1"
    assert {urlparse(u).hostname for u in urls} <= KEYLESS
    revs = [json.loads(x) for x in (base / desktop.COIN_REVISIONS).read_text().splitlines()]
    want = [("crypto-1h/BTC-USD", {"close": "2.5"})]
    assert [(r["series"], r["source_now"]) for r in revs] == want
    # A later run after the seed: no second seed, same coin rows, the revision logged once.
    later = desktop.collect(base, NOW + intraday.HOUR, _fake_get(urls), rescued)
    assert "seeded_from" not in later
    assert set(later["results"].values()) == {"+0"}
    assert len((base / desktop.COIN_REVISIONS).read_text().splitlines()) == 1
    assert len((base / "collect-log.jsonl").read_text().splitlines()) == 2
    written = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}
    assert written == EXPECTED  # a new file name from the writer must enter the table
    for rel in EXPECTED:
        assert p8audit.desktop_origin(rel)[0] is None, rel
        assert p8audit.classify(f"{p8audit.DESKTOP_STORE}/{rel}") is None, rel
    monkeypatch.delenv(P0, raising=False)
    with p8audit.watching(tmp_path), p8audit.expected() as got:  # the hook opens every file
        for rel in sorted(EXPECTED):
            assert (base / rel).read_bytes()
        for d in ("", "crypto-1h", "funding", "open-interest"):
            assert os.listdir(base / d)
        assert sorted(os.listdir(base)) == sorted(
            ["collect-log.jsonl", desktop.COIN_REVISIONS, "crypto-1h", "funding", "open-interest"]
        )
    assert got == []


def test_the_runner_keeps_its_revisions_log_name(tmp_path: Path) -> None:
    """The daily job calls `intraday.collect` without `revisions`: its log keeps its name."""
    stored = tmp_path / "crypto-1h" / "BTC-USD.csv"
    hour = datetime.fromtimestamp(HOUR_TS, UTC)
    row = intraday._bar(hour, 2.0, 3.0, 1.0, 2.4, 10.0)
    _write(stored, (",".join(intraday.BAR_FIELDS) + "\n" + ",".join(row.values()) + "\n").encode())
    intraday.collect(tmp_path, NOW, _fake_get([]), etf_hours=False)
    assert (tmp_path / intraday.REVISIONS).exists()
    assert not (tmp_path / desktop.COIN_REVISIONS).exists()


@pytest.mark.parametrize(
    ("rel", "cls"),
    [
        ("", None),
        ("crypto-1h", None),
        ("crypto-1h/BTC-USD.csv", None),
        ("open-interest/PF_ETHUSD.csv", None),
        ("funding/PF_XBTUSD.csv", None),
        ("collect-log.jsonl", None),
        ("coin-revisions.jsonl", None),
        ("etf-1h", "P0"),
        ("etf-1h/SPY.csv", "P0"),
        ("revisions.jsonl", "P0"),
        ("crypto-1h/SOL-USD.csv", "P2"),  # not a series the collector writes
        ("crypto-1h/BTC-USD.csv.tmp", "P2"),
        ("collect-log.jsonl.1", "P2"),
        ("minute/SPY.csv", "P2"),  # e.g. a file written with the private feed's key
        ("private/state.json", "P2"),
        ("crypto-1h/BTC-USD.csv\n", "P2"),  # a trailing newline is another name
        ("collect-log.jsonl\n", "P2"),
        ("crypto-1h\n", "P2"),
        ("revisions.jsonl\n", "P2"),
        ("coin-revisions.jsonl\n", "P2"),
        ("crypto-1h/coin-revisions.jsonl", "P2"),
        ("etf-1h/SPY.csv\n", "P0"),
    ],
)
def test_desktop_store_table(rel: str, cls: str | None, p8audit: ModuleType) -> None:
    assert p8audit.desktop_origin(rel)[0] == cls
    shown = p8audit.classify(f"{p8audit.DESKTOP_STORE}/{rel}".rstrip("/"))
    assert (shown is None) == (cls is None)
    if shown is not None:
        assert shown[0] == cls
        assert shown[1] == ("runner" if cls == "P0" else "P2")  # seeded hours: runner kind


def test_the_tables_coin_names_are_the_collectors(p8audit: ModuleType) -> None:
    for p in intraday.CRYPTO:
        assert p8audit.desktop_origin(f"crypto-1h/{p}.csv")[0] is None
    for s in intraday.PERPS:
        for kind in ("funding", "open-interest"):
            assert p8audit.desktop_origin(f"{kind}/{s}.csv")[0] is None
    assert p8audit.DESKTOP_STORE not in p8audit.ORIGINS  # no whole-folder P2 any more


def test_the_intraday_job_opens_no_key_and_sets_no_header(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The store's writer holds no key: the `intraday` job, run whole with the real collector (fake
    exchange answers) and a local config naming key, endpoint and salt files, opens none of them
    (watched by the hook as key files), calls no key reader and sets no request header."""
    root = tmp_path / "cache"
    keys = root / "actions-cache-rescue" / "_keys-synthetic"  # classed as key files by the hook
    env_file = _write(keys / "key.env", b"MARKETDATA_API_KEY=synthetic:synthetic\n")
    config = _write(keys / "config.json", b"{}")
    salt = _write(keys / "salt.key", b"0" * 64)
    cfg = {
        "cache": {"root": str(root)},
        "marketdata": {"env_file": str(env_file), "config_file": str(config)},
        "private": {"salt_file": str(salt)},
    }
    urls: list[str] = []
    monkeypatch.setattr(desktop, "settings", lambda path=None: cfg)
    monkeypatch.setattr(desktop.collect, "__defaults__", (_fake_get(urls), None))
    monkeypatch.setattr(sources, "HEADERS", {})
    for name in ("MARKETDATA_API_KEY", "MARKETDATA_API_CONFIG", "PRIVATE_SALT_KEY"):
        monkeypatch.delenv(name, raising=False)
    with p8audit.watching(root), p8audit.expected() as got:
        desktop.main(["intraday"], clock=lambda: NOW)
    assert got == []  # no key, config or salt file opened
    assert sources.HEADERS == {}
    assert urls and {urlparse(u).hostname for u in urls} <= KEYLESS
    assert not {"MARKETDATA_API_KEY", "MARKETDATA_API_CONFIG", "PRIVATE_SALT_KEY"} & set(os.environ)
    assert (root / p8audit.DESKTOP_STORE / "crypto-1h" / "BTC-USD.csv").exists()
    with (  # the watch does see the key files
        p8audit.watching(root),
        p8audit.expected() as got,
        pytest.raises(p8audit.KeyFileAuditError),
    ):
        env_file.read_bytes()
    assert got == ["<key or salt file> (keys)"]


@pytest.mark.parametrize(
    "rel",
    [
        "gate-power-4/p0-held-2026-12-15/NOTE.txt",
        "gate-power-4/p0-held-2026-12-15/draws-b-v1/w19.npz",
        "gate-power-4/p0-held-2026-12-15/capture/weather-2.json",
        "some-lane/p0-held-2026-12-20/draws/x.npz",  # any lane's moved-aside P0 outputs
    ],
)
def test_held_p0_power_draws_open_for_no_flag(
    rel: str, tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Outputs computed on held P0 rows after the P0 ruling: no flag opens them, not even a
    record from before the ruling (lead's call on #600)."""
    f = _write(tmp_path / rel)
    flags = (None, "W27", "W111", "ideas-1", "gate-power-4", "power-floor-1", "runner-faults-2")
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for flag in flags:
            if flag is None:
                monkeypatch.delenv(P0, raising=False)
            else:
                monkeypatch.setenv(P0, flag)
            with pytest.raises(p8audit.P0AuditError) as err:
                f.read_bytes()
            assert "No flag opens it" in str(err.value)
            assert str(tmp_path) not in str(err.value) and "w19" not in str(err.value)
        monkeypatch.setenv(P0, "W27")
        with pytest.raises(p8audit.P0AuditError):
            os.listdir(f.parent)
    assert got == ["<P0 held power draws> (P0)"] * (len(flags) + 1)


def test_gate_power_4s_other_outputs_stay_open(tmp_path: Path, p8audit: ModuleType) -> None:
    f = _write(tmp_path / "gate-power-4" / "draws-b-v1" / "w121.npz")
    _write(tmp_path / "gate-power-4" / "p0-held-2026-12-15" / "NOTE.txt")
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        assert f.read_bytes() == b"x"
        assert sorted(os.listdir(tmp_path / "gate-power-4")) == ["draws-b-v1", "p0-held-2026-12-15"]
    assert got == []


def test_a_stricter_general_origin_inside_the_store_wins(
    tmp_path: Path, p8audit: ModuleType
) -> None:
    """The store's table never loosens a general origin (a registry folder, a P10 lane folder)."""
    coin = _write(tmp_path / "intraday-desktop" / "crypto-1h" / "BTC-USD.csv")
    eth = _write(tmp_path / "intraday-desktop" / "crypto-1h" / "ETH-USD.csv")
    with (
        p8audit.watching(
            tmp_path,
            origins={"intraday-desktop/crypto-1h/BTC-USD.csv": ("P2", "<P2 rows>")},
            segments={"crypto-1h": ("P10", "<P10 held files>")},
        ),
        p8audit.expected() as got,
    ):
        with pytest.raises(p8audit.P2AuditError):
            coin.read_bytes()
        with pytest.raises(p8audit.P10AuditError):
            eth.read_bytes()
        # a table result stricter than the general one stays: seeded hours (runner P0) over P10
        shown = p8audit.classify("intraday-desktop/etf-1h/SPY.csv")
        assert shown is not None and shown[1] == "runner"
    assert got == ["<P2 rows> (P2)", "<P10 held files> (P10)"]


def test_a_symlink_takes_the_stricter_class_of_its_target(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    store = tmp_path / "intraday-desktop"
    hours = _write(store / "etf-1h" / "SPY.csv")
    ledger = _write(tmp_path / "private-ledger" / "state.json")
    outside = _write(tmp_path.parent / f"{tmp_path.name}-outside" / "key.env")
    monkeypatch.setitem(
        p8audit._abs_files, os.path.normpath(outside), ("keys", "<key or salt file>")
    )
    (store / "crypto-1h").mkdir(parents=True)
    links = {
        store / "crypto-1h" / "BTC-USD.csv": hours,  # open name -> seeded hours (P0)
        store / "crypto-1h" / "ETH-USD.csv": ledger,  # open name -> private ledger (P2)
        store / "etf-1h" / "QQQ.csv": ledger,  # P0 name -> P2: the stricter wins
        store / "collect-log.jsonl": outside,  # open name -> a watched key file outside the root
    }
    for link, target in links.items():
        link.symlink_to(target)
    monkeypatch.setenv(P0, "runner-faults-2")  # opens the seeded hours themselves
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        assert hours.read_bytes() == b"x"
        assert (store / "crypto-1h" / "BTC-USD.csv").read_bytes() == b"x"
        monkeypatch.delenv(P0)
        with pytest.raises(p8audit.P0AuditError):
            (store / "crypto-1h" / "BTC-USD.csv").read_bytes()
        monkeypatch.setenv(P0, "runner-faults-2")
        for link in list(links)[1:3]:
            with pytest.raises(p8audit.P2AuditError):
                link.read_bytes()
        with pytest.raises(p8audit.KeyFileAuditError):
            (store / "collect-log.jsonl").read_bytes()
    assert got == [
        "<P0 ETF hours> (P0)",
        "<private ledger> (P2)",
        "<private ledger> (P2)",
        "<key or salt file> (keys)",
    ]


def test_a_link_opens_only_with_a_flag_for_its_own_class_and_its_targets(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A link whose own class and target class differ in source or kind opens only when the
    flags allow both (each source and kind has its own flag); the same class still opens."""
    p10 = _write(tmp_path / "p10dir" / "idx" / "a.csv")
    held = _write(tmp_path / "p0-held" / "bars" / "SPY.csv")
    hours = _write(tmp_path / "intraday-desktop" / "etf-1h" / "SPY.csv")
    held_to_p10 = tmp_path / "p0-held" / "bars" / "QQQ.csv"
    hours_to_p10 = tmp_path / "intraday-desktop" / "etf-1h" / "QQQ.csv"
    held_to_held = tmp_path / "p0-held" / "bars" / "GLD.csv"
    hours_to_hours = tmp_path / "intraday-desktop" / "etf-1h" / "GLD.csv"
    for link, target in ((held_to_p10, p10), (hours_to_p10, p10), (held_to_held, held),
                         (hours_to_hours, hours)):  # fmt: skip
        link.symlink_to(target)
    p10_flag = "GRIMSTRADE_P10_REPRODUCE"
    monkeypatch.delenv(p10_flag, raising=False)
    origins = {"p10dir": ("P10", "<P10 held files>")}
    with p8audit.watching(tmp_path, origins=origins), p8audit.expected() as got:
        monkeypatch.setenv(P0, "W27")
        with pytest.raises(p8audit.P10AuditError):
            held_to_p10.read_bytes()
        assert held_to_held.read_bytes() == b"x"  # same source and kind: the P0 flag opens it
        monkeypatch.setenv(P0, "runner-faults-2")
        with pytest.raises(p8audit.P10AuditError):
            hours_to_p10.read_bytes()
        assert hours_to_hours.read_bytes() == b"x"
        monkeypatch.setenv(p10_flag, "W93")  # both flags set: each class allowed, so it opens
        assert hours_to_p10.read_bytes() == b"x"
        monkeypatch.setenv(P0, "W27")
        assert held_to_p10.read_bytes() == b"x"
        with pytest.raises(p8audit.P0AuditError):  # W27 is not a replay of the runner's record
            hours_to_p10.read_bytes()
    assert got == ["<P10 held files> (P10)"] * 2 + ["<P0 ETF hours> (P0)"]
