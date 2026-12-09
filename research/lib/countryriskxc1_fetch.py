"""country-risk-xc-1 step 1: fetch the six governance estimates, as first published, from the World Bank API.

Source: WDI Database Archives (World Bank API source 57), the six Worldwide Governance Indicators
estimates `CC.EST`, `GE.EST`, `PV.EST`, `RQ.EST`, `RL.EST`, `VA.EST` (series metadata:
`License_Type: CC BY-4.0`). One vintage per calendar year (the last one of that year), from 1998
on, so each value is dated by the archive vintage that first holds it. Robots and terms copies,
and the quotes, are in `research/country-risk-xc-1-step1.md`.

The current release (source 3, series `GOV_WGI_<code>`) is fetched once per estimate.
`GE.EST` is fetched for every annual vintage first; the other five only for the vintages whose
`GE.EST` holds at least one value. Raw JSON goes to `<cache>/country-risk-xc-1/2026-12-09/api/`,
one sha256 line per file in `manifest.jsonl` there. Nothing is committed. Polite: one request at
a time, a 2-second gap, cached files are never re-fetched, a generic User-Agent.

    uv run python -I research/lib/p8audit.py research/lib/countryriskxc1_fetch.py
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
SERIES = ("GE.EST", "CC.EST", "PV.EST", "RQ.EST", "RL.EST", "VA.EST")
FIRST_YEAR = "1998"


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    try:
        return Path(cfg["cache"]["root"]).expanduser()
    except KeyError as e:
        msg = "local.toml has no [cache] root (copy it from another lane's local.toml)"
        raise SystemExit(msg) from e


def out_dir() -> Path:
    d = cache_root() / "country-risk-xc-1" / "2026-12-09" / "api"
    d.mkdir(parents=True, exist_ok=True)
    return d


def get(url: str, path: Path, manifest: Path) -> Path:
    if path.exists():
        return path
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r:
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


def annual_vintages(version_json: Path, first_year: str = FIRST_YEAR) -> list[str]:
    """The last archive vintage of each calendar year from `first_year` on (ids are YYYYMM)."""
    j = json.loads(version_json.read_text())
    ids = [v["id"] for v in j["source"][0]["concept"][0]["variable"]]
    last: dict[str, str] = {}
    for i in sorted(ids):
        last[i[:4]] = i
    return [last[y] for y in sorted(last) if y >= first_year]


def has_values(series_json: Path) -> bool:
    """True if an archive response holds at least one non-null value."""
    j = json.loads(series_json.read_text())
    if not isinstance(j, dict) or "source" not in j:
        return False
    rows = j["source"].get("data", []) if isinstance(j["source"], dict) else []
    return any(r.get("value") is not None for r in rows)


def main() -> None:  # pragma: no cover - network
    d = out_dir()
    man = d / "manifest.jsonl"
    pp = "per_page=25000"
    ver = get(f"{API}/sources/57/version?format=json&per_page=500", d / "src57_versions.json", man)
    vintages = annual_vintages(ver)
    for s in SERIES:
        url = f"{API}/country/all/indicator/GOV_WGI_{s}?source=3&format=json&{pp}"
        get(url, d / f"cur_{s}.json", man)
        print("current", s, flush=True)
    holding: list[str] = []
    for v in vintages:
        url = f"{API}/sources/57/country/all/series/GE.EST/version/{v}/time/all?format=json&{pp}"
        p = get(url, d / f"wda_{v}_GE.EST.json", man)
        ok = has_values(p)
        print(v, "GE.EST", "values" if ok else "none", flush=True)
        if ok:
            holding.append(v)
    for v in holding:
        for s in SERIES[1:]:
            url = f"{API}/sources/57/country/all/series/{s}/version/{v}/time/all?format=json&{pp}"
            get(url, d / f"wda_{v}_{s}.json", man)
            print(v, s, flush=True)


if __name__ == "__main__":  # pragma: no cover
    main()
