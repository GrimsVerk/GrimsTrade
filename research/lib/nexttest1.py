"""Lane machine-1: the command that names the next test and writes the verdicts of several rules
side by side. One leads: `machine` with its check. It picks the tests
unless told otherwise, and only its verdict counts, whoever picked them. In plain words:
research/next-test.md. Rehearsals on made-up worlds: tests/test_nexttest1.py.

    uv run python research/lib/nexttest1.py [--record FILE] [--data DIR] COMMAND
      add IDEA.json                       an idea with all data sets it can be tested on
      check [IDEA/SET]                    does the input react to past outcomes? (default: all)
      round [--pick RULE] [--tests N]     start a round of six tests; N is the whole plan's size
      next                                name the next test, by the rule that picks
      result IDEA/SET                     read this test's outcomes and store the result
      report                              the verdicts, once a round is over
      verify [FINGERPRINT]                has an earlier line been changed?

What a rule may know before a result exists is what the record holds: the calendar, the labels and
three numbers of the input. `next` and `report` are not told where the data are. Outcomes are read
in one place (`Book.outcome`), for two callers: `check`, which passes on yes or no and one number
(without its sign) that leaves the tested link out, and `result`, for the test being run.
"""

from __future__ import annotations

import argparse
import fcntl
import hashlib
import inspect
import json
import re
import sys
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import machinecheck1 as mc
import machinerules1 as mr
import machinerules2 as m2
import machinesim1 as ms
import numpy as np

from grimstrade.ledger import LedgerTampered, check_append_only, iso

ROUND = 6  # tests judged together (one wave of `machine`)
LEAD = "machine"  # with its check it passed the second hidden test: only its yes counts
RECORD = Path(__file__).resolve().parents[1] / "next-test.jsonl"
Line = dict[str, Any]


class Refused(Exception):
    """What was asked is not allowed or not complete; the message says what to do."""


# ------------------------------------------------------------------ the rules


@dataclass
class Judged(mr.Result):
    note: dict[int, str] = field(default_factory=dict)  # why an idea is short of a verdict
    false: dict[int, float] = field(default_factory=dict)  # chance that a find is false


def judge_today(lab: mr.Lab) -> Judged:
    """`today_run` and `today_best` on tests already run, whoever picked them. An idea's first and
    second test are the ones run first and second, whatever their place in the list."""
    out = Judged([], tests=len(lab.seen))
    order: dict[int, list[int]] = {}
    for i, j in lab.seen:
        order.setdefault(i, []).append(j)
    for i, js in order.items():
        e = lab.seen[(i, js[0])]
        a, b = e.t / e.bar, -9.0
        if a < 1 and mr.kill_only(e) and len(lab.plans(i)) > 1:
            if len(js) == 1:
                out.note[i] = "no: a second test could still pass it"
            elif lab.fresh(i, js[1]):
                r = lab.seen[(i, js[1])]
                b = min(r.t / 2, r.z_real / mr.SHIFT_RANK)
        out.score[i] = max(a, b)
    out.finds = [i for i, s in out.score.items() if s >= 1]
    return out


def judge_machine(
    lab: mr.Lab,
    q: float = 0.10,
    lam: float = 0.25,
    one: float = ms.LINE,
    unused: float = mr.SHIFT_RANK,
) -> Judged:
    """The last step of `machine` on tests already run. Copied, because the frozen rule has no door
    to it; the rehearsal holds it to the same finds and scores. `one` and `unused` are the claim
    lines: a z in one test, or in all tests on unused data together."""
    fams: dict[int, mr.Family] = {}
    best: dict[int, float] = {}
    alone: dict[int, list[tuple[float, float]]] = {}
    out = Judged([], tests=len(lab.seen))
    for (i, j), e in lab.seen.items():
        fam = fams.setdefault(lab.family(i), mr.Family())
        if i not in fam.ids and len(fam.ids) >= mr.MOST:
            out.note[i] = f"not judged: {mr.MOST} relatives already are"
            continue
        fam.add(lab, i, j, e, lab.fresh(i, j))
        best[i] = max(best.get(i, -9.0), e.z)
        if lab.fresh(i, j):
            alone.setdefault(i, []).append((e.d, e.z))
    if not fams:
        return out
    p0 = mr.believe(fams).p0
    near = {i: best[i] / one for i in best}
    for i, v in alone.items():
        z = sum(d * z for d, z in v) / sum(d * d for d, _ in v) ** 0.5
        near[i] = max(near[i], z / unused)
    tot = 0.0
    for i in sorted((i for i in near if near[i] >= 1 and p0[i] <= lam), key=lambda i: p0[i]):
        tot += p0[i]
        if tot / (len(out.finds) + 1) > q:
            break
        out.finds.append(i)
        out.false[i] = p0[i]
    out.score = {i: -float(np.log(p0[i])) + 4 * min(0.0, near[i] - 1) for i in near}
    return out


