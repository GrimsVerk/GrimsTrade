"""Solar forecaster (research/sun): the score, the refit order and the sell / switch-off rules."""

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

SUN = Path(__file__).parents[1] / "research" / "sun"


@pytest.fixture(name="mods")
def _mods(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.setattr(sys, "path", [str(SUN), *sys.path])
    return {m: importlib.import_module(m) for m in ("core", "decide", "loc")}


def rows(n_days: int = 900) -> dict[str, Any]:
    t = np.datetime64("2018-07-14T12:00") + np.arange(n_days * 24) * np.timedelta64(60, "m")
    r = np.random.default_rng(0)
    y = r.uniform(0.1, 0.9, len(t))
    return dict(t=t, y=y, ok=np.ones(len(t), bool), site=np.arange(len(t)) % 2, X=y[:, None])


def test_refits_use_only_older_rows(mods: Any) -> None:
    core = mods["core"]
    R = rows()
    R["fold"] = np.searchsorted(core.FOLDS, R["t"].astype("M8[D]"), side="right") - 1
    seen = 0
    for _, train, test in core.splits(R):
        assert R["t"][train].max() < R["t"][test].min() - np.timedelta64(1, "D")
        seen += 1
    assert seen > 5


def test_score_is_the_miss_per_mwh_made(mods: Any) -> None:
    core = mods["core"]
    R = rows()
    assert core.cost(R, R["y"])[0] == 0
    c = core.cost(R, R["y"] * 0.8)
    assert c[0] == pytest.approx(0.2) and c[1] == pytest.approx(0.2)
    g = core.compare(R, R["y"] * 0.9, R["y"] * 0.8, n=50)
    assert g["gain"] == pytest.approx(0.5) and g["lo"] <= g["gain"] <= g["hi"]


def test_no_gain_between_equal_forecasters(mods: Any) -> None:
    core = mods["core"]
    R = rows()
    e = np.random.default_rng(1).normal(0, 0.1, (2, len(R["y"])))
    g = core.compare(R, R["y"] + e[0], R["y"] + e[1], n=300)
    assert g["lo"] < 0 < g["hi"]


def test_sell_follows_the_cost_of_each_side(mods: Any) -> None:
    d = mods["decide"]
    lv, v = [0.1, 0.25, 0.5, 0.75, 0.9], [1.0, 2.0, 5.0, 6.0, 8.0]
    assert d.sell(lv, v) == 5
    assert d.sell(lv, v, short_cost=3, long_cost=1) == 2
    assert d.sell(lv, v, short_cost=1, long_cost=3) == 6
    assert d.sell(lv, v, limit=4) == 4
    with pytest.raises(ValueError):
        d.sell(lv, v, 0, 0)


def test_the_advised_amount_costs_least_on_average(mods: Any) -> None:
    d = mods["decide"]
    y = np.random.default_rng(2).gamma(2, 2, 20000)
    lv = np.arange(0.05, 0.96, 0.05)
    best = d.sell(lv, np.quantile(y, lv), short_cost=30, long_cost=10)

    def loss(s: float) -> float:
        return float(np.mean(30 * np.maximum(s - y, 0) + 10 * np.maximum(y - s, 0)))

    assert loss(best) <= min(loss(best * 0.8), loss(best * 1.2), loss(float(np.median(y))))


def test_switching_off(mods: Any) -> None:
    d = mods["decide"]
    assert d.run_or_stop(50, can_make=3)["action"] == "run"
    assert d.run_or_stop(-20, sold=2, can_make=3) == {"action": "stop", "output": 0.0}
    assert d.run_or_stop(-20, support=30, sold=2, can_make=3)["action"] == "run"
    # two prices in one quarter hour: missing is dear, extra is worth less than nothing
    assert d.run_or_stop(80, sold=2, can_make=3, surplus_price=-40) == {
        "action": "hold",
        "output": 2,
    }


@pytest.mark.parametrize("short,extra", [(80, 80), (80, -40), (-20, -20), (0, 0)])
def test_switch_off_advice_earns_most(mods: Any, short: float, extra: float) -> None:
    d = mods["decide"]
    out = d.run_or_stop(short, sold=2, can_make=3, surplus_price=extra)["output"]
    earn = [d.money(2, m, 40, short, extra) for m in (0, 1, 2, 2.5, 3)]
    assert d.money(2, out, 40, short, extra) == pytest.approx(max(earn))


def test_sun_position(mods: Any) -> None:
    loc = mods["loc"]
    cz, az = loc.sun(np.array(["2026-06-21T11:42"], "M8[m]"), 52.4, 4.9)  # Amsterdam, solar noon
    assert np.degrees(np.arccos(cz[0])) == pytest.approx(52.4 - 23.4, abs=0.4)
    assert np.degrees(az[0]) == pytest.approx(180, abs=3)
    assert loc.sun(np.array(["2026-12-21T23:00"], "M8[m]"), 52.4, 4.9)[0][0] < 0


def test_a_forecast_made_on_other_rows_is_refused(
    mods: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    core = mods["core"]
    monkeypatch.setattr(core, "OUT", str(tmp_path))
    R = rows(5)
    core.save(R, "da", "x", R["y"])
    assert np.array_equal(core.load(R, "da", "x"), R["y"])
    R["t"] = R["t"] + np.timedelta64(15, "m")
    with pytest.raises(ValueError, match="other rows"):
        core.load(R, "da", "x")
