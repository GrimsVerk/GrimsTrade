"""bond-resource-1: publisher A's (OECD, P12) monthly interest rates from a hand-downloaded file.

Record `research/bond-resource-1.md`. The bond family (W63, W66, W70, W74, W76, W78, R76) read
publisher A's monthly ten-year yields (MEI `IRLTLT01`), three-month interbank rates
(`IR3TIB01`) and call-money rates (`IRSTCI01`) from P8's 2025-11-10 vintage
(`long_x_build.p8v`), which the CoS ruling of 2026-12-09 08:55 allows only for reproduction.
Publisher A is open with attribution (cite: OECD, Main Economic Indicators / financial market
statistics, OECD Data Explorer, accessed <date>), but its downloads are by hand only (CoS
2026-12-08 11:42): the file is one SDMX-CSV export of the OECD short-term economic statistics
dataflow `OECD.SDD.STES,DSD_STES@DF_FINMARK` (monthly; measures IRLT, IR3TIB, IRSTCI), saved by
a person in `<cache root>/<snaps.BOND_RES1_FINMARK_PIN>/`. Never committed.

`load_open()` parses every `*.csv` in that folder into {series label: series} (the public
labels `snaps.p8_label` gives, e.g. `snaps.PUBA_LONG` for a country; dated the first of the
month, percent a year, as P8 had them). `SWITCHED` names the labels that `long_x_build.p8v` reads
from the open copy instead of the P8 copy: an id enters it only after `bondres1_check.py` showed
that every gate reading it reproduces its recorded t to 1e-10 on the open copy (card, step 4).
Empty until the file has landed and the check has passed.
"""

from __future__ import annotations

import csv
import io
import sys
from datetime import date
from functools import cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from snaps import BOND_RES1_FINMARK_PIN, PUBA_3M, PUBA_CALL, PUBA_LONG, p8_label  # noqa: E402

Series = list[tuple[date, float]]

# series key (MEI subject) -> publisher A measure code in DF_FINMARK
MEASURES = {PUBA_LONG: "IRLT", PUBA_3M: "IR3TIB", PUBA_CALL: "IRSTCI"}
# two-letter country code (as the labels carry it) -> publisher A reference area
AREAS = {
    "AU": "AUS",
    "CA": "CAN",
    "CH": "CHE",
    "DE": "DEU",
    "GB": "GBR",
    "JP": "JPN",
    "NO": "NOR",
    "NZ": "NZL",
    "SE": "SWE",
    "US": "USA",
    "EZ": "EA20",
}
# the markets the bond family's gates read (inflmemxc1.WITH_US; wide47 PANEL + PAR)
BOND_FAMILY = ("CA", "CH", "DE", "GB", "JP", "NO", "SE", "US")

# labels read from the open copy by `long_x_build.p8v`, with the last month kept (the P8 copy's
# last observation, so a switched loader gives the gates no later point). Filled only after the
# check passes (research/bond-resource-1.md, section 5).
SWITCHED: dict[str, date] = {}


def label(key: str, cc: str) -> str:
    """The public label of series `key` (a `MEASURES` key) for country `cc`."""
    return p8_label(key, cc)


_KEY = {(m, AREAS[cc]): label(k, cc) for k, m in MEASURES.items() for cc in AREAS}
_OTHER_DIMS = ("UNIT_MEASURE", "ACTIVITY", "ADJUSTMENT", "TRANSFORMATION")


def _period(s: str) -> date:
    s = s.strip()
    if len(s) == 7 and s[4] == "-":
        return date(int(s[:4]), int(s[5:]), 1)
    if len(s) == 8 and s[4:6] == "-M":  # 2025-M01
        return date(int(s[:4]), int(s[6:]), 1)
    raise ValueError(f"not a monthly period: {s!r}")


def parse_sdmx_csv(text: str) -> dict[str, Series]:
    """{series label: [(first of month, value)]} from one SDMX-CSV export (plain or 'with
    labels': the code columns are found by name). Keeps FREQ M and the three measures for the
    areas in AREAS; blank values are dropped. Raises when one label appears under two different
    series keys or with two values for one month (an export with several units or adjustments
    must be filtered)."""
    rows = csv.reader(io.StringIO(text.lstrip("﻿")))
    head = next(rows)
    col = {h: i for i, h in enumerate(head)}
    need = ("REF_AREA", "FREQ", "MEASURE", "TIME_PERIOD", "OBS_VALUE")
    miss = [h for h in need if h not in col]
    if miss:
        raise ValueError(f"not an SDMX-CSV export, missing columns {miss}")
    other = [h for h in _OTHER_DIMS if h in col]
    out: dict[str, dict[date, float]] = {}
    keyof: dict[str, tuple[str, ...]] = {}
    for r in rows:
        if len(r) < len(head):
            continue
        if r[col["FREQ"]] != "M":
            continue
        sid = _KEY.get((r[col["MEASURE"]], r[col["REF_AREA"]]))
        if sid is None:
            continue
        rest = tuple(r[col[h]] for h in other)
        if keyof.setdefault(sid, rest) != rest:
            raise ValueError(f"{sid}: two series keys {keyof[sid]} and {rest}; filter the export")
        v = r[col["OBS_VALUE"]].strip()
        if v in ("", "NaN", "."):
            continue
        d = _period(r[col["TIME_PERIOD"]])
        x = float(v)
        s = out.setdefault(sid, {})
        if d in s and s[d] != x:
            raise ValueError(f"{sid}: two values for {d}")
        s[d] = x
    return {k: sorted(v.items()) for k, v in out.items()}


def open_dir(root: Path) -> Path:
    return root / BOND_RES1_FINMARK_PIN


@cache
def load_open(root: Path) -> dict[str, Series]:
    """Every label in the hand-downloaded files (later files may add labels, never change one)."""
    d = open_dir(root)
    files = sorted(d.glob("*.csv")) if d.is_dir() else []
    if not files:
        raise FileNotFoundError(
            f"publisher A hand download not on disk: {d} (CoS item, research/bond-resource-1.md)"
        )
    out: dict[str, Series] = {}
    for f in files:
        for sid, s in parse_sdmx_csv(f.read_text(encoding="utf-8")).items():
            if sid in out and out[sid] != s:
                raise ValueError(f"{sid}: differs between the files of {d}")
            out[sid] = s
    return out


def open_series(sid: str, root: Path, last: date | None = None) -> Series:
    s = load_open(root).get(sid)
    if s is None:
        raise KeyError(f"{sid}: not in the publisher A hand download ({open_dir(root)})")
    return [(d, v) for d, v in s if last is None or d <= last]


def switched(sid: str) -> bool:
    return sid in SWITCHED