@dataclass(frozen=True)
class Stat:
    """The numbers a rule works on: before a test (`plan`: from the input only), and after it."""

    name: str
    plan: Callable[..., Any] = mr.plan_leg
    read: Callable[..., Any] = m2.read1
    corr: Callable[..., float] = m2.leg_corr
    planned: Callable[..., Any] = mr.Plan
    evidence: Callable[..., Any] = mr.Evidence


FIRST = Stat("machine-1")

# The repaired rules: `machine` picks, on the repaired evidence; the claim lines are machine-2's.
HALF = 0.5  # with less of its planned evidence left, a test of machine2 decides nothing


def judge_machine2(lab: mr.Lab) -> Judged:
    """machine2's verdict. An idea that is no find, and whose inputs are mostly made of the past
    outcomes that machine2 takes out, gets "cannot tell" and not "no"."""
    out = judge_machine(lab, lam=m2.ALONE, one=m2.ONE, unused=m2.UNUSED)
    held: dict[int, list[float]] = {}
    for (i, j), e in lab.seen.items():
        v = held.setdefault(i, [0.0, 0.0])
        v[0] += e.d**2
        v[1] += lab.plans(i)[j].d ** 2
    for i, (got, planned) in held.items():
        if i not in out.finds and i not in out.note and got < HALF**2 * planned:
            out.note[i] = (f"cannot tell: {100 * (got / planned) ** 0.5:.0f}% of the evidence is "
                           "left without what past outcomes made of the input")  # fmt: skip
    return out


def run_machine2(lab: mr.Lab) -> Judged:
    mr.machine(lab, lam=m2.ALONE)
    return judge_machine2(lab)


@dataclass(frozen=True)
class Rule:
    run: Callable[[Any], mr.Result]  # picks tests one by one through lab.test
    judge: Callable[[Any], mr.Result]  # a verdict on the tests in lab.seen; runs none
    why: str  # how it picks, in one sentence
    check: bool = False  # sees only data sets that passed the check
    stat: Stat = FIRST
    own_past: bool = True  # False: leaves out ideas marked `past_prices`

    def code(self) -> str:
        """Fingerprint of the files the rule is made of."""
        parts = (m2.read1, self.run, self.judge, self.stat.read, mr.believe, ms.sharp_z, mc.look)
        files = {inspect.getsourcefile(getattr(f, "func", f)) or "" for f in parts} | {__file__}
        paths = sorted({Path(f).resolve() for f in files}, key=lambda f: f.name)
        text = b"".join(f.read_bytes() for f in paths)
        return hashlib.sha256(text).hexdigest()[:16]


# A rule is added with one line. None: not ready yet, its column says so.
RULES: dict[str, Rule | None] = {
    "today": Rule(mr.today_best, judge_today, "Today's rule takes ideas in the order they came, "
                  "and tries a first pass again on the second data set."),
    "machine": Rule(mr.machine, judge_machine, "Of all waiting tests this one is the likeliest to "
                    "end in a real find.", check=True),
    "machine2": Rule(run_machine2, judge_machine2, "Of all waiting tests this one is the likeliest "
                     "to end in a real find. What past outcomes made of the input does not count.",
                     stat=Stat("machine-2", read=m2.read2), own_past=False),
}  # fmt: skip


def ready(name: str) -> Rule:
    rule = RULES.get(name)
    if rule is None:
        known = ", ".join(k for k, r in RULES.items() if r)
        raise Refused(f"no rule {name!r} is ready; ready: {known}")
    return rule


# ------------------------------------------------------------------ what a rule sees


class Need(Exception):
    """The rule asks for a test that has not been run: that is the next test."""

    def __init__(self, i: int, j: int) -> None:
        self.at = (i, j)


def month(s: str) -> int:
    return int(s[:4]) * 12 + int(s[5:]) - 1


def meet(a: tuple[int, ...], b: tuple[int, ...]) -> bool:
    """Do two data sets share outcomes? Each is (market, first month, month after the last)."""
    return a[0] == b[0] and a[1] < b[2] and b[1] < a[2]


