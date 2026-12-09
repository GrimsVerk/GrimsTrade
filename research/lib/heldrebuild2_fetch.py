"""Lane held-rows-rebuild-2: robots, terms and small named samples for two held rows' open routes.

Stages (each run only when named; nothing runs by default):

- `robots`: robots.txt of www.dallasfed.org and www.federalreserve.gov, with the HTTP status
  and content type of each answer (the Board's earlier saved copy was a "Page not Found" page),
  and each host's terms page. Read before any data request.
- `dallas`: the named Dallas Fed real-time OECD unemployment files (`<country>unemp.xls`) in
  `DALLAS_FILES` only, to check which vintages they cover (W73 / R73's open route).
- `g19`: the Board's G.19 index page and the small named sample of release pages in
  `G19_SAMPLE` only, to confirm the archive's format (W51's open route). The full archive is
  NOT fetched here.

Files land under `<cache>/held-rows-rebuild-2/<SNAP>/` with one manifest line each (sha256);
never committed. A file already there is skipped. Generic User-Agent, no contact address,
at least `GAP_S` seconds between requests.

    uv run python -I research/lib/p8audit.py research/lib/heldrebuild2_fetch.py robots
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-09"
BASE = f"held-rows-rebuild-2/{SNAP}"
AGENT = "research-script"
GAP_S = 5.0

DALLAS = "https://www.dallasfed.org"
BOARD = "https://www.federalreserve.gov"

ROBOTS: tuple[tuple[str, str], ...] = (
    (f"{DALLAS}/robots.txt", "robots/www.dallasfed.org.txt"),
    (f"{BOARD}/robots.txt", "robots/www.federalreserve.gov.txt"),
    (f"{DALLAS}/fed/disclaimer", "terms/dallasfed-disclaimer.html"),
    (f"{BOARD}/disclaimer.htm", "terms/federalreserve-disclaimer.htm"),
)

DALLAS_PATH = f"{DALLAS}/~/media/documents/research/international/oecd/"
# Coverage check: one large economy first; more only if it reaches past 1998.
DALLAS_FILES: tuple[str, ...] = ("usunemp.xls",)

G19_INDEX = f"{BOARD}/releases/g19/"
# Named pages only: the archive's date list (the index page builds its links from it), then
# two release pages chosen from that list (one old, one recent).
G19_SAMPLE: tuple[str, ...] = (
    "releases/g19/releaseDates.json",
    "releases/g19/19961206/",
    "releases/g19/20251007/",
    "releases/g19/revisions/",
)


def get(url: str) -> tuple[str, str, bytes]:  # pragma: no cover - network
    """(HTTP status, content type, body) for one GET; redirects followed. Refuses P8 URLs."""
    from p8exit import refuse

    refuse(url)
    r = subprocess.run(
        [
            "curl",
            "-sS",
            "-L",
            "-m",
            "120",
            "-A",
            AGENT,
            "-w",
            "\n%{http_code} %{content_type}",
            url,
        ],
        capture_output=True,
    )
    body, _, tail = r.stdout.rpartition(b"\n")
    status, _, ctype = tail.decode("ascii", "replace").partition(" ")
    return status, ctype, body


class Polite:
    def __init__(self) -> None:
        self.root = cache_root()
        self.last = 0.0

    def fetch(self, url: str, rel: str, keep_status: bool = False) -> None:  # pragma: no cover
        path = f"{BASE}/{rel}"
        if (self.root / path).exists():
            print(f"have {path}")
            return
        wait = self.last + GAP_S - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        status, ctype, body = get(url)
        self.last = time.monotonic()
        print(f"{status} {ctype} {len(body)} bytes {url}", flush=True)
        if status != "200" and not keep_status:
            return
        write_once(self.root, path, body, url)
        if keep_status:
            write_once(
                self.root, path + ".status", f"{status} {ctype}\n".encode(), url + " (status)"
            )


def main(argv: list[str]) -> None:  # pragma: no cover - network
    p = Polite()
    if "robots" in argv:
        for url, rel in ROBOTS:
            p.fetch(url, rel, keep_status=True)
    if "dallas" in argv:
        for name in DALLAS_FILES:
            p.fetch(DALLAS_PATH + name, f"dallasfed-oecd/{name}")
    if "g19" in argv:
        p.fetch(G19_INDEX, "g19/index.html", keep_status=True)
        for rel in G19_SAMPLE:
            p.fetch(f"{BOARD}/{rel}", f"g19/{rel.replace('/', '_')}", keep_status=True)


if __name__ == "__main__":
    main(sys.argv[1:])
