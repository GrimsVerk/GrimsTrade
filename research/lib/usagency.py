"""DOL claims, Census starts/permits, EIA WTI spot from their publishers (p8-resource-1).

Replaces the P8 copies of five public-domain US series, keyed by the old P8 id; files are
cached under `<cache_root>/<folder>/<snap>/`:

- ETA 539 initial claims SA, ETA 539 initial claims NSA: Labor Department, Employment and Training
Administration (ETA 539 national
  weekly claims). `dol-eta/<snap>/claims-us.xml`, from a POST of
  `level=us&strtdate=1967&enddate=<year>&filetype=xml` to
  https://oui.doleta.gov/unemploy/wkclaims/report.asp (the national form on
  https://oui.doleta.gov/unemploy/claims.asp).
- Census NRC starts total SAAR: Census Bureau, New Residential Construction, starts.
  `census-nrc/<snap>/starts_cust.xlsx`, https://www.census.gov/construction/nrc/xls/starts_cust.xlsx
- Census NRC permits total SAAR: Census Bureau, New Residential Construction, permits.
  `census-nrc/<snap>/permits_cust.xlsx`,
  https://www.census.gov/construction/nrc/xls/permits_cust.xlsx
- EIA RWTC: Energy Information Administration, RWTC (Cushing WTI spot, daily).
  `eia/<snap>/RWTCd.xls`, https://www.eia.gov/dnav/pet/hist_xls/RWTCd.xls

robots.txt (read 2026-12-08, generic User-Agent): oui.doleta.gov serves an empty robots.txt (200,
no rule); www.census.gov disallows only search results, /cgi-bin/, /libs/, /tmp/, /etc/ and one
/about/ path (Crawl-delay only for named bots); www.eia.gov allows / and disallows /archive/,
/cfapps/, /dailyrpt, /global/, /reports/, /rss, /scripts and similar, not /dnav/. www.dol.gov and
www.doleta.gov answer 403 to scripts (robots.txt included), so they are not used.

Terms (read 2026-12-08):
- EIA, https://www.eia.gov/about/copyrights_reuse.php: "U.S. government publications are in the
  public domain and are not subject to copyright protection. You may use and/or distribute any of
  our data, files, databases, reports, graphs, charts, and other information products ..."; cite
  "Source: U.S. Energy Information Administration (<publication date>)".
- Census, https://www.census.gov/about/policies/citation.html ("Public-Use Statement"): "Data
  users who create their own estimates using data from disseminated tables and other data should
  cite the Census Bureau as the source of the original data only." Census tables are works of the
  US Government (17 U.S.C. 105: no copyright).
- DOL ETA: the Department's own policy page is on www.dol.gov, which refuses scripts (403); the
  claims tables are works of the US Government (17 U.S.C. 105: no copyright). Cite "U.S.
  Department of Labor, Employment and Training Administration".

Units, as P8: claims in persons (number), week ending Saturday; Census NRC starts total SAAR and
Census NRC permits total SAAR thousands of
units, seasonally adjusted annual rate, dated the first of the month; EIA RWTC dollars per
barrel, business days.

    uv run python research/lib/usagency.py fetch     # write-once, today's snapshot
"""

from __future__ import annotations

import sys
import time
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import long_x  # noqa: E402

UA = "research-script"  # generic, no contact
DOL_URL = "https://oui.doleta.gov/unemploy/wkclaims/report.asp"
CENSUS_URL = "https://www.census.gov/construction/nrc/xls/{name}"
EIA_URL = "https://www.eia.gov/dnav/pet/hist_xls/RWTCd.xls"

# P8 id -> (cache folder, file name)
FILES = {
    "ETA 539 initial claims SA": ("dol-eta", "claims-us.xml"),
    "ETA 539 initial claims NSA": ("dol-eta", "claims-us.xml"),
    "Census NRC starts total SAAR": ("census-nrc", "starts_cust.xlsx"),
    "Census NRC permits total SAAR": ("census-nrc", "permits_cust.xlsx"),
    "EIA RWTC": ("eia", "RWTCd.xls"),
}
CENSUS_SHEET = {
    "Census NRC starts total SAAR": "Seasonally Adjusted",
    "Census NRC permits total SAAR": "Seasonally Adjusted",
}  # annual rate


def _num(text: str | None) -> float | None:
    """A number, or None for blanks and the tables' flags such as "(NA)", "(S)", "(X)"."""
    t = (text or "").replace(",", "").replace("\xa0", "").strip()
    try:
        return float(t) if t else None
    except ValueError:
        return None


