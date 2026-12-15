"""Offline tests for pass-size-check-2's designs and pass rules (synthetic only, no data file)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
m: Any = importlib.import_module("passsizecheck2")


def test_railway_design_matches_the_record_counts_and_eras() -> None:
    d = m.rail_design()
    assert len(d) == 311
    assert sum(n for _, n in d) == 46_400
    (a0, a1), (b0, b1) = m.RAIL_ERAS
    in_b = 0
    for m0, n in d:
        last = m0 + n + m.WARM - 1
        assert (a0 <= m0 and last <= a1) or (b0 <= m0 and last <= b1)
        in_b += m0 >= b0
    assert in_b == m.RAIL_B


def test_joint_design_is_625s_bond_design() -> None:
    d = m.joint_design()
    assert len(d) == 54
    assert abs(sum(n for _, n in d) - 10_795) <= 1  # #625 rounds the lengths


def test_pass_rules() -> None:
    assert m.passes("jointnull", {"jar1": 0.01, "jbb": 0.04}) == {"pass": 1}
    assert m.passes("jointnull", {"jar1": 0.01, "jbb": 0.05}) == {"pass": 0}
    assert m.passes("jointnull", {"jar1": 0.0, "jbb": math.nan}) == {"pass": 0}
    w = {"ar1": 0.0, "bb": 0.02, "above": 1.0}
    assert m.passes("railway", w) == {"pass": 1}
    assert m.passes("railway", w | {"above": 0.0}) == {"pass": 0}
    assert m.passes("railway", w | {"jar1": 0.0, "jbb": 0.2}) == {"pass": 1, "pass_joint": 0}
