"""No new code under research/lib or scripts reads the gitignored `research/data/` directly
(data-paths-2).

The P0 bars are read through the harness (`bar_path`, `find_bar`, `load_raw`, `load_history`,
`bill_rates`: the held copy of `[p0] held_dir`), older downloads through `harness.held_data`
(`[research_data] held_dir`), new data from the cache root. The files below still name
`research/data/` in code, each for a reason in `research/data-paths-2.md` (writers and builders
of the old folder, own outputs under `runs/`, `rl/`, `fm/`, audit tools, the harness itself):
their counts are frozen. A new file with a hit, or a higher count, fails.
"""

from __future__ import annotations

import io
import re
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCANNED = ("research/lib", "scripts")

# Code (not comments, not docstrings) that builds a path into research/data or reads through it.
DIRECT = re.compile(
    # RESEARCH / "data", parents[1] / "data", .parent.parent / "data", "research" / "data"
    r"""(?:RESEARCH|parents\[1\]|parent\.parent|["']research["'])\s*/\s*["']data["']"""
    r"""|(?:RESEARCH|parents\[1\])\.joinpath\(\s*["']data["']"""  # RESEARCH.joinpath("data", ...)
    r"""|\bjoin\(\s*(?:\w+\.)?RESEARCH\s*,\s*["']data["']"""  # os.path.join(RESEARCH, "data")
    # Path(ROOT, "research", "data"), os.path.join(ROOT, "research", "data"), joinpath(...)
    r"""|["']research["']\s*,\s*["']data["']"""
    r"""|["'/}]research/data(?:/|["'])"""  # a "research/data/..." string, f"{ROOT}/research/data/"
    r"""|\{(?:\w+\.)?RESEARCH\}/data(?:/|["'])"""  # f"{RESEARCH}/data/..."
    r"""|\b(?:harness|e1|f|fetch|eu1_data)\.DATA\b"""  # the harness's (or a builder's) DATA
    r"""|\bgetattr\(\s*\w+\s*,\s*["']DATA["']"""  # getattr(harness, "DATA")
    # data.load(RESEARCH, ...), data.load_all(RESEARCH, ...), data.bars_path(RESEARCH, ...)
    r"""|\b(?:data\.)?(?:load|load_all|bars_path)\(\s*(?:\w+\.)?RESEARCH\b"""
)
# A bare `DATA` counts only in a file that binds it to research/data.
BINDS_DATA = re.compile(
    r"""^from harness import [^\n]*\bDATA\b"""
    r"""|^DATA\s*=[^\n]*(?:RESEARCH|"research"|parents\[1\])""",
    re.M,
)
BARE_DATA = re.compile(r"(?<![\w.])DATA\b")
# Aliases (data-paths-3), resolved per file: a module that owns DATA imported under another
# name (`import harness as h` -> `h.DATA`), DATA imported under another name (`from harness
# import DATA as D` -> `D`), and a name bound to the research folder (`R = harness.RESEARCH`,
# `R = ROOT / "research"` -> `R / "data"`). Still a text check: a path computed from pieces
# (`"da" + "ta"`, a variable holding "data") passes it; review remains the backstop.
OWNERS = r"(?:harness|fetch|eu1_data)"
MODULE_ALIAS = re.compile(rf"\bimport\s+{OWNERS}\s+as\s+(\w+)")
DATA_ALIAS = re.compile(rf"\bfrom\s+{OWNERS}\s+import\s+[^\n]*?\bDATA\s+as\s+(\w+)")
RESEARCH_ALIAS = re.compile(
    r"""^[ \t]*(\w+)[ \t]*(?::[^=\n]*)?=[ \t]*"""
    r"""(?:(?:\w+\.)?RESEARCH|[^\n]*/[ \t]*["']research["'])[ \t]*$""",
    re.M,
)
KNOWN = {"harness", "fetch", "eu1_data", "e1", "f", "DATA", "RESEARCH"}  # already in DIRECT


def alias_hits(code: str) -> int:
    n = 0
    for a in set(MODULE_ALIAS.findall(code)) - KNOWN:
        n += len(re.findall(rf"(?<![\w.]){a}\.DATA\b", code))
    for a in set(DATA_ALIAS.findall(code)) - KNOWN:
        n += len(re.findall(rf"(?<![\w.]){a}\b", code))
    for a in set(RESEARCH_ALIAS.findall(code)) - KNOWN:
        n += len(
            re.findall(
                rf"""(?<![\w.]){a}\s*/\s*["']data["']|(?<![\w.]){a}\.joinpath\(\s*["']data["']"""
                rf"""|\bjoin\(\s*{a}\s*,\s*["']data["']|\{{{a}\}}/data(?:/|["'])""",
                code,
            )
        )
    return n


