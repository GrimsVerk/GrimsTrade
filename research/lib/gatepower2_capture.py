"""Lane gate-power-2, step 1: capture every gate's own fit calls (research/cards/gate-power-2.md;
card pushed before this script's first run).

Runs one gate module as `__main__` (its own code path, no copies) with the two shared fit
functions wrapped, `gatepower.dk_fit` and `wide11_events.ols_dk`, and records each call's design
(x, y, period, lags, dose column or all t's). Network is blocked in-process; file writes aimed
inside the repo are redirected to a scratch sink so the gate's own result files stay untouched.
Recording stops after MAX_CALLS calls (the true fit and its placebos come first in every gate
main seen; later calls are shown cells and post hoc checks).

    uv run python -I research/lib/gatepower2_capture.py <module> [argv ...]   # -> cache pickle

Cached inputs are untrusted downloads: run with `python -I`.
"""

from __future__ import annotations

import builtins
import io
import os
import pickle
import runpy
import socket
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
MAX_CALLS = 400


class Enough(Exception):
    """Raised inside the gate once MAX_CALLS calls are recorded."""


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(REPO / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / "gate-power-2" / "capture"
    c.mkdir(parents=True, exist_ok=True)
    return c


def _block_network() -> None:
    def refuse(*_a: Any, **_k: Any) -> Any:
        raise OSError("gate-power-2: network blocked (offline re-run)")

    socket.socket.connect = refuse  # type: ignore[method-assign]
    socket.create_connection = refuse  # type: ignore[assignment]
    socket.getaddrinfo = refuse  # type: ignore[assignment]


def _redirect_writes(sink: Path) -> None:
    orig = io.open
    repo = str(REPO)

    def guarded(file: Any, mode: str = "r", *a: Any, **k: Any) -> Any:
        if isinstance(file, (str, os.PathLike)) and any(c in mode for c in "wax+"):
            p = os.path.abspath(os.fspath(file))
            if p.startswith(repo + os.sep):
                q = sink / os.path.relpath(p, repo)
                q.parent.mkdir(parents=True, exist_ok=True)
                file = str(q)
        return orig(file, mode, *a, **k)

    builtins.open = guarded
    io.open = guarded  # type: ignore[assignment]


def run(module: str, argv: list[str]) -> None:  # pragma: no cover - needs the cache
    out = cache_dir()
    sink = out.parent / "sink" / module
    sink.mkdir(parents=True, exist_ok=True)
    _block_network()
    _redirect_writes(sink)
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(REPO / "src"))
    import gatepower as gpw
    import wide11_events as e11

    calls: list[dict[str, Any]] = []
    o_dk, o_ols = gpw.dk_fit, e11.ols_dk

    def dk(x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int, j: int) -> Any:
        res = o_dk(x, y, period, lags, j)
        calls.append({"f": "dk", "x": np.array(x, float), "y": np.array(y, float),
                      "p": np.asarray(period), "lags": int(lags), "j": int(j),
                      "b": float(res[0]), "t": float(res[1])})  # fmt: skip
        if len(calls) >= MAX_CALLS:
            raise Enough
        return res

    def ols(cols: Any, y: np.ndarray, week: np.ndarray, lags: int) -> Any:
        res = o_ols(cols, y, week, lags)
        calls.append({"f": "ols", "x": np.column_stack([np.asarray(c, float) for c in cols]),
                      "y": np.array(y, float), "p": np.asarray(week), "lags": int(lags),
                      "j": -1, "bs": np.asarray(res[0]), "ts": np.asarray(res[1])})  # fmt: skip
        if len(calls) >= MAX_CALLS:
            raise Enough
        return res

    gpw.dk_fit = dk  # type: ignore[assignment]
    e11.ols_dk = ols  # type: ignore[assignment]
    t0 = time.time()
    err = ""
    sys.argv = [module, *argv]
    try:
        runpy.run_module(module, run_name="__main__", alter_sys=True)
    except Enough:
        err = "stopped at MAX_CALLS"
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a gate's failure is data here
        err = f"{type(e).__name__}: {str(e)[:300]}"
    tag = "_".join([module, *argv]).replace("/", "-")
    with (out / f"{tag}.pkl").open("wb") as f:
        pickle.dump({"module": module, "argv": argv, "calls": calls, "err": err,
                     "secs": time.time() - t0}, f)  # fmt: skip
    print(f"{tag}: {len(calls)} calls, {time.time() - t0:.0f}s, {err or 'ok'}", file=sys.__stdout__)


if __name__ == "__main__":  # pragma: no cover
    run(sys.argv[1], sys.argv[2:])
