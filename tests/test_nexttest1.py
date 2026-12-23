"""Offline tests of the command that names the next test (lane machine-1), and its rehearsals on
made-up worlds. The main one: stepping through a world with the command gives the same tests in the
same order, and the same finds, as the rule on the whole world at once. At full size:

uv run python tests/test_nexttest1.py rehearse KIND N SEED [RULE ...]
uv run python tests/test_nexttest1.py measure KIND N SEED OUT.json   # what other verdicts are worth
"""

from __future__ import annotations

import json
import sys
import tempfile
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import machinecheck1 as mc  # type: ignore[import-not-found]  # noqa: E402
import machinerules1 as mr  # type: ignore[import-not-found]  # noqa: E402
import machinerules2 as m2  # type: ignore[import-not-found]  # noqa: E402
import machinesim1 as ms  # type: ignore[import-not-found]  # noqa: E402
import nexttest1 as nt  # type: ignore[import-not-found]  # noqa: E402

Line = dict[str, Any]
TODAY = nt.RULES["today"]
# Today's rules in every form: both routes, follow-ups last or first, and each route alone. The
# verdict on tests already run (`judge`) exists for the forms with both routes only.
LEADS = {
    "today": TODAY,
    "machine": nt.RULES["machine"],
    "machine2": nt.RULES["machine2"],
    "today_run": replace(TODAY, run=mr.today_run),
    "today_bar": replace(TODAY, run=mr.today_bar),
    "today_chain": replace(TODAY, run=mr.today_chain),
    "machine unchecked": replace(nt.RULES["machine"], check=False),
}
JUDGED = ("today", "machine", "machine2", "today_run", "machine unchecked")


def make(kind: str, seed: int, n: int, **knobs: Any) -> tuple[Any, Any]:
    k = ms.KINDS[kind] if kind in ms.KINDS else {**ms.KINDS["sparse"], "pi": 0.08, **mc.CASES[kind]}
    return ms.make_world(np.random.default_rng([seed, n]), {**k, "_des": ms.designs(), **knobs})  # type: ignore[no-any-return]


def as_idea(w: Any, i: int) -> Line:
    """Idea i of a made-up world, as a person would write it down."""
    d = w.ideas[i]
    legs = [
        {
            "set": f"s{j}",
            "market": f"m{g.market}",
            "start": f"{1800 + g.start // 12}-{g.start % 12 + 1:02d}",
            "months": len(g.y),
            "study_read": not g.fresh,
            "test_read": False,
        }
        for j, g in enumerate(d.legs)
    ]
    parent = f"i{d.parent}" if d.parent >= 0 else None
    return {
        "idea": f"i{i}",
        "family": f"f{d.family}",
        "parent": parent,
        "hold": d.hold,
        "past_prices": False,
        "legs": legs,
    }


def put(folder: Path, w: Any, leg: str, part: str) -> None:
    i, j = where(leg)
    np.save(folder / f"i{i}--s{j}.{part}.npy", getattr(w.ideas[i].legs[j], part))


def where(leg: str) -> tuple[int, int]:
    i, j = leg.split("/")
    return int(i[1:]), int(j[1:])


def add(book: Any, folder: Path, w: Any, i: int, check: bool) -> None:
    names = [f"i{i}/s{j}" for j in range(len(w.ideas[i].legs))]
    for leg in names:
        put(folder, w, leg, "x")
    book.add(as_idea(w, i))
    for leg in names if check else ():
        put(folder, w, leg, "y")
        book.check(leg)


def step_through(w: Any, lead: str, folder: Path, most: int = 10**9) -> Any:
    """Take a world through the commands, files and all, at most `most` tests. An outcome is put in
    the data folder only when the check or the test needs it. Returns the record."""
    book = nt.Book(folder / "record.jsonl", folder)
    check = nt.RULES[lead].check
    for i, d in enumerate(w.ideas):
        if d.parent < 0:
            add(book, folder, w, i, check)
    book.round(lead, w.budget)
    begun: set[int] = set()
    while len(book.of("result")) < most:
        if book.state()[1] == nt.ROUND:
            book.round()
        if (named := book.next()) is None:
            break
        put(folder, w, named["leg"], "y")
        t = book.result(named["leg"])["ev"][nt.FIRST.name]["t"]
        i = where(named["leg"])[0]
        for k, d in enumerate(w.ideas) if i not in begun else ():
            if d.parent == i and t >= d.open_t:
                add(book, folder, w, k, check)
        begun.add(i)
    return nt.Book(book.path, folder)


