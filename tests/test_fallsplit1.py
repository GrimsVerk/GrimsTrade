"""fall-split-1 (research/lib/fallsplit1.py; card research/cards/fall-split-1.md).

- Exit step, pre-exit fall, trailing sd and total fall on a hand-made monthly episode.
- Skew G1 against a hand computation; skew needs >= 60 prior months.
- Tercile bins and the location rule.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from datetime import date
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
def fs() -> Any:
    pytest.importorskip("numpy")
    sys.path.insert(0, str(LIB))
    _load("reentrylean1")
    _load("commodflip1")
    return _load("fallsplit1")


def _ep(bh: list[float], held: list[bool]) -> Any:
    import numpy as np

    rl, cf = sys.modules["reentrylean1"], sys.modules["commodflip1"]
    n = len(bh)
    h = np.array(held)
    win, k = rl.monthly_window(h)
    o = np.array([date(1950 + t // 12, t % 12 + 1, 1).toordinal() for t in range(n)])
    s = rl.Series("T", "COM8", 12.0, o, np.full(n, 0.01), h, win, np.zeros(n), np.array(bh), k)
    return cf.make_ep(s, [0, n])


def test_fall_marks(fs: Any) -> None:
    import numpy as np

    rng = np.random.default_rng(1)
    bh = list(rng.normal(0.0, 0.02, 80))
    for t in range(70, 73):  # held while falling, exit at step 73
        bh[t] = -0.05
    held = [True] * 73 + [False] * 4 + [True] * 3
    e = _ep(bh, held)
    assert e.starts == [77]
    mk = fs.marks(e)
    lv = sys.modules["commodflip1"].levels_before(e)
    assert mk["exit"][0] == 73
    pk = float(lv[73 - 24 : 74].max())
    assert mk["F_raw"][0] == pytest.approx(math.log(pk / lv[73]))
    sd = float(np.std(bh[73 - 36 : 73], ddof=1) * math.sqrt(12))
    assert mk["F"][0] == pytest.approx(math.log(pk / lv[73]) / sd)
    assert mk["T"][0] == pytest.approx(math.log(pk / lv[73:78].min()) / sd)
    lr = np.log1p(np.array(bh[73 - 120 if 73 > 120 else 0 : 73]))
    assert mk["K"][0] == pytest.approx(fs.skew_g1(lr))


def test_skew_needs_60_months_and_exit(fs: Any) -> None:
    bh = [0.01, -0.02] * 25
    held = [True] * 40 + [False] * 3 + [True] * 7
    mk = fs.marks(_ep(bh, held))
    assert math.isnan(mk["K"][0])  # 40 prior months < 60
    assert math.isfinite(mk["F"][0])
    mk2 = fs.marks(_ep(bh, [False] * 3 + [True] * 47))
    assert len(mk2["exit"]) == 0 or math.isnan(mk2["exit"][0])


def test_skew_g1(fs: Any) -> None:
    import numpy as np

    v = np.array([0.0, 0.0, 0.0, 1.0, 5.0])
    d = v - v.mean()
    g1 = (d**3).mean() / (d**2).mean() ** 1.5
    assert fs.skew_g1(v) == pytest.approx(g1 * math.sqrt(20) / 3)
    assert fs.skew_g1(-v) == pytest.approx(-fs.skew_g1(v))


def test_bins_and_location(fs: Any) -> None:
    import numpy as np

    b = fs.bin_of(np.array([0.1, 0.5, 0.9, math.nan]), [0.3, 0.6])
    assert b.tolist() == [0, 1, 2, -1]
    top = {"t": -2.5, "diff": -0.6}
    assert fs._loc({"t": 0.0, "diff": -0.1}, top) == "flip located at high M"
    assert fs._loc({"t": -2.1, "diff": -0.5}, top) == "not located"
    assert fs._loc({"t": -2.1, "diff": -0.5}, {"t": 0.0, "diff": 0.1}) == "flip located at low M"
