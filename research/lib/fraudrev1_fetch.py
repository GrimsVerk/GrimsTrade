"""Lane fraud-revelation-1: fetch SEC pages (robots.txt, policy pages, the yearly lists of
Accounting and Auditing Enforcement Releases and litigation releases) into the cache for the
`fraud-revelation` gate (card research/cards/fraud-revelation-1.md).

- SEC's access policy (quoted on the card): at most 10 requests per second, a declared
  User-Agent with a contact. Here: one request every 3 seconds at most (a thirtieth of the
  limit), pages already cached are skipped, User-Agent "GrimsTrade research <contact>".
- The contact is the project address in `<private_dir>/contact.toml`, key `contact_email`
  (docs/DECISIONS.md 2026-12-07), read with insider-tell-1's reader: kept in memory for the
  request header only, never printed, logged or stored. The cache manifest gets path, URL, size
  and SHA-256 only.

    uv run python -I research/lib/fraudrev1_fetch.py policy   # robots.txt and policy pages
    uv run python -I research/lib/fraudrev1_fetch.py lists    # the yearly release lists
"""

from __future__ import annotations

import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from insidertell1_fetch import headers, read_contact  # noqa: E402

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-08"
DIR = f"sec/fraud-revelation-1/{SNAP}"
PAUSE = 3.0  # seconds between requests (SEC allows 10 per second)

POLICY = (
    ("robots.txt", "https://www.sec.gov/robots.txt"),
    ("privacy.html", "https://www.sec.gov/privacy"),
    ("developer-resources.html", "https://www.sec.gov/about/developer-resources"),
    (
        "accessing-edgar-data.html",
        "https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data",
    ),
)


def _get(url: str, hdr: dict[str, str]) -> tuple[int, bytes, str]:  # pragma: no cover - network
    req = urllib.request.Request(url, headers=hdr)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read(), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, b"", url


def fetch(
    root: Path,
    contact: str,
    items: Sequence[tuple[str, str]],
    get: Callable[[str, dict[str, str]], tuple[int, bytes, str]] = _get,
    sleep: Callable[[float], None] = time.sleep,
    say: Callable[[str], None] = print,
) -> dict[str, int]:
    """Fetch each (name, url) once into DIR (skip cached); returns name -> HTTP status.
    Prints name, status, size and the final URL only (never headers)."""
    hdr = headers(contact)
    out: dict[str, int] = {}
    for name, url in items:
        rel = f"{DIR}/{name}"
        if (root / rel).exists():
            out[name] = 200
            continue
        try:
            status, data, final = get(url, hdr)
        except Exception as e:  # never echo request headers
            raise SystemExit(f"{name}: download failed ({type(e).__name__})") from None
        out[name] = status
        if status == 200 and data:
            write_once(root, rel, data, final)
        say(f"{name} {status} {len(data)} {final}")
        sleep(PAUSE)
    return out


def lists(root: Path, contact: str) -> None:  # pragma: no cover - network
    """AAER list page 0, then pages 1 .. its pager's last; litigation archive years; then each
    2020-2025 litigation list year's page 0 and the rest of its pager."""
    import fraudrev1 as fr

    fetch(root, contact, (("aaer/page-000.html", fr.AAER_LIST.format(p=0)),))
    n = fr.last_page((root / DIR / "aaer/page-000.html").read_text(errors="replace"))
    fetch(root, contact, fr.list_pages(n))
    for y in fr.LIT_ARCH_YEARS:  # archive years that redirect to the paged new list
        html = (root / DIR / f"lit/archive-{y}.html").read_text(errors="replace")
        if fr._ROW.search(html):
            k = fr.last_page(html)
            fetch(root, contact, tuple(
                (f"lit/list-{y}-{p:03d}.html", fr.LIT_NEW.format(y=y, p=p))
                for p in range(1, k + 1)
            ))  # fmt: skip
    for y in fr.LIT_NEW_YEARS:
        first = f"lit/list-{y}-000.html"
        fetch(root, contact, ((first, fr.LIT_NEW.format(y=y, p=0)),))
        k = fr.last_page((root / DIR / first).read_text(errors="replace"))
        fetch(root, contact, tuple(
            (f"lit/list-{y}-{p:03d}.html", fr.LIT_NEW.format(y=y, p=p)) for p in range(1, k + 1)
        ))  # fmt: skip


def main(argv: Sequence[str]) -> None:  # pragma: no cover - network
    what = argv[1] if len(argv) > 1 else "policy"
    if what == "policy":
        items: Sequence[tuple[str, str]] = POLICY
    elif what == "lists":
        lists(cache_root(), read_contact())
        return
    elif what == "probe":  # one page, to see the list format (card: disclosed)
        items = tuple((n, u) for n, u in zip(argv[2::2], argv[3::2], strict=True))
    else:
        raise SystemExit("usage: fraudrev1_fetch.py policy|lists|probe NAME URL")
    fetch(cache_root(), read_contact(), items)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
