"""Tier 1 hosts (guards-2): every code path that asked one refuses before any request or folder.

- `research/lib/tier1.py` matches the ECB data API host and the Norway central bank's data API
  host (and their subdomains) by hash, and lets the same organisations' main sites through.
- eu-1's `fetch-fx` (and `get`) and eu-8's `fetch` raise `Tier1Error` with a pointer to the
  owner's hand download, create no folder, and make no request: an audit hook sees zero socket,
  urllib or subprocess events while they run.
- `scripts/backfill/small.py` asks neither host, no longer asks the two Real-Time Data Set file
  names that do not exist, and refuses to save an HTML page under a zip/xlsx/xls name.
Offline: nothing here opens a socket (the audit hook would fail the test if anything tried).
"""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "research" / "lib"
ECB = "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?format=csvdata"
NORWAY = "https://data.norges-bank.no/api/data/GOVT_ZEROCOUPON/B.10Y.?format=csv"
WATCHED = ("socket.", "urllib.Request", "subprocess.Popen", "os.system", "os.exec", "os.posix")

_seen: list[str] | None = None


def _hook(event: str, args: tuple[Any, ...]) -> None:
    if _seen is not None and event.startswith(WATCHED):
        _seen.append(event)


sys.addaudithook(_hook)  # cannot be removed; records only inside `audited()`


@contextmanager
def audited() -> Iterator[list[str]]:
    global _seen
    events: list[str] = []
    _seen = events
    try:
        yield events
    finally:
        _seen = None


def _load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def lib() -> Iterator[dict[str, ModuleType]]:
    saved = list(sys.path)
    sys.path.insert(0, str(LIB))
    mods = {n: _load(n, LIB / f"{n}.py") for n in ("p0held", "tier1", "eu1_data")}
    yield mods
    sys.path[:] = saved


def test_guard_matches_the_two_hosts_and_their_subdomains_only(
    lib: dict[str, ModuleType],
) -> None:
    t = lib["tier1"]
    assert t.tier1_host(ECB) == "the ECB data API host"
    assert t.tier1_host(NORWAY) == "the Norway central bank's data API host"
    for url in ("HTTPS://Data-API.ECB.europa.eu./x", "https://a.data-api.ecb.europa.eu:443/x"):
        assert t.tier1_host(url) == "the ECB data API host"
    for url in (
        "https://www.ecb.europa.eu/press/key/shared/data/all_ECB_speeches.csv",  # main site
        "https://ecb.europa.eu/",
        "https://www.norges-bank.no/en/topics/Statistics/",  # main site
        "https://notdata.norges-bank.no/x",
        "https://example.org/data-api.ecb.europa.eu",
        "https://ec.europa.eu/eurostat/api/",
    ):
        assert t.tier1_host(url) is None, url
        t.refuse(url)  # passes quietly
    with pytest.raises(t.Tier1Error, match=r"Tier 1.*by hand: get it"):
        t.refuse(NORWAY, "get it")


def test_eu1_fetch_fx_refuses_before_any_request_or_folder(
    lib: dict[str, ModuleType], monkeypatch: Any, tmp_path: Path
) -> None:
    e1, t = lib["eu1_data"], lib["tier1"]
    monkeypatch.setattr(e1, "cache_root", lambda: tmp_path)
    assert t.tier1_host(e1.ECB_URL)
    with audited() as events:
        with pytest.raises(t.Tier1Error, match=r"ECB data API host.*owner may download by hand"):
            e1.fetch(fx_only=True)
        with pytest.raises(t.Tier1Error, match=r"USD-EUR\.csv"):
            e1.get(e1.ECB_URL)
        with pytest.raises(lib["p0held"].P0HeldError):  # the full fetch: P0 refuses first
            e1.fetch()
    assert events == []
    assert list(tmp_path.iterdir()) == []


def test_eu1_fetch_fx_command_line_refuses(
    lib: dict[str, ModuleType], monkeypatch: Any, tmp_path: Path
) -> None:
    """`eu1_data.py fetch-fx` as run from the shell (its `__main__` block)."""
    import runpy

    monkeypatch.setattr(sys, "argv", ["eu1_data.py", "fetch-fx"])
    monkeypatch.chdir(tmp_path)
    with audited() as events, pytest.raises(lib["tier1"].Tier1Error):
        runpy.run_path(str(LIB / "eu1_data.py"), run_name="__main__")
    assert events == []
    assert list(tmp_path.iterdir()) == []


