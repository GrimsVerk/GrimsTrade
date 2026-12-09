"""Lane tally-9: horizon-matched equity common r (every gate's effect on one yearly scale before
combining), W125 by tally-7's family-entry rules, and check E across calendars. Card
research/cards/tally-9.md (pushed before any number). Post hoc, descriptive; nothing re-scored,
no verdict or count change.

Every gate keeps its stored draws (tally-8's four new gates included); only W125 gets draws (PS
cell, rule (d), SEED 3628, gate index 27).

    uv run python -I research/lib/tally9.py check          # W125 adapter -> cache tally-9/
    uv run python -I research/lib/tally9.py run [part parts]  # 1,000 PS draws of W125
    uv run python -I research/lib/tally9.py a              # per-draw V (tally-4's map)
    uv run python -I research/lib/tally9.py checkE         # same- and cross-calendar check E
    uv run python -I research/lib/tally9.py hmap           # horizon-map parameters
    uv run python -I research/lib/tally9.py report         # -> results/tally-9.md / .json

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tally9.py.
"""

from __future__ import annotations

import json
import math
import os
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import panelpower1 as pp  # noqa: E402
import tally2 as t2  # noqa: E402
import tally3 as t3  # noqa: E402
import tally8 as t8  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3628
NAME = "W125"
GI = 27
NEW8 = ("R106", "R111", "R117", "W121")  # tally-8's entering gates (R114 dropped there)
ORDER = (*NEW8, NAME)  # order in which new gates are added (card)
RHO_LINE, MIN_CELLS = t8.RHO_LINE, t8.MIN_CELLS
BIG = 0.10
LOO_RULE = 0.25

# register W125 with tally-8's adapter machinery (same checks, same tolerances)
t8.GI[NAME] = GI
t8.PER_YEAR[NAME] = 1
t8.RECORD[NAME] = (-1.31, 1585)
t8.PRED[NAME] = -1
t8.FLIP[NAME] = 1  # predicted b < 0: the fitter's negative side is already the predicted side
t8.TO_REC[NAME] = 1.0
t8.DEMEANED[NAME] = False
t8.TOL[NAME] = 1e-6  # its demean_fe stops at a tolerance (as W121)

FAMILY_W125 = ("equity", "JST 16-country panel, one-year log excess return (t + 2), country and "
               "year effects; fail; re-test under W48's mechanism", False)  # fmt: skip
ONE_YEAR = (*t8.ONE_YEAR, NAME)

# ------------------------------------------------------------------ horizon map (pure)

# outcome window of each gate in its panel's period units (H) and windows per year (m); every
# other gate in the equity readings has a one-year return outcome (identity). Card list; W41's
# window found at the code check (wide25.H = 6 months), mapped by the same formula on 6-month
# windows (m = 2).
HORIZON: dict[str, tuple[int, int]] = {"R111": (1, 12), "W115": (1, 4), "W41": (6, 2)}


@dataclass(frozen=True)
class HMap:
    """One-year predictive partial R^2 r_A of a gate whose outcome is one of m windows a year:
    r_A = s S^2 / (s Q + m VR), s = r / (1 - r)."""

    m: int
    S: float
    Q: float
    VR: float

    def r_a(self, r: np.ndarray | float) -> np.ndarray:
        rr = np.asarray(r, dtype=float)
        s = rr / (1.0 - rr)
        out: np.ndarray = s * self.S**2 / (s * self.Q + self.m * self.VR)
        return out


IDENTITY = HMap(1, 1.0, 1.0, 1.0)


def hmap_from_acf(rho_w: Sequence[float], rho_e: Sequence[float], m: int) -> HMap:
    """rho_w[b], rho_e[b]: autocorrelations at b windows apart, b = 1..m-1."""
    rw = np.asarray(rho_w, float)[: m - 1]
    re = np.asarray(rho_e, float)[: m - 1]
    b = np.arange(1, m)
    s = 1.0 + float(rw.sum())
    q = m + 2.0 * float(((m - b) * rw).sum())
    vr = 1.0 + 2.0 * float(((1.0 - b / m) * re).sum())
    return HMap(m, s, q, vr)


