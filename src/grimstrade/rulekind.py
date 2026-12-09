"""Discrete or continuous, read from a strategy's own code (CoS ruling 2026-12-08 22:32 UTC, (c)).

In private mode a discrete book publishes its state label; a continuous one publishes nothing
but its commitment (docs/data-sources.md, "Private-mode publishing"). Which is which is not a
hand-kept list: `classify` reads the decide function's source and follows every value derived
from the history it is given (prices, returns, volatilities, dates, picks) through the code.
A book is **discrete** only if no such value can reach the weights it returns: the weights may
depend on prices only through comparisons (an `if`, a `<`, a sort that picks names), never
through arithmetic. Then every weight is built from constants and counts (`len`), so it takes
a few rational levels whatever the prices are (1/6, 3/5, a twelfth per cohort).

The analysis is conservative, so a mistake can only make a discrete book continuous:
- every parameter of the decide function carries prices; a value computed from one does too
  (arithmetic, a call with it among the arguments, an element or slice of it, an attribute of
  it, a container holding it, a loop variable over it, a string formatted from it);
- what does not: `isinstance(...)`, a comparison or `not` (a bool), the key of a subscript or
  of `.get` (choosing between clean values is discrete), and `len(...)` of a collection of
  assets (a count); but the size of a collection filtered by a price comparison, a sum over
  it, and a counter grown under a price test (`if b.close > x: n += 1`) do carry prices;
- the closure's plain constants (int, float, str, bool, None, tuples of them) are known, and an
  `if` on one of them (`if cap is not None`) follows only the branch it takes;
- anything the analysis does not model (a nested function or class, `global`, `nonlocal`,
  writing an attribute, `yield`, `await`, a decide function whose source cannot be read)
  makes the book continuous.
The analysis is flow-insensitive (a name is tainted if any assignment to it anywhere is), which
again only errs towards continuous. Called functions are not read: a call's result is tainted
when any argument is, which holds because the only source of prices is the history argument;
the one gap is the size of a list a helper returns (xs_momentum's picks): it counts as a count.
Behind the analysis, `publish.state_label` refuses any weight that is not a fraction with a
denominator up to 120, so a rule that slips through still publishes no fine level.
"""

from __future__ import annotations

import ast
import inspect
import textwrap
from collections.abc import Callable, Mapping
from typing import Any

DISCRETE, CONTINUOUS = "discrete", "continuous"
PRICE_FIELDS = frozenset({"open", "high", "low", "close", "volume"})
CLEAN_CALLS = frozenset({"isinstance", "callable", "hasattr", "type"})
VIEW_METHODS = frozenset({"items", "keys", "values", "copy"})
MUTATORS = frozenset({"append", "extend", "update", "setdefault", "add", "insert"})
_CONST = (int, float, str, bool, type(None))


class Unsupported(Exception):
    """A construct the analysis does not model: the book is continuous."""


def _is_const(v: object) -> bool:
    return isinstance(v, _CONST) or (isinstance(v, tuple) and all(_is_const(x) for x in v))


def _source(fn: Callable[..., Any]) -> tuple[ast.FunctionDef, dict[str, Any]]:
    fn = inspect.unwrap(fn)
    tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    node = tree.body[0]
    if not isinstance(node, ast.FunctionDef):
        raise Unsupported("not a plain function")
    consts = {k: v for k, v in inspect.getclosurevars(fn).nonlocals.items() if _is_const(v)}
    return node, consts


