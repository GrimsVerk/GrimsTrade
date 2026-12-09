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
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3625
VARIANTS = ("A1", "A2", "A3")
ADD_EQ = ("R53", "W64", "R64")
ADD_BOND = ("W74",)
ADDED = (*ADD_EQ, *ADD_BOND)
PER_YEAR = {**t4.PER_YEAR, "R53": 1, "W64": 1, "R64": 1, "W74": 12}
RECORD = {"R53": (0.73, 415), "W64": (-0.54, 1056), "R64": (-0.96, 175), "W74": (0.54, 1636)}
SIGN = {"R53": -1, "W64": -1, "R64": -1, "W74": 1}  # the gates' predicted sides
# y flip of the adapters (the fitter tests the negative side): R53 / W64 / R64 are predicted < 0,
# no flip; W74 is predicted > 0, y -> -y (card). Found on the way: tally-3's code passes its SIGN
# (+1 for its bond gates, W41 and W50, -1 for W41n) as panel_from_capture's flip, so those were
# fitted on the mirror side of their prediction; with W74 off the joint draw (check B1 fails)
# W74 takes the card's side.
FLIP = {"R53": 1, "W64": 1, "R64": 1, "W74": -1}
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


def gen_source(  # pragma: no cover - needs the cache
    name: str,
) -> tuple[pp.Design, int, Callable[[int], np.ndarray]]:
    """(design, cached draw count, batch -> drawn doses (G, M, 25)), as the cache made them."""
    if name in t4.FIVE:
        jt = t2.Joint()
        z = t2.load_joint(name, "J")
        return jt.designs[name], z["t"].shape[1], lambda bi: jt.batch(bi, variant="J")[name]
    if name in t3.BOND:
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
             nb_A2=nblocks["A2"], nb_A3=nblocks["A3"], n_periods=s.np_,
             distinct=len(np.unique(s.p0)), rows=len(s.keep), **z)  # fmt: skip
    print(
        f"{name}: n {n}, A0 gaps {gap0:.1e} / {gap1:.1e}, lags {p.lags}, blocks "
        f"A2 {nblocks['A2']} A3 {nblocks['A3']}, median V ratio "
        + ", ".join(f"{k} {np.median(z[k] / z['v']):.3f}" for k in VARIANTS),
        flush=True,
    )


# ------------------------------------------------------------------ B: adapters


def src_r53() -> t3.Src:  # pragma: no cover - needs the cache
    """hhcredit1_r53.main up to the rows."""
    import hhcredit1 as h
    import hhcredit1_r53 as r53
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), r53.VARS)
    p = {v: {iso: {d.year: x for d, x in ser} for iso, ser in j[v].items()} for v in r53.VARS}
    dose = h.demean(r53.ratio_change(p["thh"], p["gdp"]))
    ex = jg.excess(p["eq_tr"], p["bill_rate"])
    clean = {}
    for iso, s in ex.items():
        hyper = jg.hyper_years(p["cpi"].get(iso, {}))
        clean[iso] = {y: v for y, v in s.items() if not jg.dropped(iso, y, hyper)}
    rows = r53.rows_for(r53.relative(clean), dose)

    def fit(rr: Sequence[Any], d: t3.Dose, k: int) -> tuple[float, float, int]:
        if k != 0:
            raise ValueError("R53 has no shifted calendars")
        return r53.fit(rr, d)

    return t3.Src(list(rows), dose, fit, (), lambda r: (str(r[0]), int(r[1])))


def src_reversal(e: np.ndarray, years: np.ndarray, markets: Sequence[str],
                 window: Sequence[int], build: Callable[[np.ndarray], Any]) -> t3.Src:  # fmt: skip
    """wide37-style rows (W64 / R64): dose D = sum of the market's relative log returns over the
    window, rows (market, outcome year) in the gate's own order (year, then market)."""
    import wide37 as w

    dm = w.dose(w.relative(e), window)
    dose = {c: {int(years[i]): float(dm[i, j]) for i in range(len(years))
                if math.isfinite(dm[i, j])} for j, c in enumerate(markets)}  # fmt: skip
    rw = build(e)
    rows = [(markets[int(jj)], int(yy)) for yy, jj in zip(rw.year, rw.market, strict=True)]
    if not np.allclose([dose[c][y] for c, y in rows], rw.d, rtol=0, atol=0):
        raise RuntimeError("dose dict does not give the gate's dose column")

    def fit(rr: Sequence[Any], d: t3.Dose, k: int) -> tuple[float, float, int]:
        if k != 0:
            raise ValueError("no shifted calendars")
        b, t = w.fit(rw)
        return b, t, len(rw.y)

    return t3.Src(rows, dose, fit, (), lambda r: (str(r[0]), int(r[1])))


