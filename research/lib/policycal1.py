"""Lane policy-calendar-1: public-release calendar of the FOMC Record of Policy Actions, 1967-1992.

Descriptive data lane (no card, no gate, no return statistic). Inputs are inputs-wide-1's cached
Board files (`IW1_PIN`): the year pages `fomchistorical<year>.htm` and the 272 Record PDFs
`fomcropa<yyyymmdd>.pdf` (federalreserve.gov, public domain; no new request is made here).

Each Record PDF opens with the Board's own press release ("For immediate release <date>" or
"For Use at 4:30 p.m. <date>", "... today released the attached record of policy actions taken
... at its meeting on <date>"). That printed date is the primary evidence for when the Record
became public. Where it cannot be read, the date is derived from the Board's stated lag rule and
marked `rule-derived`.

    uv run python -I research/lib/policycal1.py extract    # text layers -> cache (not the repo)
    uv run python -I research/lib/policycal1.py calendar   # writes research/results/policy-calendar-1.csv
    uv run python -I research/lib/policycal1.py quality    # text quality per era (counts only)

The text layers go to `<cache>/OUT_PIN/layout/` with a manifest (pdf and txt sha256). No text
is written to the repo; the calendar holds dates, file names, URLs and sha256 only.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import tomllib
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
IW1_PIN = "inputs-wide-1/2026-12-08/fed-fomc-historical"
OUT_PIN = "policy-calendar-1/2026-12-08"
CALENDAR = HERE.parent / "results" / "policy-calendar-1.csv"
BASE = "https://www.federalreserve.gov"
WORKERS = 3  # CPU cap: explicit, small
FIRST_YEAR, LAST_YEAR = 1967, 1992

MONTHS = (
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
)

# The Board's stated release rules (press-release covers; inputs-wide-1 quotes the Board's page):
# about 90 days after the meeting (schedule announced 1967-06-29), about 45 days (rule change at
# the 1975-03-18 meeting, announced 1975-03-24), then "a few days after the next regularly
# scheduled meeting" (decided at the 1976-05-18 meeting, announced 1976-05-24 with the record of
# the 1976-04-20 meeting, the first released under it).
RULE_45_FROM = date(1975, 3, 18)  # meetings from this one on: 45-day rule
RULE_NEXT_FROM = date(1976, 4, 20)  # meetings from this one on: next scheduled meeting + RULE_NEXT_DAYS
RULE_NEXT_DAYS = 3  # "a few days": our numeric reading, used only where no printed date exists

ERAS: tuple[tuple[str, date, date], ...] = (
    ("1967-01..1975-02 (90-day rule)", date(1967, 1, 1), date(1975, 3, 17)),
    ("1975-03..1976-03 (45-day rule)", date(1975, 3, 18), date(1976, 4, 19)),
    ("1976-04..1981 (after next meeting)", date(1976, 4, 20), date(1981, 12, 31)),
    ("1982-1992 (after next meeting)", date(1982, 1, 1), date(1992, 12, 31)),
)


# ----------------------------------------------------------------------------- paths


def cache_root() -> Path:
    env = os.environ.get("GRIMSTRADE_DATA")
    if env:
        return Path(env).expanduser()
    cfg = ROOT / "local.toml"
    if not cfg.exists():
        raise FileNotFoundError("set GRIMSTRADE_DATA or copy local.toml.example to local.toml")
    return Path(tomllib.loads(cfg.read_text())["cache"]["root"]).expanduser()


def src_dir(root: Path | None = None) -> Path:
    return (root or cache_root()) / IW1_PIN


def out_dir(root: Path | None = None) -> Path:
    return (root or cache_root()) / OUT_PIN


# ----------------------------------------------------------------------------- dates


def _osa(a: str, b: str) -> int:
    """Optimal-string-alignment distance (Levenshtein plus adjacent transposition)."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def month_number(word: str) -> int | None:
    """Month of a possibly abbreviated or OCR-damaged month name (one edit or swap allowed for
    full names of five letters or more), else None."""
    w = word.lower().rstrip(".")
    for i, m in enumerate(MONTHS, 1):
        if w == m or (len(w) >= 3 and m.startswith(w)):
            return i
    if len(w) >= 5:
        hits = [i for i, m in enumerate(MONTHS, 1) if len(m) >= 5 and _osa(w, m) <= 1]
        if len(hits) == 1:
            return hits[0]
    return None


