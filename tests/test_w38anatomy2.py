"""Offline tests of w38-anatomy-2's pure helpers (research/lib/w38anatomy2.py)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import w38anatomy2 as wa  # type: ignore[import-not-found]  # noqa: E402

YEARS = [*range(1904, 1914), *range(1920, 1939), 1947]


def test_war_rows_direct_and_strict_drop_the_carded_years() -> None:
    rows = [("A", t) for t in YEARS]
    gone1 = sorted(set(YEARS) - {t for _, t in wa.war_rows(rows, strict=False)})
    gone2 = sorted(set(YEARS) - {t for _, t in wa.war_rows(rows, strict=True)})
    assert gone1 == [1920, 1921, 1947]
    assert gone2 == [1920, 1921, 1922, 1923, 1924, 1947]


def test_e2_uses_calendar_adjacent_pairs_only() -> None:
    shares = {1912: 0.1, 1913: 0.3, 1920: 0.35, 1921: 0.2, 1947: 0.05}
    v, pair = wa.e2(shares)
    assert pair == (1920, 1921)  # 1913-1920 is not adjacent although 0.65 > 0.55
    assert math.isclose(v, 0.55)
    assert math.isclose(wa.top2(shares), 0.65)


def test_year_shares_sum_to_one_and_are_sign_free() -> None:
    keys = [("A", 1920), ("B", 1920), ("A", 1921), ("B", 1930)]
    c = np.array([-0.2, -0.1, -0.3, 0.1])
    sh = wa.year_shares(keys, c)
    assert math.isclose(sum(sh.values()), 1.0)
    assert math.isclose(sh[1920], 0.6) and math.isclose(sh[1930], -0.2)


def test_derangement_has_no_fixed_point() -> None:
    rng = np.random.default_rng(0)
    for n in (2, 5, 30):
        p = wa.derangement(rng, n)
        assert sorted(p.tolist()) == list(range(n))
        assert not (p == np.arange(n)).any()


def test_episode_sets_shape_and_exclusion() -> None:
    rng = np.random.default_rng(1)
    real = frozenset({1920, 1921, 1947})
    sets = wa.episode_sets(YEARS, 2, 50, rng, real)
    assert len(sets) == 50 and len(set(sets)) == 50 and real not in sets
    for s in sets:
        assert len(s) == 3 and any(t in s and t + 1 in s for t in s)
    small = wa.episode_sets([1, 2, 3], 2, 99, rng, frozenset())
    assert sorted(tuple(sorted(s)) for s in small) == [(1, 2, 3)]


def test_gauss_remap_keeps_ranks_mean_and_sd() -> None:
    rng = np.random.default_rng(2)
    grid = rng.standard_t(2, size=(40, 2))
    mask = np.ones_like(grid, dtype=bool)
    mask[:5, 1] = False
    grid[~mask] = np.nan
    x = rng.standard_normal((40, 2, 3))
    out = wa.gauss_remap(x, grid, mask)
    for m in range(2):
        idx = mask[:, m]
        for s in range(3):
            assert (np.argsort(out[idx, m, s]) == np.argsort(x[idx, m, s])).all()
            assert math.isclose(out[idx, m, s].mean(), grid[idx, m].mean(), abs_tol=1e-9)
            assert math.isclose(out[idx, m, s].std(), grid[idx, m].std(), rel_tol=1e-9)
    assert np.isnan(out[:5, 1, :]).all()


def test_reading_rules() -> None:
    assert wa.oversized(10.0) and not wa.oversized(9.9)
    assert wa.label1(True, True) == "dose driven"
    assert wa.label1(False, True) == "war-panel driven"
    assert wa.label1(False, False).startswith("outcome-panel driven")
    assert wa.label2(90.0) == "ordinary" and wa.label2(90.1).startswith("unusual")
    assert wa.label2(9.9).startswith("less") and wa.label2(10.0) == "ordinary"
    assert wa.percentile(0.5, [0.1, 0.5, 0.9, 0.2]) == 62.5  # 2 below, 1 tie counted half


def test_mean_pair_corr_needs_common_years() -> None:
    y = {
        "A": {t: float(t % 3) for t in range(20)},
        "B": {t: float(t % 3) for t in range(20)},
        "C": {t: float(t % 2) for t in range(20)},
    }
    rows = [(i, t) for i in "AB" for t in range(20)] + [("C", t) for t in range(5)]
    assert math.isclose(wa.mean_pair_corr(y, rows), 1.0)  # C has < 10 common years