def named(door: Any, res: Any) -> tuple[list[str], dict[str, float]]:
    return [door.ids[i] for i in res.finds], {door.ids[i]: s for i, s in res.score.items()}


def whole(w: Any, lead: str) -> tuple[list[str], tuple[list[str], dict[str, float]]]:
    """The rule on the whole world at once, as the scorer and the check's own study run it."""
    rule = nt.RULES[lead]
    keep, ideas = [], []
    for d in w.ideas:
        legs = [replace(g, x=ms.unit(g.x)) for g in d.legs]
        keep.append([j for j, g in enumerate(legs) if not rule.check or mc.look(g.x, g.y).use])
        ideas.append(replace(d, legs=[legs[j] for j in keep[-1]]))
    new = lead == "machine2"
    lab = mr.Lab(
        (m2.tabulate2 if new else mr.tabulate)(ms.World(ideas, w.budget), mr.own_bar_table()),
        "project",
    )
    res = (m2.machine2 if new else rule.run)(lab)
    order = [f"i{i}/s{keep[i][j]}" for i, j in lab.seen]
    return order, ([f"i{i}" for i in res.finds], {f"i{i}": s for i, s in res.score.items()})


def same(a: Any, b: Any) -> bool:
    """The same finds in the same order, and the same score for every idea. A score is a log chance
    of being false, so a chance near 1 in 10^12 shows the computer's rounding in the fifth digit."""
    return bool(a[0] == b[0] and a[1] == pytest.approx(b[1], rel=1e-6, abs=1e-4))


def rehearse(kind: str, n: int, seed: int, leads: list[str], **knobs: Any) -> dict[str, Any]:
    """How many worlds come out the same, step by step and at once: the order of the tests, the
    finds with every score, and the same from the tests alone, without the rule choosing."""
    out: dict[str, Counter[str]] = {k: Counter() for k in leads}
    old = dict(nt.RULES)
    nt.RULES.update({k: LEADS[k] for k in leads})
    try:
        for i in range(n):
            w, _ = make(kind, seed, i, **knobs)
            for lead in leads:
                with tempfile.TemporaryDirectory() as tmp:
                    book = step_through(w, lead, Path(tmp))
                order, want = whole(w, lead)
                door, last = nt.Door(book.lines, lead), nt.Door(book.lines, lead, judging=True)
                out[lead].update(
                    worlds=1,
                    tests=len(order),
                    finds=len(want[0]),
                    same_order=int([g["leg"] for g in book.of("result")] == order),
                    same_finds=int(same(named(door, door.rule.run(door)), want)),
                    all_named=int(all(g["named"] for g in book.of("result"))),
                )
                if lead in JUDGED:
                    got = named(last, last.rule.judge(last))
                    out[lead]["same_from_tests_alone"] += int(same(got, want))
    finally:
        nt.RULES.clear()
        nt.RULES.update(old)
    return {k: dict(v) for k, v in out.items()}


# ------------------------------------------------------------------ what the verdicts are worth


class Played(nt.Door):  # type: ignore[misc]
    """A door that runs each named test at once, from a world worked out beforehand."""

    def __init__(self, lines: list[Line], name: str, w: Any, t: Any) -> None:
        self.w, self.t = w, t
        super().__init__(lines, name)

    def _need(self, i: int, j: int) -> None:
        leg = self.leg(i, j)
        at = where(leg)
        run = [g["leg"] for g in self.lines if g["kind"] == "result"]
        corr = [(k, self.t.corr.get((*min(at, where(k)), *max(at, where(k))), 0.0)) for k in run]
        e = self.t.ev[at[0]][at[1]]
        ev = {k: v for k, v in vars(e).items() if k != "vec"}
        self._plan.append((len(self.lines), leg))
        self.lines.append({"kind": "next", "leg": leg, "by": self.name, "code": self.rule.code()})
        self.lines.append(
            {
                "kind": "result",
                "leg": leg,
                "ev": {nt.FIRST.name: ev},
                "corr": {nt.FIRST.name: [c for c in corr if c[1]]},
            }
        )
        if all(where(k)[0] != at[0] for k in run):
            for k, p in enumerate(self.t.parent):
                if p == at[0] and e.t >= self.t.open_t[k]:
                    self.lines.append(idea_line(self.w, self.t, k))


