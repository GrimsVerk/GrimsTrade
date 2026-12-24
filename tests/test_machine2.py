"""Lane machine-2: the repaired rules (research/lib/machinerules2.py). Made-up data only."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
import machinecheck1 as mc  # type: ignore[import-not-found]  # noqa: E402
import machinerules1 as mr  # type: ignore[import-not-found]  # noqa: E402
import machinerules2 as m2  # type: ignore[import-not-found]  # noqa: E402
import machinescore1 as sc  # type: ignore[import-not-found]  # noqa: E402
import machinescore2 as s2  # type: ignore[import-not-found]  # noqa: E402
import machinesim1 as ms  # type: ignore[import-not-found]  # noqa: E402
import machinesim2 as mw  # type: ignore[import-not-found]  # noqa: E402
import machinestudy2 as st  # type: ignore[import-not-found]  # noqa: E402
import nexttest1 as nt  # type: ignore[import-not-found]  # noqa: E402

TAB = mr.own_bar_table()


@pytest.fixture(scope="module")
def world() -> Any:
    return mw.make_world(np.random.default_rng([1402, 1]), {"_des": ms.designs()})[0]


@pytest.fixture(scope="module")
def table(world: Any) -> Any:
    return m2.tabulate2(world, TAB)


def test_the_machine_1_code_is_the_code_that_passed_the_hidden_test() -> None:
    """Commit 4a4c0fd4: rules, scorer and check byte for byte; the statistic line for line."""
    old = json.loads((LIB.parent / "results" / "machine-1-code.json").read_text())
    for name, want in old["files"].items():
        assert hashlib.sha256((LIB / name).read_bytes()).hexdigest() == want, name


@pytest.mark.parametrize("unused", sc.UNUSED)
def test_old_rules_find_the_same_on_the_new_table(world: Any, table: Any, unused: str) -> None:
    old = mr.tabulate(world, TAB)
    for name, rule in mr.RULES.items():
        a, b = rule(mr.Lab(old, unused)), rule(mr.Lab(table, unused))
        assert (a.finds, a.score, a.tests) == (b.finds, b.score, b.tests), name


# In this world two plans tie, and the last bit of a float decides which test comes first. That bit
# depends on the processor, so both outcomes are right (seen on GitHub's machines, 2026-12-24).
TIED = {("worst", "project"): [361, 57, 70, 362, 360]}


def test_old_finds_are_the_recorded_ones() -> None:
    old = json.loads((LIB.parent / "results" / "machine-1-code.json").read_text())
    for case in old["finds"]:
        rng = np.random.default_rng(case["seed"])
        w, _ = ms.make_world(rng, {**ms.KINDS[case["kind"]], "_des": ms.designs()})
        t = m2.tabulate2(w, TAB)
        for u in sc.UNUSED:
            assert mr.machine(mr.Lab(t, u)).finds in (case[u], TIED.get((case["kind"], u)))


@pytest.mark.parametrize("unused", sc.UNUSED)
def test_the_checked_table_is_the_world_without_the_data_sets_turned_away(
    world: Any, table: Any, unused: str
) -> None:
    less = ms.World([ms.Idea(d.parent, d.family, d.open_t, d.hold,
                             [g for g in d.legs if mc.look(g.x, g.y).use])
                     for d in world.ideas], world.budget)  # fmt: skip
    a = mr.machine(mr.Lab(mr.tabulate(less, TAB), unused))
    b = mr.machine(mr.Lab(m2.checked(table), unused))
    assert (a.finds, a.score) == (b.finds, b.score)


def test_side_by_side_verdict_is_the_rules_own_on_its_own_tests(table: Any) -> None:
    lab = mr.Lab(
        m2.Table2(
            **{
                **table.__dict__,
                "ev": [[m2.Evidence2(**{**e.__dict__, "use": True}) for e in r] for r in table.ev],
            }
        ),
        "project",
    )
    a, b = mr.machine(lab), m2.judge(lab, new=False)  # fmt: skip
    assert a.finds == b.finds
    assert a.score == pytest.approx(b.score)


def test_machine2_pays_for_its_tests_and_repeats(table: Any) -> None:
    lab = mr.Lab(table, "project")
    a = m2.machine2(lab)
    assert a.tests == len(lab.seen) <= table.budget and lab.left == table.budget - a.tests
    b = m2.machine2(mr.Lab(table, "project"))
    assert (a.finds, a.score) == (b.finds, b.score)


def test_machine2_refuses_a_table_without_the_new_evidence(world: Any) -> None:
    with pytest.raises(TypeError):
        m2.machine2(mr.Lab(mr.tabulate(world, TAB)))


@pytest.mark.parametrize("pull", [0.7, -0.7])
@pytest.mark.parametrize("lag", [0, 2])
def test_evidence_is_right_when_nothing_is_real(pull: float, lag: int) -> None:
    """Stale prices, slow drift, wild months and an input that reacts: the old statistic is far off
    in at least one of these cells, the new one in none."""

    def make(r: Any, y: Any, news: Any, vol: Any, phi: float) -> Any:
        return st.pulled(r, st.later(y, lag + 1), pull, phi)

    c = st.cell(300, [77, lag], make, echo=0.3, slow=0.1, rough=True)["new"]
    assert abs(c["mean"]) < 0.3 and 0.8 < c["sd"] < 1.2 and c["over_2.5"] < 0.025


def test_a_real_effect_still_shows() -> None:
    rng, z = np.random.default_rng(5), []
    for _ in range(150):
        y, _, _ = st.outcome(rng, 360, 0.1, 0.05, True)
        x = ms.unit(ms.ar1(rng, 0.9, 360))
        y = y[-360:] + 0.5 / np.sqrt(12) * y[-360:].std() * x
        a = m2.clean_z(x, y)
        z.append((a[0], 0.5 * a[1]))
    got, want = np.mean(z, axis=0)
    assert want > 2 and abs(got / want - 1) < 0.2


def test_no_outcome_is_seen_early() -> None:
    """The part of the input that is kept uses past outcomes only."""
    rng = np.random.default_rng(3)
    y, x = rng.standard_normal(300), ms.ar1(rng, 0.9, 300)
    b = y.copy()
    b[-1] += 3.0
    u = y / y.std()
    v = b / y.std()
    assert np.allclose(m2.own_part(x, y, u), m2.own_part(x, b, v))


def test_votes() -> None:
    def r(*f: int) -> Any:
        return mr.Result(list(f), {i: 1.0 for i in f}, 9)

    three = [r(1, 2), r(2, 3), r(2, 4)]
    assert sorted(m2.votes(three, 1, three[2]).finds) == [1, 2, 3, 4]
    assert m2.votes(three, 3, three[2]).finds == [2]


def test_score_command_stops_goes_on_and_agrees(tmp_path: Path, capsys: Any) -> None:
    d = tmp_path / "w"
    mw.main(["make", str(d), "rough", "2", "9"])
    s2.main(["score", str(d), "--minutes", "0", "--boot", "5"])
    assert "0 of 2" in capsys.readouterr().out
    s2.main(["score", str(d), "--boot", "5"])
    assert "machine2" in capsys.readouterr().out


def test_an_input_made_of_past_outcomes_alone_holds_no_evidence() -> None:
    rng = np.random.default_rng(8)
    y = rng.standard_normal(400)
    for x in (-st.later(y, 1), np.ones(400), st.later(np.convolve(y, np.ones(3))[:400], 1)):
        x = x - x.mean()
        z, d, vec = m2.clean_z(x, y)
        assert abs(z) < 4 and 0 < d < 2.5 and np.isfinite(vec).all()


def test_no_is_cannot_tell_when_the_input_is_made_of_past_outcomes() -> None:
    y = np.random.default_rng(9).standard_normal((2, 480))
    past = ms.unit(np.convolve(y[0], np.arange(9, 0, -1))[:480])
    legs = [ms.Leg(ms.unit(st.later(past, 1)), y[0], 0, 0, True),
            ms.Leg(ms.ar1(np.random.default_rng(10), 0.9, 480), y[1], 1, 0, True)]  # fmt: skip
    ideas = [ms.Idea(-1, i, 0.0, 1, [g]) for i, g in enumerate(legs)]
    ev = [[m2.read2(TAB, d, 0)] for d in ideas]
    t = m2.tabulate2(ms.World(ideas, 2), TAB)
    lab = mr.Lab(mr.Table(2, t.parent, t.family, t.open_t, t.plans, ev, {}, t.spans), "project")
    lab.test(0, 0)
    lab.test(1, 0)
    out = nt.judge_machine2(lab)
    assert out.finds == [] and out.note[0].startswith("cannot tell") and 1 not in out.note


ROW = np.random.default_rng(11).standard_normal((2, 300))


def _only(*at: int) -> Any:
    x = np.zeros(300)
    x[list(at)] = 1.0
    return ms.unit(x)


# (input, outcome, hold, does the data set say anything?): files the format check lets through
HARD = {
    "events in the last 11 months only, yearly": (_only(292, 297), ROW[0], 12, False),
    "one event, in the last month, yearly": (_only(299), ROW[0], 12, False),
    "outcomes add up to the same every year": (
        ROW[1], np.tile(np.r_[1.0, -1.0, np.zeros(10)], 25), 12, False),
    "one event, monthly": (_only(150), ROW[0], 1, True),
    "one event, in the first month": (_only(0), ROW[0], 1, True),
    "one event, in the last month": (_only(299), ROW[0], 1, True),
    "outcomes stand still for five years": (ROW[1], np.r_[np.zeros(80), ROW[0][80:]], 1, False),
    "outcomes move in the last months only": (ROW[1], np.r_[np.zeros(296), ROW[0][296:]], 1, False),
    "input is the last outcome": (ms.unit(st.later(ROW[0], 1)), ROW[0], 1, True),
}  # fmt: skip


@pytest.mark.parametrize("name", HARD)
def test_hard_data_sets_give_numbers_or_no_evidence(name: str) -> None:
    x, y, hold, says = HARD[name]
    idea = ms.Idea(-1, 0, 0.0, hold, [ms.Leg(x, y, 0, 0, True)])
    for e in (m2.read1(TAB, idea, 0), m2.read2(TAB, idea, 0)):
        assert np.isfinite([e.t, e.bar, e.bar_new, e.z_real, e.z, e.d]).all() and e.d > 0
        assert says or (e.t, e.z_real, e.z, e.d) == (0.0, 0.0, 0.0, m2.NIL)
    assert np.isfinite(m2.look(x, y).lean)


def test_a_world_full_of_hard_data_sets_runs_through(world: Any, tmp_path: Path) -> None:
    """One family has them all, on several markets; the other ideas are as before."""
    hard = [ms.Leg(x, y, 90 + k % 3, 10 * k, True) for k, (x, y, _, _) in enumerate(HARD.values())]
    holds = [h for _, _, h, _ in HARD.values()]
    ideas = [ms.Idea(-1, 9000, -np.inf, h, [g]) for h, g in zip(holds, hard, strict=True)]
    w = ms.World([*world.ideas[:40], *ideas], 60)
    w.ideas = [d for d in w.ideas if d.parent < 40]
    ms.save_world(tmp_path / "hard-0000", w, None)
    got = s2.one(ms.load_world(tmp_path / "hard-0000.npz"), TAB)
    for u in sc.UNUSED:
        for _, scores, _ in got[u].values():
            assert np.isfinite([v for _, v in scores]).all()


def test_the_new_table_holds_the_old_numbers(world: Any, table: Any) -> None:
    old = mr.tabulate(world, TAB)
    for a, b in zip(old.ev, table.ev, strict=True):
        for e, n in zip(a, b, strict=True):
            assert (e.t, e.bar, e.bar_new, e.z_real, e.z, e.d) == (
                n.t, n.bar, n.bar_new, n.z_real, n.z, n.d)  # fmt: skip
    assert old.corr == table.corr and old.plans == table.plans and old.spans == table.spans
