"""Primary-source replacements for the public-domain US series the project used to take from P8.

p8-resource-1 (record `research/p8-resource-1.md`). P8 are retired (p8-exit-1:
their terms forbid caching). Each P8 id below is re-taken from its publisher's own file:

- Federal Reserve Board: H.15 (`fedh15.py`), H.4.1, H.6, H.8, H.10, G.17, Z.1 package zips
  (`fedboard.py`). Public domain, cite the Board.
- Bureau of Labor Statistics bulk flat files (`blsflat.py`). Public domain, credit BLS.
- Labor Department (ETA), Census Bureau, Energy Information Administration (`usagency.py`).

`load(p8_id)` returns {date: value} dated as P8 dated it (monthly and quarterly values on the
first day of the period; daily and weekly on their own day) and in P8's units, so a loader swap
is one line. `series(p8_id, last)` gives the sorted (date, value) list `long_x.parse_p8v`
returned. The equality with the cached P8 copies (statistics only) is in the record, section 3.

Snapshots are pinned below (write-once cache folders). Not here: third-party series that came via
P8 (non-US-government publishers) and BEA (its scriptable
paths are robots-disallowed or keyed); see the record, sections 4 and 5.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blsflat  # noqa: E402
import fedboard  # noqa: E402
import fedh15  # noqa: E402
from snaps import (  # noqa: E402
    DATA_LONG3_P8V_PIN,
    DATA_LONG4_P8V_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8path,  # noqa: E402
)

H15_SNAP = "2026-12-08"
BOARD_SNAP = {"H41": "2026-11-19"}  # default 2026-12-08 for the other packages
BOARD_DEFAULT_SNAP = "2026-12-08"
BLS_SNAP = "2026-12-08"
AGENCY_SNAP = "2026-12-08"

Values = dict[date, float]


@dataclass(frozen=True)
class Source:
    """Where a P8 id now comes from.

    kind: "h15" (name = H.15 series), "board" (rel = package, name = series), "bls" (rel = flat
    file under bls-flat/<snap>/, name = BLS series id), "agency" (usagency.py), "diff" (name =
    "A-B" of two other ids, as P8 computes its spreads).
    scale multiplies the publisher's value into P8's units; redate "m"/"q" moves a period-end
    date to the first day of the month/quarter."""

    publisher: str
    kind: str
    name: str
    rel: str = ""
    scale: float = 1.0
    redate: str = ""
    url: str = ""
    first: date | None = None  # P8's series starts here (a spread P8 begins later)


def _ddp(rel: str) -> str:
    return fedboard.URL.format(rel=rel)


H15_URL = fedh15.URL
BLS = blsflat.BASE

SOURCES: dict[str, Source] = {
    # H.15 (Board), already in fedh15.P8_TO_H15, plus the monthly fed funds rate
    **{
        k: Source("Federal Reserve Board (H.15)", "h15", v, url=H15_URL)
        for k, v in fedh15.P8_TO_H15.items()
    },  # fmt: skip
    "H.15 RIFSPFF_N.M": Source(
        "Federal Reserve Board (H.15)", "h15", "RIFSPFF_N.M", redate="m", url=H15_URL
    ),
    # P8's own spreads of two H.15 yields (P8 computes them; we compute the same difference)
    "H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B": Source(
        "Federal Reserve Board (H.15), difference",
        "diff",
        "H.15 RIFLGFCY10_N.B-H.15 RIFLGFCY02_N.B",
        url=H15_URL,
    ),
    "H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B": Source(
        "Federal Reserve Board (H.15), difference",
        "diff",
        "H.15 RIFLGFCY10_N.B-H.15 RIFLGFCM03_N.B",
        url=H15_URL,
        first=date(1982, 1, 4),
    ),
    # H.4.1
    "H.4.1 RESPPMA_N.WW": Source(
        "Federal Reserve Board (H.4.1)", "board", "RESPPMA_N.WW", "H41", url=_ddp("H41")
    ),
    # H.6
    "H.6 M2.M": Source(
        "Federal Reserve Board (H.6)", "board", "M2.M", "H6", redate="m", url=_ddp("H6")
    ),
    # H.8 (the package is in millions; P8 in billions except H.8 B3094NCBAM)
    "H.8 B1002NCBAM": Source(
        "Federal Reserve Board (H.8)", "board", "B1002NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "H.8 B1003NCBAM": Source(
        "Federal Reserve Board (H.8)", "board", "B1003NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "H.8 B1020NCBAM": Source(
        "Federal Reserve Board (H.8)", "board", "B1020NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "H.8 B1072NCBAM": Source(
        "Federal Reserve Board (H.8)", "board", "B1072NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "H.8 B1058NCBAM": Source(
        "Federal Reserve Board (H.8)", "board", "B1058NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "H.8 B3094NCBAM": Source(
        "Federal Reserve Board (H.8)", "board", "B3094NCBAM", "H8", 1.0, "m", _ddp("H8")
    ),
    # H.10 (daily noon buying rates; P8's DEX ids keep the Board's quote direction)
    "H.10 JRXWTFB_N.B": Source(
        "Federal Reserve Board (H.10)", "board", "JRXWTFB_N.B", "H10", url=_ddp("H10")
    ),
    "H.10 RXI_N.B.JA": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.JA", "H10", url=_ddp("H10")
    ),
    "H.10 RXI$US_N.B.UK": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.UK", "H10", url=_ddp("H10")
    ),
    "H.10 RXI_N.B.SZ": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.SZ", "H10", url=_ddp("H10")
    ),
    "H.10 RXI_N.B.CA": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.CA", "H10", url=_ddp("H10")
    ),
    "H.10 RXI$US_N.B.EU": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.EU", "H10", url=_ddp("H10")
    ),
    "H.10 RXI$US_N.B.AL": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.AL", "H10", url=_ddp("H10")
    ),
    "H.10 RXI$US_N.B.NZ": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.NZ", "H10", url=_ddp("H10")
    ),
    "H.10 RXI_N.B.SD": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.SD", "H10", url=_ddp("H10")
    ),
    "H.10 RXI_N.B.NO": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.NO", "H10", url=_ddp("H10")
    ),
    # G.17 (revised by the Board after the P8 copy; see the record)
    "G.17 IP.B50001.S": Source(
        "Federal Reserve Board (G.17)", "board", "IP.B50001.S", "G17", redate="m", url=_ddp("G17")
    ),
    "G.17 CAPUTL.B50001.S": Source(
        "Federal Reserve Board (G.17)",
        "board",
        "CAPUTL.B50001.S",
        "G17",
        redate="m",
        url=_ddp("G17"),
    ),
    "G.17 CAPUTL.B00004.S": Source(
        "Federal Reserve Board (G.17)",
        "board",
        "CAPUTL.B00004.S",
        "G17",
        redate="m",
        url=_ddp("G17"),
    ),
    # G.19 (billions; revised by the Board from 2016 on since the P8 copy, see the record)
    "G.19 DTCTLR.M": Source(
        "Federal Reserve Board (G.19)", "board", "DTCTLR.M", "G19", redate="m", url=_ddp("G19")
    ),
    # Z.1 (quarterly levels, millions of dollars)
    "Z.1 FL663067003.Q": Source(
        "Federal Reserve Board (Z.1)", "board", "FL663067003.Q", "Z1", redate="q", url=_ddp("Z1")
    ),
    "Z.1 LM893064105.Q": Source(
        "Federal Reserve Board (Z.1)", "board", "LM893064105.Q", "Z1", redate="q", url=_ddp("Z1")
    ),
    # BLS
    "BLS CUSR0000SA0": Source(
        "BLS (CPI)",
        "bls",
        "CUSR0000SA0",
        "cu/cu.data.1.AllItems",
        url=BLS + "cu/cu.data.1.AllItems",
    ),
    "BLS CUUR0000SA0": Source(
        "BLS (CPI)",
        "bls",
        "CUUR0000SA0",
        "cu/cu.data.1.AllItems",
        url=BLS + "cu/cu.data.1.AllItems",
    ),
    "BLS CUSR0000SAF1": Source(
        "BLS (CPI)",
        "bls",
        "CUSR0000SAF1",
        "cu/cu.data.11.USFoodBeverage",
        url=BLS + "cu/cu.data.11.USFoodBeverage",
    ),  # fmt: skip
    "BLS CES0000000001": Source(
        "BLS (CES)",
        "bls",
        "CES0000000001",
        "ce/ce.data.00a.TotalNonfarm.Employment",
        url=BLS + "ce/ce.data.00a.TotalNonfarm.Employment",
    ),  # fmt: skip
    "PRS85006173": Source(
        "BLS (productivity)",
        "bls",
        "PRS85006173",
        "pr/pr.data.1.AllData",
        url=BLS + "pr/pr.data.1.AllData",
    ),
    "BLS WPU00000000": Source(
        "BLS (PPI)",
        "bls",
        "WPU00000000",
        "wp/wp.data.1.AllCommodities",
        url=BLS + "wp/wp.data.1.AllCommodities",
    ),
}
_WP = {
    "wp/wp.data.2.FarmProducts": ("WPU01", "WPU012", "WPU0121", "WPU013"),
    "wp/wp.data.3.ProcessedFoods": ("WPU0211",),
    "wp/wp.data.6.Fuels": ("WPU051", "WPU0531", "WPU0561"),
    "wp/wp.data.11a.Metals10-103": ("WPU10", "WPU101", "WPU102", "WPU1022"),
}
for _rel, _ids in _WP.items():
    for _i in _ids:
        SOURCES[_i] = Source("BLS (PPI)", "bls", _i, _rel, url=BLS + _rel)
# Labor Department, Census, EIA: filled from usagency.py when that module is present.
AGENCY_IDS = (
    "ETA 539 initial claims SA",
    "ETA 539 initial claims NSA",
    "Census NRC starts total SAAR",
    "Census NRC permits total SAAR",
    "EIA RWTC",
)


def _root() -> Path:
    from grimstrade.cache import cache_root

    return cache_root()


def _redate(vals: Values, how: str) -> Values:
    if how == "m":
        return {d.replace(day=1): v for d, v in vals.items()}
    if how == "q":
        return {date(d.year, 3 * ((d.month - 1) // 3) + 1, 1): v for d, v in vals.items()}
    return dict(vals)


def has(p8_id: str) -> bool:
    """True if the P8 id has a primary-source replacement here."""
    return p8_id in SOURCES or p8_id in AGENCY_IDS


def load(p8_id: str, root: Path | None = None) -> Values:
    """{date: value} for the P8 id from its primary source, in P8's dating and units."""
    root = root or _root()
    if p8_id in AGENCY_IDS and p8_id not in SOURCES:
        import usagency

        out: Values = usagency.load(root, AGENCY_SNAP, p8_id)
        return out
    src = SOURCES[p8_id]
    if src.kind == "h15":
        raw = fedh15.parse((root / fedh15.DIR / H15_SNAP / fedh15.NAME).read_bytes(), [src.name])
        vals = raw[src.name]
        if src.name.endswith(".M"):
            vals = _redate(vals, "m")
        return vals
    if src.kind == "diff":
        a, b = src.name.split("-")
        va, vb = load(a, root), load(b, root)
        first = src.first or date.min
        return {d: round(va[d] - vb[d], 2) for d in va if d in vb and d >= first}
    if src.kind == "board":
        snap = BOARD_SNAP.get(src.rel, BOARD_DEFAULT_SNAP)
        vals = fedboard.load(root, src.rel, snap, [src.name])[src.name]
        vals = _redate(vals, src.redate)
        if src.scale != 1.0:
            # round off the binary noise of the scaling, so 596878.7 (millions) gives exactly
            # float("596.8787") as P8's text does
            vals = {d: round(v * src.scale, 9) for d, v in vals.items()}
        return vals
    if src.kind == "bls":
        return blsflat.load(root, BLS_SNAP, src.rel, [src.name])[src.name]
    raise ValueError(f"unknown kind {src.kind}")


