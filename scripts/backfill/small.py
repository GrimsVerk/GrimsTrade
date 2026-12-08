"""Backfill the small keyless sources (each a few MB or less) into the local cache.

Whole-history files are saved under a dated folder, `<source>/<YYYY-MM-DD>/<name>`, so a later run
adds a new snapshot instead of editing one. Chunked series (Deribit, GDELT days)
are saved one file per chunk and skipped once present. Resumable: re-run. About 1 request/second.
Sources: docs/data-sources.md sections 2, 4.3, 5, 6. Sizes and paths: docs/data-inventory.md.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit

from grimstrade.cache import cache_root, fetch_file, start_job
from grimstrade.sources import http_get

# Private dataset P8 is retired as a data source (p8-exit-1, DECISIONS 2026-12-08: its terms forbid
# caching). No P8 URL is planned any more; this skip is a second lock. The host is kept as its
# SHA-256 (as in research/lib/p8exit.py) so this public file does not name it.
SKIP_HOST_SHA256 = ("6ca81fe7d7004a608b0072dd0fda98791e436c989ae2339dd488ad89341a746e",)


def _skipped(url: str) -> bool:
    """True if `url`'s host, or a parent domain of it, is a skipped host."""
    labels = (urlsplit(url).hostname or "").lower().rstrip(".").split(".")
    return any(
        hashlib.sha256(".".join(labels[i:]).encode()).hexdigest() in SKIP_HOST_SHA256
        for i in range(len(labels))
    )


TODAY = datetime.now(UTC).date()
NOW = int(time.time())
YAHOO = [
    "^GSPC",
    "^DJI",
    "^IXIC",
    "^RUT",
    "^NYA",
    # P10's indices were listed here; removed 2026-12-08: P10 gets no new downloads (frozen).
    "^IRX",
    "^FVX",
    "^TNX",
    "^TYX",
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
    "BTC-USD",
    "ETH-USD",
    "GC=F",
    "CL=F",
    "DX-Y.NYB",
]
FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FRENCH_FILES = [
    "F-F_Research_Data_Factors_CSV.zip",
    "F-F_Research_Data_Factors_daily_CSV.zip",
    "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",
    "F-F_Momentum_Factor_daily_CSV.zip",
    "F-F_Momentum_Factor_CSV.zip",
    "10_Industry_Portfolios_daily_CSV.zip",
]
BLOCKCHAIN = "hash-rate miners-revenue transaction-fees-usd n-transactions n-unique-addresses"
COINMETRICS = "AdrActCnt,CapMVRVCur,CapMrktCurUSD,HashRate,TxCnt,FeeTotNtv,SplyCur,PriceUSD"


def whole_history() -> list[tuple[str, str]]:
    """(relative path, url) for single-file full histories, saved under today's date."""
    d = TODAY.isoformat()
    out = []
    for t in YAHOO:
        out.append(
            (
                f"yahoo-1d/{d}/{t}.json",
                f"https://query1.finance.yahoo.com/v8/finance/chart/{t}"
                f"?period1=-2208988800&period2={NOW}&interval=1d&events=div,split",
            )
        )
    out += [(f"french/{d}/{f}", FRENCH + f) for f in FRENCH_FILES]
    out.append((f"shiller/{d}/ie_data.xls", "http://www.econ.yale.edu/~shiller/data/ie_data.xls"))
    for y in range(1990, TODAY.year + 1):
        out.append(
            (
                f"treasury/{d}/yield-curve-{y}.csv",
                "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
                f"daily-treasury-rates.csv/{y}/all?type=daily_treasury_yield_curve"
                f"&field_tdr_date_value={y}&page&_format=csv",
            )
        )
    # Real-Time Data Set file names. 2026-11-12 asked for "pcpiqvqd.xlsx" and "ruc_qvmd.xlsx",
    # which the host does not have (its 404 HTML page was saved under those names; kept, not
    # used: NOTE.txt in that folder). CPI is pcpiMvMd.xlsx (fetched as a workbook by
    # dose-rebuild-1, research/lib/doserebuild1.py). The unemployment-rate file is dropped: no
    # page or file on disk shows its current name, and nothing reads it.
    for f in ["routputqvqd.xlsx", "pcpiMvMd.xlsx", "employmvmd.xlsx"]:
        out.append(
            (
                f"philly-rtdsm/{d}/{f}",
                "https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/"
                f"real-time-data/data-files/xlsx/{f}",
            )
        )
    # Private dataset P10's index histories (P10 a-f: implied-volatility indices and the tail-skew
    # index) are held in the
    # cache from 2026-11-12 and get no new downloads (private registry ruling 2026-12-08).
    for c in BLOCKCHAIN.split():
        out.append(
            (
                f"blockchain-com/{d}/{c}.json",
                f"https://api.blockchain.info/charts/{c}?timespan=all&format=json&sampled=false",
            )
        )
    out.append((f"fear-greed/{d}/fng.json", "https://api.alternative.me/fng/?limit=0&format=json"))
    return out


