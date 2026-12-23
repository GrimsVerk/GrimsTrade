"""Lane machine-1: the rules that decide what to test, how, and when to stop, all run through one
door (`Lab`) that charges for every test and shows nothing before it is paid for.

Today's rules, run unchanged:
- `today_bar`: ideas in the order they arrive, one test on the first leg, a find when the house t
  clears the gate's own pass line (R1: the largest of 3.209, own simulated value, real-null value).
- `today_chain`: the kill-only gate (t >= 2 and placebo rank 2 of 41), then the same gate on a
  second leg. A find is a pass on both. The strongest form of what the project does today.
- `today_guard`: the rules in force for new cards since December: only tests with 70% power at IR
  0.30 may run, against the line with slow noise in it.
- `bh_rule`: the brief's trial rule: first legs only, one Benjamini-Hochberg line over all.

The new rules: `machine` (family posterior, waves, stopping, one error budget) and `simple` (the
version a person can apply by hand). Every rule has one dial for strictness.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from statistics import NormalDist
from typing import Any

import numpy as np
from machinesim1 import (
    LINE,
    RESULTS,
    SLOW_PHI,
    Idea,
    World,
    house_t,
    sharp_z,
)
from scipy.special import ndtr

ND = NormalDist()
SHIFT_RANK = 1.654  # normal score of rank 2 of 41 (0.049)


def own_bar_table() -> dict[str, Any]:
    r: dict[str, Any] = json.loads((RESULTS / "machine-1-own-bar.json").read_text())
    return r


def own_bar(tab: dict[str, Any], n: int, phi: float, hold: int, cell: str = "plain") -> float:
    g = np.array(tab["bar"][cell][str(12 if hold > 1 else 1)])
    lm = np.log(tab["months"])
    at_n = [np.interp(math.log(n), lm, row) for row in g]
    return float(np.interp(phi, tab["phi"], at_n))


@dataclass
class Evidence:
    t: float  # the house t
    bar: float  # this gate's own pass line, as the recorded gates were given it
    bar_new: float  # the same with the slow-noise value new cards must use (2026-12-15)
    z_real: float  # the slope against its real null
    z: float  # the new statistic
    d: float  # its centre per unit of IR
    vec: np.ndarray | None = None


@dataclass
class Plan:
    """What may be known about a leg before any outcome is read: the input and the calendar."""

    years: float
    fresh: bool
    phi: float
    d: float  # planned centre per unit of IR, from the input alone


def plan_leg(x: np.ndarray, fresh: bool) -> Plan:
    n = len(x)
    c = x - x.mean()
    phi = float(c[1:] @ c[:-1]) / float(c @ c)
    a = np.abs(np.fft.rfft(c)[1:]) ** 2 / n
    om = 2 * math.pi * np.arange(1, len(a) + 1) / n
    ar = (1 - SLOW_PHI**2) / (1 + SLOW_PHI**2 - 2 * SLOW_PHI * np.cos(om))
    w = np.full(len(a), 2.0)
    if n % 2 == 0:
        w[-1] = 1.0
    d = math.sqrt(float((w * a / (0.9 + 0.1 * ar)).sum()) / 12)
    return Plan(n / 12, fresh, phi, d)


@dataclass
class Table:
    """Everything a world can show, computed once (used when many rules run on one world)."""

    budget: int
    parent: list[int]
    family: list[int]
    open_t: list[float]
    plans: list[list[Plan]]
    ev: list[list[Evidence]]
    corr: dict[tuple[int, int, int], float]


def read_leg(tab: dict[str, Any], idea: Idea, j: int) -> Evidence:
    g = idea.legs[j]
    t, sd, z_real = house_t(g.x, g.y, idea.hold)
    phi = float(np.corrcoef(g.x[1:], g.x[:-1])[0, 1])
    bar = max(LINE, own_bar(tab, len(g.y), phi, idea.hold), LINE * sd)
    z, d, vec = sharp_z(g.x, g.y)
    slow = max(bar, own_bar(tab, len(g.y), phi, idea.hold, "slow")) if phi >= 0.5 else bar
    return Evidence(t, bar, slow, z_real, z, d, vec)


def leg_corr(w: World, ei: Evidence, ek: Evidence, i: int, k: int, j: int, jk: int) -> float:
    """Noise correlation of two tests: that of their weighted inputs when they share outcomes."""
    a, b = w.ideas[i].legs[j], w.ideas[k].legs[jk]
    if (a.market, a.start, len(a.y)) != (b.market, b.start, len(b.y)):
        return 0.0
    assert ei.vec is not None and ek.vec is not None
    return float(np.clip((ei.vec * np.conj(ek.vec)).real.sum(), -0.98, 0.98))


def tabulate(w: World, tab: dict[str, Any]) -> Table:
    ev = [[read_leg(tab, d, j) for j in range(len(d.legs))] for d in w.ideas]
    fams: dict[int, list[int]] = {}
    for i, d in enumerate(w.ideas):
        fams.setdefault(d.family, []).append(i)
    corr = {}
    for ids in fams.values():
        for a in range(len(ids)):
            for b in range(a):
                i, k = ids[a], ids[b]
                for j in range(min(len(ev[i]), len(ev[k]))):
                    corr[(i, k, j)] = corr[(k, i, j)] = leg_corr(w, ev[i][j], ev[k][j], i, k, j, j)
    for row in ev:
        for e in row:
            e.vec = None
    return Table(
        w.budget,
        [d.parent for d in w.ideas],
        [d.family for d in w.ideas],
        [d.open_t for d in w.ideas],
        [[plan_leg(g.x, g.fresh) for g in d.legs] for d in w.ideas],
        ev,
        corr,
    )


class Lab:
    """The only door to a world: pays for tests, hides everything else."""

    def __init__(self, table: Table) -> None:
        self._t = table
        self.left = table.budget
        self.seen: dict[tuple[int, int], Evidence] = {}
        self.first: dict[int, float] = {}
        self.queue = [i for i, p in enumerate(table.parent) if p < 0]  # visible ideas, by arrival
        self._kids: dict[int, list[int]] = {}
        for i, p in enumerate(table.parent):
            if p >= 0:
                self._kids.setdefault(p, []).append(i)

    def family(self, i: int) -> int:
        return self._t.family[i]

    def parent(self, i: int) -> int:
        return self._t.parent[i]

    def plans(self, i: int) -> list[Plan]:
        if i not in self._visible():
            raise PermissionError(f"idea {i} does not exist yet")
        return self._t.plans[i]

    def _visible(self) -> set[int]:
        return set(self.queue)

    def corr(self, i: int, k: int, j: int) -> float:
        if (i, j) not in self.seen or (k, j) not in self.seen:
            raise PermissionError("both tests must have been run")
        return self._t.corr.get((i, k, j), 0.0)

    def test(self, i: int, j: int) -> tuple[Evidence, list[int]]:
        """Run leg j of idea i. Returns the evidence and the follow-up ideas it inspired."""
        if self.left <= 0:
            raise PermissionError("the budget is spent")
        if i not in self._visible():
            raise PermissionError(f"idea {i} does not exist yet")
        if (i, j) in self.seen:
            raise PermissionError("a test is run once")
        e = self._t.ev[i][j]
        self.left -= 1
        self.seen[(i, j)] = e
        new: list[int] = []
        if i not in self.first:
            self.first[i] = e.t
            new = [k for k in self._kids.get(i, []) if e.t >= self._t.open_t[k]]
            self.queue += new
        return e, new


@dataclass
class Result:
    """Finds at the rule's own dial, plus a score per idea: raising the dial adds ideas in order
    of score (used to compare rules at the same share of false finds)."""

    finds: list[int]
    score: dict[int, float] = field(default_factory=dict)
    tests: int = 0


def _walk(lab: Lab) -> Iterable[int]:
    """Today's order: as ideas arrive, follow-ups right after the idea that inspired them."""
    todo = list(lab.queue)
    while todo and lab.left > 0:
        i = todo.pop(0)
        known = len(lab.queue)
        yield i
        todo = lab.queue[known:] + todo


