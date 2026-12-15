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
from datetime import UTC, datetime
from pathlib import Path
from types import ModuleType
from typing import Any
from urllib.parse import urlparse

import pytest

from grimstrade import desktop, intraday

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
    """A synthetic rescued GitHub store in the runner's layout (intraday.collect, ETF hours on)."""
    store = root / desktop.RESCUED / "intraday-100-1" / "store"
    header = ",".join(intraday.BAR_FIELDS) + "\n"
    for p in intraday.CRYPTO:
        _write(store / "crypto-1h" / f"{p}.csv", header.encode())
    for t in intraday.ETFS:
        _write(store / "etf-1h" / f"{t}.csv", header.encode())
    for s in intraday.PERPS:
        _write(store / "funding" / f"{s}.csv", (",".join(intraday.FUNDING_FIELDS) + "\n").encode())
        _write(store / "open-interest" / f"{s}.csv", (",".join(intraday.OI_FIELDS) + "\n").encode())
    line = {"series": "etf-1h/SPY", "key": "k", "stored": {}, "source_now": {}, "seen_at": "t"}
    _write(store / intraday.REVISIONS, (json.dumps(line) + "\n").encode())
    return store


# What the writer code puts in the store, by class: the seed copies the rescued store (coin
# series, ETF hours, revisions log); the collector appends coin rows and its run log.
EXPECTED = {
    **{f"crypto-1h/{p}.csv": None for p in intraday.CRYPTO},
    **{f"funding/{s}.csv": None for s in intraday.PERPS},
    **{f"open-interest/{s}.csv": None for s in intraday.PERPS},
    "collect-log.jsonl": None,
    **{f"etf-1h/{t}.csv": "P0" for t in intraday.ETFS},
    intraday.REVISIONS: "P0",
}


def test_every_file_the_desktop_collector_writes_is_classed_by_its_writer(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    rescued = _rescued_store(tmp_path)
    base = tmp_path / p8audit.DESKTOP_STORE
    urls: list[str] = []
    entry = desktop.collect(base, NOW, _fake_get(urls), rescued)  # unwatched: the writer's run
    assert entry["seeded_from"] == "intraday-100-1"
    assert not any(r.startswith("error") for r in entry["results"].values()), entry["results"]
    assert {urlparse(u).hostname for u in urls} <= KEYLESS
    written = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}
    assert written == set(EXPECTED)  # a new file name from the writer must enter the table
    for rel, cls in EXPECTED.items():
        assert p8audit.desktop_origin(rel)[0] == cls, rel
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for rel, cls in sorted(EXPECTED.items()):
            f = base / rel
            if cls is None:
                assert f.read_bytes()
                continue
            for flag in (None, "W27", "ideas-1"):  # a gate's flag never opens runner hours
                if flag is None:
                    monkeypatch.delenv(P0, raising=False)
                else:
                    monkeypatch.setenv(P0, flag)
                with pytest.raises(p8audit.P0AuditError) as err:
                    f.read_bytes()
                assert str(tmp_path) not in str(err.value)
            monkeypatch.setenv(P0, "runner-faults-2")  # a replay of the runner's record
            assert f.read_bytes()
            monkeypatch.delenv(P0)
        assert sorted(os.listdir(base)) == sorted(
            [
                "collect-log.jsonl",
                "crypto-1h",
                "etf-1h",
                "funding",
                "open-interest",
                "revisions.jsonl",
            ]
        )
        assert sorted(os.listdir(base / "crypto-1h")) == sorted(f"{p}.csv" for p in intraday.CRYPTO)
        with pytest.raises(p8audit.P0AuditError):
            os.listdir(base / "etf-1h")
    assert len(got) == 3 * (len(intraday.ETFS) + 1) + 1
    assert all(g == "<P0 ETF hours> (P0)" for g in got)