class Door(mr.Lab):
    """A `Lab` made from the record alone, so it cannot show more than the record holds.

    The rule runs from its start and gets the recorded results in the order it once asked for them;
    everything else in the record (new ideas, tests it did not pick) takes effect when it did.
    Where the record ends, `test` raises `Need`. With `judging`, all of the record is applied at
    once. A result the rule did not ask for is known when it asks, and costs it nothing then."""

    def __init__(self, lines: list[Line], name: str, judging: bool = False) -> None:
        super().__init__(mr.Table(0, [], [], [], [], [], {}, []), "project")
        self.name, self.rule, self.lines = name, ready(name), lines
        self.ids: list[str] = []  # the ideas' names, by number
        self.sets: list[list[str]] = []  # the data sets this rule may see, by idea
        self.runs = 0
        self.asked: set[tuple[int, int]] = set()
        self._new = np.zeros(0, dtype=bool)
        self._rows: list[tuple[int, int, int, int]] = []  # what `_span` is made of
        self._reads: list[tuple[int, int, int]] = []  # outcomes read so far, by any test
        self._where: dict[str, tuple[int, int]] = {}
        self._spans: dict[str, tuple[int, int, int]] = {}
        self._markets: dict[str, int] = {}
        self._families: dict[str, int] = {}
        self._ok = {g["leg"]: g["use"] for g in lines if g["kind"] == "check"}
        self._filled = [g for g in lines if g.get("stat") == self.rule.stat.name]
        self._plan = [] if judging else self._own()
        self._pos = self._k = 0
        self._advance()

    def _own(self) -> list[tuple[int, str]]:
        """Where this rule, with today's code, named a test that was then run."""
        out, code, named = [], self.rule.code(), (0, "")
        for n, g in enumerate(self.lines):
            if g["kind"] == "next" and (g["by"], g["code"]) == (self.name, code):
                named = (n, g["leg"])
            elif g["kind"] in ("next", "result"):
                if g["leg"] == named[1]:
                    out.append(named)
                named = (0, "")
        return out

    def _advance(self) -> None:
        end = self._plan[self._k][0] if self._k < len(self._plan) else len(self.lines)
        while self._pos < end:
            g = self.lines[self._pos]
            self._pos += 1
            if g["kind"] == "round":
                self.left = g["tests"] - self.runs
            elif g["kind"] == "idea":
                self._idea(g)
            elif g["kind"] == "result":
                self._result(g)

    def _numbers(self, g: Line, what: str, leg: str) -> Any:
        """This rule's own numbers, from the line itself or from a later one that filled them in."""
        for v in (g[what].get(self.rule.stat.name), *(f[what].get(leg) for f in self._filled)):
            if v is not None:
                return v
        raise Refused(f"{leg} has no numbers for {self.name} yet: they are filled in by `round`")

    def _idea(self, g: Line) -> None:
        i, t = len(self.ids), self._t
        self.ids.append(g["idea"])
        self.sets.append([])
        t.family.append(self._families.setdefault(g["family"], i))
        t.parent.append(self.ids.index(g["parent"]) if g["parent"] else -1)
        t.plans.append([])
        for s in g["legs"]:
            leg = f"{g['idea']}/{s['set']}"
            a = month(s["start"])
            m = self._markets.setdefault(s["market"], len(self._markets))
            self._spans[leg] = span = (m, a, a + s["months"])
            if self.rule.check and not self._ok.get(leg, False):
                continue
            if g["past_prices"] and not self.rule.own_past:
                continue
            self._where[leg] = at = (i, len(self.sets[i]))
            self._at[at] = len(self._rows)
            self._rows.append((*span, t.family[i]))
            used = s["study_read"] or s["test_read"] or any(meet(span, r) for r in self._reads)
            self._new = np.append(self._new, not used)
            self.sets[i].append(s["set"])
            t.plans[i].append(self.rule.stat.planned(**self._numbers(s, "plan", leg)))
        self._span = np.array(self._rows)
        self.queue.append(i)
        self._known.add(i)

    def _result(self, g: Line) -> None:
        self.runs += 1
        self.left -= 1
        span = self._spans[g["leg"]]
        self._reads.append(span)
        at = self._where.get(g["leg"])
        if at is not None:
            self.seen[at] = e = self.rule.stat.evidence(**self._numbers(g, "ev", g["leg"]))
            self.first.setdefault(at[0], getattr(e, "t", 0.0))
            for other, c in self._numbers(g, "corr", g["leg"]):
                if other in self._where:
                    x, y = sorted((at, self._where[other]))
                    self._t.corr[(*x, *y)] = c
        hit = np.array([meet(span, r) for r in self._rows], dtype=bool)
        hit[[self._at[k] for k in self.seen]] = False  # what was read keeps its label
        self._new &= ~hit

    def unread(self) -> int:
        return super().unread() if self._rows else 0

    def leg(self, i: int, j: int) -> str:
        return f"{self.ids[i]}/{self.sets[i][j]}"

    def test(self, i: int, j: int) -> tuple[Any, list[int]]:
        if self.left <= 0 or i not in self._known or (i, j) in self.asked:
            raise PermissionError("no tests left, no such idea, or run before")
        self.asked.add((i, j))
        if (i, j) in self.seen:  # run already, for another rule or off the plan
            return self.seen[(i, j)], []
        if self._k == len(self._plan):
            self._need(i, j)
        if self._plan[self._k][1] != self.leg(i, j):
            raise Refused(f"the record does not replay: {self.name} asks for {self.leg(i, j)}, but "
                          f"the record has {self._plan[self._k][1]}")  # fmt: skip
        known = len(self.queue)
        self._k += 1
        self._advance()
        return self.seen[(i, j)], self.queue[known:]

    def _need(self, i: int, j: int) -> None:
        raise Need(i, j)