def today_bar(lab: Lab, guard: bool = False, newest: bool = False) -> Result:
    sc = {}
    for i in _walk(lab):
        if guard and lab.plans(i)[0].years ** 0.5 * 0.30 - LINE < ND.inv_cdf(0.70):
            continue
        e, _ = lab.test(i, 0)
        sc[i] = LINE * e.t / (e.bar_new if newest else e.bar)
    return Result([i for i, s in sc.items() if s >= LINE], sc, len(lab.seen))


def today_guard(lab: Lab) -> Result:
    return today_bar(lab, guard=True, newest=True)


def kill_only(e: Evidence) -> bool:
    return e.t >= 2.0 and e.z_real >= SHIFT_RANK


def today_chain(lab: Lab) -> Result:
    """Score: the weaker of the two passes, on the scale where 2.0 is the kill-only line."""
    finds, sc = [], {}
    for i in _walk(lab):
        e, _ = lab.test(i, 0)
        if kill_only(e) and len(lab.plans(i)) > 1 and lab.left > 0:
            r, _ = lab.test(i, 1)
            sc[i] = min(r.t, 2.0 * r.z_real / SHIFT_RANK)
            if kill_only(r):
                finds.append(i)
    return Result(finds, sc, len(lab.seen))


def bh_line(p: dict[int, float], m: int, q: float) -> list[int]:
    order = sorted(p, key=lambda i: p[i])
    k = max((n for n, i in enumerate(order, 1) if p[i] <= q * n / max(m, 1)), default=0)
    return order[:k]


