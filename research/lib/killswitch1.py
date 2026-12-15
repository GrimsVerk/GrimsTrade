# ruff: noqa: E501  (long table rows)
"""Lane killswitch-card-1: a carded stop rule for the live paper books and its operating figures
(false-stop rate, time-to-stop), on synthetic series only. Card:
research/cards/killswitch-card-1.md (pushed before any number).

No book's record is read: no equity, no return, no mean, Sharpe or t of any book. The rule is not
applied here (that is a runner change for a runner slot).

Rule (card): at every month end k = 6..120 of a book's monthly active-return record, t_k is the
one-sided Newey-West t of the mean (`fwdpower1.nw_t`); the book stops at the first k with
t_k <= T_k. T_k is the q-quantile of t_k for a book with true active IR 0.30 (normal, independent
noise), the same q at every look; q is the largest value keeping the chance of any stop within
120 months at most 5% in each of four noise cells (normal / t(4), AR(1) rho 0 / 0.10).

    uv run python -I research/lib/p8audit.py research/lib/killswitch1.py calibrate  # T_k and q
    uv run python -I research/lib/p8audit.py research/lib/killswitch1.py operate    # operating figures
    uv run python -I research/lib/p8audit.py research/lib/killswitch1.py report     # -> results md

Offline tests: tests/test_killswitch1.py.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fwdpower1 as fp  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "research" / "results"
OUT_JSON = RESULTS / "killswitch-card-1.json"
OUT_MD = RESULTS / "killswitch-card-1.md"

PPY = 12
FIRST_LOOK = 6
LAST_LOOK = 120
LOOKS = tuple(range(FIRST_LOOK, LAST_LOOK + 1))  # 115 looks
IR_DESIGN = 0.30
FALSE_STOP = 0.05
CELLS = (("normal", 0.0), ("t4", 0.0), ("normal", 0.10), ("t4", 0.10))
SEED_MARGINAL = 4343
SEED_CALIB = (4344, 4345, 4346, 4347)  # one per noise cell, CELLS order
SEED_OPER = 4348
CALIB_PATHS = 200_000
OPER_PATHS = 20_000
CHUNK = 5_000
WORKERS = 3
BROKEN_MONTHLY_SD = -2.0  # broken book: mean loss of 2 monthly SD per month
IRS_OPER: tuple[tuple[str, float], ...] = (
    ("0.50", 0.50),
    ("0.30", 0.30),
    ("0.15", 0.15),
    ("0", 0.0),
    ("-0.30", -0.30),
    ("-1.0", -1.0),
    ("broken", BROKEN_MONTHLY_SD * math.sqrt(PPY)),  # pooled per-year IR -6.93
)
BY_MONTHS = (12, 24, 36, 60, 120)
BOOKS_COVERED = (
    "ts_momentum",
    "xs_momentum",
    "vol_target_spy",
    "risk_parity",
    "crypto_mean_reversion",
    "preset_careful",
    "preset_middle",
    "own_vol_70",
)

# ------------------------------------------------------------------ statistic


def look_t(x: np.ndarray, looks: Sequence[int] = LOOKS) -> np.ndarray:
    """t_k for every look k: the NW t of the mean of the first k months of each path.
    x: (paths, months); returns (paths, len(looks))."""
    return np.stack([fp.nw_t(x[:, :k]) for k in looks], axis=1)


def paths(rng: np.random.Generator, n: int, innov: str, rho: float, ir: float) -> np.ndarray:
    return fp.series(rng, n, LAST_LOOK, innov, rho, fp.plant_mu(ir, PPY))


def chunk_job(args: tuple[int, int, str, float, float, int]) -> np.ndarray:
    """t matrix (float32) for one chunk of paths; the seed is (seed, chunk index)."""
    seed, idx, innov, rho, ir, n = args
    rng = np.random.default_rng([seed, idx])
    return look_t(paths(rng, n, innov, rho, ir)).astype(np.float32)


def t_matrix(
    seed: int, innov: str, rho: float, ir: float, n_paths: int, pool: Any = None
) -> np.ndarray:
    jobs = [
        (seed, i, innov, rho, ir, min(CHUNK, n_paths - s))
        for i, s in enumerate(range(0, n_paths, CHUNK))
    ]
    parts = (
        pool.map(chunk_job, jobs, chunksize=1) if pool is not None else [chunk_job(j) for j in jobs]
    )
    return np.concatenate(parts, axis=0)


# ------------------------------------------------------------------ calibration


def min_rank(t: np.ndarray, sorted_marg: np.ndarray) -> np.ndarray:
    """Per path, the smallest marginal lower-tail share over the looks: min_k F_k(t_k), F_k the
    empirical CDF of the marginal sample at look k (share of the marginal sample <= t_k)."""
    m = sorted_marg.shape[0]
    shares = np.empty(t.shape, dtype=np.float64)
    for j in range(t.shape[1]):
        shares[:, j] = np.searchsorted(sorted_marg[:, j], t[:, j], side="right") / m
    out: np.ndarray = shares.min(axis=1)
    return out


def q_for_rate(mins: np.ndarray, rate: float) -> float:
    """Largest q among the observed min-shares with P(min <= q) <= rate (empirical)."""
    s = np.sort(mins)
    k = int(math.floor(rate * len(s)))  # at most k paths may stop
    if k <= 0:
        return float(s[0]) * 0.5
    # q just below the (k+1)-th smallest value keeps exactly k (or fewer with ties) at or below q
    return float(s[k - 1]) if s[k] > s[k - 1] else float(np.nextafter(s[k], -np.inf))


def thresholds(sorted_marg: np.ndarray, q: float) -> np.ndarray:
    """T_k = the q-quantile of the marginal sample at each look (largest value with share <= q)."""
    m = sorted_marg.shape[0]
    idx = max(int(math.floor(q * m)) - 1, 0)
    out: np.ndarray = sorted_marg[idx, :].astype(np.float64)
    return out


def first_stop(t: np.ndarray, thr: np.ndarray, looks: Sequence[int] = LOOKS) -> np.ndarray:
    """Month of the first stop per path (0 = never within the schedule)."""
    hit = t <= thr[None, :]
    any_hit = hit.any(axis=1)
    first = hit.argmax(axis=1)
    lk = np.asarray(looks)
    return np.where(any_hit, lk[first], 0)


def summarise(stop: np.ndarray) -> dict[str, Any]:
    n = len(stop)
    stopped = stop[stop > 0]
    by = {str(m): float(((stop > 0) & (stop <= m)).sum() / n) for m in BY_MONTHS}
    half: int | None = None
    srt = np.sort(stopped)
    if len(srt) >= math.ceil(n / 2):
        half = int(srt[math.ceil(n / 2) - 1])
    return {
        "paths": n,
        "stopped_by": by,
        "median_stop_month_if_stopped": float(np.median(stopped)) if len(stopped) else None,
        "q25_q75_if_stopped": [float(np.quantile(stopped, 0.25)), float(np.quantile(stopped, 0.75))]
        if len(stopped)
        else None,
        "half_stopped_by_month": half,
    }


def run_calibrate(workers: int = WORKERS) -> dict[str, Any]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    with get_context("spawn").Pool(workers) as pool:
        marg = t_matrix(SEED_MARGINAL, "normal", 0.0, IR_DESIGN, CALIB_PATHS, pool)
        sorted_marg = np.sort(marg, axis=0)
        del marg
        cells, mats = [], []
        for (innov, rho), seed in zip(CELLS, SEED_CALIB, strict=True):
            t = t_matrix(seed, innov, rho, IR_DESIGN, CALIB_PATHS, pool)
            mats.append(t)
            cells.append(
                {
                    "innov": innov,
                    "rho": rho,
                    "seed": seed,
                    "q": q_for_rate(min_rank(t, sorted_marg), FALSE_STOP),
                }
            )
    q = min(c["q"] for c in cells)
    thr = thresholds(sorted_marg, q)
    for c, t in zip(cells, mats, strict=True):
        c["false_stop_at_T"] = float(
            (first_stop(t, thr) > 0).mean()
        )  # the rule as applied, same draws
    return {"q": q, "cells": cells, "looks": list(LOOKS), "T": [float(v) for v in thr],
            "marginal_paths": CALIB_PATHS, "calib_paths": CALIB_PATHS}  # fmt: skip


def run_operate(
    cal: Mapping[str, Any], workers: int = WORKERS
) -> list[dict[str, Any]]:  # pragma: no cover
    from multiprocessing import get_context

    thr = np.asarray(cal["T"])
    out = []
    with get_context("spawn").Pool(workers) as pool:
        for ci, (innov, rho) in enumerate(CELLS):
            for ii, (label, ir) in enumerate(IRS_OPER):
                seed = SEED_OPER * 1000 + ci * 100 + ii
                stop = first_stop(t_matrix(seed, innov, rho, ir, OPER_PATHS, pool), thr)
                out.append(
                    {
                        "innov": innov,
                        "rho": rho,
                        "ir_label": label,
                        "ir": ir,
                        "seed": seed,
                        **summarise(stop),
                    }
                )
    return out


# ------------------------------------------------------------------ report


def pct(v: float) -> str:
    return f"{100 * v:.1f}%"


def months(v: float | int | None) -> str:
    if v is None:
        return "not within 10 y"
    return f"{v:.0f}"


def report_md(res: Mapping[str, Any]) -> str:
    cal, ops = res["calibrate"], res["operate"]
    looks, thr = cal["looks"], cal["T"]
    out = ["# killswitch-card-1: stop rule for the live paper books, thresholds and operating figures", "",
           "Generated by `research/lib/killswitch1.py report` from `results/killswitch-card-1.json`. Card",
           "`research/cards/killswitch-card-1.md`. Synthetic series only; no book's record read; the rule is not applied.", "",
           f"## 1. Calibration (q, per-look share; {cal['calib_paths']:,} paths per cell, marginal {cal['marginal_paths']:,})", "",
           f"q = {cal['q']:.6f} (the smallest of the four cells' q; per-look false-stop share at IR {IR_DESIGN}).", "",
           "| noise cell | q of this cell | false-stop over 120 months, rule's T_k (calibration draws) |", "|---|---:|---:|"]  # fmt: skip
    for c in cal["cells"]:
        out.append(
            f"| {c['innov']}, rho {c['rho']:.2f} | {c['q']:.6f} | {pct(c['false_stop_at_T'])} |"
        )
    out += ["", "## 2. Thresholds T_k (stop when t_k <= T_k; t_k the NW t of the mean monthly active return)", "",
            "| month k | " + " | ".join(str(k) for k in looks if k in (6, 9, 12, 18, 24, 36, 48, 60, 84, 120)) + " |",
            "|---|" + "---:|" * 10,
            "| T_k | " + " | ".join(f"{thr[i]:.2f}" for i, k in enumerate(looks) if k in (6, 9, 12, 18, 24, 36, 48, 60, 84, 120)) + " |",
            "", "All 115 values: `results/killswitch-card-1.json`, key `calibrate.T`.", "",
            f"## 3. Operating figures ({OPER_PATHS:,} fresh paths per cell)", "",
            "| noise | true active IR | stopped by 1 y | 2 y | 3 y | 5 y | 10 y | median month if stopped (q25-q75) | half stopped by month |",
            "|---|---:|---:|---:|---:|---:|---:|---|---:|"]  # fmt: skip
    for r in ops:
        by = r["stopped_by"]
        iq = r["q25_q75_if_stopped"]
        med = (
            "-"
            if r["median_stop_month_if_stopped"] is None
            else f"{r['median_stop_month_if_stopped']:.0f} ({iq[0]:.0f}-{iq[1]:.0f})"
        )
        irs = "broken (-2 SD/month; IR -6.93)" if r["ir_label"] == "broken" else r["ir_label"]
        out.append(f"| {r['innov']}, rho {r['rho']:.2f} | {irs} | " + " | ".join(pct(by[str(m)]) for m in BY_MONTHS)
                   + f" | {med} | {months(r['half_stopped_by_month'])} |")  # fmt: skip
    base = next(
        r for r in ops if r["innov"] == "normal" and r["rho"] == 0.0 and r["ir_label"] == "0.30"
    )
    worst = max(r["stopped_by"]["120"] for r in ops if r["ir_label"] == "0.30")
    out += ["", f"Expected false stops over 10 years among the {len(BOOKS_COVERED)} covered books if each has true IR 0.30: "
            f"{len(BOOKS_COVERED) * base['stopped_by']['120']:.2f} (normal, independent; worst noise cell "
            f"{len(BOOKS_COVERED) * worst:.2f}). The mean count is this whatever the correlation; it is also an upper bound on the chance "
            f"of at least one false stop. Positive correlation makes the count lumpier (fewer runs with any stop, more with several)."]  # fmt: skip
    return "\n".join(out) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(v, "1")
    res: dict[str, Any] = json.loads(OUT_JSON.read_text()) if OUT_JSON.exists() else {}
    cmd = argv[0] if argv else ""
    if cmd == "calibrate":
        res["calibrate"] = run_calibrate()
    elif cmd == "operate":
        res["operate"] = run_operate(res["calibrate"])
    elif cmd == "report":
        OUT_MD.write_text(report_md(res))
        return
    else:
        raise SystemExit(__doc__)
    OUT_JSON.write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