# ------------------------------------------------------------------ the record


def seal(before: str, body: Line) -> str:
    return hashlib.sha256((before + json.dumps(body, sort_keys=True)).encode()).hexdigest()[:16]


NAME = re.compile(r"[a-z0-9][a-z0-9.-]*")
IDEA = {"idea": str, "family": str, "parent": (str, type(None)), "hold": int, "past_prices": bool,
        "legs": list}  # fmt: skip
LEG = {
    "set": str,
    "market": str,
    "start": str,
    "months": int,
    "study_read": bool,
    "test_read": bool,
}
MEANS = {
    "family": "the mechanism; relatives and follow-ups share it",
    "parent": "null, or the idea whose result inspired this one",
    "hold": "1, or 12 if yearly outcomes overlap",
    "past_prices": "is the input built from past prices of the market it is to predict, or from "
    "their volatility? momentum, reversal, trend, valuation ratios, fear: true",
    "legs": "every data set the idea can be tested on, the one to test first at the top",
    "market": "whose outcomes these are, spelled the same way every time",
    "start": "first month, as 1926-07",
    "study_read": "has a study behind the idea used these outcomes? true or false",
    "test_read": "has any earlier test of ours read them, for any idea? true or false",
}


def complete(g: Any, want: dict[str, Any], where: str) -> None:
    if not isinstance(g, dict):
        raise Refused(f"{where}: must be a set of named fields")
    for k, kind in want.items():
        if k not in g or not isinstance(g[k], kind) or (kind is int and isinstance(g[k], bool)):
            raise Refused(f"{where}: {'wrong' if k in g else 'missing'} `{k}`"
                          + (f" ({MEANS[k]})" if k in MEANS else ""))  # fmt: skip
    if extra := set(g) - set(want):
        raise Refused(f"{where}: unknown {', '.join(sorted(extra))}")