def bh_rule(lab: Lab, q: float = 0.10) -> Result:
    r = today_bar(lab)
    p = {i: 1 - ND.cdf(s) for i, s in r.score.items()}
    return Result(bh_line(p, len(p), q), r.score, r.tests)


# ------------------------------------------------------------------ the new rules


def simple(lab: Lab, q: float = 0.10, go: float = 0.5) -> Result:
    """By hand: (1) use fresh legs only, the most informative ideas first; (2) test the longest
    fresh leg, stop the idea if its z is under `go`; else test its next one; (3) add the legs up;
    (4) one Benjamini-Hochberg line over every idea started."""
    done: set[int] = set()
    p: dict[int, float] = {}
    sc: dict[int, float] = {}
    while lab.left > 0:
        cand = []
        for i in lab.queue:
            if i in done:
                continue
            legs = [(a.d, j) for j, a in enumerate(lab.plans(i)) if a.fresh]
            if not legs:
                done.add(i)
                continue
            boost = 1.0
            if lab.parent(i) >= 0:
                boost = 1.5  # a follow-up of something promising
            info = math.sqrt(sum(d * d for d, _ in legs)) * boost
            cand.append((info, i, sorted(legs, reverse=True)))
        if not cand:
            break
        _, i, order = max(cand)
        done.add(i)
        num = den = 0.0
        for _, j in order:
            if lab.left <= 0:
                break
            e, _ = lab.test(i, j)
            num += e.d * e.z
            den += e.d**2
            z = num / math.sqrt(den)
            p[i], sc[i] = 1.0, -9.0
            if z < go:
                break
        else:
            p[i], sc[i] = 1 - ND.cdf(z), z
    return Result(bh_line(p, len(p), q), sc, len(lab.seen))


V = np.array([0.10, 0.20, 0.30, 0.45, 0.65, 1.00])  # sizes a real effect may have
W_SCALE = np.array([[0.62, 0.26, 0.09, 0.03, 0.0, 0.0], [0.33, 0.27, 0.19, 0.13, 0.06, 0.02],
                    [0.15, 0.19, 0.20, 0.22, 0.15, 0.09]])  # fmt: skip
P_SCALE = np.array([0.35, 0.40, 0.25])
PI = np.array([0.01, 0.03, 0.08, 0.16, 0.28, 0.45])
P_PI = np.array([0.15, 0.25, 0.25, 0.20, 0.10, 0.05])
# How much a leg flatters an idea: (a leg known to be used before, a first leg said to be unused).
# The second is learned too, because "nobody has looked at it" can be wrong.
BIAS = np.array([(a, a * s) for a in (0.0, 0.5, 1.0, 1.5) for s in (0.0, 0.35, 0.8)])
P_BIAS = np.outer([0.1, 0.3, 0.3, 0.3], [0.5, 0.3, 0.2]).ravel()
WIDE = np.array([1.0, 1.12, 1.25])  # the real spread of z under no effect
P_WIDE = np.array([0.45, 0.35, 0.20])
MATE = 0.65  # chance that a relative of a real idea is real
TAU = 0.35


