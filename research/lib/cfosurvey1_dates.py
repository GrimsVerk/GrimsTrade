"""Lane cfo-survey-1: as-known dates of the CFO Survey's quarterly waves, from primary documents.

- 2004-2020 (Duke CFO Global Business Outlook): each release page in the survey's own archive
  links a US press release. Its header prints the release day ("FOR IMMEDIATE RELEASE: Thursday,
  Dec. 9, 2004" or "HOLD FOR RELEASE: 4:45 p.m. EDT Thursday, June 2, 2005") and its text
  usually the day the survey closed ("The survey, which concluded Dec. 11, ..."). The
  questionnaire ("Actual Questions") prints the day a 10-year Treasury yield was quoted.
- 2020 on (The CFO Survey, Richmond and Atlanta Feds with Duke): the workbook's
  `CFO_survey_dates` sheet gives open and close dates; the Richmond Fed's archive page lists each
  release with its date.

Only cached files are read (`cfosurvey1_fetch.py`, inputs-wide-1's workbook); no network.
Survey values are not read here.

    uv run python -I research/lib/cfosurvey1_dates.py     # writes results/cfo-survey-1-dates.md
"""

from __future__ import annotations

import html
import re
import subprocess
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parent / "results"
SNAP = "cfo-survey-1/2026-12-08"

MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}  # fmt: skip
_MON = r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*\.?"
_REL = re.compile(
    r"(?:IMMEDIATE RELEASE|HOLD FOR RELEASE|EMBARGOED[^:]*|FOR RELEASE)\s*:?[^A-Za-z0-9]*"
    r"(?:[0-9: ]+[ap]\.?m\.?\s*[A-Z]{2,4}\s*,?\s*)?(?:[A-Z][a-z]+day,?\s*)?"
    + _MON
    + r"\s*(\d{1,2}),?\s*(\d{4})",
    re.IGNORECASE,
)
_CLOSE = re.compile(
    r"(?:concluded|closed|ended)(?:\s+on)?\s+" + _MON + r"\s*(\d{1,2})(?:,?\s*(\d{4}))?",
    re.IGNORECASE,
)
_YIELD = re.compile(r"On\s+" + _MON + r"\s*(\d{1,2}),?\s*(\d{4}),?\s+the\s+annual\s+yield")


def _mon(s: str) -> int:
    return MONTHS[s[:3].lower()]


def release_date(text: str) -> date | None:
    """The release day printed in a press release header."""
    m = _REL.search(text)
    if not m:
        return None
    return date(int(m.group(3)), _mon(m.group(1)), int(m.group(2)))


def close_date(text: str, released: date) -> date | None:
    """'The survey ... concluded <Mon> <d>' -> the latest such day on or before the release
    (year from the text, else the release year, else the year before)."""
    m = _CLOSE.search(text)
    if not m:
        return None
    mon, day = _mon(m.group(1)), int(m.group(2))
    if m.group(3):
        return date(int(m.group(3)), mon, day)
    d = date(released.year, mon, day)
    return d if d <= released else date(released.year - 1, mon, day)


def yield_quote_date(text: str) -> date | None:
    """'On November 29, 2004 the annual yield on 10-yr treasury bonds was ...' (questionnaire)."""
    m = _YIELD.search(text)
    return date(int(m.group(3)), _mon(m.group(1)), int(m.group(2))) if m else None


def quarter(d: date) -> tuple[int, int]:
    return d.year, (d.month - 1) // 3 + 1


def text_of(path: Path) -> str:  # pragma: no cover - needs the cache and pdftotext
    if path.suffix.lower() == ".pdf":
        out = subprocess.run(
            ["pdftotext", "-l", "3", str(path), "-"], capture_output=True, check=False
        )
        return out.stdout.decode("utf-8", "replace")
    raw = path.read_bytes().decode("latin-1")
    raw = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))


_FOREIGN = re.compile(
    r"asia|europe|latin|china|japan|portug|spanish|brazil|africa|india|mexic|chile|ecuador"
    r"|peru|colomb|argent|canad|german|cloud|green|401|health",
    re.IGNORECASE,
)


@dataclass
class Wave:
    page: str  # release page slug, e.g. "march-2005"
    released: date | None
    closed: date | None
    quoted: date | None  # questionnaire yield quote day (about the open day)
    source: str  # file the release day came from


