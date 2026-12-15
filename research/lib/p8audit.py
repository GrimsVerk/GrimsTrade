"""The open audit for restricted sources (p8-audit-ci; widened to P0, P2 and the key files by
restricted-audit-2, DECISIONS 2026-12-09; P10 by the CoS ruling of 2026-12-09 23:20 UTC).

`snaps.p8_guard` refuses a P8-origin read at the reader that calls it. This module is the
backstop for every restricted source whose rule code can enforce: a `sys.addaudithook` hook that
fires on every `open`, `os.listdir` and `os.scandir` and raises when the path is of a restricted
origin and no reproduction flag allows it. One table, `SOURCES`, says per source which flag (if
any) may open it and for which records; the origin of a path comes from `ORIGINS` (folders under
the cache root), `snaps.p8_origin` (P8) and a few absolute paths (`install`):

- P8 (retired, reproduction only): `GRIMSTRADE_P8_REPRODUCE` naming a gate allowed for the
  path (`snaps.p8_allowed`), as before.
- P0 (held, frozen, reproduction only): the held copy `<cache root>/p0-held/`, the in-place
  folders its manifest marks "held in place", and a worktree's old `research/data/{bars,adj}/`
  open only when `GRIMSTRADE_P0_REPRODUCE` names a gate or replication run before the ruling or a
  lane that read the held versions (`snaps.P0_RECORDS`, `P0_LANES`), and lanes' P0-built outputs
  moved aside into a `p0-held-<date>/` folder (gate-power-4's, #570) the same way; what the daily
  runner wrote
  (the ETF and index bars, rates and revisions of a trail copy, the intraday ETF hours and their
  archives, the ETF hours and revisions log the desktop store's first run copied from them) opens
  only for a replay or reconciliation of that run (`snaps.P0_RUNNER_RECORDS`).
  A name opens every path of its kind: the flag is not bound to one gate's files or version.
- P10 (held, frozen, reproduction only): its snapshot folders and its lane sub-folders (private
  registry `[P10]`); `GRIMSTRADE_P10_REPRODUCE` naming a record that read P10 before its ruling
  (`snaps.P10_RECORDS`).
- P2 (plain code only; no agent reads P2 rows): its row folder (private registry `[P2]
  minute_base`), the desktop's private ledger, the table built from P2 rows, copies whose writer
  is not established and every file of the desktop's hourly store outside its origin table
  (`DESKTOP_STORE_TABLE`: coin series, run log and coin revisions log open, ETF hours and a
  runner revisions log P0 (no longer seeded since desktop-seed-coin-only-1), anything else P2;
  CoS ruling 2026-12-10); no flag at all.
- Key files (the market-data key, its endpoint config, the private-mode salt; local.toml
  `[marketdata]`, `[private]`, `~/.config/grimstrade/`, and the key material rescued with the
  GitHub cache entries): no flag at all.

Paths are classified by the code that wrote them (CoS ruling 2026-12-09 23:25 UTC), not by folder
alone: coin bars beside a runner copy stay open.

Every refusal is also recorded in `refused`, so a caller that swallows the error still fails the
test (tests/conftest.py checks the record after each test and at session end).

Where it runs:
- every pytest session, CI included (tests/conftest.py installs it);
- a lane script run under it: `uv run python -I research/lib/p8audit.py <script.py> [args]`,
  `... p8audit.py -m <module> [args]` or `... p8audit.py -c <code> [args]`; a run that refused
  anything exits 3, even when the script caught the error.
The daily runner and the desktop jobs never import it (nothing in src/ imports research/lib).

Cost: an audit hook cannot be removed, so the check is cheap. Only paths under the cache root
(`local.toml`, as given and resolved) or one of the few absolute watched paths are tested, by a
string-prefix test on the absolute, normalised path; a path holding the `<P8` placeholder (what
`snaps.p8path` leaves without the private registry, e.g. in CI) is tested wherever it is.
Everything else returns at once.

Messages never name a private folder, a series, a value or the machine: a restricted folder
shows as its label (`<P8 copies>`, `<P0 held copy>`, `<P2 rows>`, ...), a P8-built file by its
file name only.
"""

from __future__ import annotations

