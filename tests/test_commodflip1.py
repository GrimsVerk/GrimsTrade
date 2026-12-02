"""commod-flip-1 (research/lib/commodflip1.py; card research/cards/commod-flip-1.md).

- Re-entry starts reproduce #276's phase masks (daily and monthly) and counts.
- Episode marks: run-up, recovery and jump score on a hand-made V.
- g over all re-entries equals #276's g_raw form; a split partitions the phase steps.
"""

from __future__ import annotations

import importlib.util
import math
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
def cf() -> Any:
    pytest.importorskip("numpy")
    sys.path.insert(0, str(LIB))
    _load("reentrylean1")
    return _load("commodflip1")


def test_daily_starts_reproduce_mask(cf: Any) -> None:
    import numpy as np

    rl = sys.modules["reentrylean1"]
    o = np.array([d for d in range(8, 8 + 7 * 200) if (d - 1) % 7 < 5], dtype=np.int64)
    rng = np.random.default_rng(0)
    held = np.repeat(rng.random(len(o) // 5 + 1) < 0.6, 5)[: len(o)]
    m, n = rl.daily_window(o, held)
    st = cf.starts_daily(o, held)
    assert len(st) == n
    assert (cf.mask_from(o, st, False) == m).all()


def test_monthly_starts_reproduce_mask(cf: Any) -> None:
    import numpy as np

    rl = sys.modules["reentrylean1"]
    held = np.array([0, 1, 1, 0, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1], dtype=bool)
    m, n = rl.monthly_window(held)
    st = cf.starts_monthly(held)
    assert st == [1, 5, 13, 15] and n == 4
    assert (cf.mask_from(np.arange(len(held)), st, True) == m).all()


def _ep(cf: Any, bh: list[float], x: list[float], held: list[bool]) -> Any:
    import numpy as np

    rl = sys.modules["reentrylean1"]
    n = len(bh)
    h = np.array(held)
    win, k = rl.monthly_window(h)
    s = rl.Series("T", "COM8", 12.0, np.arange(1, n + 1) * 31, np.array(x), h, win,
                  np.zeros(n), np.array(bh), k)  # fmt: skip
    return cf.make_ep(s, [0, n])


def test_episode_marks_on_a_v(cf: Any) -> None:
    import numpy as np

    # level: 1 -> falls to 0.5 by step 6 -> back to 0.9 at step 9 (re-entry at step 9)
    bh = [0.0] * 30
    for t in range(1, 6):
        bh[t] = -0.12945  # 1 * (1-0.12945)^5 ~ 0.5
    for t in range(6, 9):
        bh[t] = 0.2164  # 0.5 * 1.2164^3 ~ 0.9
    held = [True] + [False] * 8 + [True] * 21
    e = _ep(cf, bh, [0.01] * 30, held)
    assert e.starts == [9]
    mk = cf.episode_marks(e)
    lv = cf.levels_before(e)
    assert mk["f"][0] == pytest.approx((lv[9] - lv[6]) / (lv[0] - lv[6]))
    asd = float(np.std(bh, ddof=1) * math.sqrt(12))
    assert mk["u"][0] == pytest.approx(math.log(lv[9] / lv[6]) / asd)
    assert mk["j"][0] == pytest.approx(math.log(lv[9] / lv[6]) / (asd * 0.5))


def test_g_split_partitions(cf: Any) -> None:
    import numpy as np

    rng = np.random.default_rng(3)
    n = 120
    held = list(rng.random(n) < 0.7)
    x = list(rng.normal(0.005, 0.04, n))
    e = _ep(cf, list(rng.normal(0, 0.03, n)), x, held)
    xa, h, w = np.array(x), np.array(held), e.window
    sd, mo = xa[h].std(ddof=1), xa[h & ~w].mean()
    g_all = cf.g_of(e, np.ones(len(e.starts), dtype=bool))
    assert g_all == pytest.approx((xa[h & w].mean() - mo) / sd * math.sqrt(12))
    keep = np.arange(len(e.starts)) % 2 == 0
    ph = h & w
    n1 = int((ph & np.isin(e.ep, np.flatnonzero(keep))).sum())
    n0 = int(ph.sum()) - n1
    g1, g0 = cf.g_of(e, keep), cf.g_of(e, ~keep)
    assert (n1 * g1 + n0 * g0) / (n1 + n0) == pytest.approx(g_all)