# Frozen 2026-12-09 (data-paths-2). Lower a count when you remove a read; never raise one.
ALLOWED: dict[str, int] = {
    "research/lib/bbook1.py": 6,  # writer: `prep` builds the breadth-book-1 bars (P0, reproduction)
    "research/lib/deep1_combo.py": 1,  # own outputs: runs/
    "research/lib/deflation.py": 1,  # own outputs: runs/
    "research/lib/diversifier1.py": 2,  # writer (its fetch is barred)
    "research/lib/eu1.py": 1,  # own outputs: runs/
    "research/lib/eu1_data.py": 9,  # builder of the eu-1 bars (P0, reproduction)
    "research/lib/eu2.py": 2,  # own outputs: runs/
    "research/lib/eu2_data.py": 2,  # builder of the eu-2 bars (P0, reproduction)
    "research/lib/eu3.py": 1,  # own outputs: runs/
    "research/lib/eu4_run.py": 1,  # own outputs: runs/
    "research/lib/eu5.py": 2,  # own outputs: runs/
    "research/lib/eu6.py": 3,  # own outputs: runs/
    "research/lib/eu7.py": 1,  # own outputs: runs/
    "research/lib/eu8.py": 1,  # own outputs: runs/
    "research/lib/eu8c.py": 1,  # own outputs: runs/
    "research/lib/fetch.py": 10,  # the barred rebuild (refuses before any request or write)
    "research/lib/fm1_eval.py": 1,  # own outputs: fm/
    "research/lib/fm1_forecast.py": 1,  # own outputs: fm/
    "research/lib/gatenull2_rescore_a.py": 1,  # audit: optional GATENULL2_DATA lane folder
    "research/lib/gsy.py": 1,  # own outputs: runs/
    "research/lib/harness.py": 8,  # owns DATA: the fallbacks and runs/
    "research/lib/insure1.py": 1,  # own outputs: trend-1926's runs/
    "research/lib/p8audit.py": 1,  # open audit: watches the old bar folders (P0), never reads them
    "research/lib/replicateold1.py": 2,  # audit: hashes a lane's old copy for the record
    "research/lib/risk_map.py": 1,  # own outputs: runs/
    "research/lib/rl2_data.py": 2,  # own outputs: rl/
    "research/lib/rl2_eval.py": 2,  # own outputs: rl/
    "research/lib/rl2_train.py": 1,  # own outputs: rl/
    "research/lib/rl3_eval.py": 1,  # own outputs: rl/
    "research/lib/rl3_train.py": 1,  # own outputs: rl/
    "research/lib/rl4_sup.py": 1,  # own outputs: rl/
    "research/lib/rl4_train.py": 1,  # own outputs: rl/
    "research/lib/rl_data.py": 1,  # own outputs: rl/
    "research/lib/rl_eval.py": 3,  # own outputs: rl/
    "research/lib/rl_report.py": 4,  # own outputs: rl/
    "research/lib/rl_train.py": 1,  # own outputs: rl/
    "research/lib/seasonal1.py": 1,  # own outputs: runs/
    "research/lib/shortsleeve1.py": 1,  # own outputs: runs/
    "research/lib/trend_1926.py": 1,  # own outputs: runs/
    "research/lib/trend_tune_anatomy.py": 2,  # own outputs: runs/
    "research/lib/trend_tune_b.py": 1,  # own outputs: runs/
    "research/lib/trend_where_1926.py": 1,  # own outputs: runs/
    "research/lib/wide3_pageviews.py": 1,  # writer: its downloads (readers use held_data)
}


def code_only(text: str) -> str:
    """The source with comments and docstrings (a string that is a whole statement) blanked."""
    lines = [list(x) for x in text.splitlines(keepends=True)]
    prev = tokenize.INDENT  # the start of the file counts as the start of a statement
    starts = (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT)
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type == tokenize.COMMENT or (tok.type == tokenize.STRING and prev in starts):
            (r0, c0), (r1, c1) = tok.start, tok.end
            for r in range(r0, r1 + 1):
                a = c0 if r == r0 else 0
                b = c1 if r == r1 else len(lines[r - 1])
                for k in range(a, b):
                    if lines[r - 1][k] != "\n":
                        lines[r - 1][k] = " "
        if tok.type not in (tokenize.COMMENT, tokenize.NL):
            prev = tok.type
    return "".join("".join(x) for x in lines)