DATE_RE = re.compile(r"([A-Za-z]{3,10})\.?\s+(\d{1,2})\s*[.,]?\s*,?\s*(19[6-9]\d)\b")


def find_dates(text: str) -> list[tuple[int, date]]:
    """(offset, date) of every 'Month d, yyyy' in `text` (OCR-tolerant), in order."""
    out = []
    for m in DATE_RE.finditer(text):
        mon = month_number(m.group(1))
        if mon is None:
            continue
        try:
            out.append((m.start(), date(int(m.group(3)), mon, int(m.group(2)))))
        except ValueError:
            continue
    return out


def _ws(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


# ----------------------------------------------------------------------------- the cover


RELEASE_LINE = re.compile(r"For\s+(?:immediate\s+)?(?:release|Use)\b", re.I)
RELEASE_TIME = re.compile(
    r"For\s+(?:Use|release)\s+(?:at|after)\s+(\d{1,2})\s*[:.]\s*(\d{2})\s*([ap])\.?\s*m\.?"
    r"(?:\s*,?\s*(E[DS]S?T))?",
    re.I,
)
RECORD_HEAD = re.compile(r"RECORD\s+OF\s+POLICY\s+ACTIONS")  # the heading, upper case
MEETING_PHRASE = re.compile(r"\bmeetings?\s+(?:held\s+)?(?:on|of)\s+(.{0,160}?(?:19[6-9]\d))", re.I | re.S)
ALSO_PHRASE = re.compile(r"also\s+includes?\s+(.{0,400}?(?:19[6-9]\d))", re.I | re.S)


@dataclass(frozen=True)
class Cover:
    release: date | None
    release_basis: str  # "release line" | "none"
    release_time: str  # "16:30" or "-"
    meetings: tuple[date, ...]  # last days of the meetings the release says it covers
    also: tuple[date, ...]  # dates in an "also includes policy actions taken ..." sentence
    cover_words: int
    corrected: bool  # the Board's scan carries a bracketed correction of a printed date


MONTH_FIX = re.compile(r"\b([A-Za-z]{3,10})(\s+\d{1,2}\s*,?)\s*\[([A-Za-z]{3,10})\]")
DAY_FIX = re.compile(r"\b(\d{1,2})\s*\[(\d{1,2})\]")


def apply_corrections(flat: str) -> tuple[str, bool]:
    """Use the Board's bracketed corrections: 'Arpil 3, [April] 1987' -> 'April 3, 1987',
    'January 11[16], 1972' -> 'January 16, 1972'."""
    out = MONTH_FIX.sub(r"\3\2", flat)
    out = DAY_FIX.sub(r"\2", out)
    return out, out != flat


def phrase_dates(phrase: str) -> list[date]:
    """Dates in 'November 25 and December 16-17, 1969' style phrases: each day takes the next
    year that follows it; a day range 'a-b' gives its last day b; the month carries forward."""
    s = _ws(phrase)
    out: list[date] = []
    pending: list[tuple[int, int]] = []
    mon: int | None = None
    tok_re = r"(19[6-9]\d)|([A-Za-z]{3,10})|(\d{1,2})(?:\s*-\s*(\d{1,2}))?"
    for tok in re.finditer(tok_re, s):
        if tok.group(1):
            year = int(tok.group(1))
            for m, d in pending:
                try:
                    out.append(date(year, m, d))
                except ValueError:
                    pass
            pending = []
        elif tok.group(2):
            m = month_number(tok.group(2))
            if m is not None:
                mon = m
        elif mon is not None and tok.group(3):
            day = int(tok.group(4) or tok.group(3))
            if day <= 31:
                pending.append((mon, day))
    return out


def parse_cover(text: str) -> Cover:
    head = RECORD_HEAD.search(text)
    cover = text[: head.start()] if head and head.start() < 6000 else text[:4000]
    flat, corrected = apply_corrections(_ws(cover))
    release: date | None = None
    basis = "none"
    rl = RELEASE_LINE.search(flat)
    if rl:
        ds = find_dates(flat[rl.start() : rl.start() + 200])
        if ds:
            release, basis = ds[0][1], "release line"
    tm = RELEASE_TIME.search(flat)
    rtime = "-"
    if tm:
        h, mi, ap = int(tm.group(1)), int(tm.group(2)), tm.group(3).lower()
        if ap == "p" and h < 12:
            h += 12
        rtime = f"{h:02d}:{mi:02d}"
    meetings = tuple(d for mp in MEETING_PHRASE.finditer(flat) for d in phrase_dates(mp.group(1)))
    ap_ = ALSO_PHRASE.search(flat)
    also = tuple(phrase_dates(ap_.group(1))) if ap_ else ()
    return Cover(release, basis, rtime, meetings, also, len(flat.split()), corrected)


# ----------------------------------------------------------------------------- year pages


H5 = re.compile(r"<h5>(.*?)</h5>", re.S)
ROPA_LINK = re.compile(r'href="(/monetarypolicy/files/fomcropa(\d{8})\.pdf)"')
SEE_REF = re.compile(r"Record of Policy Actions:\s*see\s*(.*?)Record", re.S)


@dataclass(frozen=True)
class Meeting:
    first: date
    last: date
    kind: str  # "meeting" | "conference call"
    title: str
    record_file: str  # fomcropa<yyyymmdd>.pdf of its own Record, or "" if none
    see: date | None  # "Record of Policy Actions: see <date> Record": that Record's last day


def _unentity(s: str) -> str:
    return _ws(s.replace("&nbsp;", " ").replace("&amp;", "&"))


def header_dates(title: str) -> tuple[date, date]:
    """First and last day of a year-page header like 'June 30-July 1 Meeting - 1982' or
    'October 21, 22, ..., and 30 Conference Calls - 1987'."""
    year = int(re.findall(r"(19[6-9]\d)", title)[-1])
    body = re.split(r"\s(?:Meeting|Conference Calls?)\b", title)[0]
    days: list[date] = []
    mon: int | None = None
    for tok in re.finditer(r"([A-Za-z]{3,10})|(\d{1,2})", body):
        if tok.group(1):
            m = month_number(tok.group(1))
            if m is not None:
                mon = m
        elif mon is not None:
            days.append(date(year, mon, int(tok.group(2))))
    return min(days), max(days)


def page_meetings(text: str) -> list[Meeting]:
    heads = list(H5.finditer(text))
    out = []
    for i, h in enumerate(heads):
        title = _unentity(re.sub(r"<[^>]+>", " ", h.group(1)))
        if not re.search(r"(Meeting|Conference Calls?)\s*-\s*19\d\d", title):
            continue
        block = text[h.end() : heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        first, last = header_dates(title)
        link = ROPA_LINK.search(block)
        see = None
        sm = SEE_REF.search(block)
        if sm:
            ds = phrase_dates(_unentity(sm.group(1)))
            see = ds[-1] if ds else None
        kind = "conference call" if "Conference Call" in title else "meeting"
        out.append(
            Meeting(first, last, kind, title, link.group(1).rsplit("/", 1)[1] if link else "", see)
        )
    return out


def all_meetings(root: Path | None = None) -> list[Meeting]:
    folder = src_dir(root) / "pages"
    out: list[Meeting] = []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        out += page_meetings((folder / f"{year}.htm").read_text(encoding="utf-8", errors="replace"))
    return sorted(out, key=lambda m: (m.last, m.first))


def file_date(name: str) -> date:
    s = re.search(r"(\d{8})", name)
    assert s, name
    v = s.group(1)
    return date(int(v[:4]), int(v[4:6]), int(v[6:]))


# ----------------------------------------------------------------------------- extraction


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _pages(pdf: Path) -> int:
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    m = re.search(r"^Pages:\s+(\d+)", out, re.M)
    return int(m.group(1)) if m else -1


def _extract_one(pdf: Path, txt: Path) -> dict[str, object]:
    if not txt.exists():
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=True)
    return {
        "pdf": pdf.name,
        "pdf_sha256": sha256_file(pdf),
        "pages": _pages(pdf),
        "txt": f"layout/{txt.name}",
        "txt_bytes": txt.stat().st_size,
        "txt_sha256": sha256_file(txt),
        "tool": "pdftotext -layout",
    }


def extract(root: Path | None = None, workers: int = WORKERS) -> None:
    src = src_dir(root) / "ropa"
    dst = out_dir(root) / "layout"
    dst.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(src.glob("fomcropa*.pdf"))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        rows = list(ex.map(lambda p: _extract_one(p, dst / (p.stem + ".txt")), pdfs))
    (out_dir(root) / "manifest.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"{len(rows)} text layers in {dst} (manifest.jsonl beside it)")


def load_text(name: str, root: Path | None = None) -> str:
    p = out_dir(root) / "layout" / (Path(name).stem + ".txt")
    return p.read_text(encoding="utf-8", errors="replace")


# ----------------------------------------------------------------------------- calendar


@dataclass
class Row:
    meeting: Meeting
    record_file: str
    release: date | None
    release_time: str
    evidence: str
    source: str
    rule_date: date | None
    notes: list[str] = field(default_factory=list)


def rule_date(meeting_last: date, next_scheduled: date | None) -> date | None:
    """The Board's stated rule, read numerically (only for rows with no printed date)."""
    if meeting_last < RULE_45_FROM:
        return meeting_last + timedelta(days=90)
    if meeting_last < RULE_NEXT_FROM:
        return meeting_last + timedelta(days=45)
    if next_scheduled is None:
        return None
    return next_scheduled + timedelta(days=RULE_NEXT_DAYS)


def build(root: Path | None = None) -> list[Row]:
    meetings = all_meetings(root)
    by_file_day = {file_date(m.record_file): m.record_file for m in meetings if m.record_file}
    scheduled = sorted(m.last for m in meetings if m.kind == "meeting")
    covers: dict[str, Cover] = {f: parse_cover(load_text(f, root)) for f in by_file_day.values()}
    own_release = {
        file_date(f): cv.release
        for f, cv in covers.items()
        if cv.release is not None and cv.release > file_date(f)
    }
    rows = []
    for m in meetings:
        nxt = next((d for d in scheduled if d > m.last), None)
        rd = rule_date(m.last, nxt)
        rec = m.record_file or (by_file_day.get(m.see) if m.see else "") or ""
        named = ""
        if not rec:
            hits = [f for f, cv in covers.items() if m.last in cv.meetings or m.last in cv.also]
            if len(hits) == 1:
                rec = named = hits[0]
        if not rec:
            rows.append(Row(m, "", None, "-", "no record listed", "", rd, []))
            continue
        cv = covers[rec]
        rec_day = file_date(rec)
        notes: list[str] = []
        if m.see:
            notes.append(f"year page: actions in the {rec_day.isoformat()} Record")
        if cv.corrected:
            notes.append("cover date read with the Board's bracketed correction")
        if cv.release is not None and cv.release > rec_day:
            ev = "printed: Board press release on the Record"
            if m.see:
                ev = "printed: release of the Record that holds this call"
            if named:
                ev = "printed: release of the Record whose cover names this meeting"
                notes.append(f"no year-page link; named on the {rec_day.isoformat()} Record's cover")
            rel: date | None = cv.release
            rtime = cv.release_time
        else:
            ev, rel, rtime = "rule-derived", rule_date(rec_day, nxt if not m.see else None), "-"
            if cv.release is None:
                notes.append("cover prints no release date")
            else:
                notes.append(
                    f"cover is another Record's (prints {cv.release.isoformat()}, before the meeting)"
                )
            before = [r for d, r in own_release.items() if d < rec_day and r is not None]
            after = [r for d, r in own_release.items() if d > rec_day and r is not None]
            if before and after:
                notes.append(
                    f"neighbouring printed releases {max(before).isoformat()} .. {min(after).isoformat()}"
                )
        if m.record_file and cv.meetings and m.last not in cv.meetings:
            notes.append("cover names other meeting dates")
        if m.record_file and not cv.meetings:
            notes.append("cover names no meeting date")
        rows.append(Row(m, rec, rel, rtime, ev, f"{BASE}/monetarypolicy/files/{rec}", rd, notes))
    return rows


COLUMNS = [
    "meeting_date",
    "meeting_first_day",
    "kind",
    "release_date",
    "release_time_et",
    "evidence_type",
    "source",
    "record_file",
    "sha256",
    "lag_days",
    "rule_date",
    "release_minus_rule_days",
    "notes",
]


def pdf_digests(root: Path | None = None) -> dict[str, str]:
    """sha256 of each cached Record PDF, from the extraction manifest."""
    man = out_dir(root) / "manifest.jsonl"
    return {
        str(d["pdf"]): str(d["pdf_sha256"])
        for d in (json.loads(x) for x in man.read_text().splitlines() if x.strip())
    }


def write_calendar(
    rows: Sequence[Row], path: Path = CALENDAR, digests: dict[str, str] | None = None
) -> None:
    digests = digests or {}
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLUMNS)
        for r in rows:
            lag = (r.release - r.meeting.last).days if r.release else ""
            diff = (r.release - r.rule_date).days if r.release and r.rule_date else ""
            w.writerow(
                [
                    r.meeting.last.isoformat(),
                    r.meeting.first.isoformat(),
                    r.meeting.kind,
                    r.release.isoformat() if r.release else "",
                    r.release_time,
                    r.evidence,
                    r.source,
                    r.record_file,
                    digests.get(r.record_file, ""),
                    lag,
                    r.rule_date.isoformat() if r.rule_date else "",
                    diff,
                    "; ".join(r.notes),
                ]
            )


def era_of(d: date) -> str:
    for name, a, b in ERAS:
        if a <= d <= b:
            return name
    return "outside"


def _q(xs: Sequence[int], p: float) -> int:
    s = sorted(xs)
    return s[min(len(s) - 1, int(p * (len(s) - 1) + 0.5))]


def calendar_summary(rows: Sequence[Row]) -> None:
    print(f"year-page entries {len(rows)}: " + str(Counter(r.meeting.kind for r in rows)))
    print("evidence: " + str(Counter(r.evidence for r in rows)))
    print("records (distinct files) " + str(len({r.record_file for r in rows if r.record_file})))
    print("release time: " + str(Counter(r.release_time for r in rows if r.record_file)))
    notes = Counter(n.split(":")[0] for r in rows for n in r.notes)
    print("notes: " + str(notes))
    print("era | rows with own Record | lag days min/median/max | release minus rule p10/median/p90")
    for name, _a, _b in ERAS:
        rs = [r for r in rows if r.record_file and r.release and era_of(r.meeting.last) == name]
        own = [r for r in rs if r.meeting.record_file]
        lags = [(r.release - r.meeting.last).days for r in own if r.release]
        dif = [(r.release - r.rule_date).days for r in own if r.release and r.rule_date]
        if lags:
            print(
                f"{name} | {len(own)} | {min(lags)}/{_q(lags, 0.5)}/{max(lags)} | "
                + (f"{_q(dif, 0.1)}/{_q(dif, 0.5)}/{_q(dif, 0.9)}" if dif else "-")
            )
    wk = Counter(r.release.weekday() for r in rows if r.release and r.meeting.record_file)
    print("release weekday (0=Mon): " + str(sorted(wk.items())))


# ----------------------------------------------------------------------------- text quality

WORD = re.compile(r"[A-Za-z]+")
SYSTEM_WORDS = Path("/usr/share/dict/cracklib-small")
RECUR_DOCS = 5  # a token in at least this many distinct Records counts as a real word ...
EDGE_MAX = 0.5  # ... unless it sits at a line start or end in more than this share of its uses


def tokens(text: str) -> list[str]:
    return [t.lower() for t in WORD.findall(text) if len(t) >= 2]


def base_vocab(path: Path = SYSTEM_WORDS) -> set[str]:
    words = path.read_text(errors="replace").split()
    return {w.lower() for w in words if w.isalpha()}


@dataclass(frozen=True)
class Layer:
    """One text layer as token lines, after rejoining words split across a line break."""

    lines: tuple[tuple[str, ...], ...]
    joined: tuple[str, ...]  # words found split across a line break (and rejoined)

    @property
    def splits(self) -> int:
        return len(self.joined)


def rejoin(text: str, vocab: set[str]) -> Layer:
    """Rejoin a word broken at a line end (the scans' hyphens are mostly lost in the text layer):
    the last token of a line and the first of the next are joined when the join is a known word
    and at least one part is not."""
    raw = [[t.lower() for t in WORD.findall(ln) if len(t) >= 1] for ln in text.splitlines()]
    raw = [ln for ln in raw if ln]
    joined: list[str] = []
    for i in range(len(raw) - 1):
        a, b = raw[i], raw[i + 1]
        if not a or not b:
            continue
        j = a[-1] + b[0]
        if j in vocab and not (a[-1] in vocab and b[0] in vocab):
            a[-1] = j
            del b[0]
            joined.append(j)
    lines = tuple(tuple(t for t in ln if len(t) >= 2) for ln in raw)
    return Layer(tuple(ln for ln in lines if ln), tuple(joined))


def layer_tokens(layer: Layer) -> list[str]:
    return [t for ln in layer.lines for t in ln]


def corpus_vocab(layers: Iterable[Layer], min_docs: int = RECUR_DOCS) -> set[str]:
    """Tokens that recur across Records and mostly sit inside a line (split fragments such as
    'tion' recur too, but almost always at a line edge)."""
    df: Counter[str] = Counter()
    edge: Counter[str] = Counter()
    total: Counter[str] = Counter()
    for lay in layers:
        seen: set[str] = set()
        for ln in lay.lines:
            for k, t in enumerate(ln):
                total[t] += 1
                if k == 0 or k == len(ln) - 1:
                    edge[t] += 1
                seen.add(t)
        df.update(seen)
    return {w for w, n in df.items() if n >= min_docs and edge[w] <= EDGE_MAX * total[w]}


def name_vocab(texts: Iterable[str], min_docs: int = 3, share: float = 0.9) -> set[str]:
    """Proper names (members in the vote lines, places, currencies): tokens written with a
    capital in at least `share` of their uses and found in at least `min_docs` Records."""
    cap: Counter[str] = Counter()
    total: Counter[str] = Counter()
    df: Counter[str] = Counter()
    for text in texts:
        seen: set[str] = set()
        for t in WORD.findall(text):
            if len(t) < 2:
                continue
            w = t.lower()
            total[w] += 1
            cap[w] += t[0].isupper()
            seen.add(w)
        df.update(seen)
    return {w for w, n in total.items() if df[w] >= min_docs and cap[w] >= share * n}


def nonword_rate(toks: Sequence[str], vocab: set[str]) -> tuple[int, int]:
    """(non-words, tokens) for one text."""
    return sum(1 for t in toks if t not in vocab), len(toks)


def near_misses(toks: Iterable[str], targets: set[str], vocab: set[str]) -> tuple[int, int]:
    """(exact target hits, non-word tokens one edit or swap from a target): how often the text
    layer damages the word list's own words."""
    by_len: dict[int, list[str]] = defaultdict(list)
    for t in targets:
        by_len[len(t)].append(t)
    exact = miss = 0
    for t in toks:
        if t in targets:
            exact += 1
        elif t not in vocab and len(t) >= 4:
            cands = by_len[len(t)] + by_len[len(t) - 1] + by_len[len(t) + 1]
            if any(_osa(t, c) <= 1 for c in cands):
                miss += 1
    return exact, miss


DIRECTIVE_START = re.compile(
    r"(?:following\s+(?:current\s+)?(?:economic\s+policy\s+|domestic\s+policy\s+)?directive"
    r"|it\s+is\s+the\s+(?:policy\s+of\s+the\s+)?Federal\s+Open\s+Market\s+Committee"
    r"|The\s+(?:information|data)\s+reviewed\s+at\s+this\s+meeting)",
    re.I,
)
VOTE = re.compile(r"Votes?\s+for\s+this\s+action", re.I)


def has_directive(text: str) -> bool:
    flat = _ws(text)
    s = DIRECTIVE_START.search(flat)
    return bool(s and VOTE.search(flat, s.end()))


def statement_vocab(root: Path | None = None) -> set[str]:
    """Words of fed-text-1's cached statement pages (typed HTML, 1994-2025): a clean FOMC
    vocabulary that the general word list lacks."""
    sys.path.insert(0, str(HERE))
    import fedtext1 as ft

    folder = (root or cache_root()) / "fed-text-1" / "statements" / "2026-12-08"
    out: set[str] = set()
    for p in sorted(folder.glob("statement-*.htm")):
        out |= set(tokens(ft.statement_text(p.read_text(encoding="utf-8", errors="replace"))))
    return out


def quality(root: Path | None = None, seed: int = 20261208, sample: int = 50) -> None:
    sys.path.insert(0, str(HERE))
    import fedtext1 as ft  # the frozen fed-text-1 dictionary

    targets = set(ft.TARGET_UP | ft.TARGET_DOWN)
    dirs = set(ft.UP | ft.DOWN)
    rows = build(root)
    files = sorted({r.meeting.record_file for r in rows if r.meeting.record_file})
    texts = {f: load_text(f, root) for f in files}
    stmt = statement_vocab(root)
    vocab0 = base_vocab() | stmt | targets | dirs
    layers = {f: rejoin(t, vocab0) for f, t in texts.items()}
    # the four 1967 files that hold the same combined January-April text count once
    uniq: dict[str, str] = {}
    for f in files:
        key = hashlib.sha256(" ".join(layer_tokens(layers[f])).encode()).hexdigest()
        uniq.setdefault(key, f)
    ufiles = sorted(uniq.values())
    names = name_vocab(texts[f] for f in ufiles)
    vocab = vocab0 | corpus_vocab(layers[f] for f in ufiles) | names
    print(
        f"Records {len(files)}, distinct text layers {len(ufiles)}; vocab: word list "
        f"{len(base_vocab())}, statements {len(stmt)}, names {len(names)}, total {len(vocab)}"
    )
    print(
        "era | records | words per Record (median) | line-break splits per 1,000 words | "
        "non-words per 1,000 (after rejoin) | word-list targets seen; split per 100 hits; "
        "damaged per 100 hits | direction words seen; split per 100; damaged per 100 | "
        "directive and vote line found"
    )
    rng = random.Random(seed)
    flagged: dict[str, list[str]] = {}
    for name, a, b in ERAS:
        fs = [f for f in ufiles if a <= file_date(f) <= b]
        nw = nt = sp = te = tm = de = dm = ts = ds = 0
        words = []
        tgt_seen: set[str] = set()
        dir_seen: set[str] = set()
        for f in fs:
            toks = layer_tokens(layers[f])
            x, n = nonword_rate(toks, vocab)
            nw, nt, sp = nw + x, nt + n, sp + layers[f].splits
            words.append(n)
            e1, m1 = near_misses(toks, targets, vocab)
            e2, m2 = near_misses(toks, dirs, vocab)
            te, tm, de, dm = te + e1, tm + m1, de + e2, dm + m2
            ts += sum(j in targets for j in layers[f].joined)
            ds += sum(j in dirs for j in layers[f].joined)
            tgt_seen |= targets & set(toks)
            dir_seen |= dirs & set(toks)
        dfound = sum(has_directive(texts[f]) for f in fs)
        missing = [f for f in fs if not has_directive(texts[f])]
        if missing:
            print(f"no directive and vote line found: {', '.join(missing)}")
        pool = [t for f in fs for t in layer_tokens(layers[f]) if t not in vocab]
        flagged[name] = sorted(rng.sample(pool, min(sample, len(pool))))
        print(
            f"{name} | {len(fs)} | {_q(words, 0.5)} | {1000 * sp / nt:.1f} | {1000 * nw / nt:.1f} | "
            f"{len(tgt_seen)}/{len(targets)}; {100 * ts / max(te, 1):.2f}; "
            f"{100 * tm / max(te, 1):.2f} | {len(dir_seen)}/{len(dirs)}; "
            f"{100 * ds / max(de, 1):.2f}; {100 * dm / max(de, 1):.2f} | {dfound}/{len(fs)}"
        )
    for name, toks in flagged.items():
        print(f"sample of {len(toks)} flagged non-words (seed {seed}), {name}: " + " ".join(toks))


def _main(argv: Sequence[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "extract":
        extract()
    elif cmd == "calendar":
        rows = build()
        write_calendar(rows, digests=pdf_digests())
        calendar_summary(rows)
    elif cmd == "quality":
        quality()
    else:
        print(__doc__)


if __name__ == "__main__":
    _main(sys.argv)
