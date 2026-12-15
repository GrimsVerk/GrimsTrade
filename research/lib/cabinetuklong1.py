# ruff: noqa: E501  (long table rows)
"""cabinet-uk-long-1 step 1: UK changes of Prime Minister outside a general election (dose only)
and dose-only power on the untouched leg.

Card: research/cards/cabinet-uk-long-1.md (pushed before any number; amendment A before any count).
STEP 1 ONLY: no share return, no short rate and no statistic involving the outcome is read or
computed here; the Bank of England workbook is not opened. Power comes from `powercalib1`'s engine
(through `shortrateuklong1.guard_power`) on the true position grid with synthetic outcomes only.

Event dates are historical facts transcribed from English Wikipedia article pages (text CC BY-SA
4.0; revision ids in `SOURCES`), cached once under `<cache>/cabinet-uk-long-1/wikipedia/2026-12-15/`
(never committed). `check_sources()` re-reads the cached pages and fails if a transcribed date is
not on them.

    uv run python -I research/lib/p8audit.py research/lib/cabinetuklong1.py
        -> research/results/cabinet-uk-long-1-step1.md and .json (3 processes at most)
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import powercalib1 as pc  # noqa: E402
import shortrateuklong1 as sr  # noqa: E402

RESULTS = HERE.parents[0] / "results"
Z = sr.Z
MECHANISMS = sr.MECHANISMS
WINDOW_DAYS = 90  # card rule 1: up to 90 days after the new parliament first met
LAGS = 12
NULL_GUARD = 100_000
NULL_SHOWN = 20_000
WORKERS = 3
EARLIER_BEST = {"W41": 0.105, "W41n": 0.027}  # power-floor-1, R1 lower reading at pooled IR 0.30
STALE_PHI = 0.50  # card: stale cell, monthly AR(1) coefficient on rows before 1825-04
CACHE_REL = "cabinet-uk-long-1/wikipedia/2026-12-15"

D = dt.date


def ym(y: int, m: int) -> int:
    return y * 12 + m - 1


def ym_of(d: dt.date) -> int:
    return ym(d.year, d.month)


def ym_str(m: int) -> str:
    return f"{m // 12}-{m % 12 + 1:02d}"


# ------------------------------------------------------------------ the facts (transcribed)

# (appointment date, new head, outgoing head died in office). Prime Minister list from 1721;
# First Lord list before (only the heads the dose span from 1716-01 needs).
APPOINTMENTS: tuple[tuple[dt.date, str, bool], ...] = (
    (D(1717, 4, 12), "Stanhope", False),
    (D(1718, 3, 21), "Sunderland", False),
    (D(1721, 4, 3), "Walpole", False),
    (D(1742, 2, 16), "Wilmington", False),
    (D(1743, 8, 27), "Pelham", True),  # Wilmington died 2 July 1743
    (D(1754, 3, 16), "Newcastle", True),  # Pelham died 6 March 1754
    (D(1756, 11, 16), "Devonshire", False),
    (D(1757, 6, 29), "Newcastle", False),
    (D(1762, 5, 26), "Bute", False),
    (D(1763, 4, 16), "Grenville", False),
    (D(1765, 7, 13), "Rockingham", False),
    (D(1766, 7, 30), "Chatham", False),
    (D(1768, 10, 14), "Grafton", False),
    (D(1770, 1, 28), "North", False),
    (D(1782, 3, 27), "Rockingham", False),
    (D(1782, 7, 4), "Shelburne", True),  # Rockingham died 1 July 1782
    (D(1783, 4, 2), "Portland", False),
    (D(1783, 12, 19), "Pitt the Younger", False),
    (D(1801, 3, 17), "Addington", False),
    (D(1804, 5, 10), "Pitt the Younger", False),
    (D(1806, 2, 11), "Grenville", True),  # Pitt died 23 January 1806
    (D(1807, 3, 31), "Portland", False),
    (D(1809, 10, 4), "Perceval", False),  # Portland resigned; died later that month, out of office
    (D(1812, 6, 8), "Liverpool", True),  # Perceval killed 11 May 1812
    (D(1827, 4, 12), "Canning", False),
    (D(1827, 8, 31), "Goderich", True),  # Canning died 8 August 1827
    (D(1828, 1, 22), "Wellington", False),
    (D(1830, 11, 22), "Grey", False),
    (D(1834, 7, 16), "Melbourne", False),
    (D(1834, 11, 17), "Wellington", False),
    (D(1834, 12, 10), "Peel", False),
    (D(1835, 4, 18), "Melbourne", False),
    (D(1841, 8, 30), "Peel", False),
    (D(1846, 6, 30), "Russell", False),
    (D(1852, 2, 23), "Derby", False),
    (D(1852, 12, 19), "Aberdeen", False),
    (D(1855, 2, 6), "Palmerston", False),
    (D(1858, 2, 20), "Derby", False),
    (D(1859, 6, 12), "Palmerston", False),
    (D(1865, 10, 29), "Russell", True),  # Palmerston died 18 October 1865
    (D(1866, 6, 28), "Derby", False),
    (D(1868, 2, 27), "Disraeli", False),
    (D(1868, 12, 3), "Gladstone", False),
    (D(1874, 2, 20), "Disraeli", False),
    (D(1880, 4, 23), "Gladstone", False),
    (D(1885, 6, 23), "Salisbury", False),
    (D(1886, 2, 1), "Gladstone", False),
    (D(1886, 7, 25), "Salisbury", False),
    (D(1892, 8, 15), "Gladstone", False),
    (D(1894, 3, 5), "Rosebery", False),
    (D(1895, 6, 25), "Salisbury", False),
    (D(1902, 7, 12), "Balfour", False),
    (D(1905, 12, 5), "Campbell-Bannerman", False),
    (D(1908, 4, 8), "Asquith", False),  # Campbell-Bannerman resigned 3 April, died 22 April 1908
    (D(1916, 12, 6), "Lloyd George", False),
    (D(1951, 10, 26), "Churchill", False),
    (D(1955, 4, 6), "Eden", False),
    (D(1957, 1, 10), "Macmillan", False),
    (D(1963, 10, 19), "Douglas-Home", False),
    (D(1964, 10, 16), "Wilson", False),
    (D(1970, 6, 19), "Heath", False),
    (D(1974, 3, 4), "Wilson", False),
)

# General elections: (year, first polling day or None, date the new parliament first met or None).
# GB elections (to 1796): year from the parliament list; polling days not on the pages read;
# first meeting read only where amendment A needs it. UK from 1802: polling days from the
# general-election list; first meeting where amendment A needs it.
ELECTIONS: tuple[tuple[int, dt.date | None, dt.date | None], ...] = (
    (1715, None, None),
    (1722, None, None),
    (1727, None, None),
    (1734, None, None),
    (1741, None, D(1741, 12, 1)),
    (1747, None, None),
    (1754, None, None),
    (1761, None, D(1761, 5, 19)),
    (1768, None, D(1768, 5, 10)),
    (1774, None, None),
    (1780, None, None),
    (1784, None, None),
    (1790, None, None),
    (1796, None, None),
    (1802, D(1802, 7, 5), None),
    (1806, D(1806, 10, 29), D(1806, 12, 13)),  # "summoned to meet on 13 December 1806"
    (1807, D(1807, 5, 4), None),
    (1812, D(1812, 10, 5), None),
    (1818, D(1818, 6, 17), None),
    (1820, D(1820, 3, 6), None),
    (1826, D(1826, 6, 7), D(1826, 11, 14)),
    (1830, D(1830, 7, 29), D(1830, 10, 26)),
    (1831, D(1831, 4, 28), None),
    (1832, D(1832, 12, 10), None),
    (1835, D(1835, 1, 6), D(1835, 2, 19)),  # "summoned to meet on 19 February 1835"
    (1837, D(1837, 7, 24), None),
    (1841, D(1841, 6, 29), None),
    (1847, D(1847, 7, 29), None),
    (1852, D(1852, 7, 7), D(1852, 11, 4)),
    (1857, D(1857, 3, 27), D(1857, 4, 30)),
    (1859, D(1859, 4, 28), None),
    (1865, D(1865, 7, 11), D(1866, 2, 1)),
    (1868, D(1868, 11, 17), None),
    (1874, D(1874, 1, 31), None),
    (1880, D(1880, 3, 31), None),
    (1885, D(1885, 11, 24), None),
    (1886, D(1886, 7, 1), None),
    (1892, D(1892, 7, 4), None),
    (1895, D(1895, 7, 13), None),
    (1900, D(1900, 9, 26), None),
    (1906, D(1906, 1, 12), None),
    (1910, D(1910, 1, 15), None),
    (1910, D(1910, 12, 3), None),
    (1918, D(1918, 12, 14), None),
    (1945, D(1945, 7, 5), None),
    (1950, D(1950, 2, 23), None),
    (1951, D(1951, 10, 25), None),
    (1955, D(1955, 5, 26), None),
    (1959, D(1959, 10, 8), None),
    (1964, D(1964, 10, 15), None),
    (1966, D(1966, 3, 31), None),
    (1970, D(1970, 6, 18), None),
    (1974, D(1974, 2, 28), None),
    (1974, D(1974, 10, 10), None),
)

SOURCES = {  # cached file -> revision id (English Wikipedia, read 2026-12-15)
    "List_of_prime_ministers_of_the_United_Kingdom.html": 1391524146,
    "First_Lord_of_the_Treasury.html": 1386448621,
    "List_of_parliaments_of_Great_Britain.html": 1314025862,
    "List_of_parliaments_of_the_United_Kingdom.html": 1367006250,
    "List_of_United_Kingdom_general_elections.html": 1379240486,
    "9th_Parliament_of_Great_Britain.html": 1371105900,
    "12th_Parliament_of_Great_Britain.html": 1374115011,
    "13th_Parliament_of_Great_Britain.html": 1391348380,
    "3rd_Parliament_of_the_United_Kingdom.html": 1307735386,
    "8th_Parliament_of_the_United_Kingdom.html": 1381224350,
    "9th_Parliament_of_the_United_Kingdom.html": 1381224285,
    "12th_Parliament_of_the_United_Kingdom.html": 1344959865,
    "16th_Parliament_of_the_United_Kingdom.html": 1379854743,
    "17th_Parliament_of_the_United_Kingdom.html": 1389856937,
    "List_of_MPs_elected_in_the_1865_United_Kingdom_general_election.html": 1363693838,
    # read, no date used: the 19th Parliament title redirected to the 1865 general-election
    # article (no meeting date on it; review of #607)
    "19th_Parliament_of_the_United_Kingdom.html": 1389427001,
}
FIRST_MET_SOURCE = {
    1741: "9th_Parliament_of_Great_Britain.html",
    1761: "12th_Parliament_of_Great_Britain.html",
    1768: "13th_Parliament_of_Great_Britain.html",
    1806: "3rd_Parliament_of_the_United_Kingdom.html",
    1826: "8th_Parliament_of_the_United_Kingdom.html",
    1830: "9th_Parliament_of_the_United_Kingdom.html",
    1835: "12th_Parliament_of_the_United_Kingdom.html",
    1852: "16th_Parliament_of_the_United_Kingdom.html",
    1857: "17th_Parliament_of_the_United_Kingdom.html",
    1865: "List_of_MPs_elected_in_the_1865_United_Kingdom_general_election.html",
}

# spans (month indices)
DOSE_EARLY = (ym(1716, 1), ym(1920, 12))  # amendment A: D defined from 1716-01
DOSE_LATE = (ym(1950, 1), ym(1975, 12))
LEG = ((ym(1721, 1), ym(1920, 12)), (ym(1960, 1), ym(1975, 12)))  # outcome months (guard)
STRICT = ((ym(1721, 1), ym(1917, 12)), (ym(1960, 1), ym(1975, 1)))  # shown
FROM_1825 = ((ym(1825, 4), ym(1920, 12)), (ym(1960, 1), ym(1975, 12)))  # shown: stale years out
STALE_END = ym(1825, 4)  # outcome months before it: three-share and GRS index (stale cell)
GRID = (ym(1721, 1), ym(1975, 12))
SKIP, HOLD = 2, 6  # position held in months m+2 .. m+7


# ------------------------------------------------------------------ the rule


def window_status(appt: dt.date, died: bool, year: int, first_poll: dt.date | None,
                  first_met: dt.date | None) -> str:  # fmt: skip
    """One election against one appointment: 'in' (inside the rule-1 window), 'out', or
    'unknown' (a date the rule needs is missing). Amendment A's order: only appointments in the
    election year or the year after can be inside; before the first polling day is out; a death
    in office is out; up to 90 days after the first polling day is in whatever the meeting date;
    otherwise the first meeting decides."""
    if appt.year not in (year, year + 1):
        return "out"
    if first_poll is not None and appt < first_poll:
        return "out"
    if died:
        return "out"
    if first_poll is not None and appt <= first_poll + dt.timedelta(days=WINDOW_DAYS):
        return "in"
    if first_met is None:
        return "unknown"
    if appt > first_met + dt.timedelta(days=WINDOW_DAYS):
        return "out"
    if first_poll is None and appt.year == year and appt < first_met:
        return "unknown"  # cannot tell whether polling had started
    return "in"


def classify(
    appt: dt.date,
    died: bool,
    elections: Sequence[tuple[int, dt.date | None, dt.date | None]] = ELECTIONS,
) -> str:
    """'event' (outside a general election) or 'election'. Raises if a needed date is missing."""
    st = [window_status(appt, died, *e) for e in elections]
    if "in" in st:
        return "election"
    if "unknown" in st:
        raise ValueError(f"rule needs a date not on the pages read: {appt}")
    return "event"


def event_months(
    appts: Sequence[tuple[dt.date, str, bool]] = APPOINTMENTS,
) -> tuple[dict[int, int], list[dict[str, Any]]]:
    """D: month -> number of events (W41's binary dose uses > 0); and the per-change table."""
    d: dict[int, int] = {}
    table = []
    for a, who, died in appts:
        c = classify(a, died)
        table.append({"date": a.isoformat(), "head": who, "died_outgoing": died, "class": c})
        if c == "event":
            d[ym_of(a)] = d.get(ym_of(a), 0) + 1
    return d, table


def dose_defined(m: int) -> bool:
    return DOSE_EARLY[0] <= m <= DOSE_EARLY[1] or DOSE_LATE[0] <= m <= DOSE_LATE[1]


def position(dm: Mapping[int, int], t: int, shift: int = 0) -> float:
    """P(t) = number of event months among t-7 .. t-2 (binary per month); NaN if any of those dose
    months (shifted back by `shift`) is outside the defined dose span."""
    ks = [t - shift - k for k in range(SKIP, SKIP + HOLD)]
    if not all(dose_defined(k) for k in ks):
        return float("nan")
    return float(sum(1 for k in ks if dm.get(k, 0) > 0))


def grid(dm: Mapping[int, int], spans: Sequence[tuple[int, int]]) -> np.ndarray:
    """(T, 1) position grid over GRID, NaN outside `spans` (rows of the design)."""
    lo, hi = GRID
    out = np.full((hi - lo + 1, 1), np.nan)
    for a, b in spans:
        for t in range(a, b + 1):
            out[t - lo, 0] = position(dm, t)
    return out


def stale_rows() -> np.ndarray:
    lo, hi = GRID
    return np.arange(lo, hi + 1) < STALE_END


def props(dm: Mapping[int, int], table: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Dose-side counts only."""
    g = grid(dm, LEG)[:, 0]
    ok = np.isfinite(g)
    x = g[ok]
    lo = GRID[0]
    rows = np.arange(GRID[0], GRID[1] + 1)[ok]

    def in_leg(m: int) -> bool:
        return any(a - SKIP - HOLD + 1 <= m <= b - SKIP for a, b in LEG)

    ev = [r for r in table if r["class"] == "event" and in_leg(ym_of(D.fromisoformat(r["date"])))]
    el = [
        r for r in table if r["class"] == "election" and in_leg(ym_of(D.fromisoformat(r["date"])))
    ]
    eras = {}
    for a, b, lab in ((ym(1721, 1), ym(1811, 2), "1721-1811 (three shares)"),
                      (ym(1811, 3), ym(1825, 3), "1811-1825 (GRS, smoothed)"),
                      (ym(1825, 4), ym(1920, 12), "1825-1920"), (ym(1960, 1), ym(1975, 12), "1960-1975")):  # fmt: skip
        sel = (rows >= a) & (rows <= b)
        evm = {m for m in dm if a - SKIP - HOLD + 1 <= m <= b - SKIP and dm[m] > 0}
        eras[lab] = {"rows": int(sel.sum()), "event_months": len(evm),
                     "rows_pos": int((x[sel] > 0).sum()), "mean_p": float(x[sel].mean())}  # fmt: skip
    _ = lo
    return {
        "rows": int(ok.sum()),
        "years": float(ok.sum() / 12),
        "events": len(ev),
        "event_months": len({ym_of(D.fromisoformat(r["date"])) for r in ev}),
        "at_election": len(el),
        "rows_pos": int((x > 0).sum()),
        "share_pos": float((x > 0).mean()),
        "mean_p": float(x.mean()),
        "sd_p": float(x.std()),
        "max_p": float(x.max()),
        "acf1": sr.acf(x, 1),
        "acf3": sr.acf(x, 3),
        "acf6": sr.acf(x, 6),
        "acf12": sr.acf(x, 12),
        "stale_rows": int((ok & stale_rows()).sum()),
        "eras": eras,
    }


# ------------------------------------------------------------------ the stale noise cell


_STALE: np.ndarray | None = None
_ORIG_SYNTH = pc.synth_noise


def _synth_stale(
    rng: np.random.Generator, t: int, m: int, s: int, cell: Any, ppy: int = 1
) -> np.ndarray:
    """powercalib1.synth_noise, with the rows flagged in _STALE replaced by a unit-variance AR(1)
    (monthly coefficient STALE_PHI; the card's stale cell). Other rows unchanged."""
    e = _ORIG_SYNTH(rng, t, m, s, cell, ppy)
    if _STALE is None or len(_STALE) != t:
        return e
    a = pc.ar1(rng, t, (m, s), STALE_PHI)
    return np.where(_STALE[:, None, None], a, e)


def set_stale(rows: np.ndarray | None) -> None:
    """Switch the stale cell on (rows = bool mask over the grid) or off (None)."""
    global _STALE
    _STALE = rows
    pc.synth_noise = _synth_stale if rows is not None else _ORIG_SYNTH


CELLS: tuple[dict[str, Any], ...] = (
    *sr.CELLS,
    {"name": "stale", "df": None, "w_slow": 0.0, "stale": True},
)


# ------------------------------------------------------------------ sources (needs the cache)


def _page_text(name: str) -> str:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    t = (cache_root() / CACHE_REL / name).read_text(encoding="utf-8")
    return t


def _plain(t: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>|<sup.*?</sup>", " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def _long(d: dt.date) -> str:
    return f"{d.day} {d.strftime('%B')} {d.year}"


_MONTHS = {d.strftime("%B"): i for i, d in enumerate((D(2000, k, 1) for k in range(1, 13)), 1)}


def poll_starts(text: str) -> set[dt.date]:
    """First days of the polling ranges on the general-election list ('5 July – 28 August 1802',
    '7–31 July 1852', '10 December 1832 – 8 January 1833') and single polling days."""
    out: set[dt.date] = set()
    rng = re.compile(
        r"(\d{1,2})(?: ([A-Z][a-z]+))?(?: (\d{4}))?\s*[–-]\s*(\d{1,2}) ([A-Z][a-z]+) (\d{4})"
    )
    for a, ma, ya, _b, mb, yb in rng.findall(text):
        mon, yr = (ma or mb), int(ya or yb)
        if mon in _MONTHS:
            out.add(D(yr, _MONTHS[mon], int(a)))
    for a, mon, yr in re.findall(r"(\d{1,2}) ([A-Z][a-z]+) (\d{4})", text):
        if mon in _MONTHS:
            out.add(D(int(yr), _MONTHS[mon], int(a)))
    return out


def check_sources() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Every transcribed date must appear on the cached page it came from (revision ids too)."""
    raw = {n: _page_text(n) for n in SOURCES}
    for n, rev in SOURCES.items():
        if f'"wgRevisionId":{rev}' not in raw[n]:
            raise ValueError(f"revision id changed: {n}")
    pm = _plain(raw["List_of_prime_ministers_of_the_United_Kingdom.html"])
    fl = _plain(raw["First_Lord_of_the_Treasury.html"])
    el = _plain(raw["List_of_United_Kingdom_general_elections.html"])
    missing = []
    for a, who, _ in APPOINTMENTS:
        page = fl if a.year < 1721 else pm
        if _long(a) not in page:
            missing.append(f"appointment {a} {who}")
    starts = poll_starts(el)
    for y, fp, fm in ELECTIONS:
        if fp is not None and y >= 1802 and fp not in starts:
            missing.append(f"polling {fp}")
        if fm is not None:
            src = _plain(raw[FIRST_MET_SOURCE[y]])
            if _long(fm) not in src and _long(fm) not in raw[FIRST_MET_SOURCE[y]]:
                missing.append(f"first met {fm}")
    if missing:
        raise ValueError(f"dates not found on the cached pages: {missing}")
    return {"pages": len(SOURCES), "appointments": len(APPOINTMENTS), "elections": len(ELECTIONS)}


# ------------------------------------------------------------------ run


def _job(args: tuple[str, int, int]) -> tuple[str, int, dict[str, Any]]:  # pragma: no cover
    name, ci, nd = args
    dm, _ = event_months()
    spans = {"guard": LEG, "from 1825-04 (shown)": FROM_1825, "strict leg (shown)": STRICT}[
        name.split(":")[0]
    ]
    g = grid(dm, spans)
    cell = CELLS[ci]
    set_stale(stale_rows() if cell.get("stale") else None)
    try:
        r = sr.guard_power(g, 12, "market", LAGS, nd, cell)
    finally:
        set_stale(None)
    return name, ci, r


def run(workers: int = WORKERS) -> dict[str, Any]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    dm, table = event_months()
    out: dict[str, Any] = {
        "z": Z,
        "mechanisms": MECHANISMS,
        "events": table,
        "props": props(dm, table),
    }
    jobs = [("guard", ci, NULL_GUARD) for ci in range(len(CELLS))]
    jobs += [("from 1825-04 (shown)", 0, NULL_SHOWN), ("strict leg (shown)", 0, NULL_SHOWN)]
    with get_context("spawn").Pool(workers) as pool:
        res = pool.map(_job, jobs, chunksize=1)
    out["power"] = {}
    for name, _ci, r in res:
        out["power"].setdefault(name, []).append(r)
    return out


def guard_of(o: Mapping[str, Any]) -> dict[str, Any]:
    new = sr.lowest(o["power"]["guard"])
    best = max(EARLIER_BEST.values())
    return {"new": new, "best_earlier": best, "go": bool(new >= 0.70 and new >= 2 * best)}


# ------------------------------------------------------------------ report


def report_md(o: Mapping[str, Any]) -> str:
    p = o["props"]
    L = ["# cabinet-uk-long-1 step 1: event dose and dose-only power (no outcome read)", "",
         f"Bar 0.10 / {o['mechanisms']} mechanisms, z {o['z']:.3f}. Code `research/lib/cabinetuklong1.py`. "
         "Synthetic outcomes only; the Bank of England workbook was not opened. Event dates: English Wikipedia "
         "(CC BY-SA 4.0) list and parliament pages, revision ids in the code.", "",
         "## Changes of Prime Minister and the rule (card rule 1, amendment A)", "",
         "| Appointment | New head | Outgoing died in office | Class |", "|---|---|---|---|"]  # fmt: skip
    for r in o["events"]:
        L.append(
            f"| {r['date']} | {r['head']} | {'yes' if r['died_outgoing'] else ''} | {r['class']} |"
        )
    L += ["", "## Dose properties on the untouched leg (outcome months 1721-01 .. 1920-12, 1960-01 .. 1975-12)", "",
          f"- Rows {p['rows']} ({p['years']:.1f} years); events {p['events']} in {p['event_months']} event months "
          f"(changes at a general election in the leg's dose span: {p['at_election']}).",
          f"- Position P (event months among t-7 .. t-2): rows with P > 0 {p['rows_pos']} ({100 * p['share_pos']:.1f}%), "
          f"mean {p['mean_p']:.3f}, SD {p['sd_p']:.3f}, max {p['max_p']:.0f}; acf1 {p['acf1']:.3f}, acf3 {p['acf3']:.3f}, "
          f"acf6 {p['acf6']:.3f}, acf12 {p['acf12']:.3f}. Rows in the stale span (before 1825-04): {p['stale_rows']}.", "",
          "| Era (outcome months) | Rows | Event months (dose) | Rows with P > 0 | Mean P |", "|---|---:|---:|---:|---:|"]  # fmt: skip
    for k, v in p["eras"].items():
        L.append(
            f"| {k} | {v['rows']} | {v['event_months']} | {v['rows_pos']} | {v['mean_p']:.3f} |"
        )
    L += ["", "## Power at a pooled (per-year) IR, against each design's own null critical value", "",
          "Reading (i): mean t / sqrt(years); reading (ii): direct annualised Sharpe of the implied position. "
          "Power in %: at z / at the own critical value.", "",
          "| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |",
          "|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|"]  # fmt: skip
    for name, res in o["power"].items():
        nd = NULL_GUARD if name == "guard" else NULL_SHOWN
        for r in res:
            cells = []
            for x in r["readings"]:
                cells += [f"{100 * x['t_power_z']:.1f} / {100 * x['t_power_crit']:.1f}",
                          f"{100 * x['s_power_z']:.1f} / {100 * x['s_power_crit']:.1f}"]  # fmt: skip
            L.append(f"| {name} | {r['cell']} | {r['years']:.1f} | {r['rows_n']} | {r['null_crit']:.3f} ({nd:,}) | {r['ratio_t']:.3f} | {r['ratio_s']:.3f} | "
                     + " | ".join(cells) + f" | {100 * sr.analytic(0.30, r['years'], r['null_crit']):.1f} |")  # fmt: skip
    g = o["guard"]
    L += ["", "## Step-1 stop rule (card)", "",
          f"- Guard figure: lowest power at pooled IR 0.30 over the four cells and both readings, untouched leg, own critical value: **{100 * g['new']:.1f}%**.",
          f"- Earlier best (power-floor-1, W41 / W41n lower readings): {100 * g['best_earlier']:.1f}%; twice: {200 * g['best_earlier']:.1f}%.",
          f"- Needs >= 70% and >= twice the earlier best: **{'GO (the lead decides step 2)' if g['go'] else 'STOP at step 1'}**."]  # fmt: skip
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    js = RESULTS / "cabinet-uk-long-1-step1.json"
    if argv[1:2] == [
        "events"
    ]:  # dose only: the rule on the transcribed dates, checked on the pages
        print(json.dumps(check_sources()))
        dm, table = event_months()
        for r in table:
            print(r)
        print(json.dumps(props(dm, table), indent=1))
        return
    if argv[1:2] == ["report"]:
        o = json.loads(js.read_text())
    else:
        o = {"sources": check_sources(), **run()}
        o["guard"] = guard_of(o)
        js.write_text(json.dumps(o, indent=1) + "\n")
    (RESULTS / "cabinet-uk-long-1-step1.md").write_text(report_md(o))
    print(report_md(o))


if __name__ == "__main__":
    main(sys.argv)
