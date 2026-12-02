"""The pull-request warning for edits behind the daily fingerprint (Lane queue 5 (c)).

`scripts/strategy-edit-warning.py` gets the changed paths from `git diff --name-only -z` in
`.github/workflows/ci.yml`; it must name every file `run_daily.fingerprint` hashes, and only warn.
"""

from __future__ import annotations

import importlib.util
import inspect
import subprocess
import sys
from pathlib import Path
from types import ModuleType

from grimstrade import signals
from grimstrade.strategies import LIVE

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "strategy-edit-warning.py"
CI = ROOT / ".github" / "workflows" / "ci.yml"


def _script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("strategy_edit_warning", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _rel(obj: object) -> str:
    return Path(inspect.getfile(obj)).resolve().relative_to(ROOT).as_posix()  # type: ignore[arg-type]


def _run(paths: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input="\0".join(paths),
        capture_output=True,
        text=True,
        check=False,
    )


def test_every_fingerprinted_file_is_watched() -> None:
    files = {_rel(sys.modules[decide.__module__]) for decide in LIVE.values()} | {_rel(signals)}
    assert _script().touched(sorted(files)) == sorted(files)


def test_a_strategy_edit_warns_and_exits_zero() -> None:
    out = _run(["README.md", "src/grimstrade/strategies/presets.py", "src/grimstrade/signals.py"])
    assert out.returncode == 0
    warnings = [x for x in out.stdout.splitlines() if x.startswith("::warning ")]
    assert len(warnings) == 2
    assert any("file=src/grimstrade/strategies/presets.py," in w for w in warnings)


def test_other_edits_do_not_warn() -> None:
    out = _run(["src/grimstrade/gym.py", "research/lib/snaps.py", "tests/test_x.py"])
    assert out.returncode == 0
    assert "::warning" not in out.stdout


def test_a_crafted_file_name_cannot_inject_a_workflow_command() -> None:
    out = _run(
        ["src/grimstrade/strategies/x.py\n::error::boom", "src/grimstrade/strategies/a b.py"]
    )
    assert out.returncode == 0
    assert "::error" not in out.stdout
    assert "boom" not in out.stdout and "a b.py" not in out.stdout
    warnings = [x for x in out.stdout.splitlines() if x.startswith("::warning ")]
    assert warnings == [_script().UNUSUAL]


def test_the_pull_request_job_only_warns() -> None:
    text = CI.read_text()
    assert "\n  pull_request:\n" in text
    job = text.split("\n  strategy-fingerprint:\n", 1)[1]
    assert "if: github.event_name == 'pull_request'" in job
    assert "continue-on-error: true" in job
    assert "shell: bash" in job
    assert "scripts/strategy-edit-warning.py" in job
    assert "secrets." not in job and "runs-on: ubuntu-latest" in job
    check = text.split("\n  check:\n", 1)[1].split("\n  strategy-fingerprint:\n", 1)[0]
    assert "if: github.event_name != 'pull_request'" in check