class Book:
    """The record on disk and the commands that add to it. Nothing here changes a line."""

    def __init__(self, path: Path = RECORD, data: Path | None = None) -> None:
        self.path, self.data = path, data
        self.lines: list[Line] = []
        self.legs: dict[str, Line] = {}  # every data set in the record, by IDEA/SET
        self.seals = [""]  # one fingerprint a line; each covers all lines before it
        for n, text in enumerate(path.read_text().splitlines() if path.exists() else [], 1):
            try:
                g = json.loads(text)
                mark = g.pop("seal")
            except (ValueError, KeyError, AttributeError):
                raise LedgerTampered(f"line {n} of the record is damaged") from None
            if mark != seal(self.head, g):
                raise LedgerTampered(f"line {n} of the record, or one before it, was changed")
            self.seals.append(mark)
            self._keep(g)

    @property
    def head(self) -> str:
        return self.seals[-1]

    def _keep(self, g: Line) -> None:
        self.lines.append(g)
        for s in g["legs"] if g["kind"] == "idea" else ():
            self.legs[f"{g['idea']}/{s['set']}"] = {**g, **s}

    def write(self, **body: Any) -> Line:
        body = json.loads(json.dumps({**body, "time": iso(datetime.now(UTC))}))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a+") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0)
            last = f.read().splitlines()
            if (json.loads(last[-1])["seal"] if last else "") != self.head:
                raise Refused("somebody else has just added a line: run the command again")
            self.seals.append(seal(self.head, body))
            f.write(json.dumps({**body, "seal": self.head}, sort_keys=True) + "\n")
        self._keep(body)
        return body

    def of(self, kind: str) -> list[Line]:
        return [g for g in self.lines if g["kind"] == kind]

    # ---- the data: inputs, and outcomes in one place only

    def _series(self, leg: str, part: str) -> tuple[np.ndarray, str]:
        if self.data is None:
            raise Refused("say where the data are: --data DIR")
        path = self.data / f"{leg.replace('/', '--')}.{part}.npy"
        if not path.exists():
            raise Refused(f"{leg}: no file {path.name} in the data folder")
        a = np.load(path, allow_pickle=False)
        if a.ndim != 1 or not np.isfinite(a).all() or not a.std():
            raise Refused(f"{leg}: {part} must be one finite number a month, not all alike")
        a = a.astype(float)
        return a, hashlib.sha256(a.tobytes()).hexdigest()[:16]

    def input(self, leg: str) -> tuple[np.ndarray, str]:
        a, mark = self._series(leg, "x")
        old = self.legs.get(leg)
        if old and old["x"] != mark:
            raise Refused(
                f"{leg}: the input is not the one that was added; a new input is a new idea"
            )
        return ms.unit(a), mark

    def outcome(self, leg: str) -> tuple[np.ndarray, str]:
        """The outcomes of a data set. Called by `check` and, for a test being run or already run,
        by `_read`; by nothing else."""
        a, mark = self._series(leg, "y")
        if len(a) != self.legs[leg]["months"]:
            raise Refused(f"{leg}: {len(a)} outcomes for {self.legs[leg]['months']} months")
        if any(g["leg"] == leg and g["y"] != mark for g in self.of("check") + self.of("result")):
            raise Refused(f"{leg}: the outcomes are not the ones read before")
        return a, mark

    def _leg(self, leg: str) -> Line:
        if leg not in self.legs:
            raise Refused(f"no data set {leg!r} in the record; write IDEA/SET")
        return self.legs[leg]

    def _read(self, leg: str, run: list[str], stat: Stat) -> tuple[Line, list[tuple[str, float]]]:
        """A test's numbers, and how its noise moves with the relatives already run."""

        def one(name: str) -> tuple[Any, Any]:
            g = self.legs[name]
            s = ms.Leg(self.input(name)[0], self.outcome(name)[0], hash(g["market"]),
                       month(g["start"]), True)  # fmt: skip
            return s, stat.read(mr.own_bar_table(), ms.Idea(-1, 0, 0.0, g["hold"], [s]), 0)

        a, e = one(leg)
        corr = []
        for other in run:
            if self.legs[other]["family"] == self.legs[leg]["family"]:
                b, f = one(other)
                if c := stat.corr(b, a, f.vec, e.vec):
                    corr.append((other, c))
        return {k: v for k, v in asdict(e).items() if k != "vec"}, corr

    # ---- the commands

    def add(self, g: Any) -> Line:
        complete(g, IDEA, "idea")
        name = g["idea"]
        if not NAME.fullmatch(name) or name in [k["idea"] for k in self.of("idea")]:
            raise Refused(f"{name!r}: a new name in small letters, digits, dots and dashes")
        if g["hold"] not in (1, 12) or not g["family"].strip() or not g["legs"]:
            raise Refused(f"{name}: `hold` is 1 or 12; `family` and `legs` cannot be empty")
        if g["parent"] is not None:
            old = next((k for k in self.of("idea") if k["idea"] == g["parent"]), None)
            if old is None or old["family"] != g["family"]:
                raise Refused(f"{name}: the parent must be in the record, in the same family")
            if not any(r["leg"].split("/")[0] == g["parent"] for r in self.of("result")):
                raise Refused(
                    f"{name}: no result of the parent yet, so it cannot have inspired this"
                )
        known = {(s["x"], s["market"], s["start"]) for s in self.legs.values()}
        legs: list[Line] = []
        for n, s in enumerate(g["legs"], 1):
            complete(s, LEG, f"{name}, data set {n}")
            leg = f"{name}/{s['set']}"
            if not NAME.fullmatch(s["set"]) or s["set"] in [k["set"] for k in legs]:
                raise Refused(f"{leg}: a new name in small letters, digits, dots and dashes")
            if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", s["start"]) or not s["market"].strip():
                raise Refused(f"{leg}: `start` is {MEANS['start']}; `market` cannot be empty")
            x, mark = self.input(leg)
            if s["months"] != len(x) or len(x) < 48:
                raise Refused(f"{leg}: {len(x)} months of input, {s['months']} stated, 48 needed")
            if (mark, s["market"], s["start"]) in known:
                raise Refused(f"{leg}: the same input on the same data is in the record already")
            known.add((mark, s["market"], s["start"]))
            fresh = not (s["study_read"] or s["test_read"])
            plan = {r.stat.name: asdict(r.stat.plan(x, fresh)) for r in RULES.values() if r}
            legs.append({**s, "x": mark, "plan": plan})
        return self.write(kind="idea", **{**g, "legs": legs})

    def check(self, leg: str) -> Line:
        self._leg(leg)
        if any(g["leg"] == leg for g in self.of("check")):
            raise Refused(f"{leg} has been checked; a data set is checked once")
        y, mark = self.outcome(leg)
        look = m2.look(self.input(leg)[0], y)
        return self.write(
            kind="check", leg=leg, use=bool(look.use), lean=round(look.lean, 1), y=mark
        )

    def unchecked(self) -> list[str]:
        done = {g["leg"] for g in self.of("check")}
        return [k for k in self.legs if k not in done]

    def state(self) -> tuple[Line, int]:
        """The round that runs or has just run, and how many of its tests are done."""
        at = max((n for n, g in enumerate(self.lines) if g["kind"] == "round"), default=-1)
        if at < 0:
            raise Refused("no round has started: `round --tests N`")
        return self.lines[at], sum(g["kind"] == "result" for g in self.lines[at:])

    def waiting(self) -> Line | None:
        """The test that has been named and not run."""
        g = next((g for g in reversed(self.lines) if g["kind"] in ("next", "result")), None)
        return g if g and g["kind"] == "next" else None

    def over(self) -> bool:
        """A round ends with six tests, or when the rule that picks has nothing left to run."""
        r, done = self.state()
        return done >= ROUND or (not self.waiting() and self._choose(r["lead"]) is None)

    def round(self, lead: str | None = None, tests: int | None = None) -> Line:
        old = self.of("round")
        if old and not self.over():
            r, done = self.state()
            raise Refused(f"round {r['round']} is running ({done} of {ROUND} tests done): the "
                          "rule that picks and the plan cannot change now")  # fmt: skip
        if old:
            lead, tests = lead or old[-1]["lead"], tests or old[-1]["tests"]
        lead = lead or LEAD
        if not tests or tests < len(self.of("result")):
            raise Refused("say --tests N, the tests already run included")
        code = ready(lead).code()
        for stat in {r.stat for r in RULES.values() if r}:
            self._fill(stat)
        return self.write(kind="round", round=len(old) + 1, lead=lead, tests=tests, code=code)

    def _fill(self, stat: Stat) -> None:
        """A rule that joined later: its numbers for what is in the record. Reads the outcomes of
        tests already run and of no others."""
        old = [g for g in self.of("fill") if g["stat"] == stat.name]
        have = {k for g in old for k in [*g["plan"], *g["ev"]]}
        plan = {
            k: asdict(stat.plan(self.input(k)[0], not (s["study_read"] or s["test_read"])))
            for k, s in self.legs.items()
            if stat.name not in s["plan"] and k not in have
        }
        have = {k for g in old for k in g["ev"]}
        run = [g["leg"] for g in self.of("result")]
        ev, corr = {}, {}
        for n, g in enumerate(self.of("result")):
            if stat.name not in g["ev"] and g["leg"] not in have:
                ev[g["leg"]], corr[g["leg"]] = self._read(g["leg"], run[:n], stat)
        if plan or ev:
            self.write(kind="fill", stat=stat.name, plan=plan, ev=ev, corr=corr)

    def _choose(self, lead: str) -> tuple[Door, int, int] | None:
        rule = ready(lead)
        if rule.check and (todo := self.unchecked()):
            raise Refused(f"{lead} needs the check first, on {len(todo)} data sets: run `check`")
        door = Door(self.lines, lead)
        try:
            rule.run(door)
        except Need as n:
            return door, *n.at
        return None

    def next(self) -> Line | None:
        """The next test, or None if the rule that picks has nothing left to run. A test stays named
        until a result is stored."""
        r, done = self.state()
        if done >= ROUND:
            raise Refused(f"round {r['round']} is over: `report`, then `round` for the next one")
        if ready(r["lead"]).code() != r["code"]:
            raise Refused(
                f"the code of {r['lead']} has changed since this round started: put it back"
            )
        if named := self.waiting():
            return named
        if (got := self._choose(r["lead"])) is None:
            return None
        door, i, j = got
        old = sum(k[0] == i for k in door.seen)
        years, label = door.plans(i)[j].years, "unused" if door.fresh(i, j) else "used"
        why = f"{door.rule.why} It is test {old + 1} of this idea: {years:.0f} years, {label} data."
        return self.write(kind="next", round=r["round"], by=r["lead"], code=r["code"],
                          leg=door.leg(i, j), why=why)  # fmt: skip

    def result(self, leg: str) -> Line:
        g = self._leg(leg)
        r, done = self.state()
        run = [k["leg"] for k in self.of("result")]
        if leg in run:
            raise Refused(f"{leg} has been run; a test is run once")
        if done >= ROUND or len(run) >= r["tests"]:
            raise Refused("the round is over or the plan is spent: no test may be run now")
        if leg in self.unchecked():
            self.check(leg)
        named = self.waiting()
        got = {s.name: self._read(leg, run, s) for s in {k.stat for k in RULES.values() if k}}
        return self.write(
            kind="result", round=r["round"], leg=leg, idea=g["idea"], y=self.outcome(leg)[1],
            named=bool(named and named["leg"] == leg), instead_of=named and named["leg"],
            ev={k: v[0] for k, v in got.items()}, corr={k: v[1] for k, v in got.items()},
        )  # fmt: skip

    def report(self) -> Line:
        """The verdicts on every idea tested so far, stored once a round."""
        r, done = self.state()
        if old := [g for g in self.of("verdict") if g["round"] == r["round"]]:
            return old[-1]
        if not self.over():
            raise Refused(f"round {r['round']} is running ({done} of {ROUND} tests done): verdicts "
                          "are written when it is over")  # fmt: skip
        ideas = list(dict.fromkeys(g["idea"] for g in self.of("result")))
        cells = {k: verdicts(self.lines, k, ideas) for k in RULES}
        finds = [i for i in ideas if cells[LEAD][i].startswith("yes")]
        use = {g["leg"]: g["use"] for g in self.of("check")}  # ideas LEAD has no data set for
        out = [g["idea"] for g in self.of("idea")
               if not any(use.get(f"{g['idea']}/{s['set']}", True) for s in g["legs"])]  # fmt: skip
        return self.write(kind="verdict", round=r["round"], lead=r["lead"], tests=r["tests"],
                          done=len(self.of("result")), finds=finds, cells=cells,
                          left_out=out)  # fmt: skip


