"""rulec-speed-1 (research/lib/rulecspeed1.py): synthetic series and the rule-C / rule-X books.

- The lane's rule-C and rule-X books are fastcap-nonstock-1's (#347) books exactly.
- The synthetic series have the carded long-run volatility and drift.
- The sign-randomised real series keep the absolute demeaned returns.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from datetime import date
from pathlib import Path
from types import ModuleType

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _load(name: str) -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location(name, LIB / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rc = _load("rulecspeed1")
ns = _load("fastcap_nonstock1")


def test_books_equal_nonstock_books() -> None:
    rng = np.random.default_rng(3)
    days, px = rc.synthetic("garch-slow", 6, 0.3, rng)
    got = rc.books(days, px)
    assert got is not None
    ref = ns.run_market("syn", "test", days, px)
    assert ref is not None
    for book in ("slow-d", "fc-ewma10", "rs-42"):
        assert math.isclose(got["C"][book], ref["C"].m[book]["sharpe"], abs_tol=1e-12)
        assert math.isclose(got["X"][book], ref["X"].m[book]["sharpe"], abs_tol=1e-12)
    assert abs(got["Cshare"]["ew21"] - rc.T) < 1e-3


def test_synthetic_vol_and_drift() -> None:
    rng = np.random.default_rng(5)
    for dgp in rc.DGPS:
        r = rc.sim_returns(dgp, 200_000, 0.3, rng)
        vol = float(r.std()) * math.sqrt(252)
        assert 0.22 < vol < 0.28, (dgp, vol)
        assert abs(float(r.mean()) - 0.3 * rc.VOL / 252) < 3 * float(r.std()) / math.sqrt(len(r))


def test_signed_real_keeps_magnitudes() -> None:
    rng = np.random.default_rng(7)
    days = [date(2020, 1, i + 1) for i in range(30)]
    px = np.cumprod(1 + rng.normal(0.001, 0.02, 30))
    _, out = rc.signed_real(days, px, 0.0, rng)
    r = px[1:] / px[:-1] - 1
    r2 = out[1:] / out[:-1] - 1
    assert np.allclose(np.abs(r2), np.abs(r - r.mean()))
