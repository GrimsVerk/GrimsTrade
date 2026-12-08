"""The LP leak test for private-mode publishing (CoS ruling 2026-12-08 22:32 UTC).

Lane private-publish-3.

The binding rule: over everything published together (the discrete books' labels, the
performance table, the public crypto prices and the cash rate), no P2 instrument's return over
any period may be bounded tighter than `THRESHOLD` (1 percentage point). The build fails
otherwise (tests/test_leak_lp.py), and the runner checks it before it publishes a table cell
(`weekly.performance_cells`): a cell that would breach it is withheld (fail closed).

The reader this guards against is the strongest one we can state: it knows every book's exact
weights in every P2 instrument month by month (labels give a discrete book's; for a continuous
book we assume the worst), and every part of each book's return that is not a P2 return
(crypto, cash, costs) exactly. What it does not know is the P2 returns. Each published cell then
says: a linear combination of P2 monthly returns lies in a known interval. A cell is a slab;
everything published together is the intersection of the slabs, and the question is how narrow
its shadow on each instrument's return over each span of months can be. That is two linear
programs per span (min and max), solved with HiGHS (scipy).

Model, per cell: `lo <= sum(coef[(asset, month)] * x[(asset, month)]) <= hi`, in percentage
points, where x is the instrument's simple return over that calendar month. Compounding within a
cell is folded into the offset (the runner computes it from the true path, so the true returns
satisfy every cell exactly: the idealised reader's model is exact). Each monthly return is also
held to `BOX` either side (a prior any reader could defend; it only matters for spans nothing
else bounds).

The LP separates: cells link only the variables they share, so the variables fall into
connected components, and the min (max) of a span's sum is the sum over the components it
touches of the min (max) of its part there. A span crossing a component boundary is therefore
never narrower than its narrowest part, and every span is solved exactly from small LPs.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field

THRESHOLD = 1.0  # percentage points: no P2 span return may be bounded tighter than this
BOX = 30.0  # percentage points either side: the prior on one instrument's monthly return
MAX_SPAN = 12  # months: longer spans are sums of shorter ones that are each checked

Var = tuple[str, str]  # (instrument, month "YYYY-MM")


@dataclass(frozen=True)
class Cell:
    """One published figure as the reader sees it: `lo <= coef . x <= hi` (percentage points)."""

    book: str
    period: str
    coef: Mapping[Var, float]
    lo: float
    hi: float


@dataclass(frozen=True, order=True)
class SpanBound:
    width: float
    asset: str = field(compare=False)
    first: str = field(compare=False)
    last: str = field(compare=False)
    low: float = field(compare=False)
    high: float = field(compare=False)


def _components(cells: Sequence[Cell]) -> dict[Var, int]:
    parent: dict[Var, Var] = {}

    def find(v: Var) -> Var:
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v

    for c in cells:
        vs = [v for v, w in c.coef.items() if w]
        for v in vs:
            parent.setdefault(v, v)
        for v in vs[1:]:
            a, b = find(vs[0]), find(v)
            if a != b:
                parent[a] = b
    roots: dict[Var, int] = {}
    return {v: roots.setdefault(find(v), len(roots)) for v in parent}


class Solver:
    """The min and max of a sum of variables over the published cells; cached per component."""

    def __init__(self, cells: Iterable[Cell], box: float = BOX) -> None:
        self.cells = [c for c in cells if any(c.coef.values())]
        self.box = box
        self.comp = _components(self.cells)
        self.by_comp: dict[int, list[Cell]] = {}
        for c in self.cells:
            k = self.comp[next(v for v, w in c.coef.items() if w)]
            self.by_comp.setdefault(k, []).append(c)
        self._cache: dict[frozenset[Var], tuple[float, float]] = {}

    def range_of(self, vs: Iterable[Var]) -> tuple[float, float]:
        """(min, max) of the sum of `vs` over everything published."""
        lo = hi = 0.0
        parts: dict[int | None, list[Var]] = {}
        for v in vs:
            parts.setdefault(self.comp.get(v), []).append(v)
        for k, part in parts.items():
            if k is None:  # bounded by the prior only
                lo -= self.box * len(part)
                hi += self.box * len(part)
                continue
            a, b = self._solve(k, frozenset(part))
            lo += a
            hi += b
        return lo, hi

    def _solve(self, k: int, part: frozenset[Var]) -> tuple[float, float]:
        if part in self._cache:
            return self._cache[part]
        import numpy as np
        from scipy.optimize import linprog  # type: ignore[import-untyped]

        cells = self.by_comp[k]
        names = sorted({v for c in cells for v, w in c.coef.items() if w})
        index = {v: i for i, v in enumerate(names)}
        a = np.zeros((2 * len(cells), len(names)))
        b = np.zeros(2 * len(cells))
        for j, c in enumerate(cells):
            for v, w in c.coef.items():
                if w:
                    a[2 * j, index[v]] = w
                    a[2 * j + 1, index[v]] = -w
            b[2 * j], b[2 * j + 1] = c.hi, -c.lo
        obj = np.zeros(len(names))
        for v in part:
            obj[index[v]] = 1.0
        out = []
        for sign in (1.0, -1.0):
            res = linprog(sign * obj, A_ub=a, b_ub=b, bounds=[(-self.box, self.box)] * len(names),
                          method="highs")  # fmt: skip
            if res.status == 2:  # infeasible: the cells contradict each other (a bug upstream)
                raise ValueError("the published cells are infeasible together")
            if res.status != 0:
                raise RuntimeError(f"LP failed: {res.message}")
            out.append(sign * float(res.fun))
        result = (out[0], out[1])
        self._cache[part] = result
        return result


def months_of(cells: Iterable[Cell]) -> dict[str, list[str]]:
    """{instrument: its months that appear in any cell, sorted}."""
    out: dict[str, set[str]] = {}
    for c in cells:
        for (asset, month), w in c.coef.items():
            if w:
                out.setdefault(asset, set()).add(month)
    return {a: sorted(ms) for a, ms in sorted(out.items())}


def _next_month(m: str) -> str:
    y, mo = int(m[:4]), int(m[5:7])
    return f"{y + mo // 12:04d}-{mo % 12 + 1:02d}"


def _runs(months: Sequence[str], max_span: int) -> list[list[str]]:
    """Every run of consecutive months within `months` (sorted), up to `max_span` long."""
    present = set(months)
    out = []
    for first in months:
        run = [first]
        while len(run) < max_span and _next_month(run[-1]) in present:
            run.append(_next_month(run[-1]))
        out += [run[:j] for j in range(1, len(run) + 1)]
    return out


def span_bounds(
    cells: Sequence[Cell],
    box: float = BOX,
    max_span: int = MAX_SPAN,
    only: Iterable[Var] | None = None,
) -> list[SpanBound]:
    """The bound on every instrument's return over every run of consecutive months (up to
    `max_span`) that the cells touch; with `only`, just the runs inside the components of those
    variables (a run reaching outside them is a sum of parts, each checked on its own)."""
    solver = Solver(cells, box)
    keep = None if only is None else {solver.comp[v] for v in only if v in solver.comp}
    out = []
    for asset, months in months_of(solver.cells).items():
        if keep is not None:
            months = [m for m in months if solver.comp.get((asset, m)) in keep]
        for run in _runs(months, max_span):
            if keep is not None and len({solver.comp[asset, m] for m in run}) > 1:
                continue
            lo, hi = solver.range_of((asset, m) for m in run)
            out.append(SpanBound(hi - lo, asset, run[0], run[-1], lo, hi))
    return out


def narrowest(cells: Sequence[Cell], box: float = BOX) -> SpanBound | None:
    bounds = span_bounds(cells, box)
    return min(bounds) if bounds else None


def passes(
    cells: Sequence[Cell],
    threshold: float = THRESHOLD,
    box: float = BOX,
    only: Iterable[Var] | None = None,
) -> bool:
    bounds = span_bounds(cells, box, only=only)
    return not bounds or min(bounds).width >= threshold - 1e-9


def admit(
    candidates: Iterable[Cell],
    published: Sequence[Cell] = (),
    threshold: float = THRESHOLD,
    box: float = BOX,
) -> tuple[list[Cell], list[Cell]]:
    """Fail closed: walk the candidate cells in the order given (oldest period first) and keep
    each one only if everything kept so far plus it still passes. Returns (kept, withheld).
    Cells of one period are tried together first: if all of them pass, each would on its own
    (a subset of slabs never bounds tighter), so the result is the same as one by one."""
    kept = list(published)
    withheld: list[Cell] = []
    groups: dict[str, list[Cell]] = {}
    for c in candidates:
        groups.setdefault(c.period, []).append(c)
    for group in groups.values():
        touched = [v for c in group for v, w in c.coef.items() if w]
        if passes([*kept, *group], threshold, box, only=touched):
            kept += group
            continue
        for c in group:
            mine = [v for v, w in c.coef.items() if w]
            if passes([*kept, c], threshold, box, only=mine):
                kept.append(c)
            else:
                withheld.append(c)
    return kept[len(published) :], withheld
