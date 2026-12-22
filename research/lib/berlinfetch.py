"""Fetch single Reichsanzeiger scans politely: robots.txt first, slowly, and never over the cap.

    python research/lib/berlinfetch.py STORE URL [URL ...]

STORE is a folder outside git. `STORE/fetched.jsonl` counts every scan ever taken, so the cap
(40, set by the owner's brief) holds across runs; text and index files are counted apart. A
host's robots.txt is read before anything else and a refusal there ends the run. Reading
pages in bulk needs the owner's separate yes and is not something this file can do.

Found 2026-12-22: digi.bib.uni-mannheim.de publishes its page images only under paths its
robots.txt closes to every program (/reichsanzeiger.fcgi, /viewer*, /periodika/fileadmin/),
although the images carry the Public Domain Mark. So this file refuses them there: scans have
to come from the owner's own browser or with the library's permission.
"""

from __future__ import annotations

import argparse
import json
import re
import time
import urllib.error
import urllib.request
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import unquote, urlsplit

AGENT = "price-list-study/1.0"  # says what it is, names nobody
CAP = 40
PAUSE = 5.0
IMAGE = (".jpg", ".jpeg", ".png", ".jp2", ".tif", ".tiff", ".webp")


def is_scan(url: str) -> bool:
    """A picture of a page, however it is cut or scaled (IIIF paths end in default.jpg)."""
    return urlsplit(url).path.lower().endswith(IMAGE)


def scan_id(url: str) -> str:
    """Which page a picture shows: two sizes of one page are one page."""
    path = urlsplit(url).path
    if "/full/" in path:
        path = path.split("/full/")[0]
    return path.rsplit(".", 1)[0]


def taken(store: Path) -> list[dict[str, str]]:
    log = store / "fetched.jsonl"
    return [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []


def rules(robots: str, agent: str = AGENT) -> list[tuple[bool, str]]:
    """(allow, path pattern) rules for us, as RFC 9309 reads them. The standard library's parser
    ends a group at a blank line; the scan library's file has blank lines inside its group, and
    would be read there as "everything is allowed"."""
    groups: list[tuple[list[str], list[tuple[bool, str]]]] = []
    naming = False
    for raw in robots.splitlines():
        key, colon, value = raw.split("#", 1)[0].partition(":")
        key, value = key.strip().lower(), value.strip()
        if not colon:
            continue
        if key == "user-agent":
            if not naming:
                groups.append(([], []))
            groups[-1][0].append(value.lower())
            naming = True
        elif key in ("allow", "disallow"):
            naming = False
            if groups and value:
                groups[-1][1].append((key == "allow", value))
    me = agent.split("/")[0].lower()
    mine = [r for names, rs in groups if me in names for r in rs]
    return mine or [r for names, rs in groups if "*" in names for r in rs]


def allowed(robots: str, url: str) -> bool:
    """Longest matching rule wins; a tie goes to "allow"."""
    parts = urlsplit(url)
    path = unquote(parts.path or "/") + (f"?{parts.query}" if parts.query else "")
    best = (0, True)
    for ok, pattern in rules(robots):
        body = unquote(pattern).removesuffix("$")
        rx = ".*".join(re.escape(x) for x in body.split("*"))
        if re.match(rx + ("$" if pattern.endswith("$") else ""), path):
            best = max(best, (len(pattern), ok))
    return best[1]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """A redirect target has to pass the robots check too, so it is reported, not followed."""

    def redirect_request(self, *a: object, **k: object) -> None:
        return None


def get(url: str, limit: int = 60_000_000) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.build_opener(_NoRedirect).open(req, timeout=90) as r:
        body: bytes = r.read(limit + 1)
    if len(body) > limit:
        raise ValueError(f"too large: {url}")
    return body


def fetch(store: Path, urls: Sequence[str], pause: float = PAUSE) -> list[Path]:
    store.mkdir(parents=True, exist_ok=True)
    robots: dict[str, str] = {}
    out = []
    for url in urls:
        parts = urlsplit(url)
        path = store / (parts.netloc + parts.path).replace("/", "_")
        if path.exists():
            out.append(path)
            continue
        if parts.netloc not in robots:
            try:
                robots[parts.netloc] = get(f"{parts.scheme}://{parts.netloc}/robots.txt").decode()
            except urllib.error.HTTPError as e:
                if e.code != 404:  # only "there is none" means no rules
                    raise SystemExit(f"robots.txt not readable ({e.code}): stop") from e
                robots[parts.netloc] = ""
            time.sleep(pause)
        if not allowed(robots[parts.netloc], url):
            raise SystemExit(f"robots.txt forbids {url}: stop")
        have = {scan_id(x["url"]) for x in taken(store) if x["kind"] == "scan"}
        kind = "scan" if is_scan(url) else "text"
        if kind == "scan" and scan_id(url) not in have and len(have) >= CAP:
            raise SystemExit(f"{CAP} page scans taken: the cap is reached")
        body = get(url)
        path.write_bytes(body)
        row = {"url": url, "kind": kind, "bytes": str(len(body)),
               "at": datetime.now(UTC).isoformat(timespec="seconds")}  # fmt: skip
        with (store / "fetched.jsonl").open("a") as fh:
            fh.write(json.dumps(row) + "\n")
        out.append(path)
        time.sleep(pause)
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("store", type=Path)
    ap.add_argument("urls", nargs="+")
    a = ap.parse_args(argv)
    for p in fetch(a.store, a.urls):
        print(p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