import contextlib
import importlib.util
import json
import os
import re
import runpy
import sys
import threading
import tomllib
from collections.abc import Callable, Iterable, Iterator, Mapping
from pathlib import Path
from types import ModuleType
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
EVENTS = frozenset(("open", "os.listdir", "os.scandir"))
PLACEHOLDER = "<P8"


class RestrictedAuditError(RuntimeError):
    """A restricted path was opened or listed and no reproduction flag allows it."""


class P8AuditError(RestrictedAuditError):
    """A P8-origin path was opened or listed outside a reproduction."""


class P0AuditError(RestrictedAuditError):
    """A P0 path (held, frozen, reproduction only) was opened or listed outside a reproduction."""


class P2AuditError(RestrictedAuditError):
    """A P2 row file (plain code only) was opened or listed by a test or a lane run."""


class P10AuditError(RestrictedAuditError):
    """A P10 path (held, frozen, reproduction only) was opened or listed outside a reproduction."""


class KeyFileAuditError(RestrictedAuditError):
    """A key or salt file was opened by a test or a lane run."""


class Source(NamedTuple):
    """One restricted source: the flag that may open its paths (None: nothing may) and the test
    whether the records the flag names allow a path of kind `why`. (A NamedTuple, not a
    dataclass: the module is loaded outside sys.modules.)"""

    error: type[RestrictedAuditError]
    flag: Callable[[ModuleType], str] | None
    allows: Callable[[ModuleType, str, frozenset[str]], bool]
    message: str  # `{shown}` and, with a flag, `{flag}` and `{need}` are filled in


def _never(snaps: ModuleType, why: str, named: frozenset[str]) -> bool:
    return False


