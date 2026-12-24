"""Cache picks go through `research/lib/snaps.py` (Lane queue 5 (f) and (g), after #264).

The shared data cache holds dated snapshot folders (`yahoo-1d/2026-11-12`) next to named ones
(`yahoo-1d/combo2-spgsci`). A loader that takes the last-sorted entry (`sorted(...)[-1]`,
`max(... .glob(...))`) or walks a folder (`iterdir()`) can silently pick a named folder or a
different snapshot; invest-1 broke that way (#264). `snaps.latest_dated` picks the latest DATED
snapshot, and `snaps.YAHOO_1D_PIN` names the pinned one. Every other source read at a fixed
date has its own `*_PIN` there too (`snaps.FRENCH_PIN`, ... eng-pins-1; the other shared folders
and the lane folders that other lanes read, eng-pins-2).

This test scans `src/` and `research/` (syntax tree, so comments and strings don't count) and
fails on any such pattern that is not on the allowlist below. Allowed uses walk folders that are
not snapshot picks (symbol lists, every asset of one pinned snapshot) and carry their reason.
Known gaps (review these by eye): a pick split over two statements (`xs = sorted(...)` then
`xs[-1]`), `list(x.glob(...))[-1]`, `os.walk`, and pinned paths built from parts the scan can't
read (a date held in a variable: `root / "coinmetrics" / "full" / SNAP`, `f"yahoo-1d/{SNAP}"`).
The pinned-source patterns come from the pins themselves: add a pin to snaps.py and its dated
literal fails elsewhere. A lane's own folder that only its own modules read needs no pin (it is
named once in that lane's module); one that other lanes read gets one.
"""

from __future__ import annotations

import ast
import functools
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCANNED = ("src", "research")
LISTING = {"iterdir", "glob", "rglob", "listdir", "scandir"}
WALKS = {"iterdir", "listdir", "scandir"}

# (file, the flagged line stripped, reason). A line that occurs twice in a file is listed twice.
ALLOWED: list[tuple[str, str, str]] = [
    (
        "src/grimstrade/perp_trail.py",
        'if any(p.name != ".git" for p in trail.iterdir()):',
        "asks whether a new record folder is empty; reads no data",
    ),
    (
        "research/lib/perplearn1/build_panel.py",
        "for f in sorted(os.listdir(D)):",
        "perp-learn-1: every file of the one folder named on the command line, no pick",
    ),
    (
        "research/lib/perplearn1/extend.py",
        "for f in sorted(os.listdir(F)):",
        "perp-learn-1: every file of the one folder named on the command line, no pick",
    ),
    (
        "research/lib/perplearn1/sealed_score.py",
        'd = sorted({f[-14:-4] for f in os.listdir(F) if f.startswith("klines__")})',
        "perp-learn-1: every file of the one folder named on the command line, no pick",
    ),
    (
        "research/lib/perplearn1/sealed_score.py",
        'm = {f[-11:-4] for f in os.listdir(F) if f.startswith("fundingRate__")}',
        "perp-learn-1: every file of the one folder named on the command line, no pick",
    ),
    (
        "research/lib/hookreplay1.py",
        "for f in sorted(os.listdir(stored)):",
        "hook-replay-1: lists EVERY stored gate-power capture to re-capture it (a fixed folder of"
        " this repo's own output, not a dated snapshot pick); P8-origin names are skipped",
    ),
    (
        "research/lib/bisvintage.py",
        "found = base.iterdir() if base.is_dir() else iter(())",
        "bis-vintage as-of reader: newest snapshot ON OR BEFORE a date (not the latest); raises,"
        " never falls back",
    ),
    (
        "research/lib/snaps.py",
        "for p in base.iterdir():",
        "latest_dated itself",
    ),
    (
        "research/lib/bbook1.py",
        "for folder in sorted(root.iterdir()):",
        "every asset folder of the pinned CoinMetrics snapshot COINMETRICS_PIN",
    ),
    (
        "research/lib/breadth_books.py",
        "for folder in sorted(root.iterdir()):",
        "every asset folder of the pinned CoinMetrics snapshot COINMETRICS_PIN",
    ),
    (
        "research/lib/breadth_agg.py",
        'p.name for p in (macro.cache_root() / "binance/spot/monthly/klines").iterdir()'
        " if p.is_dir()",
        "the list of symbol folders, not a snapshot pick",
    ),
    (
        "research/lib/carry2.py",
        'for d in sorted((root / "klines").iterdir()):',
        "the list of symbol folders, not a snapshot pick",
    ),
    (
        "research/lib/carry2.py",
        "for d in sorted(base.iterdir()):",
        "symbol folders of the pinned to-2025-11-10 Bybit fetch",
    ),
    (
        "research/lib/carry2.py",
        "for d in sorted(base.iterdir()):",
        "symbol folders of the pinned to-2025-11-10 Hyperliquid fetch",
    ),
    (
        "research/lib/carry3.py",
        'for d in sorted((root / "klines").iterdir()):',
        "the list of symbol folders, not a snapshot pick",
    ),
    (
        "research/lib/carry3.py",
        "for d in sorted(dirs[0].iterdir()):",
        "symbol folders of the pinned to-2025-11-10 Bybit fetch",
    ),
    (
        "research/lib/carry3.py",
        "for d in sorted(dirs[0].iterdir()):",
        "symbol folders of the pinned to-2025-11-10 Hyperliquid fetch",
    ),
    (
        "research/lib/carry3.py",
        'p for p in (raw() / "carry-3" / "book").iterdir() if (p / "done.json").exists()',
        "calibration reads the first three finished book snapshots, not the latest",
    ),
    (
        "research/lib/cfosurvey1_dates.py",
        'for page in sorted((base / "release").iterdir()):',
        "every release page of the fixed cfo-survey-1/2026-12-08 archive (SNAP), not a pick",
    ),
    (
        "research/lib/micro1_days.py",
        'for ydir in sorted((root / "coinbase" / "1m" / pair).iterdir()):',
        "the year folders of one pair, filtered to train years",
    ),
]

