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