# The table: per source, the flag and what it may name. Messages hold no path.
SOURCES: dict[str, Source] = {
    "P8": Source(
        P8AuditError,
        lambda s: str(s.P8_REPRODUCE_ENV),
        lambda s, why, named: bool(named & s.p8_allowed(why)),
        "open-audit (p8-audit-ci): P8-origin path {shown} opened outside a reproduction; a reader "
        "skipped snaps.p8_guard, or the run is not a reproduction. Set {flag} to {need} only to "
        "re-run that gate and check its recorded number.",
    ),
    "P0": Source(
        P0AuditError,
        lambda s: str(s.P0_REPRODUCE_ENV),
        lambda s, why, named: why != FROZEN and any(s.p0_allowed(n, why) for n in named),
        "open-audit (restricted-audit-2): P0 path {shown} opened outside a reproduction; P0 is "
        "held, frozen, reproduction only (never a new test, gate, feature or re-score). Set "
        "{flag} to {need} only to re-run it and check its recorded number.",
    ),
    "P10": Source(
        P10AuditError,
        lambda s: str(s.P10_REPRODUCE_ENV),
        lambda s, why, named: any(s.p10_allowed(n) for n in named),
        "open-audit (restricted-audit-2): P10 path {shown} opened outside a reproduction; P10 is "
        "held, frozen, reproduction only (never a new test, feature or reading). Set {flag} to "
        "{need} only to re-run it and check its recorded number.",
    ),
    "P2": Source(
        P2AuditError,
        None,
        _never,
        "open-audit (restricted-audit-2): P2 path {shown} opened; no agent, test or lane run "
        "reads P2 rows or what is built from them (plain code only: the daily runner and the "
        "desktop jobs, which never load this hook). No flag opens it.",
    ),
    "keys": Source(
        KeyFileAuditError,
        None,
        _never,
        "open-audit (restricted-audit-2): {shown} opened; agents, tests and lane runs never open "
        "the key or salt files (only the desktop jobs and the runner's secrets do). No flag opens "
        "it.",
    ),
}
# Folders under the cache root of a restricted origin (other than P8's, which `snaps.p8_origin`
# names): relative folder -> (source, label shown instead of the path). The private registry's P2
# row folder, P10's folders and the P0 manifest's in-place folders are added at install.
ORIGINS: dict[str, tuple[str, str]] = {
    "p0-held": ("P0", "<P0 held copy>"),
    "private-ledger": ("P2", "<private ledger>"),  # grimstrade.desktop.LEDGER_DIR
    "derived/micro-1": ("P2", "<table built from P2 rows>"),  # micro1_days.py's daily table
    # gate-power-4's draws and captures built on held P0 rows, moved aside by #570 (CoS ruling: a
    # power simulation on P0 rows is a new computation; the rows are out, the outputs held). Kind
    # `FROZEN`: no flag opens them (lead's call on #600; a later need takes a ruling).
    "gate-power-4/p0-held-2026-12-15": ("P0", "<P0 held power draws>"),
    # The desktop's hourly store `intraday-desktop/` is classed file by file: `DESKTOP_STORE`.
}
# The desktop's hourly store (grimstrade.desktop, job `intraday`; `<cache root>/intraday-desktop/`)
# by writer, file by file (CoS ruling 2026-12-10; research/intraday-origin-1.md). Its writers: the
# first run's seed (`desktop.seed`, a copy of the coin series only of the newest GitHub cache
# entry rescued under `actions-cache-rescue/`; desktop-seed-coin-only-1), then the hourly
# collector (`intraday.collect(..., etf_hours=False, revisions=desktop.COIN_REVISIONS)`:
# keyless exchange requests only; the job never reads the market-data key, and no code writes
# here with it). Relative path inside the store -> (source or None for open, label, writer); first
# match wins; the last line takes every other name: P2, the strictest class, whatever wrote it
# (a file written with the private feed's key, or any writer not established).
DESKTOP_STORE = "intraday-desktop"
DESKTOP_STORE_TABLE: tuple[tuple[re.Pattern[str], str | None, str, str], ...] = (
    # each pattern must match the WHOLE name (`re.fullmatch`; a trailing newline is no match)
    (re.compile(r""), None, "", "the store folder itself (its names are the collector's)"),
    (
        re.compile(r"crypto-1h(?:/(?:BTC-USD|ETH-USD)\.csv)?"),
        None,
        "",
        "seed copy of the GitHub store's coin hours, then the collector (Coinbase, keyless)",
    ),
    (
        re.compile(r"(?:funding|open-interest)(?:/PF_(?:XBTUSD|ETHUSD)\.csv)?"),
        None,
        "",
        "seed copy of the GitHub store's perpetual series, then the collector (Kraken, keyless)",
    ),
    (re.compile(r"collect-log\.jsonl"), None, "", "the collector's run log (times, counts)"),
    (
        re.compile(r"coin-revisions\.jsonl"),
        None,
        "",
        "the collector's own revisions log (coin series only, never seeded; since "
        "desktop-seed-coin-only-1)",
    ),
    (
        re.compile(r"etf-1h(?:/.*)?", re.S),
        "P0",
        "<P0 ETF hours>",
        "the first-run seed before desktop-seed-coin-only-1 (the runner's ETF hours from the old "
        "price host); the seed no longer copies them, the row stays (stricter)",
    ),
    (
        re.compile(r"revisions\.jsonl"),
        "P0",
        "<P0 ETF hours>",
        "the seed's copy of the runner's log (ETF hour revisions) before desktop-seed-coin-only-1; "
        "no longer seeded or written (the collector writes coin-revisions.jsonl); stays P0",
    ),
    (
        re.compile(r".*", re.S),
        "P2",
        "<desktop store, other writer>",
        "any other name: writer unknown",
    ),
)
# Labels of P0 paths written by the daily runner (kind "runner" in `snaps.p0_allowed`): only a
# replay or reconciliation of a recorded run opens them, never a gate's flag.
RUNNER_LABELS = frozenset(("<P0 runner copy>", "<P0 ETF hours>"))
# Labels of P0 outputs computed on held P0 rows after the P0 ruling (kind `FROZEN`): no flag opens
# them, not even a record from before the ruling; reading them needs a new ruling.
FROZEN = "frozen"
FROZEN_LABELS = frozenset(("<P0 held power draws>",))
# The live coins (grimstrade.data.UNIVERSE, kind crypto): open exchange data wherever stored.
COINS = ("BTC", "ETH")
_NOT_COIN = r"(?!(?:" + "|".join(COINS) + r")\.csv$)"
# Patterns under the cache root, by the code that wrote the file (CoS ruling 2026-12-09 23:25 UTC),
# first match wins:
PATTERNS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    # key material rescued with the GitHub cache entries: the key pair and the wrapped AES key
    (re.compile(r"^actions-cache-rescue/_keys-[^/]+(?:/|$)"), "keys", "<key or salt file>"),
    (re.compile(r"^actions-cache-rescue/[^/]+/_rescue/aes[^/]*$"), "keys", "<key or salt file>"),
    # copies whose writer is not established (a private-mode dry run of lane data-exit-1; private
    # custody note): P2 until established, except their coin bars
    (
        re.compile(
            r"^research-data-held/[^/]+/data-exit-1-(?:dry|rev)/private/data/"
            r"(?:bars/" + _NOT_COIN + r"[^/]+|revisions\.jsonl|rates\.csv)$"
        ),
        "P2",
        "<copy of unknown writer>",
    ),
    # the runner's intraday ETF hours (intraday.py, `etf-1h/`; fetched from the old price host),
    # wherever a store was copied (rescued GitHub caches, a lane's runs), and the runner's
    # revisions log beside them (stored and new ETF hour values) and the archives holding both
    (re.compile(r"(?:^|/)etf-1h(?:/|$)"), "P0", "<P0 ETF hours>"),
    (re.compile(r"(?:^|/)store/revisions\.jsonl$"), "P0", "<P0 ETF hours>"),
    (
        re.compile(r"^actions-cache-rescue/[^/]+/_rescue/store\.tar(?:\.enc)?$"),
        "P0",
        "<P0 ETF hours>",
    ),
    # a copy of the runner's record (paper-trail or a replay of it): its ETF and index bars, the
    # bill rates and the revisions log; the coin bars stay open
    (
        re.compile(r"(?:^|/)data/(?:bars/" + _NOT_COIN + r"[^/]+|rates\.csv|revisions\.jsonl)$"),
        "P0",
        "<P0 runner copy>",
    ),
    # a folder of P0-built outputs moved aside by the lane that made them (`p0-held-<date>`,
    # e.g. gate-power-4's, #570), wherever it lies under the root
    (re.compile(r"(?:^|/)p0-held-[^/]+(?:/|$)"), "P0", "<P0 held power draws>"),
)
P0_MANIFEST = "p0-held/manifest.jsonl"
IN_PLACE = "held in place"
KEY_DIR = "~/.config/grimstrade"

