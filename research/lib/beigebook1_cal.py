"""Lane beige-book-tone-1: the Beige Book calendar, each Book dated by its public release day.

Two Board sources, both public domain ("please cite to the Board"):

- the Board's Beige Book year pages `beigebook1996.htm .. beigebook2025.htm` (fetched by
  `beigebook1_fetch.py calendar`), which print each release day ("January 15") under the year
  heading, from October 1996 (basis `printed`);
- the Board's FOMC historical-materials pages `fomchistorical1983..2020.htm` (1983-1992 fetched
  here, 1993-2020 cached by data-wide-3, `snaps.DW3_FED_PIN`), which link each meeting's Beige
  Book with a file name carrying the Book's date (`fomc19940204beige19940119.pdf`,
  `fullreport20080611.pdf`, `Beigebook_20161019.pdf`; basis `cover`). Books before the July 1983
  meeting are linked as `redbook...` (the internal Red Book, not public at the time) and are not
  in the calendar. The cover date is used only before October 1996; where both exist the record
  prints how often the two agree.

The national-summary text of each Book comes from the Minneapolis Fed's archive page
`/beige-book-reports/<YYYY>/<YYYY-MM>-su` (month of the release day).
"""

from __future__ import annotations

import calendar
import html
import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import beigebook1_fetch as bf  # noqa: E402
import macro  # noqa: E402
import snaps  # noqa: E402

MONTHS = {calendar.month_name[i]: i for i in range(1, 13)}
PRINTED_FROM = date(1996, 10, 1)
HIST_LINK = re.compile(r'Beige Book:\s*<a href="([^"]+)"', re.I)
DATE8 = re.compile(r"(?:beige|fullreport|redbook)[a-z_]*?(\d{8})", re.I)


@dataclass(frozen=True)
class Book:
    release: date
    basis: str  # printed | cover

    @property
    def month(self) -> str:
        return f"{self.release:%Y-%m}"


def _text(t: str) -> str:
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))


def printed_dates(root: Path | None = None) -> list[date]:
    out = []
    fo = bf.folder("board", root)
    for y in range(1996, 2026):
        s = _text((fo / f"beigebook{y}.htm").read_text(encoding="utf-8", errors="replace"))
        a = s.find(f"Minneapolis) {y} ")
        b = s.find("Back to Top", a)
        assert a > 0 and b > a, y
        for mon, day in re.findall(r"\b([A-Z][a-z]+) (\d{1,2})\b:?", s[a:b]):
            if mon in MONTHS:
                out.append(date(y, MONTHS[mon], int(day)))
    return sorted(set(out))


def cover_dates(root: Path | None = None) -> tuple[list[date], int]:
    """Cover dates of the public Books (1983-2020) and the number of Red Book links skipped."""
    r = root or macro.cache_root()
    files = [bf.folder("board", r) / f"fomchistorical{y}.htm" for y in range(1983, 1993)]
    files += [r / snaps.DW3_FED_PIN / f"fomchistorical{y}.htm" for y in range(1993, 2021)]
    out, red = set(), 0
    for f in files:
        for h in HIST_LINK.findall(f.read_text(encoding="utf-8", errors="replace")):
            m = DATE8.search(h)
            assert m, h
            if "redbook" in h.lower():
                red += 1
                continue
            d = m.group(1)
            out.add(date(int(d[:4]), int(d[4:6]), int(d[6:])))
    return sorted(out), red


def books(root: Path | None = None, last: date = date(2025, 11, 7)) -> list[Book]:
    pr = printed_dates(root)
    cv, _ = cover_dates(root)
    out = [Book(d, "cover") for d in cv if d < PRINTED_FROM]
    out += [Book(d, "printed") for d in pr if d <= last]
    out.sort(key=lambda b: b.release)
    months = [b.month for b in out]
    assert len(months) == len(set(months)), "two Books in one month"
    return out


def overlap(root: Path | None = None) -> tuple[int, int, int, list[tuple[date, date]]]:
    """Books with a printed date to 2020: n, n with a cover date within 20 days, n equal, and the
    differing pairs (the 2003-2008 historical pages link the Book in another form, not parsed)."""
    pr = [d for d in printed_dates(root) if d <= date(2020, 12, 31)]
    cv = [d for d in cover_dates(root)[0] if d >= PRINTED_FROM]
    diff, both, eq = [], 0, 0
    for p in pr:
        near = min(cv, key=lambda c: abs((c - p).days))
        if abs((near - p).days) < 20:
            both += 1
            if near == p:
                eq += 1
            else:
                diff.append((p, near))
    return len(pr), both, eq, diff


if __name__ == "__main__":
    bk = books()
    print(len(bk), bk[0], bk[-1])
    print({b: sum(x.basis == b for x in bk) for b in ("cover", "printed")})
    print("red book links skipped", cover_dates()[1])
    n, both, eq, diff = overlap()
    print(f"printed to 2020 {n}; with a cover date {both}; equal {eq}; differ {diff}")
