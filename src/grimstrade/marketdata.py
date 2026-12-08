"""Private data source P2: an account-and-key market-data feed for the ETFs (data-exit-1;
docs/data-sources.md, "The runner's data path"). Owner rule 2026-12-08: a source that is not fully
free and open is never named on GitHub, so its name, host and endpoints live only in the private
registry and reach the run through Actions secrets.

Dormant until the Actions secret `MARKETDATA_API_KEY` is set (`key`), as `<key id>:<secret key>`.
Its endpoints come from the secret `MARKETDATA_API_CONFIG` (`CONFIG`), a JSON object:
- `daily`, `dividends`: https URL templates on one host, each with `{symbol}`, `{start}` and
  `{end}` (the daily one asks for consolidated bars, split-adjusted, not dividend-adjusted: the
  convention the record has used since 2026-11-11); an `hourly` entry is allowed and unused;
- `key_header`, `secret_header`: the request header names the two halves of the key go in;
- `dividends_field`: the answer's field that holds the distributions.
Until the key is set every caller keeps its old source. With it, the daily runner takes from
P2, per ETF: daily bars (`daily_source`) and cash distributions per unit on their ex-date
(`dividends`). No 1-hour bars (data-exit-2): P2 rows may not be kept on GitHub, an Actions cache
included, nor feed the RL work the hourly store is for.

Rate limit: P2's free tier allows 200 requests a minute. A run asks about ten (each ETF's bars
since the switch day, one page of up to 10,000 bars, and its distributions); `_get` still keeps
`MIN_INTERVAL` between two requests, so even a run that pages to `PAGES` stays under it.

P2's free tier serves consolidated history only for requests that end at least 15 minutes ago,
so every request ends `LAG` before now. No single-exchange fallback: such bars have other opens
and closes than the consolidated tape, and the record must not mix them in silently; a refused
request fails like a source that is down. The credentials travel only as request headers
(`authorize` -> `sources.HEADERS`), never in a URL, and no message here shows the key, the
config or a URL.
"""

from __future__ import annotations

import contextlib
import json
import math
import os
import time
import urllib.parse
from collections.abc import Callable, Iterator, Mapping
from datetime import UTC, date, datetime, timedelta
from typing import Any

from grimstrade import sources
from grimstrade.data import Bar, Dividend

Get = Callable[[str], bytes]
SECRET = "MARKETDATA_API_KEY"
CONFIG = "MARKETDATA_API_CONFIG"
NAME = "p2"  # the source name in data/sources.jsonl and the run's log
TEMPLATES = ("daily", "dividends")
NAMES = ("key_header", "secret_header", "dividends_field")
LAG = timedelta(minutes=20)  # the free tier: consolidated data only up to 15 minutes ago
PAGES = 20  # pages followed per request at most (a page holds up to 10,000 bars)
MIN_INTERVAL = 0.35  # seconds between two P2 requests: at most ~170 a minute, under the 200
_last = [float("-inf")]  # when the previous P2 request was sent (time.monotonic)


def _get(get: Get, url: str) -> bytes:
    wait = _last[0] + MIN_INTERVAL - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    try:
        return get(url)
    except Exception as e:  # noqa: BLE001 - every failure, in words that cannot name P2
        raise OSError(f"{NAME}: the request failed ({_plain(e)}; its text not shown)") from None
    finally:
        _last[0] = time.monotonic()


def _plain(e: Exception) -> str:
    """A failure in words that come from our side only: its HTTP status or its kind. Its own text
    can come from P2's side (a reason phrase, a certificate's host name, an echoed value) and
    name the vendor or its site, and problem lines and the Actions log are public (review-444)."""
    code = getattr(e, "code", None)
    return f"HTTP {code}" if isinstance(code, int) else type(e).__name__


@contextlib.contextmanager
def _rows(what: str) -> Iterator[None]:
    """Reading P2's rows: a malformed one fails without echoing its value (`_plain`)."""
    try:
        yield
    except (KeyError, TypeError, ValueError, AttributeError) as e:
        if str(e).startswith(f"{NAME}: "):  # our own message: no P2 text in it
            raise
        raise ValueError(f"{NAME}: {what} it could not read ({_plain(e)})") from None


def key(environ: Mapping[str, str] = os.environ) -> str | None:
    """The secret from the environment, or None when it is not set (GitHub passes an unset
    secret as an empty string)."""
    return environ.get(SECRET, "").strip() or None


