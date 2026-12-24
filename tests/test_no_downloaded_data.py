"""Guard: no downloaded data file is committed (owner data rule 2026-12-08; data-audit-1).

Downloaded data (raw or lightly processed vendor rows, or files that rebuild them) lives only in
the local cache. The repo holds code, records and our own computed results. This test fails when a
tracked file looks like data and is not one of our own results:

1. A data-like extension (CSV, spreadsheet, archive, parquet, JSON, ...) outside the areas that
   hold our own results (`OWN_AREAS`, `OWN_PATHS`).
2. Any tracked file above `MAX_BYTES`, except the append-only logs in `BIG_OK`.
3. A CSV anywhere (results areas included) whose header looks like price bars.

Files that were already on the tree when the guard was added are allowed by content hash only
(`GRANDFATHERED`), so this file names no source. Each is listed for removal in data-audit-1's
proposal: real rows become synthetic fixtures, vendor-shaped synthetic fixtures get neutral names.
A changed file gets a new hash and fails again, so nothing new can hide behind an old entry.

A new fixture must be synthetic (made-up numbers in the vendor's shape). To add one, put its
sha256 in `GRANDFATHERED` with the category "synthetic" and say so in the PR; never add real rows.

4. No tracked text file names a private source (owner data rule 3). The names are private too, so
   they are not in this file: they come from the `[guard]` table of the private registry
   (`<private_dir>/datasets.toml`, via `grimstrade.privdata`) plus every URL host in that registry.
   Without `local.toml` or that table the check FAILS and says why, except on CI (the `CI`
   environment variable, which GitHub Actions sets), where it skips: a lane checkout without the
   registry must not report the guard as passing (review-nits-1). Commit messages and branch
   names are out of reach of a tree test (the push hook covers those).

   Names match as substrings, without regard to case (CoS 2026-12-09; names-pass-4's matcher;
   names-ids-4): joined by `_`, `-`, digits or a case change they still count. A hit is excused
   only when the whole ASCII run of letters and digits around it is a digest (7+ hex characters
   with a digit) or is on the registry's `allow_runs` list (ordinary words, open sources' own
   labels) and is not the name itself in capitals; or when its line, or its research key, is on
   the registry's dated `existing` note (file and line hash, or key hash; never the matched text in
   public; kept until the clean-up stage 3). A new or edited line has no excuse but `allow_runs`.
   The registry's `patterns` are matched as written. Every research key the record would take from
   the tree (`ledger.tree_research_keys`: rows of `research/tries.md` and of the register, ideas of
   `research/ideas.md`) is checked the same way wherever its row sits (register-redact-2), with
   the `patterns` in any case too (the record keeps keys in lower case); a key listed in
   `ledger.REDACTED_KEYS` is skipped, since the record keeps only its opaque id, and so is an idea
   listed in `ledger.REDACTED_IDEAS` (its `idea-` id; register-redact-3).
"""

import gzip
import hashlib
import json
import os
import re
import subprocess
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NoReturn
from urllib.parse import urlsplit

import pytest

from grimstrade import data, ledger, privdata, publish

ROOT = Path(__file__).resolve().parents[1]

DATA_EXT = {
    ".csv",
    ".tsv",
    ".psv",
    ".dat",
    ".parquet",
    ".feather",
    ".arrow",
    ".xlsx",
    ".xlsm",
    ".xls",
    ".ods",
    ".zip",
    ".gz",
    ".bz2",
    ".xz",
    ".7z",
    ".tar",
    ".tgz",
    ".h5",
    ".hdf5",
    ".npz",
    ".npy",
    ".pkl",
    ".pickle",
    ".db",
    ".sqlite",
    ".dta",
    ".sav",
    ".sas7bdat",
    ".json",
    ".jsonl",
    ".ndjson",
    ".xml",
    ".pdf",
}

