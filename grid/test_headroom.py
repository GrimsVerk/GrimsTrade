"""The megawatt comparison is fair: same hours, same miss rate, no look ahead. On made-up data.

PYTHONPATH=grid pytest grid/test_headroom.py
"""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

pytest.importorskip("openstef_beam")
sys.path.insert(0, str(Path(__file__).parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import headroom  # noqa: E402
from gridlib import QCOLS  # noqa: E402

KEYS = [f"{g}/Fake {i}" for g in ("mv_feeder", "transformer") for i in range(3)]
NORMAL = np.array([-1.645, -1.282, -0.524, 0, 0.524, 1.282, 1.645])


def made_up(error: float, up: float = 0.0, later: float = 0.0) -> dict:
    """Stations with the same load for every forecast. `error` is the size of the misses, `up` a tilt."""
    out = {}
    t = pd.date_range("2024-03-01", periods=96 * 150, freq="15min", tz="UTC")
    for i, k in enumerate(KEYS):
        rng = np.random.default_rng(i)
        known = 10 + 4 * np.sin(np.arange(len(t)) / 96 * 2 * np.pi) + rng.normal(0, 1, len(t))
        noise = rng.normal(0, 1, len(t))
        y = pd.Series(known + noise, index=t)
        y[t >= pd.Timestamp("2024-06-01", tz="UTC")] += later
        mid = known + (1 - error) * noise
        q = pd.DataFrame(mid[:, None] + error * (NORMAL + up), index=t, columns=QCOLS)
        out[k] = (SimpleNamespace(upper_limit=14.5e6, lower_limit=4e6), y, q)
    return out


def test_every_run_starts_after_28_days_and_has_the_same_miss_rate():
    runs = [headroom.side(made_up(*a), 1, KEYS) for a in ((1.0,), (0.8,), (0.8, 0.5))]
    tables = [headroom.table(d) for d in runs]
    for d, t in zip(runs, tables, strict=True):
        assert d["day"].min() == pd.Timestamp("2024-04-05", tz="UTC")  # first weekly reset with 28 past days
        assert (t["n"] == tables[0]["n"]).all()
        for _, g in d.groupby("group"):
            passed = (g["y"] - g["mid"]) / g["spread"] > g["e"].quantile(1 - headroom.BUDGET)
            assert passed.mean() == pytest.approx(headroom.BUDGET, abs=2 / len(g))
        assert t["miss_even"].mean() <= headroom.BUDGET


def test_better_forecast_offers_more_and_a_tilt_alone_offers_nothing_extra():
    base, better, tilted = (headroom.side(made_up(*a), 1, KEYS) for a in ((1.0,), (0.8,), (1.0, 0.5)))
    g, lo, hi = headroom.gain(better, base, 100)
    assert 0 < lo < g < hi
    assert g == pytest.approx(
        headroom.table(better)["even"].sum() / headroom.table(base)["even"].sum() - 1, abs=1e-3
    )
    assert headroom.gain(tilted, base, 20) == pytest.approx((0, 0, 0), abs=1e-9)


def test_the_offer_does_not_see_the_future():
    a, b = (headroom.side(made_up(1.0, later=x), 1, KEYS) for x in (0.0, 5.0))
    early = (a["day"] < pd.Timestamp("2024-06-01", tz="UTC")).to_numpy()
    np.testing.assert_array_equal(a["offer"][early], b["offer"][early])
    assert not np.allclose(a["offer"][~early], b["offer"][~early])
