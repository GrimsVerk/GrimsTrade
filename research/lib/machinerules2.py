"""Lane machine-2: the repaired rules. Nothing in machine-1 changes; this file adds beside it.

What was wrong. An input that reacts to past outcomes made the machine-1 statistic claim too much,
most of all where prices are stale (machine-1.md, "Where the rules must not be used").

The repair, `clean_z`. The input is split in two. One part is what past outcomes made of it: that is
estimated from the data and thrown away. The rest has nothing to do with any outcome, earlier or
later, if the idea is false. Whatever the outcomes look like (slow drift, stale prices, wild
months), the rest cannot go with them except by luck, so the evidence is centred on nothing. The
price: an input that reacts strongly loses that part of its evidence.

`machine2` lets the machine-1 code choose the tests on this evidence, and has its own claim lines.
It needs a table from `tabulate2`, which also carries what the older rules read:

    table = tabulate2(world, mr.own_bar_table())
    mr.machine(mr.Lab(table, "project"));  machine2(mr.Lab(table, "project"))
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import machinerules1 as mr
import numpy as np
from machinecheck1 import look
from machinesim1 import World
from scipy.linalg import solve_toeplitz
from scipy.signal import lfilter
from scipy.special import ndtri, stdtr

# ------------------------------------------------------------------ the statistic

ORDER = 60  # months of memory of the whitening filter
CLIP = 3.0  # outcomes beyond this many robust spreads are cut to it
_SLOW = np.array([0.0, 0.02, 0.05, 0.10, 0.20, 0.35, 0.50])  # share of slow noise
_P_SLOW = np.array([0.2, 0.2, 0.2, 0.2, 0.1, 0.06, 0.04])
_ECHO = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.46])  # part of a move that shows a month late
_PHI = np.array([0.90, 0.97, 0.995])  # monthly memory of the slow noise


def _models() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    m = [(w, e, p, pw / (1 if w == 0 else len(_PHI))) for w, pw in zip(_SLOW, _P_SLOW, strict=True)
         for e in _ECHO for p in (_PHI if w else _PHI[:1])]  # fmt: skip
    gam = []
    for w, e, p, _ in m:
        g = w * p ** np.arange(ORDER + 2.0)
        g[0] += 1 - w
        q = np.concatenate([[g[1]], g])
        gam.append(((1 - e) ** 2 + e * e) * g[: ORDER + 1]
                   + e * (1 - e) * (q[: ORDER + 1] + q[2 : ORDER + 3]))  # fmt: skip
    return np.array([a[:3] for a in m]), np.array(gam), np.log(np.array([a[3] for a in m]))


_MODEL, _GAMMA, _LOGP = _models()
_SPEC: dict[int, tuple[np.ndarray, np.ndarray]] = {}


def _spectra(n: int) -> tuple[np.ndarray, np.ndarray]:
    """(log spectrum, 1 / spectrum) of every noise model at the frequencies of n months."""
    if n not in _SPEC:
        c = np.cos(2 * math.pi * np.arange(1, n // 2 + 1) / n)[None]
        w, e, p = (_MODEL[:, [i]] for i in range(3))
        f = (1 - w) + w * (1 - p**2) / (1 + p**2 - 2 * p * c)
        f = f * ((1 - e) ** 2 + e**2 + 2 * e * (1 - e) * c)
        _SPEC[n] = np.log(f), 1 / f
    return _SPEC[n]


def scaled(y: np.ndarray, clip: float) -> np.ndarray:
    """Outcomes over the volatility known before them, the wildest months cut."""
    n = len(y)
    lr = float(y[: min(60, n)].var())
    e2 = np.asarray(lfilter([0.1], [1.0, -0.9], np.concatenate([[lr], y[:-1] ** 2]),
                            zi=np.array([0.9 * lr]))[0])  # fmt: skip
    u = y / np.sqrt(0.8 * e2 + 0.2 * lr)
    s = 1.4826 * float(np.median(np.abs(u - np.median(u))))
    if s > 0:
        u = np.clip(u, -clip * s, clip * s)
    return np.asarray(u - u.mean())


def whitener(u: np.ndarray) -> np.ndarray:
    """One-sided filter that turns the outcomes into unpredictable ones, from the slow noise and the
    one-month echo they show."""
    n = len(u)
    ls, inv = _spectra(n)
    pb = np.abs(np.fft.rfft(u)[1:]) ** 2 / n
    w = np.full(len(pb), 2.0)
    if n % 2 == 0:
        w[-1] = 1.0
    c = (inv * pb * w).sum(axis=1) / w.sum()
    ll = -0.5 * (w.sum() * np.log(c) + (w * ls).sum(axis=1)) + _LOGP
    pw = np.exp(ll - ll.max())
    g = pw @ _GAMMA / pw.sum()
    k = min(ORDER, n // 3)
    return np.concatenate([[1.0], -solve_toeplitz(g[:k], g[1 : k + 1])])


def _back(v: np.ndarray, k: int) -> np.ndarray:
    return np.concatenate([np.zeros(k), v[:-k]])


def own_part(x: np.ndarray, y: np.ndarray, u: np.ndarray) -> np.ndarray:
    """The input without what past outcomes made of it. Its surprises are fitted on the last six
    outcomes, raw and in units of volatility (short records: the last four, in units of volatility);
    what these fed into it, carried on by its own memory, is taken out."""
    n = len(x)
    lags, both = (4, False) if n < 120 else (6, True)
    cols = [np.ones(n), _back(x, 1), _back(x, 2)] + [_back(u, k) for k in range(1, lags + 1)]
    if both:
        cols += [_back(y, k) for k in range(1, lags + 1)]
    m = np.stack(cols, axis=1)[2:]
    b = np.linalg.lstsq(m, x[2:], rcond=None)[0]
    drive = np.concatenate([np.zeros(2), m[:, 3:] @ b[3:]])
    memory = np.array([1.0, -b[1], -b[2]])
    if np.abs(np.roots(memory)).max() > 0.999:
        memory = np.array([1.0, -0.999])
    return np.asarray(x - lfilter([1.0], memory, drive))


def clean_z(x: np.ndarray, y: np.ndarray) -> tuple[float, float, np.ndarray]:
    """(z, d, weights) as `machinesim1.sharp_z`: z is about N(0, 1) without effect and centred on
    IR x d with one."""
    n = len(y)
    y, x = y - y.mean(), x - x.mean()
    u = scaled(y, CLIP)
    a = whitener(u)
    x0 = own_part(x, y, u)
    m = np.stack([lfilter(a, [1.0], x0 - x0.mean()), lfilter(a, [1.0], np.ones(n))], axis=1)
    v = np.asarray(lfilter(a, [1.0], u))
    g = np.linalg.pinv(m.T @ m)
    b = g @ (m.T @ v)
    r = v - m @ b
    vec = m @ g[0]  # how much each month moves the slope
    size = float(vec @ vec)
    plain = float(r @ r) / (n - 2) * size
    hat = np.minimum(np.einsum("ij,jk,ik->i", m, g, m), 0.9)
    robust = float((vec**2 * r**2 / (1 - hat)).sum())  # wild months may fall where x is large
    se = math.sqrt(max(plain, robust))
    t = float(b[0]) / se
    # A few months may carry the whole test: read t with as few degrees of freedom as half of them.
    few = max(0.5 * size**2 / float((vec**4).sum()), 4.0)
    z = math.copysign(float(-ndtri(max(float(stdtr(few, -abs(t))), 1e-300))), t)
    return z, 1 / (se * math.sqrt(12.0)), vec / math.sqrt(size)


# ------------------------------------------------------------------ the table and the rule


@dataclass
class Evidence2(mr.Evidence):
    z2: float = 0.0  # the repaired statistic
    d2: float = 0.0  # its centre per unit of IR
    use: bool = True  # the machine-1 check: False if the input reacts to past outcomes


@dataclass
class Table2(mr.Table):
    corr2: dict[tuple[int, int, int, int], float] = field(default_factory=dict)


def tabulate2(w: World, tab: dict[str, Any]) -> Table2:
    """The machine-1 table with the repaired evidence beside the old."""
    t = mr.tabulate(w, tab)
    ev: list[list[mr.Evidence]] = []
    vec: dict[tuple[int, int], np.ndarray] = {}
    for i, d in enumerate(w.ideas):
        row: list[mr.Evidence] = []
        for j, (g, e) in enumerate(zip(d.legs, t.ev[i], strict=True)):
            z, c, vec[(i, j)] = clean_z(g.x, g.y)
            row.append(
                Evidence2(e.t, e.bar, e.bar_new, e.z_real, e.z, e.d, None, z, c, look(g.x, g.y).use)
            )
        ev.append(row)
    fams: dict[int, list[tuple[int, int]]] = {}
    for i, j in vec:
        fams.setdefault(w.ideas[i].family, []).append((i, j))
    corr = {}
    for legs in fams.values():
        for n, b in enumerate(legs):
            for a in legs[:n]:
                c = mr.leg_corr(w.ideas[a[0]].legs[a[1]], w.ideas[b[0]].legs[b[1]], vec[a], vec[b])
                if c:
                    corr[(*a, *b)] = c
    return Table2(t.budget, t.parent, t.family, t.open_t, t.plans, ev, t.corr, t.spans, corr)


class _Clean(mr.Lab):
    """The same door, showing the repaired evidence where the old one was. Tests are paid for, and
    kept, in the lab it was opened from."""

    def __init__(self, lab: mr.Lab) -> None:
        if not isinstance(lab._t, Table2):
            raise TypeError("machine2 needs a table from tabulate2")
        self._lab = lab
        self.__dict__.update({k: v for k, v in lab.__dict__.items() if k != "left"})

    @property
    def left(self) -> int:  # type: ignore[override]
        return self._lab.left

    def test(self, i: int, j: int) -> tuple[mr.Evidence, list[int]]:
        e, new = self._lab.test(i, j)
        assert isinstance(e, Evidence2)
        return mr.Evidence(e.t, e.bar, e.bar_new, e.z_real, e.z2, e.d2), new

    def corr(self, i: int, j: int, k: int, jk: int) -> float:
        if (i, j) not in self.seen or (k, jk) not in self.seen:
            raise PermissionError("both tests must have been run")
        a, b = sorted(((i, j), (k, jk)))
        t = self._t
        assert isinstance(t, Table2)
        return t.corr2.get((*a, *b), 0.0)


ALONE = 0.40  # no claim with a larger chance of being false
ONE, UNUSED = 2.0, 1.0  # what a claim needs beside that: a z in one test, or in all unused data


def machine2(lab: mr.Lab, q: float = 0.10, lam: float = ALONE) -> mr.Result:
    """machine-1 chooses the tests, reading the repaired evidence. The claims are `judge`'s."""
    mr.machine(_Clean(lab), q, lam)
    return judge(lab, True, q, lam)


