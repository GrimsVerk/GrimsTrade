"""The licensed market-data vendor for ETFs: Alpaca Market Data API, free "Basic" plan
(data-exit-1; docs/data-sources.md, "The runner's data path").

Dormant until the Actions secret `MARKETDATA_API_KEY` is set (`key`), as `<key id>:<secret key>`
of an Alpaca paper-only account; until then every caller keeps Yahoo as before. With it, the
daily runner takes from Alpaca, per ETF:
- daily bars (`daily_source`): consolidated (SIP) daily bars, `adjustment=split` (raw prices,
  split-adjusted, not dividend-adjusted: the convention the record has used since 2026-11-11);
- distributions (`dividends`): the corporate-actions endpoint's cash dividends, per unit, on
  their ex-date;
- 1-hour bars (`hourly`): consolidated 1-hour bars, same adjustment.

The free plan serves SIP history only for requests whose `end` is at least 15 minutes old, so
every request ends `LAG` before now. No IEX fallback: IEX-only bars have other opens and closes
than the consolidated tape, and the record must not mix them in silently; a refused SIP request
fails like a source that is down. The credentials travel only as request headers
(`authorize` -> `sources.HEADERS`), never in a URL.
"""

from __future__ import annotations

import json
import math
import os
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, timedelta
from typing import Any

from grimstrade import sources
from grimstrade.data import Bar, Dividend

Get = Callable[[str], bytes]
SECRET = "MARKETDATA_API_KEY"
NAME = "alpaca"  # the source name in data/sources.jsonl and the run's log
HOST = "data.alpaca.markets"
BASE = f"https://{HOST}"
LAG = timedelta(minutes=20)  # free plan: SIP data only up to 15 minutes ago
PAGES = 20  # pages followed per request at most (a page holds up to 10,000 bars)


def key(environ: Mapping[str, str] = os.environ) -> str | None:
    """The secret from the environment, or None when it is not set (GitHub passes an unset
    secret as an empty string)."""
    return environ.get(SECRET, "").strip() or None


def authorize(secret: str) -> None:
    """Register the credentials for the vendor's host with `sources.http_get`. Raises
    ValueError (without echoing the secret) unless it is `<key id>:<secret key>`."""
    key_id, sep, secret_key = secret.partition(":")
    if not (sep and key_id.strip() and secret_key.strip()):
        raise ValueError(f"{SECRET} must be '<key id>:<secret key>' (the value is not shown)")
    sources.HEADERS[HOST] = {
        "APCA-API-KEY-ID": key_id.strip(),
        "APCA-API-SECRET-KEY": secret_key.strip(),
    }


def _iso(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _pages(url: str, get: Get, field: str) -> list[Any]:
    """Every item under `field` in the answer to `url`, following `next_page_token`."""
    out: list[Any] = []
    token = None
    for _ in range(PAGES):
        payload = json.loads(get(url + (f"&page_token={token}" if token else "")))
        if not isinstance(payload, dict):
            raise ValueError("alpaca: the answer is not an object")
        if "message" in payload and field not in payload:  # Alpaca's error shape
            raise ValueError(f"alpaca: {str(payload['message'])[:200]}")
        items = payload.get(field)
        if isinstance(items, dict):  # corporate actions: {type: [...]}
            items = [x for group in items.values() for x in group]
        out += items or []
        if not (token := payload.get("next_page_token")):
            return out
    raise ValueError(f"alpaca: more than {PAGES} pages for one request")


def _bars(ticker: str, timeframe: str, start: str, end: datetime, get: Get) -> list[Any]:
    url = (
        f"{BASE}/v2/stocks/{ticker}/bars?timeframe={timeframe}&start={start}&end={_iso(end)}"
        "&adjustment=split&feed=sip&limit=10000"
    )
    return _pages(url, get, "bars")


def _price(r: Mapping[str, Any], f: str) -> float:
    if r.get(f) is None:
        raise ValueError(f"alpaca: no '{f}' in the bar for {r.get('t')}")
    return float(r[f])


def daily(ticker: str, since: date, get: Get, now: datetime | None = None) -> list[Bar]:
    """Daily bars from `since` on. A daily bar's time is midnight New York (04:00 or 05:00
    UTC), so its UTC date is the session's date."""
    end = (now or datetime.now(UTC)) - LAG
    out = []
    for r in _bars(ticker, "1Day", since.isoformat(), end, get):
        if (d := date.fromisoformat(str(r["t"])[:10])) >= since:
            o, h, lo, c = (_price(r, f) for f in ("o", "h", "l", "c"))
            out.append(Bar(d, o, h, lo, c, float(r.get("v") or 0)))
    return sorted(out, key=lambda b: b.date)


def daily_source(secret: str) -> Callable[[str, date, Get], list[Bar]]:
    """`daily` shaped like the sources in `sources.SOURCES` (its name is what
    `data/sources.jsonl` records), with the credentials registered."""
    authorize(secret)

    def alpaca(ticker: str, since: date, get: Get) -> list[Bar]:
        return daily(ticker, since, get)

    return alpaca


def dividends(ticker: str, since: date, get: Get, now: datetime | None = None) -> list[Dividend]:
    """Cash distributions per unit from `since` on, keyed by their ex-date. Only ex-dates up to
    today: one announced for later is not a payout yet."""
    today = (now or datetime.now(UTC)).date()
    url = (
        f"{BASE}/v1/corporate-actions?symbols={ticker}&types=cash_dividend"
        f"&start={since.isoformat()}&end={today.isoformat()}&limit=1000"
    )
    out = []
    for r in _pages(url, get, "corporate_actions"):
        if r.get("symbol") != ticker or "ex_date" not in r:
            continue
        rate = float(r.get("rate") or 0)
        if not (math.isfinite(rate) and rate > 0):
            raise ValueError(f"alpaca: dividend rate {r.get('rate')!r} is not a positive number")
        if since <= (d := date.fromisoformat(r["ex_date"])) <= today:
            out.append(Dividend(d, rate))
    return sorted(set(out), key=lambda x: x.ex_date)


def hourly(
    ticker: str, since: datetime, now: datetime, get: Get
) -> list[tuple[datetime, float, float, float, float, float]]:
    """1-hour bars opening from `since` on, as (open time, open, high, low, close, volume). An
    hour with no trades is left out, never filled."""
    out = []
    for r in _bars(ticker, "1Hour", _iso(since), now - LAG, get):
        t = datetime.fromisoformat(str(r["t"]).replace("Z", "+00:00")).astimezone(UTC)
        if t >= since:
            o, h, lo, c = (_price(r, f) for f in ("o", "h", "l", "c"))
            out.append((t, o, h, lo, c, float(r.get("v") or 0)))
    return sorted(out)