def verdicts(lines: list[Line], name: str, ideas: list[str]) -> dict[str, str]:
    """One rule's verdict on each idea, in words. Of relatives, the surest is the find."""
    if RULES[name] is None:
        return dict.fromkeys(ideas, "not ready")
    try:
        door = Door(lines, name, judging=True)
    except Refused:  # it has joined since, and `round` has not filled in its numbers
        return dict.fromkeys(ideas, "not ready")
    res = door.rule.judge(door)
    note, false = getattr(res, "note", {}), getattr(res, "false", {})
    top: dict[int, int] = {}
    for i in sorted(res.finds, key=lambda i: -res.score[i]):
        top.setdefault(door.family(i), i)
    out = {}
    past = {g["idea"] for g in lines if g["kind"] == "idea" and g["past_prices"]}
    for name in ideas:
        i = door.ids.index(name)
        if i in res.finds and top[door.family(i)] != i:
            out[name] = f"counted with {door.ids[top[door.family(i)]]}"
        elif i in res.finds:
            out[name] = "yes" + (f", {100 * false[i]:.0f} in 100 false" if i in false else "")
        elif name in past and not door.rule.own_past:
            out[name] = "cannot tell: made from past prices"
        elif not any(k[0] == i for k in door.seen):
            out[name] = "not judged: the input reacts to past outcomes"
        else:
            out[name] = note.get(i) or ("no" if i in res.score else "not judged")
    return out


