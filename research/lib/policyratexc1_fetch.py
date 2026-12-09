"""Fetch the full BIS central-bank policy-rate set (lane policy-rate-xc-1) into the cache.

Host: data.bis.org. robots.txt (read and saved 2026-12-09 under
`<cache_root>/policy-rate-xc-1/2026-12-09/robots/`): `User-agent: *` `Allow: /`; only query
parameter paths are disallowed, no AI agent is named; `/static/bulk/` is allowed. Terms (saved
under `pages/`): "The use of the statistics is unrestricted, provided that ... the BIS must be
cited ... as the source" (data.bis.org/help/legal). Cite BIS. Raw files are never committed.

One request, generic User-Agent, no contact address; files already in the manifest are skipped
(a rerun fetches nothing). The robots and terms copies fetched by hand the same day are added to
the manifest too (sha256 of the saved bytes). Nothing here reads the data.
Run: `python -I research/lib/policyratexc1_fetch.py`.
"""

from __future__ import annotations

import hashlib
import json
import time
import tomllib
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USER_AGENT = "grimstrade-research/0.1"
DELAY = 3.0
SNAP = "2026-12-09"
FILES = [("files/WS_CBPOL_csv_flat.zip", "https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip")]
SAVED = [
    ("robots/data.bis.org.txt", "https://data.bis.org/robots.txt"),
    ("robots/www.bis.org.txt", "https://www.bis.org/robots.txt"),
    ("pages/data-bis-help-legal.html", "https://data.bis.org/help/legal"),
    ("pages/bis-terms-conditions.html", "https://www.bis.org/about/terms-conditions"),
]


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def base() -> Path:
    return cache_root() / "policy-rate-xc-1" / SNAP


def _append(manifest: Path, row: dict) -> None:
    with manifest.open("a") as f:
        f.write(json.dumps(row) + "\n")


def main() -> None:
    b = base()
    manifest = b / "manifest.jsonl"
    done = set()
    if manifest.exists():
        done = {json.loads(x)["path"] for x in manifest.read_text().splitlines() if x}
    for rel, url in SAVED:
        p = b / rel
        if rel in done or not p.exists():
            continue
        body = p.read_bytes()
        _append(
            manifest,
            {
                "path": rel,
                "url": url,
                "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                "fetched_at": SNAP + " (by hand, curl, same UA)",
            },
        )
    for rel, url in FILES:
        if rel in done:
            continue
        out = b / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
        tmp = out.with_suffix(out.suffix + ".part")
        tmp.write_bytes(body)
        tmp.rename(out)
        _append(
            manifest,
            {
                "path": rel,
                "url": url,
                "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
            },
        )
        print(rel, len(body))
        time.sleep(DELAY)


if __name__ == "__main__":
    main()
