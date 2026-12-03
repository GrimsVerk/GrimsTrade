"""Offline tests for research/lib/commondosesize1.py (size of W73's full rule)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import commondosesize1 as c  # type: ignore[import-not-found]  # noqa: E402
import wide45 as w  # type: ignore[import-not-found]  # noqa: E402


def _panel(seed: int) -> tuple[list[w.Row], list[int], dict[int, float]]:
    rng = np.random.default_rng(seed)
    months = list(range(100, 220))
    walk = rng.standard_normal(len(months)).cumsum()
    b = {m: float(v) for m, v in zip(months, walk, strict=True)}
    for m in (150, 151, 152):  # undefined dose months inside the grid (as 2014-07..10)
        del b[m]
    rows: list[w.Row] = []
    for i, start in (("A", 100), ("B", 110), ("C", 130)):
        for m in range(start, 220):
            if m in b:
                rows.append((i, m, float(rng.normal()), float(rng.normal()), float(rng.normal())))
    return rows, months, b


def test_batched_fit_equals_wide45_fit_at_every_shift() -> None:
    rows, months, b = _panel(1)
    spec = w.Spec(m0=0, m1=10**6, lags=5)
    fill, _ = w.filled(b, 0, 10**6)
    dm = set(b)
    grid = np.array([[fill[m]] for m in months])
    for k in (0, 3, 13):
        kf = c.kfit(rows, months, dm, spec, k)
        fb, ft = c.bt(kf, grid)
        rb, rt, rn = w.fit(rows, w.common(b, ("A", "B", "C")), spec, k)
        assert len(kf.gi) == rn
        assert abs(fb[0] - rb) < 1e-9 and abs(ft[0] - rt) < 1e-9


def test_batched_fit_handles_many_columns_and_chunks_alike() -> None:
    rows, months, b = _panel(2)
    spec = w.Spec(m0=0, m1=10**6, lags=4)
    kf = c.kfit(rows, months, set(b), spec, 0)
    dg = np.random.default_rng(3).standard_normal((len(months), 7))
    b1, t1 = c.bt(kf, dg)
    b2, t2 = c.bt_chunked(kf, dg, chunk=3)
    assert np.allclose(b1, b2) and np.allclose(t1, t2)
    for j in range(7):
        rb, rt, _ = w.fit(rows, w.common(w.only(c.as_dict(months, dg[:, j]), b), "ABC"), spec)
        assert abs(rb - b1[j]) < 1e-9 and abs(rt - t1[j]) < 1e-9


def test_ar1_has_unit_variance_and_the_asked_persistence() -> None:
    x = c.ar1(np.random.default_rng(4), 400, 0.9, 400)
    assert abs(x.std() - 1) < 0.05
    a = np.mean([np.corrcoef(x[1:, j], x[:-1, j])[0, 1] for j in range(400)])
    assert abs(a - 0.9) < 0.03


def test_best_rotation_finds_a_shifted_copy() -> None:
    rng = np.random.default_rng(5)
    bvec = rng.standard_normal(200)
    mask = np.ones(200, dtype=bool)
    assert c.best_rotation(np.roll(bvec, -7), bvec, mask) > 0.999
    assert c.best_rotation(rng.standard_normal(200), bvec, mask) < 0.5


def test_components_follow_wide45_passes_on_both_sides() -> None:
    rng = np.random.default_rng(6)
    n = 300
    d = {
        "b": rng.normal(size=n),
        "t": rng.normal(scale=2.0, size=n),
        "shift": rng.normal(size=(n, 40)),
        "iaaft": rng.normal(size=(n, 40)),
        "s95": rng.uniform(1.5, 3.5, n),
        "acf1": rng.uniform(0.6, 1.0, n),
    }
    d["b"] = np.sign(d["t"]) * np.abs(d["b"])
    full = c.components(d, 1, 2.93)["full rule (nested S)"]
    for j in range(n):
        gate = d["acf1"][j] >= 0.8
        rs = w.rank_high(d["t"][j], d["shift"][j].tolist())
        ri = w.rank_high(d["t"][j], d["iaaft"][j].tolist())
        assert full[j] == w.passes(d["b"][j], d["t"][j], rs, ri if gate else None, d["s95"][j])
    mir = c.components(d, -1, 2.93)["full rule (nested S)"]
    for j in range(n):
        gate = d["acf1"][j] >= 0.8
        rs = w.rank_high(-d["t"][j], (-d["shift"][j]).tolist())
        ri = w.rank_high(-d["t"][j], (-d["iaaft"][j]).tolist())
        assert mir[j] == w.passes(-d["b"][j], -d["t"][j], rs, ri if gate else None, d["s95"][j])
