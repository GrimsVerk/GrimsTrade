"""The three-signal mix's paper record: balanced, old enough contracts, written once, in time."""

from __future__ import annotations

import hashlib
import importlib
import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "research" / "lib"))
mix: Any = importlib.import_module("perpmix1")

T0 = datetime(2026, 1, 5, tzinfo=UTC)
FILL = T0 + timedelta(hours=13)


def bars(n: int = 60, seed: int = 0) -> Any:
    rng = np.random.default_rng(seed)
    t = mix.NEED
    close = 10 * np.exp(np.cumsum(rng.normal(0, 0.01, (t, n)), 0))
    volume = rng.uniform(1, 2, (t, n)) * np.linspace(1e6, 1e5, n)
    return mix.Bars(
        close=close,
        volume=volume,
        bought=volume * rng.uniform(0.4, 0.6, (t, n)),
        funding=np.where(np.arange(t)[:, None] % 8 == 7, rng.normal(0, 1e-4, (t, n)), 0.0),
        age=np.full(n, 5000.0),
        weekend=np.full(n, 80.0),
        weekday=np.full(n, 100.0),
        named_out=np.zeros(n, dtype=bool),
    )


def test_buys_as_much_as_it_sells_within_one_times_capital() -> None:
    w = mix.targets(bars())
    assert w.sum() == pytest.approx(0, abs=1e-12)
    assert 0.2 < np.abs(w).sum() <= 1.0


def test_leaves_out_stocks_young_contracts_and_weekend_sleepers() -> None:
    b = bars()
    b.named_out[3] = True
    b.age[4] = 700.0
    b.weekend[5] = 20.0
    w = mix.targets(b)
    assert not w[[3, 4, 5]].any() and np.count_nonzero(w) > 50


def test_low_funding_is_bought_and_high_funding_sold() -> None:
    b = bars()
    flat, tilted = mix.targets(b), bars()
    tilted.funding[-200:, 7] = -0.001
    tilted.funding[-200:, 8] = 0.001
    w = mix.targets(tilted)
    assert w[7] > flat[7] and w[8] < flat[8]


def test_tied_scores_share_a_rank() -> None:
    r = mix._rank(np.array([1.0] * 10 + [2.0] * 10 + [np.nan]))
    assert set(r[:10]) == {-0.25} and set(r[10:20]) == {0.25} and r[20] == 0.0


def test_too_little_history_is_refused() -> None:
    b = bars()
    short = mix.Bars(b.close[1:], *(getattr(b, f) for f in list(b.__annotations__)[1:]))
    with pytest.raises(ValueError, match="hours of bars"):
        mix.targets(short)


def test_a_decision_is_written_once_in_time_and_hashed_in_a_chain(tmp_path: Path) -> None:
    w = np.array([0.5, -0.5, 0.0])
    names = ["A", "B", "C"]
    for i in range(2):
        d = timedelta(days=i)
        mix.commit(tmp_path, T0 + d, T0 + d + timedelta(hours=10), FILL + d, names, w)
    lines = (tmp_path / "decisions.jsonl").read_text().splitlines()
    hashes = [json.loads(x)["sha256"] for x in (tmp_path / "hashes.jsonl").read_text().splitlines()]
    assert json.loads(lines[0])["weights"] == {"A": 0.5, "B": -0.5}
    chain = ""
    for line, want in zip(lines, hashes, strict=True):
        chain = hashlib.sha256((chain + line).encode()).hexdigest()
        assert chain == want
    with pytest.raises(ValueError, match="never rewritten"):
        mix.commit(tmp_path, T0, T0 + timedelta(hours=10), FILL, names, w)
    with pytest.raises(ValueError, match="before its fill"):
        mix.commit(tmp_path, T0, FILL, FILL, names, w)
