"""Primary-source replacements for the public-domain US series the project used to take from FRED.

fred-resource-1 (record `research/fred-resource-1.md`). FRED/ALFRED are retired (fred-exit-1:
their terms forbid caching). Each FRED id below is re-taken from its publisher's own file:

- Federal Reserve Board: H.15 (`fedh15.py`), H.4.1, H.6, H.8, H.10, G.17, Z.1 package zips
  (`fedboard.py`). Public domain, cite the Board.
- Bureau of Labor Statistics bulk flat files (`blsflat.py`). Public domain, credit BLS.
- Labor Department (ETA), Census Bureau, Energy Information Administration (`usagency.py`).

`load(fred_id)` returns {date: value} dated as FRED dated it (monthly and quarterly values on the
first day of the period; daily and weekly on their own day) and in FRED's units, so a loader swap
is one line. `series(fred_id, last)` gives the sorted (date, value) list `long_x.parse_alfred`
returned. The equality with the cached FRED copies (statistics only) is in the record, section 3.

Snapshots are pinned below (write-once cache folders). Not here: third-party series that came via
FRED (non-US-government publishers) and BEA (its scriptable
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
from snaps import DATA_LONG3_ALFRED_PIN, DATA_LONG4_ALFRED_PIN  # noqa: E402

H15_SNAP = "2026-12-08"
BOARD_SNAP = {"H41": "2026-11-19"}  # default 2026-12-08 for the other packages
BOARD_DEFAULT_SNAP = "2026-12-08"
BLS_SNAP = "2026-12-08"
AGENCY_SNAP = "2026-12-08"

Values = dict[date, float]


@dataclass(frozen=True)
class Source:
    """Where a FRED id now comes from.

    kind: "h15" (name = H.15 series), "board" (rel = package, name = series), "bls" (rel = flat
    file under bls-flat/<snap>/, name = BLS series id), "agency" (usagency.py), "diff" (name =
    "A-B" of two other ids, as FRED computes its spreads).
    scale multiplies the publisher's value into FRED's units; redate "m"/"q" moves a period-end
    date to the first day of the month/quarter."""

    publisher: str
    kind: str
    name: str
    rel: str = ""
    scale: float = 1.0
    redate: str = ""
    url: str = ""
    first: date | None = None  # FRED's series starts here (a spread FRED begins later)


def _ddp(rel: str) -> str:
    return fedboard.URL.format(rel=rel)


H15_URL = fedh15.URL
BLS = blsflat.BASE

SOURCES: dict[str, Source] = {
    # H.15 (Board), already in fedh15.FRED_TO_H15, plus the monthly fed funds rate
    **{
        k: Source("Federal Reserve Board (H.15)", "h15", v, url=H15_URL)
        for k, v in fedh15.FRED_TO_H15.items()
    },  # fmt: skip
    "FEDFUNDS": Source(
        "Federal Reserve Board (H.15)", "h15", "RIFSPFF_N.M", redate="m", url=H15_URL
    ),
    # FRED's own spreads of two H.15 yields (FRED computes them; we compute the same difference)
    "T10Y2Y": Source("Federal Reserve Board (H.15), difference", "diff", "DGS10-DGS2", url=H15_URL),
    "T10Y3M": Source(
        "Federal Reserve Board (H.15), difference",
        "diff",
        "DGS10-DGS3MO",
        url=H15_URL,
        first=date(1982, 1, 4),
    ),
    # H.4.1
    "WALCL": Source(
        "Federal Reserve Board (H.4.1)", "board", "RESPPMA_N.WW", "H41", url=_ddp("H41")
    ),
    # H.6
    "M2SL": Source(
        "Federal Reserve Board (H.6)", "board", "M2.M", "H6", redate="m", url=_ddp("H6")
    ),
    # H.8 (the package is in millions; FRED in billions except H8B3094NCBAM)
    "INVEST": Source(
        "Federal Reserve Board (H.8)", "board", "B1002NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "USGSEC": Source(
        "Federal Reserve Board (H.8)", "board", "B1003NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "LOANS": Source(
        "Federal Reserve Board (H.8)", "board", "B1020NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "LTDACBM027SBOG": Source(
        "Federal Reserve Board (H.8)", "board", "B1072NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "DPSACBM027SBOG": Source(
        "Federal Reserve Board (H.8)", "board", "B1058NCBAM", "H8", 0.001, "m", _ddp("H8")
    ),
    "H8B3094NCBAM": Source(
        "Federal Reserve Board (H.8)", "board", "B3094NCBAM", "H8", 1.0, "m", _ddp("H8")
    ),
    # H.10 (daily noon buying rates; FRED's DEX ids keep the Board's quote direction)
    "DTWEXBGS": Source(
        "Federal Reserve Board (H.10)", "board", "JRXWTFB_N.B", "H10", url=_ddp("H10")
    ),
    "DEXJPUS": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.JA", "H10", url=_ddp("H10")
    ),
    "DEXUSUK": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.UK", "H10", url=_ddp("H10")
    ),
    "DEXSZUS": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.SZ", "H10", url=_ddp("H10")
    ),
    "DEXCAUS": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.CA", "H10", url=_ddp("H10")
    ),
    "DEXUSEU": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.EU", "H10", url=_ddp("H10")
    ),
    "DEXUSAL": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.AL", "H10", url=_ddp("H10")
    ),
    "DEXUSNZ": Source(
        "Federal Reserve Board (H.10)", "board", "RXI$US_N.B.NZ", "H10", url=_ddp("H10")
    ),
    "DEXSDUS": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.SD", "H10", url=_ddp("H10")
    ),
    "DEXNOUS": Source(
        "Federal Reserve Board (H.10)", "board", "RXI_N.B.NO", "H10", url=_ddp("H10")
    ),
    # G.17 (revised by the Board after the FRED copy; see the record)
    "INDPRO": Source(
        "Federal Reserve Board (G.17)", "board", "IP.B50001.S", "G17", redate="m", url=_ddp("G17")
    ),
    "TCU": Source(
        "Federal Reserve Board (G.17)",
        "board",
        "CAPUTL.B50001.S",
        "G17",
        redate="m",
        url=_ddp("G17"),
    ),
    "CUMFNS": Source(
        "Federal Reserve Board (G.17)",
        "board",
        "CAPUTL.B00004.S",
        "G17",
        redate="m",
        url=_ddp("G17"),
    ),
    # G.19 (billions; revised by the Board from 2016 on since the FRED copy, see the record)
    "REVOLSL": Source(
        "Federal Reserve Board (G.19)", "board", "DTCTLR.M", "G19", redate="m", url=_ddp("G19")
    ),
    # Z.1 (quarterly levels, millions of dollars)
    "BOGZ1FL663067003Q": Source(
        "Federal Reserve Board (Z.1)", "board", "FL663067003.Q", "Z1", redate="q", url=_ddp("Z1")
    ),
    "BOGZ1LM893064105Q": Source(
        "Federal Reserve Board (Z.1)", "board", "LM893064105.Q", "Z1", redate="q", url=_ddp("Z1")
    ),
    # BLS
    "CPIAUCSL": Source(
        "BLS (CPI)",
        "bls",
        "CUSR0000SA0",
        "cu/cu.data.1.AllItems",
        url=BLS + "cu/cu.data.1.AllItems",
    ),
    "CPIAUCNS": Source(
        "BLS (CPI)",
        "bls",
        "CUUR0000SA0",
        "cu/cu.data.1.AllItems",
        url=BLS + "cu/cu.data.1.AllItems",
    ),
    "CPIUFDSL": Source(
        "BLS (CPI)",
        "bls",
        "CUSR0000SAF1",
        "cu/cu.data.11.USFoodBeverage",
        url=BLS + "cu/cu.data.11.USFoodBeverage",
    ),  # fmt: skip
    "PAYEMS": Source(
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
    "PPIACO": Source(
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
AGENCY_IDS = ("ICSA", "ICNSA", "HOUST", "PERMIT", "DCOILWTICO")


def _root() -> Path:
    from grimstrade.cache import cache_root

    return cache_root()


def _redate(vals: Values, how: str) -> Values:
    if how == "m":
        return {d.replace(day=1): v for d, v in vals.items()}
    if how == "q":
        return {date(d.year, 3 * ((d.month - 1) // 3) + 1, 1): v for d, v in vals.items()}
    return dict(vals)


def has(fred_id: str) -> bool:
    """True if the FRED id has a primary-source replacement here."""
    return fred_id in SOURCES or fred_id in AGENCY_IDS


def load(fred_id: str, root: Path | None = None) -> Values:
    """{date: value} for the FRED id from its primary source, in FRED's dating and units."""
    root = root or _root()
    if fred_id in AGENCY_IDS and fred_id not in SOURCES:
        import usagency

        out: Values = usagency.load(root, AGENCY_SNAP, fred_id)
        return out
    src = SOURCES[fred_id]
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
            # float("596.8787") as FRED's text does
            vals = {d: round(v * src.scale, 9) for d, v in vals.items()}
        return vals
    if src.kind == "bls":
        return blsflat.load(root, BLS_SNAP, src.rel, [src.name])[src.name]
    raise ValueError(f"unknown kind {src.kind}")


