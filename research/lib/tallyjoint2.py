"""Lane tally-joint-2: tally-joint-1's J3s8 fallback re-run for W41n on the correct side
(research/cards/tally-joint-2.md; card pushed before this script's first run). Post hoc,
descriptive.

A (existing code path, fixed by tally-6): `tallyjoint1.run("W41n", "J3s8", ...)` unchanged in
every seed into the cache folder `tally-joint-2/codepath/`, then tally-joint-1's report code for
J3s8 with W41n's draws from there and W41n's / W50's own runs from `tally-6/`.
B (independent): `tallyjoint2_indep.py`, which calls none of the code under check for
anything with a sign or a tally; it reads the JST union stack (tally-2's stack fill) through
`tallyjoint1.Cluster` as data only.
This file runs A and compares A, B and the original. Cached files are untrusted downloads: run
with `python -I`.

    uv run python -I research/lib/tallyjoint2.py path 0 20      # A: W41n J3s8 batches
    uv run python -I research/lib/tallyjoint2_indep.py run 0 20 # B: W41n J3s8 batches
    uv run python -I research/lib/tallyjoint2.py report         # -> results/tally-joint-2.*
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
LANE = "tally-joint-2"


def cache(sub: str) -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / LANE / sub
    c.mkdir(parents=True, exist_ok=True)
    return c


def load_npz(folder: Path, tag: str) -> dict[str, np.ndarray]:  # pragma: no cover
    fs = sorted(folder.glob(f"{tag}-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    if not zs:
        return {}
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def run_path(b0: int, b1: int) -> None:  # pragma: no cover - needs the cache
    """A: tally-joint-1's W41n J3s8 batches on the fixed design, same seeds."""
    import tallyjoint1 as tj

    c = cache("codepath")
    tj.cache_dir = lambda: c  # type: ignore[assignment]
    tj.run("W41n", "J3s8", b0, b1)


def report_path() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """A's J3s8 readings: tally-joint-1's report code, W41n's J3s8 draws from A's folder, W41n /
    W50 own runs from tally-6 (correct side)."""
    import hhcredit1 as hc
    import tally2 as t2
    import tallyjoint1 as tj

    lj, lo = tj.load_joint, tj.load_own
    t6 = hc.cache() / "tally-6"
    tj.load_joint = lambda n, v: (load_npz(cache("codepath"), f"{n}-{v}") if n == "W41n"  # type: ignore[assignment]
                                  else lj(n, v))  # fmt: skip
    tj.load_own = lambda n: ((load_npz(t6, f"{n}-PS"), t2.R2)  # type: ignore[assignment]
                             if n in ("W41n", "W50") else lo(n))  # fmt: skip
    try:
        js: dict[str, Any] = tj.report("J3s8")[1]
    finally:
        tj.load_joint, tj.load_own = lj, lo  # type: ignore[assignment]
    return js


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "path":
        run_path(int(argv[1]), int(argv[2]))
    elif argv[0] == "report":
        import tallyjoint2_report as rep

        rep.main()
    else:
        raise SystemExit(f"unknown command {argv[0]}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
