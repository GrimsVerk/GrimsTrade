"""Offline tests of the testing machine (lane machine-1): the door that hides results, the files,
the statistic's size, and the promise the ruleset makes (few false finds in worlds with none)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import machinerules1 as mr  # type: ignore[import-not-found]  # noqa: E402
import machinescore1 as sc  # type: ignore[import-not-found]  # noqa: E402
import machinesim1 as ms  # type: ignore[import-not-found]  # noqa: E402

SMALL = {"roots": 30, "budget": 25}


def world(seed: int, **knobs: object) -> tuple[ms.World, ms.Truth]:
    made: tuple[ms.World, ms.Truth] = ms.make_world(np.random.default_rng(seed), {**SMALL, **knobs})
    return made


@pytest.fixture(scope="module")
def table() -> mr.Table:
    return mr.tabulate(world(1)[0], mr.own_bar_table())


def test_file_round_trip_gives_the_same_finds(tmp_path: Path) -> None:
    w, t = world(3, pi=0.5, ir=0.6)
    ms.save_world(tmp_path / "a-0000", w, t)
    back = ms.load_world(tmp_path / "a-0000.npz")
    assert [len(d.legs) for d in back.ideas] == [len(d.legs) for d in w.ideas]
    tab = mr.own_bar_table()
    a = mr.machine(mr.Lab(mr.tabulate(w, tab)))
    b = mr.machine(mr.Lab(mr.tabulate(back, tab)))
    assert a.finds == b.finds
    with np.load(tmp_path / "a-0000.npz") as z:
        assert "real" not in z.files and "ir" not in z.files


def test_lab_hides_and_charges(table: mr.Table) -> None:
    lab = mr.Lab(table)
    kid = next(i for i, p in enumerate(table.parent) if p >= 0)
    with pytest.raises(PermissionError):
        lab.plans(kid)
    with pytest.raises(PermissionError):
        lab.test(kid, 0)
    before = lab.left
    lab.test(0, 0)
    assert lab.left == before - 1
    with pytest.raises(PermissionError):
        lab.test(0, 0)
    lab.left = 0
    with pytest.raises(PermissionError):
        lab.test(1, 0)


def test_follow_ups_appear_only_after_a_promising_first_result(table: mr.Table) -> None:
    lab = mr.Lab(table)
    for i in list(lab.queue)[: table.budget]:
        e, new = lab.test(i, 0)
        assert bool(new) == (e.t >= 1.0)


@pytest.mark.parametrize("name", list(mr.RULES))
def test_no_rule_overspends_and_all_repeat(name: str, table: mr.Table) -> None:
    a, b = mr.RULES[name](mr.Lab(table)), mr.RULES[name](mr.Lab(table))
    assert a.tests <= table.budget
    assert a.finds == b.finds
    assert set(a.finds) <= set(a.score)


def test_sharp_statistic_is_centred_with_unit_spread_when_nothing_is_there() -> None:
    rng = np.random.default_rng(4)
    z = []
    for _ in range(600):
        x = ms.unit(ms.ar1(rng, 0.9, 360))
        y = np.sqrt(0.9) * rng.standard_normal(360) + np.sqrt(0.1) * ms.ar1(rng, 0.944, 360)
        z.append(ms.sharp_z(x, y)[0])
    assert abs(np.mean(z)) < 0.13
    assert 0.88 < np.std(z) < 1.12


def test_sharp_statistic_moves_by_d_times_ir() -> None:
    rng = np.random.default_rng(5)
    gap = []
    for _ in range(200):
        x = ms.unit(ms.ar1(rng, 0.5, 600))
        e = rng.standard_normal(600)
        z, d, _ = ms.sharp_z(x, e + 0.5 / np.sqrt(12) * x)
        gap.append(z / (0.5 * d))
    assert 0.9 < np.mean(gap) < 1.1


def test_machine_rarely_finds_anything_in_empty_worlds() -> None:
    tab = mr.own_bar_table()
    hits = sum(
        bool(mr.machine(mr.Lab(mr.tabulate(world(100 + s, pi=0.0)[0], tab))).finds)
        for s in range(20)
    )
    assert hits <= 4


def test_first_legs_wrongly_called_unused_are_found_out() -> None:
    """The rules learn that first legs flatter, though every one of them is labelled fresh."""
    w, _ = world(
        11, roots=60, budget=60, pi=0.0, hack=1.0, hack_k=4, mislabel=True, kids=0, p_sib=0.0
    )
    lab = mr.Lab(mr.tabulate(w, mr.own_bar_table()))
    fams: dict[int, mr.Family] = {}
    for i in list(lab.queue):
        assert lab.plans(i)[0].fresh
        e, _ = lab.test(i, 0)
        fams.setdefault(lab.family(i), mr.Family()).add(lab, i, 0, e, True)
    hyper = mr.believe(fams).hyper.sum(axis=(0, 1, 3))
    assert hyper @ mr.BIAS[:, 1] > 2 * (mr.P_BIAS @ mr.BIAS[:, 1])


def test_one_mechanism_counts_once() -> None:
    res = mr.Result([0, 1, 2], {0: 5.0, 1: 4.0, 2: 3.0}, 3)
    pairs, finds, true, _ = sc.mark(res, np.array([True, False, False]), [7, 7, 8])
    assert (len(pairs), finds, true) == (2, 2, 1)


def test_curve_at_share_by_hand() -> None:
    rows = [([(5.0, True), (4.0, False), (3.0, True)], 1, 1, 3)]
    c = sc.Curve(rows)
    one = np.ones(1)
    assert c.at_share(0.0, one) == 1.0
    assert c.at_share(0.34, one) == 2.0
    assert c.own(one) == (1.0, 0.0)
