"""Backfill US ETF 1-minute bars from private dataset P2's market-data API (free account).

Market data only: this script never calls a trading or order endpoint. Every value that would
name the source (host, header and key names, cache folder, job name) comes from the private
registry `<private_dir>/datasets.toml`, section `[P2]` (`grimstrade.privdata`). Keys come from the
env file named in `local.toml` (`[marketdata] env_file`; an older local.toml's section, named in
the registry as `legacy_local_section`, is still read), are sent only as request headers and are
never printed or logged. Tries the SIP feed first and falls back to the registry's
`fallback_feed` if the free plan refuses it; the feed is part of the path
(`<minute_base>/1m-<feed>/<SYM>/<YYYY-MM>.json`, one file per symbol and finished month, all
pages). Raw prices (`adjustment=raw`). Free plan limit ~200 requests/min. Resumable: re-run.
"""

from __future__ import annotations

import json
import os
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime

from grimstrade import privdata
from grimstrade.cache import LOCAL_CONFIG, cache_root, start_job, write_once

SYMBOLS = [
    "SPY",
    "QQQ",
    "GLD",
    "TLT",
    "IWM",
    "DIA",
    "EFA",
    "EEM",
    "VNQ",
    "IEF",
    "SHY",
    "LQD",
    "HYG",
    "SLV",
    "USO",
    "UUP",
    "XLE",
    "XLF",
    "XLK",
    "XLV",
]
FIRST = (2016, 1)
PAUSE = 0.35  # ~170 requests/min, under the free plan's 200


def p2(key: str) -> str:
    return privdata.text("P2", key)


def env_file() -> str:
    """`[marketdata] env_file` of local.toml, else the older section named in the registry."""
    with LOCAL_CONFIG.open("rb") as f:
        cfg = tomllib.load(f)
    sect = cfg.get("marketdata") or cfg.get(p2("legacy_local_section")) or {}
    if "env_file" not in sect:
        raise SystemExit("local.toml has no [marketdata] env_file (see local.toml.example)")
    return os.path.expanduser(str(sect["env_file"]))


def keys() -> dict[str, str]:
    path = env_file()
    env: dict[str, str] = {}
    with open(path) as f:
        for line in f:
            k, sep, v = line.strip().partition("=")
            if sep:
                env[k.strip()] = v.strip().strip("\"'")
    return {
        p2("key_id_header"): env[p2("key_id_var")],
        p2("secret_header"): env[p2("secret_var")],
    }


def get(params: dict[str, str], headers: dict[str, str]) -> bytes:
    req = urllib.request.Request(
        p2("bars_url") + "?" + urllib.parse.urlencode(params), headers=headers
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body: bytes = resp.read()
        return body


def month(sym: str, y: int, m: int, feed: str, headers: dict[str, str]) -> bytes:
    nxt = (y + m // 12, m % 12 + 1)
    params = {
        "symbols": sym,
        "timeframe": "1Min",
        "start": f"{y:04d}-{m:02d}-01T00:00:00Z",
        "end": f"{nxt[0]:04d}-{nxt[1]:02d}-01T00:00:00Z",
        "limit": "10000",
        "adjustment": "raw",
        "feed": feed,
    }
    pages = []
    while True:
        page = json.loads(get(params, headers))
        pages.append(page)
        time.sleep(PAUSE)
        token = page.get("next_page_token")
        if not token:
            return json.dumps(pages).encode()
        params["page_token"] = token


def pick_feed(headers: dict[str, str]) -> str:
    try:
        month("SPY", 2020, 1, "sip", headers)
        return "sip"
    except urllib.error.HTTPError as e:
        print(f"SIP refused (HTTP {e.code}); using the fallback feed", flush=True)
        return p2("fallback_feed")


def main() -> int:
    root = cache_root()
    start_job(root, p2("job"))
    base, bars_url = p2("minute_base"), p2("bars_url")
    headers = keys()
    feed = pick_feed(headers)
    print(f"feed={feed}", flush=True)
    now = datetime.now(UTC)
    errors = 0
    for sym in SYMBOLS:
        y, m = FIRST
        new = 0
        while (y, m) < (now.year, now.month):  # finished months only
            rel = f"{base}/1m-{feed}/{sym}/{y:04d}-{m:02d}.json"
            if not (root / rel).exists():
                url = f"{bars_url}?symbols={sym}&timeframe=1Min&feed={feed}&month={y:04d}-{m:02d}"
                try:
                    write_once(root, rel, month(sym, y, m, feed, headers), url)
                    new += 1
                except Exception as e:  # noqa: BLE001 - message holds no headers
                    errors += 1
                    print(f"FAIL {rel}: {type(e).__name__} {getattr(e, 'code', '')}", flush=True)
                    time.sleep(60)
            y, m = (y + m // 12, m % 12 + 1)
        print(f"{time.strftime('%H:%M:%S')} {sym}: {new} new months", flush=True)
    print(f"DONE errors={errors}", flush=True)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
