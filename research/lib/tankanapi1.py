"""Fetch the Bank of Japan TANKAN history through the BOJ Time-Series Data Search API.

Source test and terms: `research/tankan-api-1.md` (the API's "Notice Regarding the Use of the API
Service" and the API manual, read 2026-12-08; robots.txt on the host is a 404, no rule). The API
needs no key or account. Credit: "This service uses the API provided by the "Bank of Japan
Time-Series Data Search." The Bank of Japan does not guarantee the content of the service."
Source: Bank of Japan.

Files land in `<cache_root>/tankan-api-1/2026-12-08/` (`terms/`, `meta/`, `data/`) with one
`manifest.jsonl` line per file (path, url, bytes, sha256, UTC time). Requests already in the
manifest are skipped, so a rerun only fills gaps. Generic User-Agent, no contact address, gzip
accepted (the manual asks for it), at least `DELAY` seconds between requests (the manual states no
number; "Excessive access frequency may result in a restriction of access").

Structure only: `summary` prints series counts, start and end periods and missing counts, never a
data value. Raw files are never committed (OWNER DATA RULE 2). Never run by tests.

Run (from the repo root):
    python -I research/lib/tankanapi1.py manifest-existing   # register hand-fetched terms pages
    python -I research/lib/tankanapi1.py extras              # release archive, break files
    python -I research/lib/tankanapi1.py meta                # /getMetadata for DB CO (one request)
    python -I research/lib/tankanapi1.py select              # pick the business-conditions DI codes
    python -I research/lib/tankanapi1.py data                # /getDataCode for the picked codes
    python -I research/lib/tankanapi1.py summary             # structure table, no values
    python -I research/lib/tankanapi1.py releases            # Summary PDFs around revisions
    python -I research/lib/tankanapi1.py breaks              # basis stored at revisions (flags)
    python -I research/lib/tankanapi1.py release-dates       # release dates, 2004 onward
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
import time
import tomllib
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
USER_AGENT = "grimstrade-research/0.1 (non-commercial research script)"
DELAY = 3.0
SNAP = "2026-12-08"
API = "https://www.stat-search.boj.or.jp/api/v1/"
MAX_CODES = 250  # manual II.4.(1): series codes per /getDataCode request

# Pages read for the source test (fetched by hand with curl before this script existed).
TERMS_PAGES = {
    "robots/www.stat-search.boj.or.jp.txt": "https://www.stat-search.boj.or.jp/robots.txt",
    "robots/www.boj.or.jp.txt": "https://www.boj.or.jp/robots.txt",
    "terms/index_en.html": "https://www.stat-search.boj.or.jp/index_en.html",
    "terms/manual_list_en.html": "https://www.stat-search.boj.or.jp/info/manual_list_en.html",
    "terms/api_notice_en.pdf": "https://www.stat-search.boj.or.jp/info/api_notice_en.pdf",
    "terms/api_manual_en.pdf": "https://www.stat-search.boj.or.jp/info/api_manual_en.pdf",
    "terms/statistics_menu_list_e_tankan.pdf": (
        "https://www.stat-search.boj.or.jp/info/statistics_menu_list_e_tankan.pdf"
    ),
    "terms/nme_aphelp_en.html": "https://www.stat-search.boj.or.jp/info/nme_aphelp_en.html",
    "terms/boj_copyright_en.htm": "https://www.boj.or.jp/en/about/copyright.htm",
    "terms/tankan_explanation_en.htm": "https://www.boj.or.jp/en/statistics/outline/exp/tk/index.htm",
    "terms/tankan_faqtk06.htm": "https://www.boj.or.jp/en/statistics/outline/exp/tk/faqtk06.htm",
    "terms/tankan_extk06.htm": "https://www.boj.or.jp/en/statistics/outline/exp/tk/extk06.htm",
    "terms/tankan_extk06a.pdf": (
        "https://www.boj.or.jp/en/statistics/outline/exp/tk/data/extk06a.pdf"
    ),
    "terms/tankan_stats_index_en.htm": "https://www.boj.or.jp/en/statistics/tk/index.htm",
    "terms/tankan_gaiyo_index_en.htm": "https://www.boj.or.jp/en/statistics/tk/gaiyo/index.htm",
    "terms/tankan_dansa_index_en.htm": "https://www.boj.or.jp/en/statistics/tk/dansa/index.htm",
    "terms/tankan_long_zen_index_en.htm": (
        "https://www.boj.or.jp/en/statistics/tk/long_zen/index.htm"
    ),
    "terms/tankan_long_syu_index_en.htm": (
        "https://www.boj.or.jp/en/statistics/tk/long_syu/index.htm"
    ),
}

# Release archive and break files on www.boj.or.jp (same copyright terms as above).
BOJ = "https://www.boj.or.jp/en/statistics/tk/"
EXTRAS = {
    # Summary archive pages: release dates and first-release Summary files per survey.
    **{
        f"release/gaiyo_{y}_index.htm": f"{BOJ}gaiyo/{y}/index.htm"
        for y in (2001, 2006, 2011, 2016, 2021, 2026)
    },
    # Principal Enterprises Tankan, business-conditions DI, through the December 2003 survey.
    "long/long_syu_cdbf0040.txt": f"{BOJ}long_syu/cdbf0040.txt",
    # "Discontinuity in the Data", judgment-survey DIs (Apr. 2, 2009).
    "long/dansa_tk3a.zip": f"{BOJ}dansa/tk3a.zip",
    # General explanation of the Tankan (November 2001): survey months and timing before 2004.
    "terms/tankan_tkyoko_2001.htm": f"{BOJ}long_syu/tkyoko.htm",
}

# Summary PDFs around each regular sample revision since 2004 (the December survey before and
# the March survey of the revision), to check which basis the API stores for the December survey.
REVISION_YEARS = (2007, 2010, 2015, 2018, 2022, 2024, 2026)


def _summary_url(yy: int, mm: int) -> str:
    year = 2000 + yy
    group = max(g for g in (2001, 2006, 2011, 2016, 2021, 2026) if g <= year)
    return f"{BOJ}gaiyo/{group}/tka{yy:02d}{mm:02d}.pdf"


RELEASES = {
    f"release/tka{yy:02d}{mm:02d}.pdf": _summary_url(yy, mm)
    for y in REVISION_YEARS
    for (yy, mm) in (((y - 1) % 100, 12), (y % 100, 3))
}
# March 2004 (the 2004 redesign): no December 2003 Summary in the online archive; the old-basis
# December 2003 figure comes from the 2009 discontinuity file instead.
RELEASES["release/tka0403.pdf"] = _summary_url(4, 3)


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def base_dir() -> Path:
    return cache_root() / "tankan-api-1" / SNAP


def _manifest() -> Path:
    return base_dir() / "manifest.jsonl"


def _done_urls() -> set[str]:
    m = _manifest()
    if not m.exists():
        return set()
    return {json.loads(line)["url"] for line in m.read_text().splitlines() if line}


def _record(rel: str, url: str, body: bytes, status: int | None = None) -> None:
    row = {
        "path": rel,
        "url": url,
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
    }
    if status is not None:
        row["http_status"] = status
    with _manifest().open("a") as f:
        f.write(json.dumps(row) + "\n")


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=180) as r:
        body: bytes = r.read()
        if r.headers.get("Content-Encoding", "").lower() == "gzip":
            body = gzip.decompress(body)
    return body


def _fetch_to(rel: str, url: str) -> bytes:
    """Fetch url into base/rel unless the manifest has it; return the file's bytes."""
    out = base_dir() / rel
    if url in _done_urls() and out.exists():
        return out.read_bytes()
    out.parent.mkdir(parents=True, exist_ok=True)
    body = _get(url)
    tmp = out.with_suffix(out.suffix + ".part")
    tmp.write_bytes(body)
    tmp.rename(out)
    _record(rel, url, body)
    print(rel, len(body))
    time.sleep(DELAY)
    return body


