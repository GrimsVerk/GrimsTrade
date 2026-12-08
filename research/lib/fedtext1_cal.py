"""Lane fed-text-1, part A: a calendar of FOMC post-meeting statements and minutes dated by their
REAL release day, and the statement texts (card research/cards/fed-text-1.md).

Built from the Federal Reserve Board's own FOMC calendar pages, cached by data-wide-3
(`snaps.DW3_FED_PIN`: `fomchistorical1993..2020.htm`, `fomccalendars.htm`; the link pattern
follows `datawide3_run.STATEMENT` / `MINUTES`, widened to the 1994-1996 `/fomc/<date>default.htm`
links). Dating:

- a statement is dated by the date in its own release URL (the Board names a press release by the
  day it is issued: the announcement day, ~14:15 ET 1994-2012 and ~14:00 ET from 2013; the page's
  own "For release at" line is kept as `release_time_et` once fetched);
- minutes are dated by the "(Released <date>)" label next to their link (about three weeks after
  the meeting from 2005, after the next meeting before); no label: release date "-" (never the
  meeting day);
- transcripts (released with a five-year lag) are not in the calendar.

Statement texts are fetched from www.federalreserve.gov (public domain, "please cite to the Board";
robots.txt 404 on 2026-12-08, so no rule; website policies read the same day), one request every
DELAY seconds, generic User-Agent, into `<cache>/FT1_PIN/` with a manifest (url, bytes, sha256,
utc). Only statements released on or before LAST are fetched. The texts stay in the cache; the
repo gets the calendar (dates, URLs, hashes): `research/results/fed-text-1-calendar.csv`.

    uv run python -I research/lib/fedtext1_cal.py calendar   # parse + write the calendar
    uv run python -I research/lib/fedtext1_cal.py fetch      # fetch missing statement pages
"""

from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import sys
import time
import urllib.request
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import macro  # noqa: E402
import snaps  # noqa: E402

FT1_PIN = "fed-text-1/statements/2026-12-08"
BASE = "https://www.federalreserve.gov"
USER_AGENT = "grimstrade-research/0.1"
DELAY = 3.0  # seconds between requests
LAST = date(2025, 11, 7)  # last session before the protocol's train cut 2025-11-10
CALENDAR = HERE.parent / "results" / "fed-text-1-calendar.csv"
# Release URLs whose date is not the release day: linked URL -> (release day, URL to fetch).
CORRECTIONS = {
    # The June 27-28, 2007 statement lives at 20070618a.htm (redirected to pressreleases/
    # monetary20070618a.htm); the page is headed "June 28, 2007 FOMC statement"; 20070628a.htm
    # is a 404.
    "/newsevents/press/monetary/20070618a.htm": (
        date(2007, 6, 28),
        "/newsevents/press/monetary/20070618a.htm",
    ),
}

A_TAG = re.compile(r'<a\s[^>]*href="(?P<u>[^"]+)"[^>]*>(?P<lab>.*?)</a>', re.I | re.S)
DATE8 = re.compile(r"(?<!\d)((?:19|20)\d{6})(?!\d)")
STATEMENT_URL = re.compile(
    r"^/(?:fomc/\d{8}default\.htm"
    r"|boarddocs/press/(?:general|monetary)/\d{4}/\d{8}/(?:default\.htm)?"
    r"|newsevents/press/monetary/\d{8}[a-c]\.htm"
    r"|newsevents/pressreleases/monetary\d{8}[a-c]\.htm)$",
    re.I,
)
MINUTES_URL = re.compile(
    r"^(?:https?://www\.federalreserve\.gov)?/(?:monetarypolicy/fomcminutes\d{8}\.htm"
    r"|fomc/minutes/\d{8}\.htm|fomc/MINUTES/\d{4}/\d{8}min\.htm)(?:#.*)?$",
    re.I,
)
RELEASED = re.compile(r"Released\s+([A-Z][a-z]+)\.?\s+(\d{1,2}),\s+(\d{4})")
RELEASE_AT = re.compile(
    r"(?:for\s+(?:immediate\s+)?release\s+at|release\s+time:?)\s*(\d{1,2}:\d{2})\s*([ap])\.?\s*m",
    re.I,
)


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _d8(s: str) -> date:
    return date(int(s[:4]), int(s[4:6]), int(s[6:8]))


