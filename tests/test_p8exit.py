"""Private dataset P8 is retired as a data source (p8-exit-1, DECISIONS 2026-12-08).

No code path may send a request to a P8 host: every old fetcher refuses before it touches the
network, and no new file may name a P8 URL. P8's host is known here only by its digest
(`p8exit.HOST_SHA256`), so the host tests swap in a made-up digest.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "lib"))

import corpcredit1  # type: ignore[import-not-found]  # noqa: E402
import heldrebuild1_fetch  # type: ignore[import-not-found]  # noqa: E402
import heldrebuild2_fetch  # type: ignore[import-not-found]  # noqa: E402
import hhcredit1  # type: ignore[import-not-found]  # noqa: E402
import houseprice1  # type: ignore[import-not-found]  # noqa: E402
import irishdose1  # type: ignore[import-not-found]  # noqa: E402
import long_x_fetch  # type: ignore[import-not-found]  # noqa: E402
import p8exit  # type: ignore[import-not-found]  # noqa: E402
import parkedgates1  # type: ignore[import-not-found]  # noqa: E402
import r99_fetch  # type: ignore[import-not-found]  # noqa: E402
import usd1  # type: ignore[import-not-found]  # noqa: E402
import wide32  # type: ignore[import-not-found]  # noqa: E402
import wide45  # type: ignore[import-not-found]  # noqa: E402
import wide49_fetch  # type: ignore[import-not-found]  # noqa: E402
import wide50_fetch  # type: ignore[import-not-found]  # noqa: E402
import wide59_fetch  # type: ignore[import-not-found]  # noqa: E402
import wide60_fetch  # type: ignore[import-not-found]  # noqa: E402
import wide61_fetch  # type: ignore[import-not-found]  # noqa: E402

P8_CSV = p8exit.url("graph.csv?id=H.15 RIFLGFCY10_N.B")
FAKE = "blocked.example"  # made-up registrable host standing in for P8's


@pytest.fixture
def fake_host(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(p8exit, "HOST_SHA256", hashlib.sha256(FAKE.encode()).hexdigest())


@pytest.mark.parametrize(
    "url",
    [
        P8_CSV,
        f"https://vintages.{FAKE}/graph.csv?id=GDP&vintage_date=2020-01-01",
        f"https://api.{FAKE}/series/observations?series_id=H.15 RIFLGFCY10_N.B",
        "http://MAIN.Blocked.Example./graph.csv?id=X",
        f"{FAKE}/anything",
    ],
)
def test_p8_hosts_are_refused(fake_host: None, url: str) -> None:
    assert p8exit.is_p8(url)
    with pytest.raises(p8exit.P8RetiredError, match="p8-exit-1"):
        p8exit.refuse(url)


@pytest.mark.parametrize(
    "url",
    [
        "https://www.federalreserve.gov/releases/h15/data/FRB_h15_xml.zip",
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/x.csv",
        "https://download.bls.gov/pub/time.series/cu/cu.data.0.Current",
        "https://notblocked.example/x",
        f"https://{FAKE}.example.com/x",
    ],
)
def test_other_hosts_pass(fake_host: None, url: str) -> None:
    assert not p8exit.is_p8(url)
    p8exit.refuse(url)  # no exception


def _no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*a: Any, **k: Any) -> Any:
        raise AssertionError("a P8 fetcher reached the network")

    monkeypatch.setattr(subprocess, "run", boom)
    monkeypatch.setattr(urllib.request, "urlopen", boom)


FETCHERS: list[tuple[str, Callable[[], Any]]] = [
    ("hhcredit1.fetch", lambda: hhcredit1.fetch()),
    ("corpcredit1.fetch", lambda: corpcredit1.fetch()),
    ("houseprice1.fetch", lambda: houseprice1.fetch()),
    ("irishdose1.fetch", lambda: irishdose1.fetch()),
    ("wide32.fetch", lambda: wide32.fetch()),
    ("wide45._get", lambda: wide45._get("X", ["2020-01-01"], Path("/nonexistent"))),
    ("usd1.fetch_fed", lambda: usd1.fetch_fed()),
    ("parkedgates1._get", lambda: parkedgates1._get(P8_CSV)),
    ("long_x_fetch._get", lambda: long_x_fetch._get(long_x_fetch.P8V)),
    ("wide49_fetch._curl", lambda: wide49_fetch._curl(wide49_fetch.P8_URL)),
    ("wide50_fetch._curl", lambda: wide50_fetch._curl(wide50_fetch.P8_URL)),
    ("wide59_fetch._curl", lambda: wide59_fetch._curl(wide59_fetch.P8_URL)),
    ("wide60_fetch._curl", lambda: wide60_fetch._curl(wide60_fetch.P8_URL)),
    ("wide61_fetch._curl", lambda: wide61_fetch._curl(wide61_fetch.P8_URL)),
    (
        "r99_fetch._curl",
        lambda: r99_fetch._curl(
            next(u for k, u in r99_fetch.FILES.items() if "INTGSTCAM193N" in k),
            Path("/nonexistent/x.csv"),
        ),
    ),
    ("heldrebuild1_fetch._curl", lambda: heldrebuild1_fetch._curl(p8exit.url("x"))),
    ("heldrebuild2_fetch.get", lambda: heldrebuild2_fetch.get(p8exit.url("x"))),
]


@pytest.mark.parametrize("call", [f for _, f in FETCHERS], ids=[n for n, _ in FETCHERS])
def test_old_fetchers_refuse_before_any_request(
    monkeypatch: pytest.MonkeyPatch, call: Callable[[], Any]
) -> None:
    _no_network(monkeypatch)
    # Matched by message: conftest may reload research modules between tests, so the class
    # object can differ from the one imported above.
    with pytest.raises(RuntimeError, match="retired as a data source"):
        call()


def test_mixed_fetchers_still_reach_other_hosts(monkeypatch: pytest.MonkeyPatch) -> None:
    """The guard sits in front of P8 only: the same helper still fetches a Philadelphia Fed
    file (stubbed here)."""
    seen: list[list[str]] = []

    class Done:
        stdout = b"ok"

    def fake_run(cmd: list[str], **k: Any) -> Done:
        seen.append(cmd)
        return Done()

    monkeypatch.setattr(subprocess, "run", fake_run)
    url = wide59_fetch.PHIL_URL.format(name="x.xlsx")
    assert wide59_fetch._curl(url) == b"ok"
    assert seen and seen[0][-1] == url


# Files that may name a P8 URL (P8's real host or the `p8exit.url` stand-in). All of them only keep
# the URL for the record or call `p8exit.refuse` before fetching it. A new file here needs a reason
# in DECISIONS (there is no allowed P8 route: the terms forbid caching).
ALLOWED = {
    "research/lib/p8exit.py",
    "research/lib/hhcredit1.py",
    "research/lib/long_x_fetch.py",
    "research/lib/parkedgates1.py",
    "research/lib/r99_fetch.py",  # retired reader: R99's publisher B bill via P8 (r99-1, #405)
    "research/lib/usd1.py",
    "research/lib/wide32.py",
    "research/lib/wide45.py",
    "research/lib/wide49_fetch.py",
    "research/lib/wide50_fetch.py",
    "research/lib/wide59_fetch.py",
    "research/lib/wide60_fetch.py",
    "research/lib/wide61_fetch.py",
}
NETWORK = ("urlopen", '"curl"', "http_get", "requests.", "fetch_file")
HOST = re.compile(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


def _code_files() -> list[Path]:
    out: list[Path] = []
    for top in ("src", "research", "scripts", ".github"):
        for ext in ("*.py", "*.yml", "*.yaml", "*.sh"):
            out += (ROOT / top).rglob(ext)
    return out


def _names_p8(text: str) -> bool:
    return "p8exit.url(" in text or any(p8exit.is_p8(h) for h in set(HOST.findall(text)))


def test_no_new_code_names_a_p8_url() -> None:
    naming = {
        str(p.relative_to(ROOT))
        for p in _code_files()
        if _names_p8(p.read_text(encoding="utf-8", errors="replace"))
    }
    assert naming <= ALLOWED, f"new P8 URL in {sorted(naming - ALLOWED)} (p8-exit-1)"


def test_files_that_fetch_and_name_p8_carry_the_guard() -> None:
    for rel in sorted(ALLOWED - {"research/lib/p8exit.py"}):
        text = (ROOT / rel).read_text(encoding="utf-8")
        if any(n in text for n in NETWORK):
            assert "refuse(" in text, f"{rel} fetches and names a P8 URL but has no guard"
    small = (ROOT / "scripts/backfill/small.py").read_text(encoding="utf-8")
    assert f'SKIP_HOST_SHA256 = ("{p8exit.HOST_SHA256}",)' in small
