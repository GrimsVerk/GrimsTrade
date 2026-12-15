"""p1-joint-null-2: the card's verdict, wording and plumbing rules (no data)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

PATH = Path(__file__).resolve().parents[1] / "research" / "lib" / "p1jointnull2.py"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    spec = importlib.util.spec_from_file_location("p1jointnull2_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_final_verdict_is_the_weaker_and_ignores_the_tail(m: ModuleType) -> None:
    TIMING, BETWEEN, EXPOSURE = m.jn.ORDER[2], m.jn.ORDER[1], m.jn.ORDER[0]
    rec = TIMING + m.TAIL
    assert m.final_verdict(rec, TIMING) == TIMING
    assert m.final_verdict(rec, BETWEEN) == BETWEEN
    assert m.final_verdict(rec, EXPOSURE) == EXPOSURE
    # kill-only: a stronger joint verdict never lifts a weaker record
    assert m.final_verdict(EXPOSURE, TIMING) == EXPOSURE


def test_wording_outcomes_follow_the_joint_verdict(m: ModuleType) -> None:
    TIMING, BETWEEN, EXPOSURE = m.jn.ORDER[2], m.jn.ORDER[1], m.jn.ORDER[0]
    cases = [
        ((0.01, 0.04, 0.00), "A", TIMING),
        ((0.01, 0.06, 0.00), "B", BETWEEN),
        ((0.01, 0.04, 0.06), "B", BETWEEN),
        ((0.01, 0.12, 0.00), "C", EXPOSURE),
        ((0.11, 0.01, 0.00), "C", EXPOSURE),
    ]
    for (a, c, b), w, v in cases:
        assert m.wording(a, c, b) == w
        assert m.jn.stock_verdict(a, c, b) == v


def test_plumbing_check_needs_every_recorded_value(m: ModuleType) -> None:
    obs = {"g": 0.2771, "gcl": 0.2694, "p_boot_cl": 0.0}
    pc = {"ar1": 0.001, "bb": 0.001}
    assert m.plumbing_ok(obs, 0.0, 0.0, pc)
    assert not m.plumbing_ok(obs | {"gcl": 0.2660}, 0.0, 0.0, pc)
    assert not m.plumbing_ok(obs, 0.0, 0.002, pc)
    assert not m.plumbing_ok(obs, 0.0, 0.0, {"ar1": 0.001, "bb": 0.004})


def _res(bb: tuple[int, int], jbb: tuple[int, int]) -> dict[str, object]:
    """Made-up worlds: every world of a kind has the given (falls, clusters)."""

    def ws(fc: tuple[int, int]) -> list[dict[str, float]]:
        f, c = fc
        return [{"g": 0.1, "gcl": 0.1, "falls": f, "clusters": c, "top": 0.3, "joint": 0.8}] * 5

    return {"bb": ws(bb), "jbb": ws(jbb)}


def test_wording_note_failed_validity_overrides_every_p(m: ModuleType) -> None:
    ps = [(0.001, 0.001, 0.0), (0.06, 0.08, 0.0), (0.5, 0.5, 0.5)]
    for res in (_res((40, 11), (40, 12)), _res((36, 10), (36, 10))):  # JBB below / equal BB
        for p in ps:
            note = m.wording_note(res, *p)
            assert "no wording change" in note
            assert "(A)" not in note and "(B)" not in note and "(C)" not in note


def test_wording_note_passed_validity_follows_the_p_rule(m: ModuleType) -> None:
    res = _res((40, 12), (40, 11))  # JBB 3.64 a cluster above BB 3.33
    assert "(A)" in m.wording_note(res, 0.001, 0.001, 0.0)
    assert "(B)" in m.wording_note(res, 0.01, 0.08, 0.0)
    assert "(C)" in m.wording_note(res, 0.2, 0.01, 0.0)
    assert "no wording change" not in m.wording_note(res, 0.001, 0.001, 0.0)
