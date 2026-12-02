"""reentry-placebo-1 (research/lib/reentryplacebo1.py; card research/cards/reentry-placebo-1.md).

- The fast book is #276's book, step for step.
- Effective windows cut at the next re-entry; their union is #276's phase mask.
- A placebo draw never touches a re-entry phase, keeps the windows' lengths and does not overlap
  itself; the depth-matched draw picks among the nearest depths.
- A share-matched twin reproduces the asked share.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, LIB / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def rp() -> Any:
    pytest.importorskip("numpy")
    sys.path.insert(0, str(LIB))
    for nm in ("reentrylean1", "reentrylean1_b"):
        _load(nm)
    return _load("reentryplacebo1")


def _sleeve(rp: Any, n: int = 120, seed: int = 3) -> Any:
    import numpy as np

    rng = np.random.default_rng(seed)
    held = rng.random(n) < 0.7
    x = rng.normal(0.005, 0.04, n) * held
    sigma = np.where(np.arange(n) > 2, rng.uniform(0.05, 0.3, n), np.nan)
    win, nre = rp.rl.monthly_window(held)
    o = np.arange(n, dtype=np.int64) * 30 + 700000
    reset = np.ones(n, dtype=bool)
    reset[0] = False
    return rp.rb.Sleeve("S", "B21", "m", o, x, held.astype(float), reset, sigma, win, 0.001, nre)


def test_book_fast_equals_276_book(rp: Any) -> None:
    import numpy as np

    s = _sleeve(rp)
    k = rp.rb.k_rule_x(s.o, s.reset, s.sigma, 0.66)
    for lean in (False, True):
        ref, rsh = rp.rb.book(s, k, lean)
        x, g, rs, sg = rp.as_lists(s)
        mine, msh = rp.book_fast(x, g, rs, sg, k.tolist(), (s.window & lean).tolist(), 0.001, 0.66)
        assert np.array_equal(ref, mine) and np.array_equal(rsh, msh)


def test_effective_windows_rebuild_the_phase_mask(rp: Any) -> None:
    import numpy as np

    held = np.array([1, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 1], dtype=bool)
    re, other = rp.windows_monthly(held)
    assert re == [3, 6, 16] and 0 in other and 4 in other
    lens = rp.eff_lengths(re, 6)
    assert lens.tolist() == [3, 6, 6]
    m, _ = rp.rl.monthly_window(held)
    assert np.array_equal(rp.mask_of(np.arange(len(held)), re, lens), m)


def test_placebo_avoids_phases_and_keeps_lengths(rp: Any) -> None:
    import numpy as np

    s = _sleeve(rp, n=400, seed=5)
    dd = -np.abs(np.random.default_rng(1).normal(0, 0.2, len(s.x)))
    p = rp.make_part(s, dd, 0.2)
    rng = np.random.default_rng(0)
    for depth in (True, False):
        for _ in range(20):
            m, deps = rp.draw_placebo(p, rng, depth)
            assert not (m & s.window).any()
            if len(deps) == len(p.re_starts):  # all placed, inside the span: same lean time
                assert m.sum() == p.re_lens.sum()
            assert m.sum() <= p.re_lens.sum()


def test_depth_match_uses_nearest(rp: Any) -> None:
    import numpy as np

    n = 600
    held = (np.arange(n) // 20) % 4 != 0  # 5 flat months in every 20: re-entries every 20
    win, nre = rp.rl.monthly_window(held)
    o = np.arange(n, dtype=np.int64) * 30 + 700000
    s = rp.rb.Sleeve("S", "B21", "m", o, np.zeros(n), held.astype(float), np.ones(n, dtype=bool),
                     np.full(n, 0.1), win, 0.0, nre)  # fmt: skip
    dd = np.random.default_rng(2).uniform(-1, 0, n)
    re, _ = rp.windows_monthly(held)
    dd[re] = -0.8
    p = rp.make_part(s, dd, 1.0)
    rng = np.random.default_rng(0)
    _, d1 = rp.draw_placebo(p, rng, True)
    _, d2 = rp.draw_placebo(p, rng, False)
    assert len(d1) == len(re) == len(d2)
    assert abs(np.mean(d1) + 0.8) < 0.05 < abs(np.mean(d2) + 0.8)


def test_twin_reproduces_share(rp: Any) -> None:
    import numpy as np

    grid_r = np.array([[0.0, 0.1], [0.0, 0.3]])
    sb = rp.SeriesBooks("S", "B21", 12.0, 3, np.arange(2), np.ones(2, dtype=bool), grid_r,
                        np.array([0.6, 0.8]), np.array([0.5, 0.7]), [], [0, 2])  # fmt: skip
    r, sh, flag = rp.twin(sb, 0.7)
    assert not flag and sh == 0.7 and np.allclose(r, [0.0, 0.2])
    _, sh2, flag2 = rp.twin(sb, 0.95)
    assert flag2 and sh2 == 0.8