def endpoints(environ: Mapping[str, str] = os.environ) -> dict[str, str]:
    """P2's endpoints from `CONFIG`. Raises ValueError (without echoing the value) when it is
    missing or malformed: the key without its config stops the run instead of guessing."""
    bad = ValueError(f"{CONFIG} is missing or malformed (the value is not shown)")
    try:
        cfg = json.loads(environ.get(CONFIG, ""))
    except ValueError:
        raise bad from None
    if not isinstance(cfg, dict):
        raise bad
    out = {}
    hosts = set()
    for name in (*TEMPLATES, *NAMES):
        value = cfg.get(name)
        if not (isinstance(value, str) and value.strip()):
            raise bad
        out[name] = value.strip()
    for name in TEMPLATES:
        url = urllib.parse.urlsplit(out[name])
        if url.scheme != "https" or not url.hostname:
            raise bad
        if not all(f"{{{p}}}" in out[name] for p in ("symbol", "start", "end")):
            raise bad
        hosts.add(url.hostname)
    if len(hosts) != 1:
        raise bad
    out["host"] = hosts.pop()
    return out


def authorize(secret: str, environ: Mapping[str, str] = os.environ) -> None:
    """Register the credentials for P2's host (from `CONFIG`) with `sources.http_get`. Raises
    ValueError (without echoing either secret) unless the key is `<key id>:<secret key>` and
    the config is whole."""
    key_id, sep, secret_key = secret.partition(":")
    if not (sep and key_id.strip() and secret_key.strip()):
        raise ValueError(f"{SECRET} must be '<key id>:<secret key>' (the value is not shown)")
    api = endpoints(environ)
    sources.HEADERS[api["host"]] = {
        api["key_header"]: key_id.strip(),
        api["secret_header"]: secret_key.strip(),
    }


def _iso(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _url(which: str, symbol: str, start: str, end: str) -> str:
    return endpoints()[which].format(symbol=symbol, start=start, end=end)


def _pages(url: str, get: Get, field: str) -> list[Any]:
    """Every item under `field` in the answer to `url`, following `next_page_token`."""
    out: list[Any] = []
    token = None
    for _ in range(PAGES):
        payload = json.loads(_get(get, url + (f"&page_token={token}" if token else "")))
        if not isinstance(payload, dict):
            raise ValueError(f"{NAME}: the answer is not an object")
        if "message" in payload and field not in payload:  # the error shape
            # Not echoed (review-444): the vendor's own text may name it or link its site, and
            # problem lines and the Actions log are public.
            raise ValueError(f"{NAME}: the source answered with an error (its text not shown)")
        items = payload.get(field)
        if isinstance(items, dict):  # distributions: {kind: [...]}
            items = [x for group in items.values() for x in group]
        out += items or []
        if not (token := payload.get("next_page_token")):
            return out
    raise ValueError(f"{NAME}: more than {PAGES} pages for one request")


def _price(r: Mapping[str, Any], f: str) -> float:
    if r.get(f) is None:
        raise ValueError(f"{NAME}: no '{f}' in a bar")
    return float(r[f])


def daily(ticker: str, since: date, get: Get, now: datetime | None = None) -> list[Bar]:
    """Daily bars from `since` on. A daily bar's time is midnight New York (04:00 or 05:00
    UTC), so its UTC date is the session's date."""
    end = (now or datetime.now(UTC)) - LAG
    out = []
    for r in _pages(_url("daily", ticker, since.isoformat(), _iso(end)), get, "bars"):
        with _rows("a bar"):
            if (d := date.fromisoformat(str(r["t"])[:10])) >= since:
                o, h, lo, c = (_price(r, f) for f in ("o", "h", "l", "c"))
                out.append(Bar(d, o, h, lo, c, float(r.get("v") or 0)))
    return sorted(out, key=lambda b: b.date)


def daily_source(secret: str) -> Callable[[str, date, Get], list[Bar]]:
    """`daily` shaped like the sources in `sources.SOURCES` (its name is what
    `data/sources.jsonl` records), with the credentials registered."""
    authorize(secret)

    def p2(ticker: str, since: date, get: Get) -> list[Bar]:
        return daily(ticker, since, get)

    return p2


def dividends(ticker: str, since: date, get: Get, now: datetime | None = None) -> list[Dividend]:
    """Cash distributions per unit from `since` on, keyed by their ex-date. Only ex-dates up to
    today: one announced for later is not a payout yet."""
    today = (now or datetime.now(UTC)).date()
    url = _url("dividends", ticker, since.isoformat(), today.isoformat())
    out = []
    for r in _pages(url, get, endpoints()["dividends_field"]):
        with _rows("a distribution"):
            if r.get("symbol") != ticker or "ex_date" not in r:
                continue
            rate = float(r.get("rate") or 0)
            if not (math.isfinite(rate) and rate > 0):
                raise ValueError(f"{NAME}: a distribution that is not a positive number")
            if since <= (d := date.fromisoformat(r["ex_date"])) <= today:
                out.append(Dividend(d, rate))
    return sorted(set(out), key=lambda x: x.ex_date)