class _Taint:
    def __init__(self, fn: ast.FunctionDef, consts: Mapping[str, Any]) -> None:
        self.fn, self.consts = fn, dict(consts)
        args = fn.args
        params = [*args.posonlyargs, *args.args, *args.kwonlyargs]
        params += [a for a in (args.vararg, args.kwarg) if a is not None]
        self.tainted: set[str] = {a.arg for a in params}
        self.filtered: set[str] = set()  # collections whose size counts price comparisons
        self.guard = 0  # depth of `if`/`while` tests that depend on prices
        self.returns: list[ast.expr | None] = []

    # --- expressions ---

    def expr(self, e: ast.expr | None, local: frozenset[str] = frozenset()) -> bool:
        if e is None or isinstance(e, ast.Constant):
            return False
        if isinstance(e, ast.Name):
            return e.id in self.tainted or e.id in local
        if isinstance(e, ast.Attribute):
            return e.attr in PRICE_FIELDS or self.expr(e.value, local)
        if isinstance(e, ast.Subscript):
            return self.expr(e.value, local)  # the key only chooses
        if isinstance(e, ast.Compare):
            for x in (e.left, *e.comparators):  # walk them for `:=` inside
                self.expr(x, local)
            return False  # a bool
        if isinstance(e, ast.Lambda):
            return self.expr(e.body, local)
        if isinstance(e, ast.UnaryOp):
            return False if isinstance(e.op, ast.Not) else self.expr(e.operand, local)
        if isinstance(e, ast.BinOp):
            return self.expr(e.left, local) or self.expr(e.right, local)
        if isinstance(e, ast.BoolOp):  # `a or b` returns an operand
            return any(self.expr(v, local) for v in e.values)
        if isinstance(e, ast.IfExp):
            return self.expr(e.body, local) or self.expr(e.orelse, local)
        if isinstance(e, (ast.Tuple, ast.List, ast.Set)):
            return any(self.expr(x, local) for x in e.elts)
        if isinstance(e, ast.Dict):
            return any(self.expr(v, local) for v in e.values)  # keys only choose
        if isinstance(e, ast.Starred):
            return self.expr(e.value, local)
        if isinstance(e, ast.JoinedStr):
            return any(self.expr(v, local) for v in e.values)
        if isinstance(e, ast.FormattedValue):
            return self.expr(e.value, local)
        if isinstance(e, ast.Call):
            return self.call(e, local)
        if isinstance(e, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            scope, filtered = self._comp(e, local)
            if isinstance(e, ast.DictComp):
                return filtered or self.expr(e.value, scope)
            return filtered or self.expr(e.elt, scope)
        if isinstance(e, ast.NamedExpr):
            t = self.expr(e.value, local)
            if t:
                self.tainted.add(e.target.id)
            return t
        if isinstance(e, ast.Slice):
            return False
        raise Unsupported(type(e).__name__)

    def _comp(
        self, e: ast.ListComp | ast.SetComp | ast.GeneratorExp | ast.DictComp, local: frozenset[str]
    ) -> tuple[frozenset[str], bool]:
        """The comprehension's scope (its targets tainted when their source is) and whether a
        price comparison filters it (then its size, and a sum over it, count prices)."""
        inner = set(local)
        filtered = False
        for g in e.generators:
            if self.expr(g.iter, frozenset(inner)):
                inner |= self._names(g.target)
            filtered = filtered or self.filtered_expr(g.iter, frozenset(inner))
            filtered = filtered or any(self.price_test(c, frozenset(inner)) for c in g.ifs)
        return frozenset(inner), filtered

    def price_test(self, cond: ast.expr, local: frozenset[str] = frozenset()) -> bool:
        """Whether a condition compares prices (a container's truthiness, `if bars`, and a
        count, `len(bars) >= 252`, do not)."""
        if isinstance(cond, ast.Name):
            return False
        if isinstance(cond, ast.Compare):
            return any(self.expr(x, local) for x in (cond.left, *cond.comparators))
        if isinstance(cond, ast.BoolOp):
            return any(self.price_test(v, local) for v in cond.values)
        if isinstance(cond, ast.UnaryOp) and isinstance(cond.op, ast.Not):
            return self.price_test(cond.operand, local)
        return self.expr(cond, local)

    def filtered_expr(self, e: ast.expr, local: frozenset[str] = frozenset()) -> bool:
        """Whether `e` is a collection whose size counts price comparisons."""
        if isinstance(e, ast.Name):
            return e.id in self.filtered
        if isinstance(e, ast.Subscript):
            return self.filtered_expr(e.value, local)
        if isinstance(e, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
            return self._comp(e, local)[1]
        if isinstance(e, ast.Call) and e.args:
            if isinstance(e.func, ast.Name) and e.func.id in (
                "sorted",
                "list",
                "set",
                "tuple",
                "reversed",
                "dict",
                "filter",
            ):
                return any(self.filtered_expr(a, local) for a in e.args) or (
                    e.func.id == "filter")  # fmt: skip
            if isinstance(e.func, ast.Attribute) and e.func.attr in VIEW_METHODS:
                return self.filtered_expr(e.func.value, local)
        return False

    def call(self, e: ast.Call, local: frozenset[str]) -> bool:
        args = [*e.args, *(k.value for k in e.keywords)]
        f = e.func
        if isinstance(f, ast.Name) and f.id == "len" and "len" not in self.tainted:
            return any(self.filtered_expr(a, local) for a in e.args)
        if isinstance(f, ast.Name) and f.id in CLEAN_CALLS and f.id not in self.tainted:
            return False
        if isinstance(f, ast.Attribute):
            recv = self.expr(f.value, local)
            if f.attr == "get":
                return recv or (len(e.args) > 1 and self.expr(e.args[1], local))
            if f.attr in VIEW_METHODS:
                return recv
            if f.attr in MUTATORS:
                keyed = f.attr in ("setdefault", "insert")  # the first argument only places
                value = any(self.expr(a, local) for a in (args[1:] if keyed else args))
                base = self._base(f.value)
                if value and base is not None:
                    self.tainted.add(base)
                if base is not None and (self.guard or any(self.filtered_expr(a, local)
                                                           for a in args)):  # fmt: skip
                    self.filtered.add(base)
                return recv or value
            return recv or any(self.expr(a, local) for a in args)
        if isinstance(f, ast.Lambda):
            raise Unsupported("a lambda called in place")
        return self.expr(f, local) or any(self.expr(a, local) for a in args)

    # --- statements ---

    def _names(self, target: ast.expr) -> set[str]:
        if isinstance(target, ast.Name):
            return {target.id}
        if isinstance(target, (ast.Tuple, ast.List)):
            return {n for t in target.elts for n in self._names(t)}
        if isinstance(target, ast.Starred):
            return self._names(target.value)
        if isinstance(target, ast.Subscript):
            base = self._base(target)
            return {base} if base else set()
        raise Unsupported(f"assignment to {type(target).__name__}")

    def _base(self, e: ast.expr) -> str | None:
        while isinstance(e, ast.Subscript):
            e = e.value
        return e.id if isinstance(e, ast.Name) else None

    def assign(
        self, targets: list[ast.expr], tainted: bool, filtered: bool = False, grows: bool = False
    ) -> None:
        """`grows`: the value builds on the target itself (`n += 1`, `n = n + 1`): under a price
        test that counts price comparisons, so it carries prices."""
        for t in targets:
            names = self._names(t)
            if tainted or (grows and self.guard):
                self.tainted |= names
            if filtered or (self.guard and isinstance(t, ast.Subscript)):
                self.filtered |= names

    def _taken(self, test: ast.expr) -> bool | None:
        """The branch an `if` on a closure constant takes (None: unknown, walk both)."""
        if isinstance(test, ast.Name) and test.id in self.consts:
            return bool(self.consts[test.id])
        if (
            isinstance(test, ast.Compare) and isinstance(test.left, ast.Name)
            and test.left.id in self.consts and len(test.ops) == 1
            and isinstance(test.comparators[0], ast.Constant)
            and test.comparators[0].value is None
            and isinstance(test.ops[0], (ast.Is, ast.IsNot))
        ):  # fmt: skip
            is_none = self.consts[test.left.id] is None
            return is_none if isinstance(test.ops[0], ast.Is) else not is_none
        return None

    def _guarded(self, test: ast.expr, stmts: list[ast.stmt]) -> None:
        self.expr(test)
        price = self.price_test(test)
        self.guard += price
        try:
            self.body(stmts)
        finally:
            self.guard -= price

    def body(self, stmts: list[ast.stmt]) -> None:
        for s in stmts:
            self.stmt(s)

    def stmt(self, s: ast.stmt) -> None:
        if isinstance(s, ast.Assign):
            own = {n.id for t in s.targets for n in ast.walk(t) if isinstance(n, ast.Name)}
            grows = any(isinstance(n, ast.Name) and n.id in own for n in ast.walk(s.value))
            self.assign(s.targets, self.expr(s.value), self.filtered_expr(s.value), grows)
        elif isinstance(s, ast.AnnAssign):
            if s.value is not None:
                self.assign([s.target], self.expr(s.value), self.filtered_expr(s.value))
        elif isinstance(s, ast.AugAssign):
            self.assign([s.target], self.expr(s.value) or self.expr(s.target), grows=True)
        elif isinstance(s, ast.Expr):
            self.expr(s.value)
        elif isinstance(s, ast.Return):
            self.returns.append(s.value)
            self.expr(s.value)
        elif isinstance(s, (ast.For, ast.AsyncFor)):
            if isinstance(s, ast.AsyncFor):
                raise Unsupported("async for")
            self.assign([s.target], self.expr(s.iter))
            self.body(s.body)
            self.body(s.orelse)
        elif isinstance(s, ast.While):
            self._guarded(s.test, s.body + s.orelse)
        elif isinstance(s, ast.If):
            taken = self._taken(s.test)
            if taken is None:
                self._guarded(s.test, s.body + s.orelse)
            else:
                self.body(s.body if taken else s.orelse)
        elif isinstance(s, ast.Try):
            self.body(s.body)
            for h in s.handlers:
                self.body(h.body)
            self.body(s.orelse)
            self.body(s.finalbody)
        elif isinstance(s, ast.With):
            for item in s.items:
                t = self.expr(item.context_expr)
                if item.optional_vars is not None:
                    self.assign([item.optional_vars], t)
            self.body(s.body)
        elif isinstance(s, (ast.Pass, ast.Break, ast.Continue, ast.Assert, ast.Raise)):
            pass
        else:
            raise Unsupported(type(s).__name__)

    def run(self) -> bool:
        """Whether the returned weights can carry prices (fixed point over the body)."""
        for node in ast.walk(self.fn):
            if node is not self.fn and isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                    ast.ClassDef,
                    ast.Global,
                    ast.Nonlocal,
                    ast.Yield,
                    ast.YieldFrom,
                    ast.Await,
                ),  # fmt: skip
            ):
                raise Unsupported(type(node).__name__)
            if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store):
                raise Unsupported("writes an attribute")
        while True:
            before = (set(self.tainted), set(self.filtered))
            self.returns = []
            self.body(self.fn.body)
            if (self.tainted, self.filtered) == before:
                break
        if not self.returns:
            return True
        for r in self.returns:
            weights = r.elts[0] if isinstance(r, ast.Tuple) and r.elts else r
            if weights is None or self.expr(weights):
                return True
        return False


def classify(decide: Callable[..., Any]) -> str:
    """DISCRETE if no value derived from the history can reach the returned weights, else
    CONTINUOUS (also when the code cannot be read or uses a construct not modelled)."""
    try:
        node, consts = _source(decide)
        return CONTINUOUS if _Taint(node, consts).run() else DISCRETE
    except (Unsupported, OSError, TypeError, SyntaxError):
        return CONTINUOUS