# Our own computed results: (path prefix, allowed suffixes).
OWN_AREAS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("research/results/", (".json",)),
    ("research/register/returns/", (".csv.gz",)),
    ("research/register/", (".json", ".jsonl")),
    ("research/forward/", (".jsonl",)),
)
OWN_PATHS = {
    "research/tries-shape.jsonl",  # moments of our own tries
    "research/results/panic-words-counts.csv",  # our own monthly word counts (statistics)
    "research/results/news-pessimism-day-counts.csv",  # our own yearly word counts (statistics)
    "tests/fixtures/golden_simulate.json",  # our own simulator output
    ".claude/settings.json",  # tool config
    # the power desk's own weights: which weather grid cells speak for which price zone, computed by
    # power/masks.py from open map shapes and hand-typed city sizes. No prices, no weather.
    "power/masks.json",
    # the result of the power desk's one sealed test: our own error averages per price zone and
    # year, and the paper battery's yearly results. No price of any hour or day.
    "power/SEALED.json",
    # per contract, two counts of hours and two rounded sums of USD volume since listing, computed
    # from the publisher's bars (perpmix/README.md). No price, and no bar can be recovered.
    "perpmix/history.json",
    "perpmix/FROZEN.json",  # code fingerprints
}

# Metadata, not data: these files describe downloads (where from, when, how many rows, digests)
# and hold no downloaded values. Allowed by path; the price-bar header check still applies, and a
# CSV here must carry a sha256 column (`test_metadata_csvs_are_manifests`).
METADATA_PATHS = {
    # fingerprints of the power desk's frozen files (scripts/sync-power.sh); no values.
    "power/FROZEN.json": "code fingerprints",
    # paper-trail provenance log: source, first/last day and row count per run (no values).
    data.SOURCES_LOG.as_posix(): "sources log",
    # digests of the private-mode state files (publish.allowed_paths; hashes only).
    publish.STATE_DIGESTS.as_posix(): "state digests",
    # cache manifest of a retired source (P8): id, publisher, cache path, URL, bytes, sha256.
    "research/p8-resource-1-manifest.csv": "download manifest",
    # release calendar of a public-domain central-bank publisher: meeting and release dates, page
    # URL, bytes, sha256. Dates are our own release-dating work; no page text is stored.
    "research/results/fed-text-1-calendar.csv": "release calendar with digests",
    # release calendar of the FOMC Record of Policy Actions 1967-1992 (policy-calendar-1):
    # meeting and release dates, evidence type, PDF URL, file name and sha256. No document text
    # is stored (the notes column holds our own dating remarks only).
    "research/results/policy-calendar-1.csv": "release calendar",
}

MAX_BYTES = 1_000_000
BIG_OK = {"research/tries.md", "research/register/tries.jsonl"}  # append-only logs

BAR_COLUMNS = {"open", "high", "low", "close", "adj close", "adj_close", "volume", "vwap"}

# sha256 of the content -> category. Present when the guard was added (2026-12-08); remove later.
GRANDFATHERED = {
    "23cc7ba0a1b1dfde69d960f5f7ab4f15c704476c180b63e79111840f5c722fdc": "real rows (public domain)",
    "a2a08376ebfb9c47dcfd00bd06da1130c9d3300887c050ffa0b0e75051ad721c": "real rows (public domain)",
    "a303d29c6f6cba66588b8644bd8c78ff875e2a3602d6e2ed141e5b177262627a": "real rows (open licence)",
    "a08da4e0f43f80b9593254b0cfb7a1e1e530bd06ff41187f3b2ffd1fc7c00a7b": "transcribed values",
    "e405bc15e6d298c83d5a6a6082870a303079f2a52b2b0f02cd063a8b649796ef": "synthetic, vendor-named",
    "e1b459ec88efd2e60afcc6eebb92de2e5c73af7201cb8f791fa22535d1619308": "synthetic, vendor-named",
    "d62f21c6cdaa32fa94736fe1b2b14237592d1661a7bd93adb868c23220f77420": "synthetic",
    "2a43716a24ff3bdd8fa92605046be8b40198c0ac94d41527203063f680387c5f": "synthetic",
    # Added after main moved (merge of 2026-12-08). Three made-up market-feed fixtures (round
    # numbers) for the dormant private-store path, and one hand-read dividend correction row (the
    # runner's documented correction path; real value, flagged in data-audit-1 for the lead).
    "49ed027b97455e2cbe3ea9ff7a99f5fdf4d25bcc65a7d94328456f974e9945e5": "synthetic",
    "c0989a294e1d711f180373848c49656dea9d3d31b6181f44efa2f13471e37eda": "synthetic",
    "96011582aa456d5b16248d26b1b3da46386027b856f3004a8ef978882b3013f2": "synthetic",
    "42f6aeeb33a3152ac4bd61ea26dea0075f65ed497e54452cd596fca6b693750d": "real row (correction)",
}


