"""Research imports must not change what the runner tests see (eng-red-main, 2026-12-02).

research/lib/harness.py (and many research libs) register extra symbols in the in-process
`grimstrade.data.UNIVERSE` when imported, so the gym can replay them. Test modules that import
research code at collection time (tests/test_w41neg1.py) or in a module fixture without undoing
it (tests/test_insure1709.py) leaked those symbols into every later test module: the runner
tests then fetched 33 symbols instead of six and 23 of them failed. tests/conftest.py now resets
the universe and unloads research modules around every test module.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

from grimstrade import data

REPO = Path(__file__).resolve().parents[1]
LIVE = {
    "BTC": data.CRYPTO,
    "ETH": data.CRYPTO,
    **dict.fromkeys(("SPY", "QQQ", "GLD", "TLT"), data.ETF),
}


def test_a_test_module_starts_from_the_six_live_assets() -> None:
    # In a full run, test modules that import research code at collection time have already
    # run by now; this fails if their registrations reach this module.
    assert data.UNIVERSE == LIVE


def test_importing_the_research_harness_does_extend_the_universe() -> None:
    """The reason for the reset: without it, this registration is process-wide."""
    code = (
        f"import sys; sys.path.insert(0, {str(REPO / 'research' / 'lib')!r}); import harness; "
        "from grimstrade import data; print(len(data.UNIVERSE))"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True, cwd=REPO
    )
    assert int(out.stdout.split()[-1]) > len(LIVE)


def test_runner_tests_pass_after_a_module_that_registers_research_symbols() -> None:
    """The exact order that failed on main: a research module fixture, then the runner."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("PYTEST_")}
    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "tests/test_insure1709.py",
            "tests/test_run_daily.py",
        ],
        capture_output=True,
        text=True,
        cwd=REPO,
        env=env,
    )
    assert run.returncode == 0, run.stdout[-2000:]
