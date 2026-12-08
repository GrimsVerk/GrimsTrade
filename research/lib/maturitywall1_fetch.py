"""Lane maturity-wall-1: fetch the Board's Z.1 release-dates page and the archived Z.1 data files.

- `release-dates.htm` (every Z.1 release since 1996-09 with its date in the link) and the robots
  answer (404, kept as fetched) -> `maturity-wall-1/z1-archive/2026-12-08/`.
- Every archived release's `z1_csv_files.zip` listed on that page (39 releases, 2016-09 ..
  2026-03, about 6-8 MB each) -> the same folder, `<yyyymmdd>/z1_csv_files.zip`.

www.federalreserve.gov: robots.txt answers 404 (re-read 2026-12-08); terms (the Board's site
policy, /disclaimer.htm): public domain, cite the Board. Raw files are never committed. Generic
User-Agent (no contact), requests at least 3 s apart, write-once with the cache's sha256 manifest.
The current Z.1 values come from the Board's DDP package cached by p8-resource-1
(`fed-ddp/z1-2026-12-08/Z1.zip`), not fetched here.

    uv run python -I research/lib/maturitywall1_fetch.py
"""

from __future__ import annotations

import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-08"
DIR = f"maturity-wall-1/z1-archive/{SNAP}"
BASE = "https://www.federalreserve.gov"
DATES = "/releases/z1/release-dates.htm"
AGENT = "research-script"
PAUSE = 3.0
_ZIP = re.compile(r'href="/releases/z1/(\d{8})/z1_csv_files\.zip"')


def zip_days(html: str) -> list[str]:
    """Release days (yyyymmdd) whose data zip the release-dates page links, sorted."""
    return sorted(set(_ZIP.findall(html)))


def _get(url: str, ok404: bool = False) -> bytes:  # pragma: no cover - network
    cmd = ["curl", "-sS", "-m", "300", "-A", AGENT, "-w", "\n%{http_code}", url]
    out = subprocess.run(cmd, check=True, capture_output=True).stdout
    body, _, code = out.rpartition(b"\n")
    if code != b"200" and not (ok404 and code == b"404"):
        raise SystemExit(f"{url}: HTTP {code.decode()}")
    return body


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    rel = f"{DIR}/robots-404.html"
    if not (root / rel).exists():
        write_once(root, rel, _get(BASE + "/robots.txt", ok404=True), BASE + "/robots.txt")
        time.sleep(PAUSE)
    rel = f"{DIR}/release-dates.htm"
    if not (root / rel).exists():
        write_once(root, rel, _get(BASE + DATES), BASE + DATES)
        time.sleep(PAUSE)
    days = zip_days((root / rel).read_text(encoding="utf-8", errors="replace"))
    total = 0
    for d in days:
        r = f"{DIR}/{d}/z1_csv_files.zip"
        if (root / r).exists():
            continue
        url = f"{BASE}/releases/z1/{d}/z1_csv_files.zip"
        body = _get(url)
        if body[:2] != b"PK":
            raise SystemExit(f"{d}: not a zip")
        write_once(root, r, body, url)
        total += len(body)
        print(d, len(body), flush=True)
        time.sleep(PAUSE)
    print(f"{len(days)} archived data zips listed; fetched now {total} bytes")


if __name__ == "__main__":
    main()
