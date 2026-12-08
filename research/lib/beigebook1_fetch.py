"""Lane beige-book-tone-1: polite fetch of the Beige Book calendar pages and national summaries.

Hosts (checked 2026-12-08, copies in `<cache>/beige-book-tone-1/hostcheck/2026-12-08/`):

- www.federalreserve.gov: robots.txt answers 404 (an HTML error page, so no rule); the Board's
  website policies: "information on Board's website is in the public domain and may be copied and
  distributed without permission. Please cite to the Board"; no clause on automated access.
- www.minneapolisfed.org: robots.txt (real file, 294 bytes, updated 8/3/2022) has only
  `User-agent: *` with Disallow lines for /api/, link.aspx, media .ashx, repository, Search?,
  `?page=` and a speaker form; `/beige-book-reports/...` is allowed. Disclaimer: "The information
  provided on this site may be used for research and informational purposes only"; no clause on
  automated access. Our use: non-commercial research, texts kept in the cache, never committed.

One request every DELAY seconds (or slower), generic User-Agent, into
`<cache>/BB1_PIN/<host>/` with a manifest (file, url, final url, status, bytes, sha256, utc).
Nothing is ever deleted; a page already in the manifest is not fetched again.

    uv run python -I research/lib/beigebook1_fetch.py calendar   # Board calendar pages
    uv run python -I research/lib/beigebook1_fetch.py texts      # national summaries
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import macro  # noqa: E402

BB1_PIN = "beige-book-tone-1/2026-12-08"
BOARD = "https://www.federalreserve.gov"
MPLS = "https://www.minneapolisfed.org"
USER_AGENT = "grimstrade-research/0.1"
DELAY = 3.0  # seconds between requests (at least)


def folder(host: str, root: Path | None = None) -> Path:
    return (root or macro.cache_root()) / BB1_PIN / host


def manifest(host: str, root: Path | None = None) -> dict[str, dict[str, object]]:
    path = folder(host, root) / "manifest.jsonl"
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        out[r["url"]] = r
    return out


def fetch(host: str, items: Sequence[tuple[str, str]], root: Path | None = None) -> None:
    """items: (url, local file name). Fetches the ones not yet in the manifest (404s included)."""
    fo = folder(host, root)
    fo.mkdir(parents=True, exist_ok=True)
    man = manifest(host, root)
    todo = [(u, n) for u, n in items if u not in man]
    print(f"{host}: {len(todo)} pages to fetch", flush=True)
    with (fo / "manifest.jsonl").open("a") as mf:
        for i, (url, name) in enumerate(todo):
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            status, body, final = 0, b"", url
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    body = resp.read()
                    final = resp.geturl()
                    status = resp.status
            except urllib.error.HTTPError as e:
                status = e.code
            except Exception as e:  # noqa: BLE001
                print(f"  fail {url}: {e}", flush=True)
                time.sleep(DELAY)
                continue
            if status == 200:
                (fo / name).write_bytes(body)
            rec = {
                "file": name if status == 200 else "-",
                "url": url,
                "final_url": final,
                "status": status,
                "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest() if status == 200 else "-",
                "utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            mf.write(json.dumps(rec) + "\n")
            mf.flush()
            if i % 20 == 0 or status != 200:
                print(f"  {i + 1}/{len(todo)} {status} {url} {len(body)} bytes", flush=True)
            time.sleep(DELAY)


def calendar_items() -> list[tuple[str, str]]:
    items = [
        (f"{BOARD}/monetarypolicy/fomchistorical{y}.htm", f"fomchistorical{y}.htm")
        for y in range(1983, 1993)
    ]
    items += [
        (f"{BOARD}/monetarypolicy/beigebook{y}.htm", f"beigebook{y}.htm") for y in range(1996, 2026)
    ]
    return items


def text_items(months: Sequence[str]) -> list[tuple[str, str]]:
    """months: 'YYYY-MM' of each Book; the Minneapolis Fed's national-summary page."""
    return [(f"{MPLS}/beige-book-reports/{m[:4]}/{m}-su", f"su-{m}.html") for m in months]


def _main(argv: Sequence[str]) -> None:
    if argv[:1] == ["calendar"]:
        fetch("board", calendar_items())
    elif argv[:1] == ["texts"]:
        import beigebook1_cal as cal

        fetch("mpls", text_items([b.month for b in cal.books()]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    _main(sys.argv[1:])
