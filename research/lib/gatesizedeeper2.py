"""Lane gate-size-deeper-2: #628's full kill-only rule size for W121 and W126, the two rows #628
did not finish (card `research/cards/gate-size-deeper-2.md`, pushed before any number). Same code
path (`gatesizedeeper1.full_row`), same cells, conditions and seeds; fewer draws per cell, one
(row, cell) per job. Run under the P8 open-audit hook, flag unset:

    uv run python -I research/lib/p8audit.py research/lib/gatesizedeeper2.py probe
    uv run python -I research/lib/p8audit.py research/lib/gatesizedeeper2.py run DRAWS
    uv run python -I research/lib/p8audit.py research/lib/gatesizedeeper2.py report DRAWS

`probe` times one 200-draw batch (counts written to a probe file and never read). Outputs stay
under `<cache>/gate-size-deeper-2/` (not committed).
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one BLAS thread per worker (CPU cap)

import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections.abc import Sequence  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatesizedeeper1 as gsd1  # noqa: E402

LANE = "gate-size-deeper-2"
ROWS = ("W121", "W126")
WORKERS = 3


def out_dir(sub: str) -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / LANE / sub
    c.mkdir(parents=True, exist_ok=True)
    return c


def _job(arg: tuple[str, int, int]) -> str:  # pragma: no cover - needs the cache
    gid, ci, draws = arg
    f = out_dir(f"d{draws}") / f"{gid}-c{ci}.json"
    if f.exists():
        return f"{gid} cell {ci}: cached"
    try:
        return gsd1.full_row(gid, draws=draws, cells=[ci], f=f)
    except Exception as e:  # noqa: BLE001 - one job's failure is reported, the rest run
        return f"{gid} cell {ci}: ERROR {type(e).__name__}: {e}"


def run(draws: int) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    jobs = [(g, ci, draws) for ci in range(len(gsd1.CELL_NAMES)) for g in ROWS]
    with mp.get_context("fork").Pool(WORKERS, maxtasksperchild=1) as pool:
        for msg in pool.imap_unordered(_job, jobs):
            print(time.strftime("%H:%M:%S"), msg, flush=True)


def probe() -> None:  # pragma: no cover - needs the cache
    """Wall time of one 200-draw batch per row, Gaussian cell (counts not read)."""
    for g in ROWS:
        t = time.time()
        gsd1.full_row(g, draws=gsd1.BATCH, cells=[0], f=out_dir("probe") / f"{g}.json")
        print(f"{g}: one batch incl. setup {time.time() - t:.0f}s", flush=True)


def collect(draws: int) -> dict[str, Any]:  # pragma: no cover - needs the cache
    rows: dict[str, Any] = {}
    for g in ROWS:
        r: dict[str, Any] = {"draws": draws}
        for ci, c in enumerate(gsd1.CELL_NAMES):
            f = out_dir(f"d{draws}") / f"{g}-c{ci}.json"
            if not f.exists():
                r[c] = None
                continue
            d = json.loads(f.read_text())
            r[c] = d[c]
            for k in ("shifts", "calendar_modelled", "surr", "joint"):
                r[k] = d[k]
            r.setdefault("secs", {})[c] = d["secs"]
        if all(r[c] is not None for c in gsd1.CELL_NAMES):
            r["flag"] = gsd1.flag_of({c: r[c]["full"] for c in gsd1.CELL_NAMES})
            r["mc_se"] = {c: gsd1.mc_se(r[c]["full"], draws) for c in gsd1.CELL_NAMES}
        rows[g] = r
    return {"rows": rows, "draws": draws, "nominal": gsd1.NOMINAL}


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "probe":
        probe()
    elif cmd == "run":
        run(int(argv[1]))
    elif cmd == "report":
        res = collect(int(argv[1]))
        (gsd1.RESULTS / f"{LANE}.json").write_text(json.dumps(res, indent=1, default=float))
        print(json.dumps(res, indent=1, default=float))
    else:
        raise SystemExit(f"unknown command {cmd!r}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