@pytest.mark.parametrize(
    ("rel", "cls"),
    [
        ("", None),
        ("crypto-1h", None),
        ("crypto-1h/BTC-USD.csv", None),
        ("open-interest/PF_ETHUSD.csv", None),
        ("funding/PF_XBTUSD.csv", None),
        ("collect-log.jsonl", None),
        ("etf-1h", "P0"),
        ("etf-1h/SPY.csv", "P0"),
        ("revisions.jsonl", "P0"),
        ("crypto-1h/SOL-USD.csv", "P2"),  # not a series the collector writes
        ("crypto-1h/BTC-USD.csv.tmp", "P2"),
        ("collect-log.jsonl.1", "P2"),
        ("minute/SPY.csv", "P2"),  # e.g. a file written with the private feed's key
        ("private/state.json", "P2"),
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


def test_the_intraday_job_never_reads_the_market_data_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The store's writer holds no key: the `intraday` job never calls the key or salt readers
    and sets no secret in its environment."""

    def no_key(*a: object, **k: object) -> dict[str, str]:
        raise AssertionError("the intraday job read a key")

    seen: dict[str, Any] = {}

    def fake_collect(
        base: Path, now: datetime, get: object, etf_hours: bool = True
    ) -> dict[str, str]:
        seen.update(base=base, etf_hours=etf_hours, env=dict(os.environ))
        return {}

    monkeypatch.setattr(desktop, "settings", lambda path=None: {"cache": {"root": str(tmp_path)}})
    monkeypatch.setattr(desktop, "secrets_from", no_key)
    monkeypatch.setattr(desktop, "salt_from", no_key)
    monkeypatch.setattr(intraday, "collect", fake_collect)
    for name in ("MARKETDATA_API_KEY", "MARKETDATA_API_CONFIG", "PRIVATE_SALT_KEY"):
        monkeypatch.delenv(name, raising=False)
    desktop.main(["intraday"], clock=lambda: NOW)
    assert seen["base"] == tmp_path / "intraday-desktop" and seen["etf_hours"] is False
    assert not {"MARKETDATA_API_KEY", "MARKETDATA_API_CONFIG"} & set(seen["env"])


@pytest.mark.parametrize(
    "rel",
    [
        "gate-power-4/p0-held-2026-12-15/NOTE.txt",
        "gate-power-4/p0-held-2026-12-15/draws-b-v1/w19.npz",
        "gate-power-4/p0-held-2026-12-15/capture/weather-2.json",
        "some-lane/p0-held-2026-12-20/draws/x.npz",  # any lane's moved-aside P0 outputs
    ],
)
def test_held_p0_power_draws_are_refused_without_the_flag(
    rel: str, tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    f = _write(tmp_path / rel)
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for flag in (None, "gate-power-4", "power-floor-1", "W112", "runner-faults-2"):
            if flag is None:
                monkeypatch.delenv(P0, raising=False)
            else:
                monkeypatch.setenv(P0, flag)
            with pytest.raises(p8audit.P0AuditError) as err:
                f.read_bytes()
            assert str(tmp_path) not in str(err.value) and "w19" not in str(err.value)
        with pytest.raises(p8audit.P0AuditError):
            os.listdir(f.parent)
        monkeypatch.setenv(P0, "W27")  # P0's held kind: a record before the ruling
        assert f.read_bytes() == b"x"
    assert got == ["<P0 held power draws> (P0)"] * 6


def test_gate_power_4s_other_outputs_stay_open(tmp_path: Path, p8audit: ModuleType) -> None:
    f = _write(tmp_path / "gate-power-4" / "draws-b-v1" / "w121.npz")
    _write(tmp_path / "gate-power-4" / "p0-held-2026-12-15" / "NOTE.txt")
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        assert f.read_bytes() == b"x"
        assert sorted(os.listdir(tmp_path / "gate-power-4")) == ["draws-b-v1", "p0-held-2026-12-15"]
    assert got == []
