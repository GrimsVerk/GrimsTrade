"""Downloads the Swedish regulator's quarterly fund files. The newest year goes, unopened, to the
sealed folder.

Usage: python -m fundtwins.sweden_fetch --data DIR --sealed DIR

Terms (fi.se, page "Öppen data", read 2026-12-23): the data is free of charge and may be processed
and reused without permission or contract; name the source, FI, and the date. The site has no
robots.txt (404).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote

from fundtwins.fetch import Client

BASE = "https://www.fi.se"
PAGE = f"{BASE}/sv/vara-register/fondinnehav/fondinnehav-per-kvartal/"
LAST_OPEN = "2025Q3"  # verdicts use quarters up to this one
FIRST = "2022Q3"


def files(page: str) -> dict[str, str]:
    """quarter: address of its zip file."""
    found = re.findall(
        r'href="(/FondInnehavLista/download\?filnamn=Fondinnehav_([^_"]+)[^"]*)"', page
    )
    return {q: BASE + quote(link, safe="/?=&_.-") for link, q in found}


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--sealed", type=Path, required=True)
    a = ap.parse_args(argv)
    client = Client()
    a.data.mkdir(parents=True, exist_ok=True)
    a.sealed.mkdir(parents=True, exist_ok=True)
    page = client.get(PAGE).decode("utf-8", "replace")
    for q, url in sorted(files(page).items()):
        if q < FIRST:
            continue
        to = (a.data if q <= LAST_OPEN else a.sealed) / f"{q}.zip"
        try:
            if not to.exists():
                # the site answers 404 to urllib's own "Accept-Encoding: identity"
                body = client.get(url, {"Accept-Encoding": "*"})
                if body[:2] != b"PK":
                    raise ValueError(f"{q}: not a zip file")
                to.write_bytes(body)
        except HTTPError as e:
            if e.code != 404:
                raise
            print(q, "listed on the page but not there", flush=True)
            continue
        print(q, "open" if q <= LAST_OPEN else "sealed, not opened", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