def series(
    p8_id: str, last: date | None = None, root: Path | None = None
) -> list[tuple[date, float]]:
    """Sorted (date, value), cut at `last` if given (as `long_x.parse_p8v(text, last)`)."""
    vals = load(p8_id, root)
    return [(d, vals[d]) for d in sorted(vals) if last is None or d <= last]


def csv_text(p8_id: str, last: date | None = None, root: Path | None = None) -> str:
    """The series as a P8 graph CSV text (`observation_date,<id>` header, one row per date,
    values as `repr(float)`), so a parser of the old files reads the primary source unchanged."""
    rows = [f"{d.isoformat()},{v!r}" for d, v in series(p8_id, last, root)]
    return "\n".join([f"observation_date,{p8_id}", *rows]) + "\n"


# Last observation each cached P8 copy held (from the check, record section 3). Shared loaders
# cut the primary series there, so a revision-free series gives exactly the old input and a series
# the publisher has since extended gains no later point.
COPY_LAST: dict[str, dict[str, date]] = {
    "data-long-3": {
        **dict.fromkeys(
            (
                "H.15 RIFLGFCY01_N.B",
                "H.15 RIFLGFCY02_N.B",
                "H.15 RIFLGFCY05_N.B",
                "H.15 RIFLGFCY07_N.B",
                "H.15 RIFLGFCY10_N.B",
                "H.15 RIFLGFCY20_N.B",
                "H.15 RIFLGFCY30_N.B",
                "H.15 RIFSGFSM03_N.B",
                "H.10 RXI_N.B.JA",
                "H.10 RXI$US_N.B.UK",
                "H.10 RXI_N.B.SZ",
                "H.10 RXI_N.B.CA",
                "H.10 RXI$US_N.B.EU",
                "H.10 RXI$US_N.B.AL",
                "H.10 RXI$US_N.B.NZ",
                "H.10 RXI_N.B.SD",
                "H.10 RXI_N.B.NO",
            ),
            date(2025, 11, 7),
        ),
        **dict.fromkeys(
            (
                "H.15 RIFLGFCY01_N.M",
                "H.15 RIFLGFCY02_N.M",
                "H.15 RIFLGFCY05_N.M",
                "H.15 RIFLGFCY07_N.M",
                "H.15 RIFLGFCY10_N.M",
                "H.15 RIFLGFCY20_N.M",
                "H.15 RIFLGFCY30_N.M",
                "H.15 RIFSGFSM03_N.M",
            ),
            date(2025, 10, 1),
        ),
        **dict.fromkeys(
            (
                "BLS WPU00000000",
                "WPU01",
                "WPU012",
                "WPU0121",
                "WPU013",
                "WPU0211",
                "WPU051",
                "WPU0531",
                "WPU0561",
                "WPU10",
                "WPU101",
                "WPU102",
                "WPU1022",
            ),
            date(2025, 8, 1),
        ),
        "EIA RWTC": date(2025, 11, 3),
    },
    "data-long-4": {"BLS CUUR0000SA0": date(2025, 9, 1)},
    "parked-gates-1": {
        "Z.1 FL663067003.Q": date(2026, 4, 1),
        "Z.1 LM893064105.Q": date(2026, 4, 1),
        "H.15 RIFLGFCY10_N.B": date(2026, 11, 23),
        "BLS CUSR0000SAF1": date(2026, 10, 1),
    },
    "p8-api": {  # <P8>/api/latest/<id>/2026-11-13.json (macro.py, combo2_longrun, invest1)
        "H.15 RIFSPFF_N.D": date(2026, 11, 11),
        "H.15 RIFLGFCY10_N.B": date(2026, 11, 10),
        "H.15 RIFLGFCY02_N.B": date(2026, 11, 10),
        "H.15 RIFLGFCY30_N.B": date(2026, 11, 10),
        "H.15 RIFLGFCM03_N.B": date(2026, 11, 10),
        "H.15 RIFLGFCY10_N.B minus RIFLGFCY02_N.B": date(2026, 11, 12),
        "H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B": date(2026, 11, 12),
        "H.15 RIFSPFF_N.M": date(2026, 10, 1),
        "H.4.1 RESPPMA_N.WW": date(2026, 11, 11),
        "H.10 JRXWTFB_N.B": date(2026, 11, 6),
        "EIA RWTC": date(2026, 11, 11),
        "BLS CUSR0000SA0": date(2026, 10, 1),
    },
}


