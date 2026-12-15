"""The P8 open audit (p8-audit-ci, DECISIONS 2026-12-09): every test session runs under an audit
hook that refuses to open or list a P8-origin path unless GRIMSTRADE_P8_REPRODUCE names a gate
allowed for it. Offline: synthetic paths under a temporary root, so this runs in CI (no P8 copies,
no registry)."""

from __future__ import annotations

import ast
import contextlib
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO = Path(__file__).resolve().parents[1]
LIB = REPO / "research" / "lib"
ENV = "GRIMSTRADE_P8_REPRODUCE"


@pytest.fixture(autouse=True)
def _no_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENV, raising=False)


def _make(path: Path, monkeypatch: pytest.MonkeyPatch, gate: str) -> Path:
    """Write a synthetic file at `path` with the flag naming `gate` (writing is an open too)."""
    monkeypatch.setenv(ENV, gate)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x")
    monkeypatch.delenv(ENV)
    return path


def test_hook_installed_for_the_session(p8audit: ModuleType) -> None:
    """Without any root added: a `<P8` placeholder path (what p8path leaves without the registry,
    as in CI) is refused before the file system is asked."""
    with p8audit.expected() as got, pytest.raises(p8audit.P8AuditError):
        open("<P8>/api/latest/x.json")  # noqa: SIM115
    assert got == ["<P8 copies> (raw P8 copies)"]


@pytest.mark.parametrize(
    ("rel", "good", "bad"),
    [
        ("<P8>/api/latest/x.json", "W53", "W1"),
        ("hh-credit-1/<P8V>/2026-12-02/x_1.csv", "W90", "W1"),
        ("data-long-3/<P8V>/x.csv", "W63", "W34"),
        ("tally-3/W63-J-003.npz", "W63", "W66"),
        ("tally-5/A-W50.npz", "W50", "W53"),
        ("tally-2/W56-J2-003.npz", "W56", "W53"),
        ("gate-power-2/draws-b-v2/W74-003.npz", "W74", "W63"),
    ],
)
def test_synthetic_p8_paths_refused(
    rel: str, good: str, bad: str, tmp_path: Path, p8audit: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
) -> None:  # fmt: skip
    """A P8-origin path under the watched root opens only with the flag naming an allowed gate."""
    with p8audit.watching(tmp_path):
        f = _make(tmp_path / rel, monkeypatch, good)
        with p8audit.expected() as got:
            with pytest.raises(p8audit.P8AuditError):
                f.read_bytes()
            monkeypatch.setenv(ENV, bad)
            with pytest.raises(p8audit.P8AuditError):
                f.read_bytes()
            monkeypatch.setenv(ENV, f"W99, {good}")
            assert f.read_bytes() == b"x"
        assert len(got) == 2


def test_listing_refused(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    d = _make(tmp_path / "corp-credit-1" / "<P8V>" / "a_1.csv", monkeypatch, "W54").parent
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        with pytest.raises(p8audit.P8AuditError):
            os.listdir(d)
        with pytest.raises(p8audit.P8AuditError):
            list(d.glob("*.csv"))
        with pytest.raises(p8audit.P8AuditError):
            os.scandir(d)
        monkeypatch.setenv(ENV, "W54")
        assert [p.name for p in d.glob("*.csv")] == ["a_1.csv"]
    assert len(got) == 3


def test_registry_folder_name_refused_and_not_printed(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A folder named as the registry names P8's copies is raw P8; the record and the message show
    `<P8 copies>`, never the folder or series name."""
    monkeypatch.setattr(p8audit._snaps, "_p8_dir_names", lambda: ("<P8>", "<P8V>", "synthdir"))
    f = _make(tmp_path / "lane-x" / "synthdir-vintage" / "SERIESID_1.csv", monkeypatch, "W53")
    with (
        p8audit.watching(tmp_path),
        p8audit.expected() as got,
        pytest.raises(p8audit.P8AuditError) as err,
    ):
        f.read_text()
    assert got == ["<P8 copies> (raw P8 copies)"]
    assert "synthdir" not in str(err.value) and "SERIESID" not in str(err.value)


def test_swallowed_refusal_is_recorded(tmp_path: Path, p8audit: ModuleType) -> None:
    """A reader that catches the error still leaves a record (conftest fails the test on it)."""
    with (
        p8audit.watching(tmp_path),
        p8audit.expected() as got,
        contextlib.suppress(Exception),  # a reader that swallows every error
    ):
        (tmp_path / "tally-6" / "R76-J2-001.npz").read_bytes()
    assert got == ["R76-J2-001.npz (built from R76)"]


def test_dotdot_and_symlinks_inside_the_root_refused(
    tmp_path: Path, p8audit: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A P8 path reached by `..` from outside the root, by a relative path, or through a symlink
    inside the root (to a P8 folder or a P8-built file) is refused like the path itself."""
    root = tmp_path / "cache"
    raw = _make(root / "<P8V>" / "x.csv", monkeypatch, "W53")
    built = _make(root / "tally-6" / "W63-J-001.npz", monkeypatch, "W63")
    (root / "alias").symlink_to(raw.parent)
    (root / "plain.npz").symlink_to(built)
    (tmp_path / "out").mkdir()
    monkeypatch.chdir(tmp_path / "out")
    paths: list[str | Path] = [
        str(tmp_path / "out" / ".." / "cache" / "tally-6" / "W63-J-001.npz"),
        "../cache/tally-6/W63-J-001.npz",
        root / "alias" / "x.csv",
        root / "plain.npz",
    ]
    with p8audit.watching(root), p8audit.expected() as got:
        for p in paths:
            with pytest.raises(p8audit.P8AuditError):
                open(p).close()  # noqa: SIM115
        with pytest.raises(p8audit.P8AuditError):
            os.listdir(root / "alias")
    assert got == [
        "W63-J-001.npz (built from W63)",
        "W63-J-001.npz (built from W63)",
        "<P8 copies> (raw P8 copies)",
        "W63-J-001.npz (built from W63)",
        "<P8 copies> (raw P8 copies)",
    ]


def test_refusal_outside_every_test_fails_the_session(tmp_path: Path) -> None:
    """A refusal swallowed in a module-scoped fixture (outside the per-test window) still fails
    the session (conftest's `pytest_sessionfinish`)."""
    (tmp_path / "test_x.py").write_text(
        "import contextlib\nimport pytest\n\n"
        "@pytest.fixture(scope='module', autouse=True)\n"
        "def swallow():\n"
        "    with contextlib.suppress(Exception):\n"
        "        open('<P8>/x.csv')\n\n"
        "def test_ok():\n    pass\n"
    )
    env = {k: v for k, v in os.environ.items() if k != ENV and not k.startswith("PYTEST_")}
    env["PYTHONPATH"] = str(REPO / "tests")
    out = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "conftest",
         str(tmp_path / "test_x.py")],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=False, timeout=300,
    )  # fmt: skip
    assert out.returncode == 1, out.stdout[-2000:]
    assert "1 passed" in out.stdout
    assert "outside any test" in out.stdout and "<P8 copies>" in out.stdout