def tracked() -> list[str]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    return [p for p in out.decode().split("\0") if p and (ROOT / p).is_file()]


def suffix(path: str) -> str:
    name = path.rsplit("/", 1)[-1].lower()
    if name.endswith(".csv.gz"):
        return ".csv.gz"
    return "." + name.rsplit(".", 1)[-1] if "." in name else ""


def data_like(path: str) -> bool:
    s = suffix(path)
    return s in DATA_EXT or s == ".csv.gz"


def own(path: str) -> bool:
    if path in OWN_PATHS or path in METADATA_PATHS:
        return True
    s = suffix(path)
    return any(path.startswith(pre) and s in ok for pre, ok in OWN_AREAS)


def sha256(path: str) -> str:
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def header(path: str) -> str:
    raw = (ROOT / path).read_bytes()
    if path.lower().endswith(".gz"):
        with gzip.open(ROOT / path, "rb") as f:
            raw = f.read(4096)
    return raw[:4096].decode("utf-8", "replace").splitlines()[0] if raw else ""


def looks_like_bars(line: str) -> bool:
    cols = {c.strip().strip('"').lower() for c in line.replace("\t", ",").split(",")}
    return len(cols & BAR_COLUMNS) >= 3


def stray_data(paths: list[str]) -> list[str]:
    return [p for p in paths if data_like(p) and not own(p) and sha256(p) not in GRANDFATHERED]


def too_big(paths: list[str]) -> list[str]:
    return [p for p in paths if p not in BIG_OK and (ROOT / p).stat().st_size > MAX_BYTES]


def bar_csvs(paths: list[str]) -> list[str]:
    return [
        p
        for p in paths
        if suffix(p) in {".csv", ".csv.gz", ".tsv"}
        and sha256(p) not in GRANDFATHERED
        and looks_like_bars(header(p))
    ]


def test_no_new_data_like_file() -> None:
    bad = stray_data(tracked())
    assert not bad, (
        "data-like files outside our own results (downloaded data stays in the local cache; "
        f"synthetic fixtures need a GRANDFATHERED hash): {bad}"
    )


def test_no_big_file() -> None:
    bad = too_big(tracked())
    assert not bad, f"tracked files above {MAX_BYTES} bytes: {bad}"


def test_no_price_bar_csv() -> None:
    bad = bar_csvs(tracked())
    assert not bad, f"CSV files with price-bar headers: {bad}"


def test_metadata_csvs_are_manifests() -> None:
    for p in METADATA_PATHS:
        if suffix(p) == ".csv" and (ROOT / p).is_file():
            cols = {c.strip().lower() for c in header(p).split(",")}
            assert "sha256" in cols, f"{p} is allowed as a manifest but has no sha256 column"


# --- 4. private source names ---------------------------------------------------------------

# The append-only log `research/tries.md`: rows up to this line were written before the guard
# (2026-12-08) and may not be edited (research/README.md); later rows are checked like every other
# file, and the keys of every row, old ones too, by `test_no_private_source_in_research_keys`.
# The register is not listed: it is regenerated and sorted by time, so a row written earlier but
# pushed later lands above any fixed line (register-redact-2); every register line is checked, its
# pre-guard hits being redacted (`ledger.REDACTED_KEYS`, stage 2).
LOG_CHECKED_FROM = {"research/tries.md": 5844}


