"""Lane bea-histdatacore-1: does BEA's release archive hold past vintages for W97, W102, W48?

Lead 4 brief (2026-12-15): read apps.bea.gov's robots.txt again and BEA's terms of use first,
then map the archive (`apps.bea.gov/histdatacore/`) with as few named requests as possible, and
fetch specific past-vintage files only if robots and terms both allow it and the files clearly
match the tables the held rows read. US government statistics; cite "U.S. Bureau of Economic
Analysis" and imply no endorsement.

Stages (each runs only when named; nothing runs by default):

- `robots`: the robots.txt of apps.bea.gov and of www.bea.gov (status and content type kept).
- `get URL [URL ...]`: the named pages or files only, one at a time, at least `GAP_S` seconds
  apart. A URL is fetched only if `allowed()` passes: https, host in `HOSTS`, and the saved
  robots copy of that host allows the path for every agent (`can_fetch`, this module's own RFC
  9309 longest-match reading; a host whose robots copy is not on disk is refused). A path with a
  `.` or `..` segment, an empty segment (`//`), an encoded dot or slash (`%2e`, `%2f`, `%5c`)
  or a backslash is refused, and curl sends the path as given (`--path-as-is`), so the path
  checked is the path requested.
  apps.bea.gov is further limited to `/histdatacore/` (this lane's brief); `/iTable/` belongs
  to bea-fetch-1. No redirect is ever followed: a 3xx answer is saved as it came, with its
  Location in the `.status` file.
- The gap holds across processes: the wall time of each request is written to
  `<cache>/bea-histdatacore-1/<SNAP>/LAST_REQUEST` before it is sent, and the next request,
  in this or a later process, waits until `GAP_S` seconds after it.

Every request passes `p8exit.refuse(url)` first. Files land under `<cache>/bea-histdatacore-1/
<SNAP>/` through `write_once` (one line each in the cache root's sha256 manifest) plus a
folder-local `SHA256SUMS`; never committed, never deleted. A file already on disk is not fetched
again (the resume rule). Generic User-Agent, no contact address.

    uv run python -I research/lib/p8audit.py research/lib/beahist1.py robots
    uv run python -I research/lib/p8audit.py research/lib/beahist1.py get https://apps.bea.gov/histdatacore/
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-15"
BASE = f"bea-histdatacore-1/{SNAP}"
AGENT = "research-script"
GAP_S = 5.0
HOSTS = ("apps.bea.gov", "www.bea.gov")
# Per host: path prefixes this lane may fetch (beyond robots.txt), inside what robots allows.
LANE_PREFIXES = {"apps.bea.gov": ("/histdatacore/",), "www.bea.gov": ("/",)}
MAX_BYTES = 200 * 10**6  # the brief's cap for the whole lane


def rel_of(url: str) -> str:
    """Cache path (below BASE) for a URL: host, then the path with unsafe characters replaced."""
    u = urlsplit(url)
    path = u.path or "/"
    if path.endswith("/"):
        path += "index.html"
    elif "." not in path.rsplit("/", 1)[-1]:
        path += ".html"  # a page name never doubles as a folder (first run's collision)
    if u.query:
        path += "__" + u.query
    # One flat file name per URL ("/" -> "~"), so a page never collides with a folder of the
    # same name. (The first run's four pages were saved nested and keep those names.)
    safe = re.sub(r"[^A-Za-z0-9._~-]", "_", path.lstrip("/").replace("/", "~"))
    return f"pages/{u.hostname}/{safe}"


def robots_rel(host: str) -> str:
    return f"robots/{host}.txt"


def _groups(text: str) -> dict[str, list[tuple[bool, str]]]:
    """robots.txt groups: lower-case agent -> [(allow, path pattern)], in file order."""
    groups: dict[str, list[tuple[bool, str]]] = {}
    agents: list[str] = []
    in_rules = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, _, val = line.partition(":")
        key, val = key.strip().lower(), val.strip()
        if key == "user-agent":
            if in_rules:
                agents, in_rules = [], False
            agents.append(val.lower())
            for a in agents:
                groups.setdefault(a, [])
        elif key in ("allow", "disallow"):
            in_rules = True
            if val or key == "allow":
                for a in agents:
                    groups[a].append((key == "allow", val))
    return groups


def _match(pattern: str, path: str) -> bool:
    rx = "^" + re.escape(pattern).replace(r"\*", ".*")
    if rx.endswith(r"\$"):
        rx = rx[:-2] + "$"
    return re.match(rx, path) is not None


def can_fetch(text: str, agent: str, path: str) -> bool:
    """RFC 9309: the group naming `agent` (else `*`); the longest matching rule wins; Allow wins a
    tie; no matching rule = allowed. (Python's robotparser takes the FIRST match instead, which
    reads `Disallow: /` before `Allow: /histdatacore/` as a refusal.)"""
    groups = _groups(text)
    name = agent.lower()
    rules = next((r for a, r in groups.items() if a != "*" and a in name), groups.get("*", []))
    best: tuple[int, bool] | None = None
    for allow, pat in rules:
        if _match(pat, path):
            cand = (len(pat), allow)
            if best is None or cand > best:
                best = cand
    return True if best is None else best[1]


def unsafe_path(path: str) -> bool:
    """True if the path could mean another path once normalised: a `.` or `..` segment, an empty
    segment (`//`), an encoded dot, slash or backslash, or a backslash. Such URLs are refused,
    not normalised."""
    low = path.lower()
    if any(code in low for code in ("%2e", "%2f", "%5c")) or "\\" in path:
        return True
    if "//" in path:  # an empty segment: servers may collapse it into another path
        return True
    return any(seg in (".", "..") for seg in path.split("/"))


def wait_s(last_wall: float | None, now: float, gap: float = GAP_S) -> float:
    """Seconds to wait so that `gap` seconds pass after the last request (any process)."""
    return 0.0 if last_wall is None else max(0.0, last_wall + gap - now)


def allowed(url: str, robots: dict[str, str]) -> bool:
    """True for a host's robots.txt, or for a path the saved robots text allows to every agent and
    this lane's brief covers. `robots` maps host -> robots.txt text (missing host: refused)."""
    u = urlsplit(url)
    host = (u.hostname or "").lower()
    if u.scheme != "https" or host not in HOSTS or u.port is not None or "@" in u.netloc:
        return False
    if unsafe_path(u.path) or unsafe_path(u.query):
        return False
    if u.path == "/robots.txt":
        return True
    if host not in robots:
        return False
    if not (u.path or "/").startswith(LANE_PREFIXES[host]):
        return False
    target = u.path + (f"?{u.query}" if u.query else "")
    return all(can_fetch(robots[host], a, target) for a in ("*", "ClaudeBot", "Claude-User"))