def page_docs(page_html: str) -> list[str]:
    """Relative paths (under the host root) of the press release candidates and questionnaires
    linked from a release page, US first (foreign-language and topic releases last)."""
    hrefs = re.findall(r'href="([^"#]+)"', page_html)
    docs = []
    for h in hrefs:
        p = re.sub(r"^(\.\./)+|^https://cfosurvey\.fuqua\.duke\.edu/", "", h)
        low = p.lower()
        if p.startswith(("release/", "wp-content/themes", "feed", "http")):
            continue
        if re.search(r"press|release", low) or re.search(
            r"/(duke|global|actual|questions?|q_)[^/]*\.(htm|html|pdf|doc|docx)$", low
        ):
            docs.append(p)
    return sorted(set(docs), key=lambda p: (bool(_FOREIGN.search(p.split("/")[-1])), p))


def read_waves(root: Path) -> list[Wave]:  # pragma: no cover - needs the cache
    base = root / SNAP / "files"
    waves = []
    for page in sorted((base / "release").iterdir()):
        ph = (page / "index.html").read_text(encoding="utf-8", errors="replace")
        rel = clo = quo = None
        src = "-"
        for doc in page_docs(ph):
            f = base / doc
            if not f.exists():
                continue
            t = text_of(f)
            if quo is None:
                quo = yield_quote_date(t)
            if rel is None and "press" in doc.lower() and not _FOREIGN.search(doc.split("/")[-1]):
                rel = release_date(t)
                if rel is not None:
                    src = doc
                    clo = close_date(t, rel)
        if rel is not None:
            fixed = fix_year(rel, page.name)
            if fixed != rel:
                src += f" (header year {rel.year} read as {fixed.year}: page month, see record)"
                clo = close_date(t_of_src(base, src), fixed)
                rel = fixed
        waves.append(Wave(page.name, rel, clo, quo, src))
    return waves


def t_of_src(base: Path, src: str) -> str:  # pragma: no cover - needs the cache
    return text_of(base / src.split(" ")[0])


def page_month(slug: str) -> tuple[int, int]:
    """'march-2005' -> (2005, 3)."""
    name, year = slug.rsplit("-", 1)
    return int(year), MONTHS[name[:3]]


def page_quarter(slug: str) -> tuple[int, int] | None:
    """The workbook quarter a release page belongs to: the page month's quarter, except that an
    April page is the first quarter's wave (2019, 2020); January 2004 is a special survey (no
    quarterly wave) and returns None."""
    y, m = page_month(slug)
    if m == 1:
        return None
    if m == 4:
        return y, 1
    return y, (m - 1) // 3 + 1


def fix_year(released: date, slug: str) -> date:
    """A header whose year differs from its page's while the month is the page month (March
    2008's header prints 2007) takes the page year."""
    y, m = page_month(slug)
    if released.year != y and released.month == m:
        return date(y, released.month, released.day)
    return released


def month_after_end(y: int, m: int) -> date:
    """Last day of the month after (y, m)."""
    m += 1
    if m == 13:
        y, m = y + 1, 1
    nxt = date(y + (m // 12), m % 12 + 1, 1)
    return nxt - timedelta(days=1)


def richmond_releases(archive_html: str) -> list[date]:
    """Release dates listed on the Richmond Fed's CFO Survey archive page (2020 on), read from
    the data-and-results links (`.../<yyyy>/<yyyymmdd>_data_and_results`)."""
    out = {
        date(int(s[:4]), int(s[4:6]), int(s[6:8]))
        for s in re.findall(r"/(\d{8})_data_and_results", archive_html)
    }
    return sorted(out)


def first_on_or_after(days: list[date], d: date) -> date | None:
    later = [x for x in days if x >= d]
    return min(later) if later else None


def fallback_known(year: int, q: int) -> date:
    """Conservative as-known day for a wave with no dated document: the last day of the month
    after its calendar quarter ends (no wave 2004-2019 was released more than about two weeks
    after its quarter's last month began; see the record)."""
    m = 3 * q + 1  # month after the quarter
    y = year + (m - 1) // 12
    m = (m - 1) % 12 + 1
    nxt = date(y + (m // 12), m % 12 + 1, 1)
    return nxt - timedelta(days=1)
