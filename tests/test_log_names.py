"""log-guard-1: the daily runner's output names no private source (owner data rule 3).

The Actions log of a scheduled run is public, and so are the problem lines and reports it
commits to the record. Until 2026-12-07 the fallback ETF price source (private id P9) printed
its name there whenever it answered with a web page. This test runs the daily job's entry point
(`run_daily.main`, which sets up the log streams as the job does) offline, with fake answers:
good ones, refused requests whose error text carries the URL asked for or the host's
certificate name, web pages that are full of private names, and JSON answers in the open hosts'
error shapes whose fields and cells are those names (openhost-errors-1). It then checks that no private
name or host appears on stdout or stderr or in any file of the record, in public mode and in
private mode with dummy keys (the private feed's real host from the registry, so a URL echoed
from its config would show).

The names are private too, so they are not in this file: they come from the private registry's
`[guard]` table and its URL hosts, read through the tree guard's own loader
(`test_no_downloaded_data`), and a line counts as naming one exactly when the tree guard's own
`hits` says so (substring matching, its allowed runs). Without the registry every case skips on
CI and fails anywhere else, as the tree guard does. A failure shows each offending line with the
names masked.
"""

import contextlib
import json
import ssl
import sys
import urllib.error
from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import pytest
from test_no_downloaded_data import _strings, excuses, name_patterns, private_registry
from test_no_downloaded_data import hits as guard_hits
from test_private_record import CONFIG as P2_CONFIG
from test_private_record import HOST as P2_PLACEHOLDER
from test_private_record import SECRET
from test_private_record import market as private_market
from test_run_daily import fake_market

from grimstrade import marketdata, publish, run_daily, sources

Get = Callable[[str], bytes]
SWITCH = datetime(2026, 11, 2, 22, 30, tzinfo=UTC)  # public run (the private mode's switch day)
NEXT = SWITCH + timedelta(days=1)  # the run under test in private mode
# Private mode needs a salt secret from #502 (private-publish-3) on; a fake one, 64 hex digits.
SALT_SECRET: str | None = getattr(publish, "SALT_SECRET", None)
SALT = "5a17" * 16


class Names:
    """The registry's private names: patterns to find them, plain strings to plant them."""

    def __init__(self, registry: dict[str, Any]) -> None:
        self.patterns = name_patterns(registry)
        self.excuses = excuses(registry)
        guard = registry["guard"]
        self.hosts = sorted(
            {h for s in _strings(registry) if s.startswith(("http:", "https:"))
             if (h := urlsplit(s).hostname)}
        )  # fmt: skip
        self.words = [*guard.get("words", []), *guard.get("case_words", []), *self.hosts]
        p2 = [s for s in _strings(registry.get("P2", {})) if s.startswith("https:")]
        self.p2_host = urlsplit(p2[0]).hostname if p2 else None

    def page(self) -> bytes:
        """A web page (a block page, a notice) that names every private source and host."""
        body = " ".join(self.words)
        links = "".join(f'<a href="https://{h}/data">{h}</a>' for h in self.hosts)
        page = f"<!DOCTYPE html><html><title>{body}</title><body>{body}{links}</body></html>"
        return page.encode()

    def mask(self, line: str) -> str:
        for _, p in self.patterns:
            line = p.sub("<private>", line)
        return line

    def hits(self, text: str) -> list[str]:
        """Each line naming a private source, masked and cut to 200 characters."""
        lines = text.splitlines()
        return [self.mask(x)[:200] for x in lines if guard_hits(x, self.patterns, self.excuses)]


@pytest.fixture(scope="module")
def names() -> Names:
    return Names(private_registry())


# --- fake answers ---


def refused(url: str) -> bytes:
    """Every request fails like urllib's, with the URL asked for in the error text."""
    raise urllib.error.URLError(f"cannot reach {url}")


def wrong_certificate(url: str) -> bytes:
    """Every request fails on the server's certificate, whose host name the error text gives."""
    host = urlsplit(url).hostname
    text = f"certificate verify failed: Hostname mismatch, certificate is not valid for '{host}'"
    raise urllib.error.URLError(ssl.SSLCertVerificationError(1, text))


def web_pages(names: Names) -> Get:
    def get(url: str) -> bytes:
        return names.page()

    return get