def pooled_acf(v: np.ndarray, mk: np.ndarray, d: np.ndarray, lag: int) -> tuple[float, int]:
    """Pooled within-market autocorrelation of v over pairs (market, d) and (market, d + lag)
    both present: sum a b / sqrt(sum a^2 sum b^2); returns (rho, pairs)."""
    idx = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(mk, d, strict=True))}
    xa, xb = [], []
    for (a, b), i in idx.items():
        j = idx.get((a, b + lag))
        if j is not None:
            xa.append(v[i])
            xb.append(v[j])
    if len(xa) < 2:
        return math.nan, len(xa)
    x, y = np.asarray(xa), np.asarray(xb)
    den = math.sqrt(float(x @ x) * float(y @ y))
    return (float(x @ y) / den if den > 0 else math.nan), len(xa)


def carry(q_fine: np.ndarray, hm: HMap, fine: Sequence[float] = t2.R_FINE) -> np.ndarray:
    """A gate's fail curve on the r fine grid carried onto the r_A fine grid: q_A(r_A) =
    q(f^-1(r_A)), linear in sqrt(r); held at the top value beyond f(grid top)."""
    g = np.asarray(fine, float)
    fa = hm.r_a(g)
    if not np.all(np.diff(fa) > 0):
        raise ValueError("horizon map not increasing")
    r_back = np.interp(g, fa, g, right=np.nan)
    out = np.interp(np.sqrt(np.nan_to_num(r_back, nan=g[-1])), np.sqrt(g), q_fine)
    out[np.isnan(r_back)] = q_fine[-1]
    return out


# ------------------------------------------------------------------ Frechet tree (pure)

Node = tuple[Any, ...]  # ("leaf", name) | ("prod", [nodes]) | ("min", [nodes])


def leaf(n: str) -> Node:
    return ("leaf", n)


def members(node: Node, groups: Mapping[str, Sequence[str]]) -> set[str]:
    """Gate names under a node; a leaf stands for groups[name] (a non-separable block) or
    itself."""
    if node[0] == "leaf":
        return set(groups.get(node[1], (node[1],)))
    out: set[str] = set()
    for c in node[1]:
        out |= members(c, groups)
    return out


def evaluate(node: Node, q: Mapping[str, np.ndarray]) -> np.ndarray:
    if node[0] == "leaf":
        return np.asarray(q[node[1]], float)
    vals = [evaluate(c, q) for c in node[1]]
    if node[0] == "prod":
        out = vals[0].copy()
        for v in vals[1:]:
            out = out * v
        return out
    res: np.ndarray = np.minimum.reduce(vals)
    return res


def add_gate(top: list[Node], new: str, partners: set[str],
             groups: Mapping[str, Sequence[str]]) -> list[Node]:  # fmt: skip
    """Add a new gate to a reading (list of independent top-level factors): the factors holding
    one of its partners (other than its own factor) are taken out and replaced by
    min(product of them, its own factor); unbound, it enters as a new factor. If `new` already
    sits in a factor (fixed E-S2 groups), that factor is its own."""
    own = [f for f in top if new in members(f, groups)]
    ownf: Node = own[0] if own else leaf(new)
    rest = [f for f in top if f is not ownf]
    hit = [f for f in rest if members(f, groups) & partners]
    if not hit:
        return top if own else [*top, ownf]
    keep = [f for f in rest if not any(f is h for h in hit)]
    old: Node = hit[0] if len(hit) == 1 else ("prod", hit)
    return [*keep, ("min", [old, ownf])]


def build(base: Sequence[Node], new: Sequence[str], bound: Sequence[tuple[str, str]],
          groups: Mapping[str, Sequence[str]]) -> Node:  # fmt: skip
    top = list(base)
    present: set[str] = set()
    for f in top:
        present |= members(f, groups)
    for n in new:
        part = {b if a == n else a for a, b in bound if n in (a, b)}
        part &= present
        part.discard(n)
        top = add_gate(top, n, part, groups)
        present.add(n)
    return ("prod", top)


