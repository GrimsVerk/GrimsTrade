"""Lane h8-cell-1: W100's shown as-known cells 2 and 2c rebuilt from the Board's weekly H.8
release archive (card research/cards/h8-cell-1.md, pushed before any number; record
research/h8-cell-1.md).

The archive vintage for a decision date D holds, for each observed month and each line, the value
printed by the newest sampled release (the last release dated in each month) on or before D that
prints a monthly column for that month. These vintages go through wide-60's frozen `asknown` and
cell code unchanged. The P8 vintages are read only for the comparison (DECISIONS 2026-12-08 (3)).
Nothing re-decides W100's verdict.

    uv run python -I research/lib/h8cell1.py fetch   # archive releases -> <cache>/h8-cell-1/
    uv run python -I research/lib/h8cell1.py         # comparisons and cell re-run -> results/
"""

from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import time
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

BASE = "https://www.federalreserve.gov/releases/h8/"
DIR = "h8-cell-1"
AGENT = "Mozilla/5.0 (compatible; research-script)"  # generic, no contact
DELAY = 3.5  # seconds between requests (>= 3 s)
FIRST_MONTH = (2003, 8)  # year-ago column of 2003-08 holds 2002-07, cell 2c's first window month
LAST_MONTH = (2025, 9)  # vintage of m+1 for the last cell row 2025-08
LINES = ("DEP", "LTD", "BOR")  # deposits, large time deposits, borrowings (billions, SA)
_MON = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
MONTHS = {m: i for i, m in enumerate(_MON)}

Series = dict[int, float]


def mi(y: int, m: int) -> int:
    """Month index as in wide27.mi (year * 12 + month - 1)."""
    return y * 12 + m - 1


# --- release list ---


def release_dates(text: str) -> list[str]:
    """`releaseDates.json` -> sorted release dates YYYYMMDD."""
    data = json.loads(text.lstrip("﻿"))
    return sorted(d for y in data for m in y["Months"] for d in m["Dates"])


def month_last(dates: Iterable[str], first: tuple[int, int] = FIRST_MONTH,
               last: tuple[int, int] = LAST_MONTH) -> dict[int, str]:  # fmt: skip
    """Month index -> the last release date in that month, for months first .. last."""
    out: dict[int, str] = {}
    lo, hi = mi(*first), mi(*last)
    for d in sorted(dates):
        m = mi(int(d[:4]), int(d[4:6]))
        if lo <= m <= hi:
            out[m] = d  # sorted: the last one wins
    return out


# --- parse one release ---

_TAB = re.compile(r"<table.*?</table>", re.S | re.I)
_TR = re.compile(r"<tr.*?</tr>", re.S | re.I)
_TD = re.compile(r"<t[hd][^>]*>.*?</t[hd]>", re.S | re.I)
_TAG = re.compile(r"<[^>]+>")
_HEAD = re.compile(r"^(\d{4})\s+([A-Z][a-z]{2})$")
_NUM = re.compile(r"^-?[\d,]+\.\d+$")


def _text(s: str) -> str:
    return " ".join(html.unescape(_TAG.sub(" ", s)).replace("\xa0", " ").split())


def _label(cell: str) -> str:
    """Row label without its line number and footnote number: '35 Large time deposits 2' ->
    'large time deposits'."""
    t = re.sub(r"^\d+\s+", "", cell.strip())
    t = re.sub(r"\s+\d+$", "", t)
    return t.lower()


def _line_of(label: str) -> str | None:
    if label == "deposits":
        return "DEP"
    if label in ("large time deposits", "large time"):
        return "LTD"
    if label == "borrowings":
        return "BOR"
    return None


def _table_rows(tab: str) -> list[list[str]]:
    return [[_text(c) for c in _TD.findall(tr)] for tr in _TR.findall(tab)]


def _heading_before(doc: str, start: int) -> str:
    return _text(doc[max(0, start - 1500) : start])[-400:]


def parse_release(doc: str) -> dict[str, Series]:
    """Release HTML -> {line: {month: value in billions}} from the first table headed
    'Assets and Liabilities of Commercial Banks in the United States ... Seasonally adjusted,
    billions of dollars' (monthly columns only), merged with its '(continued)' table."""
    out: dict[str, Series] = {}
    found = False
    for t in _TAB.finditer(doc):
        head = _heading_before(doc, t.start()).lower()
        key = head.rsplit("commercial banks in the united states", 1)
        if len(key) != 2 or "domestically" in key[0][-60:] or "foreign" in key[0][-60:]:
            continue
        tail = key[1]
        if "seasonally adjusted" not in tail or "not seasonally" in tail or "billions" not in tail:
            continue
        rows = _table_rows(t.group(0))
        cols = _month_cols(rows)
        if cols is None:
            continue
        found = True
        _take(rows, cols, out)
        if all(k in out for k in LINES):
            break
    if not found:
        return {}
    return out


