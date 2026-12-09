"""p8-audit-ci: a permanent open audit for P8-origin paths (DECISIONS 2026-12-09).

`snaps.p8_guard` refuses a P8-origin read at the reader that calls it. This module is the
backstop for readers that forget to: a `sys.addaudithook` hook that fires on every `open`,
`os.listdir` and `os.scandir` and raises `P8AuditError` when the path is P8-origin (the same
test as the guard: `snaps.p8_origin`) and `GRIMSTRADE_P8_REPRODUCE` names no gate allowed for
it (`snaps.p8_allowed`). Every refusal is also recorded in `refused`, so a caller that swallows
the error still fails the test (tests/conftest.py checks the record after each test).

Where it runs:
- every pytest session, CI included (tests/conftest.py installs it);
- a lane script run under it: `uv run python -I research/lib/p8audit.py <script.py> [args]`,
  `... p8audit.py -m <module> [args]` or `... p8audit.py -c <code> [args]`; a run that refused
  anything exits 3, even when the script caught the error.
The daily runner never imports it (nothing in src/ imports research/lib).

Cost: an audit hook cannot be removed, so the check is cheap. Only paths under the cache root
(`local.toml`, as given and resolved) are tested, by a string-prefix test on the absolute,
normalised path; a path holding the `<P8` placeholder (what `snaps.p8path` leaves without the
private registry, e.g. in CI) is tested wherever it is. Everything else returns at once.

Messages never name a private folder, a series or the machine: raw P8 copies show as
`<P8 copies>`, a built file by its file name only.
"""

from __future__ import annotations

import contextlib
import importlib.util
import os
import runpy
import sys
import threading
from collections.abc import Iterable, Iterator
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent
EVENTS = frozenset(("open", "os.listdir", "os.scandir"))
PLACEHOLDER = "<P8"


class P8AuditError(RuntimeError):
    """A P8-origin path was opened or listed outside a reproduction (the open-audit hook)."""


refused: list[str] = []  # one line per refusal, private names redacted
_roots: tuple[str, ...] = ()
_installed = False
_local = threading.local()
_snaps: ModuleType | None = None


