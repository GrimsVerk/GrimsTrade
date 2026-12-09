"""P0 held copy (p0-held-copy-1): the old price host is barred, the harness reads the held copy.

- The documented rebuild (`research/lib/fetch.py`) and every research fetcher that asked the old
  price host refuse before any request, with the "barred; use the held copy" message; the eu-1
  and eu-2 fetches refuse before they create a folder or stamp.
- Other hosts pass the guard.
- `harness.bar_dirs()` takes `[p0] held_dir` (one path or a list, relative to the cache root),
  falls back to the old `research/data/`, and fails clearly with neither.
- `harness.load_history()` reads the first held folder that has a file, `adj/` over `bars/`.
Offline: urlopen is replaced by a function that fails the test if it is ever called.
"""

from __future__ import annotations

import importlib.util
import sys
import urllib.request
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Any
from urllib.parse import urlsplit

import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
BARRED = "barred; use the held copy (P0, reproduction only)"


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, LIB / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def no_network(monkeypatch: Any) -> None:
    def urlopen(*a: Any, **k: Any) -> Any:
        raise AssertionError("a network request was made")

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)


@pytest.fixture(scope="module")
def mods() -> Iterator[dict[str, ModuleType]]:
    saved = list(sys.path)
    sys.path.insert(0, str(LIB))
    names = ("p0held", "fetch", "eu1_data", "survey5_fetch", "fetch_insure2", "fetch_insure3")
    yield {n: _load(n) for n in names}
    sys.path[:] = saved


def host_url(mods: dict[str, ModuleType]) -> str:
    """A request URL of the old host, as main's own code builds it."""
    url: str = mods["survey5_fetch"].URL.format(t="SPY", now=0)
    return url


def test_the_documented_rebuild_refuses(mods: dict[str, ModuleType], no_network: None) -> None:
    f = mods["fetch"]
    with pytest.raises(mods["p0held"].P0HeldError, match=r"barred; use the held copy"):
        f.main()
    with pytest.raises(mods["p0held"].P0HeldError, match=r"P0, reproduction only"):
        f.yahoo_all("SPY", None)
    with pytest.raises(mods["p0held"].P0HeldError):
        f.get(host_url(mods))


@pytest.mark.parametrize("lib", ["eu1_data", "survey5_fetch", "fetch_insure2", "fetch_insure3"])
def test_other_fetchers_refuse_the_host(
    mods: dict[str, ModuleType], no_network: None, lib: str
) -> None:
    with pytest.raises(mods["p0held"].P0HeldError) as e:
        mods[lib].get(host_url(mods))
    assert BARRED in str(e.value)


def test_eu_fetches_refuse_before_any_folder_or_stamp(
    mods: dict[str, ModuleType], no_network: None, monkeypatch: Any, tmp_path: Path
) -> None:
    """eu1_data/eu2_data `fetch` swallow a failed ticker and then stamp a new raw-<date> folder,
    which `newest_raw()` would pick over the cached one: the whole fetch refuses first."""
    e1 = mods["eu1_data"]
    monkeypatch.setattr(e1, "cache_root", lambda: tmp_path)
    e2 = _load("eu2_data")  # imports the eu1_data loaded above (sys.modules)
    for fetch in (e1.fetch, e2.fetch):
        with pytest.raises(mods["p0held"].P0HeldError, match=r"barred; use the held copy"):
            fetch()
    assert list(tmp_path.iterdir()) == []


def test_guard_matches_the_host_and_its_subdomains_only(mods: dict[str, ModuleType]) -> None:
    p0 = mods["p0held"]
    host = urlsplit(host_url(mods)).hostname or ""
    domain = host.split(".", 2)[-1]  # the registrable domain
    assert p0.is_p0_host(host_url(mods))
    assert p0.is_p0_host(f"https://{domain}/x") and p0.is_p0_host(f"https://a.b.{domain}.")
    assert not p0.is_p0_host(f"https://not{domain}/x")
    assert not p0.is_p0_host(f"https://example.org/{domain}")
    assert not p0.is_p0_host("https://api.exchange.coinbase.com/products/BTC-USD/candles")
    p0.refuse("https://www.bitstamp.net/api/v2/ohlc/btcusd/")  # other hosts pass quietly


@pytest.fixture
def harness(monkeypatch: Any, tmp_path: Path) -> Iterator[ModuleType]:
    pytest.importorskip("numpy")
    saved = list(sys.path)
    sys.path.insert(0, str(LIB))
    h = _load("harness")
    monkeypatch.setattr(h, "DATA", tmp_path / "old-research-data")
    yield h
    sys.path[:] = saved


def write_bars(folder: Path, sub: str, sym: str, closes: list[float]) -> None:
    (folder / sub).mkdir(parents=True, exist_ok=True)
    days = ["2025-11-05", "2025-11-06", "2025-11-07", "2025-11-10", "2025-11-11"]
    rows = ["date,open,high,low,close,volume"]
    rows += [f"{d},{c},{c},{c},{c},1" for d, c in zip(days, closes, strict=False)]
    (folder / sub / f"{sym}.csv").write_text("\n".join(rows) + "\n")


def config(tmp_path: Path, body: str) -> Path:
    p = tmp_path / "local.toml"
    p.write_text(f'[cache]\nroot = "{tmp_path / "cache"}"\n\n{body}')
    return p