def json_errors(names: Names) -> Get:
    """Every request answers in the open hosts' error shapes (openhost-errors-1), each field and
    cell naming every private source: the exchange's `error` list, the chart API's `error`
    object, a `message`, and rows whose cells are names instead of numbers or times."""
    words = " ".join(names.words)
    cells = [words] * 4
    answer = {
        "error": [words],
        "chart": {"error": {"code": words, "description": words}, "result": None},
        "message": words,
        "rates": [{"timestamp": words, "fundingRate": words, "relativeFundingRate": words}],
        "result": {"timestamp": [1762041600], "data": [cells], "more": False},
    }

    def get(url: str) -> bytes:
        return json.dumps(answer).encode()

    return get


def p2_error_answer(names: Names, base: Get) -> Get:
    """The private feed answers in its error shape, its text naming private sources; every other
    host answers normally."""

    def get(url: str) -> bytes:
        if urlsplit(url).hostname == names.p2_host:
            return json.dumps({"message": " ".join(names.words)}).encode()
        return base(url)

    return get


def via_real_host(names: Names, base: Get) -> Get:
    """`private_market` answers for the placeholder host: asked at the real one, answer as it."""

    def get(url: str) -> bytes:
        host = names.p2_host or P2_PLACEHOLDER
        return base(url.replace(f"https://{host}/", f"https://{P2_PLACEHOLDER}/", 1))

    return get


# --- the job's entry point, offline ---


