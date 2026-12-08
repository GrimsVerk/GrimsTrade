"""Federal Reserve Board H.15 (Selected Interest Rates) from the Board's own release file.

The primary source for the Treasury yields and money-market rates lanes used to take from FRED
(`DGS10`, `DGS2`, `DTB3`, `DFF`, ...; fred-exit-1, DECISIONS 2026-12-08). One zip,
`releases/h15/data/FRB_h15_xml.zip` (about 4 MB), holds every H.15 series since 1954 as SDMX XML.
www.federalreserve.gov has no robots.txt (404, read 2026-12-08); the Board's site policy
(https://www.federalreserve.gov/disclaimer.htm): "Unless otherwise indicated, information on
Board's website is in the public domain and may be copied and distributed without permission.
Please cite to the Board as the source of the information." Not FRED, not the Data Download
Program (whose packages end 2027-03-31; eng-runner-1).

    uv run python research/lib/fedh15.py fetch     # once per snapshot date (write-once)

`FRED_TO_H15` maps the FRED ids to the Board's series names (the FRED series notes name H.15 as
their source; the equality is checked on the cached copies in `research/fred-exit-1.md`).
"""

from __future__ import annotations

import io
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable
from datetime import date
from pathlib import Path

URL = "https://www.federalreserve.gov/releases/h15/data/FRB_h15_xml.zip"
DIR = "fed-h15"  # cache folder: fed-h15/<YYYY-MM-DD>/FRB_h15_xml.zip
NAME = "FRB_h15_xml.zip"
UA = "research-script"  # generic, no contact

# FRED id -> H.15 series name (percent; `.B` business days, `.D` every day, `.M` monthly average).
# The release dates a monthly value on its month's last day; `load` re-dates it to the first, as
# FRED does.
FRED_TO_H15 = {
    "DGS1": "RIFLGFCY01_N.B",
    "DGS2": "RIFLGFCY02_N.B",
    "DGS3MO": "RIFLGFCM03_N.B",
    "DGS5": "RIFLGFCY05_N.B",
    "DGS7": "RIFLGFCY07_N.B",
    "DGS10": "RIFLGFCY10_N.B",
    "DGS20": "RIFLGFCY20_N.B",
    "DGS30": "RIFLGFCY30_N.B",
    "DTB3": "RIFSGFSM03_N.B",
    "DFF": "RIFSPFF_N.D",  # every calendar day, as FRED's DFF
    # monthly averages
    "GS1": "RIFLGFCY01_N.M",
    "GS2": "RIFLGFCY02_N.M",
    "GS5": "RIFLGFCY05_N.M",
    "GS7": "RIFLGFCY07_N.M",
    "GS10": "RIFLGFCY10_N.M",
    "GS20": "RIFLGFCY20_N.M",
    "GS30": "RIFLGFCY30_N.M",
    "TB3MS": "RIFSGFSM03_N.M",
}


def parse(body: bytes, series: Iterable[str]) -> dict[str, dict[date, float]]:
    """{series name: {day: value}} for the named H.15 series in the release zip's `*_data.xml`.
    Only observations with status "A" (available) count; "ND" (no data, a holiday) is skipped.
    Raises ValueError if the body is not such a zip or a named series is missing."""
    want = set(series)
    try:
        z = zipfile.ZipFile(io.BytesIO(body))
    except zipfile.BadZipFile as e:
        raise ValueError(f"h15: not a zip file ({body[:40]!r})") from e
    names = [n for n in z.namelist() if n.lower().endswith("_data.xml")]
    if not names:
        raise ValueError(f"h15: no *_data.xml in the zip ({z.namelist()})")
    out: dict[str, dict[date, float]] = {}
    current: str | None = None
    with z.open(names[0]) as f:
        for event, el in ET.iterparse(f, events=("start", "end")):
            tag = el.tag.rsplit("}", 1)[-1]
            if tag == "Series":
                if event == "start":
                    name = el.get("SERIES_NAME", "")
                    current = name if name in want else None
                    if current is not None:
                        out[current] = {}
                else:
                    current = None
                    el.clear()
            elif tag == "Obs" and event == "end":
                if current is not None and el.get("OBS_STATUS") == "A":
                    day = date.fromisoformat(el.get("TIME_PERIOD", ""))
                    out[current][day] = float(el.get("OBS_VALUE", ""))
                el.clear()
    missing = want - set(out)
    if missing:
        raise ValueError(f"h15: series {sorted(missing)} not in {names[0]}")
    return out


def load(root: Path, snap: str, fred_ids: Iterable[str]) -> dict[str, dict[date, float]]:
    """{FRED id: {day: value}} from the cached release zip `fed-h15/<snap>/`, keyed by the FRED
    ids a lane used to read (so a loader swap is one line)."""
    ids = list(fred_ids)
    body = (root / DIR / snap / NAME).read_bytes()
    by_name = parse(body, [FRED_TO_H15[i] for i in ids])
    out: dict[str, dict[date, float]] = {}
    for i in ids:
        s = by_name[FRED_TO_H15[i]]
        out[i] = {d.replace(day=1): v for d, v in s.items()} if FRED_TO_H15[i].endswith(".M") else s
    return out


def fetch(snap: str) -> None:  # pragma: no cover - network
    import urllib.request

    from grimstrade.cache import cache_root, write_once

    root = cache_root()
    rel = f"{DIR}/{snap}/{NAME}"
    if (root / rel).exists():
        print("already there:", rel)
        return
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        body: bytes = r.read()
    parse(body, ["RIFLGFCY10_N.B"])  # refuse to store something that is not the release file
    write_once(root, rel, body, URL)
    print(rel, len(body))


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:2] == ["fetch"]:
        fetch(sys.argv[2] if len(sys.argv) > 2 else date.today().isoformat())