def test_eu8_fetch_refuses_before_any_request_or_folder(
    lib: dict[str, ModuleType], monkeypatch: Any, tmp_path: Path
) -> None:
    pytest.importorskip("numpy")
    eu8 = _load("eu8", LIB / "eu8.py")
    monkeypatch.setattr(eu8.long_bond, "cache_root", lambda: tmp_path)
    assert all(lib["tier1"].tier1_host(u) for u in eu8.ECB_FILES.values())
    tier1_error = sys.modules["tier1"].Tier1Error
    with audited() as events, pytest.raises(tier1_error, match=r"ECB data API host"):
        eu8.fetch()
    assert events == []
    assert list(tmp_path.iterdir()) == []


def test_no_research_lib_or_script_url_left_unguarded(lib: dict[str, ModuleType]) -> None:
    """Every source file that still names a Tier 1 host also calls the guard."""
    import re

    t = lib["tier1"]
    hits = []
    roots = [*LIB.glob("*.py"), *(ROOT / "scripts").rglob("*.py"), *(ROOT / "src").rglob("*.py")]
    for path in roots:
        text = path.read_text(encoding="utf-8")
        urls = re.findall(r"https?://[A-Za-z0-9.-]+", text)
        if any(t.tier1_host(u) for u in urls):
            hits.append(path.name)
            assert "tier1" in text, f"{path} names a Tier 1 host without the guard"
    assert sorted(hits) == ["eu1_data.py", "eu8.py"]


@pytest.fixture
def small(monkeypatch: Any, tmp_path: Path) -> ModuleType:
    mod = _load("small_backfill", ROOT / "scripts" / "backfill" / "small.py")
    monkeypatch.setattr(mod, "cache_root", lambda: tmp_path)
    monkeypatch.setattr(mod.time, "sleep", lambda s: None)
    return mod


HTML_404 = b"<!DOCTYPE html>\r\n<html><head><title>Error - 404</title></head></html>"


def test_small_asks_no_tier1_host_and_no_missing_rtds_name(
    small: ModuleType, lib: dict[str, ModuleType]
) -> None:
    jobs = small.whole_history() + small.chunked() + small.coinmetrics("x")
    assert not [u for _, u in jobs if lib["tier1"].tier1_host(u)]
    rtds = [rel.rsplit("/", 1)[1] for rel, _ in jobs if rel.startswith("philly-rtdsm/")]
    assert rtds == ["routputqvqd.xlsx", "pcpiMvMd.xlsx", "employmvmd.xlsx"]


def test_small_checked_refuses_an_html_page_under_a_file_name(small: ModuleType) -> None:
    for rel in ("philly-rtdsm/d/pcpiMvMd.xlsx", "french/d/F.zip", "shiller/d/ie_data.xls"):
        with pytest.raises(ValueError, match=r"not a \.xls[x]? file|not a \.zip file"):
            small.checked(rel, HTML_404)
    assert small.checked("a/b.XLSX", b"PK\x03\x04rest") == b"PK\x03\x04rest"
    assert small.checked("a/b.xls", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1x").startswith(b"\xd0")
    assert small.checked("a/b.json", b"{}") == b"{}"  # other kinds pass unchecked


def test_small_main_saves_no_html_page_as_a_workbook(
    small: ModuleType, monkeypatch: Any, tmp_path: Path
) -> None:
    rel, url = "philly-rtdsm/d/pcpiMvMd.xlsx", "https://www.philadelphiafed.org/x/pcpiMvMd.xlsx"
    monkeypatch.setattr(small, "whole_history", lambda: [(rel, url), ("ok/a.zip", url + "z")])
    monkeypatch.setattr(small, "chunked", lambda: [])

    def http_get(u: str) -> bytes:
        if "coinmetrics" in u:
            return b'{"data": []}'
        return b"PK\x03\x04zip" if u.endswith("z") else HTML_404

    monkeypatch.setattr(small, "http_get", http_get)
    with audited() as events:
        assert small.main() == 1
    assert events == []
    assert not (tmp_path / rel).exists()
    assert (tmp_path / "ok" / "a.zip").read_bytes() == b"PK\x03\x04zip"
