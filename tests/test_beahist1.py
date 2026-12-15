"""bea-histdatacore-1: robots matching (RFC 9309 longest match), URL guard, cache names."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

bh = importlib.import_module("beahist1")

# The shape of apps.bea.gov's robots.txt as read on 2026-12-15 (shortened).
APPS = "User-agent: *\nDisallow: /\nAllow: /histdatacore/\nAllow: /iTable/\nAllow: /scb/\n"
WWW = "User-agent: *\nAllow: /core/*.css$\nDisallow: /core/\nDisallow: /search/\n"
ROBOTS = {"apps.bea.gov": APPS, "www.bea.gov": WWW}


def test_longest_match_wins_over_a_leading_disallow_all() -> None:
    assert bh.can_fetch(APPS, "*", "/histdatacore/x.cfm?a=1")
    assert not bh.can_fetch(APPS, "*", "/histdata/")  # the archive's own pages: disallowed
    assert not bh.can_fetch(APPS, "*", "/national/Release/x.txt")
    assert bh.can_fetch(WWW, "*", "/core/a.css")
    assert not bh.can_fetch(WWW, "*", "/core/a.css.map")
    assert not bh.can_fetch(WWW, "*", "/core/a.js")
    assert bh.can_fetch(WWW, "*", "/about/policies-and-information/linking")


def test_a_named_agent_group_replaces_the_star_group() -> None:
    text = "User-agent: *\nAllow: /\n\nUser-agent: ClaudeBot\nDisallow: /\n"
    assert bh.can_fetch(text, "*", "/x")
    assert not bh.can_fetch(text, "ClaudeBot", "/x")


def test_allowed_needs_the_saved_robots_and_the_lane_paths() -> None:
    assert bh.allowed("https://apps.bea.gov/robots.txt", {})
    assert not bh.allowed("https://apps.bea.gov/histdatacore/", {})  # no robots copy yet
    assert bh.allowed("https://apps.bea.gov/histdatacore/", ROBOTS)
    assert not bh.allowed("https://apps.bea.gov/histdata/", ROBOTS)
    assert not bh.allowed("https://apps.bea.gov/iTable/", ROBOTS)  # robots-allowed, not this lane's
    assert bh.allowed("https://www.bea.gov/open-data", ROBOTS)
    assert not bh.allowed("https://www.bea.gov/search/x", ROBOTS)
    assert not bh.allowed("http://www.bea.gov/open-data", ROBOTS)
    assert not bh.allowed("https://bea.gov.example.org/open-data", ROBOTS)


def test_robots_copy_check_rejects_block_pages() -> None:
    assert bh.looks_like_robots(APPS)
    assert not bh.looks_like_robots("<html><body>Access denied</body></html>")
    assert not bh.looks_like_robots("")


def test_cache_names_are_flat_so_pages_never_collide_with_folders() -> None:
    a = bh.rel_of("https://www.bea.gov/about/policies-and-information")
    b = bh.rel_of("https://www.bea.gov/about/policies-and-information/linking")
    assert a == "pages/www.bea.gov/about~policies-and-information.html"
    assert b == "pages/www.bea.gov/about~policies-and-information~linking.html"
    assert not b.startswith(a.removesuffix(".html") + "/")
    idx = bh.rel_of("https://apps.bea.gov/histdatacore/")
    assert idx == "pages/apps.bea.gov/histdatacore~index.html"
    q = bh.rel_of("https://apps.bea.gov/histdatacore/f.cfm?HMI=7&DY=2026")
    assert q == "pages/apps.bea.gov/histdatacore~f.cfm__HMI_7_DY_2026"


def test_dot_segments_and_encoded_dots_or_slashes_are_refused() -> None:
    bad = (
        "https://apps.bea.gov/histdatacore/../histdata/",
        "https://apps.bea.gov/histdatacore/./x/../../histdata/",
        "https://apps.bea.gov/histdatacore/%2e%2e/histdata/",
        "https://apps.bea.gov/histdatacore/%2E%2E/histdata/",
        "https://apps.bea.gov/histdatacore/..%2Fhistdata/",
        "https://apps.bea.gov/histdatacore/..%5chistdata/",
        "https://apps.bea.gov/histdatacore/..\\histdata/",
        "https://www.bea.gov/../search/x",
        "https://www.bea.gov/about/%2e%2e/search/x",
        "https://apps.bea.gov/histdatacore/f.cfm?p=%2e%2e%2fhistdata",
        "https://u" + chr(64) + "apps.bea.gov/histdatacore/",  # user info in the authority
    )
    for url in bad:
        assert not bh.allowed(url, ROBOTS), url
    assert bh.unsafe_path("/a/../b") and bh.unsafe_path("/a/.") and bh.unsafe_path("/A%2Eb")
    assert not bh.unsafe_path("/histdatacore/f.cfm") and not bh.unsafe_path("/a..b/c.d")
    assert bh.allowed("https://apps.bea.gov/histdatacore/f.cfm?HMI=7&DY=2026", ROBOTS)


def test_gap_holds_across_processes() -> None:
    assert bh.wait_s(None, 100.0) == 0.0
    assert bh.wait_s(100.0, 101.5) == bh.GAP_S - 1.5
    assert bh.wait_s(100.0, 100.0 + bh.GAP_S + 0.1) == 0.0


def test_archive_file_paths_are_closed_robots_matching_is_case_sensitive() -> None:
    # File URL pattern from the CoS browser round 8 (2026-12-15): capital "HistData", which no
    # Allow line matches, so the generic "Disallow: /" decides. Checked on the saved copy's shape.
    nipa = "/HistData/Files/Releases/GDP_and_PI/2026/Q3/Second_November-25-2026/Section2all.xlsx"
    fa = "/HistData/Files/Releases/FA/2024/AnnualUpdate_September-26-2025/Section7all_xls.xlsx"
    for path in (nipa, fa, "/histdata/core/data/getPath/1", "/HISTDATACORE/x"):
        for agent in ("*", "ClaudeBot", "Claude-User"):
            assert not bh.can_fetch(APPS, agent, path), (agent, path)
    assert not bh.allowed("https://apps.bea.gov" + nipa, ROBOTS)
    assert bh.can_fetch(APPS, "*", "/histdatacore/x")


def test_empty_path_segments_are_refused() -> None:
    for url in (
        "https://apps.bea.gov/histdatacore//histdata/",
        "https://apps.bea.gov/histdatacore/a//b.xlsx",
        "https://www.bea.gov//search/x",
    ):
        assert not bh.allowed(url, ROBOTS), url
    assert bh.unsafe_path("/a//b") and not bh.unsafe_path("/a/b/")