def _month_date(mon: str, day: str, year: str) -> date | None:
    for fmt in ("%B %d %Y", "%b %d %Y"):
        try:
            return datetime.strptime(f"{mon} {day} {year}", fmt).date()
        except ValueError:
            continue
    return None


@dataclass
class Doc:
    kind: str  # "statement" or "minutes"
    meeting: date  # the date in the link (statements: release day; minutes: meeting id)
    release: date | None
    basis: str
    url: str
    scheduled: str = "-"
    pages: set[str] = field(default_factory=set)


def page_docs(name: str, text: str) -> Iterable[Doc]:
    """Statements and minutes linked on one calendar page."""
    tags = list(A_TAG.finditer(text))
    for i, m in enumerate(tags):
        u, lab = m.group("u").strip(), _clean(m.group("lab"))
        d8 = DATE8.search(u)
        if not d8:
            continue
        if STATEMENT_URL.match(u):
            before = _clean(text[max(0, m.start() - 400) : m.start()])
            is_stmt = lab.lower() == "statement" or (
                lab.upper() == "HTML" and re.search(r"Statement:\s*(PDF\s*\|?)?\s*$", before)
            )
            if is_stmt:
                d, basis = _d8(d8.group(1)), "release URL date"
                if u in CORRECTIONS:
                    d, u = CORRECTIONS[u]
                    basis = "page heading date (URL date 2007-06-18 is wrong)"
                yield Doc("statement", d, d, basis, BASE + u, pages={name})
        elif MINUTES_URL.match(u) and not u.lower().endswith(".pdf"):
            nxt = tags[i + 1].start() if i + 1 < len(tags) else len(text)
            # the label sits right after the link (after a PDF link on current pages)
            window = _clean(text[m.end() : min(len(text), m.end() + 600)])
            stop = window.find("Minutes")
            rel = RELEASED.search(window if stop < 0 else window[:stop])
            del nxt
            rd = _month_date(*rel.groups()) if rel else None
            url = u.split("#")[0]
            url = url if url.startswith("http") else BASE + url
            yield Doc(
                "minutes",
                _d8(d8.group(1)),
                rd,
                "Released label" if rd else "no label",
                url.replace("http://", "https://"),
                pages={name},
            )


def fomc_day0s(root: Path | None = None) -> set[date]:
    path = (root or macro.cache_root()) / "derived" / "survey-2" / "fomc.csv"
    with path.open() as f:
        return {date.fromisoformat(r["day0"]) for r in csv.DictReader(f)}


def parse_calendar(folder: Path, day0s: set[date]) -> list[Doc]:
    """One row per statement (by release day) and per minutes (by meeting id); duplicates
    across pages merged. Statements: scheduled = their day is a scheduled FOMC day0. Minutes:
    scheduled = a scheduled day0 within 0..+2 days after the minutes' meeting id."""
    docs: dict[tuple[str, date], Doc] = {}
    pages = sorted(p for p in folder.glob("fomc*.htm"))
    for p in pages:
        for d in page_docs(p.name, p.read_text(errors="replace")):
            key = (d.kind, d.meeting)
            if key in docs:
                old = docs[key]
                old.pages |= d.pages
                if old.release is None and d.release is not None:
                    old.release, old.basis = d.release, d.basis
            else:
                docs[key] = d
    end = max(day0s)
    for d in docs.values():
        if d.meeting > end:
            d.scheduled = "-"  # after the survey-2 calendar (2025-12-10): not classified
        elif d.kind == "statement":
            d.scheduled = "yes" if d.meeting in day0s else "no"
        else:
            near = [x for x in day0s if 0 <= (x - d.meeting).days <= 2]
            d.scheduled = "yes" if near else "no"
    return sorted(docs.values(), key=lambda d: (d.meeting, d.kind))


def manifest(root: Path | None = None) -> dict[str, dict[str, object]]:
    path = (root or macro.cache_root()) / FT1_PIN / "manifest.jsonl"
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        out[r["url"]] = r
    return out


def local_name(d: Doc) -> str:
    return f"statement-{d.meeting:%Y%m%d}.htm"


def release_time(text: str) -> str:
    m = RELEASE_AT.search(_clean(text))
    if not m:
        return "-"
    hh, mm = m.group(1).split(":")
    h = int(hh) % 12 + (12 if m.group(2).lower() == "p" else 0)
    return f"{h:02d}:{mm}"