def src_w64() -> t3.Src:  # pragma: no cover - needs the cache
    import wide37 as w

    markets, m = w.load()
    return src_reversal(m["local"], w.YEARS, markets, w.WINDOW, w.build)


def src_r64() -> t3.Src:  # pragma: no cover - needs the cache
    import reversal3rd1 as r6

    years, m, _notes = r6.load()  # cached Yahoo / BIS files read as they are (no request)
    return src_reversal(m["usd"], years, r6.CODES, r6.SKIP, lambda e: r6.build(e, years))


def src_w74() -> t3.Src:  # pragma: no cover - needs the cache
    """affinetp1.main up to the gate rows (ACM fits per country, TP10 detrended, relative)."""
    import affinetp1 as af
    import inflmemxc1 as ix
    import wide39 as w39
    from wide30 import detrend

    data = {c: af.country_data(c) for c in af.PANEL}
    tp10 = {}
    for c in af.PANEL:
        yd, short, _ = data[c]
        run = af.longest_run([m for m in yd if m in short])
        _model, out, _err = af.run_acm(run, yd, short)
        tp10[c] = out["tp10"]
    cpi, _ex, _ly, _sr = ix.load()
    own = {c: detrend(w39.country_unc(cpi[c])) for c in af.PANEL}
    dose = ix.demean(own, af.PANEL)
    tps = {c: detrend(tp10[c]) for c in af.PANEL}
    rows = af.outcome_rows(ix.relative(tps, af.PANEL), dose, *af.ROWS)
    spec = ix.FitSpec(controls=False)

    def fit(rr: Sequence[Any], d: t3.Dose, k: int) -> tuple[float, float, int]:
        return ix.fit(rr, d, k, spec)

    return t3.Src(rows, dose, fit, tuple(af.SHIFTS), lambda r: (str(r[0]), int(r[1])))


SOURCES = {"R53": src_r53, "W64": src_w64, "R64": src_r64, "W74": src_w74}


@dataclass
class Added:
    name: str
    src: t3.Src
    design: pp.Design
    fit_t: float
    fit_n: int


def load_added(name: str) -> Added:  # pragma: no cover - needs the cache
    """tally3.load for the four additions (own seeds)."""
    src = SOURCES[name]()
    res: list[tuple[float, float, int]] = []
    cap = t3.capture(lambda: res.append(src.fit(src.rows, src.dose, 0)))
    dz = src.dose
    cells = [src.cell(r) for r in src.rows if src.cell(r)[1] in dz.get(src.cell(r)[0], {})]
    if len(cells) != len(cap.y):
        raise RuntimeError(f"{name}: {len(cells)} dose-defined rows, {len(cap.y)} fitted")
    p, grid = t3.panel_from_capture(cap, cells, dz, FLIP[name])
    gi = 10 + ADDED.index(name)
    d = pp.Design(name, p, grid, True, src.shifts, [SEED, gi, 1], Path("-"), [SEED, gi, 4],
                  None)  # fmt: skip
    d.real_t = t3.adapter_t(p, grid, 0)[0]
    return Added(name, src, d, float(res[0][1]), int(res[0][2]))


def w74_map(w66: pp.Design, w74: pp.Design) -> Callable[[np.ndarray], np.ndarray]:
    """W66 doses (G66, M66, S) -> W74's grid: its four markets re-demeaned, on its months, NaN off
    its mask."""
    miss = [c for c in w74.p.markets if c not in w66.p.markets]
    if miss:
        raise RuntimeError(f"W66's dose has no {', '.join(miss)} (demeaned across its gate panel)")
    cols = [w66.p.markets.index(c) for c in w74.p.markets]
    o = w74.p.q0 - w66.p.q0
    g74 = w74.grid.shape[0]
    if o < 0 or o + g74 > w66.grid.shape[0]:
        raise RuntimeError("W66's grid does not cover W74's months")
    mk = w74.p.mask.reshape(w74.p.mask.shape + (1,))

    def f(x: np.ndarray) -> np.ndarray:
        z = x if x.ndim == 3 else x[:, :, None]
        out: np.ndarray = np.where(mk, redemean(z[o : o + g74], cols), np.nan)
        return out if x.ndim == 3 else out[:, :, 0]

    return f


