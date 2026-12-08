"""Fetch the keyless files of research run data-wide-3 into the git-ignored cache.

`research/data-wide-3.md` lists every source with its robots.txt and terms reading. Only sources
whose robots.txt allows the path and whose terms do not forbid a scripted download are listed
here. Files land in `<cache_root>/<pin>/` (pins in `research/lib/snaps.py`, `DW3_*_PIN`), with a
`manifest.jsonl` line per file (url, bytes, sha256, UTC time). Files already in the manifest are
skipped, so a rerun only fills gaps. Generic User-Agent, no contact address, at least `DELAY`
seconds between requests to one host. Run: `python -I research/lib/datawide3_fetch.py [source]`.
Nothing here reads the data; `datawide3.py` parses what was fetched.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
import tomllib
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import snaps  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
USER_AGENT = "grimstrade-research/0.1"
DELAY = 4.0  # seconds between requests to one host (zenodo-style 10 s where robots asks)
CRAWL_DELAY = {"zenodo.org": 10.0}

HF = "https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/Data-Release-2026.10/"
JKP = "https://data.jkpfactors.com/public/"
AQR = "https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/"
GQ = "https://global-q.org/uploads/1/2/2/6/122679606/"


def _jkp(*parts: str) -> tuple[str, str]:
    """(cache file name, url) of one JKP CSV zip; the site names files `[a]_[b]_..`."""
    url = JKP + urllib.parse.quote("_".join(f"[{p}]" for p in parts)) + ".zip"
    return "_".join(parts) + ".zip", url


# source -> (pin, [(file name in the cache, url)])
SOURCES: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "osap": (
        snaps.DW3_OSAP_PIN,
        [
            ("SignalDoc.csv", HF + "SignalDoc.csv"),
            ("ReleaseNotes.md", HF + "Release%20Notes%202026.10.md"),
            *[
                (f, HF + "Portfolios/Full%20Sets%20OP/" + f)
                for f in (
                    "PredictorLSretWide.parquet",
                    "PredictorPortsFull.parquet",
                    "PlaceboPortsFull.parquet",
                    "PredictorSummary.xlsx",
                )
            ],
            ("DailyPredictor.parquet", HF + "DailyPortfolios/Predictor.parquet"),
        ],
    ),
    "jkp": (
        snaps.DW3_JKP_PIN,
        [
            _jkp("all_countries", "all_factors", "monthly", "vw_cap"),
            _jkp("all_regions", "all_factors", "monthly", "vw_cap"),
            _jkp("all_countries", "mkt", "daily", "vw_cap"),
            _jkp("all_countries", "mkt", "monthly", "vw_cap"),
            ("Documentation.pdf", "https://data.jkpfactors.com/documents/Documentation.pdf"),
        ],
    ),
    "aqr": (
        snaps.DW3_AQR_PIN,
        [
            (f"{n}.xlsx", f"{AQR}{n}.xlsx")
            for n in (
                "Century-of-Factor-Premia-Monthly",
                "Value-and-Momentum-Everywhere-Portfolios-Monthly",
                "Value-and-Momentum-Everywhere-Factors-Monthly",
                "Value-and-Momentum-Everywhere-Original-Paper-Data",
                "The-Devil-in-HMLs-Details-Factors-Monthly",
                "The-Devil-in-HMLs-Details-Factors-Daily",
                "Momentum-Indices-Monthly",
                "Betting-Against-Beta-Equity-Factors-Daily",
            )
        ],
    ),
    "globalq": (
        snaps.DW3_GLOBALQ_PIN,
        [
            (f"q5_factors_{f}_2025.csv", f"{GQ}q5_factors_{f}_2025.csv")
            for f in ("monthly", "daily")
        ],
    ),
}


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    try:
        return Path(cfg["cache"]["root"]).expanduser()
    except KeyError as e:
        msg = "local.toml has no [cache] root (copy it from another lane's local.toml)"
        raise SystemExit(msg) from e


def done_names(manifest: Path) -> set[str]:
    if not manifest.exists():
        return set()
    return {json.loads(line)["file"] for line in manifest.read_text().splitlines() if line.strip()}


def fetch(url: str, dest: Path) -> tuple[int, str]:
    """Stream `url` to `dest` (via a .part file); return (bytes, sha256)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    h = hashlib.sha256()
    n = 0
    part = dest.with_name(dest.name + ".part")
    with urllib.request.urlopen(req, timeout=120) as resp, part.open("wb") as out:
        while chunk := resp.read(1 << 20):
            out.write(chunk)
            h.update(chunk)
            n += len(chunk)
    part.rename(dest)
    return n, h.hexdigest()


def run(names: list[str]) -> None:
    root = cache_root()
    last: dict[str, float] = {}
    for name in names:
        pin, files = SOURCES[name]
        folder = root / pin
        folder.mkdir(parents=True, exist_ok=True)
        manifest = folder / "manifest.jsonl"
        have = done_names(manifest)
        for fname, url in files:
            if fname in have:
                continue
            host = urllib.parse.urlsplit(url).netloc
            wait = CRAWL_DELAY.get(host, DELAY) - (time.monotonic() - last.get(host, -1e9))
            if wait > 0:
                time.sleep(wait)
            try:
                n, digest = fetch(url, folder / fname)
            except Exception as e:  # noqa: BLE001 - log and go on with the next file
                print(f"{name}/{fname}: FAILED {type(e).__name__}: {e}")
                continue
            finally:
                last[host] = time.monotonic()
            rec = {
                "file": fname,
                "url": url,
                "bytes": n,
                "sha256": digest,
                "utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            with manifest.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            print(f"{name}/{fname}: {n / 1e6:.1f} MB")


if __name__ == "__main__":
    run(sys.argv[1:] or list(SOURCES))
