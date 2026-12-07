"""rulec-speed-1, post hoc (not on the card): where does rule C's advantage come from?

    uv run python -I research/lib/rulecspeed1_posthoc.py [--draws 100] [--workers 4] [--log]

Rule C matches a constant k so that the book's *realised* mean daily share over the scored window
is 0.66. The realised share drifts with the sleeve's returns between resets (`fastcap1.overlay`),
so that k depends on the signs of the scored window's returns, not only on its sigmas. Rule C'
here solves the constant k on the *planned* share instead: `fastcap1.solve_k` on the book's own
forecast sigmas inside the scored window (mean(min(1, k / sigma)) = 0.66), which uses the whole
window's sigmas but no return sign. F' = S_C' - S_X. If F' is near 0 where F is not, rule C's
advantage is the realised-share match; if F' is near F, it is the constant k itself.
Same series and seeds as the main run (cell indices of `rulecspeed1.cell_list`), fewer cells.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import fastcap_stocks1 as fs  # noqa: E402
import kfair1 as kf  # noqa: E402
import reshare1 as rs  # noqa: E402
import rulecspeed1 as rc  # noqa: E402

CELLS = (("iid", "null", 10), ("garch-slow", "null", 10), ("garch-slow", "planted", 10),
         ("garch-slow", "null", 30), ("garch-slow", "planted", 30))  # fmt: skip
BOOKS = ("fc-ewma10", "slow-d")


def one(job: tuple[int, int, str, str, int]) -> dict[str, float] | None:
    ci, di, dgp, edge, ln = job
    rng = np.random.default_rng(np.random.SeedSequence([rc.SEED, ci, di]))
    days, px = rc.synthetic(dgp, ln, rc.EDGES[edge], rng)
    got = fs.market_frame("syn", days, px)
    if got is None:
        return None
    fr, _level, start = got
    win = fs.scored_window(start, fr.days[-1])
    if win is None:
        return None
    sl = fr.sl(*win)
    o = kf.ords_of(fr.days)

    def ov(target: np.ndarray) -> fc.Book:
        return fc.overlay(fr.ex, fr.gross, rs.lagged(target, fc.LAG), fc.BAND, fc.COST)

    bc, _k = fs.build_books(fr, win)
    out: dict[str, float] = {}
    for b, sig in (("fc-ewma10", fr.fast["ewma10"]), ("slow-d", fr.sig52)):
        s_in = sig[sl]
        s_in = s_in[np.isfinite(s_in) & (s_in > 0)]
        kp = fc.solve_k(s_in, rc.T)
        bp = ov(rs.share(kp, sig))
        bx = ov(kf.x_share(kf.expanding_k_x(o, sig, rc.T), sig, rc.T))
        sx = fc.sharpe(bx.ex[sl])
        out[f"F {b}"] = fc.sharpe(bc[b].ex[sl]) - sx
        out[f"Fp {b}"] = fc.sharpe(bp.ex[sl]) - sx
        out[f"shareCp {b}"] = float(bp.share[sl].mean())
    out["G"] = out["F fc-ewma10"] - out["F slow-d"]
    out["Gp"] = out["Fp fc-ewma10"] - out["Fp slow-d"]
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=100)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--log", action="store_true")
    a = ap.parse_args()
    idx = {(d, e, ln): i for i, (d, e, ln, _n) in enumerate(rc.cell_list(200))}
    jobs = [(idx[c], di, *c) for c in CELLS for di in range(a.draws)]
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        outs = list(ex.map(one, jobs, chunksize=4))
    res: dict[str, Any] = {"draws": a.draws, "cells": {}}
    for c in CELLS:
        rows = [o for j, o in zip(jobs, outs, strict=True) if j[2:] == c and o is not None]
        res["cells"]["|".join(map(str, c))] = rc.summarise(rows)
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    L = ["# rulec-speed-1 post hoc: realised-share match (C) against planned-share constant k (C')",
         "", f"Generated {now} UTC by `research/lib/rulecspeed1_posthoc.py`, {a.draws} draws a "
         "cell (the main run's first draws of these cells). Post hoc, not on the card. "
         "Mean (SE).", "",
         "| Cell | F fc | F' fc | F slow | F' slow | G | G' | C' mean share fc / slow |",
         "|---|---:|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    for key, s in res["cells"].items():

        def c(k: str, s: dict[str, Any] = s) -> str:
            return f"{s[k]['mean']:+.3f} ({s[k]['se']:.3f})"

        L.append(
            f"| {key} | {c('F fc-ewma10')} | {c('Fp fc-ewma10')} | {c('F slow-d')} "
            f"| {c('Fp slow-d')} | {c('G')} | {c('Gp')} "
            f"| {s['shareCp fc-ewma10']['mean']:.3f} / {s['shareCp slow-d']['mean']:.3f} |"
        )
    text = "\n".join(L) + "\n"
    out = rc.RESEARCH / "results"
    (out / "rulec-speed-1-posthoc.md").write_text(text)
    (out / "rulec-speed-1-posthoc.json").write_text(json.dumps(res, indent=1))
    if a.log:
        parts = [
            f"{k}: F fc {s['F fc-ewma10']['mean']:+.3f} F' fc {s['Fp fc-ewma10']['mean']:+.3f}"
            f" G {s['G']['mean']:+.3f} G' {s['Gp']['mean']:+.3f}"
            for k, s in res["cells"].items()
        ]
        row = (
            f"| {now} | {rc.IDEA} | post hoc methods check ({a.draws} draws a cell; rule C' = "
            "constant k solved on the window's planned share, no return sign, against rule C's "
            f"realised-share match): {'; '.join(parts)} | note | train | - | - | - | - | - | - |"
        )
        with (rc.RESEARCH / "tries.md").open("a") as f:
            f.write(row + "\n")
    print(text)


if __name__ == "__main__":
    main()
