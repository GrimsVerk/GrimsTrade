"""bis-vintage-1: the BIS snapshot tool and the as-of reader, on synthetic folders (offline)."""

from __future__ import annotations

import io
import json
import sys
import zipfile
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import bisvintage as bv  # type: ignore[import-not-found]  # noqa: E402

ROBOTS = b"User-agent: *\nAllow: /\nDisallow: /*filter=\nDisallow: /*rows=\n"
LEGAL = (
    b"<html><body><p>The use of the statistics is <b>unrestricted</b>, provided that: if the "
    b"statistics are reproduced, the BIS must be\n cited in your publication</p></body></html>"
)
TERMS = (
    b"<p>Users may download ... or redistribute any BIS Material for non-commercial purposes.</p>"
)


def zipped(text: str) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("x.csv", text)
    return buf.getvalue()


class Web:
    """A fake web: url -> (status, content type, body); records requests and the clock."""

    def __init__(self, robots: bytes = ROBOTS, legal: bytes = LEGAL) -> None:
        self.pages: dict[str, tuple[int, str, bytes]] = {
            url: (200, "text/plain; charset=utf-8", robots) for url in bv.ROBOTS.values()
        }
        self.pages[bv.TERMS_PAGES["meta/data-bis-help-legal.html"]] = (200, "text/html", legal)
        self.pages[bv.TERMS_PAGES["meta/bis-terms-conditions.html"]] = (200, "text/html", TERMS)
        for name, url in bv.data_files():
            self.pages[url] = (200, "application/zip", zipped(f"data of {name}\n"))
        self.asked: list[str] = []
        self.now = 0.0
        self.slept: list[float] = []

    def fetch(self, url: str) -> tuple[int, str, bytes]:
        self.asked.append(url)
        return self.pages[url]

    def sleep(self, s: float) -> None:
        self.slept.append(s)
        self.now += s

    def clock(self) -> float:
        return self.now


def take(root: Path, day: date, web: Web | None = None, **kw: bool) -> tuple[Path, int, Web]:
    w = web or Web()
    folder, n = bv.snapshot(root, day, fetch=w.fetch, sleep=w.sleep, clock=w.clock, **kw)
    return folder, n, w


def test_snapshot_fetches_robots_and_terms_first_then_the_named_files(tmp_path: Path) -> None:
    folder, n, w = take(tmp_path, date(2026, 12, 9))
    assert folder == tmp_path / "2026-12-09"
    assert n == 2 + 2 + len(bv.FLOWS)
    assert w.asked[:2] == list(bv.ROBOTS.values())
    assert w.asked[2:4] == list(bv.TERMS_PAGES.values())
    assert w.asked[4:] == [u for _, u in bv.data_files()]
    files = bv.verify(folder)
    assert sorted(files) == sorted(f"{f}_csv_flat.zip" for f in bv.FLOWS.values())
    man = bv.read_manifest(folder)
    assert {"meta/robots-data.bis.org.txt", "meta/data-bis-help-legal.html"} <= set(man)
    # at least MIN_DELAY between two requests to one host, never more waits than requests
    assert w.slept and min(w.slept) > 0 and max(w.slept) <= bv.MIN_DELAY


def test_rerun_on_a_complete_day_makes_no_request(tmp_path: Path) -> None:
    take(tmp_path, date(2026, 12, 9))
    _, n, w = take(tmp_path, date(2026, 12, 9))
    assert n == 0 and w.asked == []


def test_partial_day_is_filled_without_refetching(tmp_path: Path) -> None:
    web = Web()
    web.pages[bv.data_files()[-1][1]] = (503, "text/html", b"busy")
    with pytest.raises(bv.SnapshotError, match="HTTP 503"):
        take(tmp_path, date(2026, 12, 9), web)
    folder = tmp_path / "2026-12-09"
    assert not (folder / "complete.json").exists()
    _, _, w = take(tmp_path, date(2026, 12, 9))
    assert [u for u in w.asked if "/static/bulk/" in u] == [bv.data_files()[-1][1]]
    assert len(bv.verify(folder)) == len(bv.FLOWS)