def hits(text: str) -> int:
    code = code_only(text)
    n = len(DIRECT.findall(code)) + alias_hits(code)
    if BINDS_DATA.search(code):
        n += len(BARE_DATA.findall(code))
    return n


def counts() -> dict[str, int]:
    out = {}
    for base in SCANNED:
        for p in sorted((ROOT / base).rglob("*.py")):
            n = hits(p.read_text())
            if n:
                out[p.relative_to(ROOT).as_posix()] = n
    return out


def test_no_new_direct_reads_of_research_data() -> None:
    found = counts()
    new = {f: n for f, n in found.items() if n > ALLOWED.get(f, 0)}
    assert not new, (
        "code reads the gitignored research/data/ directly: "
        + ", ".join(f"{f} ({n}, allowed {ALLOWED.get(f, 0)})" for f, n in new.items())
        + ". Read P0 bars through harness.bar_path/find_bar/load_raw/load_history, older downloads"
        " through harness.held_data, new data from the cache root."
    )


def test_the_detector_sees_each_form() -> None:
    bad = [
        'p = RESEARCH / "data" / "adj" / f"{s}.csv"\n',
        'p = Path(__file__).resolve().parents[1] / "data"\n',
        'p = ROOT / "research" / "data" / "rl"\n',
        'p = harness.DATA / "adj" / "SPY.csv"\n',
        'bars = data.load(harness.RESEARCH, "IRX", harness.UNIVERSE)\n',
        'open("research/data/bars/SPY.csv")\n',
        'from harness import DATA, TRAIN_END\np = DATA / "bars"\n',
        "p = RESEARCH / 'data' / 'adj'\n",
        'p = Path(__file__).resolve().parent.parent / "data" / "adj"\n',
        'p = RESEARCH.joinpath("data", "adj")\n',
        'p = os.path.join(RESEARCH, "data", "adj")\n',
        # aliases and other spellings (data-paths-3)
        'import harness as h\np = h.DATA / "adj"\n',
        'import eu1_data as ed\np = ed.DATA / "bars"\n',
        'from harness import DATA as D\np = D / "adj"\n',
        'from harness import TRAIN_END, DATA as D\np = D / "adj"\n',
        'R = harness.RESEARCH\np = R / "data" / "adj"\n',
        'import harness as h\nR = h.RESEARCH\np = R.joinpath("data", "adj")\n',
        'base = ROOT / "research"\np = base / "data" / "adj"\n',
        'base: Path = ROOT / "research"\np = os.path.join(base, "data")\n',
        'p = h.RESEARCH / "data"\n',
        'p = os.path.join(h.RESEARCH, "data")\n',
        'bars = data.load(h.RESEARCH, "IRX", h.UNIVERSE)\n',
        'p = Path(ROOT, "research", "data", "adj")\n',
        'p = os.path.join(ROOT, "research", "data")\n',
        'p = Path(f"{ROOT}/research/data/adj")\n',
        'p = Path(f"{RESEARCH}/data/adj")\n',
        'p = getattr(harness, "DATA") / "adj"\n',
    ]
    for text in bad:
        assert hits(text) >= 1, text
    ok = [
        '"""Reads research/data/adj (old docstring)."""\nx = 1\n',
        "p = harness.bar_path('SPY', 'adj')  # was research/data/adj\n",
        'p = harness.held_data("oni/oni.ascii.txt")\n',
        'p = cache_root() / "data-wide-1" / "x"\n',
        'DATA = cache_root() / "other"\nq = DATA / "x"\n',
        'rows = json.loads(t)["data"]\n',
        'import harness as h\nbars = h.load_history("train")\np = h.held_data("kp")\n',
        'R = harness.RESEARCH\np = R / "results" / "x.md"\n',
        'from harness import DATA_SET as D\nq = D / "x"\n',
        'L.append("see `research/data-long-4.md`")\n',
        'p = ROOT / "research" / "data-wide-1.md"\n',
        'cfg = {"research": 1, "data": 2}\n',
    ]
    for text in ok:
        assert hits(text) == 0, text