def copy_text(copy: str, p8_id: str, root: Path | None = None) -> str:
    """`csv_text` cut at the last observation of the named P8 copy (`COPY_LAST`)."""
    return csv_text(p8_id, COPY_LAST[copy][p8_id], root)


# The retired P8 copies (CSV files, cache-relative) that lane modules read through `read_copy`,
# with the P8 id and the copy's last observation.
COPY_FILES: dict[str, tuple[str, date]] = {
    **{
        p8path(f"wide-60/<P8>/2026-12-07/{i}.csv"): (i, date(2026, 10, 1))
        for i in (
            "H.8 B1002NCBAM",
            "H.8 B1003NCBAM",
            "H.8 B1020NCBAM",
            "H.8 B1072NCBAM",
            "H.8 B1058NCBAM",
            "H.8 B3094NCBAM",
        )
    },
    **{
        p8path(f"wide-35/<P8>/2026-12-02/{i}.csv"): (i, date(2026, 11, 21))
        for i in ("ETA 539 initial claims SA", "ETA 539 initial claims NSA")
    },
    **{
        p8path(f"wide-59/<P8>/2026-12-07/{i}.csv"): (i, date(2026, 10, 1))
        for i in ("Census NRC starts total SAAR", "Census NRC permits total SAAR")
    },
    p8path("wide-58/<P8>/<P8>-PRS85006173.csv"): ("PRS85006173", date(2026, 7, 1)),
    **{
        p8path(f"{DATA_LONG3_P8V_PIN}/{i}.csv"): (i, d) for i, d in COPY_LAST["data-long-3"].items()
    },
    **{
        p8path(f"{DATA_LONG4_P8V_PIN}/{i}.csv"): (i, d) for i, d in COPY_LAST["data-long-4"].items()
    },
}


def read_copy(root: Path, rel: str) -> str:
    """Text of the retired P8 copy `rel` as the primary source gives it (`csv_text`, cut at the
    copy's last observation) when it is in `COPY_FILES`; otherwise the cached file itself, which
    fails clearly if that file is missing (third-party and BEA series; the P8 copies are kept,
    not used for new work)."""
    rel = p8path(rel)  # labels-3: public keys in `rel` -> the copy's own file name
    if rel in COPY_FILES:
        sid, last = COPY_FILES[rel]
        return csv_text(sid, last, root)
    p = p8_guard(
        root / rel, reader="p8sub"
    )  # a retired copy not re-sourced: reproduction only (p8-slip-2)
    if not p.exists():
        raise FileNotFoundError(f"{rel}: retired P8 copy missing and not re-sourced "
                                "(research/p8-resource-1.md)")  # fmt: skip
    return p.read_text()