# A saved file must be what its name says: a site may answer a missing file with an HTML error
# page and status 200, which would then sit in the cache as if it were the file.
MAGIC = {
    ".zip": (b"PK\x03\x04",),
    ".xlsx": (b"PK\x03\x04",),
    ".xls": (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1",),  # OLE2 compound file
}


def checked(rel: str, body: bytes) -> bytes:
    """`body` if it starts as a file named `rel` must (zip, xlsx, xls); raises ValueError
    otherwise, before anything is written. Other kinds pass unchecked."""
    for ext, magics in MAGIC.items():
        if rel.lower().endswith(ext) and not body.startswith(magics):
            head = body[:60].decode("ascii", "replace")
            raise ValueError(f"not a {ext} file ({len(body)} bytes, starts {head!r}); not saved")
    return body


def chunked() -> list[tuple[str, str]]:
    """(relative path, url) for series fetched in pieces; each piece is final once saved."""
    out = []
    step = 30 * 86400
    deribit = "https://www.deribit.com/api/v2/public/"
    for cur, first in [("BTC", "2019-04-01"), ("ETH", "2019-04-01")]:
        t = int(datetime.fromisoformat(first).replace(tzinfo=UTC).timestamp())
        t -= t % step
        while t + step + 900 <= NOW:
            a, b = t * 1000, (t + step) * 1000 - 1
            out.append(
                (
                    f"deribit/funding/{cur}-PERPETUAL/{t}.json",
                    f"{deribit}get_funding_rate_history?instrument_name={cur}-PERPETUAL"
                    f"&start_timestamp={a}&end_timestamp={b}",
                )
            )
            if t >= 1614556800:  # DVOL starts 2021-03
                out.append(
                    (
                        f"deribit/dvol/{cur}/{t}.json",
                        f"{deribit}get_volatility_index_data?currency={cur}"
                        f"&start_timestamp={a}&end_timestamp={b}&resolution=3600",
                    )
                )
            t += step
    # GDELT 1.0 daily event files: a 30-day sample, not the whole archive.
    for k in range(2, 32):
        d = TODAY - timedelta(days=k)
        out.append(
            (
                f"gdelt/events/{d:%Y%m%d}.export.CSV.zip",
                f"http://data.gdeltproject.org/events/{d:%Y%m%d}.export.CSV.zip",
            )
        )
    return out


def coinmetrics(root_rel: str) -> list[tuple[str, str]]:
    return [
        (
            root_rel,
            "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc,eth"
            f"&metrics={COINMETRICS}&frequency=1d&start_time=2009-01-01&page_size=10000",
        )
    ]


def main() -> int:
    root = cache_root()
    start_job(root, "small")
    errors = 0
    jobs = whole_history() + chunked()
    # Coin Metrics pages through next_page_url; each page is its own file.
    cm_dir = f"coinmetrics/{TODAY.isoformat()}"
    page, url = 0, coinmetrics("")[0][1]
    while url:
        rel = f"{cm_dir}/page-{page:03d}.json"
        try:
            fetch_file(root, rel, url, http_get)
            url = json.loads((root / rel).read_bytes()).get("next_page_url", "")
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {rel}: {e!r}", flush=True)
            errors += 1
            break
        page += 1
        time.sleep(1)
    for i, (rel, url) in enumerate(jobs):
        if (root / rel).exists() or _skipped(url):
            continue
        try:
            fetch_file(root, rel, url, lambda u, rel=rel: checked(rel, http_get(u)))
        except Exception as e:  # noqa: BLE001
            print(f"FAIL {rel}: {e!r}", flush=True)
            errors += 1
        time.sleep(1)
        if i % 200 == 0:
            print(f"{time.strftime('%H:%M:%S')} {i}/{len(jobs)}", flush=True)
    print(f"DONE errors={errors}", flush=True)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
