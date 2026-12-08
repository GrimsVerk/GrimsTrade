"""Lane strike-idleness-1: fetch the BLS work-stoppages flat files (gate W108's dose) into the cache.

BLS asks automated clients for contact information (www.bls.gov/bls/pss.htm, read 2026-12-08:
"BLS also reserves the right to block robots that do not contain information that can be used to
contact the owner"; "robots that attempt to access or download survey information multiple times
per second" are blocked). The contact is the PROJECT address in `<private_dir>/contact.toml`, key
`contact_email` (`private_dir` from the gitignored `local.toml`; owner ruling 2026-12-07,
`docs/DECISIONS.md`). It is read only inside `contact_email()` and used only as a request header:
never printed, logged, stored in the cache manifest, or written to any file. A missing file or
key stops the script with a message that names the path and key, never a value.

robots.txt read 2026-12-08: `www.bls.gov/robots.txt` disallows only `/scripts`, `/crs`,
`/_private`, `/iisadmin`, `/srchadm`, `/advisory/members/`, `/idcf` and print URLs for every
agent; `download.bls.gov/robots.txt` answers 404 (no rules). BLS material is public domain
(www.bls.gov/bls/linksite.htm: "everything that we publish ... is in the public domain"; "we do
ask that you cite the Bureau of Labor Statistics as the source"). No API, no key: a few bulk flat
files from `download.bls.gov/pub/time.series/ws/`, one request every 3 s.

    uv run python -I research/lib/strike1_fetch.py            # the ws directory listing (names, sizes)
    uv run python -I research/lib/strike1_fetch.py get        # the flat files -> <cache>/strike-idleness-1/
"""

from __future__ import annotations

import re
import sys
import time
import tomllib
import urllib.error
import urllib.request
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))

LOCAL = REPO / "local.toml"
SNAP = "2026-12-08"
DIR = f"strike-idleness-1/bls-ws/{SNAP}"
BASE = "https://download.bls.gov/pub/time.series/ws/"
FILES = ("ws.txt", "ws.series", "ws.data.1.AllData", "ws.footnote", "ws.measure", "ws.period")
PAUSE = 3.0
MAX_BYTES = 50 * 10**6  # the ws files are a few MB; refuse anything far larger


class ContactError(SystemExit):
    """The project contact could not be read (message names the path and key, never a value)."""


def contact_email(local: Path = LOCAL) -> str:
    """The project contact from `<private_dir>/contact.toml`, key `contact_email`.

    Never print or log the return value."""
    if not local.exists():
        raise ContactError(f"{local} missing: copy local.toml.example and set private_dir")
    with local.open("rb") as f:
        pdir = tomllib.load(f).get("private_dir")
    if not pdir:
        raise ContactError(f"{local}: key private_dir missing")
    path = Path(str(pdir)).expanduser()
    if not path.is_absolute():
        path = (local.parent / path).resolve()
    path = path / "contact.toml"
    if not path.exists():
        raise ContactError(f"{path} missing: needs key contact_email (the project contact)")
    with path.open("rb") as f:
        value = tomllib.load(f).get("contact_email")
    if not isinstance(value, str) or "@" not in value or not value.strip():
        raise ContactError(f"{path}: key contact_email missing or not an e-mail address")
    return value.strip()


def agent(contact: str) -> str:
    return f"GrimsTrade-research/1.0 (public-data research; contact {contact})"


def scrub(text: str, secret: str) -> str:
    return text.replace(secret, "<contact>") if secret else text


Opener = Callable[[urllib.request.Request, float], bytes]


def _open(req: urllib.request.Request, timeout: float) -> bytes:  # pragma: no cover - network
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return bytes(r.read(MAX_BYTES + 1))


def get(url: str, contact: str, opener: Opener = _open) -> bytes:
    """GET with the contact User-Agent. Errors are re-raised without the header or its value."""
    req = urllib.request.Request(url, headers={"User-Agent": agent(contact)})
    try:
        data = opener(req, 120.0)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{url}: HTTP {e.code}") from None
    except Exception as e:  # noqa: BLE001 - re-raised without the request headers
        raise RuntimeError(f"{url}: {type(e).__name__}: {scrub(str(e), contact)}") from None
    if len(data) > MAX_BYTES:
        raise RuntimeError(f"{url}: larger than {MAX_BYTES} bytes, not kept")
    return data


_LINK = re.compile(r'HREF="(/pub/time\.series/ws/[^"]+)"', re.IGNORECASE)


def listing(html: str) -> list[str]:
    """File names in a download.bls.gov directory page."""
    return [h.rsplit("/", 1)[-1] for h in _LINK.findall(html) if not h.endswith("/")]


def fetch_all(root: Path, contact: str, opener: Opener = _open, pause: float = PAUSE) -> list[str]:
    """Fetch FILES once into `root/DIR` (skips files already there); returns lines to print."""
    from grimstrade.cache import write_once

    out = []
    for name in FILES:
        rel = f"{DIR}/{name}"
        if (root / rel).exists():
            out.append(f"{rel} cached")
            continue
        data = get(BASE + name, contact, opener)
        write_once(root, rel, data, BASE + name)
        out.append(f"{rel} {len(data)} bytes")
        time.sleep(pause)
    return out


def main(argv: list[str]) -> None:  # pragma: no cover - network
    from grimstrade.cache import cache_root

    contact = contact_email()
    if argv[:1] == ["get"]:
        for line in fetch_all(cache_root(), contact):
            print(scrub(line, contact), flush=True)
        return
    html = get(BASE, contact).decode("utf-8", "replace")
    for name in listing(html):
        print(name)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
