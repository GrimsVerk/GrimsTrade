"""Tests run offline: any non-loopback socket connection fails the test.

Opt one test out with @pytest.mark.allow_network.

Each test module also starts from the live universe: research code (research/lib) registers
extra symbols in the in-process `grimstrade.data.UNIVERSE` when imported, and without the reset
below that registration leaked into every later test module, so the runner tests fetched 33
symbols instead of six (main red since 2026-11-26).

Every session also runs under the open audit for restricted sources (research/lib/p8audit.py;
p8-audit-ci, widened by restricted-audit-2): a test that opens or lists a P8-origin path without
GRIMSTRADE_P8_REPRODUCE naming a gate allowed for it, a P0 or P10 path without
GRIMSTRADE_P0_REPRODUCE or GRIMSTRADE_P10_REPRODUCE naming a record allowed for it, or any P2 row
file or key file (no flag opens those) fails, even when the code swallows the error. CI
included (it has no cache: the hook then watches only the `<P8` placeholder paths and the roots
a test adds).
"""

import contextlib
import functools
import hashlib
import importlib.util
import os
import socket
import subprocess
import sys
from collections.abc import Callable, Iterator, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType

import pytest

from grimstrade import data, gym, ledger

# Taken when conftest loads, before any test module is collected (and so before any test
# module can import research code).
_LIVE_UNIVERSE = dict(data.UNIVERSE)
_RESEARCH = str(Path(__file__).resolve().parents[1] / "research") + os.sep

_LOOPBACK = frozenset({"127.0.0.1", "::1", "localhost"})