def test_held_dir_list_is_relative_to_the_cache_root(harness: ModuleType, tmp_path: Path) -> None:
    for v in ("p0-held/v1", "p0-held/x"):
        (tmp_path / "cache" / v / "bars").mkdir(parents=True)
    cfg = config(tmp_path, '[p0]\nheld_dir = ["p0-held/v1", "p0-held/x"]\n')
    assert harness.bar_dirs(cfg) == [tmp_path / "cache/p0-held/v1", tmp_path / "cache/p0-held/x"]
    one = config(tmp_path, f'[p0]\nheld_dir = "{tmp_path / "cache/p0-held/v1"}"\n')
    assert harness.bar_dirs(one) == [tmp_path / "cache/p0-held/v1"]


def test_a_missing_held_folder_fails_clearly(harness: ModuleType, tmp_path: Path) -> None:
    cfg = config(tmp_path, '[p0]\nheld_dir = "p0-held/gone"\n')
    with pytest.raises(FileNotFoundError, match=r"P0 is held, frozen, reproduction only"):
        harness.bar_dirs(cfg)


def test_fallback_to_the_old_folder_then_a_clear_failure(
    harness: ModuleType, tmp_path: Path
) -> None:
    cfg = config(tmp_path, "")
    with pytest.raises(FileNotFoundError, match=r"set \[p0\] held_dir"):
        harness.bar_dirs(cfg)
    (harness.DATA / "bars").mkdir(parents=True)
    assert harness.bar_dirs(cfg) == [harness.DATA]
    assert harness.bar_dirs(tmp_path / "no-such.toml") == [harness.DATA]


def test_load_history_reads_the_first_held_folder_with_the_file(
    harness: ModuleType, monkeypatch: Any, tmp_path: Path
) -> None:
    a, b = tmp_path / "a", tmp_path / "b"
    write_bars(a, "bars", "SPY", [1, 2, 3, 4, 5])
    write_bars(b, "bars", "SPY", [9, 9, 9, 9, 9])  # shadowed by a
    write_bars(b, "bars", "QQQ", [1, 1, 1, 1, 1])
    write_bars(b, "adj", "QQQ", [7, 7, 7, 7, 7])  # adjusted beats raw
    monkeypatch.setattr(harness, "bar_dirs", lambda config=None: [a, b])
    got = harness.load_history("train", syms=["SPY", "QQQ"])
    assert [x.close for x in got["SPY"]] == [1, 2, 3, 4]  # 2025-11-11 is after the train cut
    assert [x.close for x in got["QQQ"]] == [7, 7, 7, 7]
    raw = harness.load_history("heldout", adjusted=False, syms=["QQQ"])
    assert raw["QQQ"][-1].date == date(2025, 11, 11) and raw["QQQ"][-1].close == 1
    with pytest.raises(FileNotFoundError, match=r"no bars for GLD"):
        harness.load_history("train", syms=["GLD"])


def test_bar_path_and_load_raw_read_the_held_folders(
    harness: ModuleType, monkeypatch: Any, tmp_path: Path
) -> None:
    """data-paths-2: the loaders the moved research libs use."""
    a, b = tmp_path / "a", tmp_path / "b"
    write_bars(a, "adj", "SPY", [1, 2, 3, 4, 5])
    write_bars(b, "adj", "SPY", [9, 9, 9, 9, 9])  # shadowed by a
    write_bars(b, "bars", "IRX", [4, 4, 4, 4, 4])
    monkeypatch.setattr(harness, "bar_dirs", lambda config=None: [a, b])
    assert harness.bar_path("SPY") == a / "adj" / "SPY.csv"
    assert harness.bar_path("IRX", "bars") == b / "bars" / "IRX.csv"
    assert harness.find_bar("IRX", "adj") is None
    with pytest.raises(FileNotFoundError, match=r"no adj/GLD.csv .*P0 is held"):
        harness.bar_path("GLD")
    with pytest.raises(ValueError):
        harness.find_bar("SPY", "runs")
    assert [x.close for x in harness.load_raw("IRX")] == [4, 4, 4, 4, 4]
    assert harness.load_raw("GLD") == []  # as grimstrade.data.load gives for a missing file


def test_held_data_takes_the_first_held_folder_then_the_old_folder(
    harness: ModuleType, tmp_path: Path
) -> None:
    """data-paths-2: older downloads (not P0) through `[research_data] held_dir`."""
    cfg = config(tmp_path, '[research_data]\nheld_dir = ["held/a", "held/b"]\n')
    a, b = tmp_path / "cache/held/a", tmp_path / "cache/held/b"
    (b / "oni").mkdir(parents=True)
    (b / "oni" / "oni.ascii.txt").write_text("x\n")
    assert harness.held_data("oni/oni.ascii.txt", cfg) == b / "oni" / "oni.ascii.txt"
    (a / "oni").mkdir(parents=True)
    (a / "oni" / "oni.ascii.txt").write_text("x\n")
    assert harness.held_data("oni/oni.ascii.txt", cfg) == a / "oni" / "oni.ascii.txt"
    (harness.DATA / "kp").mkdir(parents=True)
    (harness.DATA / "kp" / "k.txt").write_text("x\n")
    assert harness.held_data("kp/k.txt", cfg) == harness.DATA / "kp" / "k.txt"  # fallback
    assert harness.held_data("nyfed", cfg) == a / "nyfed"  # missing: names the held folder
    assert harness.held_data("nyfed", tmp_path / "no-such.toml") == harness.DATA / "nyfed"