def parse_dol(body: bytes, seasonal: bool) -> dict[date, float]:
    """{week ending (Saturday): initial claims} from the ETA 539 national XML report.
    `seasonal` True -> seasonally adjusted (ETA 539 initial claims SA), False -> not adjusted
    (ETA 539 initial claims NSA)."""
    root = ET.fromstring(body)
    if not root.tag.startswith("r539cyNational"):
        raise ValueError(f"dol: not the national ETA 539 report ({root.tag})")
    key = "SA" if seasonal else "NSA"
    out: dict[date, float] = {}
    for w in root.iter("week"):
        d = datetime.strptime(w.findtext("weekEnded", ""), "%m/%d/%Y").date()
        ic = w.find("InitialClaims")
        v = _num(ic.findtext(key) if ic is not None else None)
        if v is not None:
            out[d] = v
    if not out:
        raise ValueError("dol: no weeks")
    return out


def parse_census(rows: list[list[str]]) -> dict[date, float]:
    """{first of month: total units} from a New Residential Construction sheet: rows whose first
    cell is an Excel date serial (or an ISO date) and second cell the total."""
    out: dict[date, float] = {}
    for r in rows:
        if len(r) < 2 or not r[0] or not r[1]:
            continue
        try:
            serial = float(r[0])
        except ValueError:
            continue
        if not 20000 < serial < 80000:  # an Excel date serial (1954 .. 2119)
            continue
        d = date(1899, 12, 30) + timedelta(days=int(serial))
        v = _num(r[1])
        if v is not None:
            if d.replace(day=1) in out:
                raise ValueError(f"census: two rows for {d:%Y-%m}")
            out[d.replace(day=1)] = v
    if not out:
        raise ValueError("census: no monthly rows")
    return out


def parse_eia(body: bytes) -> dict[date, float]:
    """{day: dollars per barrel} from EIA's RWTCd.xls, sheet "Data 1" (date serial, value)."""
    import xlrd

    book = xlrd.open_workbook(file_contents=body)
    sh = book.sheet_by_name("Data 1")
    out: dict[date, float] = {}
    for i in range(sh.nrows):
        a, b = sh.cell(i, 0), sh.cell(i, 1)
        if a.ctype == xlrd.XL_CELL_DATE and b.ctype == xlrd.XL_CELL_NUMBER:
            d = xlrd.xldate_as_datetime(a.value, book.datemode).date()
            out[d] = float(b.value)
    if not out:
        raise ValueError("eia: no daily rows")
    return out


def path(root: Path, snap: str, p8_id: str) -> Path:
    folder, name = FILES[p8_id]
    return root / folder / snap / name


def load(root: Path, snap: str, p8_id: str) -> dict[date, float]:
    """{date: value} for one old P8 id from the cached primary file of snapshot `snap`."""
    p = path(root, snap, p8_id)
    if p8_id in ("ETA 539 initial claims SA", "ETA 539 initial claims NSA"):
        return parse_dol(p.read_bytes(), seasonal=p8_id == "ETA 539 initial claims SA")
    if p8_id in CENSUS_SHEET:
        return parse_census(long_x.xlsx_rows(p, CENSUS_SHEET[p8_id]))
    if p8_id == "EIA RWTC":
        return parse_eia(p.read_bytes())
    raise KeyError(p8_id)


def fetch(snap: str) -> None:  # pragma: no cover - network
    import urllib.parse
    import urllib.request

    from grimstrade.cache import cache_root, write_once

    root = cache_root()
    year = date.fromisoformat(snap).year
    form = {"level": "us", "final_yr": str(year + 1), "strtdate": "1967", "enddate": str(year)}
    form["filetype"] = "xml"
    jobs: list[tuple[str, str, bytes | None]] = [
        ("ETA 539 initial claims SA", DOL_URL, urllib.parse.urlencode(form).encode()),
        ("Census NRC starts total SAAR", CENSUS_URL.format(name="starts_cust.xlsx"), None),
        ("Census NRC permits total SAAR", CENSUS_URL.format(name="permits_cust.xlsx"), None),
        ("EIA RWTC", EIA_URL, None),
    ]
    for fid, url, data in jobs:
        p = path(root, snap, fid)
        if p.exists():
            print("already there:", p.relative_to(root))
            continue
        req = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=300) as r:
            body: bytes = r.read()
        src = url if data is None else f"{url} (POST {data.decode()})"
        write_once(root, str(p.relative_to(root)), body, src)
        print(p.relative_to(root), len(body))
        time.sleep(3)


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:2] == ["fetch"]:
        fetch(sys.argv[2] if len(sys.argv) > 2 else date.today().isoformat())