def manifest_existing() -> None:
    done = _done_urls()
    for rel, url in TERMS_PAGES.items():
        p = base_dir() / rel
        if url in done or not p.exists():
            continue
        status = 404 if rel.startswith("robots/") else 200
        _record(rel, url, p.read_bytes(), status)


def extras() -> None:
    for rel, url in EXTRAS.items():
        _fetch_to(rel, url)


def releases() -> None:
    for rel, url in RELEASES.items():
        _fetch_to(rel, url)


def meta() -> None:
    q = urllib.parse.urlencode({"format": "json", "lang": "en", "db": "CO"})
    _fetch_to("meta/getMetadata_CO_en.json", API + "getMetadata?" + q)


def _meta_rows() -> list[dict[str, Any]]:
    d = json.loads((base_dir() / "meta/getMetadata_CO_en.json").read_text())
    rows = d.get("RESULTSET") or d.get("resultset") or []
    return [r for r in rows if r.get("SERIES_CODE")]


def select() -> None:
    """Pick the business-conditions DI series (actual and forecast), every size and industry.

    Rule fixed before any value is read: series whose English name contains "Business Conditions"
    and "D.I." / "Diffusion index" (not the percentage shares or reporting-company counts).
    Writes meta/selected.json (codes grouped by frequency, with name and recorded start/end).
    """
    rows = _meta_rows()
    pick = []
    for r in rows:
        name = str(r.get("NAME_OF_TIME_SERIES") or "")
        low = name.lower()
        if "business conditions" not in low:
            continue
        if "number of reporting" in low or "percentage share" in low:
            continue
        pick.append(
            {
                "code": r["SERIES_CODE"],
                "name": name,
                "freq": r.get("FREQUENCY"),
                "start": r.get("START_OF_THE_TIME_SERIES"),
                "end": r.get("END_OF_THE_TIME_SERIES"),
                "layer": [r.get(f"LAYER{i}") for i in range(1, 6)],
                "unit": r.get("UNIT"),
                "notes": r.get("NOTES"),
            }
        )
    out = base_dir() / "meta/selected.json"
    out.write_text(json.dumps(pick, indent=1, ensure_ascii=False))
    print(f"{len(pick)} business-conditions series of {len(rows)} in DB CO")


