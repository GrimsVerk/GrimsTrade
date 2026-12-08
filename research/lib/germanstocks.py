"""german-audit-1: parser and coverage audit of the CFS German share database 1870-1914.

    uv run python -I research/lib/germanstocks.py audit <data_dir> <out_dir> [--sample N]

Data: "Historische Geld- und Kapitalmarktdatenbank des Center for Financial Studies" (Eube,
Weigt, Mueller), CC BY-SA 4.0: six exchange workbooks (`Berlin.xls` ... `Muenchen.xls`) and the
notes file `Anmerkungen.pdf`, downloaded by hand by the owner. The notes are read from a
`pdftotext -layout` copy (`anm_layout.txt`) in the output folder. Nothing is fetched.

Counts and data properties only: this module computes no return of any firm or portfolio, no
signal and no signal-sorted statistic, and the report prints no price row. Checklist and rules:
`research/german-lit-1.md` (Part 2); results: `research/german-audit-1.md`.

Layout (datadescr.doc): one workbook per exchange, 13 industry sheets; column 0 MONAT, column 1
JAHR, row 0 holds the series codes from column 2 on; MONAT 1-12 = month-end price in percent of
par, 77 = capital (100,000 Mark), 88 = dividend (percent), 99 = note number. A code is exchange
letter + industry letter + the firm's name code. Berlin stores some cells as text with a decimal
comma.
"""

from __future__ import annotations

import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

EXCHANGES = {
    "B": "Berlin",
    "F": "Frankfurt",
    "H": "Hamburg",
    "K": "Koeln",
    "L": "Leipzig",
    "M": "Muenchen",
}
INDUSTRIES = set("BSTEMIGHCPAXL")
CAPITAL, DIVIDEND, NOTE = 77, 88, 99
STOP = 1914 * 12 + 5  # 1914-06, the last month used (checklist H1)
GAP = 3  # months without a price before a series counts as ended (C4)
NUM_RE = re.compile(r"^-?\d+(?:,\d+)?$")

# Exit classes (checklist C1)
CLASS_NAMES = {
    1: "name change / conversion (series continues)",
    2: "merger with terms",
    3: "merger or takeover without terms",
    4: "voluntary liquidation",
    5: "bankruptcy",
    6: "nationalisation",
    7: "moved: still quoted on another exchange",
    8: "reorganisation, series continues",
    9: "no note or only 'Notiz eingestellt'",
}
# Terminal values by class, percent change from the last price (C3 and I2); None = no exit
# (class 1, 7, 8) or a documented value from the notes (kept as "documented").
SENSITIVITY = {
    "base": {2: "terms", 3: 0.0, 4: 0.0, 5: -100.0, 6: "terms", 9: -30.0},
    "optimistic": {2: "terms", 3: 0.0, 4: 0.0, 5: -50.0, 6: "terms", 9: 0.0},
    "pessimistic": {2: "terms", 3: -30.0, 4: -30.0, 5: -100.0, 6: "terms", 9: -100.0},
}


def ym(year: int, month: int) -> int:
    return year * 12 + month - 1


def ym_str(k: int) -> str:
    return f"{k // 12}-{k % 12 + 1:02d}"


# ---------------------------------------------------------------- parsing (A5, A6)


@dataclass
class Series:
    exchange: str
    code: str
    sheet: str
    prices: dict[int, float] = field(default_factory=dict)
    capital: dict[int, float] = field(default_factory=dict)
    dividend: dict[int, float] = field(default_factory=dict)
    note: dict[int, float] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return self.code[2:]

    @property
    def industry(self) -> str:
        return self.code[1:2]


@dataclass
class ParseLog:
    text_converted: int = 0
    text_bad: list[tuple[str, int]] = field(default_factory=list)  # (code, year)
    nonpositive_prices: int = 0
    odd_monat: Counter[str] = field(default_factory=Counter)


def to_number(ctype: int, value: Any) -> tuple[float | None, str]:
    """One cell -> (number or None, kind). Kinds: num, text, empty, bad.

    xlrd ctypes: 0 empty, 1 text, 2 number, 6 blank; others are treated as bad.
    """
    if ctype in (0, 6):
        return None, "empty"
    if ctype == 2:
        return float(value), "num"
    if ctype == 1:
        s = str(value).strip()
        if not s:
            return None, "empty"
        if NUM_RE.match(s):
            return float(s.replace(",", ".")), "text"
        return None, "bad"
    return None, "bad"


Cell = tuple[int, Any]  # (xlrd ctype, value)