refused: list[str] = []  # one line per refusal, private names redacted
_roots: tuple[str, ...] = ()
_abs: dict[str, tuple[str, str]] = {}  # absolute watched prefix (ends in os.sep) -> origin
_abs_files: dict[str, tuple[str, str]] = {}  # absolute watched file -> origin
_watch: tuple[str, ...] = ()  # every prefix the fast test checks
_origins: dict[str, tuple[str, str]] = dict(ORIGINS)
_segments: dict[str, tuple[str, str]] = {}  # folder name -> origin, wherever it is under a root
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


def _local_config() -> tuple[Path, dict[str, object]] | None:
    try:
        from grimstrade.cache import LOCAL_CONFIG

        with LOCAL_CONFIG.open("rb") as f:
            return LOCAL_CONFIG, tomllib.load(f)
    except (OSError, ValueError, ImportError):
        return None


def _cache_roots() -> list[Path]:
    """The cache root from local.toml, or none (CI, another machine)."""
    try:
        from grimstrade.cache import LOCAL_CONFIG, cache_root

        return [cache_root()] if LOCAL_CONFIG.exists() else []
    except (SystemExit, KeyError, OSError, ValueError):
        return []


def _key_files() -> dict[str, tuple[str, str]]:
    """The key and salt files local.toml names (never read here: only their paths), and the key
    folder, as absolute watched paths."""
    out: dict[str, tuple[str, str]] = {}
    got = _local_config()
    if got is not None:
        cfg_path, cfg = got
        for sect, key in (("marketdata", "env_file"), ("marketdata", "config_file"),
                          ("private", "salt_file")):  # fmt: skip
            table = cfg.get(sect)
            v = table.get(key) if isinstance(table, dict) else None
            if isinstance(v, str) and v:
                p = Path(os.path.expanduser(v))
                p = p if p.is_absolute() else cfg_path.parent / p
                out[os.path.normpath(os.path.abspath(p))] = ("keys", "<key or salt file>")
    return out