def _strings(x: Any) -> Iterator[str]:
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def name_patterns(registry: dict[str, Any]) -> list[tuple[str, re.Pattern[str]]]:
    """(term, pattern) for every name of the registry's `[guard]` table (`words`, `case_words`)
    and every URL host in it: a substring in any case, the parts of a multi-word name joined by
    any run of spaces, `_` or `-`; then the table's `patterns` as written."""
    g = registry["guard"]
    hosts = {urlsplit(s).hostname for s in _strings(registry) if s.startswith(("http:", "https:"))}
    terms = [*g.get("words", []), *sorted(h for h in hosts if h), *g.get("case_words", [])]
    pats = [
        (t, re.compile(r"[\s_\-]*".join(re.escape(p) for p in re.split(r"[\s\-]+", t)), re.I))
        for t in terms
    ]
    pats += [("", re.compile(p)) for p in g.get("patterns", [])]
    return pats


def key_patterns(registry: dict[str, Any]) -> list[tuple[str, re.Pattern[str]]]:
    """`name_patterns` for research keys: the record keeps a key in lower case, so the registry's
    `patterns` match it without regard to case too (a pattern written with capitals would
    otherwise never hit a key; register-redact-3)."""
    return [(t, p if t else re.compile(p.pattern, re.I)) for t, p in name_patterns(registry)]


@dataclass(frozen=True)
class Excuses:
    """What excuses a hit (registry `[guard]`): `allow_runs` (the whole ASCII run of letters and
    digits around a hit, lower case; never the name itself in capitals) and the dated `existing`
    lines (`"<path> <sha256 of the line>"`)."""

    runs: frozenset[str] = frozenset()
    lines: frozenset[str] = frozenset()


NO_EXCUSES = Excuses()
HEX_RUN = re.compile(r"[0-9a-fA-F]{7,}")  # a digest or id: not text (with a digit)


def excuses(registry: dict[str, Any]) -> Excuses:
    g = registry["guard"]
    return Excuses(
        frozenset(str(w).lower() for w in g.get("allow_runs", [])),
        frozenset(g.get("existing", {}).get("lines", []))
        | frozenset(g.get("existing", {}).get("keys", [])),
    )


def _run(s: str, a: int, b: int) -> str:
    while a > 0 and s[a - 1].isascii() and s[a - 1].isalnum():
        a -= 1
    while b < len(s) and s[b].isascii() and s[b].isalnum():
        b += 1
    return s[a:b]


def hits(text: str, pats: list[tuple[str, re.Pattern[str]]], ex: Excuses = NO_EXCUSES) -> bool:
    """True if `text` holds a private name that no allowed run excuses."""
    for term, pat in pats:
        for m in pat.finditer(text):
            if not term:
                return True  # a registry pattern: no excuse
            run = _run(text, m.start(), m.end())
            if HEX_RUN.fullmatch(run) and any(c.isdigit() for c in run):
                continue
            if run.lower() in ex.runs and run != term.upper():
                continue
            return True
    return False


def line_key(path: str, line: str) -> str:
    return f"{path} {hashlib.sha256(line.encode()).hexdigest()}"


def key_key(idea: str, variant: str) -> str:
    return "key " + hashlib.sha256(f"{idea}\n{variant}".encode()).hexdigest()


def no_registry(why: str) -> NoReturn:
    """Skip on CI (GitHub Actions sets `CI`; it has no private registry by design); anywhere else
    fail, so a checkout without the registry never reports the private-name guard as passing."""
    if os.environ.get("CI"):
        pytest.skip(f"private-name check needs the private registry ({why}); skipped on CI")
    pytest.fail(
        f"private-name check needs the private registry ({why}). Copy local.toml.example to "
        "local.toml and set private_dir to the private registry's folder (an absolute path in a "
        "lane worktree); only CI may skip this check",
        pytrace=False,
    )