def parse_sheet(
    exchange: str, sheet: str, rows: Sequence[Sequence[Cell]], log: ParseLog
) -> list[Series]:
    """Parse one sheet given as rows of (ctype, value) cells; row 0 is the header."""
    if not rows:
        return []
    header = rows[0]
    out = [Series(exchange, str(c[1]).strip(), sheet) for c in header[2:]]
    for row in rows[1:]:
        if len(row) < 2 or row[0][0] != 2 or row[1][0] != 2:
            log.odd_monat["no MONAT/JAHR"] += 1
            continue
        monat, year = int(row[0][1]), int(row[1][1])
        for s, cell in zip(out, row[2:], strict=False):
            v, kind = to_number(cell[0], cell[1])
            if kind == "text":
                log.text_converted += 1
            elif kind == "bad":
                log.text_bad.append((s.code, year))
            if v is None:
                continue
            if 1 <= monat <= 12:
                if v <= 0:
                    log.nonpositive_prices += 1
                    continue
                s.prices[ym(year, monat)] = v
            elif monat == CAPITAL:
                s.capital[year] = v
            elif monat == DIVIDEND:
                s.dividend[year] = v
            elif monat == NOTE:
                s.note[year] = v
            else:
                log.odd_monat[str(monat)] += 1
    return out


def read_workbook(path: Path, exchange: str, log: ParseLog) -> list[Series]:
    import xlrd  # type: ignore[import-untyped]  # local: only the CLI needs it

    wb = xlrd.open_workbook(str(path))
    out: list[Series] = []
    for sh in wb.sheets():
        rows = [
            [(sh.cell_type(r, c), sh.cell_value(r, c)) for c in range(sh.ncols)]
            for r in range(sh.nrows)
        ]
        out.extend(parse_sheet(exchange, sh.name, rows, log))
    return out


def is_placeholder(code: str) -> bool:
    return len(code) <= 2 or set(code[2:]) == {"X"}


@dataclass
class Hygiene:
    dropped: list[tuple[str, str, int]]  # (code, sheet, number of values held)
    duplicates: list[tuple[str, int, int]]  # (code, overlapping months, disagreeing months)
    off_sheet: list[tuple[str, str]]  # (code, sheet) where the industry letter is not the sheet's


def clean(series: list[Series], sheet_letters: dict[str, str]) -> tuple[list[Series], Hygiene]:
    """Drop placeholder/bare columns and in-workbook repeats (A6); keep the first copy."""
    kept: list[Series] = []
    seen: dict[tuple[str, str], Series] = {}
    hy = Hygiene([], [], [])
    for s in series:
        n_vals = len(s.prices) + len(s.capital) + len(s.dividend) + len(s.note)
        if is_placeholder(s.code):
            hy.dropped.append((s.code, s.sheet, n_vals))
            continue
        key = (s.exchange, s.code)
        if key in seen:
            first = seen[key]
            both = set(first.prices) & set(s.prices)
            bad = sum(1 for k in both if first.prices[k] != s.prices[k])
            only = len(set(first.prices) ^ set(s.prices))
            hy.duplicates.append((s.code, len(both), bad + only))
            continue
        seen[key] = s
        want = sheet_letters.get(s.sheet)
        if want and s.industry != want:
            hy.off_sheet.append((s.code, s.sheet))
        kept.append(s)
    return kept, hy


# ---------------------------------------------------------------- firms and dedup (D1-D4)


@dataclass
class Firm:
    name: str
    series: dict[str, Series]  # exchange -> series
    home: str = ""

    def first(self) -> int:
        return min(min(s.prices) for s in self.series.values() if s.prices)

    def last(self) -> int:
        return max(max(s.prices) for s in self.series.values() if s.prices)

    @property
    def home_prices(self) -> dict[int, float]:
        return self.series[self.home].prices


def home_exchange(series: dict[str, Series]) -> str:
    """D2: Berlin if quoted there in at least half of the firm's listed months, else most months."""
    months: set[int] = set()
    for s in series.values():
        months |= set(s.prices)
    if not months:
        return sorted(series)[0]
    if "B" in series and 2 * len(series["B"].prices) >= len(months):
        return "B"
    return max(sorted(series), key=lambda e: len(series[e].prices))


def build_firms(series: Iterable[Series]) -> dict[str, Firm]:
    by: dict[str, dict[str, Series]] = defaultdict(dict)
    for s in series:
        if s.prices:
            by[s.name][s.exchange] = s
    firms = {n: Firm(n, d) for n, d in by.items()}
    for f in firms.values():
        f.home = home_exchange(f.series)
    return firms


def cross_listing_checks(firm: Firm) -> dict[str, Any]:
    """D1: industry letter, capital (>= 90% of overlapping years) and dividends (all) agree."""
    ss = list(firm.series.values())
    inds = {s.industry for s in ss}
    cap_pairs = cap_agree = div_pairs = div_agree = 0
    for i in range(len(ss)):
        for j in range(i + 1, len(ss)):
            a, b = ss[i], ss[j]
            for y in set(a.capital) & set(b.capital):
                cap_pairs += 1
                cap_agree += math.isclose(a.capital[y], b.capital[y], rel_tol=1e-6, abs_tol=1e-9)
            for y in set(a.dividend) & set(b.dividend):
                div_pairs += 1
                div_agree += math.isclose(a.dividend[y], b.dividend[y], rel_tol=1e-6, abs_tol=1e-9)
    return {
        "industry_ok": len(inds) == 1,
        "capital_ok": cap_pairs == 0 or cap_agree >= 0.9 * cap_pairs,
        "dividend_ok": div_agree == div_pairs,
        "cap_pairs": cap_pairs,
        "div_pairs": div_pairs,
    }


