"""Offline tests for research/lib/wide43.py (W71 `contraction-prevalence`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide36 as w36  # type: ignore[import-not-found]  # noqa: E402
import wide43 as w  # type: ignore[import-not-found]  # noqa: E402


def _un(shift: float, years: range = range(1900, 2021)) -> dict[int, float]:
    return {y: 6 + 3 * math.sin(2 * math.pi * y / 7 + shift) for y in years}


def test_flag_is_strictly_rising_and_not_bridged() -> None:
    x = {1950: 5.0, 1951: 5.5, 1952: 5.5, 1953: 5.0, 1955: 6.0, 1956: 7.0}
    f = w.rising_flags(x)
    assert f == {1951: 1.0, 1952: 0.0, 1953: 0.0, 1956: 1.0}  # 1954 missing: no 1954/1955 flag


def test_breadth_needs_min_countries_and_is_a_share() -> None:
    levels = {c: _un(i * 0.7) for i, c in enumerate(w.COUNTRIES[:9])}
    b, n = w.build_dose(levels, tuple(levels), min_n=9)
    assert min(b) == 1901 and all(v == 9 for v in n.values())
    assert all(0.0 <= v <= 1.0 for v in b.values())
    b2, _ = w.build_dose(levels, tuple(levels), min_n=10)
    assert b2 == {}


def test_mean_change_is_the_average_first_difference() -> None:
    levels = {"A": {1: 1.0, 2: 3.0}, "B": {1: 2.0, 2: 1.0}, "C": {2: 9.0}}
    assert w.mean_change(levels, ("A", "B", "C"), min_n=2) == {2: 0.5}


class _Log(dict):  # type: ignore[type-arg]
    """A dict that logs every key `get` is called with (to see what the real fit path reads)."""

    def __init__(self, data: dict[int, float], tag: str, log: list[tuple[str, int]]) -> None:
        super().__init__(data)
        self.tag, self.log = tag, log

    def get(self, key, default=None):  # type: ignore[no-untyped-def]
        self.log.append((self.tag, key))
        return super().get(key, default)


def test_earlier_dose_placebo_never_touches_its_own_outcome_window() -> None:
    # Real fit path: wide36.fit on a planted B and the 3-year window outcome (wide41.window_mean).
    # The real pairing is B(s) with outcome years s+2..s+4; for every placebo k the outcome years
    # paired with B(s) must start after s+4.
    import wide41 as w41  # type: ignore[import-not-found]

    years = list(range(1900, 2021))
    rng = np.random.default_rng(1)
    dose = {y: float(rng.uniform()) for y in years}
    world = {y: float(rng.standard_normal()) for y in years}
    y3 = w41.window_mean(world)
    assert min(w.SHIFTS) == 3 and len(w.SHIFTS) == 40
    for k in (0, *w.SHIFTS):
        log: list[tuple[str, int]] = []
        _, _, n = w36.fit(list(range(1951, 2017)), _Log(dose, "d", log), _Log(y3, "y", log), [],
                          h=w.HORIZON, shift=k, lags=w.LAGS)  # fmt: skip
        assert n == 66
        pairs = [(log[i][1], log[i + 1][1]) for i in range(0, len(log), 2)]
        assert all(a[0] == "d" and b[0] == "y" for a, b in zip(log[::2], log[1::2], strict=True))
        for s, first in pairs:  # outcome years first..first+2 paired with dose year s
            if k == 0:
                assert first == s + 2
            else:
                assert first > s + 4


def test_gate_fit_recovers_a_planted_positive_slope() -> None:
    rng = np.random.default_rng(0)
    years = list(range(1940, 2025))
    dose = {y: float(rng.uniform()) for y in years}
    out = {y + 2: 0.05 * dose[y] + 0.002 * float(rng.standard_normal()) for y in years}
    b, t, n = w36.fit(list(range(1951, 2017)), dose, out, [], h=w.HORIZON, lags=w.LAGS)
    assert n == 66 and abs(b - 0.05) < 0.005 and t > 5
    bs, ts, _ = w36.fit(list(range(1951, 2017)), dose, out, [], h=w.HORIZON, shift=5, lags=w.LAGS)
    assert abs(ts) < 4  # a shifted (older) dose has lost the planted link


def test_passes_needs_sign_t_and_every_rank() -> None:
    assert w.passes(0.1, 2.1, [1, 2])
    assert not w.passes(-0.1, 2.1, [1])
    assert not w.passes(0.1, 1.9, [1])
    assert not w.passes(0.1, 3.0, [1, 3])


def test_echo_back_is_the_lagged_correlation() -> None:
    d = {y: float(y % 7) for y in range(1900, 2021)}
    rows = list(range(1951, 2017))
    assert abs(w.echo_back(d, rows, 7) - 1.0) < 1e-12
    assert w.echo_back(d, rows, 200) != w.echo_back(d, rows, 200)  # nan: no pairs