@pytest.fixture
def job(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> Iterator[Any]:
    """`job(trail, now, get, private)`: `run_daily.main` as the daily job calls it, with `get`
    answering every request and the clock at `now`; returns (stdout, stderr)."""
    saved_headers = dict(sources.HEADERS)
    monkeypatch.setattr(marketdata, "MIN_INTERVAL", 0.0)

    def call(
        trail: Path, now: datetime, get: Get, private: bool, p2_host: str | None = None
    ) -> tuple[str, str]:
        repo = trail.parent / "code"
        repo.mkdir(exist_ok=True)
        # main() wraps the streams in private mode: put capsys's back after each call.
        streams = sys.stdout, sys.stderr
        monkeypatch.setattr(sys, "stdout", sys.stdout)
        monkeypatch.setattr(sys, "stderr", sys.stderr)
        capsys.readouterr()
        monkeypatch.setattr(sources, "http_get", lambda url, cap=None, clock=None: get(url))

        class Clock(datetime):
            @classmethod
            def now(cls, tz: Any = None) -> datetime:  # type: ignore[override]
                return now

        monkeypatch.setattr(run_daily, "datetime", Clock)
        if private:
            monkeypatch.setenv(marketdata.SECRET, SECRET)
            monkeypatch.setenv(marketdata.CONFIG, json.dumps(p2_config(p2_host)))
            if SALT_SECRET:
                monkeypatch.setenv(SALT_SECRET, SALT)
        else:
            monkeypatch.delenv(marketdata.SECRET, raising=False)
            monkeypatch.delenv(marketdata.CONFIG, raising=False)
            if SALT_SECRET:
                monkeypatch.delenv(SALT_SECRET, raising=False)
        with contextlib.suppress(SystemExit):  # exit 1 when a source failed: expected here
            run_daily.main(["--root", str(trail), "--repo", str(repo), "--fetch-cap", "600"])
        sys.stdout.flush()
        sys.stderr.flush()
        sys.stdout, sys.stderr = streams
        out, err = capsys.readouterr()
        return out, err

    yield call
    sources.HEADERS.clear()
    sources.HEADERS.update(saved_headers)


def p2_config(host: str | None) -> dict[str, str]:
    """The test's dummy feed config, at `host` (the registry's real one) instead of the
    placeholder: a URL echoed from the config would then show."""
    host = host or P2_PLACEHOLDER
    return {k: v.replace(P2_PLACEHOLDER, host) for k, v in P2_CONFIG.items()}


def record_text(trail: Path) -> str:
    """Every text file of the record the runs wrote (a fresh record: all of it is theirs)."""
    parts = []
    for p in sorted(trail.rglob("*")):
        if p.is_file() and ".git" not in p.parts:
            parts.append(p.read_bytes().decode("utf-8", "replace"))
    return "\n".join(parts)


def assert_clean(names: Names, where: str, out: str, err: str, trail: Path) -> None:
    if not (out or err):
        pytest.fail(f"{where}: the run printed nothing (did it run?)", pytrace=False)
    found = {
        "stdout": names.hits(out),
        "stderr": names.hits(err),
        "record": names.hits(record_text(trail)),
    }
    found = {k: v for k, v in found.items() if v}
    if found:  # no traceback: it would show this function's arguments, the names unmasked
        pytest.fail(f"{where}: private names in the output (masked): {found}", pytrace=False)


# --- public mode: the runner as it runs today ---

PUBLIC_CASES = ["good", "refused", "wrong_certificate", "web_pages", "json_errors"]


def public_get(case: str, names: Names) -> Get:
    return {
        "good": fake_market,
        "refused": refused,
        "wrong_certificate": wrong_certificate,
        "web_pages": web_pages(names),
        "json_errors": json_errors(names),
    }[case]


@pytest.mark.parametrize("case", PUBLIC_CASES)
def test_public_mode_output_names_no_private_source(
    case: str, names: Names, job: Any, tmp_path: Path
) -> None:
    trail = tmp_path / "trail"
    trail.mkdir()
    out, err = job(trail, SWITCH, public_get(case, names), private=False)
    assert_clean(names, f"public/{case}", out, err, trail)
    # The next evening on the same record (the second run's paths: revisions, catching up).
    out, err = job(trail, NEXT, public_get(case, names), private=False)
    assert_clean(names, f"public/{case}/next", out, err, trail)


def test_the_intraday_step_names_no_private_source(
    names: Names, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for case in PUBLIC_CASES:
        trail = tmp_path / case / "trail"
        trail.mkdir(parents=True)
        capsys.readouterr()
        run_daily.collect_intraday(tmp_path / case / "intraday", trail, NEXT,
                                   get=public_get(case, names))  # fmt: skip
        out, err = capsys.readouterr()
        assert_clean(names, f"intraday/{case}", out, err, trail)


# --- private mode with dummy keys (off on GitHub until the go) ---

# The private feed's own failure text (its error answer, a refused request with its URL) is
# shown as generic words from #502 (review-444; `marketdata._plain`). Until that is merged
# these cases are expected to fail here; they pass by themselves once it is in.
P2_GENERIC = hasattr(marketdata, "_plain")
BEFORE_502 = pytest.mark.xfail(
    not P2_GENERIC, strict=True, reason="the private feed's error text: generic since #502"
)
PRIVATE_CASES = [
    "good",
    pytest.param("refused", marks=BEFORE_502),
    pytest.param("wrong_certificate", marks=BEFORE_502),
    "web_pages",
    pytest.param("p2_error_answer", marks=BEFORE_502),
]


@pytest.mark.parametrize("case", PRIVATE_CASES)
def test_private_mode_output_names_no_private_source(
    case: str, names: Names, job: Any, tmp_path: Path
) -> None:
    if names.p2_host is None:
        pytest.skip("the private registry has no URL for the private feed")
    trail = tmp_path / "trail"
    trail.mkdir()
    good = via_real_host(names, private_market())
    out, err = job(trail, SWITCH, good, private=False)  # the switch day, public mode
    assert_clean(names, f"private/{case}/switch day", out, err, trail)
    get = {
        "good": good,
        "refused": refused,
        "wrong_certificate": wrong_certificate,
        "web_pages": web_pages(names),
        "p2_error_answer": p2_error_answer(names, good),
    }[case]
    out, err = job(trail, NEXT, get, private=True, p2_host=names.p2_host)
    # Private mode shows as the feed's label, or from #502 on as its generic problem tail.
    if not any(m in out + err for m in ("p2", getattr(publish, "GENERIC_TAIL", "p2"))):
        pytest.fail("the private feed was not asked (is private mode on?)", pytrace=False)
    assert_clean(names, f"private/{case}", out, err, trail)


def test_the_mask_hides_names_and_keeps_the_rest() -> None:
    reg = {
        "P0": {"url": "https://feed.example-vendor.test/v2/bars"},
        "P2": {"bars_url": "https://bars.example-feed.test/v1/{symbol}"},
        "guard": {"words": ["Acme Data"], "case_words": ["ZQX", "LEND"], "allow_runs": ["lending"]},
    }
    n = Names(reg)
    assert n.p2_host == "bars.example-feed.test"
    assert n.hits("SPY: FAILED cannot reach https://feed.example-vendor.test/x (ZQX)") == [
        "SPY: FAILED cannot reach https://<private>/x (<private>)"
    ]
    assert n.hits("SPY: +1 bars (yahoo)\nreconcile: 12 books") == []
    # The tree guard's own rules: a substring counts, an allowed run does not.
    assert n.hits("rates: lending 4.1") == []
    assert n.hits("rates: LENDX 4.1") == ["rates: <private>X 4.1"]
    page = n.page().decode()
    assert all(p.search(page) for _, p in n.patterns)