def _load_snaps() -> ModuleType:
    """research/lib/snaps.py as a private module (not in sys.modules): the hook keeps its own copy,
    so tests that reload or patch `snaps` do not change what the hook checks."""
    spec = importlib.util.spec_from_file_location("_p8audit_snaps", HERE / "snaps.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _cache_roots() -> list[Path]:
    """The cache root from local.toml, or none (CI, another machine)."""
    try:
        from grimstrade.cache import LOCAL_CONFIG, cache_root

        return [cache_root()] if LOCAL_CONFIG.exists() else []
    except (SystemExit, KeyError, OSError, ValueError):
        return []


def _prefixes(roots: Iterable[Path]) -> tuple[str, ...]:
    out: list[str] = []
    for r in roots:
        for p in (os.path.normpath(os.path.abspath(r)), os.path.realpath(r)):
            p = p.rstrip(os.sep) + os.sep
            if p not in out:
                out.append(p)
    return tuple(out)


def _redact(rel: str, why: str) -> str:
    """`rel` without any private name or machine path: raw P8 copies show as `<P8 copies>` (the
    folders above them may name a private source or the machine); a draw or design built from P8
    data shows its file name only. The traceback names the reader."""
    if why == "raw":
        return "<P8 copies>"
    parts = Path(rel).parts
    return parts[-1] if parts else rel


_UP, _DOT, _DOUBLE = os.sep + "..", os.sep + "." + os.sep, os.sep + os.sep


def _under(s: str) -> str | None:
    """`s` (absolute) relative to the watched root it lies under, normalised; None if none."""
    if not s.startswith(_roots):
        return None
    s = os.path.normpath(s)
    return next((s[len(r) :] for r in _roots if s.startswith(r)), None)


def check(path: object) -> None:
    """Raise `P8AuditError` if `path` (as an audited call got it) is a P8-origin path under a
    watched root, or holds the `<P8` placeholder in a path with a folder, and the reproduction
    flag names no gate allowed for it. Anything else (an fd, a path elsewhere) returns at once."""
    if path is None or isinstance(path, int):
        return
    try:
        raw = os.fspath(path)  # type: ignore[call-overload]
    except TypeError:
        return
    s = os.fsdecode(raw) if isinstance(raw, bytes) else raw
    # A bare name may be relative to a `dir_fd` the event does not carry (shutil.rmtree, os.fwalk
    # walk that way): it is taken relative to the working directory, and the placeholder test
    # skips it (pytest's clean-up of a test's own `<P8>` folder).
    placeholder = PLACEHOLDER in s and os.sep in s
    if not s.startswith(os.sep):
        s = os.path.join(os.getcwd(), s)
    if _UP in s or _DOT in s or _DOUBLE in s:  # `x/../cache/...` may lead into the root
        s = os.path.normpath(s)
    rel = _under(s)
    inside = rel is not None
    if rel is None:
        if not placeholder:
            return
        rel = os.path.normpath(s)
    snaps = _snaps
    assert snaps is not None
    why = snaps.p8_origin(rel)
    if why is None and inside:
        # A symlink inside the root (to a P8 folder or a P8-built file) is tested by its target.
        # Only paths under the root pay for `realpath`; a link from outside the root into it is
        # not followed (the cache holds no links).
        real = os.path.realpath(s)
        if real != s and (r := _under(real)) is not None and (why := snaps.p8_origin(r)):
            rel = r
    if why is None:
        return
    named = snaps.p8_reproduce()
    allowed = snaps.p8_allowed(why)
    if named & allowed:
        return
    shown = _redact(rel, why)
    refused.append(f"{shown} ({'raw P8 copies' if why == 'raw' else 'built from ' + why})")
    need = f"name {why}" if why != "raw" else "name the gate being re-run"
    raise P8AuditError(
        f"open-audit (p8-audit-ci): P8-origin path {shown} opened outside a reproduction; a "
        f"reader skipped snaps.p8_guard, or the run is not a reproduction. Set "
        f"{snaps.P8_REPRODUCE_ENV} to {need} only to re-run that gate and check its recorded "
        "number."
    )


def _hook(event: str, args: tuple[object, ...]) -> None:
    if event not in EVENTS or not args or getattr(_local, "busy", False):
        return
    _local.busy = True
    try:
        check(args[0])
    finally:
        _local.busy = False


def install(roots: Iterable[Path] | None = None) -> None:
    """Install the hook once per process (later calls only add roots). `roots`: the folders to
    watch; default the cache root from local.toml (none without one)."""
    global _installed, _roots, _snaps
    if _snaps is None:
        _snaps = _load_snaps()
        _snaps._p8_dir_names()  # read the private registry now, never inside the hook
        _snaps._p8_ids()
    _roots = tuple(dict.fromkeys(_roots + _prefixes(_cache_roots() if roots is None else roots)))
    if not _installed:
        sys.addaudithook(_hook)
        _installed = True


@contextlib.contextmanager
def watching(root: Path) -> Iterator[None]:
    """Also watch `root` while the block runs (a test's synthetic cache root)."""
    global _roots
    before = _roots
    _roots = tuple(dict.fromkeys(_roots + _prefixes([root])))
    try:
        yield
    finally:
        _roots = before


@contextlib.contextmanager
def expected() -> Iterator[list[str]]:
    """Refusals inside the block are expected (a test of the hook itself): they are handed to the
    caller and taken off the record the per-test check reads."""
    n = len(refused)
    got: list[str] = []
    try:
        yield got
    finally:
        got.extend(refused[n:])
        del refused[n:]


def _start(argv: list[str]) -> None:
    if argv[0] in ("-m", "-c"):
        if len(argv) < 2:
            raise SystemExit(f"p8audit: {argv[0]} needs an argument")
        sys.path.insert(0, os.getcwd())
        if argv[0] == "-m":
            sys.argv = argv[1:]
            runpy.run_module(argv[1], run_name="__main__", alter_sys=True)
        else:
            sys.argv = ["-c", *argv[2:]]
            exec(compile(argv[1], "<string>", "exec"), {"__name__": "__main__"})
    else:
        sys.argv = argv
        sys.path.insert(0, str(Path(argv[0]).resolve().parent))
        runpy.run_path(argv[0], run_name="__main__")


def run(argv: list[str]) -> None:
    """Run a script (`path.py args...`), a module (`-m name args...`) or a command
    (`-c code args...`) as __main__ under the hook, as `python` would. A run that refused a P8
    path exits non-zero even when the script caught the error."""
    if not argv:
        raise SystemExit(__doc__)
    install()
    try:
        _start(argv)
    except SystemExit as e:
        if refused and not e.code:
            raise SystemExit(3) from e
        raise
    finally:
        if refused:
            print(f"p8audit: {len(refused)} P8-origin path(s) refused: " + "; ".join(refused),
                  file=sys.stderr)  # fmt: skip
    if refused:
        raise SystemExit(3)


if __name__ == "__main__":
    run(sys.argv[1:])
