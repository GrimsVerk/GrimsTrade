"""Lane cfo-survey-1: cache the Duke CFO survey's own quarterly release archive (2004-2020).

Purpose: establish, from the survey's primary documents, when each pre-2020 quarter's answers
were collected and when they were made public (the Richmond Fed workbook gives open and close
dates only from 2020). Files land outside the repo (default
`~/data/grimstrade/cfo-survey-1/<date>/`) and are never committed. Each fetched file gets one
line in `manifest.jsonl` (url, path, bytes, sha256, UTC time). Existing files are skipped, so a
rerun only fills gaps. At least 2.5 s between requests; generic User-Agent, no contact address.

Host: cfosurvey.fuqua.duke.edu. robots.txt answered 404 (no file) on 2026-12-08; no terms or
use notice was found on the host (record `research/cfo-survey-1.md`).

    python3 -I research/lib/cfosurvey1_fetch.py [OUT_DIR] [--questionnaires]

Fetched: the release index pages linked from the archive menu, and from each release page the
press release (PDF/DOC/HTM) and the "Actual Questions" page or file. Cross-tab tables are not
fetched.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AGENT = "grimstrade-research/0.1"
DELAY_S = 2.5
SNAP = "2026-12-08"
HOST = "https://cfosurvey.fuqua.duke.edu"
SEED = HOST + "/release/march-2005/"
DEFAULT_OUT = Path.home() / "data" / "grimstrade" / "cfo-survey-1" / SNAP

_last = [0.0]


def get(url: str) -> bytes | None:
    wait = DELAY_S - (time.monotonic() - _last[0])
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.monotonic()
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except (urllib.error.URLError, TimeoutError) as e:
        print("FAIL", url, e, file=sys.stderr)
        return None


def local_path(out: Path, url: str) -> Path:
    p = urllib.parse.urlparse(url).path.lstrip("/")
    if p.endswith("/") or not p:
        p += "index.html"
    return out / "files" / p


def save(out: Path, url: str) -> bytes | None:
    path = local_path(out, url)
    if path.exists():
        return path.read_bytes()
    data = get(url)
    if data is None:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    line = {
        "url": url,
        "path": str(path.relative_to(out)),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "fetched_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    with (out / "manifest.jsonl").open("a") as f:
        f.write(json.dumps(line) + "\n")
    return data


def links(html: bytes, base: str) -> list[str]:
    text = html.decode("utf-8", "replace")
    return [urllib.parse.urljoin(base, h) for h in re.findall(r'href="([^"#]+)"', text)]


def release_pages(html: bytes, base: str) -> list[str]:
    out = []
    for u in links(html, base):
        m = re.match(re.escape(HOST) + r"/release/([a-z]+-\d{4})/(index\.html)?$", u)
        if m:
            out.append(f"{HOST}/release/{m.group(1)}/")
    return sorted(set(out))


def wanted_docs(html: bytes, base: str) -> list[str]:
    """Press release and questionnaire links on a release page (not cross-tabs or tables)."""
    out = []
    for u in links(html, base):
        if not u.startswith(HOST):
            continue
        low = u.lower()
        if "release/" in low or "wp-content/themes" in low or "/feed" in low:
            continue
        doc = re.search(r"/(duke|global|actual|questions?|q_)[^/]*\.(htm|html|pdf|doc|docx)$", low)
        if "press" in low or "release" in low or doc:
            out.append(u)
    return sorted(set(out))


def questionnaire_pages(out: Path, page_html: bytes, page: str) -> None:
    """2014-2020 waves: the US questionnaire is a chain of pages under `<wave>/survey/`; fetch
    them in order (at most 6) until one quotes the dated 10-year Treasury yield."""
    maps = [u for u in links(page_html, page) if re.search(r"/survey/(map|index)\.htm$", u)]
    if not maps:
        return
    first = save(out, maps[0])
    if first is None:
        return
    us = [u for u in links(first, maps[0]) if re.search(r"/Q\d_\d\d_1\.htm$", u)]
    if not us:
        return
    url = us[0]
    for _ in range(6):
        html = save(out, url)
        if html is None or re.search(rb"annual\s+yield", html):
            return
        nxt = [u for u in links(html, url) if re.search(r"_\d+\.htm$", u) and u != url]
        if not nxt:
            return
        url = nxt[0]


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    out = Path(args[0]).expanduser() if args else DEFAULT_OUT
    out.mkdir(parents=True, exist_ok=True)
    seed = save(out, SEED)
    if seed is None:
        return 1
    pages = release_pages(seed, SEED)
    print(len(pages), "release pages")
    for page in pages:
        html = save(out, page)
        if html is None:
            continue
        for doc in wanted_docs(html, page):
            save(out, doc)
        if "--questionnaires" in argv:
            questionnaire_pages(out, html, page)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
