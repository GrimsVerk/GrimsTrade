"""fsr-tone-data-1: robots tier rules on synthetic robots files (offline)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
fd: Any = importlib.import_module("fsrtonedata1")


def test_claude_named_disallow_all_is_tier1() -> None:
    text = "User-agent: *\nDisallow: /search\n\nUser-agent: ClaudeBot\nDisallow: /\n"
    assert fd.classify(text)["tier"] == "tier1"


def test_claude_named_partial_disallow() -> None:
    text = "User-agent: anthropic-ai\nDisallow: /query/\n"
    assert fd.classify(text)["tier"] == "claude-partial"


def test_generic_disallow_all_is_tier2() -> None:
    text = "User-agent: Googlebot\nAllow: /\n\nUser-agent : *\nDisallow: /\nAllow: /eng/\n"
    assert fd.classify(text)["tier"] == "tier2"


def test_claude_allowed_and_other_bots_blocked_is_open() -> None:
    text = (
        "User-agent: GPTBot\nUser-agent: ClaudeBot\nDisallow:\n\nUser-agent: CCBot\nDisallow: /\n"
    )
    out = fd.classify(text)
    assert out["tier"] == "open"


def test_crawl_delay_read_from_star_group() -> None:
    text = "User-agent: *\nCrawl-delay: 5\nDisallow: /admin/\n"
    out = fd.classify(text)
    assert out["tier"] == "open" and out["crawl_delay"] == "5"


def test_block_page_is_not_a_real_robots_file() -> None:
    html = b"<html><head><title>Request Rejected</title></head></html>"
    assert not fd.real_robots(200, "text/plain", html)
    assert not fd.real_robots(200, "text/html", b"User-agent: *\nDisallow: /\n")
    assert fd.real_robots(200, "text/plain", b"User-agent: *\nDisallow: /\n")
