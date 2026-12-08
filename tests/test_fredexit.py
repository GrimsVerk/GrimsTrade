"""FRED / ALFRED are retired as a data source (fred-exit-1, DECISIONS 2026-12-08).

No code path may send a request to a FRED Services host: every old fetcher refuses before it
touches the network, and no new file may name a FRED URL.
"""

from __future__ import annotations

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
import fredexit  # type: ignore[import-not-found]  # noqa: E402
import hhcredit1  # type: ignore[import-not-found]  # noqa: E402
import houseprice1  # type: ignore[import-not-found]  # noqa: E402
import irishdose1  # type: ignore[import-not-found]  # noqa: E402
import long_x_fetch  # type: ignore[import-not-found]  # noqa: E402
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

FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10"


@pytest.mark.parametrize(
    "url",
    [
        FRED_CSV,
        "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=GDP&vintage_date=2020-01-01",
        "https://api.stlouisfed.org/fred/series/observations?series_id=DGS10",
        "http://FRED.StLouisFed.org./graph/fredgraph.csv?id=X",
        "stlouisfed.org/anything",
    ],
)
def test_fred_hosts_are_refused(url: str) -> None:
    assert fredexit.is_fred(url)
    with pytest.raises(fredexit.FredRetiredError, match="fred-exit-1"):
        fredexit.refuse(url)


@pytest.mark.parametrize(
    "url",
    [
        "https://www.federalreserve.gov/releases/h15/data/FRB_h15_xml.zip",
        "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/x.csv",
        "https://download.bls.gov/pub/time.series/cu/cu.data.0.Current",
        "https://notstlouisfed.org/x",
        "https://stlouisfed.org.example.com/x",
    ],
)
def test_other_hosts_pass(url: str) -> None:
    assert not fredexit.is_fred(url)
    fredexit.refuse(url)  # no exception


def _no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def boom(*a: Any, **k: Any) -> Any:
        raise AssertionError("a FRED fetcher reached the network")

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
    ("parkedgates1._get", lambda: parkedgates1._get(FRED_CSV)),
    ("long_x_fetch._get", lambda: long_x_fetch._get(long_x_fetch.ALFRED)),
    ("wide49_fetch._curl", lambda: wide49_fetch._curl(wide49_fetch.FRED_URL)),
    ("wide50_fetch._curl", lambda: wide50_fetch._curl(wide50_fetch.FRED_URL)),
    ("wide59_fetch._curl", lambda: wide59_fetch._curl(wide59_fetch.FRED_URL)),
    ("wide60_fetch._curl", lambda: wide60_fetch._curl(wide60_fetch.FRED_URL)),
    ("wide61_fetch._curl", lambda: wide61_fetch._curl(wide61_fetch.FRED_URL)),
    (
        "r99_fetch._curl",
        lambda: r99_fetch._curl(
            r99_fetch.FILES["r99-1/fred/INTGSTCAM193N.csv"], Path("/nonexistent/x.csv")
        ),
    ),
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
    """The guard sits in front of FRED only: the same helper still fetches a Philadelphia Fed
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


# Files that may name a FRED Services URL. All of them only keep the URL for the record or call
# `fredexit.refuse` before fetching it. A new file here needs a reason in DECISIONS (there is no
# allowed FRED route: the terms forbid caching).
ALLOWED = {
    "research/lib/fredexit.py",
    "research/lib/hhcredit1.py",
    "research/lib/long_x_fetch.py",
    "research/lib/parkedgates1.py",
    "research/lib/r99_fetch.py",  # retired reader: R99's publisher B bill via FRED (r99-1, #405)
    "research/lib/usd1.py",
    "research/lib/wide32.py",
    "research/lib/wide45.py",
    "research/lib/wide49_fetch.py",
    "research/lib/wide50_fetch.py",
    "research/lib/wide59_fetch.py",
    "research/lib/wide60_fetch.py",
    "research/lib/wide61_fetch.py",
    "scripts/backfill/small.py",
}
NETWORK = ("urlopen", '"curl"', "http_get", "requests.", "fetch_file")


def _code_files() -> list[Path]:
    out: list[Path] = []
    for top in ("src", "research", "scripts", ".github"):
        for ext in ("*.py", "*.yml", "*.yaml", "*.sh"):
            out += (ROOT / top).rglob(ext)
    return out


def test_no_new_code_names_a_fred_url() -> None:
    naming = {
        str(p.relative_to(ROOT))
        for p in _code_files()
        if "stlouisfed.org" in p.read_text(encoding="utf-8", errors="replace")
    }
    assert naming <= ALLOWED, f"new FRED URL in {sorted(naming - ALLOWED)} (fred-exit-1)"


def test_files_that_fetch_and_name_fred_carry_the_guard() -> None:
    for rel in sorted(ALLOWED - {"research/lib/fredexit.py", "scripts/backfill/small.py"}):
        text = (ROOT / rel).read_text(encoding="utf-8")
        if any(n in text for n in NETWORK):
            assert "refuse(" in text, f"{rel} fetches and names a FRED URL but has no guard"
    small = (ROOT / "scripts/backfill/small.py").read_text(encoding="utf-8")
    assert 'SKIP_HOSTS = ("stlouisfed.org",)' in small
    assert "fredgraph" not in small and "alfredgraph" not in small