def series(
    fred_id: str, last: date | None = None, root: Path | None = None
) -> list[tuple[date, float]]:
    """Sorted (date, value), cut at `last` if given (as `long_x.parse_alfred(text, last)`)."""
    vals = load(fred_id, root)
    return [(d, vals[d]) for d in sorted(vals) if last is None or d <= last]


def csv_text(fred_id: str, last: date | None = None, root: Path | None = None) -> str:
    """The series as a FRED graph CSV text (`observation_date,<id>` header, one row per date,
    values as `repr(float)`), so a parser of the old files reads the primary source unchanged."""
    rows = [f"{d.isoformat()},{v!r}" for d, v in series(fred_id, last, root)]
    return "\n".join([f"observation_date,{fred_id}", *rows]) + "\n"


# Last observation each cached FRED copy held (from the check, record section 3). Shared loaders
# cut the primary series there, so a revision-free series gives exactly the old input and a series
# the publisher has since extended gains no later point.
COPY_LAST: dict[str, dict[str, date]] = {
    "data-long-3": {
        **dict.fromkeys(
            ("DGS1", "DGS2", "DGS5", "DGS7", "DGS10", "DGS20", "DGS30", "DTB3", "DEXJPUS",
             "DEXUSUK", "DEXSZUS", "DEXCAUS", "DEXUSEU", "DEXUSAL", "DEXUSNZ", "DEXSDUS",
             "DEXNOUS"),
            date(2025, 11, 7),
        ),
        **dict.fromkeys(
            ("GS1", "GS2", "GS5", "GS7", "GS10", "GS20", "GS30", "TB3MS"), date(2025, 10, 1)
        ),
        **dict.fromkeys(
            ("PPIACO", "WPU01", "WPU012", "WPU0121", "WPU013", "WPU0211", "WPU051", "WPU0531",
             "WPU0561", "WPU10", "WPU101", "WPU102", "WPU1022"),
            date(2025, 8, 1),
        ),
        "DCOILWTICO": date(2025, 11, 3),
    },
    "data-long-4": {"CPIAUCNS": date(2025, 9, 1)},
    "parked-gates-1": {
        "BOGZ1FL663067003Q": date(2026, 4, 1),
        "BOGZ1LM893064105Q": date(2026, 4, 1),
        "DGS10": date(2026, 11, 23),
        "CPIUFDSL": date(2026, 10, 1),
    },
    "fred-api": {  # fred/api/latest/<id>/2026-11-13.json (macro.py, combo2_longrun, invest1)
        "DFF": date(2026, 11, 11),
        "DGS10": date(2026, 11, 10),
        "DGS2": date(2026, 11, 10),
        "DGS30": date(2026, 11, 10),
        "DGS3MO": date(2026, 11, 10),
        "T10Y2Y": date(2026, 11, 12),
        "T10Y3M": date(2026, 11, 12),
        "FEDFUNDS": date(2026, 10, 1),
        "WALCL": date(2026, 11, 11),
        "DTWEXBGS": date(2026, 11, 6),
        "DCOILWTICO": date(2026, 11, 11),
        "CPIAUCSL": date(2026, 10, 1),
    },
}  # fmt: skip


