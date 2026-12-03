"""Offline tests for research/lib/sapower1.py (size-adjusted power of W73's rule variants)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import sapower1 as s  # type: ignore[import-not-found]  # noqa: E402
import w73power1 as p  # type: ignore[import-not-found]  # noqa: E402


def _draws(seed: int, n: int = 400) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    t = rng.normal(0.3, 1.3, n)
    return {
        "b": t * 5.0,
        "t": t,
        "shift": rng.normal(0, 1.3, (n, 40)),
        "iaaft": rng.normal(0, 1.3, (n, 40)),
        "s95": rng.uniform(1.8, 3.5, n),
    }


def test_margin_zero_reproduces_the_raw_rules() -> None:
    d = _draws(1)
    acf1 = np.where(np.arange(400) % 3 == 0, 0.5, 0.9)
    old = p.rules(d, acf1)
    pairs = (
        ("(a) t alone", "(a) t >= 2 alone"),
        ("(b) t + IAAFT", "(b) t + IAAFT"),
        ("(c) t + IAAFT + S", "(c) t + IAAFT + S"),
        ("(d) t + both ranks", "(d) t + both ranks"),
        ("(e) full rule", "(e) full rule"),
    )
    for r, o in pairs:
        ok, sc = s.parts(d, acf1, r)
        assert np.array_equal(s.passes(ok, sc, 0.0), old[o])
    ok, sc = s.parts(d, acf1, "(h) t + S")
    assert np.array_equal(s.passes(ok, sc, 0.0), (d["b"] > 0) & (d["t"] >= 2) & (d["t"] > d["s95"]))


def test_threshold_gives_at_most_five_percent_and_is_tight() -> None:
    d = _draws(2)
    acf1 = np.full(400, 0.9)
    for r in s.RULES:
        ok, sc = s.parts(d, acf1, r)
        d5 = s.threshold(ok, sc)
        k = int(s.passes(ok, sc, d5).sum())
        assert k <= 20
        if math.isfinite(d5):
            assert k == 20  # no ties in continuous draws
            assert int(s.passes(ok, sc, d5 - 1e-9).sum()) > 20
        else:
            assert k == int(ok.sum())


def test_t_alone_threshold_is_its_null_critical_value() -> None:
    d = _draws(3)
    ok, sc = s.parts(d, np.full(400, 0.9), "(a) t alone")
    d5 = s.threshold(ok, sc)
    crit = np.sort(d["t"])[::-1][20]
    assert math.isclose(2 + d5, crit)


def test_unreachable_size_returns_most_permissive() -> None:
    ok = np.zeros(100, dtype=bool)
    ok[:3] = True
    sc = np.linspace(-5, 5, 100)
    assert s.threshold(ok, sc) == -math.inf
    assert int(s.passes(ok, sc, -math.inf).sum()) == 3


def test_oversize_only_never_loosens() -> None:
    assert s.oversize_only(-0.4) == 0.0
    assert s.oversize_only(0.3) == 0.3