# ------------------------------------------------------------------ three verdicts side by side


def checked(t: Table2) -> mr.Table:
    """The table as `machine` with its check sees it: data sets that fail the check are gone."""
    keep = [[j for j, e in enumerate(r) if isinstance(e, Evidence2) and e.use] for r in t.ev]
    at = {(i, j): n for i, r in enumerate(keep) for n, j in enumerate(r)}
    corr = {(a, at[(a, ja)], b, at[(b, jb)]): c for (a, ja, b, jb), c in t.corr.items()
            if (a, ja) in at and (b, jb) in at}  # fmt: skip
    pick = lambda rows: [[r[j] for j in k] for r, k in zip(rows, keep, strict=True)]  # noqa: E731
    return mr.Table(t.budget, t.parent, t.family, t.open_t, pick(t.plans), pick(t.ev), corr,
                    pick(t.spans))  # fmt: skip


def judge(lab: mr.Lab, new: bool, q: float = 0.10, lam: float | None = None) -> mr.Result:
    """The verdict of `machine2` (new) or of `machine` with its check (not new) on tests that are
    already done, whoever chose them: the last step of `mr.machine`, without choosing. The surest
    ideas are claimed while their average chance of being false is at most q, none above `lam`."""
    one, unused = (ONE, UNUSED) if new else (mr.LINE, mr.SHIFT_RANK)
    lam = lam if lam is not None else ALONE if new else 0.25
    view = _Clean(lab) if new else lab
    fams: dict[int, mr.Family] = {}
    alone: dict[int, list[tuple[float, float]]] = {}
    best: dict[int, float] = {}
    for (i, j), e in lab.seen.items():
        assert isinstance(e, Evidence2)
        fam = fams.setdefault(lab.family(i), mr.Family())
        if (not new and not e.use) or (i not in fam.ids and len(fam.ids) >= mr.MOST):
            continue
        z, d = (e.z2, e.d2) if new else (e.z, e.d)
        fresh = lab.fresh(i, j)
        fam.add(view, i, j, mr.Evidence(e.t, e.bar, e.bar_new, e.z_real, z, d), fresh)
        best[i] = max(best.get(i, -9.0), z)
        if fresh:
            alone.setdefault(i, []).append((d, z))
    fams = {f: v for f, v in fams.items() if v.ids}
    if not fams:
        return mr.Result([], {}, len(lab.seen))
    p0 = mr.believe(fams).p0
    near = {i: b / one for i, b in best.items()}
    for i, v in alone.items():
        z = sum(d * z for d, z in v) / math.sqrt(sum(d * d for d, _ in v))
        near[i] = max(near[i], z / unused)
    finds, tot = [], 0.0
    for n, i in enumerate(sorted((i for i in near if near[i] >= 1 and p0[i] <= lam),
                                 key=lambda i: p0[i]), 1):  # fmt: skip
        tot += p0[i]
        if tot / n > q:
            break
        finds.append(i)
    score = {i: -math.log(p0[i]) + 4 * min(0.0, near[i] - 1) for i in near}
    return mr.Result(finds, score, len(lab.seen))


def judge_today(lab: mr.Lab) -> mr.Result:
    """Today's verdict on tests that are already done: one test over its own pass line, or two that
    pass the kill-only gate, the second on data unused when it was tested."""
    sc: dict[int, float] = {}
    first: dict[int, float] = {}
    for (i, j), e in lab.seen.items():
        k = min(e.t / 2, e.z_real / mr.SHIFT_RANK)
        sc[i] = max(sc.get(i, -9.0), min(e.t / e.bar, 9.0))
        if first.get(i, -9.0) >= 1 and lab.fresh(i, j):
            sc[i] = max(sc[i], k)
        first[i] = max(first.get(i, -9.0), k)
    return mr.Result([i for i, s in sc.items() if s >= 1], sc, len(lab.seen))


def votes(rs: list[mr.Result], need: int, lead: mr.Result) -> mr.Result:
    """Ideas that at least `need` of the verdicts call a find; the lead's score breaks ties."""
    n: dict[int, int] = {}
    for r in rs:
        for i in r.finds:
            n[i] = n.get(i, 0) + 1
    finds = [i for i, k in n.items() if k >= need]
    return mr.Result(finds, {i: 50.0 * n[i] + lead.score.get(i, -20.0) for i in finds}, lead.tests)
