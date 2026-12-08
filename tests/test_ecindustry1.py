"""Offline tests of research/lib/ecindustry1.py (gate EI1, EC industry confidence)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import ecindustry1 as ei  # type: ignore[import-not-found]  # noqa: E402
import sentimenteu1 as se  # type: ignore[import-not-found]  # noqa: E402


def test_indu_rebuild_definition() -> None:
    q2 = {1: 3.0, 2: -6.0, 3: 0.0}
    q4 = {1: 9.0, 2: 3.0}
    q5 = {1: 12.0, 2: 0.0, 3: 5.0}
    # (Q2 - Q4 + Q5) / 3, only months with all three
    assert ei.indu_rebuild(q2, q4, q5) == {1: 2.0, 2: -3.0}


def test_drop_filled_only_ireland() -> None:
    d = {se.mi(2023, 1): 1.0, se.mi(2023, 2): 2.0, se.mi(2024, 7): 3.0, se.mi(2024, 8): 4.0}
    assert ei.drop_filled(d, "IE") == {se.mi(2023, 1): 1.0, se.mi(2024, 8): 4.0}
    es = {se.mi(2024, 11): 1.0}
    assert ei.drop_filled(es, "ES") == es  # industry in Spain was not stopped


def test_on_keys_and_add_ctrl() -> None:
    rows: list[tuple[str, int, float, float, dict[str, float]]] = [
        ("AT", 5, 0.1, 1.0, {}),
        ("AT", 6, 0.2, 2.0, {}),
        ("BE", 5, 0.3, 3.0, {}),
    ]
    assert ei.on_keys(rows, {("AT", 6), ("BE", 5)}) == rows[1:]
    ctrls = {"AT": {5: {"dp": 1.0}, 6: {"dp": 2.0}}}
    extra = {"AT": {6: {"cci": -1.0}}}
    assert ei.add_ctrl(ctrls, extra) == {"AT": {6: {"dp": 2.0, "cci": -1.0}}}


def test_past_returns() -> None:
    r = {m: float(m) for m in range(12)}
    out = ei.past_returns(r)
    assert list(out) == [11]
    assert out[11] == {"r12": float(sum(range(12))), "r1": 11.0}


def test_fit_col_recovers_both_slopes() -> None:
    rng = np.random.default_rng(1)
    rows = []
    for c in ("AT", "BE", "DK"):
        for m in range(200):
            a, b = rng.normal(), rng.normal()
            y = 1.0 * a - 0.5 * b + 0.01 * rng.normal()
            rows.append((c, m, y, a, {"cci": b}))
    b0, t0 = ei.fit_col(rows, ("cci",), 2, 0)
    b1, t1 = ei.fit_col(rows, ("cci",), 2, 1)
    assert abs(b0 - 1.0) < 0.02 and abs(b1 + 0.5) < 0.02
    assert t0 > 10 and t1 < -10


def test_pooled_corr_within_country() -> None:
    rows = []
    for c, shift in (("AT", 100.0), ("BE", -50.0)):
        for m in range(30):
            v = float(m % 7)
            rows.append((c, m, 0.0, v + shift, {"cci": 2 * v - shift}))
    # level differences between countries are removed by the within-country z-score
    assert abs(ei.pooled_corr(rows, "cci") - 1.0) < 1e-9