def idea_line(w: Any, t: Any, i: int) -> Line:
    g = as_idea(w, i)
    for s, p in zip(g["legs"], t.plans[i], strict=True):
        s["plan"] = {nt.FIRST.name: vars(p)}
    return {"kind": "idea", **g}


def by_the_list(lab: Any) -> Any:
    """Today's verdict if the first and second data set of the list must be the ones run."""
    keep = {k: e for k, e in lab.seen.items() if k[1] == 0}
    keep |= {k: e for k, e in lab.seen.items() if k[1] == 1 and (k[0], 0) in keep}
    lab.seen = keep
    return nt.judge_today(lab)


def finds(lines: list[Line], name: str, real: Any, judge: Any = None) -> dict[int, bool]:
    """A rule's finds on the tests in the record, one a mechanism: is it real?"""
    door = nt.Door(lines, name, judging=True)
    res = (judge or door.rule.judge)(door)
    got: dict[int, bool] = {}
    for i in sorted(res.finds, key=lambda i: -res.score[i]):
        got.setdefault(door.family(i), bool(real[int(door.ids[i][1:])]))
    return got


def measure(kind: str, n: int, seed: int) -> dict[str, Any]:
    """For each leading rule: what every rule finds on the tests the leader picked, what "any yes is
    a find" would give, and all finds the leader named after some round. Also: does the check tell
    anything about the test that follows?"""
    rows: dict[str, list[tuple[int, int]]] = {}
    legs: list[tuple[float, float, bool]] = []
    for no in range(n):
        w, truth = make(kind, seed, no)
        t = mr.tabulate(w, mr.own_bar_table())
        look = [[mc.look(g.x, g.y) for g in d.legs] for d in w.ideas]
        for i, r in enumerate(look):
            if not truth.real[i]:
                legs += [(e.z, k.lean, k.use) for e, k in zip(t.ev[i], r, strict=True)]
        start: list[Line] = [
            {"kind": "check", "leg": f"i{i}/s{j}", "use": k.use}
            for i, r in enumerate(look)
            for j, k in enumerate(r)
        ]
        start += [idea_line(w, t, i) for i, p in enumerate(t.parent) if p < 0]
        half = w.budget // 2 // nt.ROUND * nt.ROUND
        plans = {
            "today leads": [("today", w.budget)],
            "machine leads": [("machine", w.budget)],
            "today, half way machine": [("today", half), ("machine", w.budget)],
        }
        for label, plan in plans.items():
            lines = list(start)
            for lead, tests in plan:
                lines.append({"kind": "round", "tests": tests})
                door = Played(lines, lead, w, t)
                door.rule.run(door)
            got = {k: finds(lines, k, truth.real) for k in ("today", "machine")}
            other = "today" if lead == "machine" else "machine"
            got["any yes"] = {**got[other], **got[lead]}
            got["today, by the list"] = finds(lines, "today", truth.real, by_the_list)
            if len(plan) == 1:
                ends = [m for m, g in enumerate(lines, 1) if g["kind"] == "result"]
                got["leader, after any round"] = {}
                for m in [*ends[nt.ROUND - 1 :: nt.ROUND], len(lines)]:
                    now = finds(lines[:m], lead, truth.real)
                    got["leader, after any round"] |= now
            for k, v in got.items():
                rows.setdefault(f"{label} | {k}", []).append((len(v), sum(v.values())))
    z, lean, use = (np.array(v) for v in zip(*legs, strict=True))
    check = {
        "data_sets_without_effect": len(z),
        "correlation_z_lean": float(np.corrcoef(z, lean)[0, 1]),
        "correlation_abs_z_lean": float(np.corrcoef(abs(z), lean)[0, 1]),
        **{
            name: {"n": int(m.sum()), "mean_z": float(z[m].mean()), "sd_z": float(z[m].std())}
            for name, m in (("kept", use), ("flagged", ~use))
        },
    }
    out = {k: summary(np.array(v, dtype=float)) for k, v in rows.items()}
    return {"kind": kind, "seed": seed, "worlds": n, "rows": rows, "summary": out, "check": check}