# Every `*_PIN` in `research/lib/snaps.py` names one dated snapshot. A literal that spells the
# same source with any date (the pin's date swapped for YYYY-MM-DD) fails outside snaps.py.
# yahoo-1d counts anywhere in a path (as before); the others only where the source starts (a
# whole string, or a path part after a non-literal such as the cache root), so a lane's own copy
# such as `wide-26/french/<date>` does not count as `french/<date>`.
_D = r"\d{4}-\d{2}-\d{2}"
DATE = re.compile(_D)
SNAPS = ROOT / "research/lib/snaps.py"


def snaps_pins() -> dict[str, str]:
    """The `NAME_PIN = "..."` constants of snaps.py, read from its syntax tree. A P8 pin is
    `p8path("<P8>/...")` (folder names from the private registry); its template counts."""
    out: dict[str, str] = {}
    for n in ast.parse(SNAPS.read_text(encoding="utf-8")).body:
        if not isinstance(n, ast.Assign):
            continue
        val = n.value
        if isinstance(val, ast.Call) and getattr(val.func, "id", "") == "p8path" and val.args:
            val = val.args[0]
        if isinstance(val, ast.Constant):
            for tgt in n.targets:
                if isinstance(tgt, ast.Name) and tgt.id.endswith("_PIN"):
                    out[tgt.id] = str(val.value)
    return out


def _source(pin: str) -> str:
    """The pin as a pattern: its date replaced by any date."""
    m = DATE.search(pin)
    assert m, pin
    return re.escape(pin[: m.start()]) + _D + re.escape(pin[m.end() :])


_PATS = sorted({_source(v) for v in snaps_pins().values()} - {_source("yahoo-1d/2000-01-01")})
_ANYWHERE = re.compile(rf"yahoo-1d/{_D}")
_START = re.compile("|".join(_PATS))
PINNED = re.compile(rf"yahoo-1d/{_D}|(?<![\w./-])(?:{'|'.join(_PATS)})")