def added_source(  # pragma: no cover - needs the cache
    name: str,
) -> tuple[pp.Design, int, Callable[[int], np.ndarray]]:
    g = load_added(name)
    n = 1000
    b1 = json.loads((cache_dir() / "check-ok.json").read_text()).get("B1", False)
    if name == "W74" and b1:
        ok = json.loads((t3.cache_dir() / "check-ok.json").read_text())
        jb = t3.BondJoint(tuple(n_ for n_ in t3.BOND if ok.get(n_)))
        f = w74_map(jb.gates["W66"].design, g.design)
        return g.design, n, lambda bi: f(jb.batch(bi, "J2")["W66"])
    bs = pp.outer_batches(g.design, "PS", n)
    return g.design, n, lambda bi: bs[bi]


def check_b() -> str:  # pragma: no cover - needs the cache
    """Reproduction of the four adapters (card checks 1-3) and check B1 for W74."""
    L = ["# tally-5: B checks before any power number", "",
         "| Gate | rows (record) | DK lags | controls | record t | gate's own fit t | adapter t | "
         "abs diff to own fit | shifted calendars: max abs diff (rows equal) | dose acf1 | "
         "reproduces |", "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|"]  # fmt: skip
    ok_gate: dict[str, bool] = {}
    gs: dict[str, Added] = {}
    for name in ADDED:
        try:
            g = load_added(name)
        except Exception as e:  # noqa: BLE001 - a gate that cannot load is dropped (card)
            ok_gate[name] = False
            L.append(f"| {name} | - | - | - | {RECORD[name][0]:+.2f} | - | - | - | - | - | "
                     f"**NO** (load: {type(e).__name__}: {str(e)[:100]}) |")  # fmt: skip
            continue
        gs[name] = g
        d = g.design
        s = FLIP[name]  # adapter t back on the gate's sign
        t_ad = s * d.real_t
        rec_t, rec_n = RECORD[name]
        dmax, rows_ok = 0.0, True
        for k in g.src.shifts:
            _, tk, nk = g.src.fit(g.src.rows, g.src.dose, k)
            ta, na = t3.adapter_t(d.p, d.grid, k)
            if math.isnan(tk) and math.isnan(ta):
                continue
            dmax = max(dmax, abs(s * ta - tk))
            rows_ok &= nk == na
        n0 = len(g5.sub(d.p, 0).keep)
        ok = (abs(t_ad - g.fit_t) < t3.FIT_TOL and abs(t_ad - rec_t) <= t3.REC_TOL + 1e-9
              and n0 == rec_n and n0 == g.fit_n and dmax < t3.FIT_TOL and rows_ok)  # fmt: skip
        ok_gate[name] = ok
        acf = float(np.nanmean([np.corrcoef(d.grid[:-1, j], d.grid[1:, j])[0, 1]
                                if (d.p.mask[:-1, j] & d.p.mask[1:, j]).sum() > 2 else np.nan
                                for j in range(d.grid.shape[1])]))  # fmt: skip
        sh = (f"{dmax:.1e} ({'yes' if rows_ok else 'NO'}; {len(g.src.shifts)} shifts)"
              if g.src.shifts else "none in the gate run")  # fmt: skip
        L.append(f"| {name} | {n0:,} ({rec_n:,}) | {d.p.lags} | {d.p.ctrl.shape[1]} | "
                 f"{rec_t:+.2f} | {g.fit_t:+.6f} | {t_ad:+.6f} | {abs(t_ad - g.fit_t):.1e} | "
                 f"{sh} | {acf:+.2f} | **{'yes' if ok else 'NO'}** |")  # fmt: skip
    # check B1
    b1 = False
    if ok_gate.get("W74"):
        w66 = t3.load("W66").design
        w74 = gs["W74"].design
        try:
            f = w74_map(w66, w74)
            real = f(w66.grid)
            m = w74.p.mask
            gap = float(np.max(np.abs(real[m] - w74.grid[m])))
            cover = bool(np.all(np.isfinite(real[m])))
            b1 = gap < 1e-10 and cover
            L += [
                "",
                f"Check B1 (W74's dose = W66's real dose on W74's four countries, "
                f"re-demeaned, on W74's months): largest gap {gap:.1e}; W66's grid covers every "
                f"W74 cell: {'yes' if cover else 'NO'}. **{'Passes' if b1 else 'FAILS'}.**",
            ]
        except RuntimeError as e:
            L += ["", f"Check B1 fails: {e}."]
    L += [
        "",
        "Entering: "
        + (", ".join(n for n, o in ok_gate.items() if o) or "none")
        + "; dropped: "
        + (", ".join(n for n, o in ok_gate.items() if not o) or "none")
        + ".",
    ]
    (cache_dir() / "check-ok.json").write_text(json.dumps({**ok_gate, "B1": b1}))
    return "\n".join(L) + "\n"