def test_corrupted_file_stops_the_run_and_the_reader(tmp_path: Path) -> None:
    folder, _, _ = take(tmp_path, date(2026, 12, 9))
    (folder / "WS_TC_csv_flat.zip").write_bytes(b"changed")
    with pytest.raises(bv.SnapshotError, match="sha256"):
        take(tmp_path, date(2026, 12, 9))
    with pytest.raises(bv.SnapshotError, match="sha256"):
        bv.file_for(date(2026, 12, 31), "WS_TC", tmp_path)


def test_robots_disallowing_a_named_ai_agent_refuses_before_any_data(tmp_path: Path) -> None:
    web = Web(robots=b"User-agent: ClaudeBot\nDisallow: /static/\n\nUser-agent: *\nAllow: /\n")
    with pytest.raises(bv.RefusedError, match="ClaudeBot"):
        take(tmp_path, date(2026, 12, 9), web)
    assert not any("/static/bulk/" in u for u in web.asked)


def test_robots_block_page_and_wildcard_rules_refuse() -> None:
    assert not bv.is_robots_file(200, "text/html", b"<html>blocked</html>")
    assert not bv.is_robots_file(403, "text/plain", b"User-agent: *")
    assert bv.is_robots_file(200, "text/plain; charset=utf-8", ROBOTS)
    with pytest.raises(bv.RefusedError, match="rule"):
        bv.robots_delay(ROBOTS.decode(), ["https://data.bis.org/topics/TC/data?rows=5"])
    with pytest.raises(bv.RefusedError, match="rule"):
        bv.robots_delay("User-agent: *\nDisallow: /*.zip$\n", [bv.data_files()[0][1]])
    # the standard-library parser stops at a leading `Allow: /`; a later plain Disallow counts
    with pytest.raises(bv.RefusedError, match="rule"):
        bv.robots_delay("User-agent: *\nAllow: /\nDisallow: /static/\n", [bv.data_files()[0][1]])
    # a short token names our agents too (`Claude` covers ClaudeBot), wildcards included
    claude = "User-agent: Claude\nDisallow: /*bulk\n\nUser-agent: *\nAllow: /\n"
    with pytest.raises(bv.RefusedError):
        bv.robots_delay(claude, [bv.data_files()[0][1]])
    # a wildcard rule for some other agent does not apply to us
    other = "User-agent: SomeBot\nDisallow: /*bulk\n\nUser-agent: *\nAllow: /\n"
    assert bv.robots_delay(other, [bv.data_files()[0][1]]) == bv.MIN_DELAY


def test_crawl_delay_is_honoured(tmp_path: Path) -> None:
    web = Web(robots=b"User-agent: *\nCrawl-delay: 10\nAllow: /\n")
    take(tmp_path, date(2026, 12, 9), web)
    assert max(web.slept) == pytest.approx(10.0)


def test_changed_terms_stop_the_run_before_any_data(tmp_path: Path) -> None:
    web = Web(legal=b"<p>All use needs a licence.</p>")
    with pytest.raises(bv.RefusedError, match="re-read the terms"):
        take(tmp_path, date(2026, 12, 9), web)
    assert not any("/static/bulk/" in u for u in web.asked)


def test_meta_only_writes_no_data_and_no_complete_marker(tmp_path: Path) -> None:
    folder, n, w = take(tmp_path, date(2026, 12, 9), meta_only=True)
    assert n == 4 and not (folder / "complete.json").exists()
    assert not any("/static/bulk/" in u for u in w.asked)


def test_reader_picks_the_newest_snapshot_on_or_before_the_date(tmp_path: Path) -> None:
    for d in (date(2026, 12, 9), date(2027, 1, 9), date(2027, 2, 9)):
        take(tmp_path, d)
    (tmp_path / "notes").mkdir()  # not a dated folder: ignored
    assert bv.snapshot_for(date(2027, 1, 9), tmp_path).name == "2027-01-09"
    assert bv.snapshot_for(date(2027, 2, 8), tmp_path).name == "2027-01-09"
    assert bv.snapshot_for(date(2030, 1, 1), tmp_path).name == "2027-02-09"
    got = bv.file_for(date(2026, 12, 20), "WS_SPP", tmp_path)
    assert got == tmp_path / "2026-12-09" / "WS_SPP_csv_flat.zip"