def data() -> None:
    sel = json.loads((base_dir() / "meta/selected.json").read_text())
    by_freq: dict[str, list[str]] = {}
    for s in sel:
        by_freq.setdefault(str(s["freq"]), []).append(s["code"])
    for freq, codes in sorted(by_freq.items()):
        tag = "".join(c for c in freq if c.isalnum())[:12] or "x"
        for i in range(0, len(codes), MAX_CODES):
            chunk = codes[i : i + MAX_CODES]
            pos: int | None = 1
            part = 0
            while pos is not None:
                params = {"format": "json", "lang": "en", "db": "CO", "code": ",".join(chunk)}
                if pos > 1:
                    params["startPosition"] = str(pos)
                url = API + "getDataCode?" + urllib.parse.urlencode(params, safe=",")
                rel = f"data/getDataCode_{tag}_{i // MAX_CODES:03d}_{part:02d}.json"
                body = _fetch_to(rel, url)
                d = json.loads(body)
                nxt = d.get("NEXTPOSITION")
                pos = int(nxt) if nxt not in (None, "", "null") else None
                part += 1


def summary() -> None:
    """Structure only: per series code, first/last period with data and missing count."""
    sel = {s["code"]: s for s in json.loads((base_dir() / "meta/selected.json").read_text())}
    seen: dict[str, dict[str, Any]] = {}
    for f in sorted((base_dir() / "data").glob("getDataCode_*.json")):
        d = json.loads(f.read_text())
        for r in d.get("RESULTSET") or []:
            code = r.get("SERIES_CODE")
            vals = r.get("VALUES") or {}
            dates = vals.get("SURVEY_DATES") or []
            xs = vals.get("VALUES") or []
            have = [dt for dt, x in zip(dates, xs, strict=False) if x is not None]
            seen[code] = {
                "n_periods": len(dates),
                "n_values": len(have),
                "first": have[0] if have else None,
                "last": have[-1] if have else None,
            }
    out = {c: {**sel[c], **seen.get(c, {})} for c in sel}
    (base_dir() / "meta/structure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"{len(seen)} of {len(sel)} selected codes returned data")


def _mfg_row(pdf: Path) -> list[float]:
    """Numbers of the first 'Manufacturing' row on page 1 of a Summary (large enterprises first)."""
    import re
    import subprocess

    txt = subprocess.run(
        ["pdftotext", "-layout", "-f", "1", "-l", "1", str(pdf), "-"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    for line in txt.splitlines():
        if line.startswith("Manufacturing"):
            return [float(x) for x in re.findall(r"-?\d+", line)]
    raise ValueError(f"no Manufacturing row in {pdf}")


def breaks() -> None:
    """Which basis does the API store for the December survey before each sample revision?

    Result 2026-12-08 (research/tankan-api-1.md): the original December release, 2004-2026.

    Large-manufacturer business-conditions DI only. Prints match flags, never a value.
    Dec Summary row: Sept actual, Sept forecast, Dec actual, change, Dec forecast, change.
    March Summary row: Dec actual, Dec forecast (both re-tabulated on the new sample), March
    actual, change, March forecast, change. API: actual dated by survey quarter, forecast by
    target quarter (checked against the March row).
    """
    api: dict[str, dict[int, float | None]] = {}
    for f in sorted((base_dir() / "data").glob("getDataCode_*.json")):
        for r in json.loads(f.read_text()).get("RESULTSET") or []:
            v = r["VALUES"]
            api[r["SERIES_CODE"]] = dict(zip(v["SURVEY_DATES"], v["VALUES"], strict=True))
    act = api["TK99F1000601GCQ01000"]
    fc = api["TK99F1000601GCQ11000"]
    print("year  dec_orig==retab(act,fc)  api==orig(act,fc)  api==retab(act,fc)  march_ok")
    # 2004: the December 2003 Summary is not in the online archive. The 2009 discontinuity file
    # gq601101 (large enterprises; Manufacturing forecast/actual in columns 3/4, forecast dated
    # by target quarter) holds the old basis up to 2003.04 (actual) / 2004.01 (forecast), then a
    # "B" line, then the new basis from 2003.04 (the re-tabulated December 2003). The first
    # occurrence of each date is the old basis (the original December 2003 release).
    gq = base_dir() / "long/dansa_tk3a/gq601101.txt"
    if not gq.exists():
        import zipfile

        with zipfile.ZipFile(base_dir() / "long/dansa_tk3a.zip") as z:
            z.extract("gq601101.txt", gq.parent)
    rows: dict[str, list[str]] = {}
    for line in gq.read_bytes().decode("cp932", "replace").splitlines():
        r = line.split("\t")
        if r[0][:1].isdigit():
            rows.setdefault(r[0], r)  # first occurrence = old basis
    mar04 = _mfg_row(base_dir() / "release/tka0403.pdf")
    o_a, o_f = float(rows["2003.04"][4]), float(rows["2004.01"][3])
    a_a, a_f = act.get(200304), fc.get(200401)
    print(
        2004,
        (o_a == mar04[0], o_f == mar04[1]),
        (a_a == o_a, a_f == o_f),
        (a_a == mar04[0], a_f == mar04[1]),
        act.get(200401) == mar04[2] and fc.get(200402) == mar04[4],
    )
    for y in REVISION_YEARS:
        dec = _mfg_row(base_dir() / f"release/tka{(y - 1) % 100:02d}12.pdf")
        mar = _mfg_row(base_dir() / f"release/tka{y % 100:02d}03.pdf")
        o_a, o_f = dec[2], dec[4]
        r_a, r_f = mar[0], mar[1]
        a_a, a_f = act.get((y - 1) * 100 + 4), fc.get(y * 100 + 1)
        march_ok = act.get(y * 100 + 1) == mar[2] and fc.get(y * 100 + 2) == mar[4]
        print(
            y,
            (o_a == r_a, o_f == r_f),
            (a_a == o_a, a_f == o_f),
            (a_a == r_a, a_f == r_f),
            march_ok,
        )


MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "June": 6, "July": 7,
    "Aug": 8, "Sept": 9, "Oct": 10, "Nov": 11, "Dec": 12,
    "March": 3, "September": 9, "December": 12,
}  # fmt: skip


def release_dates() -> None:
    """Release date of each survey listed in the Summary archive (March 2004 survey onward)."""
    import html
    import re

    rel: dict[str, str] = {}
    pat = re.compile(
        r"(Jan|Feb|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)\.? (\d+), (\d{4}) "
        r"(March|June|September|December) (\d{4}) Survey"
    )
    for y in (2001, 2006, 2011, 2016, 2021, 2026):
        t = (base_dir() / f"release/gaiyo_{y}_index.htm").read_text(errors="replace")
        t = re.sub(r"(?s)<(script|style).*?</\1>", "", t)
        s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
        for m in pat.finditer(s):
            d = f"{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"
            rel[f"{m.group(5)}-{MONTHS[m.group(4)]:02d}"] = d
    out = dict(sorted(rel.items()))
    (base_dir() / "meta/release_dates.json").write_text(json.dumps(out, indent=0))
    print(f"{len(out)} surveys, {min(out)} to {max(out)}")


if __name__ == "__main__":
    cmds = {
        "manifest-existing": manifest_existing,
        "extras": extras,
        "releases": releases,
        "meta": meta,
        "select": select,
        "data": data,
        "summary": summary,
        "breaks": breaks,
        "release-dates": release_dates,
    }
    if len(sys.argv) != 2 or sys.argv[1] not in cmds:
        sys.exit("usage: tankanapi1.py " + "|".join(cmds))
    cmds[sys.argv[1]]()