def _month_cols(rows: Sequence[Sequence[str]]) -> dict[int, int] | None:
    """Column position -> month index, from the first row with 'YYYY Mon' heads."""
    for r in rows[:4]:
        cols = {}
        for i, c in enumerate(r):
            mt = _HEAD.match(c)
            if mt and mt.group(2) in MONTHS:
                cols[i] = mi(int(mt.group(1)), MONTHS[mt.group(2)] + 1)
        if cols:
            return cols
    return None


def _take(rows: Sequence[Sequence[str]], cols: Mapping[int, int], out: dict[str, Series]) -> None:
    """Fill out[line] from the rows whose label names a line. A label cell may carry the line
    number in its own cell (newer layout) or in the label text (older layout); values follow."""
    for r in rows:
        if not r:
            continue
        # label = first cell that is not a bare line number
        li = 0
        while li < len(r) and re.fullmatch(r"\d+", r[li] or ""):
            li += 1
        if li >= len(r):
            continue
        line = _line_of(_label(r[li]))
        if line is None or line in out:
            continue
        vals = r[li + 1 :]  # value cells follow the label; the head row is [Account, month1, ..]
        s: Series = {}
        for pos, m in cols.items():
            j = pos - 1
            if 0 <= j < len(vals) and _NUM.match(vals[j]):
                s[m] = float(vals[j].replace(",", ""))
        if s:
            out[line] = s


# --- archive vintages ---


def archive_vintages(rel: Mapping[int, Mapping[str, Series]], line: str) -> dict[int, Series]:
    """{release month: parsed release} -> {vintage month V: {obs month j: value}} where V's
    value for j comes from the newest release month <= V that prints j."""
    out: dict[int, Series] = {}
    cur: Series = {}
    for v in sorted(rel):
        cur = {**cur, **rel[v].get(line, {})}  # newer release overrides
        out[v] = dict(cur)
    return out


def printed_by(rel: Mapping[int, Mapping[str, Series]], v: int, line: str) -> set[int]:
    """Months the release of month v itself prints for the line."""
    return set(rel.get(v, {}).get(line, {}))


# --- fetch ---


def _get(url: str) -> bytes:  # pragma: no cover - network
    cmd = ["curl", "-sS", "-f", "-L", "-m", "180", "-A", AGENT, url]
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def _save(root: Path, rel: str, data: bytes, url: str) -> None:  # pragma: no cover - disk
    from grimstrade.cache import write_once

    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_once(root, rel, data, url)
    line = {"path": rel, "fetched_at": stamp, "url": url, "bytes": len(data),
            "sha256": sha256(data).hexdigest()}  # fmt: skip
    with (root / DIR / "manifest.jsonl").open("a") as f:
        f.write(json.dumps(line, sort_keys=True) + "\n")


def fetch() -> None:  # pragma: no cover - network
    from grimstrade.cache import cache_root

    root = cache_root()
    (root / DIR).mkdir(parents=True, exist_ok=True)
    lst = f"{DIR}/releaseDates.json"
    if not (root / lst).exists():
        _save(root, lst, _get(BASE + "releaseDates.json"), BASE + "releaseDates.json")
        time.sleep(DELAY)
    picks = month_last(release_dates((root / lst).read_text(encoding="utf-8-sig")))
    print(f"{len(picks)} releases to fetch", flush=True)
    for m in sorted(picks):
        d = picks[m]
        rel = f"{DIR}/releases/{d}/index.htm"
        if not (root / rel).exists():
            _save(root, rel, _get(f"{BASE}{d}/"), f"{BASE}{d}/")
            time.sleep(DELAY)
        doc = (root / rel).read_text(encoding="utf-8", errors="replace")
        sub = f"{DIR}/releases/{d}/h8.htm"
        if not parse_release(doc) and not (root / sub).exists():
            _save(root, sub, _get(f"{BASE}{d}/h8.htm"), f"{BASE}{d}/h8.htm")
            time.sleep(DELAY)
        print(d, flush=True)


def load_releases(root: Path) -> dict[int, dict[str, Series]]:  # pragma: no cover - cache
    picks = month_last(release_dates((root / DIR / "releaseDates.json").read_text("utf-8-sig")))
    out = {}
    for m, d in picks.items():
        p = root / DIR / "releases" / d
        doc = (p / "index.htm").read_text(encoding="utf-8", errors="replace")
        r = parse_release(doc)
        if not r and (p / "h8.htm").exists():
            r = parse_release((p / "h8.htm").read_text(encoding="utf-8", errors="replace"))
        out[m] = r
    return out


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:] == ["fetch"]:
        fetch()
