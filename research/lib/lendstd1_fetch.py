"""lending-standards-1: fetch the three loan-officer surveys and their release-date pages.

Sources (terms read 2026-12-08, quoted in `research/lending-standards-1.md`):
- Federal Reserve Board, Senior Loan Officer Opinion Survey on Bank Lending Practices (SLOOS):
  the release's data package and the dated release pages (public domain; cite the Board).
- Bank of Japan, Senior Loan Officer Opinion Survey on Bank Lending Practices at Large Japanese
  Banks: the BOJ Time-Series Data Search API (DB LA05) and the release list page.
- Bank of Canada, Senior Loan Officer Survey: the Valet API only (the site's pages answer
  scripts with 403; they are not fetched).

Write-once cache under `<cache_root>/lending-standards-1/2026-12-08/` with `manifest.jsonl`
(path, url, bytes, sha256, UTC time). Files already in the manifest are skipped. Generic
User-Agent, no contact address, at least 3 s between requests to one host. Never run by tests.

    uv run python -I research/lib/lendstd1_fetch.py manifest-existing|fed|fed-pages|boj|boc
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
import sys
import time
import tomllib
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

USER_AGENT = "grimstrade-research/0.1 (non-commercial research script)"
DELAY = 3.0
SNAP = "2026-12-08"
FED = "https://www.federalreserve.gov"
BOJ_API = "https://www.stat-search.boj.or.jp/api/v1/"
BOC_VALET = "https://www.bankofcanada.ca/valet/"
BOJ_CODES = ("DLLSLPPB", "DLLSLPPM", "DLLSLPPS", "DLLSLPPH")
PAGE_RE = (
    r"^/(data/sloos/sloos-\d{6}\.htm|data/sloos/\d{6}/default\.htm"
    r"|boarddocs/SnLoanSurvey/\d{6}/default\.htm)$"
)
BOC_SERIES = ("SLOS_BUS_LEND", "SLOS_BUS_LEND_NP", "SLOS_BUS_LEND_PC")

# Fetched by hand with curl before this script existed (same User-Agent family).
EXISTING = {
    "robots/www.federalreserve.gov.robots.txt": FED + "/robots.txt",
    "robots/www.bankofcanada.ca.robots.txt": "https://www.bankofcanada.ca/robots.txt",
    "robots/www.boj.or.jp.robots.txt": "https://www.boj.or.jp/robots.txt",
    "robots/www.stat-search.boj.or.jp.robots.txt": "https://www.stat-search.boj.or.jp/robots.txt",
    "robots/boc-valet-probe.html": BOC_VALET + "lists/groups/json",
    "robots/boc-slos-probe.html": "https://www.bankofcanada.ca/publications/slos/",
    "boc/valet-group-SLOS.json": BOC_VALET + "groups/SLOS/json",
    "boj/index.htm": "https://www.boj.or.jp/en/statistics/dl/loan/loos/index.htm",
    "boj/release_index.htm": "https://www.boj.or.jp/en/statistics/dl/loan/loos/release/index.htm",
    "boj/getMetadata_LA05_en.json": BOJ_API + "getMetadata?format=json&lang=en&db=LA05",
    "boj/notice_2001_ntloos02.htm": "https://www.boj.or.jp/en/statistics/outline/notice_2001/ntloos02.htm",
    "boj/notice_2000_ntloos01.htm": "https://www.boj.or.jp/en/statistics/outline/notice_2000/ntloos01.htm",
    "boj/notice_2004_ntloos04.htm": "https://www.boj.or.jp/en/statistics/outline/notice_2004/ntloos04.htm",
    "fed/sloos.htm": FED + "/data/sloos.htm",
}


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    try:
        return Path(cfg["cache"]["root"]).expanduser()
    except KeyError as e:
        msg = "local.toml has no [cache] root (copy it from another lane's local.toml)"
        raise SystemExit(msg) from e


def base_dir() -> Path:
    return cache_root() / "lending-standards-1" / SNAP


def _manifest() -> Path:
    return base_dir() / "manifest.jsonl"


def _done() -> set[str]:
    p = _manifest()
    if not p.exists():
        return set()
    return {json.loads(line)["path"] for line in p.read_text().splitlines() if line.strip()}


def _record(rel: str, url: str, body: bytes, status: int | None = None) -> None:
    row = {
        "path": rel,
        "url": url,
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if status is not None:
        row["status"] = status
    with _manifest().open("a") as fh:
        fh.write(json.dumps(row) + "\n")


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            body = gzip.decompress(body)
    return body


def _fetch_to(rel: str, url: str) -> bytes:
    p = base_dir() / rel
    if rel in _done() and p.exists():
        return p.read_bytes()
    p.parent.mkdir(parents=True, exist_ok=True)
    body = _get(url)
    p.write_bytes(body)
    _record(rel, url, body)
    time.sleep(DELAY)
    return body


def manifest_existing() -> None:
    done = _done()
    for rel, url in EXISTING.items():
        p = base_dir() / rel
        if rel not in done and p.exists():
            _record(rel, url, p.read_bytes())
    print(f"manifest: {len(_done())} lines")


def fed() -> None:
    _fetch_to("fed/FRB_SLOOS_xml.zip", FED + "/releases/sloos/data/FRB_SLOOS_xml.zip")
    _fetch_to("fed/about.htm", FED + "/data/sloos/about.htm")


def fed_page_links() -> list[str]:
    s = (base_dir() / "fed/sloos.htm").read_text(encoding="utf-8", errors="replace")
    out = []
    for h in re.findall(r'href="([^"]+)"', s):
        if re.match(PAGE_RE, h) and h not in out:
            out.append(h)
    return out


def fed_pages() -> None:
    links = fed_page_links()
    for h in links:
        rel = "fed/pages/" + h.strip("/").replace("/", "_")
        _fetch_to(rel, FED + h)
    print(f"{len(links)} release pages")


def boj() -> None:
    q = {"format": "json", "lang": "en", "db": "LA05", "code": ",".join(BOJ_CODES)}
    url = BOJ_API + "getDataCode?" + urllib.parse.urlencode(q, safe=",")
    _fetch_to("boj/getDataCode_LA05.json", url)


def boc() -> None:
    for s in BOC_SERIES:
        _fetch_to(f"boc/valet-{s}.json", BOC_VALET + f"observations/{s}/json")


if __name__ == "__main__":  # pragma: no cover
    steps = {
        "manifest-existing": manifest_existing,
        "fed": fed,
        "fed-pages": fed_pages,
        "boj": boj,
        "boc": boc,
    }
    for a in sys.argv[1:]:
        steps[a]()