def test_other_paths_pass(tmp_path: Path, p8audit: ModuleType) -> None:
    """Open files pass under the watched root; P8-like names outside every watched root are not
    tested at all (a test's own temporary files)."""
    (tmp_path / "W63-J-000.npz").write_bytes(b"x")
    assert (tmp_path / "W63-J-000.npz").read_bytes() == b"x"
    with p8audit.watching(tmp_path), p8audit.expected() as got:
        for rel in ("french/2026-11-12/x.csv", "tally-2/W59-J-003.npz", "tally-5/A-W74.npz"):
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / rel).write_bytes(b"x")
            assert (tmp_path / rel).read_bytes() == b"x"
    assert got == []


def _direct_gates() -> set[str]:
    out: set[str] = set()
    for f in sorted(LIB.glob("*.py")):
        src = f.read_text()
        if "p8_guard(" not in src or f.stem == "snaps":
            continue
        for n in ast.walk(ast.parse(src)):
            if isinstance(n, ast.Call) and "p8_guard" in (
                getattr(n.func, "id", None),
                getattr(n.func, "attr", None),
            ):
                kw = {k.arg: k.value for k in n.keywords}
                g = n.args[1] if len(n.args) > 1 else kw.get("gate")
                if isinstance(g, ast.Constant) and isinstance(g.value, str):
                    out.add(g.value)
    return out


def test_raw_allowed_set_covers_every_guarded_reader(p8audit: ModuleType) -> None:
    """Every gate a guarded reader may read raw P8 copies for (its own id at the call site, or a
    reader set) also passes the hook: the hook never refuses a reproduction p8_guard allows."""
    s = p8audit._snaps
    direct = _direct_gates()
    assert len(direct) >= 10
    # corpcredit1.load_vintages picks its gate from the folder: W53, W54 or W55
    assert direct | {"W53", "W54", "W55"} <= s.P8_DIRECT_GATES
    raw = s.p8_allowed("raw")
    for serves in s.P8_READERS.values():
        assert serves <= raw
    assert s.p8_allowed("W63") == {"W63"}


def _run(tmp_path: Path, flag: str | None, *mode: str) -> subprocess.CompletedProcess[str]:
    code = "try:\n    open('<P8>/x.csv')\nexcept Exception as e:\n    print(type(e).__name__)\n"
    script = tmp_path / "lane.py"
    script.write_text(code)
    env = {k: v for k, v in os.environ.items() if k != ENV}
    if flag is not None:
        env[ENV] = flag
    args = ["-c", code] if mode == ("-c",) else [str(script)]
    return subprocess.run(
        [sys.executable, "-I", str(LIB / "p8audit.py"), *args],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=False, timeout=120,
    )  # fmt: skip


@pytest.mark.parametrize("mode", [(), ("-c",)])
def test_lane_script_runs_under_the_hook(tmp_path: Path, mode: tuple[str, ...]) -> None:
    """`python -I research/lib/p8audit.py <script>` (or `-c <code>`): the code runs as __main__
    under the hook; a refusal the script swallowed still makes the run exit 3."""
    out = _run(tmp_path, None, *mode)
    assert (out.returncode, out.stdout.strip()) == (3, "P8AuditError")
    assert "1 restricted path(s) refused: <P8 copies>" in out.stderr
    out = _run(tmp_path, "W53", *mode)
    assert (out.returncode, out.stdout.strip()) == (0, "FileNotFoundError")


def test_daily_runner_never_loads_the_hook() -> None:
    """The daily runner imports nothing from research/: neither p8audit nor snaps is loaded, so
    the hook is never installed in a daily run."""
    code = (
        "import sys, grimstrade.run_daily, grimstrade.publish\n"
        "bad = [n for n, m in sys.modules.items()\n"
        "       if 'research' in str(getattr(m, '__file__', ''))]\n"
        "print(bad)\n"
    )
    out = subprocess.run(
        [sys.executable, "-I", "-c", code], cwd=REPO, capture_output=True, text=True, check=True,
        timeout=120,
    )  # fmt: skip
    assert out.stdout.strip() == "[]"
    for f in (REPO / "src").rglob("*.py"):
        assert "p8audit" not in f.read_text(), f
