"""Research imports must not change what the runner tests see (eng-red-main, 2026-12-02).

research/lib/harness.py (and many research libs) used to register extra symbols in the in-process
`grimstrade.data.UNIVERSE` when imported, so the gym could replay them. Test modules that import
research code at collection time (tests/test_w41neg1.py) or in a module fixture without undoing
it (tests/test_insure1709.py) leaked those symbols into every later test module: the runner
tests then fetched 33 symbols instead of six and 23 of them failed. tests/conftest.py resets
the universe and unloads research modules around every test module.

Since eng-universe-1 the root cause is gone: research keeps its own universe
(`harness.UNIVERSE`) and passes it to the gym as `universe=`; importing any research module
leaves `data.UNIVERSE` at the live six. The conftest reset stays as belt-and-braces.
"""

from __future__ import annotations

import json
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


def test_importing_the_research_harness_keeps_the_live_universe() -> None:
    """The harness has its own universe (the live six plus its extras); the global stays put."""
    code = (
        f"import sys; sys.path.insert(0, {str(REPO / 'research' / 'lib')!r}); import harness; "
        "from grimstrade import data; print(len(data.UNIVERSE), len(harness.UNIVERSE), "
        "harness.UNIVERSE is data.UNIVERSE)"
    )
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True, cwd=REPO
    )
    live, research, same = out.stdout.split()[-3:]
    assert int(live) == len(LIVE)
    assert int(research) > len(LIVE)
    assert same == "False"


# Imports every research/lib module in one process (output silenced, argv emptied) and prints
# the modules that changed `data.UNIVERSE`, then the universe at the end. A module whose optional
# dependency (torch, numba, ...) is not installed, or that needs the local data cache at import
# (GRIMSTRADE_DATA / macro.local.json / the P0 held copy, absent in CI), is skipped; any other
# import error fails.
_IMPORT_ALL = """
import importlib, io, json, sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

lib = Path(sys.argv[1])
sys.path.insert(0, str(lib))
sys.argv = sys.argv[:1]
from grimstrade import data

grew, broken = [], []
for p in sorted(lib.glob("*.py")):
    before = dict(data.UNIVERSE)
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            importlib.import_module(p.stem)
    except ModuleNotFoundError as e:
        if (e.name or "").split(".")[0] in {p2.stem for p2 in lib.glob("*.py")}:
            broken.append(f"{p.stem}: {e}")
    except FileNotFoundError as e:
        # needs the local data cache at import (CI has none): not a universe question
        if not any(k in str(e) for k in ("GRIMSTRADE_DATA", "macro.local.json", "[p0] held_dir")):
            broken.append(f"{p.stem}: FileNotFoundError: {e}")
    except BaseException as e:
        broken.append(f"{p.stem}: {type(e).__name__}: {e}")
    if data.UNIVERSE != before:
        grew.append(p.stem)
print(json.dumps({"grew": grew, "broken": broken, "universe": data.UNIVERSE}))
"""


def test_importing_every_research_module_keeps_the_live_universe() -> None:
    """No research/lib module adds to (or changes) the global universe when imported. The
    subprocess runs under the open audit (p8-audit-ci, restricted-audit-2), flags unset:
    importing any module reads no P8, P0 or P2 path (a refusal lands in `broken`, or exits 3 if a
    module swallowed it)."""
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("PYTEST_")
        and k
        not in ("GRIMSTRADE_P8_REPRODUCE", "GRIMSTRADE_P0_REPRODUCE", "GRIMSTRADE_P10_REPRODUCE")
    }
    lib = REPO / "research" / "lib"
    out = subprocess.run(
        [sys.executable, str(lib / "p8audit.py"), "-c", _IMPORT_ALL, str(lib)],
        capture_output=True,
        text=True,
        check=True,
        cwd=REPO,
        env=env,
        timeout=600,
    )
    got = json.loads(out.stdout.strip().splitlines()[-1])
    assert got["grew"] == []
    assert got["broken"] == []
    assert got["universe"] == LIVE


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
