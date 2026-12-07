"""Cache picks go through `research/lib/snaps.py` (Lane queue 5 (f) and (g), after #264).

The shared data cache holds dated snapshot folders (`yahoo-1d/2026-11-12`) next to named ones
(`yahoo-1d/combo2-spgsci`). A loader that takes the last-sorted entry (`sorted(...)[-1]`,
`max(... .glob(...))`) or walks a folder (`iterdir()`) can silently pick a named folder or a
different snapshot; invest-1 broke that way (#264). `snaps.latest_dated` picks the latest DATED
snapshot, and `snaps.YAHOO_1D_PIN` names the pinned one. The other folders pinned by date
(`french/`, `shiller/`, `cboe/`, `fear-greed/`, `philly-rtdsm/`) have their own constants there
too (`snaps.FRENCH_PIN`, ...; eng-pins-1).

This test scans `src/` and `research/` (syntax tree, so comments and strings don't count) and
fails on any such pattern that is not on the allowlist below. Allowed uses walk folders that are
not snapshot picks (symbol lists, every asset of one pinned snapshot) and carry their reason.
Known gaps (review these by eye): a pick split over two statements (`xs = sorted(...)` then
`xs[-1]`), `list(x.glob(...))[-1]`, `os.walk`, and pinned paths built from parts the scan can't
read (`Path("yahoo-1d") / "2026-..."`, `f"yahoo-1d/{SNAP}"`, `"french" / snap`). Pinned-folder
literals count only for the top-level cache folders below (a lane's own copy such as
`data-long-4/french/<date>` is its own snapshot and is not checked).
"""

from __future__ import annotations

import ast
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
        "research/lib/snaps.py",
        "for p in base.iterdir():",
        "latest_dated itself",
    ),
    (
        "research/lib/bbook1.py",
        "for folder in sorted(root.iterdir()):",
        "every asset folder of the pinned CoinMetrics snapshot CM_SNAPSHOT",
    ),
    (
        "research/lib/breadth_books.py",
        "for folder in sorted(root.iterdir()):",
        "every asset folder of the pinned CoinMetrics snapshot CM_SNAPSHOT",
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
        "research/lib/micro1_days.py",
        'for ydir in sorted((root / "coinbase" / "1m" / pair).iterdir()):',
        "the year folders of one pair, filtered to train years",
    ),
]

# Top-level cache folders whose dated snapshots are named once, in `research/lib/snaps.py`.
PIN_FOLDERS = ("yahoo-1d", "french", "shiller", "cboe", "fear-greed", "philly-rtdsm")
_TOP = "|".join(re.escape(f) for f in PIN_FOLDERS if f != "yahoo-1d")
# yahoo-1d anywhere in a path (as before); the others only as a top-level folder, so a lane's own
# `data-long-4/french/<date>` or `wide-26/french/<date>` copy does not count.
_D = r"\d{4}-\d{2}-\d{2}"
PINNED = re.compile(rf"yahoo-1d/{_D}|(?<![\w./-])(?:{_TOP})/{_D}")
DATE = re.compile(_D)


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


def _folder(node: ast.AST) -> bool:
    """A string constant naming one of PIN_FOLDERS (yahoo-1d also at the end of a longer path)."""
    if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
        return False
    v = node.value.rstrip("/")
    return v in PIN_FOLDERS or v.endswith("yahoo-1d")


def _date(node: ast.AST) -> bool:
    return isinstance(node, ast.Constant) and DATE.fullmatch(str(node.value)) is not None


def pinned_literals(tree: ast.AST) -> list[int]:
    """Lines that spell a dated pinned folder in code (docstrings and comments excluded)."""
    skip = _docstrings(tree)
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skip:
            if PINNED.search(n.value):
                out.append(n.lineno)
        elif isinstance(n, (ast.Tuple, ast.List, ast.Call)):
            parts = n.args if isinstance(n, ast.Call) else n.elts
            if any(_folder(a) and _date(b) for a, b in zip(parts, parts[1:], strict=False)):
                out.append(n.lineno)
        elif isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
            left, right = n.left, n.right
            if isinstance(left, ast.BinOp) and isinstance(left.op, ast.Div):
                left = left.right
            if _folder(left) and _date(right):
                out.append(n.lineno)
    return out


def _sources() -> list[tuple[str, str, ast.AST]]:
    out: list[tuple[str, str, ast.AST]] = []
    for base in SCANNED:
        for p in sorted((ROOT / base).rglob("*.py")):
            text = p.read_text(encoding="utf-8")
            out.append((p.relative_to(ROOT).as_posix(), text, ast.parse(text)))
    return out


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
        "use the snaps pin (YAHOO_1D_PIN, FRENCH_PIN, SHILLER_PIN, ...) instead of a dated path "
        "to a pinned folder:\n" + "\n".join(hits)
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
        "j = root / 'cboe/2026-11-12/VIX_History.csv'\n"
        "k = ('fear-greed', '2026-11-12', 'fng.json')\n"
        "l = root.joinpath('philly-rtdsm', '2026-11-12')\n"
        "m = 'data-long-4/french/2026-11-24/F.zip'\n"
        "n = root / 'data-long-4/french' / '2026-11-24'\n"
        "o = 'french-gsy/2026-11-18'\n"
        "p = root / FRENCH_PIN / 'F.zip'\n"
    )
    tree = ast.parse(code)
    assert sorted(line for line, _ in flagged(tree)) == [1, 2, 2, 3]
    assert sorted(set(pinned_literals(tree))) == [5, 6, 8, 9, 10, 11, 12]