def looks_like_robots(text: str) -> bool:
    """A real robots file, not an HTML block page: no markup, at least one User-agent line."""
    low = text.lower()
    return "<html" not in low and re.search(r"(?im)^\s*user-agent\s*:", text) is not None


def get(url: str) -> tuple[str, str, str, bytes]:  # pragma: no cover - network
    """(HTTP status, content type, redirect target, body) for one GET; the path is sent as given
    (`--path-as-is`) and no redirect is followed (no `-L`)."""
    fmt = "\n%{http_code}\t%{content_type}\t%{redirect_url}"
    cmd = ["curl", "-sS", "--path-as-is", "-m", "300", "-A", AGENT, "-w", fmt, url]
    r = subprocess.run(cmd, capture_output=True)
    body, _, tail = r.stdout.rpartition(b"\n")
    status, ctype, location = (tail.decode("ascii", "replace").split("\t") + ["", ""])[:3]
    return status, ctype, location, body


class Polite:  # pragma: no cover - network
    def __init__(self) -> None:
        self.root = cache_root()
        self.stamp = self.root / BASE / "LAST_REQUEST"  # our own file, rewritten each request

    def robots(self) -> dict[str, str]:
        out = {}
        for h in HOSTS:
            p = self.root / BASE / robots_rel(h)
            if p.exists() and looks_like_robots(p.read_text("utf-8", "replace")):
                out[h] = p.read_text("utf-8", "replace")
        return out

    def used(self) -> int:
        d = self.root / BASE
        return sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) if d.exists() else 0

    def fetch(self, url: str, rel: str) -> None:
        from p8exit import refuse

        refuse(url)
        if not allowed(url, self.robots()):
            raise SystemExit(f"refused (host, robots or brief): {url}")
        path = f"{BASE}/{rel}"
        if (self.root / path).exists():
            print(f"have {path}")
            return
        (self.root / path).parent.mkdir(parents=True, exist_ok=True)  # fail before the request
        if self.used() > MAX_BYTES:
            raise SystemExit("lane byte cap reached")
        last = float(self.stamp.read_text()) if self.stamp.exists() else None
        time.sleep(wait_s(last, time.time()))
        self.stamp.write_text(f"{time.time():.3f}\n")  # before the request: a crash still counts
        status, ctype, location, body = get(url)
        print(f"{status} {ctype} {len(body)} bytes {url} -> {rel}", flush=True)
        if status.startswith("3"):
            print(f"redirect to {location!r}: not followed", flush=True)
        meta = f"{status} {ctype}\n" + (f"Location: {location}\n" if location else "")
        write_once(self.root, path, body, url)
        write_once(self.root, path + ".status", meta.encode(), url)
        with (self.root / BASE / "SHA256SUMS").open("a") as f:
            f.write(f"{hashlib.sha256(body).hexdigest()}  {rel}\n")


def main(argv: list[str]) -> None:  # pragma: no cover - network
    p = Polite()
    if argv[:1] == ["robots"]:
        for h in HOSTS:
            p.fetch(f"https://{h}/robots.txt", robots_rel(h))
    elif argv[:1] == ["get"] and len(argv) > 1:
        for url in argv[1:]:
            p.fetch(url, rel_of(url))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
