"""fsr-tone-data-1: robots.txt check of central-bank hosts (step 1 of `fsr-tone-xc`).

The host list is private (hosts whose terms are not ruled are never named in public files): it
is a tab-separated file `market<TAB>host` in the private folder, passed on the command line.
For each host this tool makes exactly ONE request, `https://<host>/robots.txt`, and stores:

    <cache root>/fsr-tone-data-1/robots/<YYYY-MM-DD>/<host>.txt   the body as served
    <cache root>/fsr-tone-data-1/robots/<YYYY-MM-DD>/manifest.jsonl one line per host

Each manifest line: market, host, final url, HTTP status, content type, bytes, sha256, UTC time,
whether the body is a real robots file (status 200, not HTML, has a `User-agent` line), and the
robots tier by the CoS rules (`classify`). Nothing is deleted or overwritten (an existing body
is kept and only re-hashed). Never committed. No other path on any host is requested here.

Run under the open audit:
`uv run python -I research/lib/p8audit.py research/lib/fsrtonedata1.py robots <hosts.tsv>`.
`summary <manifest.jsonl>` prints counts by tier (no host names).
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
import tomllib
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = "Mozilla/5.0 (compatible; research-robots-check/1.0)"
CLAUDE_AGENTS = ("claudebot", "claude-user", "claude-web", "claude-searchbot", "anthropic-ai")
WORKERS = 3
TIMEOUT = 25


def cache_root() -> Path:
    here = Path(__file__).resolve().parents[2]
    cfg = tomllib.loads((here / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def groups(text: str) -> list[tuple[list[str], list[tuple[str, str]]]]:
    """robots.txt as (user-agents, rules) groups; rules are (field, value) lower-cased fields."""
    out: list[tuple[list[str], list[tuple[str, str]]]] = []
    agents: list[str] = []
    rules: list[tuple[str, str]] = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        field, value = (s.strip() for s in line.split(":", 1))
        field = field.lower()
        if field == "user-agent":
            if rules:
                out.append((agents, rules))
                agents, rules = [], []
            agents.append(value.lower())
        elif agents:
            rules.append((field, value))
    if agents:
        out.append((agents, rules))
    return out


def classify(text: str) -> dict[str, object]:
    """Tier by the CoS rules from a real robots body.

    tier1: a group naming a Claude/Anthropic agent disallows `/`.
    claude-partial: a group naming one disallows only some paths (open paths usable, terms first).
    tier2: the generic `*` group disallows `/` (and no Claude group overrides it).
    open: anything else.
    """
    named_all = named_some = star_all = False
    delay = None
    for agents, rules in groups(text):
        dis = [v for f, v in rules if f == "disallow" and v]
        for f, v in rules:
            if (
                f == "crawl-delay"
                and delay is None
                and ("*" in agents or any(a in CLAUDE_AGENTS for a in agents))
            ):
                delay = v
        claude = any(a in CLAUDE_AGENTS or a.startswith("claude") for a in agents)
        if claude:
            if "/" in dis:
                named_all = True
            elif dis:
                named_some = True
        if "*" in agents and "/" in dis:
            star_all = True
    if named_all:
        tier = "tier1"
    elif named_some:
        tier = "claude-partial"
    elif star_all:
        tier = "tier2"
    else:
        tier = "open"
    return {"tier": tier, "crawl_delay": delay, "content_signal": "content-signal" in text.lower()}


def real_robots(status: int, ctype: str, body: bytes) -> bool:
    head = body[:2000].decode("utf-8", "replace").lower()
    return (
        status == 200
        and "html" not in ctype.lower()
        and not head.lstrip().startswith("<")
        and "user-agent" in head
    )


def fetch(market: str, host: str, out: Path) -> dict[str, object]:
    url = f"https://{host}/robots.txt"
    rec: dict[str, object] = {"market": market, "host": host, "url": url}
    path = out / f"{host}.txt"
    if path.exists():
        body = path.read_bytes()
        prev = [
            json.loads(x)
            for x in (out / "manifest.jsonl").read_text().splitlines()
            if json.loads(x)["host"] == host
        ]
        rec = dict(prev[-1]) if prev else rec
        rec["rehash"] = hashlib.sha256(body).hexdigest()
        return rec
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    status, ctype, final, body = 0, "", url, b""
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            status, final, body = r.status, r.url, r.read()
            ctype = r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        status, ctype, final = e.code, e.headers.get("Content-Type", ""), e.url
        body = e.read() if e.fp else b""
    except Exception as e:  # noqa: BLE001 - recorded, never fatal
        rec["error"] = type(e).__name__ + ": " + str(e)[:120]
    path.write_bytes(body)
    real = real_robots(status, ctype, body)
    rec.update(
        {
            "final_url": final,
            "status": status,
            "content_type": ctype,
            "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "real_file": real,
        }
    )
    if real:
        rec.update(classify(body.decode("utf-8", "replace")))
    elif status == 404:
        rec["tier"] = "no-robots"
    else:
        rec["tier"] = "unreadable"
    return rec


def robots(hosts_tsv: Path) -> Path:
    out = cache_root() / "fsr-tone-data-1" / "robots" / dt.datetime.now(dt.UTC).strftime("%Y-%m-%d")
    out.mkdir(parents=True, exist_ok=True)
    pairs = [
        tuple(line.split("\t")[:2])
        for line in hosts_tsv.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        recs = list(ex.map(lambda p: fetch(p[0], p[1], out), pairs))
    new = [r for r in recs if "rehash" not in r]
    with (out / "manifest.jsonl").open("a") as fh:
        for r in new:
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    return out / "manifest.jsonl"


def summary(manifest: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    for line in manifest.read_text().splitlines():
        t = str(json.loads(line)["tier"])
        counts[t] = counts.get(t, 0) + 1
    return dict(sorted(counts.items()))


def main(argv: list[str]) -> None:
    if argv[:1] == ["robots"]:
        print(robots(Path(argv[1])))
    elif argv[:1] == ["summary"]:
        print(summary(Path(argv[1])))
    else:
        raise SystemExit("usage: fsrtonedata1.py robots <hosts.tsv> | summary <manifest.jsonl>")


if __name__ == "__main__":
    main(sys.argv[1:])