def _p2_folders() -> dict[str, tuple[str, str]]:
    """P2's row folder from the private registry (`[P2] minute_base`), or none without it."""
    snaps = _snaps
    assert snaps is not None
    try:
        base = str(snaps.privdata.text("P2", "minute_base")).strip("/")
    except snaps.privdata.PrivateDataError:
        return {}
    return {os.path.normpath(base): ("P2", "<P2 rows>")} if base else {}


def _p10_folders() -> tuple[dict[str, tuple[str, str]], dict[str, tuple[str, str]]]:
    """P10's folders from the private registry: the folders holding its pinned index and ratio
    snapshots (`[P10] index_dir`, `ratio_dir`: every dated snapshot beside them too), and the
    sub-folder name its files have inside a lane's own raw folder (`lane_folder`), P10 wherever it
    appears under the root. None without the registry."""
    snaps = _snaps
    assert snaps is not None
    origin = ("P10", "<P10 held files>")
    folders: dict[str, tuple[str, str]] = {}
    names: dict[str, tuple[str, str]] = {}
    for key in ("index_dir", "ratio_dir"):
        with contextlib.suppress(snaps.privdata.PrivateDataError):
            d = os.path.normpath(str(snaps.privdata.text("P10", key)).strip("/"))
            top = os.path.dirname(d) or d
            if top not in ("", "."):
                folders[top] = origin
    with contextlib.suppress(snaps.privdata.PrivateDataError):
        name = str(snaps.privdata.text("P10", "lane_folder")).strip("/")
        if name and "/" not in name:
            names[name] = origin
    return folders, names


def _in_place(root: str) -> dict[str, tuple[str, str]]:
    """The folders the P0 manifest under `root` marks "held in place" (paths only)."""
    out: dict[str, tuple[str, str]] = {}
    try:
        with open(os.path.join(root, P0_MANIFEST), encoding="utf-8") as f:
            for line in f:
                row = json.loads(line) if line.strip() else {}
                if IN_PLACE in str(row.get("status", "")) and row.get("path"):
                    d = os.path.dirname(os.path.normpath(str(row["path"])))
                    if d:
                        out[d] = ("P0", "<P0 held in place>")
    except (OSError, ValueError):
        return {}
    return out


@contextlib.contextmanager
def _quiet() -> Iterator[None]:
    """The hook's own reads (the manifest) are not audited."""
    before = getattr(_local, "busy", False)
    _local.busy = True
    try:
        yield
    finally:
        _local.busy = before


def _prefixes(roots: Iterable[Path]) -> tuple[str, ...]:
    out: list[str] = []
    for r in roots:
        for p in (os.path.normpath(os.path.abspath(r)), os.path.realpath(r)):
            p = p.rstrip(os.sep) + os.sep
            if p not in out:
                out.append(p)
    return tuple(out)


def _rewatch() -> None:
    global _watch
    _watch = tuple(dict.fromkeys((*_roots, *_abs, *_abs_files)))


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


def _absolute(s: str) -> tuple[str, str] | None:
    """The origin of an absolute watched path (a key file, an old `research/data` bar folder)."""
    if s in _abs_files:
        return _abs_files[s]
    for prefix, origin in _abs.items():
        if s.startswith(prefix) or s + os.sep == prefix:
            return origin
    return None


def desktop_origin(sub: str) -> tuple[str | None, str, str]:
    """(source or None for open, label, writer) of `sub`, a path relative to the desktop's hourly
    store (`DESKTOP_STORE_TABLE`; posix separators, "" for the store folder itself)."""
    sub = sub.strip("/")
    for pat, src, label, writer in DESKTOP_STORE_TABLE:
        if pat.fullmatch(sub):
            return src, label, writer
    raise AssertionError("the table's last line matches every name")  # pragma: no cover


Hit = tuple[str, str, str]  # (source, why, shown)


