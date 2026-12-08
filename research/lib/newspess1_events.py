"""Pure functions for news-pessimism-day-1 (card research/cards/news-pessimism-day-1.md)."""

from __future__ import annotations

import bisect
import csv
import math
import re
from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from typing import Any

from panicwords1_events import clean

TOK = re.compile(r"[a-z]+")
FIN_RE = re.compile(
    r"\b(stock\s+market|stock\s+exchange|wall\s+street|dow[\s-]+jones|stock\s+prices"
    r"|bond\s+market|curb\s+exchange)\b"
)
MIN_FIN_ARTICLES = 20
MIN_FIN_TOKENS = 2000
WINDOW = 250  # previous sessions for the standardisation
MIN_VALID = 200  # valid sessions needed in the window
SHIFTS: list[int] = list(range(25, 104, 2))  # earlier-dose calendars, in sessions
# NBER peak-to-trough months (first and last month of each recession), 1926-1963
RECESSIONS: list[tuple[tuple[int, int], tuple[int, int]]] = [
    ((1926, 10), (1927, 11)),
    ((1929, 8), (1933, 3)),
    ((1937, 5), (1938, 6)),
    ((1945, 2), (1945, 10)),
    ((1948, 11), (1949, 10)),
    ((1953, 7), (1954, 5)),
    ((1957, 8), (1958, 4)),
    ((1960, 4), (1961, 2)),
]


def negative_words(rows: Iterable[Mapping[str, str]], entry: str, category: str) -> frozenset[str]:
    """The dictionary's negative words (P20): entries with a non-empty `category` cell, lower case,
    the sense suffix '#n' removed. Column names come from the private registry."""
    out = set()
    for r in rows:
        if (r.get(category) or "").strip():
            w = (r.get(entry) or "").split("#", 1)[0].strip().lower()
            if w:
                out.add(w)
    return frozenset(out)


def read_negative_words(path: str, entry: str, category: str) -> frozenset[str]:
    with open(path, encoding="latin-1", newline="") as f:
        return negative_words(csv.DictReader(f), entry, category)


def scan_day(obj: Mapping[str, Any], name: str) -> date | None:
    """Publication day of one scan: `edition.date`, else the date that starts the file name."""
    for raw in ((obj.get("edition") or {}).get("date"), name.rsplit("/", 1)[-1][:10]):
        if isinstance(raw, str) and len(raw) >= 10:
            try:
                return date(int(raw[:4]), int(raw[5:7]), int(raw[8:10]))
            except ValueError:
                continue
    return None


def count_scan(obj: Mapping[str, Any], neg: frozenset[str]) -> list[int]:
    """[fin articles, fin tokens, fin negative, all articles, all tokens, all negative]."""
    out = [0] * 6
    for a in obj.get("full articles") or []:
        art = a.get("article") or ""
        if not art.strip():
            continue
        t = clean(a.get("headline") or "", art)
        toks = TOK.findall(t)
        n = len(toks)
        k = sum(1 for w in toks if w in neg)
        out[3] += 1
        out[4] += n
        out[5] += k
        if FIN_RE.search(t) is not None:
            out[0] += 1
            out[1] += n
            out[2] += k
    return out


def to_sessions(
    days: Mapping[date, Sequence[int]], sessions: Sequence[date]
) -> dict[date, list[int]]:
    """Pool each publication day into the first session on or after it (sessions sorted)."""
    out: dict[date, list[int]] = {}
    for d, v in days.items():
        i = bisect.bisect_left(sessions, d)
        if i == len(sessions):
            continue
        s = sessions[i]
        if i == 0 and d < s and (s - d).days > 7:
            continue  # before the first session's week: no previous session to bound it
        acc = out.setdefault(s, [0] * len(v))
        for j, x in enumerate(v):
            acc[j] += x
    return out


def raw_share(pooled: Mapping[date, Sequence[int]], fin: bool = True) -> dict[date, float]:
    """x(t) = negative / tokens; financial articles (validity floors) or all articles."""
    out: dict[date, float] = {}
    for s, v in pooled.items():
        if fin:
            if v[0] >= MIN_FIN_ARTICLES and v[1] >= MIN_FIN_TOKENS:
                out[s] = v[2] / v[1]
        elif v[4] > 0 and v[3] >= MIN_FIN_ARTICLES:
            out[s] = v[5] / v[4]
    return out


def standardise(x: Mapping[date, float], sessions: Sequence[date]) -> dict[date, float]:
    """z(t) = (x(t) - mean) / SD over the previous WINDOW sessions' valid x (>= MIN_VALID)."""
    out: dict[date, float] = {}
    for i in range(WINDOW, len(sessions)):
        s = sessions[i]
        if s not in x:
            continue
        past = [x[p] for p in sessions[i - WINDOW : i] if p in x]
        if len(past) < MIN_VALID:
            continue
        m = sum(past) / len(past)
        sd = math.sqrt(sum((p - m) ** 2 for p in past) / (len(past) - 1))
        if sd > 0:
            out[s] = (x[s] - m) / sd
    return out


def in_recession(d: date) -> bool:
    ym = (d.year, d.month)
    return any(a <= ym <= b for a, b in RECESSIONS)