def run_b(name: str) -> None:  # pragma: no cover - needs the cache
    """1,000 PS draws (W74: tally-3's J2 joint batches through W66's dose), rule (d) summaries."""
    ok = json.loads((cache_dir() / "check-ok.json").read_text())
    if not ok.get(name):  # W74 without B1: own PS draws, independent (card)
        raise SystemExit(f"{name} did not pass its checks")
    d, n, gen = added_source(name)
    gi = 10 + ADDED.index(name)
    sy = pp.sd_y(d)
    t0 = time.time()
    for bi in range(math.ceil(n / pp.BATCH)):
        f = cache_dir() / f"{name}-{bi:03d}.npz"
        if f.exists():
            continue
        dz = gen(bi)
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in t2.R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, gi, bi, 1]),
                           np.random.default_rng([SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        np.savez(f, betas=betas, sd_w=sw, **z)
        print(f"{name} batch {bi} {time.time() - t0:.0f}s", flush=True)


def t3_like_draws(name: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(cache_dir().glob(f"{name}-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


# ------------------------------------------------------------------ report

MAPS = ("T4", *VARIANTS)  # T4 = tally-4's own-lag map
MAP_NAME = {"T4": "tally-4 (own lags L)", "A1": "A1 Bartlett 2L + 1",
            "A2": "A2 annual blocks", "A3": "A3 blocks covering L + 1"}  # fmt: skip
EQ11 = t4.EQUITY
BOND6 = t4.BOND
JST = ("W38", "W39", "W41n", "W41")  # tally-3's E-S group


@dataclass
class TG:
    """One gate in the IR tally: grid, planted t and rule (d) passes (R, N), years, rho per map."""

    name: str
    grid: tuple[float, ...]
    t: np.ndarray
    passes: np.ndarray
    years: float
    rows: int
    rho: dict[str, np.ndarray]


def level(f: np.ndarray, lv: float = 0.05) -> float:
    return t4.first_below(f, lv)


def tallies(mix: Mapping[str, np.ndarray], added: Sequence[str]) -> dict[str, Any]:
    """Every IR reading of tally-4 on one map, plus the additions (independent)."""
    q = {n: 1 - m.mean(axis=1) for n, m in mix.items()}
    f5 = t4.fail_joint([mix[n] for n in t4.FIVE]).mean(axis=1)
    ind11 = (*t4.OUT3, *t4.NEW)
    add_eq = [n for n in ADD_EQ if n in added]
    add_b = [n for n in ADD_BOND if n in added]

    def eq(five: np.ndarray, gates: Sequence[str]) -> np.ndarray:
        out = five.copy()
        for n in gates:
            out = out * q[n]
        return out

    def jst_min(extra: Sequence[str] = ()) -> np.ndarray:
        out: np.ndarray = np.minimum.reduce([q[n] for n in (*JST, *extra)])
        return out

    jst_add = [n for n in ("W64", "R53") if n in add_eq]
    rest_add = [n for n in add_eq if n not in jst_add]
    cur = {
        "equity main (eleven)": eq(f5, ind11),
        "equity E-S1 (eleven)": f5 * jst_min() * np.minimum(q["W57"], q["W50"]),
        "equity E-S2 (eleven)": np.minimum.reduce([f5, q["W57"], q["W50"]]) * jst_min(),
        "equity without W41 (ten)": eq(f5, [n for n in ind11 if n != "W41"]),
        "equity with additions": eq(f5, (*ind11, *add_eq)),
        "equity with additions, E-S2": eq(np.minimum.reduce([f5, q["W57"], q["W50"]])
                                          * jst_min(jst_add), rest_add),
        "equity with additions, without W41": eq(f5, [n for n in (*ind11, *add_eq)
                                                      if n != "W41"]),
    }  # fmt: skip
    fb = t4.fail_joint([mix[n] for n in BOND6]).mean(axis=1)
    cur["bond J2 six"] = fb
    cur["bond six, independent"] = np.prod([q[n] for n in BOND6], axis=0)
    cur["bond with W74"] = eq(fb, add_b)
    out: dict[str, Any] = {k: {"IR90": level(f, 0.10), "IR95": level(f)} for k, f in cur.items()}
    loo: dict[str, dict[str, float]] = {}
    for tag, gates in (("equity main (eleven)", ()), ("equity with additions", add_eq)):
        d = {}
        for n in (*EQ11, *gates):
            if n in t4.FIVE:
                five = t4.fail_joint([mix[m] for m in t4.FIVE if m != n]).mean(axis=1)
                d[n] = level(eq(five, (*ind11, *gates)))
            else:
                d[n] = level(eq(f5, [m for m in (*ind11, *gates) if m != n]))
        loo[tag] = d
    for tag, gates in (("bond J2 six", ()), ("bond with W74", add_b)):
        d = {}
        for n in (*BOND6, *gates):
            if n in BOND6:
                fbl = t4.fail_joint([mix[m] for m in BOND6 if m != n]).mean(axis=1)
                d[n] = level(eq(fbl, gates))
            else:
                d[n] = level(fb)
        loo[tag] = d
    out["loo"] = loo
    out["carried"] = {k: [n for n, v in d.items() if v > (1 + LOO_RULE) * out[k]["IR95"]]
                      for k, d in loo.items()}  # fmt: skip
    return out


def load_tg(name: str, t4js: Mapping[str, Any]) -> TG:  # pragma: no cover - needs the cache
    p8_guard(f"A-{name}.npz")  # refuse P8-gate draws before touching the cache
    a = np.load(p8_guard(cache_dir() / f"A-{name}.npz"))
    if name in ADDED:
        z = t3_like_draws(name)
        grid, passes = tuple(t2.R2), t2.rule_d(z, 2)
        yrs, rows = float(a["distinct"]) / PER_YEAR[name], int(a["rows"])
    elif name in t4.FIVE:
        z, grid = t2.load_joint(name, "J"), tuple(t2.R2)
        passes = t2.rule_d(z, t2.need(name))
    elif name in t4.BOND:
        z, grid = t3.load_draws(f"{name}-J2"), tuple(t3.R2)
        passes = t2.rule_d(z, t3.need(name))
    elif name in t4.NEW:
        z, grid = t3.load_draws(f"{name}-PS"), tuple(t3.R2)
        passes = t2.rule_d(z, t3.need(name))
    else:
        z, grid = t2.load_outside(name), tuple(t2.R1)
        passes = t2.rule_d(z, t2.need(name))
    if name not in ADDED:
        pg = t4js["per_gate"][name]
        yrs, rows = float(pg["years"]), int(pg["rows"])
    n = len(a["v"])
    rho = {"T4": np.ones(n), **{k: np.sqrt(a["v"] / a[k]) for k in VARIANTS}}
    return TG(name, grid, z["t"], passes, yrs, rows, rho)


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    from datetime import UTC, datetime

    t4js = json.loads((RESULTS / "tally-4.json").read_text())
    okb = json.loads((cache_dir() / "check-ok.json").read_text())
    added = [n for n in ADDED if okb.get(n)]
    gs = {n: load_tg(n, t4js) for n in (*EQ11, *BOND6, *added)}
    n5 = min(gs[n].t.shape[1] for n in t4.FIVE)
    nb = min(gs[n].t.shape[1] for n in BOND6)
    ncut = {n: n5 if n in t4.FIVE else nb if n in BOND6 else gs[n].t.shape[1] for n in gs}
    js: dict[str, Any] = {"added": added, "per_gate": {}, "maps": {}}
    mixes: dict[str, dict[str, np.ndarray]] = {m: {} for m in MAPS}
    ir1: dict[str, dict[str, float]] = {}
    for n, g in gs.items():
        a = np.load(p8_guard(cache_dir() / f"A-{n}.npz"))
        pg: dict[str, Any] = {"lags": int(a["lags"]), "A0_gap_r0": float(a["gap0"]),
                              "A0_gap_r1": float(a["gap1"]), "nb_A2": int(a["nb_A2"]),
                              "nb_A3": int(a["nb_A3"]), "years": g.years, "rows": g.rows,
                              "draws": ncut[n]}  # fmt: skip
        for k in VARIANTS:
            pg[f"V_ratio_{k}"] = float(np.median(a[k] / a["v"]))
        t = g.t[:, : ncut[n]]
        ir1[n] = {}
        for m in MAPS:
            dl = delta_scaled(t, g.rho[m][: ncut[n]])
            mp = t4.ir_map(dl, g.grid, g.years)
            mixes[m][n] = t4.mixed(g.passes[:, : ncut[n]], mp)
            irr = float(np.interp(0.1, np.sqrt(g.grid), dl) / math.sqrt(g.years))
            ir1[n][m] = irr
            pg[f"IR_r1_{m}"] = irr
            pg[f"IR95_{m}"] = t4.first_at(mixes[m][n].mean(axis=1), 0.95)
        if n in ADDED:
            pr = g.passes.mean(axis=1)
            pg["power"] = {str(r): float(np.interp(math.sqrt(r), np.sqrt(g.grid), pr))
                           for r in (0.0, 0.005, 0.01, 0.02, 0.04)}  # fmt: skip
            pg["mean_t0"] = float(np.nanmean(g.t[0]))
            pg["r50"] = t3.r_level(list(pr), 0.5)
        js["per_gate"][n] = pg
    for m in MAPS:
        js["maps"][m] = tallies(mixes[m], added)
    # check T: the tally-4 map reproduces tally-4's readings
    t4m = js["maps"]["T4"]
    pairs = {
        "equity main": (t4m["equity main (eleven)"]["IR95"], t4js["equity"][
            "main: eleven gates, W41 in (J five x six independent)"]["IR95"]),
        "E-S1": (t4m["equity E-S1 (eleven)"]["IR95"], t4js["equity"]["E-S1 bounds"]["IR95"]),
        "E-S2": (t4m["equity E-S2 (eleven)"]["IR95"], t4js["equity"]["E-S2 bounds"]["IR95"]),
        "without W41": (t4m["equity without W41 (ten)"]["IR95"], t4js["equity"][
            "without W41 (J five x five independent)"]["IR95"]),
        "bond J2": (t4m["bond J2 six"]["IR95"], t4js["bond"]["J2 joint (counted)"]["IR95"]),
        "bond independent": (t4m["bond six, independent"]["IR95"], t4js["bond"][
            "independent product of the same marginals"]["IR95"]),
    }  # fmt: skip
    ok_t = all(abs(a - b) < 1e-9 for a, b in pairs.values())
    js["check_T"] = {k: list(v) for k, v in pairs.items()}
    js["check_T_ok"] = ok_t
    # proposal
    moves = {m: {k: js["maps"][m][k]["IR95"] / t4m[k]["IR95"] - 1
                 for k in ("equity main (eleven)", "bond J2 six")} for m in VARIANTS}  # fmt: skip
    keep = all(abs(moves[m][k]) < 0.10 for m in ("A1", "A3") for k in moves[m])
    js["moves"] = moves
    js["proposal"] = "T4" if keep else "A1"
    prop = js["proposal"]

    def fi(x: float) -> str:
        return t4.fi(x)

    gap_a0 = max(max(p["A0_gap_r0"], p["A0_gap_r1"]) for p in js["per_gate"].values())
    js["check_A0_gap"] = gap_a0
    L = [f"# tally-5: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Post hoc, descriptive (card `cards/tally-5.md`). IR = delta / sqrt(years) of each gate's "
         "implied position; delta re-weighted per draw by sqrt(V_gate / V_alt) (A1 Bartlett lags "
         "2L + 1; A2 non-overlapping annual blocks; A3 non-overlapping blocks of whole years "
         "covering L + 1 periods). Rule (d) (W74) / (d') (R53, W64, R64) pass booleans per draw.",
         "", "## Check A0 and check T", "",
         "Check A0 (regenerated draws, own-lag V, reproduce every cached t at r 0 and r 1%): "
         f"largest gap {gap_a0:.1e} over {len(gs)} gates: "
         f"**{'passes' if gap_a0 < TOL_A0 else 'FAILS'}**.",
         "", "Check T (this lane's tally code on tally-4's map reproduces tally-4's IR95s): "
         + "; ".join(f"{k} {fi(a)} vs {fi(b)}" for k, (a, b) in pairs.items())
         + f": **{'passes' if ok_t else 'FAILS'}**.", "",
         "## A: the map per gate", "",
         "| Gate | L | blocks A2 / A3 | V ratio A1 / A2 / A3 (median) | IR at r 1%: T4 | A1 | A2 | "
         "A3 | single-gate IR95: T4 | A1 | A2 | A3 |",
         "|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for n, pg in js["per_gate"].items():
        few = " (few)" if min(pg["nb_A2"], pg["nb_A3"]) < FEW_BLOCKS else ""
        L.append(f"| {n} | {pg['lags']} | {pg['nb_A2']} / {pg['nb_A3']}{few} | "
                 + " / ".join(f"{pg[f'V_ratio_{k}']:.2f}" for k in VARIANTS) + " | "
                 + " | ".join(f"{pg[f'IR_r1_{m}']:.3f}" for m in MAPS) + " | "
                 + " | ".join(fi(pg[f"IR95_{m}"]) for m in MAPS) + " |")  # fmt: skip
    L += ["", "Blocks are counted over each gate's DK period span (empty blocks add 0).", "",
          "## Tallies on each map (IR95; IR90 in brackets)", "",
          "| Reading | " + " | ".join(MAP_NAME[m] for m in MAPS) + " |",
          "|---|" + "---:|" * len(MAPS)]  # fmt: skip
    for k in js["maps"]["T4"]:
        if k in ("loo", "carried"):
            continue
        L.append(f"| {k} | " + " | ".join(
            f"{fi(js['maps'][m][k]['IR95'])} ({fi(js['maps'][m][k]['IR90'])})" for m in MAPS)
            + " |")  # fmt: skip
    L += [
        "",
        "Moves against tally-4's map (equity main, bond J2): "
        + "; ".join(
            f"{m} {100 * moves[m]['equity main (eleven)']:+.1f}% / "
            f"{100 * moves[m]['bond J2 six']:+.1f}%"
            for m in VARIANTS
        )
        + f". **Card rule -> proposed headline map: {MAP_NAME[prop]}** (the lead decides).",
        "",
    ]
    L += ["## Leave one out (25% line)", ""]
    for m in sorted({"T4", prop}):
        for k, d in js["maps"][m]["loo"].items():
            base = js["maps"][m][k]["IR95"]
            L.append(
                f"- {MAP_NAME[m]}, {k} (IR95 {fi(base)}): "
                + "; ".join(f"{n} {fi(v)} ({100 * (v / base - 1):+.0f}%)" for n, v in d.items())
                + f". **Carried by: {', '.join(js['maps'][m]['carried'][k]) or 'no single gate'}.**"
            )
    L += [
        "",
        "## B: the additions per gate",
        "",
        "| Gate | rule | rows | Y | mean t at r 0 | power r 0 | 0.5% | **1%** | 2% | 4% | r50 | "
        "IR at r 1% | single-gate IR95 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for n in added:
        pg = js["per_gate"][n]
        pw = pg["power"]
        L.append(
            f"| {n} | {'d' if n == 'W74' else 'd-prime'} | {pg['rows']:,} | {pg['years']:.1f} | "
            f"{pg['mean_t0']:+.2f} | "
            + " | ".join(f"{100 * pw[r]:.1f}" for r in pw)
            + f" | {t4.fr(pg['r50'])} | {pg['IR_r1_T4']:.3f} | {fi(pg['IR95_T4'])} |"
        )
    return "\n".join(L) + "\n", js


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "a":
        for name in argv[1:]:
            t0 = time.time()
            run_a(name)
            print(f"  {time.time() - t0:.0f}s", flush=True)
    elif cmd == "check":
        md = check_b()
        (RESULTS / "tally-5-check.md").write_text(md)
        print(md)
    elif cmd == "report":
        md, js = report()
        (RESULTS / "tally-5.md").write_text(md)
        (RESULTS / "tally-5.json").write_text(json.dumps(js, indent=1))
        print(md)
    elif cmd == "run":
        run_b(argv[1])
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