def classes(rel: str) -> list[Hit]:
    """Every restricted class of a path relative to a watched root (empty if it is open): P8's
    alone, else the general origin and, inside the desktop store, the store table's class. An
    open needs a flag that allows EACH of them."""
    snaps = _snaps
    assert snaps is not None
    why = snaps.p8_origin(rel)
    if why is not None:
        return [("P8", why, _redact(rel, why))]
    posix = rel.replace(os.sep, "/")
    parts = posix.split("/")
    out: list[Hit] = []
    if parts[0] == DESKTOP_STORE:
        src, label, _ = desktop_origin("/".join(parts[1:]))
        if src is not None:
            out.append((src, _why(src, label), label))
    general = _general(posix, parts)
    if general is not None and general not in out:
        out.append(general)
    return out


def classify(rel: str) -> Hit | None:
    """(source, why, shown) of a path relative to a watched root, or None if it is open: the
    strictest of `classes` (the store table's on a tie). `why` is P8's kind (`snaps.p8_origin`:
    "raw" or a gate id) or the source id; `shown` is the label the record and the message carry
    instead of the path."""
    hit: Hit | None = None
    for h in classes(rel):
        hit = stricter(hit, h)
    return hit


def _why(src: str, label: str) -> str:
    """The kind a label carries: "runner" (runner-written P0), `FROZEN` (P0 outputs no flag
    opens) or the source id."""
    if label in RUNNER_LABELS:
        return "runner"
    return FROZEN if label in FROZEN_LABELS else src


def _general(posix: str, parts: list[str]) -> tuple[str, str, str] | None:
    """The origin of a path by `_origins`, `_segments` and `PATTERNS` (first match wins)."""
    for n in range(1, min(len(parts), 4) + 1):
        hit = _origins.get("/".join(parts[:n]))
        if hit is not None:
            return hit[0], _why(*hit), hit[1]
    for part in parts:
        if (seg := _segments.get(part)) is not None:
            return seg[0], _why(*seg), seg[1]
    for pat, src, label in PATTERNS:
        if pat.search(posix):
            return src, _why(src, label), label
    return None


def _strictness(hit: Hit | None) -> int:
    """3: no flag opens it (P2, key files, frozen P0); 2: only a replay of the runner's record
    (runner P0); 1: a reproduction flag (P0 held, P8, P10); 0: open."""
    if hit is None:
        return 0
    src, why, _ = hit
    if src in ("P2", "keys") or why == FROZEN:
        return 3
    return 2 if why == "runner" else 1


def stricter(a: Hit | None, b: Hit | None) -> Hit | None:
    """The stricter of two classifications (`a` on a tie). Only for showing one class: an open
    is checked against every class (`check`), since each source and kind has its own flag."""
    return b if _strictness(b) > _strictness(a) else a


def check(path: object) -> None:
    """Raise a `RestrictedAuditError` if `path` (as an audited call got it) is of a restricted
    origin (under a watched root, an absolute watched path, or a path with a folder holding the
    `<P8` placeholder) and no reproduction flag allows it. Anything else (an fd, a path
    elsewhere) returns at once."""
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
    if not placeholder and not s.startswith(_watch) and s + os.sep not in _abs:
        return
    hits: list[Hit] = []
    rel = _under(s)
    if rel is not None:
        hits = classes(rel)
        # A symlink inside the root is tested by its target too (a link from any name into a
        # restricted folder or file, under the root or to an absolute watched path such as the
        # key folder): the open needs a flag that allows the link's classes AND the target's.
        # Only paths under the root pay for `realpath`; a link from outside the root into it is
        # not followed (the cache holds no links).
        real = os.path.realpath(s)
        if real != s:
            r = _under(real)
            target = classes(r) if r is not None else []
            if not target and (a := _absolute(real)) is not None:
                target = [(a[0], a[0], a[1])]
            hits += [h for h in target if h not in hits]
    if not hits and (a := _absolute(os.path.normpath(s))) is not None:
        hits = [(a[0], a[0], a[1])]
    if not hits and placeholder and rel is None:
        hits = classes(os.path.normpath(s))
    # strictest first, so a refusal names the class no flag can open
    for hit in sorted(hits, key=_strictness, reverse=True):
        _refuse_unless_allowed(hit)


