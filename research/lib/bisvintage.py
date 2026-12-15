"""bis-vintage-1: dated open snapshots of the BIS bulk files, and an as-of reader.

The BIS bulk files hold only current values, so a past BIS vintage cannot be downloaded later.
This tool keeps our own dated copies from now on (record `research/bis-vintage-1.md`):

    <cache root>/bis-vintage/<YYYY-MM-DD>/          (UTC date of the run)
        WS_TC_csv_flat.zip, ...                    the named bulk files (`FLOWS`)
        meta/robots-data.bis.org.txt, ...          robots.txt and the two BIS terms pages
        manifest.jsonl                             one line per file: url, bytes, sha256, UTC
        complete.json                              written last: {file: sha256} of the data

`FLOWS` names seven bulk files since cycle-fx-modern-1 added `WS_XRU` (2026-12-09); a snapshot
holds the files `FLOWS` named on its date (its `complete.json` lists them), so the first one,
2026-12-09, holds six and has no `WS_XRU`.

Each run, before any data request: robots.txt of every host is re-read and checked (a path
disallowed for our agent or for a named Claude/Anthropic agent stops the run; a crawl delay is
honoured, at least `MIN_DELAY` seconds between requests to one host), and the terms pages must
still carry the sentences the record quotes (`TERMS`), else the run stops for a fresh reading.
Idempotent: a complete folder makes no request and is only re-verified; a partial one is filled;
a file that fails its hash stops the run. Nothing is deleted or overwritten. Never committed.

Reader: `snapshot_for(as_of)` gives the newest complete snapshot dated on or before `as_of`,
`file_for(as_of, flow)` one bulk file in it. No snapshot, an incomplete newest folder, a missing
file or a hash mismatch raises; there is no silent fall-back to an older folder. A folder's date
is the UTC day of the fetch, which can be any time up to 23:59 UTC that day: a rule deciding at
moment T must ask for as-of (UTC date of T) - 1 day, never T's local date (a fetch at 23:59 UTC
on D is after an open on D, and after a far-east open dated D + 1 locally). The CLI starts no
run after `LATE_UTC` (23:45), so no folder holds a file fetched on the next UTC day.

Data: Bank for International Settlements, BIS Data Portal bulk downloads (cite the BIS as the
source; non-commercial use; https://data.bis.org/help/legal). Run under the open audit:
`uv run python -I research/lib/p8audit.py research/lib/bisvintage.py snapshot|verify|compare`.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
import zipfile
from collections.abc import Callable, Iterable
from datetime import UTC, date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import snaps  # noqa: E402

SUBDIR = "bis-vintage"
USER_AGENT = "grimstrade-research/0.1"
MIN_DELAY = 4.0  # seconds between requests to one host, more if robots.txt asks
BULK = "https://data.bis.org/static/bulk/{flow}_csv_flat.zip"
# label -> BIS dataflow: the small named list the house reads (p8-resource-2, data-wide-3,
# long-macro, policy-rate-xc-1; US-dollar exchange rates added by cycle-fx-modern-1, whose gate
# reads the monthly end-of-period series, FREQ M and COLLECTION E)
FLOWS: dict[str, str] = {
    "total credit": "WS_TC",
    "selected residential property prices": "WS_SPP",
    "long consumer prices": "WS_LONG_CPI",
    "central-bank policy rates": "WS_CBPOL",
    "debt service ratios": "WS_DSR",
    "credit-to-GDP gaps": "WS_CREDIT_GAP",
    "US-dollar exchange rates": "WS_XRU",
}
ROBOTS = {
    "data.bis.org": "https://data.bis.org/robots.txt",
    "www.bis.org": "https://www.bis.org/robots.txt",
}
TERMS_PAGES = {
    "meta/data-bis-help-legal.html": "https://data.bis.org/help/legal",
    "meta/bis-terms-conditions.html": "https://www.bis.org/about/terms-conditions",
}
# sentences each terms page must still carry (lower case, whitespace collapsed); the record
# quotes them
TERMS: dict[str, tuple[str, ...]] = {
    "meta/data-bis-help-legal.html": (
        "the use of the statistics is unrestricted",
        "the bis must be cited",
    ),
    "meta/bis-terms-conditions.html": (
        "redistribute any bis material for non-commercial purposes",
    ),
}
# named AI agents: a Disallow for any of them on a path we need stops the run (robots tier 1)
AI_AGENTS = ("ClaudeBot", "Claude-User", "Claude-SearchBot", "Claude-Web", "anthropic-ai")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LATE_UTC = (23, 45)  # (hour, minute) UTC after which the CLI starts no run (it takes ~1 minute)

Fetch = Callable[[str], tuple[int, str, bytes]]  # url -> (HTTP status, content type, body)


class SnapshotError(RuntimeError):
    """A snapshot folder is inconsistent (hash mismatch, missing file, not complete)."""


class NoVintageError(LookupError):
    """No snapshot dated on or before the as-of date (or none holding the file)."""


class RefusedError(RuntimeError):
    """robots.txt or the terms no longer allow the fetch: stop and re-read them by hand."""


def data_files() -> list[tuple[str, str]]:
    """(file name, url) of every bulk file, in `FLOWS` order."""
    return [(f"{flow}_csv_flat.zip", BULK.format(flow=flow)) for flow in FLOWS.values()]


def default_root() -> Path:  # pragma: no cover - reads local.toml
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from grimstrade.cache import cache_root

    return cache_root() / SUBDIR


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _utc() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_fetch(url: str) -> tuple[int, str, bytes]:  # pragma: no cover - network
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.status, resp.headers.get("Content-Type", ""), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Content-Type", "") if e.headers else "", b""


# ---------------------------------------------------------------- robots and terms


def _disallows(text: str) -> list[re.Pattern[str]]:
    """Every Disallow rule in the groups for `*`, our agent or a named AI agent, as a pattern.

    The standard-library parser takes the first matching rule and reads rules as plain
    prefixes: after `Allow: /` (data.bis.org's first line) it never sees a later Disallow, and
    a wildcard rule never fires. So every Disallow is checked here too, conservatively (any
    match refuses, an Allow does not override). A group applies when its token is `*` or is
    part of one of our agent names (the standard-library rule, so `Claude` covers ClaudeBot)."""
    ours = [n.lower() for n in (USER_AGENT.split("/")[0], *AI_AGENTS)]
    out: list[re.Pattern[str]] = []
    agents: list[str] = []
    in_rules = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, value = (x.strip() for x in line.split(":", 1))
        field = field.lower()
        if field == "user-agent":
            if in_rules:
                agents, in_rules = [], False
            agents.append(value.lower())
        elif field in ("allow", "disallow"):
            in_rules = True
            hit = any(a == "*" or any(a in n for n in ours) for a in agents)
            if field == "disallow" and hit and value:
                body = re.escape(value.rstrip("$")).replace(r"\*", ".*")
                out.append(re.compile(body + ("$" if value.endswith("$") else "")))
    return out


def robots_delay(text: str, urls: Iterable[str]) -> float:
    """Crawl delay to keep for these urls; raises `RefusedError` if any is disallowed for our
    agent or for a named Claude/Anthropic agent."""
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(text.splitlines())
    rules = _disallows(text)
    for url in urls:
        for agent in (USER_AGENT, *AI_AGENTS):
            if not rp.can_fetch(agent, url):
                raise RefusedError(f"robots.txt disallows {url} for {agent}")
        parts = urllib.parse.urlsplit(url)
        path = parts.path + (f"?{parts.query}" if parts.query else "")
        hit = next((r.pattern for r in rules if r.match(path)), None)
        if hit is not None:
            raise RefusedError(f"robots.txt disallows {url} (rule {hit})")
    delays = [rp.crawl_delay(a) for a in (USER_AGENT, *AI_AGENTS)]
    return max([MIN_DELAY, *(float(d) for d in delays if d is not None)])


def is_robots_file(status: int, ctype: str, body: bytes) -> bool:
    """The real robots.txt, not a redirect target or a block page."""
    head = body.lstrip()[:200].lower()
    return status == 200 and "text/plain" in ctype.lower() and not head.startswith(b"<")


def page_text(html: bytes) -> str:
    """Lower-case text of an HTML page, tags dropped, whitespace collapsed."""
    t = html.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", t)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = t.replace("&nbsp;", " ").replace("&#160;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", t).lower()


def terms_ok(rel: str, html: bytes) -> list[str]:
    """The required sentences of one terms page that are missing (empty = fine)."""
    text = page_text(html)
    return [s for s in TERMS[rel] if s not in text]


# ---------------------------------------------------------------- snapshot folder


def read_manifest(folder: Path) -> dict[str, dict[str, object]]:
    path = folder / "manifest.jsonl"
    if not path.exists():
        return {}
    out: dict[str, dict[str, object]] = {}
    for line in path.read_text().splitlines():
        if line.strip():
            rec = json.loads(line)
            out[str(rec["file"])] = rec
    return out


def _check_file(folder: Path, name: str, sha: str) -> None:
    path = folder / name
    if not path.exists():
        raise SnapshotError(f"{folder.name}: {name} is listed but missing")
    if _sha(path.read_bytes()) != sha:
        raise SnapshotError(f"{folder.name}: {name} fails its sha256")


def verify(folder: Path) -> dict[str, str]:
    """{data file: sha256} of a complete snapshot after re-hashing every file it lists (data
    and meta); raises `SnapshotError` if it is not complete or anything fails."""
    done = folder / "complete.json"
    if not done.exists():
        raise SnapshotError(f"snapshot {folder.name} is not complete (no complete.json)")
    files = {str(k): str(v) for k, v in json.loads(done.read_text())["files"].items()}
    man = read_manifest(folder)
    for name, sha in files.items():
        if name not in man or man[name]["sha256"] != sha:
            raise SnapshotError(f"{folder.name}: {name} differs between manifest and complete.json")
    for name, rec in man.items():
        _check_file(folder, name, str(rec["sha256"]))
    return files


def _save(folder: Path, name: str, url: str, body: bytes) -> None:
    """Write one fetched file and its manifest line; never overwrites."""
    dest = folder / name
    if dest.exists():
        raise SnapshotError(f"{folder.name}: {name} on disk without a manifest line; check by hand")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f"{dest.name}.part-{datetime.now(UTC).strftime('%H%M%S%f')}")
    tmp.write_bytes(body)
    tmp.rename(dest)
    rec = {"file": name, "url": url, "bytes": len(body), "sha256": _sha(body), "utc": _utc()}
    with (folder / "manifest.jsonl").open("a") as m:
        m.write(json.dumps(rec) + "\n")


class _Polite:
    """Keeps at least `delay[host]` seconds between two requests to one host."""

    def __init__(self, fetch: Fetch, sleep: Callable[[float], None], clock: Callable[[], float]):
        self.fetch, self.sleep, self.clock = fetch, sleep, clock
        self.last: dict[str, float] = {}
        self.delay: dict[str, float] = {}
        self.count = 0

    def get(self, url: str) -> tuple[int, str, bytes]:
        host = urllib.parse.urlsplit(url).netloc
        if host in self.last:
            wait = self.delay.get(host, MIN_DELAY) - (self.clock() - self.last[host])
            if wait > 0:
                self.sleep(wait)
        out = self.fetch(url)
        self.last[host] = self.clock()
        self.count += 1
        return out


def snapshot(
    root: Path,
    today: date,
    fetch: Fetch = http_fetch,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
    meta_only: bool = False,
) -> tuple[Path, int]:
    """Take (or finish, or re-verify) today's snapshot; (folder, number of requests made)."""
    folder = root / today.isoformat()
    if (folder / "complete.json").exists():
        verify(folder)
        return folder, 0
    folder.mkdir(parents=True, exist_ok=True)
    man = read_manifest(folder)
    for name, rec in man.items():  # what an earlier run of today already holds
        _check_file(folder, name, str(rec["sha256"]))
    web = _Polite(fetch, sleep, clock)
    want = data_files()
    # 1. robots.txt of each host, every run, before anything else
    by_host: dict[str, list[str]] = {}
    for url in [u for _, u in want] + list(TERMS_PAGES.values()):
        by_host.setdefault(urllib.parse.urlsplit(url).netloc, []).append(url)
    for host, urls in by_host.items():
        status, ctype, body = web.get(ROBOTS[host])
        if not is_robots_file(status, ctype, body):
            raise RefusedError(f"{host}/robots.txt is not a plain robots file (HTTP {status})")
        web.delay[host] = robots_delay(body.decode("utf-8", "replace"), urls)
        name = f"meta/robots-{host}.txt"
        if name not in man:
            _save(folder, name, ROBOTS[host], body)
    # 2. the terms pages must still say what the record quotes
    for rel, url in TERMS_PAGES.items():
        status, _, body = web.get(url)
        missing = terms_ok(rel, body) if status == 200 else [f"(HTTP {status})"]
        if missing:
            raise RefusedError(f"{url} changed ({'; '.join(missing)}): re-read the terms by hand")
        if rel not in man:
            _save(folder, rel, url, body)
    if meta_only:
        return folder, web.count
    # 3. the named bulk files
    for name, url in want:
        if name in man:
            continue
        status, _, body = web.get(url)
        if status != 200 or not body.startswith(b"PK"):
            raise SnapshotError(f"{url}: HTTP {status}, not a zip; snapshot left incomplete")
        _save(folder, name, url, body)
    man = read_manifest(folder)
    files = {n: str(man[n]["sha256"]) for n, _ in want}
    done = {"date": today.isoformat(), "utc": _utc(), "flows": list(FLOWS.values()), "files": files}
    (folder / "complete.json").write_text(json.dumps(done, indent=1) + "\n")
    verify(folder)
    return folder, web.count


# ---------------------------------------------------------------- as-of reader


def snapshots(base: Path) -> list[tuple[date, Path]]:
    """Every dated snapshot folder under `base`, oldest first (complete or not)."""
    found = base.iterdir() if base.is_dir() else iter(())
    return sorted((date.fromisoformat(p.name), p) for p in found if DATE_RE.match(p.name))


def snapshot_for(as_of: date, root: Path | None = None, check: bool = True) -> Path:
    """The newest snapshot folder dated on or before `as_of` (a UTC date; for a decision at
    moment T pass T's UTC date minus one day). Raises `NoVintageError` if there is none and
    `SnapshotError` if that folder is incomplete or fails a hash (no fall-back)."""
    base = default_root() if root is None else root
    dated = [(d, p) for d, p in snapshots(base) if p.is_dir()]
    usable = [p for d, p in dated if d <= as_of]
    if not usable:
        first = dated[0][1].name if dated else "none"
        raise NoVintageError(f"no BIS snapshot on or before {as_of} (first snapshot: {first})")
    folder = usable[-1]
    if check:
        verify(folder)
    elif not (folder / "complete.json").exists():
        raise SnapshotError(f"snapshot {folder.name} is not complete (no complete.json)")
    return folder


def file_for(as_of: date, flow: str, root: Path | None = None, check: bool = True) -> Path:
    """The bulk file of one dataflow (e.g. 'WS_TC') in the as-of snapshot; raises
    `NoVintageError` if that snapshot does not hold it (no look into older folders)."""
    folder = snapshot_for(as_of, root, check)
    name = f"{flow}_csv_flat.zip"
    files = json.loads((folder / "complete.json").read_text())["files"]
    if name not in files:
        raise NoVintageError(f"snapshot {folder.name} (as of {as_of}) holds no {name}")
    return folder / name


# ---------------------------------------------------------------- comparison (statistics only)

Obs = dict[tuple[str, str], float | None]  # (series key, period) -> value; None = missing


def parse_obs(lines: Iterable[str]) -> Obs:
    """Every observation of a BIS `_csv_flat` table: key = dimension codes between ACTION and
    TIME_PERIOD joined by dots; empty, NaN and NA values are None."""
    rd = csv.reader(lines)
    head = [h.split(":", 1)[0].strip() for h in next(rd)]
    a, t, v = head.index("ACTION"), head.index("TIME_PERIOD"), head.index("OBS_VALUE")
    out: Obs = {}
    for r in rd:
        if len(r) <= v:
            continue
        key = ".".join(c.split(":", 1)[0].strip() for c in r[a + 1 : t])
        val = r[v].strip()
        x = None if val in ("", "NaN", "NA") else float(val)
        out[(key, r[t].split(":", 1)[0].strip())] = None if x is None or math.isnan(x) else x
    return out


def read_zip(path: Path) -> Obs:
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        with z.open(name) as f:
            return parse_obs(io.TextIOWrapper(f, encoding="utf-8-sig"))


def _differs(a: float | None, b: float | None, tol: float) -> bool:
    if a is None or b is None:
        return (a is None) != (b is None)
    return abs(a - b) > tol


def compare(old: Obs, new: Obs, tol: float = 1e-9) -> dict[str, int]:
    """Counts of observations in both, only in one copy, differing values, and series keys
    with any difference. A value present in one copy and missing in the other differs."""
    both = old.keys() & new.keys()
    diff = [k for k in both if _differs(old[k], new[k], tol)]
    only_old = old.keys() - new.keys()
    only_new = new.keys() - old.keys()
    keys_changed = {k for k, _ in diff} | {k for k, _ in only_old} | {k for k, _ in only_new}
    return {
        "series_old": len({k for k, _ in old}),
        "series_new": len({k for k, _ in new}),
        "obs_both": len(both),
        "only_old": len(only_old),
        "only_new": len(only_new),
        "differ": len(diff),
        "series_changed": len(keys_changed),
    }


EARLIER = {  # earlier copies of the same bulk files (pins in snaps.py)
    "WS_TC": snaps.DW3_BIS_PIN,
    "WS_DSR": snaps.DW3_BIS_PIN,
    "WS_CREDIT_GAP": snaps.DW3_BIS_PIN,
    "WS_SPP": snaps.P8R2_BIS_PIN,
}


def main(argv: list[str]) -> int:  # pragma: no cover - CLI
    cmd = argv[0] if argv else "snapshot"
    root = default_root()
    if cmd in ("snapshot", "meta"):
        now = datetime.now(UTC)
        if (now.hour, now.minute) >= LATE_UTC:
            print(f"{now:%H:%M} UTC is too close to midnight: start after 00:00 UTC")
            return 2
        today = now.date()
        folder, n = snapshot(root, today, meta_only=cmd == "meta")
        state = "complete" if (folder / "complete.json").exists() else "meta only"
        print(f"{folder.name}: {state}, {n} requests")
        for name, rec in sorted(read_manifest(folder).items()):
            print(f"  {name} {rec['bytes']} {str(rec['sha256'])[:12]}")
    elif cmd == "verify":
        for _, p in snapshots(root):
            print(p.name, "ok" if (p / "complete.json").exists() and verify(p) else "incomplete")
    elif cmd == "compare":
        as_of = date.fromisoformat(argv[1]) if len(argv) > 1 else datetime.now(UTC).date()
        cache = root.parent
        for flow, pin in EARLIER.items():
            new = read_zip(file_for(as_of, flow, root))
            old = read_zip(cache / pin / f"{flow}_csv_flat.zip")
            print(flow, pin, json.dumps(compare(old, new)))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main(sys.argv[1:]))
