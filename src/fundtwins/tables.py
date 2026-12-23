"""Small readers for the tab-separated tables inside the filing data sets.

Everything dated after the cut-off goes straight to the sealed folder: it is written, never
printed, summarised or returned.
"""

from __future__ import annotations

import csv
import io
import re
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path

_NAMES = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC"
MONTHS = {_NAMES[i : i + 3]: i // 4 + 1 for i in range(0, 48, 4)}


def lines(chunks: Iterable[bytes]) -> Iterator[str]:
    rest = b""
    for c in chunks:
        parts = (rest + c).split(b"\n")
        rest = parts.pop()
        for p in parts:
            yield p.rstrip(b"\r").decode("utf-8", "replace")
    if rest:
        yield rest.rstrip(b"\r").decode("utf-8", "replace")


def rows(chunks: Iterable[bytes], want: Iterable[str]) -> Iterator[list[str]]:
    """The wanted columns, by header name whatever their order; missing columns come back empty."""
    it = lines(chunks)
    head = {
        h.strip().strip('"').lower(): i for i, h in enumerate(next(it).lstrip("\ufeff").split("\t"))
    }
    at = [head.get(w.lower(), -1) for w in want]
    n = len(head)
    for line in it:
        cells = line.split("\t")
        if len(cells) < n:
            continue
        yield [cells[i].strip().strip('"') if i >= 0 else "" for i in at]


def month(date: str) -> int | None:
    """Months since year 0 for 2025-06-30, 20250630 or 30-JUN-2025."""
    d = date.strip().upper()
    try:
        if len(d) >= 10 and d[4] == "-":
            return int(d[:4]) * 12 + int(d[5:7]) - 1
        if len(d) == 8 and d.isdigit():
            return int(d[:4]) * 12 + int(d[4:6]) - 1
        day, mon, year = d.split("-")
        return int(year) * 12 + MONTHS[mon] - 1
    except (ValueError, KeyError):
        return None


def month_name(m: int) -> str:
    return f"{m // 12}-{m % 12 + 1:02d}"


def number(text: str) -> float | None:
    try:
        v = float(text)
    except ValueError:
        return None
    return v if v == v and abs(v) != float("inf") else None


class Split:
    """Writes rows up to ``cut`` (a month number) to one file and later rows to the sealed one."""

    def __init__(self, open_path: Path, sealed_path: Path, header: list[str], cut: int) -> None:
        self.cut = cut
        self.counts = [0, 0]
        self._files: list[io.TextIOWrapper] = []
        self._writers = []
        for p in (open_path, sealed_path):
            p.parent.mkdir(parents=True, exist_ok=True)
            f = p.open("w", newline="", encoding="utf-8")
            self._files.append(f)
            w = csv.writer(f)
            w.writerow(header)
            self._writers.append(w)

    def write(self, when: int, row: list[object]) -> None:
        side = int(when > self.cut)
        self.counts[side] += 1
        self._writers[side].writerow(row)

    def close(self) -> None:
        for f in self._files:
            f.close()


FUND = re.compile(r"LegalEntity=(S\d{9})")
CLASS = re.compile(r"ShareClass=(C\d{9})")


def owner(row: Mapping[str, str]) -> tuple[str, str]:
    """Fund and share class a prospectus number belongs to. One filing covers many funds, and the
    number's own label is right far more often than the columns beside it."""
    f, c = FUND.search(row["dims"]), CLASS.search(row["dims"])
    fund = f[1] if f else row["series"]
    if c:
        return fund, c[1]
    return fund, row["class"] if fund == row["series"] else ""