def _load_p8audit() -> ModuleType:
    """research/lib/p8audit.py, kept out of sys.modules: `_forget_research` cannot unload it and a
    test's own import of p8audit gets a separate copy, while this one holds the installed hook."""
    spec = importlib.util.spec_from_file_location(
        "_conftest_p8audit", Path(__file__).resolve().parents[1] / "research" / "lib" / "p8audit.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Installed when conftest loads, before any test module is collected or imports research code.
P8AUDIT = _load_p8audit()
P8AUDIT.install()


@pytest.fixture(autouse=True)
def p8_open_audit() -> Iterator[None]:
    """Fail the test if the open-audit hook refused a restricted path during it, even if the code
    under test caught the error (p8-audit-ci, restricted-audit-2)."""
    n = len(P8AUDIT.refused)
    yield
    new = list(P8AUDIT.refused[n:])
    if new:
        del P8AUDIT.refused[n:]
        pytest.fail(
            "opened restricted paths (P8, P0, P10, P2 or key files) without a reproduction flag "
            "that allows them (p8-audit-ci, restricted-audit-2): " + "; ".join(new),
            pytrace=False,
        )


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Refusals outside every test's window (collection, a module- or session-scoped fixture) that
    the code swallowed: the per-test check never saw them, so the session fails on them."""
    if P8AUDIT.refused and session.exitstatus == 0:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED


def pytest_terminal_summary(terminalreporter: pytest.TerminalReporter) -> None:
    if P8AUDIT.refused:
        terminalreporter.write_line(
            "open audit: restricted paths opened outside any test (collection or a module or "
            "session fixture), without a flag that allows them: " + "; ".join(P8AUDIT.refused),
            red=True,
        )


@pytest.fixture
def p8audit() -> ModuleType:
    """The installed open-audit module (for tests of the hook itself)."""
    return P8AUDIT


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "allow_network: permit real outbound connections in this test "
        "(exempts it from the offline guarantee in AGENTS.md)",
    )


def _is_loopback(address: object) -> bool:
    # AF_UNIX addresses are plain strings (a filesystem path) and never leave
    # the machine; AF_INET/AF_INET6 are (host, port, ...) tuples.
    if isinstance(address, str):
        return True
    if isinstance(address, tuple) and address:
        return str(address[0]) in _LOOPBACK
    return False


@pytest.fixture(autouse=True)
def no_network(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    if request.node.get_closest_marker("allow_network"):
        yield
        return

    real_connect = socket.socket.connect
    real_connect_ex = socket.socket.connect_ex

    def guard(self: socket.socket, address: object) -> object:
        if _is_loopback(address):
            return real_connect(self, address)  # type: ignore[arg-type]
        raise RuntimeError(
            f"Tests must not touch the network (see AGENTS.md): {address!r}. "
            "Mock the boundary, or mark the test @pytest.mark.allow_network "
            "if it genuinely must reach out."
        )

    def guard_ex(self: socket.socket, address: object) -> object:
        if _is_loopback(address):
            return real_connect_ex(self, address)  # type: ignore[arg-type]
        raise RuntimeError(f"Tests must not touch the network (see AGENTS.md): {address!r}.")

    # connect_ex too: it is the same call with an errno return instead of an
    # exception, and patching only `connect` left an open door.
    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(socket.socket, "connect_ex", guard_ex)
    yield


def _forget_research() -> None:
    """Put back the live universe and unload every module loaded from research/, so the next
    import of a research module runs (and registers its symbols) again."""
    data.UNIVERSE.clear()
    data.UNIVERSE.update(_LIVE_UNIVERSE)
    for name, mod in list(sys.modules.items()):
        path = getattr(mod, "__file__", None)
        if isinstance(path, str) and os.path.realpath(path).startswith(_RESEARCH):
            del sys.modules[name]


@pytest.fixture(autouse=True, scope="module")
def live_universe() -> Iterator[None]:
    """What one test module's research imports register stays inside that module."""
    _forget_research()
    yield
    _forget_research()


def _research_state(repo: Path) -> tuple[str, str]:
    """Everything `ledger._visible_research(repo)` reads, as a digest: the bytes of its three
    working-tree files (or their absence) and every ref under `ledger._RESEARCH_REFS` with the
    object it points at. Git objects never change under their ids, so equal digests mean equal
    inputs."""
    h = hashlib.sha256()
    for rel in (ledger.RESEARCH_TRIES, ledger.RESEARCH_REGISTER, ledger.RESEARCH_IDEAS):
        path = repo / rel
        h.update(rel.encode() + b"\0")
        h.update(path.read_bytes() if path.exists() else b"\0absent\0")
    try:
        refs = subprocess.run(
            [*ledger._GIT, "for-each-ref", "--format=%(refname) %(objectname) %(symref)",
             *ledger._RESEARCH_REFS],
            cwd=repo, check=True, capture_output=True,
        ).stdout  # fmt: skip
    except (subprocess.CalledProcessError, FileNotFoundError):
        refs = b"\0no git\0"
    h.update(refs)
    return str(repo.resolve()), h.hexdigest()


@contextlib.contextmanager
def parse_once() -> Iterator[None]:
    """While the block runs, `ledger._visible_research` parses each distinct line and applies each
    distinct row once (ci-speed-3). One reading of this checkout parses about 565 versions of
    `research/tries.md` (3.3 million table lines, almost all repeats of a few thousand) and spent
    most of its 24 s there, not in git. Same result, by construction:

    - `_cells` and `_is_separator` are pure functions of their argument: each line's cells are
      split once and shared (`_table_rows`, their only caller, never changes them).
    - `opaque_variant` is a pure function of (variant, stage): computed once per pair.
    - `_variant_rows`'s rows go to `_visible_research`, which sets `out[key]` from a row only while
      it is None. A later row equal in every cell to an earlier one has the same key and Sharpe,
      and its key is already placed: it changes nothing, so it is dropped. Order is kept (first
      occurrence), so the keys come out in the same order.
    Everything else, every git read and every text, is `ledger`'s own code."""
    cells: dict[str, list[str]] = {}
    separator: dict[tuple[str, ...], bool] = {}
    real_cells, real_sep, real_rows = ledger._cells, ledger._is_separator, ledger._variant_rows

    def split(line: str) -> list[str]:
        got = cells.get(line)
        if got is None:
            got = cells[line] = real_cells(line)
        return got

    def is_separator(c: list[str]) -> bool:
        key = tuple(c)
        got = separator.get(key)
        if got is None:
            got = separator[key] = real_sep(c)
        return got

    def rows(repo: Path) -> list[dict[str, str]]:
        seen: set[tuple[tuple[str, str], ...]] = set()
        out = []
        for r in real_rows(repo):
            key = tuple(r.items())
            if key not in seen:
                seen.add(key)
                out.append(r)
        return out

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(ledger, "_cells", split)
        mp.setattr(ledger, "_is_separator", is_separator)
        mp.setattr(ledger, "opaque_variant", functools.cache(ledger.opaque_variant))
        mp.setattr(ledger, "_variant_rows", rows)
        yield


def memo_research(
    real: Callable[[Path], dict[ledger.Key, float | None]],
) -> Callable[[Path], dict[ledger.Key, float | None]]:
    """`real` (`ledger._visible_research`), computed once per distinct input state
    (`_research_state`) and handed out as a fresh copy each time. A daily run asks for it nine
    times (record, scoreboard, backtest, weekly) on the same, unchanged repo (ci-speed-1). The one
    reading runs under `parse_once` (ci-speed-3)."""
    seen: dict[tuple[str, str], dict[ledger.Key, float | None]] = {}

    def visible(repo: Path) -> dict[ledger.Key, float | None]:
        state = _research_state(repo)
        if state not in seen:
            with parse_once():
                seen[state] = real(repo)
        return dict(seen[state])

    return visible


# The session's memos, one per patched function (keyed by it, in case a module replaced it).
_MEMOS: dict[tuple[str, object], Callable[..., object]] = {}


@pytest.fixture(scope="module")
def research_memo() -> Iterator[None]:
    """Opt-in (`pytestmark = pytest.mark.usefixtures("research_memo")`) for modules whose tests
    run the daily job on this checkout: the research tally of the repo is read once per input
    state instead of nine times per run. Same values: a changed file or ref is read afresh. One
    memo for the whole session (ci-speed-2: the opted-in modules share it), patched in only while
    an opted-in module runs."""
    real = ledger._visible_research
    memo = _MEMOS.setdefault(("research", real), memo_research(real))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(ledger, "_visible_research", memo)
        yield


_Backtest = Callable[..., list[gym.Decision]]
# (last day, the bars visible at its decision time per symbol, the decisions from the start)
_Replayed = tuple[date, dict[str, tuple[data.Bar, ...]], list[gym.Decision]]


def memo_backtest(real: _Backtest) -> _Backtest:
    """`real` (`gym.backtest`) with its decisions reused where they cannot differ (ci-speed-2).

    `gym.backtest(strategy, history, start, end, universe)` makes one decision per day `d` from
    `strategy(visible_history(history, t_d, universe))`, `t_d` = `d` at `gym.DECIDE_AT`, and the
    strategies are pure functions of that history. So a decision made before is valid again for
    the same strategy, start, asset classes and clock constants on every day up to `e` whenever
    both histories show the same bars at `t_e`: what is visible at an earlier `t_d` is those
    bars filtered by their close time, in the same order. The memo checks exactly that (bar for
    bar, at the last shared day), reuses the shared days and computes the rest with `real`. Any
    other change (an earlier bar moved, a new symbol, another strategy or start) computes afresh.
    Each caller gets its own copies."""
    seen: dict[tuple[object, ...], list[_Replayed]] = {}

    def t_of(d: date) -> datetime:
        return datetime.combine(d, gym.DECIDE_AT, tzinfo=UTC)

    def copies(ds: Sequence[gym.Decision]) -> list[gym.Decision]:
        return [gym.Decision(x.time, dict(x.weights)) for x in ds]

    def backtest(
        strategy: gym.Strategy,
        history: data.History,
        start: date,
        end: date,
        universe: data.Universe | None = None,
    ) -> list[gym.Decision]:
        if end < start:  # nothing to decide; `real` asks no asset class then (review of #548)
            return real(strategy, history, start, end, universe)
        u = data.UNIVERSE if universe is None else universe
        classes = tuple(sorted((s, u[s]) for s in history))
        key = (strategy, start, classes, gym.DECIDE_AT, data.ETF_CLOSE_UTC)
        reused: list[gym.Decision] = []
        for until, shown, decided in seen.get(key, []):
            upto = min(until, end)
            n = (upto - start).days + 1
            if n <= len(reused):  # no more days than already found
                continue
            t = t_of(upto)
            if all(
                tuple(data.visible(history[s], c, t)) == tuple(data.visible(shown[s], c, t))
                for s, c in classes
            ):
                reused = decided[:n]
        rest_from = start + timedelta(days=len(reused))
        rest = real(strategy, history, rest_from, end, universe) if rest_from <= end else []
        out = reused + rest
        if end >= start:
            t = t_of(end)
            shown_now = {s: tuple(data.visible(history[s], c, t)) for s, c in classes}
            seen.setdefault(key, []).append((end, shown_now, copies(out)))
        return copies(out)

    return backtest


@pytest.fixture(scope="module")
def backtest_memo() -> Iterator[None]:
    """Opt-in (as `research_memo`) for modules whose daily runs replay the live strategies on
    synthetic records that share their early bars (the public-mode switch day renders the
    backtest page): `gym.backtest` through `memo_backtest`, one memo for the whole session, so
    the private-mode modules share it. Patched only while the opted-in module runs."""
    real = gym.backtest
    memo = _MEMOS.setdefault(("backtest", real), memo_backtest(real))
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(gym, "backtest", memo)
        yield
