"""The three-signal mix on perpetual contracts, as a once-a-day paper record. Pretend money only.

Equal parts of three market-neutral books over the 150 most traded contracts of the last 30 days:

- carry: long low funding, short high funding (last 7 days), held a day;
- pressure: long where buyers crossed the spread most (last day), held a week;
- trend: long the winners of the 30 days before the last week, held a week.

Each book ranks the contracts, divides by recent volatility and puts half its size on each side.
The decision uses hourly bars closed by 00:00 UTC. It is written down, with a hash that can be
published at once, after the publisher releases the day's files (07:40-09:40 UTC) and before the
fill bar, 12:00-13:00 UTC. Nothing here places an order or reaches an exchange account.

Library: `targets` (pure numpy). Record: `commit` writes one decision per day, never twice.
Source of the bars and its limits: `research/perp-learn-1.md`. Bars and decisions stay private;
only the hash line is meant for a public log.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]
TOP, MONTH, WEEK, DAY = 150, 720, 168, 24
STEP = 6  # hours between the past targets that a slow holding averages over
HOLD = {"carry": 4, "pressure": 28, "trend": 28}  # in steps
NEED = 888 + 27 * STEP + 72  # bars of history `targets` wants


@dataclass(frozen=True)
class Bars:
    """Hours x contracts, the last row closing at the decision time (00:00 UTC)."""

    close: Array  # NaN where the contract did not trade
    volume: Array  # USD
    bought: Array  # USD bought by takers
    funding: Array  # rate falling due at the end of the hour
    age: Array  # hours traded since listing, at the last row
    weekend: Array  # mean hourly USD on weekends since listing, at the last row
    weekday: Array  # the same on weekdays
    named_out: NDArray[np.bool_]  # tracks a stock, fund, metal, index or currency


def _tail(x: Array, end: int, n: int) -> Array:
    out: Array = np.nansum(x[end - n + 1 : end + 1], axis=0)
    return out


def _sides(w: Array) -> Array:
    up, down = np.maximum(w, 0), np.maximum(-w, 0)
    if up.sum() <= 0 or down.sum() <= 0:
        return np.zeros_like(w)
    out: Array = 0.5 * up / up.sum() - 0.5 * down / down.sum()
    return out


def _rank(x: Array) -> Array:
    """Ranks from -0.5 to 0.5; equal values (default funding is often equal) share their mean."""
    out = np.zeros_like(x)
    ok = np.isfinite(x)
    if ok.sum() < 20:
        return out
    v = np.round(x[ok], 9)
    _, where, count = np.unique(v, return_inverse=True, return_counts=True)
    first = np.cumsum(count) - count
    out[ok] = (first + count / 2)[where] / ok.sum() - 0.5
    return out


def _filled(close: Array, limit: int = 72) -> Array:
    out, gap = close.copy(), np.zeros(close.shape[1])
    for t in range(1, len(out)):
        hole = ~np.isfinite(out[t])
        gap = np.where(hole, gap + 1, 0)
        out[t] = np.where(hole & (gap <= limit), out[t - 1], out[t])
    return out


def targets(b: Bars) -> Array:
    """Share of capital wanted in each contract (sums to 0; at most 1 in absolute value)."""
    hours, n = b.close.shape
    if hours < NEED:
        raise ValueError(f"need {NEED} hours of bars, got {hours}")
    price = _filled(b.close)
    logp = np.log(price)
    ret = np.zeros_like(price)
    ret[1:] = np.clip(np.nan_to_num(price[1:] / price[:-1] - 1), -0.99, 3)
    live = b.volume > 0
    clock = b.weekend / np.maximum(b.weekday, 1.0)
    books = {k: np.zeros(n) for k in HOLD}
    for back in range(max(HOLD.values())):
        e = hours - 1 - back * STEP
        midnight = e - (e - (hours - 1)) % DAY  # the list is fixed at the last 00:00 UTC
        month = _tail(b.volume, midnight, MONTH)
        age = b.age - live[midnight + 1 :].sum(axis=0)
        ok = live[midnight] & (age >= MONTH) & (_tail(live, midnight, DAY) >= DAY)
        ok &= ~b.named_out & (clock >= 0.45) & (month > 0)
        listed = np.zeros(n, dtype=bool)
        listed[np.argsort(-np.where(ok, month, -1.0), kind="stable")[:TOP]] = True
        listed &= ok & live[e] & (_tail(live, e, DAY) >= DAY)
        if listed.sum() < 30:
            continue
        risk = np.maximum(np.sqrt(_tail(ret**2, e, WEEK) / WEEK), 0.002)
        day_volume = np.maximum(_tail(b.volume, e, DAY), 1.0)
        score = {
            "carry": -_tail(b.funding, e, WEEK),
            "pressure": _tail(b.bought, e, DAY) / day_volume,
            "trend": logp[e - WEEK] - logp[e - 888],
        }
        for name, hold in HOLD.items():
            if back < hold:
                x = np.where(listed, score[name], np.nan)
                books[name] += _sides(_rank(x) / risk) / hold
    return np.asarray(sum(books.values()) / len(books))


def commit(
    folder: Path,
    decided: datetime,
    now: datetime,
    fill_at: datetime,
    symbols: list[str],
    weights: Array,
) -> str:
    """Write one day's decision, once, before its fill. Returns the hash line to publish."""
    if decided.tzinfo is None or now.tzinfo is None or fill_at.tzinfo is None:
        raise ValueError("times need a time zone")
    if not decided <= now < fill_at:
        raise ValueError("a decision is written after its data and before its fill")
    kept = {s: round(float(w), 6) for s, w in zip(symbols, weights, strict=True) if abs(w) > 5e-7}
    line = json.dumps(
        {
            "decided": decided.isoformat(),
            "written": now.isoformat(),
            "fill": fill_at.isoformat(),
            "weights": dict(sorted(kept.items())),
        },
        sort_keys=True,
    )
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / "decisions.jsonl"
    old = log.read_text().splitlines() if log.exists() else []
    if any(json.loads(x)["fill"] >= fill_at.isoformat() for x in old):
        raise ValueError("this fill already has a decision; lines are never rewritten")
    chain = (
        json.loads((folder / "hashes.jsonl").read_text().splitlines()[-1])["sha256"] if old else ""
    )
    digest = hashlib.sha256((chain + line).encode()).hexdigest()
    public = json.dumps({"fill": fill_at.isoformat(), "sha256": digest})
    with log.open("a") as f:
        f.write(line + "\n")
    with (folder / "hashes.jsonl").open("a") as f:
        f.write(public + "\n")
    return public
