"""Which price source a book reads (private mode; CoS ruling 2026-12-08 23:50 UTC,
private-publish-4).

In private mode a book that reads or holds an instrument priced by private data source P2 (the
licensed feed) publishes its commitment line only: no state label, no performance figure. Only a
book of open exchange data (coins) and cash keeps its label and its monthly returns. The split
is not a list of books and not a reading of the rule's shape (`rulekind`): it is what the book's
code actually touches, measured on every decision.

- `p2_symbols(table)`: the instruments the run prices from anything but an open exchange (in
  private mode every ETF: its bars and its distributions come from P2).
- `decide(strategy, history, p2)`: the strategy's decision and the set of P2 instruments it
  read. The history it gets is a `ReadLog`, a mapping that answers exactly as the plain one but
  notes every P2 key touched: a subscript, `get`, `in`, and any walk over the keys (`for`,
  `keys`, `items`, `values`, `len`, a copy, `sorted`...), which counts as reading every P2
  instrument present (the walk shows which exist). Helper functions and indirect reads go
  through the same object, so they are seen too. While the strategy runs, an audit hook also
  notes anything that could reach prices around the mapping (a file opened that is not code, a
  socket, a subprocess, a frame or garbage-collector walk): that counts as a P2 read
  (`OUTSIDE`). A book with no such read is run a second time on a history that holds only the
  open instruments, and must decide exactly the same; otherwise it counts as a P2 read too.
- `p2_priced(read, weights, p2)`: whether the decision is P2-priced: it read a P2 instrument
  or holds one (a buy-and-hold ETF yardstick reads nothing but is priced by P2).

Once a book has published one commitment-only line it stays commitment-only (`publish.
private_books`): the first P2 read happens at a point reached through open data only, so the
switch itself says nothing about a P2 price.

What this cannot see (stated, not hidden): a strategy written to evade it, e.g. one that digs
into the mapping's own attributes or reads module state other code filled (a deliberate code
change; `tests/test_pricesource.py` checks that no live strategy imports anything that holds
records or fetches data).
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from pathlib import PurePath
from typing import Any

from grimstrade.data import Bar, History

OUTSIDE = "<read outside the history>"  # a P2 read the mapping cannot attribute to a symbol
DIFFERS = "<decides differently without the P2 instruments>"

Decision = tuple[dict[str, float], str]


def p2_symbols(
    table: Mapping[str, Sequence[tuple[Any, str]]],
    open_sources: Iterable[Any],
    extra: Iterable[str] = (),
) -> frozenset[str]:
    """The symbols whose prices come from anything but an open source in `table` (symbol ->
    [(source, ticker)]), plus `extra` (instruments whose distributions come from P2)."""
    allowed = tuple(open_sources)
    paid = {s for s, srcs in table.items() if any(src not in allowed for src, _ in srcs)}
    return frozenset(paid | set(extra))


class ReadLog(Mapping[str, Sequence[Bar]]):
    """A read-only view of a history that notes which watched (P2) symbols were touched."""

    def __init__(self, inner: History, watch: frozenset[str], read: set[str]) -> None:
        self._inner, self._watch, self._read = inner, watch, read

    def _walk(self) -> None:
        self._read.update(s for s in self._inner if s in self._watch)

    def __getitem__(self, key: str) -> Sequence[Bar]:
        if key in self._watch:
            self._read.add(key)
        return self._inner[key]

    def __contains__(self, key: object) -> bool:
        if isinstance(key, str) and key in self._watch:
            self._read.add(key)
        return key in self._inner

    def __iter__(self) -> Iterator[str]:
        self._walk()
        return iter(self._inner)

    def __len__(self) -> int:
        self._walk()
        return len(self._inner)

    def __repr__(self) -> str:
        self._walk()
        return repr(dict(self._inner))


# --- the audit hook: reads around the mapping ---

_CODE = frozenset({".py", ".pyc", ".pyi", ".so", ".pyd", ".pth"})
_EVENTS = (
    "socket.", "subprocess.", "os.system", "os.exec", "os.posix_spawn", "os.spawn",
    "os.listdir", "os.scandir", "glob.glob", "shutil.", "urllib.", "http.client.",
    "sys._getframe", "sys._current_frames", "gc.get_objects", "gc.get_referrers",
    "gc.get_referents", "ctypes.", "sqlite3.", "mmap.",
)  # fmt: skip
_CURRENT: list[set[str]] = []  # the read set of the strategy running now (innermost last)
_INSTALLED = False


def _hook(event: str, args: tuple[Any, ...]) -> None:
    if not _CURRENT:
        return
    if event == "open":
        path = args[0] if args else None
        if isinstance(path, (str, bytes)) or hasattr(path, "__fspath__"):
            name = path.decode() if isinstance(path, bytes) else str(path)
            if PurePath(name).suffix in _CODE:
                return
        _CURRENT[-1].add(OUTSIDE)
    elif event.startswith(_EVENTS):
        _CURRENT[-1].add(OUTSIDE)


def _install() -> None:
    global _INSTALLED
    if not _INSTALLED:  # an audit hook cannot be removed; it does nothing outside `decide`
        sys.addaudithook(_hook)
        _INSTALLED = True


def _run(strategy: Callable[[History], Decision], view: History, read: set[str]) -> Decision:
    _install()
    _CURRENT.append(read)
    try:
        return strategy(view)
    finally:
        _CURRENT.pop()


def decide(
    strategy: Callable[[History], Decision], history: History, p2: frozenset[str]
) -> tuple[dict[str, float], str, frozenset[str]]:
    """(weights, reason, the P2 instruments read) for one decision on `history`. The weights
    and reason are the strategy's answer on the full history, as without this module."""
    read: set[str] = set()
    weights, reason = _run(strategy, ReadLog(history, p2, read), read)
    if not read:  # the same answer without the P2 instruments, or it read them somehow
        open_only = {s: b for s, b in history.items() if s not in p2}
        again: set[str] = set()
        try:
            same = _run(strategy, ReadLog(open_only, p2, again), again) == (weights, reason)
        except Exception:  # noqa: BLE001 - it needed something that is not there
            same = False
        if not same or again:
            read.add(DIFFERS)
    return weights, reason, frozenset(read)


def p2_priced(read: Iterable[str], weights: Mapping[str, float], p2: frozenset[str]) -> bool:
    """Whether a decision is P2-priced: it read a P2 instrument (or around the history), or it
    holds one."""
    return bool(set(read)) or any(w > 0 and s in p2 for s, w in weights.items())