def _name(call: ast.Call) -> str | None:
    f = call.func
    if isinstance(f, ast.Attribute):
        return f.attr
    if isinstance(f, ast.Name):
        return f.id
    return None


def _lists(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Call) and _name(n) in LISTING for n in ast.walk(node))


def flagged(tree: ast.AST) -> list[tuple[int, str]]:
    """(line, kind) of every cache pick that may bypass `snaps.latest_dated`."""
    out = []
    for n in ast.walk(tree):
        if (
            isinstance(n, ast.Subscript)
            and isinstance(n.value, ast.Call)
            and _name(n.value) == "sorted"
            and isinstance(n.slice, ast.UnaryOp)
            and isinstance(n.slice.op, ast.USub)
            and isinstance(n.slice.operand, ast.Constant)
            and n.slice.operand.value == 1
        ):
            out.append((n.lineno, "sorted(...)[-1]"))
        elif isinstance(n, ast.Call) and _name(n) in ("max", "min") and _lists(n):
            out.append((n.lineno, "max/min over a folder listing"))
        elif isinstance(n, ast.Call) and _name(n) in WALKS:
            out.append((n.lineno, f"{_name(n)}()"))
    return out


def _docstrings(tree: ast.AST) -> set[int]:
    ids = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = n.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                ids.add(id(body[0].value))
    return ids


def _parts(n: ast.AST) -> list[ast.expr] | None:
    """The pieces of a path built from parts: `a / b / c`, `(a, b, c)`, `f(a, b, c)`.

    Each `/` of a chain is read with everything to its left (inner ones read a shorter chain)."""
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
        out: list[ast.expr] = [n.right]
        left: ast.expr = n.left
        while isinstance(left, ast.BinOp) and isinstance(left.op, ast.Div):
            out.append(left.right)
            left = left.left
        return [left, *reversed(out)]
    if isinstance(n, (ast.Tuple, ast.List)):
        return list(n.elts)
    if isinstance(n, ast.Call):
        return list(n.args)
    return None


def _joined(parts: list[ast.expr]) -> list[str]:
    """The paths the string parts spell, joined from each part on (to the next non-string).

    A join starts only at the first part or after a non-string (the cache root), so a lane's own
    `root / "wide-26" / "french" / "<date>"` does not count as `french/<date>`."""
    out = []
    for i in range(len(parts)):
        prev = parts[i - 1] if i else None
        if isinstance(prev, ast.Constant) and isinstance(prev.value, str):
            continue
        bits = []
        for p in parts[i:]:
            if not (isinstance(p, ast.Constant) and isinstance(p.value, str)):
                break
            bits.append(p.value.strip("/"))
        if len(bits) > 1:
            out.append("/".join(bits))
    return out


def pinned_literals(tree: ast.AST) -> list[int]:
    """Lines that spell a dated pinned source in code (docstrings and comments excluded)."""
    skip = _docstrings(tree)
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skip:
            # lstrip: an f-string piece after `{root}` starts with "/" (`f"{root}/french/<date>"`)
            if PINNED.search(n.value.lstrip("/")):
                out.append(n.lineno)
            continue
        if not isinstance(n, ast.expr) or not (parts := _parts(n)):
            continue
        if any(_ANYWHERE.search(s) or _START.match(s) for s in _joined(parts)):
            out.append(n.lineno)
    return out


@functools.cache
def _sources() -> tuple[tuple[str, str, ast.AST], ...]:
    """Every scanned file, parsed once per test session (ci-speed-2): both scans only read the
    trees, and the files do not change while the tests run."""
    out: list[tuple[str, str, ast.AST]] = []
    for base in SCANNED:
        for p in sorted((ROOT / base).rglob("*.py")):
            text = p.read_text(encoding="utf-8")
            out.append((p.relative_to(ROOT).as_posix(), text, ast.parse(text)))
    return tuple(out)


