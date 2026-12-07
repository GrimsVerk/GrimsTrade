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
from collections.abc import Callable, Sequence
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
SIGN = {"R53": -1, "W64": -1, "R64": -1, "W74": 1}  # the gates' predicted sides
# y flip of the adapters (the fitter tests the negative side): R53 / W64 / R64 are predicted < 0,
# no flip; W74 is predicted > 0, y -> -y (card). Found on the way: tally-3's code passes its SIGN
# (+1 for its bond gates and W41, -1 for W41n) as panel_from_capture's flip, so those gates were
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
             nb_A2=nblocks["A2"], nb_A3=nblocks["A3"], n_periods=s.np_, **z)  # fmt: skip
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
    elif cmd == "check":
        md = check_b()
        (RESULTS / "tally-5-check.md").write_text(md)
        print(md)
    elif cmd == "run":
        run_b(argv[1])
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