def table(g: Line, lines: list[Line]) -> str:
    """The report as a page: the rule whose verdict counts first."""
    rest = [k for k in g["cells"] if k != LEAD]
    runs = [k for k in lines if k["kind"] == "result"][: g["done"]]
    n, off = Counter(k["idea"] for k in runs), Counter(k["idea"] for k in runs if not k["named"])
    out = [f"Round {g['round']}: {g['done']} of {g['tests']} planned tests done, this round picked "
           f"by {g['lead']}. **Only the verdict of {LEAD} counts.** The others never make a "
           "candidate; machine2 failed its hidden test.", "",
           f"| Idea | Tests | **{LEAD} (counts)** | {' | '.join(rest)} |",
           "|---" * (3 + len(rest)) + "|"]  # fmt: skip
    for i, cell in g["cells"][LEAD].items():
        cell = f"**{cell.replace('yes', 'candidate', 1)}**" if i in g["finds"] else cell
        tests = f"{n[i]}" + (f" ({off[i]} not the one named)" if off[i] else "")
        out.append(f"| {i} | {tests} | {cell} | {' | '.join(g['cells'][k][i] for k in rest)} |")
    if g["done"] < g["tests"]:
        out += ["", "Verdicts so far. The ones after the last planned test count."]
    past = {k["idea"] for k in lines if k["kind"] == "idea" and k["past_prices"]}
    today = g["cells"].get("today", {})
    for names, why in (
        (g["left_out"], f"{LEAD} cannot judge these, because their inputs react to past outcomes. "
         "No other verdict takes its place"),
        ([i for i in g["finds"] if i in past], "Candidates made from past prices. The check looks "
         "back six months only, so ask what older prices do in the input"),
        ([i for i, c in today.items() if i in past and c.startswith("yes")],
         "`today` often says yes to inputs made from past prices when nothing is there. Doubt"),
    ):  # fmt: skip
        if names:
            out += ["", f"{why}: {', '.join(names)}."]
    return "\n".join([*out, "", "A candidate must still pass the strategy bar (`BAR.md`)."])


