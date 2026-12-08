"""Lane sentiment-eu-vintage-1: fetch DG ECFIN's monthly survey press releases (stdlib only).

The releases are the Commission's own as-published record: each monthly release has a table
"Monthly survey of consumers (s.a.)" with every country's seasonally adjusted question balances
(and, until 2018, the consumer confidence indicator) for the last 12 months as published that day.

Hosts (robots.txt read 2026-12-08, copies under `<cache>/sentiment-eu-vintage-1/2026-12-08/robots/`;
no agent named, the paths used are not disallowed; content CC BY 4.0, Commission legal notice):
- `ec.europa.eu`: the 2002-2015 archive index
  `/economy_finance/db_indicators/surveys/archive_publications/index_en.htm` and its files under
  `/economy_finance/db_indicators/surveys/documents/<year>/`; the 2016 Jan-Sep files sit in the same
  folder (`esi_2016_MM_en.pdf`), linked from neither index.
- `economy-finance.ec.europa.eu`: the 2016-10.. press-release page
  `/economic-forecast-and-surveys/business-and-consumer-surveys/download-business-and-consumer-survey-data/press-releases_en`
  and its `/document/download/...` links. This host answered HTTP 429 at a 2.5 s spacing, so it is
  fetched at >= 20 s spacing and a 429 waits 180 s (at most twice) before the file is left missing.

    python3 -I research/lib/sentimentvint1_fetch.py [OUT_DIR]
"""

from __future__ import annotations

import datetime as dt
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (compatible; research script)"
OLD = "https://ec.europa.eu"
NEW = "https://economy-finance.ec.europa.eu"
ARCHIVE = OLD + "/economy_finance/db_indicators/surveys/archive_publications/index_en.htm"
PRESS = (
    NEW + "/economic-forecast-and-surveys/business-and-consumer-surveys/"
    "download-business-and-consumer-survey-data/press-releases_en"
)
DELAY = {OLD: 3.0, NEW: 20.0}
FIRST, LAST = (2005, 12), (2025, 1)  # release months wanted (gate dose months 2006-01..2024-12)


def _get(url: str) -> tuple[int, bytes]:  # pragma: no cover - network
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, b""
    except (urllib.error.URLError, TimeoutError):
        return 0, b""


def _month(name: str) -> tuple[int, int] | None:
    """Release month from a file name: bcs0106_en (MMYY), esi_2014_06_en, full_bcs_2020_06_en."""
    m = re.search(r"(20\d\d)_(\d\d)", name)
    if m:
        return int(m.group(1)), int(m.group(2))
    m = re.match(r"bcs(\d\d)(\d\d)_en", name)
    if m:
        return 2000 + int(m.group(2)), int(m.group(1))
    return None


# preference among a month's files: the one with the consumer table
_RANK = ("statistical_annex", "full_bcs", "bcs", "esi", "economic_sentiment_indicator")


def _rank(name: str) -> int:
    for i, k in enumerate(_RANK):
        if name.startswith(k) or k in name:
            return i
    return 99


def archive_links(page: str) -> dict[tuple[int, int], str]:
    out: dict[tuple[int, int], tuple[int, str]] = {}
    for h in re.findall(r'href="([^"]+\.pdf)"', page):
        n = h.rsplit("/", 1)[-1]
        if not re.match(r"(bcs|esi)", n):
            continue
        ym = _month(n)
        if ym and (ym not in out or _rank(n) < out[ym][0]):
            out[ym] = (_rank(n), OLD + h if h.startswith("/") else h)
    return {k: v for k, (_, v) in out.items()}


def press_links(page: str) -> dict[tuple[int, int], str]:
    out: dict[tuple[int, int], tuple[int, str]] = {}
    for h in re.findall(r'href="([^"]+filename=[^"]+)"', page):
        h = html.unescape(h)
        n = h.split("filename=", 1)[1]
        if re.match(r"(fcci|flash|Flash|bci|business_climate|corrigendum)", n):
            continue
        ym = _month(n)
        if ym and (ym not in out or _rank(n) < out[ym][0]):
            out[ym] = (_rank(n), NEW + h if h.startswith("/") else h)
    return {k: v for k, (_, v) in out.items()}


class Fetch:  # pragma: no cover - network
    def __init__(self, out: Path) -> None:
        self.out = out
        self.last: dict[str, float] = {}

    def get(self, url: str, rel: str) -> bytes | None:
        path = self.out / rel
        if path.exists():
            return path.read_bytes()
        host = OLD if url.startswith(OLD) else NEW
        for attempt in range(3):
            wait = self.last.get(host, 0.0) + DELAY[host] - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            status, data = _get(url)
            self.last[host] = time.monotonic()
            if status == 429 and attempt < 2:
                print(f"429, waiting 180 s: {rel}", flush=True)
                time.sleep(180)
                continue
            break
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
        with (self.out / "manifest.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        print(f"OK {len(data):>9} {rel}", flush=True)
        return data


# a month whose first-ranked link is not the table file (checked by page count): the other link,
# stored under releases-alt/ (the first file is kept, never deleted)
ALT = {
    (2024, 5): NEW + "/document/download/5d90af81-10d7-4ecb-8bff-4077f3a1444d_en"
    "?filename=bcs_2024_05_statistical_annex_en_0.pdf",
}


def main(argv: list[str]) -> None:  # pragma: no cover - network
    out = (
        Path(argv[1])
        if len(argv) > 1
        else Path.home() / "data/grimstrade/sentiment-eu-vintage-1/2026-12-08"
    )
    f = Fetch(out)
    a = f.get(ARCHIVE, "pages/archive_index.html")
    p = f.get(PRESS, "pages/press-releases.html")
    links = archive_links((a or b"").decode("utf-8", "replace"))
    for mo in range(1, 10):  # 2016-01..09: same folder, linked from neither index
        links.setdefault(
            (2016, mo),
            f"{OLD}/economy_finance/db_indicators/surveys/documents/2016/esi_2016_{mo:02d}_en.pdf",
        )
    for k, v in press_links((p or b"").decode("utf-8", "replace")).items():
        links.setdefault(k, v)
    want = [
        (y, m)
        for y in range(FIRST[0], LAST[0] + 1)
        for m in range(1, 13)
        if FIRST <= (y, m) <= LAST
    ]
    plan = {ym: links[ym] for ym in want if ym in links}
    print(f"releases found {len(plan)} of {len(want)}; none for: "
          + ", ".join(f"{y}-{m:02d}" for y, m in want if (y, m) not in plan), flush=True)  # noqa: E501  # fmt: skip
    (out / "plan.json").write_text(
        json.dumps({f"{y}-{m:02d}": u for (y, m), u in sorted(plan.items())}, indent=0)
    )
    for (y, m), url in ALT.items():
        f.get(url, f"releases-alt/{y}-{m:02d}.pdf")
    # the old host first (fast), the rate-limited host after
    for (y, m), url in sorted(plan.items(), key=lambda kv: (not kv[1].startswith(OLD), kv[0])):
        f.get(url, f"releases/{y}-{m:02d}.pdf")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