def private_registry() -> dict[str, Any]:
    try:
        path = privdata.registry_path()
    except privdata.PrivateDataError as e:
        no_registry(str(e))
    if not path.exists():
        no_registry("datasets.toml not found")
    with path.open("rb") as f:
        reg = tomllib.load(f)
    if not isinstance(reg.get("guard"), dict):
        no_registry("the private registry has no [guard] table")
    return reg


def named(
    paths: list[str],
    pats: list[tuple[str, re.Pattern[str]]],
    ex: Excuses = NO_EXCUSES,
    root: Path = ROOT,
) -> list[str]:
    """`path:line` for each tracked text line that matches a private name (names not shown)."""
    found = []
    for p in paths:
        raw = (root / p).read_bytes()
        if b"\0" in raw[:8192]:
            continue
        start = LOG_CHECKED_FROM.get(p, 1)
        for i, line in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
            if i >= start and hits(line, pats, ex) and line_key(p, line) not in ex.lines:
                found.append(f"{p}:{i}")
    return found


# Exactly an opaque id, nothing after it: a key that only starts like one is checked as text.
OPAQUE_ID = re.compile(re.escape(ledger.OPAQUE_PREFIX) + "[0-9a-f]{12}")
IDEA_ID = re.compile(re.escape(ledger.IDEA_PREFIX) + "[0-9a-f]{12}")


def named_keys(
    keys: dict[str, list[tuple[str, str]]],
    pats: list[tuple[str, re.Pattern[str]]],
    ex: Excuses = NO_EXCUSES,
) -> list[str]:
    """`path row n` for each research key (idea, variant) that matches a private name; an opaque
    id (`ledger.OPAQUE_PREFIX` for a variant, `ledger.IDEA_PREFIX` for an idea; register-redact-3)
    is what the record keeps for a listed key and is not checked."""
    found = []
    for rel, rows in keys.items():
        for n, (idea, variant) in enumerate(rows, 1):
            if key_key(idea, variant) in ex.lines:
                continue
            text = "" if OPAQUE_ID.fullmatch(variant) else variant
            name = "" if IDEA_ID.fullmatch(idea) else idea
            if hits(name, pats, ex) or hits(text, pats, ex):
                found.append(f"{rel} row {n}")
    return found


def test_no_private_source_named() -> None:
    reg = private_registry()
    bad = named(tracked(), name_patterns(reg), excuses(reg))
    assert not bad, (
        "lines naming a private source (owner data rule 3; use the id and a plain-words label "
        f"from the private registry): {bad}"
    )


def test_name_check_matches_substrings(tmp_path: Path) -> None:
    reg = {
        "P0": {"url": "https://feed.example-vendor.test/v2/bars"},
        "guard": {
            "words": ["Acme Data"],
            "case_words": ["ZQX", "LEND", "BEEF"],
            "patterns": [r"\bq\d{4}\b"],
            "allow_runs": ["lending", "lend"],
        },
    }
    pats, ex = name_patterns(reg), excuses(reg)

    def hit(s: str) -> bool:
        return hits(s, pats, ex)

    assert hit("- requests: 12 to feed.example-vendor.test, robots.txt read")
    assert hit("source: acme data, monthly") and hit("the ZQX index") and hit("series q1234")
    assert hit("acme_data") and hit("acme-data") and hit("AcmeData") and hit("acme database")
    # joined forms count: separators, digits, case changes
    assert hit("zqx is lower case") and hit("ZQXY") and hit("zqx30") and hit("load_zqx")
    assert hit("pre-zqx") and hit("loadZqx")
    # an allowed run excuses only itself; the name itself in capitals is never excused
    assert not hit("bank lending rose") and not hit("they lend") and not hit("Lending")
    assert hit("the LEND series") and hit("lend_zqx") and hit("lend30")
    # digests are not text
    assert not hit("sha256 0a1b2c3beef4e5f60") and not hit("id src-1d2beef4a5b6")
    assert hit("beef_rate") and hit("beef30") and not hit("q12345")