def cross_price_consistency(firm: Firm, tol: float = 0.05) -> tuple[int, int]:
    """D4: (months quoted on two exchanges, of which abs log price ratio > tol), all pairs."""
    ss = list(firm.series.values())
    n = big = 0
    for i in range(len(ss)):
        for j in range(i + 1, len(ss)):
            a, b = ss[i].prices, ss[j].prices
            for k in set(a) & set(b):
                n += 1
                big += abs(math.log(a[k] / b[k])) > tol
    return n, big


# ---------------------------------------------------------------- stale prices (E1-E4)


def equal_runs(prices: dict[int, float]) -> list[tuple[int, int]]:
    """Maximal runs of consecutive month-ends with the same price: (start month, length >= 2)."""
    out: list[tuple[int, int]] = []
    ks = sorted(prices)
    i = 0
    while i < len(ks):
        j = i
        while j + 1 < len(ks) and ks[j + 1] == ks[j] + 1 and prices[ks[j + 1]] == prices[ks[i]]:
            j += 1
        if j > i:
            out.append((ks[i], j - i + 1))
        i = j + 1
    return out


def stale_months(prices: dict[int, float]) -> set[int]:
    """E1: months whose price equals the previous month-end's price."""
    return {k for k, v in prices.items() if prices.get(k - 1) == v}


