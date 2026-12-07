"""Lane tally-5: the IR map robust to the DK lag choice (A, DEEPER) and W64, R64, W74, R53 added
to the IR tally (B, WIDER). Card research/cards/tally-5.md (pushed before any number). Post hoc,
descriptive; nothing re-scored, no verdict or count change.

A. At k = 0 the planted term is the regressor, so per draw t(0) - t(r) = beta sxx / sqrt(V), V
the long-run variance of the period score sums g_p, unchanged by beta. A different V changes the
planted shift by sqrt(V_gate / V_alt), exactly. Every cached draw is regenerated from its seed
(check A0: the own-lag V reproduces the cached t at r 0 and r 1%), and V is re-estimated with
A1 Bartlett lags 2L + 1, A2 non-overlapping annual block sums, A3 non-overlapping blocks of whole
years covering L + 1 periods.

B. Adapters for W64, R64, W74, R53 (tally-3's capture of the gate's own dk_fit), reproduction
checks, then PS draws: W74 on tally-3's J2 joint bond batches through W66's drawn dose (restricted
to W74's four countries and re-demeaned); R53, W64, R64 own PS cells.

    uv run python -I research/lib/tally5.py a GATE       # A: per-draw V ratios -> cache
    uv run python -I research/lib/tally5.py check        # B: reproduction -> results
    uv run python -I research/lib/tally5.py run GATE     # B: PS / joint draws -> cache
    uv run python -I research/lib/tally5.py report       # -> results/tally-5.md / .json

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tally5.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import panelpower1 as pp  # noqa: E402
import tally2 as t2  # noqa: E402
import tally3 as t3  # noqa: E402
import tally4 as t4  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3625
VARIANTS = ("A1", "A2", "A3")
ADD_EQ = ("R53", "W64", "R64")
ADD_BOND = ("W74",)
ADDED = (*ADD_EQ, *ADD_BOND)
PER_YEAR = {**t4.PER_YEAR, "R53": 1, "W64": 1, "R64": 1, "W74": 12}
RECORD = {"R53": (0.73, 415), "W64": (-0.54, 1056), "R64": (-0.96, 175), "W74": (0.54, 1636)}
SIGN = {"R53": -1, "W64": -1, "R64": -1, "W74": 1}  # predicted side (tally-3's convention)
LOO_RULE = 0.25
FEW_BLOCKS = 10
TOL_A0 = 1e-8


# ------------------------------------------------------------------ pure pieces (A)


def bartlett(g: np.ndarray, lags: int) -> np.ndarray:
    """Bartlett long-run variance of period sums g (P, J): panelpower1._cross(g, g, lags)."""
    v = (g * g).sum(axis=0)
    for lag in range(1, lags + 1):
        v = v + 2 * (1 - lag / (lags + 1)) * (g[lag:] * g[:-lag]).sum(axis=0)
    out: np.ndarray = v
    return out


def block_len(variant: str, lags: int, per_year: int) -> int:
    """Periods per non-overlapping block: A2 one year; A3 the smallest whole number of years
    covering lags + 1 periods."""
    if variant == "A2":
        return per_year
    if variant == "A3":
        return per_year * math.ceil((lags + 1) / per_year)
    raise KeyError(variant)


def block_var(g: np.ndarray, b: int) -> tuple[np.ndarray, int]:
    """Sum over non-overlapping blocks of b periods (from the first; a last partial block
    counts) of the squared block sums; and the number of blocks."""
    nb = math.ceil(g.shape[0] / b)
    pad = np.zeros((nb * b - g.shape[0],) + g.shape[1:])
    s = np.concatenate([g, pad]).reshape((nb, b) + g.shape[1:]).sum(axis=1)
    out: np.ndarray = (s * s).sum(axis=0)
    return out, nb


def v_alt(g: np.ndarray, variant: str, lags: int, per_year: int) -> tuple[np.ndarray, int]:
    if variant == "A1":
        return bartlett(g, 2 * lags + 1), 0
    return block_var(g, block_len(variant, lags, per_year))


def scores(q: np.ndarray, y: np.ndarray, x: np.ndarray, p0: np.ndarray, n_p: int) -> tuple[
    np.ndarray, np.ndarray, np.ndarray]:  # fmt: skip
    """Frisch-Waugh pieces of gatenull5.dk_t: (by, sxx, g) with g (n_p, J) the period sums of
    xt (yt - xt by); q the orthonormal control basis, y (n,), x (n, J)."""
    xt = x - q @ (q.T @ x)
    yt = (y - q @ (q.T @ y))[:, None]
    sxx = (xt * xt).sum(axis=0)
    by = (xt * yt).sum(axis=0) / sxx
    a = xt * (yt - xt * by)
    g = np.zeros((n_p, a.shape[1]))
    np.add.at(g, p0, a)
    return by, sxx, g


def delta_scaled(t: np.ndarray, rho: np.ndarray) -> np.ndarray:
    """Mean over draws of (t(0) - t(r)) x rho; t (R, N), rho (N,) = sqrt(V_gate / V_alt)."""
    out: np.ndarray = np.nanmean((t[0][None, :] - t) * rho[None, :], axis=1)
    return out


def redemean(x: np.ndarray, cols: Sequence[int]) -> np.ndarray:
    """Columns `cols` of x (G, M, ...) demeaned across themselves (NaN where any is NaN)."""
    s = x[:, list(cols)]
    out: np.ndarray = s - s.mean(axis=1, keepdims=True)
    return out


# ------------------------------------------------------------------ cache


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-5"
    c.mkdir(parents=True, exist_ok=True)
    return c


# ------------------------------------------------------------------ A: regenerate the draws


def gen_source(name: str) -> tuple[pp.Design, int, Callable[[int], np.ndarray]]:  # pragma: no cover
    """(design, cached draw count, batch -> drawn doses (G, M, 25)) as the gate's cache made them."""
    if name in t4.FIVE:
        jt = t2.Joint()
        z = t2.load_joint(name, "J")
        return jt.designs[name], z["t"].shape[1], lambda bi: jt.batch(bi, variant="J")[name]
    if name in t3.BOND or name == "W74":
        ok = json.loads((t3.cache_dir() / "check-ok.json").read_text())
        jb = t3.BondJoint(tuple(n for n in t3.BOND if ok.get(n)))
        z = t3.load_draws(f"{name}-J2")
        return (jb.gates[name].design, z["t"].shape[1],
                lambda bi: jb.batch(bi, "J2")[t3.DOSE_OF[name]])  # fmt: skip
    if name in t4.NEW:
        d = t3.load(name).design
        n = t3.load_draws(f"{name}-PS")["t"].shape[1]
    elif name == "W39":
        d = pp.load("W39")
        n = pp.load_cell("W39", "PS")["t"].shape[1]
    else:
        import tally1 as t1

        d = t1.load(name)
        n = t2.load_outside(name)["t"].shape[1]
    bs = pp.outer_batches(d, "PS", n)
    return d, n, lambda bi: bs[bi]


