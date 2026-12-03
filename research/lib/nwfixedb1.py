"""Lane nw-fixedb-1 (card research/cards/nw-fixedb-1.md, pushed before any number).

Small-T corrections for the single-series annual Newey-West t of the JST world gate designs
(W62, W65, W71 and the auxiliary bond-minus-bill X71bb from size-post1950-1; W68, W69 from
annual-size-1): the gates' cut 2 against a fixed-b critical value (`forward._ref`, and Kiefer
and Vogelsang's Bartlett cubic), a wild bootstrap (Rademacher per row) and a block wild
bootstrap (one multiplier per block of 2(L + 1) rows), both with the null imposed. The null and
power draws are regenerated exactly from the earlier lanes' seeds and code (`draw_stats`
imported); this lane only adds tests on the same true t's.

    uv run python -I research/lib/nwfixedb1.py check   # rebuild designs, critical values
    uv run python -I research/lib/nwfixedb1.py sim     # all cells -> results/nw-fixedb-1.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import annualsize1 as a1  # noqa: E402
import gatenull4  # noqa: E402
import sizepost1950 as sp  # noqa: E402

from grimstrade.forward import _ref, t_ppf  # noqa: E402

RESULTS = HERE.parent / "results"
SEED = 9150
B = 199
LINE = 7.3
POST = ("O62", "O65", "O71", "X71bb")
PRE = ("O68", "O69")
POWER_PHIS = {"post": (0.30, 0.70, 0.90), "pre": (0.70, 0.90)}
TESTS = ("t2", "FB", "KV", "WB", "BWB")


def cv_fb(n: int, lags: int) -> float:
    """Two-sided 5% fixed-b critical value of the NW t from the codebase's approximation."""
    c, nu = _ref(n, lags)
    return t_ppf(0.975, nu) / math.sqrt(c)


def cv_kv(n: int, lags: int) -> float:
    """Kiefer and Vogelsang (2005) Bartlett cubic, two-sided 5%, b = (lags + 1) / n."""
    b = (lags + 1) / n
    return 1.96 + 2.9694 * b + 0.4160 * b * b - 0.5324 * b**3


def block_len(lags: int) -> int:
    return 2 * (lags + 1)