# ------------------------------------------------------------------ cross-calendar aggregation


def to_period(dose: Mapping[str, Mapping[int, float]], months: int, need: int,
              last_only: bool = False, move: int = 0) -> dict[str, dict[int, float]]:  # fmt: skip
    """Monthly dose (month index 12y + mo - 1) -> cells of `months` months aligned by when the
    outcome starts: month m goes to cell P = (m + 1) // months - 1 (+ move); value the mean over
    its months (need at least `need`), or the cell's last month only (m = months (P + 1) - 1,
    the month whose outcome starts in the first month of P + 1)."""
    out: dict[str, dict[int, float]] = {}
    for c, s in dose.items():
        by: dict[int, list[tuple[int, float]]] = {}
        for m, v in s.items():
            by.setdefault((int(m) + 1) // months - 1, []).append((int(m), float(v)))
        cell: dict[int, float] = {}
        for p, mv in by.items():
            if last_only:
                last = months * (p + 1) - 1
                hit = [v for m, v in mv if m == last]
                if hit:
                    cell[p + move] = hit[0]
            elif len(mv) >= need:
                cell[p + move] = float(np.mean([v for _, v in mv]))
        if cell:
            out[c] = cell
    return out


def combine_e(rho: float, n: int) -> str:
    return t8.combine(rho, n)


# ------------------------------------------------------------------ cache


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-9"
    c.mkdir(parents=True, exist_ok=True)
    return c


# ------------------------------------------------------------------ W125 adapter (cache)


W125_INPUTS: dict[str, Any] = {}


def load_w125() -> t8.NewGate:  # pragma: no cover - needs the cache
    """investratexc1's rows (k = 0 keys), raw y, dose, controls; country and year effects by
    tally-8's exact two-way projector."""
    import investratexc1 as ix
    import jstgates1 as jg

    jst = ix.load()
    hy = ix.hyper(jst["cpi"])
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    dp = jst["eq_dp"]
    d = ix.doses(jst, hy)
    cs = ix.countries(jst)
    ks = ix.keys(cs, y, d, dp, hy)
    rows = ix.rows_of(ks, y, d, dp)
    f0 = ix.fit(rows)
    yy = np.array([r[2] for r in rows], float)
    dv = np.array([r[3] for r in rows], float)
    c = np.array([[r[4][k] for k in ix.CTRL] for r in rows], float)
    yr = np.array([r[1] for r in rows])
    cl = sorted({r[0] for r in rows})
    dums = np.column_stack([(np.array([r[0] for r in rows]) == cc).astype(float) for cc in cl])
    cap = t3.Captured(np.column_stack([dv, c, dums]), yy, yr, ix.LAGS)
    cells = [(str(r[0]), int(r[1]) - 2) for r in rows]
    dose = {i: {int(t): float(v) for t, v in s.items()} for i, s in d.items() if s}
    dose = {i: s for i, s in dose.items() if i in cl}
    p, grid = t3.panel_from_capture(cap, cells, dose, t8.FLIP[NAME])
    t8.fe_subs(p, (0, *ix.SHIFTS))
    des = t8._design(NAME, p, grid, ix.SHIFTS)
    W125_INPUTS.update(ks=ks, y=y, d=d, dp=dp)

    def shift_fit(k: int) -> tuple[float, int]:
        f = ix.fit(ix.rows_of(ks, y, d, dp, shift=k))
        return f.t, f.n

    return t8.NewGate(NAME, des, float(f0.t), int(f0.n), shift_fit, tuple(ix.SHIFTS),
                      {"dose": dose})  # fmt: skip


t8.LOADERS[NAME] = load_w125


def check() -> str:  # pragma: no cover - needs the cache
    try:
        ok, info, lines = t8.check_gate(NAME)
    except Exception as e:  # noqa: BLE001 - a gate that cannot load is dropped (card)
        ok, info, lines = (
            False,
            {"error": f"{type(e).__name__}: {str(e)[:200]}"},
            ["| W125 | - | - | - | -1.31 | - | - | - | - | - | **NO** (load error) |"],
        )
    doses = info.pop("dose_iso3", None)
    if doses is not None:
        (cache_dir() / f"dose-{NAME}.json").write_text(json.dumps(doses))
    ck = {"ok": {NAME: ok}, "info": {NAME: {**info, "lines": lines}}}
    (cache_dir() / "check-ok.json").write_text(json.dumps(ck, default=float))
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ draws (cache)


def run(part: int = 0, parts: int = 1) -> None:  # pragma: no cover - needs the cache
    """1,000 PS draws of W125, rule (d) summaries, batches of 25 -> tally-9/W125-NNN.npz."""
    ok = json.loads((cache_dir() / "check-ok.json").read_text())["ok"]
    if not ok.get(NAME):
        raise SystemExit("W125 did not pass its checks")
    d = load_w125().design
    n = 1000
    sy = pp.sd_y(d)
    bs = pp.outer_batches(d, "PS", n)
    t0 = time.time()
    for bi, dz in enumerate(bs):
        if bi % parts != part:
            continue
        f = cache_dir() / f"{NAME}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in t2.R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, GI, bi, 1]),
                           np.random.default_rng([SEED, GI, bi, 2]), pp.N_IN)  # fmt: skip
        tmp = f.with_suffix(".tmp.npz")
        np.savez(tmp, betas=betas, sd_w=sw, **z)
        tmp.rename(f)
        print(f"{NAME} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_draws() -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(cache_dir().glob(f"{NAME}-[0-9][0-9][0-9].npz"))
    if len(fs) != 40:
        raise RuntimeError(f"{NAME}: {len(fs)} of 40 batches")
    zs = [np.load(f) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def run_a() -> None:  # pragma: no cover - needs the cache
    """Per-draw V with the gate's own lags (tally-4's map; check A0), as tally-8's run_a."""
    import tally5 as t5

    d = load_w125().design
    n = 1000
    bs = pp.outer_batches(d, "PS", n)
    z = load_draws()
    t_c, b_c = z["t"], z["betas"]
    p = d.p
    s = g5.sub(p, 0)
    y = p.y[s.keep]
    i1 = list(t2.R2).index(0.01)
    out: dict[str, list[np.ndarray]] = {k: [] for k in ("v", "t0", "t1")}
    for bi, dz in enumerate(bs):
        x = pp.row0(d, dz)
        by, sxx, g = t5.scores(s.q, y, x, s.p0, s.np_)
        v = t5.bartlett(g, p.lags)
        j = slice(bi * pp.BATCH, bi * pp.BATCH + x.shape[1])
        out["v"].append(v)
        out["t0"].append(by * sxx / np.sqrt(v))
        out["t1"].append((by + b_c[i1, j]) * sxx / np.sqrt(v))
    zz = {k: np.concatenate(v)[:n] for k, v in out.items()}
    gap0 = float(np.nanmax(np.abs(zz["t0"] - t_c[0, :n])))
    gap1 = float(np.nanmax(np.abs(zz["t1"] - t_c[i1, :n])))
    np.savez(cache_dir() / f"A-{NAME}.npz", gap0=gap0, gap1=gap1, lags=p.lags, per_year=1,
             n_periods=s.np_, distinct=len(np.unique(s.p0)), rows=len(s.keep), **zz)  # fmt: skip
    print(f"{NAME}: A0 gaps {gap0:.1e} / {gap1:.1e}", flush=True)


def threads() -> int:
    return int(os.environ.get("TALLY9_PROCS", "1"))


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        print(check())
    elif cmd == "run":
        run(int(argv[1]) if len(argv) > 1 else 0, int(argv[2]) if len(argv) > 2 else 1)
    elif cmd == "a":
        run_a()
    elif cmd == "checkE":
        import tally9_report as r9

        print(r9.check_e())
    elif cmd == "hmap":
        import tally9_report as r9

        print(json.dumps(r9.hmaps(), indent=1, default=float))
    elif cmd == "report":
        import tally9_report as r9

        md, js = r9.report()
        (RESULTS / "tally-9.md").write_text(md)
        (RESULTS / "tally-9.json").write_text(json.dumps(js, indent=1, default=float))
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