def valid_months(prices: dict[int, float], min_run: int = 3) -> set[int]:
    """E2: months with a price, minus every month inside a run of >= min_run equal month-ends,
    minus every firm-year whose listed months are more than half stale or blank."""
    bad: set[int] = set()
    for start, n in equal_runs(prices):
        if n >= min_run:
            bad |= set(range(start, start + n))
    if not prices:
        return set()
    lo, hi = min(prices), max(prices)
    stale = stale_months(prices)
    out = set(prices) - bad
    for y in range(lo // 12, hi // 12 + 1):
        listed = [k for k in range(ym(y, 1), ym(y, 12) + 1) if lo <= k <= hi]
        poor = sum(1 for k in listed if k not in prices or k in stale)
        if listed and 2 * poor > len(listed):
            out -= set(listed)
    return out


def eligible_months(valid: set[int], need: int = 13, first_ok: int | None = None) -> set[int]:
    """B3: holding month t is eligible when month-ends t-13 .. t-1 (the 12-1 signal window and
    the holding month's starting price) are all valid: no look at the holding month itself."""
    out: set[int] = set()
    for t in sorted({k + 1 for k in valid}):
        window = range(t - need, t)
        if first_ok is not None and window.start < first_ok:
            continue
        if all(k in valid for k in window):
            out.add(t)
    return out


def window_start(counts: dict[int, int], lo: int, hi: int, floor: int = 100) -> int | None:
    """B4: the first month m >= lo such that every month in m..hi has >= floor eligible firms."""
    start: int | None = None
    for k in range(hi, lo - 1, -1):
        if counts.get(k, 0) >= floor:
            start = k
        else:
            break
    return start


# ---------------------------------------------------------------- notes file (C1, D6)


@dataclass
class Note:
    code: str
    industry: str
    exchanges: str
    text: str  # the firm's whole block (all columns), joined lines
    name: str = ""


ROW_RE = re.compile(
    r"^(?P<name>\S.*?)\s{2,}(?P<code>[A-ZÄÖÜ0-9][A-ZÄÖÜ0-9/.\-]{1,9})\s+"
    r"(?P<ind>[BSTEMIGHCPAXL])(?P<ex>(?:\s+[FBHKLM](?=\s|$))*)(?P<rest>.*)$"
)


def parse_notes(text: str, known: set[str] | None = None) -> dict[str, Note]:
    """Split the notes (pdftotext -layout) into firm blocks keyed by name code.

    A firm row has the name at the left margin, the code, the industry letter and the exchange
    marks; following lines (until the next firm row or page header) belong to that firm. With
    `known`, a row's code must be a known name code (or start one, for slash codes)."""
    notes: dict[str, Note] = {}
    cur: Note | None = None
    for line in text.splitlines():
        if "Börsenplatz" in line or "Kürzel" in line:
            cur = None
            continue
        m = ROW_RE.match(line)
        code = m.group("code") if m else ""
        if m and (known is None or code in known or code.split("/")[0] in known):
            if code in notes:
                cur = notes[code]
                cur.text += "\n" + line
            else:
                ex = "".join(m.group("ex").split())
                cur = Note(code, m.group("ind"), ex, line, m.group("name").strip())
                notes[code] = cur
            continue
        if cur is not None and line.strip():
            cur.text += "\n" + line
    return notes


KEYS: list[tuple[int, re.Pattern[str]]] = [
    (
        6,
        re.compile(
            r"verstaatlich|Verstaatlichung|an den Staat|vom Staat|durch die Stadt|"
            r"durch den Staat|Staatsbahn",
            re.I,
        ),
    ),
    (5, re.compile(r"Konkurs|Konkours", re.I)),
    (4, re.compile(r"(?<!Teil)Liquidation|liquidiert|aufgelöst|Auflösung", re.I)),
    (
        23,
        re.compile(
            r"Fusion|fusioniert|Übernahme|übernommen|aufgegangen|Aktientausch|"
            r"Verschmelzung|verschmolzen|einverleibt",
            re.I,
        ),
    ),
    (1, re.compile(r"firmiert|neue Firma|Umfirmierung|umbenannt|Namensänderung", re.I)),
    # a repayment or sale of the assets with no other word: a liquidation with terms
    (
        4,
        re.compile(
            r"Rückzahlung|Verkauf des Gesellschaftsvermögens|Geschäftsbetrieb\b.*eingestellt",
            re.I,
        ),
    ),
]
TERMS_RE = re.compile(
    r"\d+\s*:\s*\d+|zu\s+(?:ca\.\s*)?\d+(?:,\d+)?\s*%|Rückzahlung|ausbezahlt|"
    r"Auszahlung|Ausszahlung",
    re.I,
)
STOPPED_RE = re.compile(r"Notiz\b.{0,25}eingestellt|Einstellung der\s+(?:\S+\s+)?Notiz", re.I)
YEAR_RE = re.compile(r"\b(18[6-9]\d|19(?:0\d|1[0-4]))\b")


def classify_exit(note: Note | None, exit_year: int, moved: bool) -> tuple[int, dict[str, Any]]:
    """C1 by keyword, in a fixed order: nationalised (state or city purchase), bankrupt,
    liquidated, merged (2 with terms, 3 without), renamed, then repayment-only (4).

    The whole firm block is searched (a merger keyword in an exiting firm's block is taken to be
    its own exit). `kw_year` is the year on the keyword's line nearest the exit year; `far`
    marks a gap of more than three years (counted in the record, not reclassified)."""
    info: dict[str, Any] = {"note": note is not None, "kw_year": None, "terms": False}
    info["far"] = False
    if moved:
        return 7, info
    if note is None:
        return 9, info
    lines = note.text.splitlines()
    for cls, pat in KEYS:
        line = next((ln for ln in lines if pat.search(ln)), None)
        if line is None:
            continue
        years = [int(y) for y in YEAR_RE.findall(line)]
        near = min(years, key=lambda y: abs(y - exit_year)) if years else None
        info["kw_year"] = near
        info["far"] = near is not None and abs(near - exit_year) > 3
        info["terms"] = bool(TERMS_RE.search(line))
        if cls == 23:
            return (2 if info["terms"] else 3), info
        return cls, info
    info["stopped"] = bool(STOPPED_RE.search(note.text))
    return 9, info


# ---------------------------------------------------------------- audit


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_manifest(data_dir: Path) -> list[str]:
    """A1: re-hash every file the owner's MANIFEST.txt lists; return the mismatches."""
    bad = []
    for line in (data_dir / "MANIFEST.txt").read_text().splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 5:
            continue
        name = parts[0].split("/")[-1]
        want = parts[4].split()[-1]
        if sha256(data_dir / name) != want:
            bad.append(name)
    return bad


SHEET_LETTERS = {
    "Bank": "B",
    "Versicherung": "S",
    "Trans": "T",
    "Transport": "T",
    "Elektro": "E",
    "Maschine": "M",
    "Metall": "I",
    "Bergbau": "G",
    "Bau": "H",
    "Chemie": "C",
    "Papier": "P",
    "Brau": "A",
    "Sonst": "X",
    "Textil": "L",
}


def decade(y: int) -> str:
    return f"{y // 10 * 10}s"


def audit(data_dir: Path, out_dir: Path, sample: int = 20, seed: int = 20261208) -> dict[str, Any]:
    R: dict[str, Any] = {}
    R["A1_manifest_mismatches"] = verify_manifest(data_dir)
    if R["A1_manifest_mismatches"]:
        raise SystemExit(f"manifest mismatch: {R['A1_manifest_mismatches']}")
    log = ParseLog()
    raw: list[Series] = []
    for ex, fname in EXCHANGES.items():
        raw.extend(read_workbook(data_dir / f"{fname}.xls", ex, log))
    series, hy = clean(raw, SHEET_LETTERS)
    R["A5"] = {
        "columns_raw": dict(Counter(s.exchange for s in raw)),
        "columns_kept": dict(Counter(s.exchange for s in series)),
        "series_with_prices": dict(Counter(s.exchange for s in series if s.prices)),
        "price_months": dict(Counter({e: 0 for e in EXCHANGES}))
        | {e: sum(len(s.prices) for s in series if s.exchange == e) for e in EXCHANGES},
        "price_months_total": sum(len(s.prices) for s in series),
        "text_cells_converted": log.text_converted,
        "text_cells_bad": len(log.text_bad),
        "nonpositive_prices_dropped": log.nonpositive_prices,
        "odd_monat_rows": dict(log.odd_monat),
        "series_by_sheet": {
            f"{e}:{sh}": n for (e, sh), n in Counter((x.exchange, x.sheet) for x in series).items()
        },
    }
    R["A6"] = {
        "dropped": hy.dropped,
        "duplicates_in_workbook": hy.duplicates,
        "off_sheet_codes": len(hy.off_sheet),
        "off_sheet_examples": hy.off_sheet[:10],
    }

    firms = build_firms(series)
    names = set(firms)
    R["D1"] = {
        "firms": len(firms),
        "by_n_exchanges": dict(sorted(Counter(len(f.series) for f in firms.values()).items())),
    }
    review = []
    for f in firms.values():
        if len(f.series) > 1:
            c = cross_listing_checks(f)
            if not (c["industry_ok"] and c["capital_ok"] and c["dividend_ok"]):
                review.append((f.name, c))
    multi = [f for f in firms.values() if len(f.series) > 1]
    R["D1"]["multi"] = len(multi)
    R["D1"]["review_list"] = len(review)
    R["D1"]["review_reasons"] = dict(
        Counter(
            k for _, c in review for k in ("industry_ok", "capital_ok", "dividend_ok") if not c[k]
        )
    )
    R["D1"]["review_codes"] = sorted(n for n, _ in review)
    R["D2"] = {"home": dict(Counter(f.home for f in firms.values()))}
    pairs = big = 0
    flagged = 0
    for f in multi:
        n, b = cross_price_consistency(f)
        pairs += n
        big += b
        flagged += n > 0 and 4 * b > n
    R["D4"] = {
        "two_exchange_firm_months": pairs,
        "share_abs_log_ratio_gt_5pct": round(big / pairs, 4) if pairs else None,
        "firms_gt5pct_in_over_quarter_of_months": flagged,
    }

    # B1 / B2: coverage per exchange and year (series level) and deduplicated firms per year
    cov: dict[str, dict[int, int]] = {e: Counter() for e in EXCHANGES}
    fm: dict[str, dict[int, int]] = {e: Counter() for e in EXCHANGES}
    for s in series:
        for y in {k // 12 for k in s.prices}:
            cov[s.exchange][y] += 1
        for k in s.prices:
            fm[s.exchange][k // 12] += 1
    R["B1_series_per_year"] = {e: dict(sorted(v.items())) for e, v in cov.items()}
    R["B1_price_months_per_year"] = {e: dict(sorted(v.items())) for e, v in fm.items()}
    dec_firms: dict[int, int] = Counter()
    for f in firms.values():
        for y in {k // 12 for k in f.home_prices}:
            dec_firms[y] += 1
    R["B1_dedup_firms_per_year"] = dict(sorted(dec_firms.items()))
    early: dict[str, dict[str, int]] = {}
    for y in range(1870, 1877):
        per_month = [
            sum(1 for f in firms.values() if ym(y, m) in f.home_prices) for m in range(1, 13)
        ]
        early[str(y)] = {"min": min(per_month), "max": max(per_month)}
    R["B2_firms_per_month_1870_1876"] = early

    # E: stale prices on the home series
    runs: Counter[int] = Counter()
    stale_n: dict[str, Counter[int]] = defaultdict(Counter)
    tot_n: dict[str, Counter[int]] = defaultdict(Counter)
    for s in series:
        st = stale_months(s.prices)
        for k in s.prices:
            tot_n[s.exchange][k // 12 // 10 * 10] += 1
            stale_n[s.exchange][k // 12 // 10 * 10] += k in st
        for _, n in equal_runs(s.prices):
            runs[n] += 1
    R["E1_stale_share_by_exchange_decade"] = {
        e: {str(d): round(stale_n[e][d] / tot_n[e][d], 3) for d in sorted(tot_n[e])}
        for e in EXCHANGES
    }
    R["E1_run_lengths_all_series"] = dict(sorted(runs.items()))
    R["E1_stale_share_all"] = round(
        sum(sum(c.values()) for c in stale_n.values())
        / sum(sum(c.values()) for c in tot_n.values()),
        4,
    )

    # E2 / E3 / B3 / B4 on home series; caps per tercile need capital: price x capital (G3)
    valid: dict[str, set[int]] = {}
    removed_months = Counter[int]()
    removed_by_ex = Counter[str]()
    total_by_ex = Counter[str]()
    for f in firms.values():
        v = valid_months(f.home_prices)
        valid[f.name] = v
        for k in set(f.home_prices) - v:
            removed_months[k // 12] += 1
            removed_by_ex[f.home] += 1
        total_by_ex[f.home] += len(f.home_prices)
    R["E3"] = {
        "home_months": sum(total_by_ex.values()),
        "removed": sum(removed_months.values()),
        "removed_share_by_home_exchange": {
            e: round(removed_by_ex[e] / total_by_ex[e], 3) for e in sorted(total_by_ex)
        },
        "removed_per_year": dict(sorted(removed_months.items())),
    }
    # size terciles by market cap (price x capital) per year, among home series with both
    cap_months = cap_cover = 0
    terc_stale: dict[int, list[int]] = {0: [0, 0], 1: [0, 0], 2: [0, 0]}
    by_year_caps: dict[int, list[tuple[float, str]]] = defaultdict(list)
    for f in firms.values():
        s = f.series[f.home]
        for k in s.prices:
            cap_months += 1
            cap = s.capital.get(k // 12)
            if cap is not None and cap > 0:
                cap_cover += 1
        for y in {k // 12 for k in s.prices}:
            cap = s.capital.get(y)
            ks = [k for k in s.prices if k // 12 == y]
            if cap and ks:
                by_year_caps[y].append((s.prices[max(ks)] * cap, f.name))
    terc_of: dict[tuple[str, int], int] = {}
    for y, lst in by_year_caps.items():
        lst.sort()
        n = len(lst)
        for i, (_, name) in enumerate(lst):
            terc_of[(name, y)] = min(2, 3 * i // n)
    for f in firms.values():
        st = stale_months(f.home_prices)
        for k in f.home_prices:
            t = terc_of.get((f.name, k // 12))
            if t is not None:
                terc_stale[t][0] += k in st
                terc_stale[t][1] += 1
    R["G3_capital_coverage_home_months"] = round(cap_cover / cap_months, 4)
    R["E1_stale_share_by_size_tercile"] = {
        ["small", "mid", "large"][t]: round(a / b, 3) if b else None
        for t, (a, b) in terc_stale.items()
    }

    elig_count: Counter[int] = Counter()
    first_ok = ym(1875, 12)
    elig_by_firm: dict[str, set[int]] = {}
    for f in firms.values():
        e = eligible_months(valid[f.name], first_ok=first_ok)
        elig_by_firm[f.name] = e
        for t in e:
            elig_count[t] += 1
    start = window_start(elig_count, ym(1877, 1), ym(1899, 12))
    R["B4"] = {
        "start": ym_str(start) if start is not None else None,
        "eligible_min_1877_1899": min(
            elig_count.get(k, 0) for k in range(ym(1877, 1), ym(1900, 1))
        ),
        "eligible_by_jan": {str(y): elig_count.get(ym(y, 1), 0) for y in range(1877, 1915)},
        "eligible_1914_06": elig_count.get(STOP, 0),
    }
    # E4: share of eligible firm-months (primary window) whose price equals the previous month
    e4n = e4s = 0
    lo = start if start is not None else ym(1877, 1)
    for f in firms.values():
        st = stale_months(f.home_prices)
        for t in elig_by_firm[f.name]:
            if lo <= t <= ym(1899, 12):
                e4n += 1
                e4s += (t - 1) in st
        # the formation month-end t-1 is the eligible firm's last known price
    R["E4"] = {
        "eligible_firm_months_primary": e4n,
        "share_formation_price_equal_previous": round(e4s / e4n, 4) if e4n else None,
    }

    # B1 entries/endings, H1/H2
    entries: Counter[int] = Counter()
    endings: Counter[int] = Counter()
    for f in firms.values():
        entries[f.first() // 12] += 1
        if f.last() < STOP - GAP:
            endings[f.last() // 12] += 1
    R["B1_entries_per_year"] = dict(sorted(entries.items()))
    R["B1_endings_per_year"] = dict(sorted(endings.items()))
    R["H2"] = {
        e: {
            "1914-05": sum(1 for s in series if s.exchange == e and ym(1914, 5) in s.prices),
            "1914-06": sum(1 for s in series if s.exchange == e and ym(1914, 6) in s.prices),
            "1914-07": sum(1 for s in series if s.exchange == e and ym(1914, 7) in s.prices),
            "after_1914-07": sum(
                1 for s in series if s.exchange == e and any(k > ym(1914, 7) for k in s.prices)
            ),
        }
        for e in EXCHANGES
    }
    gaps = 0
    for f in firms.values():
        ks = sorted(f.home_prices)
        gaps += sum(1 for a, b in zip(ks, ks[1:], strict=False) if b - a > GAP + 1)
    R["C4_interior_gaps_gt3m_home"] = gaps

    # B3 vs IPO benchmark (Berlin firms first quoted per period)
    berlin_first = Counter[str]()
    for f in firms.values():
        if "B" in f.series and f.series["B"].prices:
            y = min(f.series["B"].prices) // 12
            for lo_, hi_ in ((1870, 1883), (1884, 1896), (1897, 1914)):
                if lo_ <= y <= hi_:
                    berlin_first[f"{lo_}-{hi_}"] += 1
    R["B3_berlin_first_quotes"] = dict(berlin_first)

    # C: exits and classes
    notes_txt = (out_dir / "anm_layout.txt").read_text()
    notes = parse_notes(notes_txt, names)
    R["D6"] = {
        "notes_rows": len(notes),
        "firms_without_notes_row": len(names - {n.split("/")[0] for n in notes}),
    }
    mism = []
    for code, nt in notes.items():
        firm_ = firms.get(code.split("/")[0])
        if firm_ is None:
            continue
        have = set(firm_.series)
        marked = set(nt.exchanges)
        if have != marked:
            mism.append(code)
    R["D6"]["exchange_set_mismatch"] = len(mism)
    exits = []
    for f in firms.values():
        last = f.last()
        if last >= STOP - GAP:
            continue
        # firm level: the last quote over all exchanges, so a move to another exchange (class 7)
        # is not a firm exit; it is counted at series level below
        note_ = notes.get(f.name)
        cls, info = classify_exit(note_, last // 12, False)
        exits.append({"firm": f.name, "last": last, "home": f.home, "cls": cls, **info})
    # class 7 at series level: home series ends (> GAP months before STOP) but the firm goes on
    moved_series = sum(
        1
        for f in firms.values()
        if max(f.home_prices) < STOP - GAP and f.last() > max(f.home_prices) + GAP
    )
    R["C7_home_series_continued_elsewhere"] = moved_series
    R["C1_exits"] = len(exits)
    R["C2_by_class"] = dict(sorted(Counter(x["cls"] for x in exits).items()))
    R["C2_by_class_exchange"] = {
        e: dict(sorted(Counter(x["cls"] for x in exits if x["home"] == e).items()))
        for e in EXCHANGES
    }
    R["C2_by_class_decade"] = {
        d: dict(sorted(Counter(x["cls"] for x in exits if decade(x["last"] // 12) == d).items()))
        for d in sorted({decade(x["last"] // 12) for x in exits})
    }
    R["C2_rail_1879_1884"] = dict(
        sorted(
            Counter(
                x["cls"]
                for x in exits
                if 1879 <= x["last"] // 12 <= 1884
                and firms[x["firm"]].series[x["home"]].industry == "T"
            ).items()
        )
    )
    R["C5_class9_share_by_decade"] = {
        d: round(sum(1 for x in xs if x["cls"] == 9) / len(xs), 3)
        for d, xs in sorted(
            {
                dd: [x for x in exits if decade(x["last"] // 12) == dd]
                for dd in {decade(x["last"] // 12) for x in exits}
            }.items()
        )
    }
    n9 = sum(1 for x in exits if x["cls"] == 9)
    R["C5_class9_share_all"] = round(n9 / len(exits), 4) if exits else None
    prim = [x for x in exits if ym(1877, 1) <= x["last"] <= ym(1899, 12)]
    R["C5_class9_share_1877_1899"] = (
        round(sum(1 for x in prim if x["cls"] == 9) / len(prim), 4) if prim else None
    )
    R["C5_exits_1877_1899"] = len(prim)
    R["C1_class9_with_note_row"] = sum(1 for x in exits if x["cls"] == 9 and x["note"])
    R["C1_class9_notiz_eingestellt"] = sum(1 for x in exits if x["cls"] == 9 and x.get("stopped"))
    R["C1_keyword_year_far_from_exit"] = sum(1 for x in exits if x["far"])
    pre97 = [x for x in exits if x["last"] // 12 < 1897]
    R["C6_merger_share_pre1897"] = (
        round(sum(1 for x in pre97 if x["cls"] in (2, 3)) / len(pre97), 4) if pre97 else None
    )
    R["C7_1873_1879_by_class"] = dict(
        sorted(Counter(x["cls"] for x in exits if 1873 <= x["last"] // 12 <= 1879).items())
    )

    # B5: Berlin cohorts; an exit is any class but 1 and 7 within 60 months of the first quote
    by_firm_cls = {x["firm"]: x for x in exits}

    def cohort(y0: int, y1: int) -> dict[str, Any]:
        n = ended = ended_any = 0
        for f in firms.values():
            if "B" not in f.series or not f.series["B"].prices:
                continue
            fb = min(f.series["B"].prices)
            if not y0 <= fb // 12 <= y1:
                continue
            n += 1
            x = by_firm_cls.get(f.name)
            if x and x["last"] < fb + 60:
                ended_any += 1
                ended += x["cls"] not in (1, 7)
        return {
            "firms": n,
            "ended_within_5y": ended,
            "share": round(ended / n, 3) if n else None,
            "ended_any_class": ended_any,
        }

    R["B5"] = {
        "1872": cohort(1872, 1872),
        "1870-1883": cohort(1870, 1883),
        "1884-1896": cohort(1884, 1896),
    }
    pre1900 = [f for f in firms.values() if f.first() < ym(1900, 1)]
    R["B6"] = {
        "firms_quoted_before_1900": len(pre1900),
        "of_which_run_to_1914": sum(1 for f in pre1900 if f.last() >= STOP - GAP),
    }

    # I1 / I2
    R["I1_class9_share"] = R["C5_class9_share_all"]
    R["I2_sensitivity_classes"] = {
        k: {str(c): v for c, v in d.items()} for k, d in SENSITIVITY.items()
    }
    R["I2_exits_by_class"] = R["C2_by_class"]

    # F: dividends
    fy = fdiv = fzero = fhigh = fnoprice = 0
    f5: dict[str, Counter[str]] = defaultdict(Counter)
    f5n: dict[str, Counter[str]] = defaultdict(Counter)
    for f in firms.values():
        s = f.series[f.home]
        years = {k // 12 for k in s.prices}
        for y in years:
            fy += 1
            f5n[f.home][decade(y)] += 1
            if y in s.dividend:
                fdiv += 1
                f5[f.home][decade(y)] += 1
                fzero += s.dividend[y] == 0
                fhigh += s.dividend[y] > 50
        fnoprice += sum(1 for y in s.dividend if y not in years)
    R["F1"] = {
        "home_firm_years": fy,
        "with_dividend": fdiv,
        "zero_dividend": fzero,
        "dividend_over_50pct": fhigh,
        "dividend_years_without_price": fnoprice,
        "firm_years_quoted_without_dividend": fy - fdiv,
    }
    R["F5_dividend_coverage"] = {
        e: {d: round(f5[e][d] / f5n[e][d], 3) for d in sorted(f5n[e])} for e in sorted(f5n)
    }
    R["F4_notes_geschaeftsjahr_mentions"] = len(
        re.findall(r"Geschäftsjahr|Geschäftsj\.|Gesch\.-?J", notes_txt)
    )

    # G: capital changes, jumps (counts only), rights issues
    jumps = matched = 0
    for f in firms.values():
        p = f.home_prices
        note_ = notes.get(f.name)
        note_years = {int(y) for y in YEAR_RE.findall(note_.text)} if note_ else set()
        for k in p:
            if k - 1 in p and abs(math.log(p[k] / p[k - 1])) > 0.7:
                jumps += 1
                matched += (k // 12) in note_years or (k // 12 - 1) in note_years
    R["G2"] = {"jumps_abs_log_gt_0.7": jumps, "with_note_in_that_or_prior_year": matched}
    ke_rows = len(re.findall(r"\s(18[6-9]\d|19(?:0\d|1[0-4]))\s+[+-]\d+\s+\d+", notes_txt))
    bzv_rows = len(re.findall(r"\s\d+:\d+\s+(?:\d+\.\d+\.\d+\s+)?\d+(?:,\d+)?%", notes_txt))
    R["G1_G4"] = {
        "capital_change_rows": ke_rows,
        "zusammenlegung_mentions": len(re.findall(r"Zusammenlegung|zusammengelegt", notes_txt)),
        "rows_with_ratio_and_price": bzv_rows,
    }
    # A3: series switching to Mark per share
    ms = []
    for code, nt in notes.items():
        if re.search(r"Mark\s*/\s*Stück|M\s*/\s*Stück|M\.\s*pro\s*Stück|Mark pro Stück", nt.text):
            ms.append(code)
    R["A3_mark_per_share_codes"] = sorted(ms)
    R["D5_share_line_mentions"] = {
        k: len(re.findall(p, notes_txt))
        for k, p in {
            "Prioritaets": r"Prioritäts",
            "Vorzugs": r"Vorzugs|Vz\.\s*Akt",
            "Genuss": r"Genuss|Genuß",
            "junge Aktien": r"junge Aktien",
            "Lit. A/B": r"Lit\.\s*[AB]",
        }.items()
    }

    # C8 sample for the blind second pass (seeded)
    rng = random.Random(seed)
    pick = rng.sample(exits, min(sample, len(exits)))
    blind = [
        {
            "id": i + 1,
            "firm": x["firm"],
            "last_quote": ym_str(x["last"]),
            "note_block": notes[x["firm"]].text if x["firm"] in notes else None,
        }
        for i, x in enumerate(pick)
    ]
    (out_dir / "c8_blind.json").write_text(json.dumps(blind, ensure_ascii=False, indent=1))
    (out_dir / "c8_key.json").write_text(
        json.dumps({str(i + 1): x["cls"] for i, x in enumerate(pick)})
    )
    (out_dir / "exits.json").write_text(
        json.dumps([{**x, "last": ym_str(x["last"])} for x in exits], ensure_ascii=False)
    )
    (out_dir / "audit.json").write_text(json.dumps(R, ensure_ascii=False, indent=1, default=str))
    return R


def main(argv: Sequence[str]) -> int:
    if len(argv) >= 3 and argv[0] == "audit":
        sample = int(argv[argv.index("--sample") + 1]) if "--sample" in argv else 20
        r = audit(Path(argv[1]).expanduser(), Path(argv[2]).expanduser(), sample)
        print(json.dumps(r, ensure_ascii=False, indent=1, default=str))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
