"""ecy-parts-1's ablations change only what the card says (research/lib/ecyparts1.py)."""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import replace
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def mod() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("ecyparts1_under_test", LIB / "ecyparts1.py")
    assert spec and spec.loader
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def synthetic(m: Any, seed: int) -> Any:
    inv = m.inv
    rng = np.random.default_rng(seed)
    n = inv.N
    y = 0.04 + np.cumsum(rng.normal(0, 0.001, n)) * 0.1
    P = 10 * np.exp(np.cumsum(rng.normal(0.003, 0.03, n)))
    return inv.Raw(
        P=P,
        E=P / 15 * np.exp(rng.normal(0, 0.1, n)),
        CPI=10 * np.exp(np.cumsum(rng.normal(0.002, 0.004, n))),
        y=y,
        rf=np.abs(rng.normal(0.003, 0.001, n)),
        S=rng.normal(0.007, 0.04, n),
        B=inv.bond_returns(y),
        realtr=P.copy(),
    )


def test_parts_rebuild_invest1_ecy(mod: Any) -> None:
    raw = synthetic(mod, 1)
    p = mod.parts(raw)
    ecy = mod.inv.signals(raw)["ecy"]
    assert np.allclose(p["ey"] - (p["y"] - p["infl10"]), ecy, equal_nan=True)
    assert np.allclose(mod.ablated_signal(raw, "full"), ecy, equal_nan=True)


def test_full_ablation_is_ecy_trend(mod: Any) -> None:
    raw = synthetic(mod, 2)
    w = mod.trend(mod.tilt_weights(mod.ablated_signal(raw, "full")), mod.inv.signals(raw))
    ref = mod.inv.ecy_trend(mod.inv.signals(raw))
    assert np.array_equal(w[0], ref[0]) and np.array_equal(w[1], ref[1])


@pytest.mark.parametrize(("name", "kept"), [("no-cape", ("y", "infl10")),
                                            ("no-infl", ("ey", "y")),
                                            ("no-yield", ("ey", "infl10"))])  # fmt: skip
def test_ablated_signal_is_the_other_two_parts(mod: Any, name: str, kept: tuple[str, str]) -> None:
    raw = synthetic(mod, 3)
    p = mod.parts(raw)
    sign = {"ey": 1.0, "y": -1.0, "infl10": 1.0}
    want = sign[kept[0]] * p[kept[0]] + sign[kept[1]] * p[kept[1]]
    full_nan = np.isnan(mod.ablated_signal(raw, "full"))
    sig = mod.ablated_signal(raw, name)
    assert np.array_equal(np.isnan(sig), full_nan)  # same months as the full ecy
    assert np.allclose(sig[~full_nan], want[~full_nan])


def test_frozen_input_cannot_move_the_weights(mod: Any) -> None:
    """Changing earnings moves no-cape not at all; changing the yield path (bond returns kept)
    moves no-yield not at all."""
    raw = synthetic(mod, 4)
    rng = np.random.default_rng(9)
    e2 = replace(raw, E=raw.E * rng.uniform(0.5, 2.0, len(raw.E)))
    y2 = replace(raw, y=raw.y * rng.uniform(0.5, 2.0, len(raw.y)))
    for name, other in (("no-cape", e2), ("no-yield", y2)):
        w, w2 = mod.ablation(raw, name), mod.ablation(other, name)
        assert np.array_equal(w[0], w2[0]) and np.array_equal(w[1], w2[1]), name
    assert not np.array_equal(mod.ablation(raw, "full")[0], mod.ablation(e2, "full")[0])


def test_no_value_is_6040_inside_trend(mod: Any) -> None:
    raw = synthetic(mod, 5)
    g = mod.inv.signals(raw)
    s, b = mod.ablation(raw, "no-value")
    assert np.allclose(s, 0.6 * mod.inv._on(g["mom_s"]))
    assert np.allclose(b, 0.4 * mod.inv._on(g["mom_b"]))


def test_simplified_rule_ignores_the_bond_yield_signal(mod: Any) -> None:
    """cape-infl-trend's tilt does not use y: a different yield path with the same bond
    returns gives the same weights."""
    raw = synthetic(mod, 6)
    w = mod.cape_infl_trend(raw)
    w2 = mod.cape_infl_trend(replace(raw, y=raw.y[::-1].copy()))
    assert np.array_equal(w[0], w2[0]) and np.array_equal(w[1], w2[1])


def test_schemes_touch_only_what_they_say(mod: Any) -> None:
    raw = synthetic(mod, 7)
    k = mod.K53
    jan = mod.jan_points(raw)
    assert all(jan.y[i] == raw.y[(i // 12) * 12] for i in range(k))
    assert np.array_equal(jan.y[k:], raw.y[k:])
    assert np.array_equal(jan.B[: k + 1], raw.rf[: k + 1])
    assert np.allclose(jan.B[k + 1 :], raw.B[k + 1 :])
    a = mod.post53(raw)
    assert np.isnan(a.y[:k]).all() and np.isnan(a.B[: k + 1]).all()
    lead = mod.bills_before53(raw)
    assert np.array_equal(lead.y, raw.y) and np.array_equal(lead.B[k + 1 :], raw.B[k + 1 :])
    assert np.array_equal(mod.bills_only(raw).B, raw.rf)


@pytest.mark.parametrize("name", ["no-cape", "no-infl", "no-yield", "no-value"])
def test_ablations_ignore_the_future(mod: Any, name: str) -> None:
    """Scrambling every input after month t leaves the weights decided up to t unchanged."""
    raw = synthetic(mod, 8)
    t = int(mod.inv.N * 0.7)
    rng = np.random.default_rng(10)

    def mess(x: np.ndarray, last_ok: int) -> np.ndarray:
        out = x.copy()
        out[last_ok + 1 :] *= rng.uniform(0.5, 2.0, len(x) - last_ok - 1)
        return out

    y = mess(raw.y, t)
    B = np.concatenate([raw.B[: t + 1], mod.inv.bond_returns(y)[t + 1 :]])
    dirty = replace(raw, P=mess(raw.P, t), E=mess(raw.E, t), CPI=mess(raw.CPI, t), y=y,
                    S=mess(raw.S, t), rf=mess(raw.rf, t), B=B)  # fmt: skip
    w, w2 = mod.ablation(raw, name), mod.ablation(dirty, name)
    assert np.allclose(w[0][: t + 1], w2[0][: t + 1])
    assert np.allclose(w[1][: t + 1], w2[1][: t + 1])


def test_classify_follows_the_card(mod: Any) -> None:
    assert mod.classify(0.10, 0.04, 0.2) == "carries"
    assert mod.classify(0.10, 0.04, 0.05) == "partly"  # small but still significant
    assert mod.classify(0.10, 0.085, 0.3) == "adds nothing"
    assert mod.classify(0.10, 0.12, 0.01) == "adds nothing"
    assert mod.classify(0.10, 0.06, 0.2) == "partly"


def test_schemes_match_invest_rescore_1(mod: Any) -> None:
    """The re-implemented (a) and (b) schemes equal invest-rescore-1's (PR #250)."""
    spec = importlib.util.spec_from_file_location("investrescore1_ref", LIB / "investrescore1.py")
    assert spec and spec.loader
    ref = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = ref
    spec.loader.exec_module(ref)
    raw = synthetic(mod, 11)
    for mine, theirs in ((mod.jan_points(raw), ref.jan_points(raw)),
                         (mod.post53(raw), ref.post53(raw))):  # fmt: skip
        assert np.array_equal(mine.y, theirs.y, equal_nan=True)
        assert np.array_equal(mine.B, theirs.B, equal_nan=True)
