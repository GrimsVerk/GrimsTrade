"""fastcap-stocks-1 (research/lib/fastcap_stocks1.py): per-market sleeve, scored window, joint
pooled bootstrap and the pooled kill rule, on synthetic data (offline).

- The sleeve with the bill rate at 0 earns position x the index return.
- The scored window starts on a 1st at least 371 days after the first invested day.
- The joint bootstrap draws the same days for every market: two copies of one market give the
  same draws as the market alone.
- Each pooled kill condition kills alone.
- No look-ahead: changing returns after day D leaves every share through D + 1 unchanged.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def fs() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("fastcap_stocks1", LIB / "fastcap_stocks1.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fastcap_stocks1"] = mod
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


def market(seed: int, n: int = 1500, drift: float = 0.0005) -> tuple[list[date], np.ndarray]:
    rng = np.random.default_rng(seed)
    days = weekdays(date(2000, 1, 3), n)
    r = drift + 0.01 * rng.standard_normal(n)
    return days, 100 * np.cumprod(1 + r)


def test_sleeve_cash_at_zero(fs: ModuleType) -> None:
    days, px = market(1)
    fr, _level, start = fs.market_frame("x", days, px)
    ret = dict(zip(days[1:], px[1:] / px[:-1] - 1, strict=True))
    prev = 0.0
    for i, d in enumerate(fr.days):
        if d not in ret:
            assert fr.ex[i] == 0.0
            continue
        g = fr.gross[i]
        assert fr.ex[i] == pytest.approx(g * ret[d] - 0.0002 * abs(g - prev))
        prev = g
    assert fr.rf.sum() == 0.0
    assert start >= days[0] + timedelta(days=365)


def test_scored_window(fs: ModuleType) -> None:
    a, b = fs.scored_window(date(2001, 3, 15), date(2010, 1, 1))
    assert a.day == 1 and (a - date(2001, 3, 15)).days >= 371
    assert a == date(2002, 4, 1)
    assert b == date(2010, 1, 1)
    assert fs.scored_window(date(2001, 3, 15), date(2005, 1, 1)) is None
    assert fs.first_first(date(2001, 12, 2)) == date(2002, 1, 1)


def test_joint_bootstrap_same_days(fs: ModuleType) -> None:
    rng = np.random.default_rng(3)
    a, b = 0.001 + 0.01 * rng.standard_normal(800), 0.01 * rng.standard_normal(800)
    se1, d1 = fs.pooled_se([a], [b], [0], 800, draws=200)
    se2, d2 = fs.pooled_se([a, a], [b, b], [0, 0], 800, draws=200)
    assert np.allclose(d1, d2) and se1 == pytest.approx(se2)
    # a market offset on the grid only sees its own days
    s = fs.joint_sharpes([a], [100], 900, np.arange(50))
    assert np.isnan(s[0])


def test_pooled_kills_each_alone(fs: ModuleType) -> None:
    ok = {"loss_v": 0.5, "loss_t": 1.0, "cr_v": 0.1, "cr_t": 0.0, "d": -0.01, "se": 0.02,
          "pos": 12, "k4_min": 9}  # fmt: skip
    assert not any(fs.pooled_kills(**ok).values())
    for key, val, kill in (("loss_v", 0.8, "K1"), ("loss_t", -0.1, "K1"), ("cr_v", -0.1, "K2"),
                           ("d", -0.03, "K3"), ("pos", 8, "K4")):  # fmt: skip
        got = fs.pooled_kills(**{**ok, key: val})
        assert got[kill] and sum(got.values()) == 1, (key, got)


def test_no_lookahead(fs: ModuleType) -> None:
    days, px = market(5)
    fr, _l, start = fs.market_frame("x", days, px)
    cut = 900
    d_cut = days[cut]
    px2 = px.copy()
    px2[cut + 1 :] *= np.cumprod(
        1 + 0.05 * np.random.default_rng(9).standard_normal(len(px) - cut - 1)
    )
    fr2, _l2, _s = fs.market_frame("x", days, px2)
    rs, fc = fs.rs, fs.fc
    wk = np.array([d.weekday() < 5 for d in fr.days])

    def shares(f: object) -> dict[str, np.ndarray]:
        def ov(t: np.ndarray) -> np.ndarray:
            b = fc.overlay(f.ex, f.gross, rs.lagged(t, fc.LAG), fc.BAND, fc.COST)  # type: ignore[attr-defined]
            out: np.ndarray = b.share
            return out

        sf, ss = f.fast["ewma10"], f.sig52  # type: ignore[attr-defined]
        return {
            "slow": ov(rs.share(0.1, ss)),
            "fc": ov(rs.share(0.1, sf)),
            "rs": ov(rs.reshare_targets(rs.share(0.1, sf), rs.share(0.12, ss), wk, 42).target),
        }

    s1, s2 = shares(fr), shares(fr2)
    i = fr.idx(d_cut) + 1
    for k in s1:
        assert np.array_equal(s1[k][: i + 1], s2[k][: i + 1]), k
        assert not np.array_equal(s1[k], s2[k]), k