class Family:
    """All tests of one mechanism and its follow-ups, judged together."""

    def __init__(self) -> None:
        self.ids: list[int] = []
        self.legs: list[tuple[int, int, Evidence, bool]] = []
        self.like: np.ndarray | None = None  # (bias, wide, config, V) likelihood ratio to no test
        self.conf = np.zeros((1, 0), dtype=bool)

    def add(self, lab: Lab, i: int, j: int, e: Evidence, fresh: bool) -> None:
        if i not in self.ids:
            self.ids.append(i)
        self.legs.append((i, j, e, fresh))
        n, m = len(self.legs), len(self.ids)
        z = np.array([g[2].z for g in self.legs])
        d = np.array([g[2].d for g in self.legs])
        old = np.array([[not g[3], g[3] and g[1] == 0] for g in self.legs], dtype=float)
        own = np.array([self.ids.index(g[0]) for g in self.legs])
        c = np.eye(n)
        for a in range(n):
            for b in range(a):
                ga, gb = self.legs[a], self.legs[b]
                if ga[0] != gb[0] and ga[1] == gb[1]:
                    c[a, b] = c[b, a] = 0.97 * lab.corr(ga[0], gb[0], ga[1])
        self.conf = ((np.arange(2**m)[:, None] >> np.arange(m)) & 1).astype(bool)
        on = self.conf[:, own].astype(float)  # (config, leg)
        mean = on[:, None, :] * V[None, :, None] * d  # (config, V, leg)
        cov = c * (WIDE**2)[:, None, None, None, None] + np.einsum(
            "cvi,ij->cvij", (TAU * mean) ** 2, np.eye(n)
        )
        inv = np.linalg.inv(cov)
        ld = np.linalg.slogdet(cov)[1]
        r = z - mean[None] - (BIAS @ old.T)[:, None, None, :]  # (bias, config, V, leg)
        quad = np.einsum("bcvi,wcvij,bcvj->bwcv", r, inv, r)
        self.like = np.exp(np.clip(-0.5 * (quad + ld[None]), -600, 600)) + 1e-290


@dataclass
class Belief:
    """The posterior: hyper-weights over (scale, pi, bias, wide) and what they imply per idea."""

    hyper: np.ndarray
    p0: dict[int, float]  # chance the idea is false
    size: dict[int, np.ndarray]  # weights over V given it is real
    blank0: float
    blank_size: np.ndarray


def believe(fams: dict[int, Family]) -> Belief:
    lh = np.log(P_SCALE)[:, None, None, None] + np.log(P_PI)[None, :, None, None]
    lh = lh + np.log(P_BIAS)[None, None, :, None] + np.log(P_WIDE)[None, None, None, :]
    parts = {}
    for f, fam in fams.items():
        assert fam.like is not None
        m = len(fam.ids)
        k = fam.conf.sum(axis=1)
        pc = MATE**k * (1 - MATE) ** (m - k)
        real = np.einsum("bwcv,sv,c->sbwcv", fam.like, W_SCALE, pc)  # joint, family real
        none = fam.like[:, :, 0, 0]  # (bias, wide)
        tot = PI[None, :, None, None] * real.sum(axis=(3, 4))[:, None]
        tot = tot + (1 - PI)[None, :, None, None] * none[None, None]
        lh = lh + np.log(tot)
        parts[f] = (real, tot)
    h = np.exp(lh - lh.max())
    h /= h.sum()
    p0, size = {}, {}
    for f, fam in fams.items():
        real, tot = parts[f]
        w = h * PI[None, :, None, None] / tot  # (s, pi, b, w)
        g = np.einsum("spbw,sbwcv->cv", w, real)
        for a, i in enumerate(fam.ids):
            sv = g[fam.conf[:, a]].sum(axis=0)
            p = float(sv.sum())
            p0[i] = max(1 - p, 1e-12)
            size[i] = sv / max(p, 1e-300)
    hs = h.sum(axis=(2, 3))
    pi = float((hs.sum(axis=0) * PI).sum())
    return Belief(h, p0, size, 1 - pi * MATE, hs.sum(axis=1) @ W_SCALE)


S_GRID = np.linspace(-2.0, 7.0, 46)