def summary(a: Any) -> dict[str, list[float]]:
    """Real finds a world and false share of all finds, each with a 90% range over worlds."""
    s = a[np.random.default_rng(1).integers(0, len(a), (1000, len(a)))].sum(axis=1)
    real, false = s[:, 1] / len(a), 1 - s[:, 1] / np.maximum(s[:, 0], 1)
    first = (a[:, 1].mean(), 1 - a[:, 1].sum() / max(a[:, 0].sum(), 1))
    return {
        k: [round(float(q), 3) for q in (f, *np.quantile(v, [0.05, 0.95]))]
        for k, f, v in zip(("real", "false_share"), first, (real, false), strict=True)
    }


# ------------------------------------------------------------------ the tests

SMALL = {"roots": 25, "budget": 20}


@pytest.fixture
def rules(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """The registry, put back after the test."""
    known = dict(nt.RULES)
    monkeypatch.setattr(nt, "RULES", known)
    return known


@pytest.fixture
def begun(tmp_path: Path) -> tuple[Any, Any]:
    """A record with eight tests done, led by today's rule: one round and two tests."""
    w, _ = make("ordinary", 21, 0, **SMALL)
    return step_through(w, "today", tmp_path, 8), w


def run_named(book: Any, w: Any, n: int) -> None:
    for _ in range(n):
        leg = book.next()["leg"]
        put(book.data, w, leg, "y")
        book.result(leg)


@pytest.mark.parametrize("kind", ["ordinary", "crowded", "both, one month late"])
def test_step_by_step_is_the_same_as_the_whole_world_at_once(kind: str) -> None:
    got = rehearse(kind, 2, 31, list(LEADS), **SMALL)
    for lead, n in got.items():
        same = {k: v for k, v in n.items() if k.startswith("same") or k == "all_named"}
        assert set(same.values()) == {n["worlds"]}, (lead, n)


def test_outcomes_are_read_only_for_the_test_being_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Today's rule needs no outcome before a test. `step_through` puts a file down only when its
    test is run; every file opened is noted here as well."""
    opened: list[str] = []
    load = np.load

    def noted(path: Path, **k: Any) -> Any:
        opened.append(path.name)
        return load(path, **k)

    monkeypatch.setattr(np, "load", noted)
    w, _ = make("ordinary", 21, 0, **SMALL)
    book = step_through(w, "today", tmp_path, 7)
    run = {g["leg"].replace("/", "--") for g in book.of("result")}
    assert {k[: -len(".y.npy")] for k in opened if k.endswith(".y.npy")} == run


def test_the_choice_does_not_depend_on_outcomes_not_yet_run(tmp_path: Path) -> None:
    """`next` works from the record, without a data folder. The record holds nothing of an outcome
    that has not been run but the check's yes or no, its one number, and a fingerprint."""
    w, _ = make("ordinary", 22, 0, **SMALL)
    book = step_through(w, "machine", tmp_path, 7)
    named = nt.Book(book.path).next()
    run = {g["leg"] for g in book.of("result")}
    shown = {k for g in book.of("check") for k in g}
    assert shown == {"kind", "leg", "use", "lean", "y", "time"}
    assert not any(leg in json.dumps(g) for g in book.of("result") for leg in set(book.legs) - run)
    assert named["leg"] == whole(w, "machine")[0][7]


def test_the_door_shows_nothing_before_it_is_paid_for(begun: tuple[Any, Any]) -> None:
    door = nt.Door(begun[0].lines, "today")
    with pytest.raises(nt.Need):
        door.rule.run(door)
    last = max(i for i in door.queue if door.parent(i) < 0)  # visible from the start
    with pytest.raises(PermissionError):
        door.corr(last, 0, *next(iter(door.seen)))
    with pytest.raises(nt.Refused, match="does not replay"):  # the record has another test here
        nt.Door(begun[0].lines, "today").test(last, 0)


@pytest.mark.parametrize(
    ("change", "says"),
    [
        ({"family": None}, "wrong `family`"),
        ({"hold": 3}, "`hold` is 1 or 12"),
        ({"legs": []}, "cannot be empty"),
        ({"parent": "nobody"}, "parent must be in the record"),
        ({"sign": 1}, "unknown sign"),
        ({"idea": "../x"}, "small letters"),
        ({"leg": {"study_read": None}}, "wrong `study_read`"),
        ({"leg": {"market": ""}}, "`market` cannot be empty"),
        ({"leg": {"start": "1926"}}, "1926-07"),
        ({"leg": {"months": 12}}, "months of input, 12 stated"),
    ],
)
def test_an_incomplete_idea_is_refused(tmp_path: Path, change: Line, says: str) -> None:
    np.save(tmp_path / "a--s0.x.npy", np.random.default_rng(1).standard_normal(100))
    leg = {"set": "s0", "market": "m", "start": "1926-07", "months": 100}
    leg |= {"study_read": False, "test_read": False}
    g: Line = {
        "idea": "a",
        "family": "f",
        "parent": None,
        "hold": 1,
        "past_prices": False,
        "legs": [leg],
    }
    book = nt.Book(tmp_path / "r.jsonl", tmp_path)
    leg.pop("test_read")
    with pytest.raises(nt.Refused, match="missing `test_read`"):
        book.add(g)
    leg["test_read"] = False
    bad = json.loads(json.dumps(g))
    bad["legs"][0] |= change.get("leg", {})
    bad |= {k: v for k, v in change.items() if k != "leg"}
    with pytest.raises(nt.Refused, match=says):
        book.add(bad)
    assert not book.path.exists()
    book.add(g)
    with pytest.raises(nt.Refused, match="a new name"):
        book.add(g)


def test_a_follow_up_needs_a_result_of_its_parent(tmp_path: Path) -> None:
    w, _ = make("ordinary", 21, 0, **SMALL)
    kid = next(i for i, d in enumerate(w.ideas) if d.parent >= 0)
    book = nt.Book(tmp_path / "r.jsonl", tmp_path)
    add(book, tmp_path, w, w.ideas[kid].parent, False)
    with pytest.raises(nt.Refused, match="no result of the parent"):
        add(book, tmp_path, w, kid, False)


def test_a_test_that_was_not_named_is_kept_marked_and_paid_for(begun: tuple[Any, Any]) -> None:
    book, w = begun
    leg = book.next()["leg"]
    assert book.next()["leg"] == leg  # it stays named
    run = {g["leg"] for g in book.of("result")}
    other = next(k for k in reversed(book.legs) if k != leg and k not in run)
    put(book.data, w, other, "y")
    g = book.result(other)
    assert not g["named"] and g["instead_of"] == leg
    assert book.next()["leg"] == leg  # today's rule goes on where it was
    door = nt.Door(book.lines, "today", judging=True)
    assert door.left == w.budget - 9
    with pytest.raises(nt.Refused, match="run once"):
        book.result(other)
    run_named(book, w, 3)
    assert f"| {other.split('/')[0]} | 1 (1 not the one named) |" in nt.table(
        book.report(), book.lines
    )


def test_who_picks_changes_between_rounds_only(begun: tuple[Any, Any]) -> None:
    book, w = begun
    with pytest.raises(nt.Refused, match="cannot change now"):
        book.round("machine")
    with pytest.raises(nt.Refused, match="verdicts are written when it is over"):
        book.report()
    run_named(book, w, 4)
    with pytest.raises(nt.Refused, match="is over"):
        book.next()
    first = book.report()
    assert book.report() == first and len(book.of("verdict")) == 1
    book.round("machine")
    with pytest.raises(nt.Refused, match="needs the check first"):
        book.next()
    for leg in book.unchecked():
        put(book.data, w, leg, "y")
        book.check(leg)
    run_named(book, w, 6)  # machine builds on the tests it did not pick
    assert [g["by"] for g in book.of("next")] == ["today"] * 12 + ["machine"] * 6
    assert book.report()["lead"] == "machine"


def test_machine_leads_unless_told_otherwise(tmp_path: Path) -> None:
    assert nt.LEAD == "machine" and nt.RULES[nt.LEAD].check
    assert nt.RULES[nt.LEAD].stat.name == "machine-1"
    w, _ = make("ordinary", 21, 0, **SMALL)
    book = nt.Book(tmp_path / "r.jsonl", tmp_path)
    add(book, tmp_path, w, 0, True)
    assert book.round(tests=5)["lead"] == "machine"


@pytest.mark.parametrize("others, lead", [("yes", "no"), ("no", "yes")])
def test_only_machine_makes_a_candidate_whoever_picked(
    begun: tuple[Any, Any], rules: dict[str, Any], others: str, lead: str
) -> None:
    """`today` picked these tests. Its yes, and that of machine2, never turn a no into a find."""
    book, w = begun
    none = replace(TODAY, judge=lambda lab: mr.Result([], {i: 0.0 for i, _ in lab.seen}))
    every = replace(
        TODAY, judge=lambda lab: mr.Result([i for i, _ in lab.seen], {i: 9.0 for i, _ in lab.seen})
    )
    run_named(book, w, 4)
    said = {"yes": every, "no": none}
    rules.update(today=said[others], machine2=said[others], machine=said[lead])
    g = book.report()
    text = nt.table(g, book.lines)
    assert (g["finds"] != []) == (lead == "yes") == ("| **candidate" in text)
    assert "| yes" in text or lead == "yes"
    assert "| Idea | Tests | **machine (counts)** | today | machine2 |" in text


def test_a_rule_that_is_not_ready_says_so(begun: tuple[Any, Any], rules: dict[str, Any]) -> None:
    book, w = begun
    run_named(book, w, 4)
    rules["machine2"] = None
    assert set(book.report()["cells"]["machine2"].values()) == {"not ready"}


def test_a_rule_can_join_later(begun: tuple[Any, Any], rules: dict[str, Any]) -> None:
    """A rule with a statistic of its own. One line adds it; the next round works out its numbers,
    and reads no outcome that has not been read."""
    book, w = begun
    rules["late"] = None

    def half(tab: Any, idea: Any, j: int) -> Any:
        e = mr.read_leg(tab, idea, j)
        return replace(e, z=e.z / 2)

    rules["late"] = replace(LEADS["machine unchecked"], stat=nt.Stat("half", read=half))
    run_named(book, w, 4)
    assert set(book.report()["cells"]["late"].values()) == {"not ready"}
    book.round("late")
    old, new = (nt.Door(book.lines, k, judging=True) for k in ("today", "late"))
    assert [e.z / 2 for e in old.seen.values()] == [e.z for e in new.seen.values()]
    run_named(book, w, 6)  # outcomes of other tests are not even in the folder
    assert "not ready" not in book.report()["cells"]["late"].values()


def test_ideas_made_from_past_prices(tmp_path: Path) -> None:
    """The person says so when the idea is added. machine2 plans no test on them and judges none.
    `machine` does: its check has looked at how the input goes with past outcomes."""
    w, _ = make("ordinary", 21, 0, **SMALL)
    book = nt.Book(tmp_path / "r.jsonl", tmp_path)
    for i in range(6):
        for j in range(len(w.ideas[i].legs)):
            put(tmp_path, w, f"i{i}/s{j}", "x")
        book.add({**as_idea(w, i), "past_prices": i in (0, 2)})
    book.round("machine2", 200)
    seen = nt.Door(book.lines, "machine2")
    assert [bool(s) for s in seen.sets] == [False, True, False, True, True, True]
    assert all(nt.Door(book.lines, "today").sets)
    for _ in range(nt.ROUND):
        if named := book.next():
            assert named["leg"].split("/")[0] not in ("i0", "i2")
            put(tmp_path, w, named["leg"], "y")
            book.result(named["leg"])
    for leg in ("i0/s0", "i2/s0"):
        put(tmp_path, w, leg, "y")
        book.check(leg)
    ok = {g["leg"]: g["use"] for g in book.of("check")}
    door = nt.Door(book.lines, "machine")
    assert [bool(door.sets[i]) for i in (0, 2)] == [ok["i0/s0"], ok["i2/s0"]]
    assert ok["i0/s0"] and door.leg(0, 0) == "i0/s0"
    book.report()
    book.round("today", 200)
    leg = next(k for k in book.legs if k.startswith("i0/"))
    put(tmp_path, w, leg, "y")
    book.result(leg)
    assert nt.verdicts(book.lines, "machine2", ["i0"]) == {
        "i0": "cannot tell: made from past prices"
    }


def test_the_fingerprint_covers_the_claim_step(monkeypatch: pytest.MonkeyPatch) -> None:
    read = Path.read_bytes
    before = {k: r.code() for k, r in nt.RULES.items()}
    for name in ("nexttest1.py", "machinerules1.py", "machinesim1.py", "machinerules2.py"):
        monkeypatch.setattr(
            Path, "read_bytes", lambda p, name=name: read(p) + b"#" * (p.name == name)
        )
        assert all(r.code() != before[k] for k, r in nt.RULES.items()), name


def test_changed_rules_stop_a_running_round(begun: tuple[Any, Any], rules: dict[str, Any]) -> None:
    rules["today"] = replace(TODAY, stat=nt.Stat("machine-1", read=lambda *a: None))
    with pytest.raises(nt.Refused, match="has changed since this round started"):
        begun[0].next()


def test_a_data_set_is_checked_once_and_stays_the_same(tmp_path: Path) -> None:
    w, _ = make("both, one month late", 5, 0, **SMALL)
    book = nt.Book(tmp_path / "r.jsonl", tmp_path)
    for i in range(12):
        add(book, tmp_path, w, i, True)
    flagged = {g["leg"] for g in book.of("check") if not g["use"]}
    door = nt.Door(book.lines, "machine")
    seen = {door.leg(i, j) for i in door.queue for j in range(len(door.plans(i)))}
    assert flagged and seen == set(book.legs) - flagged
    leg = next(iter(seen))
    with pytest.raises(nt.Refused, match="checked once"):
        book.check(leg)
    book.round("machine", 1)
    run_named(book, w, 1)
    alone = {k.split("/")[0] for k in flagged} - {k.split("/")[0] for k in seen}
    assert alone and set(book.report()["left_out"]) == alone
    book.round("today", 5)
    leg = next(iter(seen - {g["leg"] for g in book.of("result")}))
    put(tmp_path, w, leg, "x")
    name = leg.replace("/", "--")
    np.save(tmp_path / f"{name}.y.npy", np.load(tmp_path / f"{name}.y.npy") * 2)
    with pytest.raises(nt.Refused, match="not the ones read before"):
        book.result(leg)
    np.save(tmp_path / f"{name}.x.npy", -np.load(tmp_path / f"{name}.x.npy"))
    with pytest.raises(nt.Refused, match="a new input is a new idea"):
        book.result(leg)


def test_a_changed_line_is_found(begun: tuple[Any, Any]) -> None:
    path = begun[0].path
    good = path.read_text()
    lines = good.splitlines(keepends=True)
    n = next(k for k, v in enumerate(lines) if '"kind": "result"' in v)
    t = json.loads(lines[n])["ev"]["machine-1"]["t"]
    edits = {
        "changed": [*lines[:n], lines[n].replace(str(t), "9.9"), *lines[n + 1 :]],
        "removed": lines[:n] + lines[n + 1 :],
        "swapped": [*lines[:n], lines[n + 1], lines[n], *lines[n + 2 :]],
        "last changed": [*lines[:-1], lines[-1].replace("result", "Result")],
        "cut short": [*lines[:-1], lines[-1][:20]],
    }
    for name, text in edits.items():
        path.write_text("".join(text))
        with pytest.raises(nt.LedgerTampered):
            nt.Book(path)
            pytest.fail(name)
    path.write_text("".join(lines[:-1]))  # a cut at the end needs the last fingerprint, or git
    with pytest.raises(SystemExit, match="cut off"):
        nt.main(["--record", str(path), "verify", begun[0].head])
    path.write_text(good)
    nt.main(["--record", str(path), "verify", begun[0].head])


def test_from_the_command_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    w, _ = make("ordinary", 8, 0, **SMALL)
    where_ = ["--record", str(tmp_path / "r.jsonl"), "--data", str(tmp_path)]
    for i in range(3):
        for j in range(len(w.ideas[i].legs)):
            for part in "xy":
                put(tmp_path, w, f"i{i}/s{j}", part)
        (tmp_path / "idea.json").write_text(json.dumps(as_idea(w, i)))
        nt.main([*where_, "add", str(tmp_path / "idea.json")])
    nt.main([*where_, "check"])
    nt.main([*where_, "round", "--tests", "2"])
    for _ in range(2):
        capsys.readouterr()
        nt.main([*where_, "next"])
        leg = capsys.readouterr().out.split()[2].rstrip(".")
        nt.main([*where_, "result", leg])
    nt.main([*where_, "report"])
    out = capsys.readouterr().out
    assert "**Only the verdict of machine counts.**" in out
    with pytest.raises(SystemExit, match="Refused"):
        nt.main([*where_, "result", "i0/s9"])


if __name__ == "__main__":
    what, kind, n, seed, *rest = sys.argv[1:]
    if what == "rehearse":
        print(kind, json.dumps(rehearse(kind, int(n), int(seed), rest or list(LEADS))))
    else:
        got = measure(kind, int(n), int(seed))
        Path(rest[0]).write_text(json.dumps(got) + "\n")
        print(json.dumps({k: v for k, v in got.items() if k != "rows"}, indent=1))