def test_no_cache_pick_bypasses_latest_dated() -> None:
    found: Counter[tuple[str, str]] = Counter()
    where: dict[tuple[str, str], str] = {}
    for rel, text, tree in _sources():
        lines = text.splitlines()
        for line, kind in flagged(tree):
            key = (rel, lines[line - 1].strip())
            found[key] += 1
            where[key] = f"{rel}:{line}: {kind}: {key[1]}"
    allowed = Counter((f, line) for f, line, _ in ALLOWED)
    new = [where[k] for k in found if found[k] > allowed[k]]
    assert not new, (
        "cache pick that may bypass snaps.latest_dated (use it, or allowlist the line in "
        "tests/test_cache_picks.py with a reason):\n" + "\n".join(new)
    )
    stale = [f"{f}: {line}" for (f, line) in allowed if allowed[(f, line)] > found[(f, line)]]
    assert not stale, "allowlist entries no longer in the code (remove them):\n" + "\n".join(stale)


def test_every_allowed_use_has_a_reason() -> None:
    assert all(reason.strip() for _, _, reason in ALLOWED)


def test_pinned_snapshots_are_named_once() -> None:
    hits = [
        f"{rel}:{line}"
        for rel, _, tree in _sources()
        if rel != "research/lib/snaps.py"
        for line in pinned_literals(tree)
    ]
    assert not hits, (
        "use the snaps pin (YAHOO_1D_PIN, FRENCH_PIN, ...; one per pinned source in "
        "research/lib/snaps.py) instead of a dated path to a pinned source:\n" + "\n".join(hits)
    )


def test_scanner_catches_the_patterns() -> None:
    code = (
        "a = sorted(base.glob('*.json'))[-1]\n"
        "b = max(base.iterdir(), key=lambda p: p.name)\n"
        "c = [p for p in base.iterdir()]\n"
        "d = sorted(xs)[0]\n"
        "e = root / 'yahoo-1d' / '2026-11-12'\n"
        "f = 'yahoo-1d/2026-11-12/SPY.json'\n"
        "g = root / 'yahoo-1d' / name\n"
        "h = root / 'french' / '2026-11-12' / 'F.zip'\n"
        "i = 'shiller/2026-11-12/ie_data.xls'\n"
        "j = root / 'damodaran/2026-11-18/histretSP.xls'\n"
        "k = ('fear-greed', '2026-11-12', 'fng.json')\n"
        "l = root.joinpath('philly-rtdsm', '2026-11-12')\n"
        "m = 'data-long-4/french/2026-11-24/F.zip'\n"
        "n = root / 'data-long-4/french' / '2026-11-24'\n"
        "o = 'french-gsy/2026-11-18'\n"
        "p = root / FRENCH_PIN / 'F.zip'\n"
        "q = root / 'wide-26/french/2026-11-25/F.zip'\n"
        "r = cache_root() / 'fed-ddp' / 'h41-2026-11-19' / 'H41.zip'\n"
        "s = 'insure-2/raw-2026-11-18/yahoo'\n"
        "t = root / 'wide-22/2026-11-25/eia'\n"
        "u = (root / 'coinmetrics' / 'full' / '2026-11-13' / 'assets').exists()\n"
        "v = root / '<P8>/api/latest/H.15 RIFLGFCY10_N.B/2026-11-13.json'\n"
        "w = root / '<P8>/api/latest/H.15 RIFLGFCY10_N.B' / name\n"
        "x = root / 'ecb-2026-11-18' / name\n"
        "y = root / 'wide-26' / 'french' / '2026-11-25' / 'F.zip'\n"
        "z = f'{root}/coinmetrics/full/2026-11-13/assets'\n"
    )
    tree = ast.parse(code)
    assert sorted(line for line, _ in flagged(tree)) == [1, 2, 2, 3]
    # m, n, o: lane folders other lanes read have pins since eng-pins-2; q, t, y: a lane's own copy
    want = [5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 18, 19, 21, 22, 24, 26]
    assert sorted(set(pinned_literals(tree))) == want


def test_every_pin_is_one_dated_snapshot() -> None:
    pins = snaps_pins()
    assert len(pins) >= 28
    assert all(DATE.search(v) for v in pins.values()), pins
    assert len(set(pins.values())) == len(pins), "two pins name the same snapshot"
