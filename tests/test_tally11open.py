"""Offline tests of lane tally-11-open's pure pieces: the open-audit rule, the reading trees
without W50 / W53-W55, and the before / after flags."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t9: Any = importlib.import_module("tally9")
to: Any = importlib.import_module("tally11open")
rep: Any = importlib.import_module("tally11open_report")

ROOT = "/cache"
RES = "/repo/research/results"
P8 = ["<P8>", "<P8V>", "p8copies"]


def deny(path: str) -> str | None:
    out: str | None = to.denied(path, ROOT, RES, P8)
    return out


def test_guard_refuses_p8_folders_and_files_built_from_them() -> None:
    assert deny("/cache/hh-credit-1/<P8V>/2026-12-02/x.csv") == "P8 copy folder"
    assert deny("/cache/wide-9/p8copies-2026/x.csv") == "P8 copy folder"
    assert deny("/cache/data-long-3/p8copies/y.json") == "P8 copy folder"
    for f in ("W53-J-003.npz", "A-W50.npz", "W55-PS-010.npz", "W56-PB.json", "dose-W54.json",
              "W59-J3-000.npz", "W56.npz"):  # fmt: skip
        assert deny(f"/cache/tally-5/{f}") is not None, f
    assert deny("/cache/tally-2/check-pairs-J.json") == "denied folder tally-2"
    assert deny("/cache/private-ledger/x") is not None
    assert deny("/cache/tally-9/check-E.json") is not None
    assert deny(f"{RES}/tally-2.json") is not None
    assert deny(f"{RES}/tally-joint-1.json") is not None


def test_guard_allows_open_files() -> None:
    for p in ("/cache/tally-11-open/q2-W56-J-000.npz", "/cache/tally-9/W125-001.npz",
              "/cache/tally-9/hmap.json", "/cache/tally-7/A-W115.npz",
              "/cache/house-value-1/raw/hp2501.xlsx", "/cache/tally-1/W38-PS-000.npz",
              "/cache/tally-r114/R114-000.npz", f"{RES}/tally-9.json",
              "/elsewhere/tally-2/x.npz", "/cache/tally-8/W121-000.npz"):  # fmt: skip
        assert deny(p) is None, p
    assert to.P8_NAMED.match("W560-x.npz") is None
    assert to.P8_NAMED.match("q2-W56-J-000.npz") is None


def test_set_hash_is_order_free() -> None:
    assert to.set_hash(["b", "a"]) == to.set_hash(["a", "b"])
    assert to.set_hash(["a"]) != to.set_hash(["a", "b"])


def test_no_bound_gate_in_any_reading() -> None:
    bound = [("W121", "W56"), ("R111", "W115"), ("R117", "R106"), ("R114", "R117"),
             ("W125", "R53"), ("R111", "W55"), ("W57", "W50")]  # fmt: skip
    new = list(rep.NEW_ALL)
    trees = [*rep.common_bases(new, True).values(), *rep.common_bases(new, False).values(),
             *rep.j3_bases().values(),
             *rep.ir_bases(["R53", "W64", "R64"], new, True).values()]  # fmt: skip
    for b in trees:
        node = t9.build(b, [n for n in rep.ORDER if n in new], bound, rep.GROUPS)
        assert not rep.leaves(node) & set(to.OUT)
        assert "F5" not in rep.leaves(node)
    members: set[str] = set()
    for b in rep.common_bases(new, True)["without W41"]:
        members |= t9.members(b, rep.GROUPS)
    assert {"W56", "W59", "W115"} <= members
    assert not members & {"W50", "W53", "W54", "W55"}


def test_w115_placed_by_the_binding_flag() -> None:
    a = rep.common_bases([], True)["without W41"]
    b = rep.common_bases([], False)["without W41"]
    assert ("min", [("leaf", "F2"), ("leaf", "W115")]) in a
    assert ("leaf", "F2") in b and ("leaf", "W115") in b
    q = {n: np.full(3, 0.5) for n in ("F2", "W115", "W38", "W39", "W57", "W41n", "R106b")}
    fa = t9.evaluate(t9.build(a, [], [], rep.GROUPS), q)
    fb = t9.evaluate(t9.build(b, [], [], rep.GROUPS), q)
    assert np.all(fa >= fb)  # the bound (min) reading is never tighter


def test_r114_added_last_and_bound_to_r117() -> None:
    assert rep.ORDER[-1] == "R114"
    base = rep.common_bases(["R117", "R114"], True)["without W41"]
    node = t9.build(base, ["R117", "R114"], [("R114", "R117")], rep.GROUPS)
    q = {n: np.full(2, 0.9) for n in rep.leaves(node)}
    q["R114"] = np.full(2, 0.95)  # weaker than R117: inside the minimum it changes nothing
    q2 = dict(q)
    q2.pop("R114")
    node2 = t9.build(base, ["R117"], [], rep.GROUPS)
    assert np.allclose(t9.evaluate(node, q), t9.evaluate(node2, q2))


def test_change_and_tighten_flags() -> None:
    assert math.isclose(rep.change(0.0063, 0.0047), 0.0063 / 0.0047 - 1)
    assert math.isnan(rep.change(math.inf, 0.01))
    assert rep.tightens(0.0040, 0.0047)
    assert not rep.tightens(0.0047, 0.0047)
    assert not rep.tightens(0.0063, 0.0047)
    assert not rep.tightens(math.inf, 0.0047)


def test_drop_out_pairs() -> None:
    pairs = [("R106", "W39"), ("R111", "W55"), ("W50", "W57"), ("R111", "R117")]
    assert rep.drop_out(pairs) == [("R106", "W39"), ("R111", "R117")]