def main(argv: list[str]) -> None:
    p = argparse.ArgumentParser(usage=__doc__, add_help=False)
    p.add_argument("--record", type=Path, default=RECORD)
    p.add_argument("--data", type=Path)
    p.add_argument("--pick")
    p.add_argument("--tests", type=int)
    commands = "add check round next result report verify"
    p.add_argument("command", choices=commands.split())
    p.add_argument("what", nargs="?")
    o = p.parse_intermixed_args(argv)
    if o.command in ("add", "result") and not o.what:
        raise SystemExit(__doc__)
    try:
        print(act(Book(o.record, o.data), o))
    except (Refused, LedgerTampered, OSError, json.JSONDecodeError) as e:
        raise SystemExit(f"{type(e).__name__}: {e}") from None


def act(book: Book, o: argparse.Namespace) -> str:
    """Run one command; what it prints."""
    if o.command == "add":
        old = {s["market"] for s in book.legs.values()}
        g = book.add(json.loads(Path(o.what).read_text()))
        new = {s["market"] for s in g["legs"]} - old
        said = f"added {g['idea']} with {len(g['legs'])} data sets"
        if new:
            said += f"\nnew markets: {', '.join(sorted(new))}; known before: "
            said += f"{', '.join(sorted(old)) or 'none'}. One market, one spelling."
        return said
    if o.command == "check":
        done = [book.check(leg) for leg in ([o.what] if o.what else book.unchecked())]
        return "\n".join(
            f"{g['leg']}: {g['lean']} (limit {mc.LEAN:.0f}). The input "
            + ("does not react." if g["use"] else "reacts: `machine` will not see this data set.")
            for g in done) or "every data set has been checked"  # fmt: skip
    if o.command == "round":
        g = book.round(o.pick, o.tests)
        return f"round {g['round']} has started: {g['lead']} picks, {g['tests']} tests planned"
    if o.command == "next":
        n = book.next()
        return f"Next test: {n['leg']}. {n['why']}" if n else "Nothing is left to test: `report`."
    if o.command == "result":
        g = book.result(o.what)
        off = "" if g["named"] else f"\nmarked: the test named was {g['instead_of'] or 'none'}"
        return f"stored {g['leg']}: t {g['ev'][FIRST.name]['t']:.1f}{off}"
    if o.command == "report":
        return table(book.report(), book.lines)
    check_append_only(book.path)
    if o.what and o.what not in book.seals:
        raise LedgerTampered("no line has that fingerprint: lines were changed or cut off")
    return f"{len(book.lines)} lines, none changed. Fingerprint of the last: {book.head or '-'}"


if __name__ == "__main__":
    main(sys.argv[1:])
