"""Offline tests of fraud-revelation-1's event list and dose (research/lib/fraudrev1.py): releases
dated by the list's publish date, one event per release number, the year-on-year three-month
log ratio, the coverage start; and the fetch helper's politeness (pause, skip cached, no contact
in anything printed or stored). Synthetic pages and a dummy contact only; no network."""

from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import fraudrev1 as fr  # type: ignore[import-not-found]  # noqa: E402
import fraudrev1_fetch as ff  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402

DUMMY = "dummy-contact@example.invalid"


def _row(dt: str, nos: str) -> str:
    return (
        '<tr class="pr-list-page-row"><td><time datetime="' + dt + 'Z" class="datetime">x</time>'
        '</td><td><div class="view-table_subfield"><span class="view-table_subfield_value">'
        + nos
        + "</span></div></td></tr>"
    )


def test_parse_list_takes_smallest_prefixed_number_and_publish_date() -> None:
    html = (
        _row("2005-12-22T13:14:44", "33-8647, 34-53012, AAER-2358")
        + _row("2005-12-20T14:22:11", "LR-19502, AAER-2357, AAER-2356")
        + _row("2005-12-19T10:00:00", "34-1")  # no AAER number: skipped
        + '<a href="?page=0">1</a><a href="?page=7">last</a>'
    )
    ev, skipped = fr.parse_list(html, "AAER")
    assert ev == [(2358, date(2005, 12, 22)), (2356, date(2005, 12, 20))]
    assert skipped == 1
    assert fr.last_page(html) == 7


def test_parse_archive_reads_lr_number_and_date_forms() -> None:
    html = (
        '<td nowrap><a href="/l/lr19304.htm">LR-19304</a></td>\n<td nowrap>Jul. 18, 2005</td>'
        '<td nowrap><a href="/l/lr19303.htm">LR-19303</a></td><td>September 2, 1999</td>'
        '<td nowrap><a href="/l/lr1.htm">LR-1</a></td><td>no date</td>'
    )
    ev, unparsed = fr.parse_archive(html)
    assert ev == [(19304, date(2005, 7, 18)), (19303, date(1999, 9, 2))]
    assert unparsed == 1


def test_dedup_keeps_earliest_date() -> None:
    ev = fr.dedup([(5, date(2001, 3, 2)), (5, date(2001, 2, 1)), (6, date(2001, 4, 1))])
    assert ev == {5: date(2001, 2, 1), 6: date(2001, 4, 1)}


def test_monthly_drops_releases_after_the_last_month() -> None:
    ev = {1: date(2025, 8, 31), 2: date(2025, 9, 1), 3: date(2025, 8, 1)}
    assert fr.monthly(ev) == {mi(2025, 8): 2}


def test_coverage_start_is_first_full_year_without_gaps() -> None:
    last = mi(2003, 12)
    a = {m: 1 for m in range(mi(2000, 3), last + 1)}
    a.pop(mi(2001, 6))
    assert fr.coverage_start(a, last) == mi(2002, 1)


def test_yoy_dose_is_log_ratio_of_three_month_sums() -> None:
    m0, last = mi(2000, 1), mi(2001, 6)
    a = {m: 2 for m in range(m0, last + 1)}
    a[mi(2001, 3)] = 8  # three-month sum 2001-03 = 12 vs 2000-03 = 6
    d = fr.yoy(a, m0, last=last)
    assert min(d) == m0 + 14  # first defined month: two for the window, twelve for the lag
    assert math.isclose(d[mi(2001, 3)], math.log(13) - math.log(7))
    assert math.isclose(d[mi(2001, 6)], 0.0)
    assert mi(2000, 12) not in d


def test_fetch_pauses_skips_cached_and_never_shows_the_contact(tmp_path: Path) -> None:
    seen: list[tuple[str, dict[str, str]]] = []
    said: list[str] = []
    sleeps: list[float] = []

    def get(url: str, hdr: dict[str, str]) -> tuple[int, bytes, str]:
        seen.append((url, hdr))
        return 200, b"<html>ok</html>", url

    (tmp_path / ff.DIR).mkdir(parents=True)
    (tmp_path / ff.DIR / "cached.html").write_bytes(b"x")
    out = ff.fetch(
        tmp_path,
        DUMMY,
        (("cached.html", "https://example.invalid/a"), ("new.html", "https://example.invalid/b")),
        get=get,
        sleep=sleeps.append,
        say=said.append,
    )
    assert out == {"cached.html": 200, "new.html": 200}
    assert [u for u, _ in seen] == ["https://example.invalid/b"]
    assert seen[0][1]["User-Agent"].endswith(DUMMY)
    assert sleeps == [ff.PAUSE] and ff.PAUSE >= 1.0
    stored = "".join(p.read_text(errors="replace") for p in tmp_path.rglob("*") if p.is_file())
    assert DUMMY not in " ".join(said) and DUMMY not in stored
    lines = [json.loads(x) for x in stored.splitlines() if x.startswith("{")]
    assert any(x.get("sha256") for x in lines)


def test_coverage_start_ignores_zero_months_after_the_first_full_year() -> None:
    last = mi(2003, 8)
    a = {m: 1 for m in range(mi(2000, 1), last + 1)}
    a.pop(mi(2003, 7))  # a real zero month late in the sample (card amendment 1)
    assert fr.coverage_start(a, last) == mi(2000, 1)
