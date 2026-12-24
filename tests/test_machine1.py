"""Offline tests of the testing machine (lane machine-1): the door that hides results, the files,
the statistic's size, and the promise the ruleset makes (few false finds in worlds with none)."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import machinecheck1 as mc  # type: ignore[import-not-found]  # noqa: E402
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
    assert hyper @ mr.BIAS[:, 2] > 2 * (mr.P_BIAS @ mr.BIAS[:, 2])


@pytest.mark.parametrize("pull", [-0.7, 0.7])
def test_an_input_that_reacts_to_past_outcomes_is_no_predictor(pull: float) -> None:
    rng = np.random.default_rng(6)
    z = []
    for _ in range(400):
        y = rng.standard_normal(360)
        z.append(ms.sharp_z(ms.unit(ms.reacting(rng, 0.98, y, pull)), y)[0])
    assert abs(np.mean(z)) < 0.3  # it was 0.95 before the controls
    assert np.std(z) < 1.3


def test_the_statistic_does_not_look_ahead() -> None:
    """Months counted before m are filtered with nothing dated after m."""
    x = np.random.default_rng(7).standard_normal(400)
    th = ms.slow_filter(0.1)
    late = np.concatenate([x[:300], np.zeros(100)])
    a, b = (ms.lfilter([1.0, -ms.SLOW_PHI], [1.0, -th], v) for v in (x, late))
    assert np.allclose(a[:300], b[:300])


def test_two_meanings_of_unused(table: mr.Table) -> None:
    spans = [(i, j, *g) for i, r in enumerate(table.spans) for j, g in enumerate(r)]
    labs = {u: mr.Lab(table, u) for u in ("mechanism", "project")}
    for lab in labs.values():
        lab.test(0, 0)
    m, a, b = table.spans[0][0]
    for i, j, mk, s, e in spans:
        if (i, j) == (0, 0):
            continue
        meets = mk == m and s < b and e > a
        kin = table.family[i] == table.family[0]
        label = table.plans[i][j].fresh
        assert labs["project"].fresh(i, j) == (label and not meets)
        assert labs["mechanism"].fresh(i, j) == (label and not (meets and kin))
    assert labs["project"].unread() <= labs["mechanism"].unread()


def test_the_strongest_form_of_today_has_both_routes(table: mr.Table) -> None:
    lab = mr.Lab(table)
    res = mr.today_best(lab)
    for i in res.finds:
        first = lab.seen[(i, 0)]
        second = lab.seen.get((i, 1))
        assert first.t >= first.bar or (second is not None and mr.kill_only(second))


def test_a_large_family_is_capped() -> None:
    w, _ = world(12, pi=1.0, ir=1.0)
    for d in w.ideas:
        d.family = 0
    lab = mr.Lab(mr.tabulate(w, mr.own_bar_table()))
    mr.machine(lab)
    assert len({i for i, _ in lab.seen}) <= mr.MOST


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


def _rough(**knobs: Any) -> list[ms.Leg]:
    k = {
        **ms.KINDS["sparse"],
        "pi": 0.0,
        "hack": 0.0,
        "kids": 0,
        "p_sib": 0.0,
        "roots": 60,
        **knobs,
    }
    w, _ = ms.make_world(np.random.default_rng(12), {**k, "_des": ms.designs()})
    return [g for d in w.ideas for g in d.legs]


def test_the_check_flags_inputs_that_react_and_no_others() -> None:
    cases: dict[str, dict[str, Any]] = {
        "clean": {},
        "stale": {"stale": 1.0, "stale_w": (0.3, 0.3)},
        "react": {"react": 1.0},
    }
    share = {n: np.mean([not mc.look(g.x, g.y).use for g in _rough(**k)]) for n, k in cases.items()}
    assert share["react"] > 0.9
    assert share["clean"] < 0.05 and share["stale"] < 0.08


def test_stale_prices_and_a_reacting_input_do_fool_the_statistic() -> None:
    """The known weakness of the frozen rules: a repair has to change this test."""
    k = {"stale": 1.0, "stale_w": (0.3, 0.3), "react": 1.0, "react_lag": 2}
    assert np.mean([ms.sharp_z(g.x, g.y)[0] for g in _rough(**k)]) > 0.6