def copy_text(copy: str, fred_id: str, root: Path | None = None) -> str:
    """`csv_text` cut at the last observation of the named FRED copy (`COPY_LAST`)."""
    return csv_text(fred_id, COPY_LAST[copy][fred_id], root)


# The retired FRED copies (CSV files, cache-relative) that lane modules read through `read_copy`,
# with the FRED id and the copy's last observation.
COPY_FILES: dict[str, tuple[str, date]] = {
    **{f"wide-60/fred/2026-12-07/{i}.csv": (i, date(2026, 10, 1))
       for i in ("INVEST", "USGSEC", "LOANS", "LTDACBM027SBOG", "DPSACBM027SBOG", "H8B3094NCBAM")},
    **{f"wide-35/fred/2026-12-02/{i}.csv": (i, date(2026, 11, 21)) for i in ("ICSA", "ICNSA")},
    **{f"wide-59/fred/2026-12-07/{i}.csv": (i, date(2026, 10, 1)) for i in ("HOUST", "PERMIT")},
    "wide-58/fred/fred-PRS85006173.csv": ("PRS85006173", date(2026, 7, 1)),
    **{f"{DATA_LONG3_ALFRED_PIN}/{i}.csv": (i, d) for i, d in COPY_LAST["data-long-3"].items()},
    **{f"{DATA_LONG4_ALFRED_PIN}/{i}.csv": (i, d) for i, d in COPY_LAST["data-long-4"].items()},
}  # fmt: skip


def read_copy(root: Path, rel: str) -> str:
    """Text of the retired FRED copy `rel` as the primary source gives it (`csv_text`, cut at the
    copy's last observation) when it is in `COPY_FILES`; otherwise the cached file itself, which
    fails clearly if that file is missing (third-party and BEA series; the FRED copies are kept,
    not used for new work)."""
    if rel in COPY_FILES:
        sid, last = COPY_FILES[rel]
        return csv_text(sid, last, root)
    p = root / rel
    if not p.exists():
        raise FileNotFoundError(f"{rel}: retired FRED copy missing and not re-sourced "
                                "(research/fred-resource-1.md)")  # fmt: skip
    return p.read_text()
