"""Fetch the open files found by data survey data-wide-4 into the git-ignored cache.

`research/data-wide-4.md` lists every source with its robots.txt and terms reading. Only sources
whose robots.txt allows the path, whose terms allow our non-commercial research use and a local
copy, and that need no account are listed here. Files land in
`<cache_root>/data-wide-4/2026-12-08/files/<source>/` with one `manifest.jsonl` line per file
(url, bytes, sha256, UTC time) in `<cache_root>/data-wide-4/2026-12-08/`. Files already in the
manifest are skipped, so a rerun only fills gaps. Generic User-Agent, no contact address, at least
`DELAY` seconds between requests. Nothing here reads the data. Raw files are never committed.
Run: `python -I research/lib/datawide4_fetch.py [source ...]`.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import tomllib
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USER_AGENT = "grimstrade-research/0.1"
DELAY = 3.0
SNAP = "2026-12-08"

# source -> [(file name in the cache, url)]
SOURCES: dict[str, list[tuple[str, str]]] = {
    # BIS US-dollar exchange rates, all frequencies (monthly from about 1957, ~190 economies).
    "bis-xru": [("WS_XRU_csv_flat.zip", "https://data.bis.org/static/bulk/WS_XRU_csv_flat.zip")],
    # Kobe University CCSS, Modern Japan Macroeconomic Database (interwar Japan, monthly).
    "kobe-mjmed": [
        (f, "https://ccss.kobe-u.ac.jp/research/database/file/" + f)
        for f in (
            "A2-Caption_details.pdf",
            "A2-01_Macroeconomic_indicators.xlsx",
            "A2-02_GB_yields.xls",
        )
    ],
}


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def fetch(names: list[str]) -> None:
    base = cache_root() / "data-wide-4" / SNAP
    manifest = base / "manifest.jsonl"
    done = set()
    if manifest.exists():
        done = {json.loads(line)["url"] for line in manifest.read_text().splitlines() if line}
    for name in names:
        for fname, url in SOURCES[name]:
            if url in done:
                continue
            out = base / "files" / name / fname
            out.parent.mkdir(parents=True, exist_ok=True)
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read()
            tmp = out.with_suffix(out.suffix + ".part")
            tmp.write_bytes(body)
            tmp.rename(out)
            row = {
                "path": str(out.relative_to(base)),
                "url": url,
                "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
            }
            with manifest.open("a") as f:
                f.write(json.dumps(row) + "\n")
            print(row["path"], row["bytes"])
            time.sleep(DELAY)


if __name__ == "__main__":
    fetch(sys.argv[1:] or list(SOURCES))
