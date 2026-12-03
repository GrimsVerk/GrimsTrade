"""Lane wide-48: fetch BLS CES supersector employment (keyless public API v1) into the cache.

Fifteen seasonally adjusted "all employees" supersector series (thousands), 1939 on, ten years
per request (the v1 limit). Raw JSON per decade goes to `wide-48/bls/2026-12-03/` under the
cache root (manifest line per file); nothing raw in git.

    uv run python -I research/lib/wide48_fetch.py
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import cache_root, write_once  # noqa: E402

URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
DIR = "wide-48/bls/2026-12-03"
SERIES = {
    "CES1000000001": "Mining and logging",
    "CES2000000001": "Construction",
    "CES3100000001": "Durable goods",
    "CES3200000001": "Nondurable goods",
    "CES4142000001": "Wholesale trade",
    "CES4200000001": "Retail trade",
    "CES4300000001": "Transportation and warehousing",
    "CES4422000001": "Utilities",
    "CES5000000001": "Information",
    "CES5500000001": "Financial activities",
    "CES6000000001": "Professional and business services",
    "CES6500000001": "Education and health services",
    "CES7000000001": "Leisure and hospitality",
    "CES8000000001": "Other services",
    "CES9000000001": "Government",
}
DECADES = [(a, min(a + 9, 2026)) for a in range(1939, 2027, 10)]


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    for a, z in DECADES:
        rel = f"{DIR}/ces_{a}_{z}.json"
        if (root / rel).exists():
            continue
        body = json.dumps({"seriesid": list(SERIES), "startyear": str(a), "endyear": str(z)})
        req = urllib.request.Request(
            URL,
            data=body.encode(),
            headers={"Content-Type": "application/json", "User-Agent": "research-client"},
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        obj = json.loads(data)
        if obj.get("status") != "REQUEST_SUCCEEDED":
            raise SystemExit(f"{a}-{z}: {obj.get('status')} {obj.get('message')}")
        write_once(root, rel, data, URL + f"?{a}-{z}")
        print(a, z, len(data), obj.get("message"))
        time.sleep(1)


if __name__ == "__main__":
    main()
