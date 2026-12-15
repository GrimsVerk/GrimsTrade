"""Lane tally-6: tally-3's mirror-side plant fixed and re-run on the same seeded draws
(research/cards/tally-6.md; card pushed before this script's first run). Post hoc, descriptive.

tally-3's `load()` passed `sign(name)` as the y flip, the reverse of its convention, so its nine
gates were planted and tested on the mirror side. `tally3.flip_of` fixes it; this script re-runs
tally-3's runs (and tally-joint-1's W41n J3 draws) unchanged in every seed into the cache folder
`tally-6/`, checks that the draws are the same (S1, S2), and re-reads every headline of tally-3,
tally-4, tally-5 and tally-joint-1 that uses them.

    uv run python -I research/lib/tally6.py check             # S3: fixed adapters reproduce
    uv run python -I research/lib/tally6.py run W41           # equity PS draws -> tally-6/
    uv run python -I research/lib/tally6.py bond W66 J2 0 40  # bond joint batches -> tally-6/
    uv run python -I research/lib/tally6.py jst 0 40          # tally-joint-1 W41n J3 -> tally-6/
    uv run python -I research/lib/tally6.py same              # S1 / S2 against the old draws
    uv run python -I research/lib/tally6.py report            # -> results/tally-6.md / .json

Nothing re-scored, no verdict or count change. Cached files are untrusted downloads: run with
`python -I`. Pure pieces tested offline in tests/test_tally6.py.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tally3 as t3  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
NEW = "tally-6"
OLD = "tally-3"
TOL_SAME = 1e-12
TOL_T = 1e-8
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)


# ------------------------------------------------------------------ pure pieces


def skew(v: np.ndarray) -> float:
    """Sample skewness (population moments) of the finite values of v; NaN if fewer than 3 or
    no spread."""
    x = np.asarray(v, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 3:
        return math.nan
    c = x - x.mean()
    m2 = float((c * c).mean())
    if m2 <= 0:
        return math.nan
    return float((c**3).mean() / m2**1.5)


def market_skews(grid: np.ndarray, mask: np.ndarray) -> list[float]:
    """Per-market skewness of a dose grid (G, M) over its defined cells."""
    return [skew(grid[mask[:, j], j]) for j in range(grid.shape[1])]


def paired_diff(new: np.ndarray, old: np.ndarray) -> tuple[float, float]:
    """(mean(new) - mean(old), paired Monte Carlo SE) of two boolean vectors on the same draws:
    SE = sqrt((n10 + n01 - n (p_new - p_old)^2) / n^2), the paired-proportion SE."""
    a, b = np.asarray(new, dtype=bool), np.asarray(old, dtype=bool)
    n = len(a)
    d = float(a.mean() - b.mean())
    disc = float(np.sum(a & ~b) + np.sum(~a & b))
    return d, math.sqrt(max(disc - n * d * d, 0.0)) / n


def rel(new: float, old: float) -> float:
    """Relative change new / old - 1 (NaN if either is not finite or old is 0)."""
    if not (math.isfinite(new) and math.isfinite(old)) or old == 0:
        return math.nan
    return new / old - 1.0


# ------------------------------------------------------------------ runs (need the cache)


def use(name: str) -> None:  # pragma: no cover - needs the cache
    t3.CACHE_NAME = name


def cache(name: str) -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    return hc.cache() / name


def run_jst(b0: int, b1: int) -> None:  # pragma: no cover - needs the cache
    """tally-joint-1's W41n J3 batches on the fixed design, same seeds, into tally-6/."""
    import tallyjoint1 as tj

    c = cache(NEW)
    c.mkdir(parents=True, exist_ok=True)
    tj.cache_dir = lambda: c  # type: ignore[assignment]
    tj.run("W41n", "J3", b0, b1)


def load_npz(folder: str, tag: str) -> dict[str, np.ndarray]:  # pragma: no cover
    p8_guard(f"{tag}.npz")  # refuse P8-gate draws before touching the cache
    fs = sorted(cache(folder).glob(f"{tag}-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    if not zs:
        return {}
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


TAGS = (*(f"{n}-PS" for n in t3.EQUITY), *(f"{n}-{v}" for v in ("J2", "J") for n in t3.BOND))
JST_TAG = "W41n-J3"


def same() -> str:  # pragma: no cover - needs the cache
    """S1 / S2: same draws (sd_w, betas equal; t at r 0 negated) and same planted shift."""
    L = ["## S1 / S2: the new runs use tally-3's (and tally-joint-1's) draws", "",
         "| Draws | n (new / old) | sd_w max gap | betas max gap | t(r 0): max abs(new + old) | "
         "planted shift t(0) - t(r): max gap | S1 | S2 |",
         "|---|---|---:|---:|---:|---:|---|---|"]  # fmt: skip
    res: dict[str, Any] = {}
    for tag, old_folder in (*((t, OLD) for t in TAGS), (JST_TAG, "tally-joint-1")):
        a, b = load_npz(NEW, tag), load_npz(old_folder, tag)
        if not a or not b:
            L.append(f"| {tag} | {len(a.get('sd_w', []))} / {len(b.get('sd_w', []))} | - | - | - "
                     "| - | missing | missing |")  # fmt: skip
            res[tag] = {"S1": False, "S2": False}
            continue
        n = min(a["t"].shape[1], b["t"].shape[1])
        gs = float(np.max(np.abs(a["sd_w"][:n] - b["sd_w"][:n])))
        gb = float(np.max(np.abs(a["betas"][:, :n] - b["betas"][:, :n])))
        g0 = float(np.nanmax(np.abs(a["t"][0, :n] + b["t"][0, :n])))
        sa = a["t"][0, :n][None] - a["t"][:, :n]
        sb = b["t"][0, :n][None] - b["t"][:, :n]
        g2 = float(np.nanmax(np.abs(sa - sb)))
        s1 = gs < TOL_SAME and gb < TOL_SAME and g0 < TOL_T and a["t"].shape[1] == n
        s2 = g2 < TOL_T
        res[tag] = {"n": n, "sd_w": gs, "betas": gb, "t0": g0, "shift": g2, "S1": s1, "S2": s2}
        L.append(f"| {tag} | {a['t'].shape[1]:,} / {b['t'].shape[1]:,} | {gs:.1e} | {gb:.1e} | "
                 f"{g0:.1e} | {g2:.1e} | {'yes' if s1 else 'NO'} | "
                 f"{'yes' if s2 else 'NO'} |")  # fmt: skip
    (cache(NEW) / "same.json").write_text(json.dumps(res))
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    use(NEW)
    if cmd == "check":
        md = t3.check()
        (RESULTS / "tally-6-check.md").write_text(md.replace("# tally-3:", "# tally-6 (S3):", 1))
        print(md)
    elif cmd == "run":
        t3.run_equity(argv[1], int(argv[2]) if len(argv) > 2 else 1000)
    elif cmd == "bond":
        t3.run_bond(argv[1], argv[2], int(argv[3]), int(argv[4]))
    elif cmd == "jst":
        run_jst(int(argv[1]), int(argv[2]))
    elif cmd == "same":
        md = same()
        f = RESULTS / "tally-6-check.md"
        f.write_text(f.read_text() + "\n" + md)
        print(md)
    elif cmd == "report":
        import tally6_report as rep

        md, js = rep.report()
        (RESULTS / "tally-6.md").write_text(md)
        (RESULTS / "tally-6.json").write_text(json.dumps(js, indent=1, default=str) + "\n")
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
