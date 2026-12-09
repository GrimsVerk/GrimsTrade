"""turnover-xc-1 step 1: fetch the stock-market turnover ratio from the World Bank API.

Sources (all CC BY 4.0 under the World Bank dataset terms; robots and terms copies under the lane's
cache folder, see `research/turnover-xc-1-step1.md`):
- WDI (source 2) `CM.MKT.TRNR`, current release (World Federation of Exchanges).
- GFDD (source 32) `GFDD.EM.01`, final release (discontinued after 2021).
- WDI Database Archives (source 57) `CM.MKT.TRNR`, one vintage per calendar year (the last one of
  that year), for as-known dating.

Raw JSON goes to `<cache>/turnover-xc-1/2026-12-09/api/`, one sha256 line per file in
`manifest.jsonl` there. Nothing is committed. Polite: one request at a time, a 2-second gap,
cached files are never re-fetched.

    python3 research/lib/turnoverxc1_fetch.py
"""

from __future__ import annotations

import hashlib
import json
import time
import tomllib
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

API = "https://api.worldbank.org/v2"
UA = "grimstrade-research/0.1"
GAP = 2.0
SERIES = "CM.MKT.TRNR"


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    try:
        return Path(cfg["cache"]["root"]).expanduser()
    except KeyError as e:
        msg = "local.toml has no [cache] root (copy it from another lane's local.toml)"
        raise SystemExit(msg) from e


def out_dir() -> Path:
    d = cache_root() / "turnover-xc-1" / "2026-12-09" / "api"
    d.mkdir(parents=True, exist_ok=True)
    return d


def get(url: str, path: Path, manifest: Path) -> Path:
    if path.exists():
        return path
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read()
    path.write_bytes(body)
    line = {
        "file": path.name,
        "url": url,
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    with manifest.open("a") as f:
        f.write(json.dumps(line) + "\n")
    time.sleep(GAP)
    return path


def annual_vintages(version_json: Path) -> list[str]:
    """The last archive vintage of each calendar year (ids are YYYYMM)."""
    j = json.loads(version_json.read_text())
    ids = [v["id"] for v in j["source"][0]["concept"][0]["variable"]]
    last: dict[str, str] = {}
    for i in sorted(ids):
        last[i[:4]] = i
    return [last[y] for y in sorted(last)]


def main() -> None:  # pragma: no cover - network
    d = out_dir()
    man = d / "manifest.jsonl"
    pp = "per_page=25000"
    get(
        f"{API}/country/all/indicator/{SERIES}?source=2&format=json&{pp}",
        d / "wdi_current.json",
        man,
    )
    get(
        f"{API}/country/all/indicator/GFDD.EM.01?source=32&format=json&{pp}",
        d / "gfdd_current.json",
        man,
    )
    ver = get(f"{API}/sources/57/version?format=json&per_page=500", d / "src57_versions.json", man)
    for v in annual_vintages(ver):
        url = f"{API}/sources/57/country/all/series/{SERIES}/version/{v}/time/all?format=json&{pp}"
        get(url, d / f"wda_{v}.json", man)
        print(v, flush=True)


if __name__ == "__main__":  # pragma: no cover
    main()
