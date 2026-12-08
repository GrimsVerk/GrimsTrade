"""Lane inputs-wide-1: cache small samples of open non-price sources with a long real-time history.

Survey lane only: no statistic, no gate. Every host's robots.txt was read before the first data
request and its terms are quoted in `research/inputs-wide-1.md`. Files land outside the repo
(default `~/data/grimstrade/inputs-wide-1/<date>/`) and are never committed. Each fetched file gets
one line in `manifest.jsonl` (url, path, bytes, sha256, UTC time). Existing files are skipped, so a
rerun only fills gaps. At least 2.5 s between requests; generic User-Agent, no contact address.

    python3 -I research/lib/inputswide1_fetch.py [OUT_DIR] [--ropa]

Sources (all free, no account; terms in the record):
- Dallas Fed Real-Time Historical Database for the OECD (Fernandez, Koenig, Nikolsko-Rzhevskyy
  2011): money supply and industrial production as printed in OECD Main Economic Indicators,
  26 countries, vintages 1962-1998.
- Philadelphia Fed Manufacturing Business Outlook Survey, all series, May 1968 on.
- Bank of Japan Tankan flat file (`co.zip`) and its format page.
- European Commission (DG ECFIN) Business and Consumer Surveys: main indicators (SA) and all
  surveys, totals (NSA).
- Richmond Fed / Duke CFO Survey, current and historical data.
- Federal Reserve Board FOMC historical-material year pages 1967-1992; with `--ropa`, every
  Record of Policy Actions PDF linked from them.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

AGENT = "grimstrade-research/0.1"
DELAY_S = 2.5
SNAP = "2026-12-08"
DEFAULT_OUT = Path.home() / "data" / "grimstrade" / "inputs-wide-1" / SNAP

DALLAS = "https://www.dallasfed.org"
DALLAS_COUNTRIES = (
    "australia",
    "austria",
    "belgium",
    "canada",
    "denmark",
    "finland",
    "france",
    "germany",
    "greece",
    "iceland",
    "ireland",
    "italy",
    "japan",
    "korea",
    "luxembourg",
    "mexico",
    "netherlands",
    "newzealand",
    "norway",
    "portugal",
    "spain",
    "sweden",
    "switzerland",
    "turkey",
    "uk",
    "us",
)
DALLAS_VARS = ("moneySup", "indProd")

ECFIN = (
    "https://ec.europa.eu/economy_finance/db_indicators/surveys/documents/series/nace2_ecfin_2611/"
)
FED = "https://www.federalreserve.gov"

FIXED: tuple[tuple[str, str], ...] = (
    (
        f"{DALLAS}/~/media/documents/research/international/wpapers/2011/0096.pdf",
        "dallasfed-oecd/doc/0096.pdf",
    ),
    (
        "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/MBOS/"
        "Historical-Data/Data-Series/bos_history.csv",
        "philly-mbos/bos_history.csv",
    ),
    ("https://www.stat-search.boj.or.jp/info/co.zip", "boj-tankan/co.zip"),
    (
        "https://www.stat-search.boj.or.jp/info/tankan_format_en.html",
        "boj-tankan/tankan_format_en.html",
    ),
    (ECFIN + "main_indicators_sa_nace2.zip", "ecfin-bcs/main_indicators_sa_nace2.zip"),
    (ECFIN + "all_surveys_total_nsa_nace2.zip", "ecfin-bcs/all_surveys_total_nsa_nace2.zip"),
    (
        "https://www.richmondfed.org/-/media/RichmondFedOrg/research/national_economy/"
        "cfo_survey/current_historical_cfo_data.xlsx",
        "richmond-cfo/current_historical_cfo_data.xlsx",
    ),
)


def _get(url: str) -> tuple[int, bytes]:  # pragma: no cover - network
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


class Fetcher:
    """Polite fetcher: skip existing files, sleep between requests, log every file."""

    def __init__(self, out: Path) -> None:
        self.out = out
        self.manifest = out / "manifest.jsonl"
        self.last = 0.0

    def fetch(self, url: str, rel: str) -> bytes | None:  # pragma: no cover - network
        path = self.out / rel
        if path.exists():
            return path.read_bytes()
        wait = self.last + DELAY_S - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        status, data = _get(url)
        self.last = time.monotonic()
        if status != 200 or not data:
            print(f"MISS {status} {url}", flush=True)
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        row = {
            "url": url,
            "path": rel,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "fetched_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        with self.manifest.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(f"OK {len(data):>9} {rel}", flush=True)
        return data


def dallas_links(page: bytes) -> list[str]:
    """Spreadsheet links on a Dallas Fed OECD country page."""
    return re.findall(r'href="([^"]+\.xls)"', page.decode("utf-8", "replace"), flags=re.I)


def ropa_links(page: bytes) -> list[str]:
    """Record of Policy Actions PDF links on a Board FOMC historical year page."""
    found = re.findall(
        r'href="(/monetarypolicy/files/fomcropa\d{8}\.pdf)"', page.decode("utf-8", "replace")
    )
    return sorted(set(found))


def main(argv: list[str]) -> None:  # pragma: no cover - network
    args = [a for a in argv if not a.startswith("--")]
    out = Path(args[0]).expanduser() if args else DEFAULT_OUT
    out.mkdir(parents=True, exist_ok=True)
    f = Fetcher(out)
    for url, rel in FIXED:
        f.fetch(url, rel)
    for c in DALLAS_COUNTRIES:
        page = f.fetch(
            f"{DALLAS}/research/international/oecd/{c}", f"dallasfed-oecd/pages/{c}.html"
        )
        if page is None:
            continue
        for link in dallas_links(page):
            name = link.rsplit("/", 1)[-1]
            if any(v.lower() in name.lower() for v in DALLAS_VARS):
                f.fetch(DALLAS + link, f"dallasfed-oecd/{c}/{name}")
    for year in range(1967, 1993):
        page = f.fetch(
            f"{FED}/monetarypolicy/fomchistorical{year}.htm",
            f"fed-fomc-historical/pages/{year}.htm",
        )
        if page is None or "--ropa" not in argv:
            continue
        for link in ropa_links(page):
            f.fetch(FED + link, f"fed-fomc-historical/ropa/{link.rsplit('/', 1)[-1]}")


if __name__ == "__main__":
    main(sys.argv[1:])