def test_reader_raises_without_a_snapshot_on_or_before_the_date(tmp_path: Path) -> None:
    with pytest.raises(bv.NoVintageError, match="first snapshot: none"):
        bv.snapshot_for(date(2026, 12, 9), tmp_path / "missing")
    take(tmp_path, date(2026, 12, 9))
    with pytest.raises(bv.NoVintageError, match="first snapshot: 2026-12-09"):
        bv.snapshot_for(date(2026, 12, 8), tmp_path)


def test_reader_never_falls_back_past_an_incomplete_newest_folder(tmp_path: Path) -> None:
    take(tmp_path, date(2026, 12, 9))
    take(tmp_path, date(2027, 1, 9), meta_only=True)  # an unfinished run
    with pytest.raises(bv.SnapshotError, match="2027-01-09 is not complete"):
        bv.snapshot_for(date(2027, 1, 20), tmp_path)
    with pytest.raises(bv.SnapshotError, match="not complete"):
        bv.snapshot_for(date(2027, 1, 20), tmp_path, check=False)
    assert bv.snapshot_for(date(2027, 1, 8), tmp_path).name == "2026-12-09"


def test_reader_raises_for_a_flow_the_snapshot_does_not_hold(tmp_path: Path) -> None:
    folder, _, _ = take(tmp_path, date(2026, 12, 9))
    done = json.loads((folder / "complete.json").read_text())
    assert "WS_XRU_csv_flat.zip" in done["files"]
    assert "WS_GLI_csv_flat.zip" not in done["files"]
    with pytest.raises(bv.NoVintageError, match="holds no WS_GLI"):
        bv.file_for(date(2026, 12, 9), "WS_GLI", tmp_path)


HEAD = (
    "STRUCTURE,STRUCTURE_ID,ACTION,FREQ:Frequency,REF_AREA:Area,TIME_PERIOD:Time period,"
    "OBS_VALUE:Value,OBS_STATUS:Status\n"
)


def obs(rows: list[tuple[str, str, str]]) -> bv.Obs:
    text = HEAD + "".join(
        f"dataflow,BIS:X(1.0),I,Q: Quarterly,{a}: A,{p},{v},A\n" for a, p, v in rows
    )
    return bv.parse_obs(io.StringIO(text))


def test_parse_and_compare_count_every_kind_of_difference() -> None:
    old = obs([("AA", "2025-Q1", "1"), ("AA", "2025-Q2", "2"), ("BB", "2025-Q1", "NaN")])
    old |= obs([("BB", "2025-Q2", "5"), ("CC", "2025-Q1", "7")])
    new = obs([("AA", "2025-Q1", "1.0000000000001"), ("AA", "2025-Q2", "2.5")])
    new |= obs([("BB", "2025-Q1", "3"), ("BB", "2025-Q2", ""), ("DD", "2025-Q1", "9")])
    assert old[("Q.AA", "2025-Q1")] == 1.0 and old[("Q.BB", "2025-Q1")] is None
    got = bv.compare(old, new)
    assert got == {
        "series_old": 3,
        "series_new": 3,
        "obs_both": 4,
        "only_old": 1,
        "only_new": 1,
        "differ": 3,  # AA Q2 value, BB Q1 missing -> 3, BB Q2 5 -> missing
        "series_changed": 4,
    }
    assert bv.compare(old, old)["differ"] == 0


def test_read_zip_round_trip(tmp_path: Path) -> None:
    p = tmp_path / "x.zip"
    p.write_bytes(zipped(HEAD + "dataflow,BIS:X(1.0),I,Q: Quarterly,AA: A,2025-Q1,4,A\n"))
    assert bv.read_zip(p) == {("Q.AA", "2025-Q1"): 4.0}
