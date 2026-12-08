"""Lane sentiment-eu-1: out-of-sample replication of Schmeling (2009) on the years his sample
never saw (card: research/cards/sentiment-eu-1.md, pushed before any number of the test).

Claim (Schmeling 2009, JEF 16(3); working paper Hannover DP 407, 2008, eq. (3), Table 4 A):
a country's consumer confidence predicts LOWER average raw local-currency market returns over
the next k months, pooled with country fixed effects, slopes common, all right-hand-side
variables standardized, controls Psi = annual CPI inflation, annual industrial-production
growth, term spread, dividend yield, detrended (6 months) short rate. Sample 1985-01..2005-12.

Here: the 12 countries whose confidence index he took from DG ECFIN (AT BE DK FI FR DE IE IT
NL ES SE UK), French's international country files (value-weighted Mkt, local currency, as his
footnote 7), Eurostat controls; gating dose months 2006-01 .. (2025-12 - k).

Only cached files are read; no network. Inputs (all open):
  <cache>/sentiment-eu-1/2026-12-08/ecfin/consumer_total_sa_nace2.zip   (DG ECFIN, CC BY 4.0)
  <cache>/inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip
  <cache>/sentiment-eu-1/2026-12-08/eurostat/...                      (Eurostat, CC BY 4.0)
  <cache>/data-long-4/french/2026-11-24/F-F_International_Countries*.zip (Ken French)

    uv run python -I research/lib/sentimenteu1.py cover   # coverage only (spans, counts)
    DRY=1 uv run python -I research/lib/sentimenteu1.py   # dry run: dose checks, no fit
    uv run python -I research/lib/sentimenteu1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

# (EC code, French file, Eurostat geo of the short rate) in the card's order
COUNTRIES: tuple[tuple[str, str, str], ...] = (
    ("AT", "Austria.Dat", "EA"), ("BE", "Belgium.Dat", "EA"), ("DK", "Denmark.Dat", "DK"),
    ("FI", "Finland.Dat", "EA"), ("FR", "France.Dat", "EA"), ("DE", "Germany.Dat", "EA"),
    ("IE", "Ireland.Dat", "EA"), ("IT", "Italy.Dat", "EA"), ("NL", "Nethrlnd.Dat", "EA"),
    ("ES", "Spain.Dat", "EA"), ("SE", "Sweden.Dat", "SE"), ("UK", "UK.Dat", "UK"),
)  # fmt: skip
CODES = tuple(c for c, _, _ in COUNTRIES)
EURO_FROM = 1999 * 12  # 1999-01: euro members' short rate = the euro area's 3-month rate

Mon = dict[int, float]


def mi(y: int, m: int) -> int:
    return 12 * y + m - 1


def m_label(m: int) -> str:
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


# ------------------------------------------------------------------ parsers (pure)

_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _colnum(ref: str) -> int:
    g = re.match(r"([A-Z]+)", ref)
    if g is None:
        raise ValueError(ref)
    c = 0
    for ch in g.group(1):
        c = c * 26 + ord(ch) - 64
    return c


def excel_month(serial: float) -> int:
    """Excel day serial (1900 system) -> month index."""
    d = date(1899, 12, 30) + timedelta(days=int(serial))
    return mi(d.year, d.month)


def parse_sheet(sheet_xml: bytes, shared: Sequence[str]) -> dict[str, Mon]:
    """A DG ECFIN series sheet (row 1: series names from column B on; column A: Excel dates)
    -> {series name: {month: value}}; empty and non-numeric cells skipped."""
    head: dict[int, str] = {}
    out: dict[str, Mon] = {}
    for i, r in enumerate(ET.fromstring(sheet_xml).iter(_NS + "row")):
        cells: dict[int, str] = {}
        for c in r.iter(_NS + "c"):
            v = c.find(_NS + "v")
            if v is None or v.text is None:
                continue
            cells[_colnum(c.get("r") or "")] = shared[int(v.text)] if c.get("t") == "s" else v.text
        if i == 0:
            head = {k: v for k, v in cells.items() if k > 1}
            out = {h: {} for h in head.values()}
            continue
        try:
            m = excel_month(float(cells.get(1, "")))
        except ValueError:
            continue
        for k, h in head.items():
            s = cells.get(k)
            if s is None:
                continue
            try:
                out[h][m] = float(s)
            except ValueError:
                pass
    return out


def read_xlsx_sheet(blob: bytes, sheet_name: str) -> dict[str, Mon]:  # pragma: no cover
    x = zipfile.ZipFile(io.BytesIO(blob))
    shared = [
        "".join(t.text or "" for t in si.iter(_NS + "t"))
        for si in ET.fromstring(x.read("xl/sharedStrings.xml")).iter(_NS + "si")
    ]
    wb = ET.fromstring(x.read("xl/workbook.xml"))
    names = [s.get("name") for s in wb.iter(_NS + "sheet")]
    return parse_sheet(x.read(f"xl/worksheets/sheet{names.index(sheet_name) + 1}.xml"), shared)


def parse_french_block(text: str, title: str) -> Mon:
    """The monthly `Mkt` column of the block whose title line contains `title` (e.g.
    'Value-Weight Local  Returns      All 4 Data Items Not Reqd'), in %; -99.99 dropped."""
    lines = text.splitlines()
    start = next(i for i, ln in enumerate(lines) if title in ln)
    out: Mon = {}
    for ln in lines[start + 3 :]:
        p = ln.split()
        if not p or not re.fullmatch(r"\d{6}", p[0]):
            break
        v = float(p[1])
        if v > -99:
            out[mi(int(p[0][:4]), int(p[0][4:]))] = v
    return out


LOCAL = "Value-Weight Local  Returns      All 4 Data Items Not Reqd"
DOLLAR = "Value-Weight Dollar Returns      All 4 Data Items Not Reqd"


def parse_eurostat(lines: Iterable[str]) -> dict[str, Mon]:
    """Eurostat SDMX-CSV -> {geo: {month: value}}."""
    out: dict[str, Mon] = {}
    for row in csv.DictReader(lines):
        v = row.get("OBS_VALUE", "")
        if not v:
            continue
        y, mo = row["TIME_PERIOD"].split("-")
        out.setdefault(row["geo"], {})[mi(int(y), int(mo))] = float(v)
    return out


# ------------------------------------------------------------------ inputs (cache)


def cache_root() -> Path:  # pragma: no cover
    from grimstrade.cache import cache_root as cr

    return Path(cr())


def load_inputs() -> dict[str, object]:  # pragma: no cover - needs the cache
    root = cache_root()
    own = root / "sentiment-eu-1/2026-12-08"
    z = zipfile.ZipFile(own / "ecfin/consumer_total_sa_nace2.zip")
    cons = read_xlsx_sheet(z.read(z.namelist()[0]), "CONSUMER MONTHLY")
    zm = zipfile.ZipFile(root / "inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip")
    main = read_xlsx_sheet(zm.read("main_indicators_nace2.xlsx"), "MONTHLY")
    fr = root / "data-long-4/french/2026-11-24"
    zw = zipfile.ZipFile(fr / "F-F_International_Countries.zip")
    zo = zipfile.ZipFile(fr / "F-F_International_Countries_Wout_Div.zip")
    ret_l, ret_lx, ret_d = {}, {}, {}
    for cc, f, _ in COUNTRIES:
        tw = zw.read(f).decode("latin1")
        ret_l[cc] = parse_french_block(tw, LOCAL)
        ret_d[cc] = parse_french_block(tw, DOLLAR)
        ret_lx[cc] = parse_french_block(zo.read(f).decode("latin1"), LOCAL)
    es = own / "eurostat"

    def es_file(p: Path) -> dict[str, Mon]:
        return parse_eurostat(p.read_text().splitlines())

    hicp = es_file(es / "prc_hicp_manr.csv")
    lt = es_file(es / "irt_lt_mcby_m.csv")
    ip: dict[str, Mon] = {}
    st: dict[str, Mon] = {}
    for p in sorted((es / "sts_inpr_m").glob("*.csv")):
        ip.update(es_file(p))
    for p in sorted((es / "irt_st_m").glob("*.csv")):
        st.update(es_file(p))
    return {
        "cons": cons, "main": main, "ret_l": ret_l, "ret_lx": ret_lx, "ret_d": ret_d,
        "hicp": hicp, "lt": lt, "ip": ip, "st": st,
    }  # fmt: skip


def span(d: Mapping[int, float]) -> str:
    if not d:
        return "none"
    ks = sorted(d)
    gaps = (ks[-1] - ks[0] + 1) - len(ks)
    return f"{m_label(ks[0])}..{m_label(ks[-1])} n{len(ks)}" + (f" gaps{gaps}" if gaps else "")


def coverage() -> str:  # pragma: no cover - needs the cache
    inp = load_inputs()
    cons: dict[str, Mon] = inp["cons"]  # type: ignore[assignment]
    main: dict[str, Mon] = inp["main"]  # type: ignore[assignment]
    out = ["| Country | Q2 | Q4 | Q7 | Q11 | CONS (published) | French local Mkt | HICP | IP | 10y | 3m |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for cc, _, stg in COUNTRIES:
        q = [span(cons.get(f"CONS.{cc}.TOT.{n}.BS.M", {})) for n in (2, 4, 7, 11)]
        cells = [
            *q,
            span(main.get(f"{cc}.CONS", {})),
            span(inp["ret_l"][cc]),  # type: ignore[index]
            span(inp["hicp"].get(cc, {})),  # type: ignore[attr-defined]
            span(inp["ip"].get(cc, {})),  # type: ignore[attr-defined]
            span(inp["lt"].get(cc, {})),  # type: ignore[attr-defined]
            span(inp["st"].get(stg, {})) + ("" if stg == cc else f" ({stg})"),  # type: ignore[attr-defined]
        ]
        out.append(f"| {cc} | " + " | ".join(cells) + " |")
    return "\n".join(out)


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:] == ["cover"]:
        print(coverage())
