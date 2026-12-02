"""Offline tests for lane lomo-null-1 (research/lib/lomonull1.py)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import gatepower as gp  # type: ignore[import-not-found]  # noqa: E402
import lomonull1 as ln  # type: ignore[import-not-found]  # noqa: E402


def test_halving_rule_uses_the_fits_own_sign() -> None:
    assert ln.halves(-2.0, -1.0)
    assert not ln.halves(-2.0, -1.01)
    assert ln.halves(1.5, -0.1)  # sign cross
    assert ln.halves(-1.5, 0.2)
    assert not ln.halves(1.5, math.nan)


def test_window_is_symmetric_in_sign_and_factor() -> None:
    ts = [-2.0, 2.4, 1.6, 1.59, -2.51, math.nan, 2.5]
    assert ln.matched(ts, -2.0) == [0, 1, 2, 6]


def test_cap_sample_is_fixed_and_bounded() -> None:
    idx = list(range(100, 200))
    a = ln.cap_sample(idx, 10, seed=1)
    assert a == ln.cap_sample(idx, 10, seed=1)
    assert len(a) == 10 and len(set(a)) == 10 and set(a) <= set(idx) and a == sorted(a)
    assert ln.cap_sample(idx[:5], 10) == idx[:5]


def test_triple_sets_exact_or_sampled() -> None:
    assert len(ln.triple_sets([str(i) for i in range(7)])) == 35
    s = ln.triple_sets([str(i) for i in range(21)], n=300, seed=3)
    assert len(s) == 300 and len(set(s)) == 300
    assert s == ln.triple_sets([str(i) for i in range(21)], n=300, seed=3)


def _toy_fit(
    rows: list[tuple[str, int, float]], dose: dict[str, dict[int, float]], k: int
) -> tuple[float, float, int]:
    keep = [r for r in rows if r[1] - k in dose.get(r[0], {})]
    cs = sorted({r[0] for r in keep})
    x = np.zeros((len(keep), 1 + len(cs)))
    y = np.empty(len(keep))
    per = np.empty(len(keep), dtype=int)
    for n, (i, d, yy) in enumerate(keep):
        x[n, 0] = dose[i][d - k]
        x[n, 1 + cs.index(i)] = 1.0
        y[n] = yy
        per[n] = d
    b, t = gp.dk_fit(x, y, per, 1, 0)
    return b, t, len(keep)


def test_tag_dose_labels_rows_and_fwl_sums_to_b() -> None:
    rng = np.random.default_rng(0)
    mk = ["AA", "BB", "CC"]
    dose = {m: {p: float(rng.normal()) for p in range(0, 30)} for m in mk}
    dose["BB"] = {p: v for p, v in dose["BB"].items() if p >= 8}  # fewer defined periods
    rows = [(m, p, float(rng.normal())) for p in range(5, 30) for m in mk]
    k = 6
    b, _, n = _toy_fit(rows, dose, k)
    x, y, j = ln.capture_design(lambda: _toy_fit(rows, dose, k))
    xt, _, _ = ln.capture_design(lambda: _toy_fit(rows, ln.tag_dose(dose, mk), k), run=False)
    labels = ln.labels_from_codes(xt[:, 0], mk)
    want = [r[0] for r in rows if r[1] - k in dose[r[0]]]
    assert labels == want and len(labels) == n
    bf, parts = ln.fwl_split(x, y, j, labels)
    assert abs(bf - b) < 1e-10 and abs(sum(parts.values()) - b) < 1e-10


def test_drop_stats_and_line() -> None:
    s = ln.drop_stats(-2.0, [-1.5, -0.9], [-1.2, -1.1, 0.3], [-2.2], {"A": -0.3, "B": -0.1}, -0.4)
    assert s.single and s.few and s.h1 == 0.5 and abs(s.h2 - 1 / 3) < 1e-12 and s.h3 == 0.0
    assert s.fwl_mkt == "A" and abs(s.fwl - 75.0) < 1e-9
    assert ln.line(95.0).startswith("more")
    assert ln.line(5.0).startswith("less")
    assert ln.line(50.0).startswith("ordinary")
    assert ln.line(math.nan).startswith("too few")
