"""fastcap-nonstock-1 (research/lib/fastcap_nonstock1.py): the volatility-scaled crash drop, the
K4 threshold, the per-share pooled kill rule and no look-ahead in the rule-X books, on synthetic
data (offline).
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def fn() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("fastcap_nonstock1", LIB / "fastcap_nonstock1.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fastcap_nonstock1"] = mod
    spec.loader.exec_module(mod)
    return mod


def weekdays(a: date, n: int) -> list[date]:
    out: list[date] = []
    d = a
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_k4_threshold(fn: ModuleType) -> None:
    assert fn.k4_min(23) == 9  # fastcap-stocks-1's card
    assert fn.k4_min(26) == 10


def test_scaled_drop(fn: ModuleType) -> None:
    rng = np.random.default_rng(1)
    days = weekdays(date(2000, 1, 3), 2000)
    z = rng.standard_normal(2000)
    px1 = 100 * np.exp(np.cumsum(0.005 * z))
    px2 = 100 * np.exp(np.cumsum(0.010 * z))
    win = (days[0], days[-1])
    s1, d1 = fn.own_drop(days, px1, win)
    s2, d2 = fn.own_drop(days, px2, win)
    assert s2 == pytest.approx(2 * s1) and d2 == pytest.approx(2 * d1)
    assert d1 == pytest.approx(0.15 * s1 / 0.16)


def test_calendar_finds_placed_fall(fn: ModuleType) -> None:
    fc = fn.fc
    days = [date(2001, 1, 1) + timedelta(days=i) for i in range(400)]
    lv = np.ones(400)
    lv[200:230] = np.linspace(1.0, 0.96, 30)  # a 4% fall: found by a 3% drop, not by 15%
    lv[230:] = 0.96
    assert fc.fast_falls(days, lv) == []
    got = fc.fast_falls(days, lv, drop=0.03)
    assert len(got) == 1 and got[0][1] <= days[200] and got[0][2] == days[229]


def mk(share: float, loss: float, cr: float) -> dict[str, float]:
    return {"share": share, "crash_loss": loss, "crash_rebound": cr}


def test_per_share_sums(fn: ModuleType) -> None:
    m = SimpleNamespace(m={"slow-d": mk(0.8, 0.8, -0.4), "fc-ewma10": mk(0.5, 0.4, -0.2),
                           "rs-42": mk(0.6, 0.6, -0.3)})  # fmt: skip
    ps = fn.per_share_sums([m, m])
    assert ps["slow-d"]["crash_loss"] == pytest.approx(2.0)
    assert ps["fc-ewma10"]["crash_loss"] == pytest.approx(1.6)
    assert ps["rs-42"]["crash_rebound"] == pytest.approx(-1.0)


def test_rule_x_no_lookahead(fn: ModuleType) -> None:
    fs, fc, kf, rs = fn.fs, fn.fc, fn.kf, fn.rs
    rng = np.random.default_rng(5)
    days = weekdays(date(2000, 1, 3), 1500)
    px = 100 * np.cumprod(1 + 0.0005 + 0.01 * rng.standard_normal(1500))
    cut = 1100
    px2 = px.copy()
    px2[cut + 1 :] *= np.cumprod(1 + 0.05 * rng.standard_normal(1500 - cut - 1))

    def shares(p: np.ndarray) -> tuple[object, dict[str, np.ndarray]]:
        fr, _l, _s = fs.market_frame("x", days, p)
        o = kf.ords_of(fr.days)
        wk = np.array([d.weekday() < 5 for d in fr.days])
        sf, ss = fr.fast["ewma10"], fr.sig52
        shs = kf.x_share(kf.expanding_k_x(o, ss, 0.66), ss, 0.66)
        shf = kf.x_share(kf.expanding_k_x(o, sf, 0.66), sf, 0.66)

        def ov(t: np.ndarray) -> np.ndarray:
            out: np.ndarray = fc.overlay(fr.ex, fr.gross, rs.lagged(t, fc.LAG), fc.BAND,
                                         fc.COST).share  # fmt: skip
            return out

        return fr, {"slow": ov(shs), "fc": ov(shf),
                    "rs": ov(rs.reshare_targets(shf, shs, wk, 42).target)}  # fmt: skip

    fr, s1 = shares(px)
    _f2, s2 = shares(px2)
    i = fr.idx(days[cut]) + 1  # type: ignore[attr-defined]
    for k in s1:
        assert np.array_equal(s1[k][: i + 1], s2[k][: i + 1], equal_nan=True), k
        assert not np.array_equal(s1[k], s2[k], equal_nan=True), k


def test_judged_per_share_kills_each_alone(fn: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    """judged(): K1/K2 on the per-share sums (not the raw ones), K3 on D/SE, K4 on the count."""

    def run(fc_m: dict[str, float], d: float = -0.01, pos: int = 12) -> dict[str, bool]:
        pairs = {f"{v} - slow-d": {"D": d, "se": 0.02, "pos": pos} for v in fn.TESTED}
        monkeypatch.setattr(fn.fs, "pool", lambda ms, k4, check=True: {"pairs": pairs,
                                                                         "kills": {}})  # fmt: skip
        m = SimpleNamespace(m={"slow-d": mk(0.8, 0.8, -0.4), "fc-ewma10": fc_m,
                               "rs-42": mk(0.8, 0.4, -0.2)})  # fmt: skip
        got: dict[str, bool] = fn.judged([m], 10, check=False)["kills"]["fc-ewma10"]
        return got

    assert not any(run(mk(0.5, 0.35, -0.2)).values())  # per share 0.70 of the twin's, K2 holds
    # raw loss 0.45 < 0.75 x 0.8, but per share 0.9 > 0.75 x 1.0: K1 kills on its own
    got = run(mk(0.5, 0.45, -0.2))
    assert got["K1"] and sum(got.values()) == 1
    got = run(mk(0.5, 0.35, -0.3))  # crash + rebound per share -0.6 < the twin's -0.5
    assert got["K2"] and sum(got.values()) == 1
    got = run(mk(0.5, 0.35, -0.2), d=-0.03)
    assert got["K3"] and sum(got.values()) == 1
    got = run(mk(0.5, 0.35, -0.2), pos=9)
    assert got["K4"] and sum(got.values()) == 1