def multipliers(rng: np.random.Generator, n: int, m: int, block: int) -> np.ndarray:
    """(n, m) Rademacher multipliers, constant within consecutive blocks of `block` rows."""
    nb = -(-n // block)
    w = rng.choice(np.array([-1.0, 1.0]), size=(nb, m))
    out: np.ndarray = np.repeat(w, block, axis=0)[:n]
    return out


def boot_t(y: np.ndarray, z: np.ndarray, xr: np.ndarray, period: np.ndarray, lags: int,
           rng: np.random.Generator, block: int, nb: int = B) -> np.ndarray:  # fmt: skip
    """(S, nb) bootstrap NW t's: for each column j of y (n, S) and dose xr (n, S), the null is
    imposed (residuals e of y on z alone) and y* = e * w (z's span drops out of the t), w
    Rademacher per row (block 1) or per block of rows."""
    q, _ = np.linalg.qr(z)
    e = y - q @ (q.T @ y)
    n, s = y.shape
    w = multipliers(rng, n, s * nb, block)
    ys = np.repeat(e, nb, axis=1) * w
    _, t = gatenull4.nw_t_cols(ys, z, np.repeat(xr, nb, axis=1), period, lags)
    out: np.ndarray = t.reshape(s, nb)
    return out


def boot_reject(t0: np.ndarray, tb: np.ndarray) -> np.ndarray:
    """Two-sided 5% bootstrap test: 1 + #(abs t* >= abs t) <= 0.05 (B + 1)."""
    with np.errstate(invalid="ignore"):
        k = (np.abs(tb) >= np.abs(t0)[:, None]).sum(axis=1)
    out: np.ndarray = ((1 + k) <= 0.05 * (tb.shape[1] + 1)) & np.isfinite(t0)
    return out


@dataclass
class Spec:
    """A design in one frame: the true rows, dose offset, lags and how to regenerate draws."""

    name: str
    family: str  # "post" or "pre"
    sign: int
    lags: int
    rows: a1.Rows
    gate: tuple[int, int]
    x0: int
    est: float


def tests_on(sp_: Spec, t0: np.ndarray, x: np.ndarray, y: np.ndarray,
             rng: np.random.Generator) -> dict[str, np.ndarray]:  # fmt: skip
    """Rejections (S,) of every test for true t's t0 of doses x (rows from x0) on outcomes y."""
    r = sp_.rows
    n = len(r.t)
    xr = x[r.t - sp_.x0]
    with np.errstate(invalid="ignore"):
        out = {
            "t2": np.abs(t0) >= 2,
            "FB": np.abs(t0) >= cv_fb(n, sp_.lags),
            "KV": np.abs(t0) >= cv_kv(n, sp_.lags),
        }
    for name, blk in (("WB", 1), ("BWB", block_len(sp_.lags))):
        out[name] = boot_reject(t0, boot_t(y, r.z, xr, r.period, sp_.lags, rng, blk))
    return out


def planted_y(sp_: Spec, x: np.ndarray, beta: float) -> np.ndarray:
    """The true rows' outcome per draw, as the earlier lanes' `draw_stats` plants it."""
    r = sp_.rows
    span = np.arange(sp_.gate[0], sp_.gate[1] + 1)
    xs = x[span - sp_.x0]
    zst = (x - xs.mean(axis=0)) / xs.std(axis=0, ddof=1)
    out: np.ndarray = r.y[:, None] + beta * zst[r.t + r.k - sp_.x0]
    return out


@dataclass
class Cell:
    design: str
    dose: str  # "ar" or "real"
    phi: float = math.nan
    size: float = 0.0
    sims: int = 2000


def run_cell(sp_: Spec, d: object, cell: Cell, real: np.ndarray | None = None,
             batch: int = 100) -> tuple[dict[str, float], np.ndarray]:  # fmt: skip
    """One cell; returns (rates in %, true t's). Draws regenerated exactly as the earlier
    lanes (same seed, same calls in the same order); the bootstrap has its own stream."""
    phi0 = 0 if math.isnan(cell.phi) else round(cell.phi * 100)
    if sp_.family == "pre":
        assert isinstance(d, a1.Design)
        years = np.arange(sp_.x0, a1.LAST_DOSE + 1)
        rng = np.random.default_rng([a1.SEED, int(d.name[1:]), int(cell.dose == "real"), phi0,
                                     0, round(cell.size * 10)])  # fmt: skip
        beta = cell.size * d.est
        stats: Callable[..., dict[str, np.ndarray]] = a1.draw_stats
        gen = (lambda s: a1.ar1_step(rng, years, s, cell.phi, 0.0)) if cell.dose == "ar" else (
            lambda s: a1.iaaft_batch(rng, real[:, None], s))  # type: ignore[index]  # fmt: skip
        num = int(d.name[1:])
    else:
        assert isinstance(d, sp.Design)
        years = np.arange(sp_.x0, d.gate[1] + 1)
        rng = np.random.default_rng([sp.SEED, d.num, phi0, 0, round(cell.size * 10)])
        beta = cell.size * d.est * d.sign
        stats = sp.draw_stats

        def gen(s: int) -> np.ndarray:
            return sp.ar1_step(rng, years, s, cell.phi, 0.0)

        num = d.num
    rb = np.random.default_rng([SEED, num, int(cell.dose == "real"), phi0, round(cell.size * 10)])
    acc: dict[str, list[np.ndarray]] = {}

    def add(k: str, v: np.ndarray) -> None:
        acc.setdefault(k, []).append(v)

    done = 0
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        x = gen(s)
        st = stats(d, x, sp_.x0, rng, beta)
        y = np.repeat(sp_.rows.y[:, None], s, axis=1) if beta == 0 else planted_y(sp_, x, beta)
        t0 = st["t0"]
        for k, v in tests_on(sp_, t0, x, y, rb).items():
            add(k, v)
            for sg in (-1, 1):
                add(f"{k}_{sg:+d}", v & (sg * t0 > 0))
        cvf = cv_fb(len(sp_.rows.t), sp_.lags)
        for sg in (-1, 1):
            rr = a1.rule_rates(st, sg)
            for k, v in rr.items():
                add(f"R{k}_{sg:+d}", v)
            tf = sg * t0 >= cvf
            bfb = tf & rr["Fr"] & rr["Ir"]
            add(f"BFB_{sg:+d}", bfb)
            add(f"SQFB_{sg:+d}", np.where(st["acf"] >= a1.ACF_LINE, bfb, tf & rr["Fr"]))
        add("RT2", np.abs(t0) >= 2)
        if real is not None and cell.size == 0:
            span = np.arange(sp_.gate[0], sp_.gate[1] + 1)
            r0, _ = a1.alignment(x[span - sp_.x0], real)
            add("_lo", np.abs(r0) <= 0.5)
        add("_t0", t0)
        done += s
    cat = {k: np.concatenate(v) for k, v in acc.items()}
    t0all = cat.pop("_t0")
    lo = cat.pop("_lo", None)
    q95 = float(np.nanquantile(np.abs(t0all), 0.95))
    out: dict[str, float] = {"n": float(cell.sims), "q95": q95}
    for k, a in cat.items():
        out[k] = float(100 * a.mean())
        if lo is not None and k in TESTS:
            out[f"{k}_lo"] = float(100 * a[lo].mean())
    if lo is not None:
        out["n_lo"] = float(lo.sum())
    return out, t0all


# --- real data (needs the cache) ---

_SPECS: dict[str, tuple[Spec, object, np.ndarray | None]] = {}


def specs() -> dict[str, tuple[Spec, object, np.ndarray | None]]:  # pragma: no cover
    pre, real, _ = a1.designs()
    post = sp.designs()
    out: dict[str, tuple[Spec, object, np.ndarray | None]] = {}
    for d in post:
        if d.name in POST:
            out[d.name] = (Spec(d.name, "post", d.sign, d.lags, d.true, d.gate,
                                d.gate[0] - sp.MAXK, d.est), d, None)  # fmt: skip
    for e in pre:
        out[e.name] = (Spec(e.name, "pre", e.sign, a1.LAGS, e.true, e.gate, e.gate[0], e.est), e,
                       real[e.name])  # fmt: skip
    return out


def cells() -> list[Cell]:
    out = [Cell(n, "ar", phi) for n in POST for phi in sp.PHIS]
    out += [Cell(n, "ar", phi) for n in PRE for phi in a1.PHIS] + [Cell(n, "real") for n in PRE]
    for n in ("O62", "O65", "O71"):
        out += [Cell(n, "ar", phi, sz, 1000) for phi in POWER_PHIS["post"] for sz in (1.0, 2.0)]
    for n in PRE:
        out += [Cell(n, "ar", phi, sz, 1000) for phi in POWER_PHIS["pre"] for sz in (1.0, 2.0)]
    return out


def _work(
    ic: tuple[int, Cell],
) -> tuple[int, Cell, dict[str, float], list[float], float]:  # pragma: no cover
    t = time.time()
    i, c = ic
    s, d, real = _SPECS[c.design]
    o, t0 = run_cell(s, d, c, real if c.dose == "real" else None)
    return i, c, o, t0.tolist(), time.time() - t


def stored() -> dict[tuple[str, str, float, float], dict[str, float]]:  # pragma: no cover
    """The earlier lanes' stored no-step cells, keyed (design, dose, phi, size)."""
    out = {}
    for c in json.loads((RESULTS / "annual-size-1.json").read_text()):
        if c["step"] == 0:
            phi = -1.0 if c["phi"] is None else round(c["phi"], 2)
            out[(c["design"], c["dose"], phi, c["size"])] = c
    for c in json.loads((RESULTS / "size-post1950-1.json").read_text())["cells"]:
        if c["step"] == 0:
            out[(c["design"], "ar", round(c["phi"], 2), c["size"])] = c
    return out


def key(c: Cell) -> tuple[str, str, float, float]:
    return (c.design, c.dose, -1.0 if math.isnan(c.phi) else round(c.phi, 2), c.size)


def repro(c: Cell, o: Mapping[str, float], ref: Mapping[str, object]) -> float:
    """Largest abs difference between this lane's regenerated rule rates and the stored ones."""
    diffs = [abs(o["RT2"] - float(ref["T2"]))]  # type: ignore[arg-type]
    for sg in ("-1", "+1"):
        for k in ("T", "F", "I", "B", "SQ", "Fr", "Ir"):
            diffs.append(abs(o[f"R{k}_{sg}"] - float(ref[f"{k}_{sg}"])))  # type: ignore[arg-type]
    return max(diffs)


def label(c: Cell) -> str:
    return f"{c.design} | {'real B, IAAFT' if c.dose == 'real' else f'AR {c.phi:.2f}'}"


def report(rows: list[tuple[Cell, dict[str, float], np.ndarray]], sp_: Mapping[str, Spec],
           rep: Mapping[str, float]) -> str:  # fmt: skip
    def r(o: Mapping[str, float], k: str) -> str:
        return f"{o[k]:.1f} ({a1.se(o[k], o['n']):.1f})"

    lines = [
        "# nw-fixedb-1: fixed-b and wild-bootstrap tests for the single-series annual NW t",
        "",
        "Card `research/cards/nw-fixedb-1.md`; code `research/lib/nwfixedb1.py`. JST R6 (CC "
        "BY-NC-SA 4.0): statistics only. Null and power draws regenerated from annual-size-1 "
        "and size-post1950-1 (same seeds and code); no real dose at the real alignment.",
        "",
        "## Designs and critical values (two-sided 5%)",
        "",
        "| Design | rows T | lags L | b | cv FB (`forward._ref`) | cv KV (cubic) | BWB block |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for n, s in sp_.items():
        t = len(s.rows.t)
        lines.append(f"| {n} | {t} | {s.lags} | {(s.lags + 1) / t:.3f} | {cv_fb(t, s.lags):.3f} | "
                     f"{cv_kv(t, s.lags):.3f} | {block_len(s.lags)} |")  # fmt: skip
    lines += [
        "",
        "## Code check: regenerated rule rates against the stored cells (max abs difference, "
        "points)",
        "",
        *(f"- {k}: {v:.2e}" for k, v in rep.items()),
        "",
        "## Size (null cells, % rejecting, two-sided nominal 5%; MC SE in brackets)",
        "",
        "| Design | Dose | t2 | FB | KV | WB | BWB | null 95% abs t | B (gate) | B_FB | SQ "
        "| SQ_FB |",
        "|---|---|" + "---:|" * 10,
    ]
    for c, o, _ in rows:
        if c.size:
            continue
        g = " | ".join(f"{o[f'{a}_-1']:.1f} / {o[f'{a}_+1']:.1f}"
                       for a in ("RB", "BFB", "RSQ", "SQFB"))  # fmt: skip
        lines.append(f"| {label(c)} | " + " | ".join(r(o, k) for k in TESTS)
                     + f" | {o['q95']:.2f} | {g} |")  # fmt: skip
    lines += ["", "Gate columns (one-sided, b < 0 / b > 0): B = t >= 2 and both ranks <= 2; B_FB "
              "the same with t >= cv FB; SQ / SQ_FB the acf rule.", ""]  # fmt: skip
    real = [(c, o) for c, o, _ in rows if c.dose == "real" and not c.size]
    if real:
        lines += [
            "## Cell R, draws with abs(r0) <= 0.5 (annual-size-1's alignment cut)",
            "",
            "| Design | n | t2 | FB | KV | WB | BWB |",
            "|---|---:|" + "---:|" * 5,
        ]
        for c, o in real:
            lines.append(f"| {c.design} | {o['n_lo']:.0f} | "
                         + " | ".join(f"{o[f'{k}_lo']:.1f}" for k in TESTS) + " |")  # fmt: skip
        lines.append("")
    null_t = {key(c)[:3]: t for c, _, t in rows if not c.size}
    lines += [
        "## Power (the gate's sign: reject and t on the predicted side; 1,000 per cell)",
        "",
        "SA = abs t >= the same design and phi's null 95% abs t (size-adjusted benchmark).",
        "",
        "| Design | Dose | Planted | t2 | FB | KV | WB | BWB | SA | B (gate) | B_FB |",
        "|---|---|---:|" + "---:|" * 8,
    ]
    for c, o, t in rows:
        if not c.size:
            continue
        sg = sp_[c.design].sign
        q = float(np.nanquantile(np.abs(null_t[key(c)[:3]]), 0.95))
        sa = 100 * float(np.mean((np.abs(t) >= q) & (sg * t > 0)))
        o["SA"] = sa
        lines.append(
            f"| {label(c)} | {c.size:.0f}x | "
            + " | ".join(r(o, f"{k}_{sg:+d}") for k in TESTS)
            + f" | {sa:.1f} | {o[f'RB_{sg:+d}']:.1f} | {o[f'BFB_{sg:+d}']:.1f} |"
        )
    return "\n".join(lines) + "\n"


def main(arg: str, workers: int = 2) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    _SPECS.update(specs())
    sp_ = {n: v[0] for n, v in _SPECS.items()}
    for n, s in sp_.items():
        t = len(s.rows.t)
        print(f"{n}: rows {t}, lags {s.lags}, cv FB {cv_fb(t, s.lags):.3f}, "
              f"KV {cv_kv(t, s.lags):.3f}")  # fmt: skip
    if arg == "check":
        return
    todo = cells()
    if arg == "time":
        todo = [Cell("O69", "ar", 0.9, 0.0, 200)]
    ref = stored()
    got: dict[int, tuple[Cell, dict[str, float], np.ndarray]] = {}
    rep: dict[str, float] = {}
    with mp.get_context("fork").Pool(workers) as pool:
        for i, c, o, t0, dt in pool.imap_unordered(_work, list(enumerate(todo))):
            got[i] = (c, o, np.array(t0))
            if c.sims >= 1000:
                rep[f"{label(c)} {c.size:.0f}x"] = repro(c, o, ref[key(c)])
            print(f"{label(c)} {c.size}: t2 {o['t2']:.1f} FB {o['FB']:.1f} WB {o['WB']:.1f} "
                  f"BWB {o['BWB']:.1f} ({dt:.0f}s, {len(got)}/{len(todo)})",
                  flush=True)  # fmt: skip
    if arg == "time":
        return
    bad = {k: v for k, v in rep.items() if v > 1e-9}
    if bad:
        raise SystemExit(f"code check failed: {bad}")
    rows = [got[i] for i in range(len(todo))]
    worst = {"pre": max(v for k, v in rep.items() if k.startswith(PRE)),
             "post": max(v for k, v in rep.items() if not k.startswith(PRE))}  # fmt: skip
    text = report(rows, sp_, worst)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "nw-fixedb-1.md").write_text(text)
    (RESULTS / "nw-fixedb-1.json").write_text(json.dumps(
        {"cv": {n: {"rows": len(s.rows.t), "lags": s.lags, "fb": cv_fb(len(s.rows.t), s.lags),
                    "kv": cv_kv(len(s.rows.t), s.lags)} for n, s in sp_.items()},
         "code_check": rep,
         "cells": [a1._clean({**c.__dict__, **o}) for c, o, _ in rows]}, indent=1))  # fmt: skip
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