def find_chance(p0: np.ndarray, size: np.ndarray, info: np.ndarray, lam: float) -> np.ndarray:
    """Chance that an idea ends as a TRUE find after more tests worth `info` (sum of d squared):
    the posterior must fall to `lam` or less chance of being false."""
    root = np.sqrt(info)[:, None]
    lr = np.einsum(
        "iv,isv->is", size, np.exp(S_GRID[None, :, None] * (V * root)[:, None, :]
                                   - 0.5 * ((V * root) ** 2)[:, None, :])
    )  # fmt: skip
    need = (p0 / np.maximum(1 - p0, 1e-12) * (1 - lam) / lam)[:, None]
    hit = lr >= need
    s = np.where(hit.any(axis=1), S_GRID[hit.argmax(axis=1)], 99.0)
    return np.asarray((1 - p0) * (size * ndtr(V * root - s[:, None])).sum(axis=1))


def machine(lab: Lab, q: float = 0.10, lam: float = 0.25, wave: int = 6,
            fresh_only: bool = False, need_fresh: bool = True,
            quit_at: float = 0.0) -> Result:  # fmt: skip
    """The full ruleset. Each wave: judge every family with all its tests, estimate from all of
    them together how many ideas are real and how much old legs flatter, then spend the next tests
    where a true find per test is most likely. Stops are automatic: an idea that disappoints falls
    down the list. At the end, take the surest ideas while the average chance of a false one is
    at most q."""
    fams: dict[int, Family] = {}
    left: dict[int, list[tuple[float, int]]] = {}
    while True:
        bel = believe(fams) if fams else None
        rows = []
        for i in lab.queue:
            if i not in left:
                pl = lab.plans(i)
                left[i] = sorted(((a.d * (1.0 if a.fresh else 0.6), j) for j, a in enumerate(pl)
                                  if a.fresh or not fresh_only), reverse=True)  # fmt: skip
            if not left[i]:
                continue
            if bel is None:
                p0, sz = 1 - 0.12 * MATE, P_SCALE @ W_SCALE
            elif i in bel.p0:
                p0, sz = bel.p0[i], bel.size[i]
            else:
                p0, sz = bel.blank0, bel.blank_size
                fam = fams.get(lab.family(i))
                if fam is not None:  # a relative has been tested
                    b = min(fam.ids, key=lambda a: bel.p0[a])
                    p0, sz = 1 - MATE * (1 - bel.p0[b]), bel.size[b]
            info = 0.0
            for n, (d, _) in enumerate(left[i], 1):
                info += d * d
                rows.append((i, n, p0, sz, info))
        if not rows or lab.left <= 0:
            break
        gain = find_chance(np.array([r[2] for r in rows]), np.array([r[3] for r in rows]),
                           np.array([r[4] for r in rows]), lam)  # fmt: skip
        rate: dict[int, float] = {}
        for r, g in zip(rows, gain, strict=True):
            rate[r[0]] = max(rate.get(r[0], 0.0), float(g) / r[1])
        if max(rate.values()) < quit_at:  # the hunt itself stops: no test left is worth its cost
            break
        used: set[int] = set()
        for i in sorted(rate, key=lambda a: -rate[a]):
            f = lab.family(i)
            if f in used:
                continue
            used.add(f)
            _, j = left[i].pop(0)
            e, _ = lab.test(i, j)
            fams.setdefault(f, Family()).add(lab, i, j, e, lab.plans(i)[j].fresh)
            if len(used) >= wave or lab.left <= 0:
                break
    if not fams:
        return Result([], {}, 0)
    bel = believe(fams)
    ok = {i for (i, j) in lab.seen if lab.plans(i)[j].fresh} if need_fresh else set(bel.p0)
    order = sorted((i for i in bel.p0 if i in ok), key=lambda i: bel.p0[i])
    finds, tot = [], 0.0
    for n, i in enumerate(order, 1):
        tot += bel.p0[i]
        if tot / n > q:
            break
        finds.append(i)
    return Result(finds, {i: -math.log(bel.p0[i]) for i in order}, len(lab.seen))


RULES: dict[str, Any] = {
    "today_guard": today_guard,
    "today_bar": today_bar,
    "today_chain": today_chain,
    "bh_rule": bh_rule,
    "simple": simple,
    "machine": machine,
}