def _refuse_unless_allowed(hit: Hit) -> None:
    """Return if the reproduction flag of `hit`'s source allows it; else record and raise."""
    src, why, shown = hit
    snaps = _snaps
    assert snaps is not None
    source = SOURCES[src]
    flag = source.flag(snaps) if source.flag is not None else None
    if flag is not None:
        named = frozenset(t for t in re.split(r"[,\s]+", os.environ.get(flag, "").strip()) if t)
        if source.allows(snaps, why, named):
            return
    if src == "P8":
        refused.append(f"{shown} ({'raw P8 copies' if why == 'raw' else 'built from ' + why})")
        need = f"name {why}" if why != "raw" else "name the gate being re-run"
    else:
        refused.append(f"{shown} ({src})")
        need = {
            "P0": "name the gate, replication or lane being re-run (snaps.P0_RECORDS, P0_LANES)",
            "P10": "name the gate or lane being re-run (snaps.P10_RECORDS)",
        }.get(src, "")
        if src == "P0" and why == "runner":
            need = "name the replay or reconciliation of that run (snaps.P0_RUNNER_RECORDS)"
        if src == "P0" and why == FROZEN:
            raise source.error(
                f"open-audit (intraday-origin-1): P0 path {shown} opened; outputs computed on held "
                "P0 rows after the P0 ruling are read by nothing. No flag opens it; a later need "
                "takes a ruling first."
            )
    raise source.error(source.message.format(shown=shown, flag=flag, need=need))


def _hook(event: str, args: tuple[object, ...]) -> None:
    if event not in EVENTS or not args or getattr(_local, "busy", False):
        return
    _local.busy = True
    try:
        check(args[0])
    finally:
        _local.busy = False


def _add_root(prefixes: tuple[str, ...]) -> None:
    global _roots
    _roots = tuple(dict.fromkeys(_roots + prefixes))
    with _quiet():
        for p in prefixes:
            _origins.update(_in_place(p))


def install(roots: Iterable[Path] | None = None) -> None:
    """Install the hook once per process (later calls only add roots). `roots`: the folders to
    watch; default the cache root from local.toml (none without one). The first call also reads,
    once and never inside the hook, the private registry (P8's folder names, P2's row folder),
    the P0 manifest's in-place folders and the key file paths local.toml names."""
    global _installed, _snaps
    if _snaps is None:
        _snaps = _load_snaps()
        _snaps._p8_dir_names()  # read the private registry now, never inside the hook
        _snaps._p8_ids()
        _origins.update(_p2_folders())
        p10_folders, p10_names = _p10_folders()
        _origins.update(p10_folders)
        _segments.update(p10_names)
        old = REPO / "research" / "data"
        for sub in ("bars", "adj"):  # a worktree's old copies of the P0 bars
            _abs[os.path.normpath(old / sub) + os.sep] = ("P0", "<P0 old lane copy>")
        _abs[os.path.normpath(os.path.expanduser(KEY_DIR)) + os.sep] = (
            "keys",
            "<key or salt file>",
        )
        _abs_files.update(_key_files())
    _add_root(_prefixes(_cache_roots() if roots is None else roots))
    _rewatch()
    if not _installed:
        sys.addaudithook(_hook)
        _installed = True


@contextlib.contextmanager
def watching(
    root: Path,
    origins: Mapping[str, tuple[str, str]] | None = None,
    segments: Mapping[str, tuple[str, str]] | None = None,
) -> Iterator[None]:
    """Also watch `root` while the block runs (a test's synthetic cache root), with the in-place
    folders of its own P0 manifest, if any, `origins` (extra folder -> (source, label), e.g. a
    synthetic P2 row folder, which CI's missing registry cannot name) and `segments` (extra folder
    name -> origin, e.g. P10's lane sub-folder)."""
    global _roots, _origins, _segments
    before, before_origins, before_segments = _roots, dict(_origins), dict(_segments)
    _add_root(_prefixes([root]))
    _origins.update(origins or {})
    _segments.update(segments or {})
    _rewatch()
    try:
        yield
    finally:
        _roots, _origins, _segments = before, before_origins, before_segments
        _rewatch()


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
    (`-c code args...`) as __main__ under the hook, as `python` would. A run that refused a
    restricted path exits non-zero even when the script caught the error."""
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
            print(f"p8audit: {len(refused)} restricted path(s) refused: " + "; ".join(refused),
                  file=sys.stderr)  # fmt: skip
    if refused:
        raise SystemExit(3)


if __name__ == "__main__":
    run(sys.argv[1:])