def cached_t(name: str) -> np.ndarray:  # pragma: no cover - needs the cache
    if name in t4.FIVE:
        return t2.load_joint(name, "J")["t"]
    if name in t3.BOND:
        return t3.load_draws(f"{name}-J2")["t"]
    if name in t4.NEW:
        return t3.load_draws(f"{name}-PS")["t"]
    if name in ADDED:
        return t3_like_draws(name)["t"]
    return t2.load_outside(name)["t"]


def cached_betas(name: str) -> np.ndarray:  # pragma: no cover - needs the cache
    if name in t4.FIVE:
        return t2.load_joint(name, "J")["betas"]
    if name in t3.BOND:
        return t3.load_draws(f"{name}-J2")["betas"]
    if name in t4.NEW:
        return t3.load_draws(f"{name}-PS")["betas"]
    if name in ADDED:
        return t3_like_draws(name)["betas"]
    return t2.load_outside(name)["betas"]


def run_a(name: str) -> None:  # pragma: no cover - needs the cache
    """Per draw: V with the gate's own lags (and check A0 against the cached t at r 0 and the
    grid's r 1% point), and V on A1, A2, A3; saved as tally-5/A-<name>.npz."""
    if name in ADDED:
        d, n, gen = added_source(name)
    else:
        d, n, gen = gen_source(name)
    t_c = cached_t(name)
    b_c = cached_betas(name)
    n = min(n, t_c.shape[1])
    p = d.p
    s = g5.sub(p, 0)
    y = p.y[s.keep]
    ppy = PER_YEAR[name]
    out: dict[str, list[np.ndarray]] = {k: [] for k in ("v", "t0", "t1", *VARIANTS)}
    nblocks = {}
    nb_ = math.ceil(n / pp.BATCH)
    grid = list(pp.R_GRID if name in t2.OUTSIDE else t2.R2)
    i1 = grid.index(0.01)
    for bi in range(nb_):
        dz = gen(bi)
        x = pp.row0(d, dz)
        by, sxx, g = scores(s.q, y, x, s.p0, s.np_)
        v = bartlett(g, p.lags)
        j = slice(bi * pp.BATCH, bi * pp.BATCH + x.shape[1])
        out["v"].append(v)
        out["t0"].append(by * sxx / np.sqrt(v))
        out["t1"].append((by + b_c[i1, j]) * sxx / np.sqrt(v))
        for k in VARIANTS:
            va, nbk = v_alt(g, k, p.lags, ppy)
            out[k].append(va)
            nblocks[k] = nbk
    z = {k: np.concatenate(v)[:n] for k, v in out.items()}
    gap0 = float(np.nanmax(np.abs(z["t0"] - t_c[0, :n])))
    gap1 = float(np.nanmax(np.abs(z["t1"] - t_c[i1, :n])))
    np.savez(cache_dir() / f"A-{name}.npz", gap0=gap0, gap1=gap1, lags=p.lags, per_year=ppy,
             nb_A2=nblocks["A2"], nb_A3=nblocks["A3"], n_periods=s.np_, **z)  # fmt: skip
    print(f"{name}: n {n}, A0 gaps {gap0:.1e} / {gap1:.1e}, lags {p.lags}, blocks "
          f"A2 {nblocks['A2']} A3 {nblocks['A3']}, median V ratio "
          + ", ".join(f"{k} {np.median(z[k] / z['v']):.3f}" for k in VARIANTS), flush=True)


# ------------------------------------------------------------------ B: adapters (filled below)


def added_source(name: str) -> tuple[pp.Design, int, Callable[[int], np.ndarray]]:  # pragma: no cover
    raise NotImplementedError(name)


def t3_like_draws(name: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(cache_dir().glob(f"{name}-[0-9][0-9][0-9].npz"))
    zs = [np.load(f) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "a":
        for name in argv[1:]:
            t0 = time.time()
            run_a(name)
            print(f"  {time.time() - t0:.0f}s", flush=True)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