def test_existing_lines_are_excused_by_path_and_hash(tmp_path: Path) -> None:
    reg: dict[str, Any] = {"guard": {"case_words": ["ZQX"]}}
    old = "the ZQX rule, as written before"
    (tmp_path / "a.md").write_text(old + "\nthe ZQX rule, new line\n")
    reg["guard"]["existing"] = {"date": "2026-12-09", "lines": [line_key("a.md", old)]}
    pats = name_patterns(reg)
    assert named(["a.md"], pats, excuses(reg), tmp_path) == ["a.md:2"]
    assert named(["a.md"], pats, root=tmp_path) == ["a.md:1", "a.md:2"]


def test_no_private_source_in_research_keys() -> None:
    """Every research key the record would take from this tree, wherever its row sits, matched as
    the record keeps it (lower case) with the same matcher (register-redact-2, names-ids-4)."""
    reg = private_registry()
    bad = named_keys(ledger.tree_research_keys(ROOT), key_patterns(reg), excuses(reg))
    assert not bad, (
        "research keys naming a private source (the record keeps them in lower case; reword the "
        "row, or list its key in ledger.REDACTED_KEYS by hash): " + ", ".join(bad)
    )


def test_missing_registry_fails_outside_ci_and_skips_on_ci(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def gone() -> Path:
        raise privdata.PrivateDataError("local.toml missing")

    monkeypatch.setattr(privdata, "registry_path", gone)
    monkeypatch.delenv("CI", raising=False)
    with pytest.raises(pytest.fail.Exception, match="only CI may skip"):
        private_registry()
    monkeypatch.setenv("CI", "true")
    with pytest.raises(pytest.skip.Exception, match="skipped on CI"):
        private_registry()


def test_rules_catch_examples(tmp_path: Path) -> None:
    assert data_like("data/bars/X.csv") and not own("data/bars/X.csv")
    assert data_like("research/results/x.parquet") and not own("research/results/x.parquet")
    assert own("research/results/x.json") and own("research/register/returns/x.csv.gz")
    assert not own("research/register/returns/x.csv")
    assert not data_like("research/x.md") and not data_like("src/grimstrade/x.py")
    assert looks_like_bars("date,open,high,low,close,volume")
    assert looks_like_bars('"Date"\t"Open"\t"High"\t"Low"\t"Close"')
    assert not looks_like_bars("source,idea,variant,start,sharpe,first_friday,micro_returns")
    assert not looks_like_bars("month,scans,articles,panic,crash,titles")


def test_every_register_line_and_every_research_key_is_checked(tmp_path: Path) -> None:
    """A row's position does not matter (register-redact-2): the register has no start line, and
    research keys are read from every row of the tree, as the record keeps them (lower case)."""
    assert ledger.RESEARCH_REGISTER not in LOG_CHECKED_FROM
    head = (
        "| UTC time | Idea | Variant | Kind | Period | From | To | Sharpe | Return | MaxDD "
        "| Turn |\n|---|---|---|---|---|---|---|---:|---:|---:|---:|\n"
    )
    rows = [
        "| 2026-01-01 00:00 | idea a | ZQX rule, window 20 | note | - | - | - | - | - | - | - |",
        "| 2026-01-02 00:00 | idea b | plain rule | note | - | - | - | - | - | - | - |",
    ]
    (tmp_path / "research" / "register").mkdir(parents=True)
    (tmp_path / ledger.RESEARCH_TRIES).write_text(head + "\n".join(rows) + "\n")
    reg_row = {"idea": "Idea C", "variant": "from Acme Data", "line": "| x |", "kind": "note"}
    (tmp_path / ledger.RESEARCH_REGISTER).write_text(json.dumps(reg_row) + "\n")
    (tmp_path / ledger.RESEARCH_IDEAS).write_text(
        "| Idea | Status |\n|---|---|\n| zqx carry | tested |\n| calm-vol | new |\n"
    )
    keys = ledger.tree_research_keys(tmp_path)
    assert keys[ledger.RESEARCH_TRIES][0] == ("idea a", "zqx rule, window 20")
    reg: dict[str, Any] = {"guard": {"words": ["Acme Data"], "case_words": ["ZQX"]}}
    bad = named_keys(keys, name_patterns(reg))
    assert bad == [
        f"{ledger.RESEARCH_TRIES} row 1",
        f"{ledger.RESEARCH_REGISTER} row 1",
        f"{ledger.RESEARCH_IDEAS} row 1",
    ]
    # An opaque id is what the record keeps for a listed key: not checked.
    keys[ledger.RESEARCH_TRIES][0] = ("idea a", ledger.OPAQUE_PREFIX + "0" * 12)
    assert f"{ledger.RESEARCH_TRIES} row 1" not in named_keys(keys, name_patterns(reg))
    # So is an idea's opaque id (register-redact-3).
    keys[ledger.RESEARCH_IDEAS][0] = (ledger.IDEA_PREFIX + "0" * 12, "")
    assert f"{ledger.RESEARCH_IDEAS} row 1" not in named_keys(keys, name_patterns(reg))
    keys[ledger.RESEARCH_IDEAS][0] = ("zqx carry", "")
    # A dated key note excuses an existing key, not a new one.
    reg["guard"]["existing"] = {"keys": [key_key("idea c", "from acme data")]}
    bad = named_keys(keys, name_patterns(reg), excuses(reg))
    assert (
        f"{ledger.RESEARCH_REGISTER} row 1" not in bad and f"{ledger.RESEARCH_IDEAS} row 1" in bad
    )


def test_research_keys_match_names_as_substrings() -> None:
    """register-redact-3: a name joined to other words by `_`, `-`, digits or a case change still
    counts in a research key (idea or variant); only an allowed whole run (never the name in
    capitals) or a digest excuses it; an opaque id is skipped. Made-up names."""
    reg = {
        "P0": {"url": "https://feed.example-vendor.test/v2/bars"},
        "guard": {
            "words": ["Acme Data"],
            "case_words": ["ZQX", "LEND", "BEEF"],
            "patterns": [r"\bq\d{4}\b"],
            "allow_runs": ["lending", "lend"],
        },
    }
    pats, ex = key_patterns(reg), excuses(reg)

    def hit(s: str) -> bool:
        return bool(named_keys({"k": [("idea", s)]}, pats, ex))

    assert hit("zqx30 h=4w") and hit("load_zqx") and hit("pre-zqx@spy") and hit("zqxy rule")
    assert hit("loadZqx") and hit("acme_data rule") and hit("acmedata") and hit("Q1234 rule")
    assert hit("from feed.example-vendor.test") and hit("the LEND series") and hit("lend30")
    assert not hit("bank lending rose") and not hit("they lend") and not hit("plain rule")
    assert not hit("digest 0a1b2beef3c4d5") and hit("beef30") and hit("beef_rate")
    assert named_keys({"k": [("zqx-call-1", "")]}, pats, ex)  # an idea name too
    assert not named_keys({"k": [(ledger.IDEA_PREFIX + "0a1b2c3d4e5f", "")]}, pats, ex)
    assert not named_keys({"k": [("idea", ledger.OPAQUE_PREFIX + "0a1b2c3d4e5f")]}, pats, ex)
    # only exactly an id is skipped: one followed by text is checked as text
    assert named_keys({"k": [(ledger.IDEA_PREFIX + "0a1b2c3d4e5f zqx", "")]}, pats, ex)
    assert named_keys({"k": [("idea", ledger.OPAQUE_PREFIX + "0a1b2c3d4e5f zqx")]}, pats, ex)