def write_calendar(docs: Sequence[Doc], root: Path | None = None) -> None:
    man = manifest(root)
    folder = (root or macro.cache_root()) / FT1_PIN
    with CALENDAR.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "kind",
                "meeting_id",
                "release_date",
                "release_basis",
                "release_time_et",
                "scheduled",
                "url",
                "bytes",
                "sha256",
            ]
        )
        for d in docs:
            r = man.get(d.url, {})
            rt = "-"
            if d.kind == "statement" and r:
                rt = release_time((folder / str(r["file"])).read_text(errors="replace"))
            w.writerow(
                [
                    d.kind,
                    d.meeting.isoformat(),
                    d.release.isoformat() if d.release else "-",
                    d.basis,
                    rt,
                    d.scheduled,
                    d.url,
                    r.get("bytes", "-"),
                    r.get("sha256", "-"),
                ]
            )


def fetch(docs: Sequence[Doc], root: Path | None = None) -> None:
    folder = (root or macro.cache_root()) / FT1_PIN
    folder.mkdir(parents=True, exist_ok=True)
    man = manifest(root)
    todo = [d for d in docs if d.kind == "statement" and d.meeting <= LAST and d.url not in man]
    print(f"{len(todo)} statement pages to fetch")
    with (folder / "manifest.jsonl").open("a") as mf:
        for i, d in enumerate(todo):
            req = urllib.request.Request(d.url, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(req, timeout=60) as resp:
                    body = resp.read()
                    final = resp.geturl()
            except Exception as e:  # noqa: BLE001
                print(f"  fail {d.url}: {e}")
                time.sleep(DELAY)
                continue
            name = local_name(d)
            (folder / name).write_bytes(body)
            rec = {
                "file": name,
                "url": d.url,
                "final_url": final,
                "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                "utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            mf.write(json.dumps(rec) + "\n")
            mf.flush()
            if i % 20 == 0:
                print(f"  {i + 1}/{len(todo)} {d.meeting} {len(body)} bytes", flush=True)
            time.sleep(DELAY)


def excel_date(x: object) -> date | None:
    if isinstance(x, (int, float)) and x == x:
        return date.fromordinal(date(1899, 12, 30).toordinal() + int(x))
    return None


def usmpd_minutes_days(root: Path | None = None) -> list[date]:
    """Minutes release days in the SF Fed USMPD (Acosta et al.), `Minutes` sheet, column Date."""
    import datawide2

    path = (root or macro.cache_root()) / snaps.DW3_SFFED_PIN / "USMPD.xlsx"
    rows = datawide2.read_xlsx_rows(path, "Minutes")
    out = [excel_date(r[0]) for r in rows[1:] if r]
    return sorted(d for d in out if d is not None)


def fill_minutes(docs: Sequence[Doc], usmpd: Sequence[date]) -> None:
    """Minutes without a Released label take the USMPD minutes release day 14..60 days after the
    meeting id (the first such day, if it is not nearer another meeting's minutes)."""
    for d in docs:
        if d.kind != "minutes" or d.release is not None:
            continue
        cand = [u for u in usmpd if 14 <= (u - d.meeting).days <= 60]
        if cand:
            d.release, d.basis = cand[0], "USMPD minutes date"


def build_docs(root: Path | None = None) -> list[Doc]:
    folder = (root or macro.cache_root()) / snaps.DW3_FED_PIN
    docs = parse_calendar(folder, fomc_day0s(root))
    fill_minutes(docs, usmpd_minutes_days(root))
    return docs


def summary(docs: Sequence[Doc]) -> None:
    st = [d for d in docs if d.kind == "statement"]
    mi = [d for d in docs if d.kind == "minutes"]
    print(
        f"statements {len(st)} ({st[0].meeting} .. {st[-1].meeting}); scheduled "
        f"{sum(d.scheduled == 'yes' for d in st)}, unscheduled "
        f"{sum(d.scheduled == 'no' for d in st)}"
    )
    print(
        f"minutes {len(mi)} ({mi[0].meeting} .. {mi[-1].meeting}); dated "
        f"{sum(d.release is not None for d in mi)}"
    )
    lags = sorted((d.release - d.meeting).days for d in mi if d.release is not None)
    if lags:
        print(
            f"minutes lag (release - meeting id), days: min {lags[0]} median "
            f"{lags[len(lags) // 2]} max {lags[-1]}"
        )


def _main(argv: Sequence[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else "calendar"
    docs = build_docs()
    summary(docs)
    if cmd == "fetch":
        fetch(docs)
    write_calendar(docs)


if __name__ == "__main__":
    _main(sys.argv)
