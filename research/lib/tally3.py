"""Lane tally-3: extend the failed-panel-gate evidence tally (research/cards/tally-3.md; card
pushed before this script's first run). Post hoc, descriptive.

Equity: W41, W41n, W50 (own PS draws, independent; joined to tally-2's stored all-fail curve of
eight gates). Bond: W63, W66, W70, W76, R76, W78 (one joint shared-phase draw over their distinct
doses, tally-2's J2 machinery; W66 and W70 share one dose). Each gate is loaded by its own code,
its design captured from its own fit (`gatepower.dk_fit`) and turned into a `gatenull5.Panel`,
the object `panelpower1.batch_stats` fits; gates predicted positive get y -> -y. Rule (d) as
tally-1 / tally-2.

Correction (tally-6, 2026-12-08): until then `load()` passed `sign(name)` as the y flip, the
reverse of the convention above, so all nine gates were planted and tested on the mirror side of
their prediction (tally-3's cached draws in `tally-3/` are those). `flip_of` now gives the stated
convention; tally-6 re-ran the draws with the same seeds into `tally-6/` (`CACHE_NAME`).

Nothing re-scored, no verdict or count change. Cached files are untrusted downloads: run with
`python -I`.

    uv run python -I research/lib/tally3.py check               # reproduction + checks 3, E
    uv run python -I research/lib/tally3.py time W41            # 5-draw timing, no rates
    uv run python -I research/lib/tally3.py run W41             # equity PS draws -> cache
    uv run python -I research/lib/tally3.py bond W66 J2 0 40    # bond joint batches -> cache
    uv run python -I research/lib/tally3.py report              # -> results/tally-3.md / .json

Pure functions are tested offline in tests/test_tally3.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import panelpower1 as pp  # noqa: E402
import tally2 as t2  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3623
EQUITY = ("W41", "W41n", "W50")
BOND = ("W63", "W66", "W70", "W76", "R76", "W78")
SIGN = {"W41n": -1}  # predicted side; every other gate here +1
NEED = {"W50": 1}  # shifted rank needed; every other gate 2
DEMEANED = {"W41": False, "W41n": False}  # S demeaned by period; every other gate True
# record (t, rows); rows None where the record table gives none (printed, compared by eye)
RECORD: dict[str, tuple[float, int | None]] = {
    "W41": (-1.74, 9300), "W41n": (-1.27, 305), "W50": (0.39, 534), "W63": (-0.70, 2461),
    "W66": (-1.59, 2461), "W70": (-2.49, 2471), "W76": (2.67, None), "R76": (1.25, None),
    "W78": (-0.35, None),
}  # fmt: skip
DOSE_OF = {"W63": "W63", "W66": "W66", "W70": "W66", "W76": "W76", "R76": "R76", "W78": "W78"}
DOSES = ("W63", "W66", "W76", "R76", "W78")  # distinct bond doses, joint draw column order
R2 = t2.R2
R_FINE = t2.R_FINE
LEVELS = (0.10, 0.05)
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)
N_BOOT = 2000
REC_TOL = 0.005
FIT_TOL = 1e-8
CACHE_NAME = "tally-3"  # tally-3's mirror-side draws; tally-6 sets "tally-6" (correct side)


def sign(name: str) -> int:
    return SIGN.get(name, 1)


def flip_of(name: str) -> int:
    """y flip of the adapter: the fitter's negative side is the predicted side, so a gate
    predicted positive gets y -> -y (-1) and a gate predicted negative keeps y (+1)."""
    return -sign(name)


def need(name: str) -> int:
    return NEED.get(name, 2)


# ------------------------------------------------------------------ pure pieces


Dose = Mapping[str, Mapping[int, float]]


@dataclass
class Captured:
    x: np.ndarray
    y: np.ndarray
    period: np.ndarray
    lags: int


def capture(call: Callable[[], object]) -> Captured:
    """The (x, y, period, lags) of the last `gatepower.dk_fit` call made by `call`, NaN rows
    dropped as dk_fit drops them."""
    import gatepower as gpw

    seen: list[Captured] = []
    orig = gpw.dk_fit

    def rec(x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int, j: int) -> Any:
        ok = ~(np.isnan(x).any(axis=1) | np.isnan(y))
        seen.append(Captured(x[ok].copy(), y[ok].copy(), np.asarray(period)[ok].copy(), lags))
        return orig(x, y, period, lags, j)

    gpw.dk_fit = rec  # type: ignore[assignment]
    try:
        call()
    finally:
        gpw.dk_fit = orig  # type: ignore[assignment]
    return seen[-1]


def dose_grid(dose: Dose) -> tuple[list[str], int, np.ndarray, np.ndarray]:
    """(markets sorted, first period, grid (G, M) NaN where undefined, mask) of a dose dict."""
    markets = sorted(c for c in dose if dose[c])
    pers = [p for c in markets for p in dose[c]]
    p0, p1 = min(pers), max(pers)
    grid = np.full((p1 - p0 + 1, len(markets)), np.nan)
    for j, c in enumerate(markets):
        for p, v in dose[c].items():
            grid[p - p0, j] = v
    return markets, p0, grid, ~np.isnan(grid)


def panel_from_capture(
    cap: Captured, cells: Sequence[tuple[str, int]], dose: Dose, flip: int
) -> tuple[g5.Panel, np.ndarray]:
    """gatenull5.Panel from a captured gate design: cells[n] = (market, dose period) of the n-th
    captured row; columns of x: dose, controls, one dummy per market. flip = -1 negates y."""
    markets, p0, grid, mask = dose_grid(dose)
    if len(cells) != len(cap.y):
        raise RuntimeError(f"row bookkeeping mismatch ({len(cells)} cells, {len(cap.y)} rows)")
    mi = {c: j for j, c in enumerate(markets)}
    mk = np.array([mi[c] for c, _ in cells])
    d = np.array([q for _, q in cells])
    n_dum = len(set(mk.tolist()))
    nctrl = cap.x.shape[1] - 1 - n_dum
    off = cap.period - d
    if len(set(off.tolist())) != 1:
        raise RuntimeError("DK period is not the dose period plus a constant")
    p = g5.Panel(markets=markets, mk=mk, d=d, y=flip * cap.y, ctrl=cap.x[:, 1 : 1 + nctrl].copy(),
                 lags=int(cap.lags), q0=p0, mask=mask)  # fmt: skip
    dz = g5.row_values(p, grid[:, :, None], 0)[:, 0]
    if not np.array_equal(dz, cap.x[:, 0]):
        raise RuntimeError("dose grid does not give the captured dose column")
    return p, grid


def adapter_t(p: g5.Panel, grid: np.ndarray, k: int) -> tuple[float, int]:
    """(t, rows) of the adapter at shift k (on the possibly flipped outcome)."""
    x = g5.row_values(p, grid[:, :, None], k)
    return float(g5.dk_t(p, k, x)[1][0]), len(g5.sub(p, k).keep)


def dict_corr(a: Dose, b: Dose) -> tuple[float, int]:
    """Pooled correlation of two dose dicts on common (market, period) cells, each market
    demeaned over its common cells (tally-1's pair_corr on dicts)."""
    num = sa = sb = 0.0
    n = 0
    for c in sorted(set(a) & set(b)):
        ks = sorted(set(a[c]) & set(b[c]))
        if len(ks) < 2:
            continue
        x = np.array([a[c][k] for k in ks])
        y = np.array([b[c][k] for k in ks])
        x, y = x - x.mean(), y - y.mean()
        num += float(x @ y)
        sa += float(x @ x)
        sb += float(y @ y)
        n += len(ks)
    return (num / math.sqrt(sa * sb) if sa > 0 and sb > 0 else math.nan), n


def all_fail(passes: Mapping[str, np.ndarray]) -> np.ndarray:
    """Share of draws where every gate fails; passes (R, N) booleans on common draws."""
    allf = np.ones_like(next(iter(passes.values())), dtype=bool)
    for v in passes.values():
        allf &= ~v
    out: np.ndarray = allf.mean(axis=1)
    return out


def r_level(rates: Sequence[float], level: float, grid: Sequence[float] = R2) -> float:
    """Smallest r (fine grid) with power >= level (fail < 1 - level); inf if not reached."""
    f = 1.0 - t2.on_fine(rates, grid)
    return t2.first_below(f, 1.0 - level + 1e-12)


# ------------------------------------------------------------------ the gates (need the cache)


@dataclass
class Src:
    rows: list[Any]
    dose: Dose
    fit: Callable[[Sequence[Any], Dose, int], tuple[float, float, int]]
    shifts: tuple[int, ...]
    cell: Callable[[Any], tuple[str, int]]


def source(name: str) -> Src:  # pragma: no cover - needs the cache
    """Rows, dose and fit of a gate, built by its own code (copied from its main up to the rows,
    or panelsnull2.load_gate)."""
    import inflmemxc1 as ix

    if name in ("W41", "W41n", "W50", "W63"):
        import panelsnull2 as ps2

        g = ps2.load_gate(name)
        cell = (lambda r: (str(r[0]), int(r[1]) - 1)) if name == "W41n" else (
            lambda r: (str(r[0]), int(r[1])))  # fmt: skip
        return Src(list(g.rows), g.dose, g.fit, tuple(g.shifts), cell)

    def fit(rr: Sequence[Any], d: Dose, k: int) -> tuple[float, float, int]:
        return ix.fit(rr, d, k)

    def cell(r: Any) -> tuple[str, int]:
        return str(r[0]), int(r[1])

    from wide30 import detrend

    if name == "W66":
        import wide39 as w39

        cpi, ex, _ly, _sr = ix.load()
        own = {c: detrend(w39.country_unc(cpi[c])) for c in w39.WITH_US}
        dose = ix.demean(own, w39.GATE)
        rows = ix.rows_for(ix.relative(ex, w39.GATE), dose, *w39.ROWS)
        return Src(rows, dose, fit, tuple(ix.SHIFTS), cell)
    if name == "W70":
        import wide39 as w39
        import zccurve1 as zc
        import zccurve1gate as zg

        cpi, _ex, _ly, sr = ix.load()
        curves = {c: zc.curve(c) for c in zg.WITH_US}
        own = {c: detrend(w39.country_unc(cpi[c])) for c in zg.WITH_US}
        dose = ix.demean(own, zg.GATE)
        loc = zg.trade_panel(curves, sr, zg.WITH_US)
        rows = ix.rows_for(ix.relative(loc, zg.GATE), dose, *zg.ROWS)
        return Src(rows, dose, fit, tuple(ix.SHIFTS), cell)
    if name == "W76":
        import wide47 as w47
        import zccurve1 as zc

        _c, _e, _l, sr = ix.load()
        curves = {c: zc.curve(c) for c in (*w47.PANEL, *w47.PAR)}
        loc, car = w47.trades(curves, sr, w47.PANEL)
        dose = ix.demean(car, w47.PANEL)
        rows = w47.rows_gap(ix.relative(loc, w47.PANEL), dose, *w47.ROWS)
        return Src(rows, dose, fit, tuple(w47.SHIFTS), cell)
    if name == "R76":
        import parcarry1 as pc
        import wide47 as w47
        import zccurve1 as zc

        _c, _e, _l, sr = ix.load()
        curves = {c: zc.curve(c) for c in (*pc.PANEL, *pc.ZERO)}
        loc, car = w47.trades(curves, sr, pc.PANEL)
        dose = ix.demean(car, pc.PANEL)
        rows = w47.rows_gap(ix.relative(loc, pc.PANEL), dose, *pc.ROWS)
        return Src(rows, dose, fit, tuple(pc.SHIFTS), cell)
    if name == "W78":
        import tprtgate1 as tg

        _c, ex, _l, _sr = ix.load()
        tp = tg.load_tp()
        dose = tg.demean_min({c: tp[c]["rt"] for c in tg.PANEL}, tg.PANEL)
        rel = ix.relative({c: ex[c] for c in tg.PANEL}, tg.PANEL)
        rows = ix.rows_for(rel, dose, *tg.ROWS)
        return Src(rows, dose, fit, tuple(ix.SHIFTS), cell)
    raise KeyError(name)


@dataclass
class Gate:
    name: str
    src: Src
    design: pp.Design
    fit_t: float
    fit_n: int


def load(name: str) -> Gate:  # pragma: no cover - needs the cache
    src = source(name)
    res: list[tuple[float, float, int]] = []
    cap = capture(lambda: res.append(src.fit(src.rows, src.dose, 0)))
    dz = src.dose
    cells = [src.cell(r) for r in src.rows if src.cell(r)[1] in dz.get(src.cell(r)[0], {})]
    if len(cells) != len(cap.y):  # rows with a NaN value dropped by the fit
        ok = [src.cell(r) for r in src.rows if src.cell(r)[1] in dz.get(src.cell(r)[0], {})]
        raise RuntimeError(f"{name}: {len(ok)} dose-defined rows, {len(cap.y)} fitted")
    p, grid = panel_from_capture(cap, cells, dz, flip_of(name))
    gi = (EQUITY + BOND).index(name)
    d = pp.Design(name, p, grid, DEMEANED.get(name, True), src.shifts, [SEED, gi, 1],
                  Path("-"), [SEED, gi, 4], None)  # fmt: skip
    d.real_t = adapter_t(p, grid, 0)[0]
    return Gate(name, src, d, float(res[0][1]), int(res[0][2]))


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / CACHE_NAME
    c.mkdir(parents=True, exist_ok=True)
    return c


# ------------------------------------------------------------------ bond joint draw


class BondJoint:  # pragma: no cover - needs the cache
    """The bond gates, their distinct doses on one monthly calendar."""

    def __init__(self, gates: Sequence[str] = BOND) -> None:
        self.gates = {n: load(n) for n in gates}
        self.doses = [k for k in DOSES if any(DOSE_OF[n] == k for n in gates)]
        self.grid = {k: self.gates[k].design.grid for k in self.doses}
        self.mask = {k: self.gates[k].design.p.mask for k in self.doses}
        self.markets = {k: list(self.gates[k].design.p.markets) for k in self.doses}
        q0 = {k: self.gates[k].design.p.q0 for k in self.doses}
        self.q0 = min(q0.values())
        self.offsets = [q0[k] - self.q0 for k in self.doses]
        for n in gates:  # a gate sharing a dose must have the identical grid
            k = DOSE_OF[n]
            if not np.array_equal(self.gates[n].design.grid, self.grid[k], equal_nan=True):
                raise RuntimeError(f"{n} does not share {k}'s dose grid")

    def dicts(self) -> dict[str, dict[str, dict[int, float]]]:
        return {k: {c: dict(v) for c, v in self.gates[k].src.dose.items()} for k in self.doses}

    def real_corr(self) -> np.ndarray:
        dd = self.dicts()
        c = np.eye(len(self.doses))
        for i, a in enumerate(self.doses):
            for j, b in enumerate(self.doses):
                if i < j:
                    r, n = dict_corr(dd[a], dd[b])
                    c[i, j] = c[j, i] = r if n >= 2 and math.isfinite(r) else 0.0
        return c

    def filled(self) -> np.ndarray:
        if not hasattr(self, "_filled"):
            z, dfd = t2.stack([self.grid[k] for k in self.doses],
                              [self.mask[k] for k in self.doses], self.offsets)  # fmt: skip
            cg = [i for i, k in enumerate(self.doses) for _ in self.markets[k]]
            cm = [m for k in self.doses for m in self.markets[k]]
            self._filled = t2.fill_stack(z, dfd, cg, cm, self.real_corr())
        return self._filled

    def batch(self, bi: int, variant: str, s: int = pp.BATCH) -> dict[str, np.ndarray]:
        rng = np.random.default_rng([SEED, 50, bi])
        z = self.filled() if variant == "J2" else None
        out = t2.joint_phase(rng, [self.grid[k] for k in self.doses],
                             [self.mask[k] for k in self.doses], self.offsets, s, z)  # fmt: skip
        return dict(zip(self.doses, out, strict=True))

    def to_dict(self, k: str, x: np.ndarray) -> dict[str, dict[int, float]]:
        q0 = self.gates[k].design.p.q0
        mk = self.mask[k]
        return {c: {q0 + int(g): float(x[g, j]) for g in np.flatnonzero(mk[:, j])}
                for j, c in enumerate(self.markets[k])}  # fmt: skip


# ------------------------------------------------------------------ check (before any rate)


def check() -> str:  # pragma: no cover - needs the cache
    L = [f"# tally-3: checks before any rate, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "## Reproduction (card checks 1-3), every gate", "",
         "Adapter t on the gate's predicted side (y negated for gates predicted positive, so the "
         "adapter's t is -1 x the gate's; shown here back on the gate's sign).", "",
         "| Gate | rows (record) | DK lags | controls | record t | gate's own fit t | adapter t | "
         "abs diff to own fit | shifted calendars: max abs diff (rows equal) | dose acf1 | "
         "fitter-side t (side right) | reproduces |",
         "|---|---|---:|---:|---:|---:|---:|---:|---|---:|---|---|"]  # fmt: skip
    ok_gate: dict[str, bool] = {}
    for name in EQUITY + BOND:
        try:
            g = load(name)
        except Exception as e:  # noqa: BLE001 - a gate that cannot load is dropped (card)
            ok_gate[name] = False
            L.append(f"| {name} | - | - | - | {RECORD[name][0]:+.2f} | - | - | - | - | - | - | "
                     f"**NO** (load: {type(e).__name__}: {str(e)[:80]}) |")  # fmt: skip
            continue
        d, s = g.design, flip_of(name)
        t_ad = s * d.real_t  # back on the gate's sign (flip is its own inverse)
        rec_t, rec_n = RECORD[name]
        dmax, rows_ok = 0.0, True
        for k in g.src.shifts:
            _, tk, nk = g.src.fit(g.src.rows, g.src.dose, k)
            ta, na = adapter_t(d.p, d.grid, k)
            if math.isnan(tk) and math.isnan(ta):
                continue
            dmax = max(dmax, abs(s * ta - tk))
            rows_ok &= nk == na
        n0 = len(g5.sub(d.p, 0).keep)
        # side check independent of the flip code (tally-6): on the fitter's side the adapter t
        # carries the sign of -(predicted sign x record t)
        side_ok = math.copysign(1.0, d.real_t) == -math.copysign(1.0, sign(name) * rec_t)
        ok = side_ok and (abs(t_ad - g.fit_t) < FIT_TOL and abs(t_ad - rec_t) <= REC_TOL + 1e-9
              and (rec_n is None or n0 == rec_n) and n0 == g.fit_n and dmax < FIT_TOL
              and rows_ok)  # fmt: skip
        ok_gate[name] = ok
        acf = float(np.nanmean([np.corrcoef(d.grid[:-1, j], d.grid[1:, j])[0, 1]
                                if (d.p.mask[:-1, j] & d.p.mask[1:, j]).sum() > 2 else np.nan
                                for j in range(d.grid.shape[1])]))  # fmt: skip
        L.append(f"| {name} | {n0:,} ({'-' if rec_n is None else f'{rec_n:,}'}) | {d.p.lags} | "
                 f"{d.p.ctrl.shape[1]} | {rec_t:+.2f} | {g.fit_t:+.6f} | {t_ad:+.6f} | "
                 f"{abs(t_ad - g.fit_t):.1e} | {dmax:.1e} ({'yes' if rows_ok else 'NO'}; "
                 f"{len(g.src.shifts)} shifts) | {acf:+.2f} | {d.real_t:+.4f} "
                 f"({'yes' if side_ok else 'NO'}) | "
                 f"**{'yes' if ok else 'NO'}** |")  # fmt: skip
    (cache_dir() / "check-ok.json").write_text(json.dumps(ok_gate))
    # check E: equity pairs sharing a calendar
    L += [
        "",
        "## Check E: real pooled dose correlation of the equity pairs sharing a calendar",
        "",
        "| Pair | rho | common cells | >= 0.20 (bound in main) |",
        "|---|---:|---:|---|",
    ]
    cE = {}
    for a, b, da, db in equity_pairs():
        r, n = dict_corr(da, db)
        cE[f"{a}-{b}"] = [r, n]
        L.append(f"| {a}-{b} | {r:+.3f} | {n:,} | {'yes' if abs(r) >= 0.2 else 'no'} |")
    (cache_dir() / "check-E.json").write_text(json.dumps(cE))
    # check 3: bond dependence kept
    bg = tuple(n for n in BOND if ok_gate.get(n))
    jt = BondJoint(bg)
    real = jt.real_corr()
    dd = jt.dicts()
    L += ["", f"## Check 3: bond doses, real pooled correlation against the mean of 200 joint "
          f"draws (doses: {', '.join(jt.doses)}; W70 uses W66's dose)", "",
          "| Pair | common cells | real | J2 mean | J mean | J2 within 0.10 | J within 0.10 |",
          "|---|---:|---:|---:|---:|---|---|"]  # fmt: skip
    sims: dict[str, dict[str, list[np.ndarray]]] = {"J2": {}, "J": {}}
    for v in ("J2", "J"):
        for bi in range(8):
            b = jt.batch(bi, v)
            for k in jt.doses:
                sims[v].setdefault(k, []).append(b[k])
    ok3 = True
    for i, a in enumerate(jt.doses):
        for j, b_ in enumerate(jt.doses):
            if j <= i:
                continue
            _, n = dict_corr(dd[a], dd[b_])
            if n < 200:
                L.append(f"| {a}-{b_} | {n:,} | - | - | - | n/a | n/a |")
                continue
            means = {}
            for v in ("J2", "J"):
                xa, xb = np.concatenate(sims[v][a], axis=2), np.concatenate(sims[v][b_], axis=2)
                means[v] = float(np.mean([dict_corr(jt.to_dict(a, xa[:, :, s]),
                                                    jt.to_dict(b_, xb[:, :, s]))[0]
                                          for s in range(xa.shape[2])]))  # fmt: skip
            o2 = abs(means["J2"] - real[i, j]) <= 0.10
            ok3 &= o2
            L.append(f"| {a}-{b_} | {n:,} | {real[i, j]:+.3f} | {means['J2']:+.3f} | "
                     f"{means['J']:+.3f} | {'yes' if o2 else 'NO'} | "
                     f"{'yes' if abs(means['J'] - real[i, j]) <= 0.10 else 'NO'} |")  # fmt: skip
    L += ["", f"Check 3 (J2, main) passes: **{'yes' if ok3 else 'NO'}**.",
          "", f"Gates entering: {', '.join(n for n, o in ok_gate.items() if o)}; dropped: "
          f"{', '.join(n for n, o in ok_gate.items() if not o) or 'none'}."]  # fmt: skip
    return "\n".join(L) + "\n"


def equity_pairs() -> list[tuple[str, str, Dose, Dose]]:  # pragma: no cover - needs the cache
    """W41n with W38 and W39 (JST years, dose at t1 - 1 for all three); W50 with W57 (July-June
    years, patentgate1's year index for both)."""
    import panelsnull2 as ps2
    import patentgate1 as pg
    import wide33

    w41n = ps2.load_gate("W41n").dose
    w38 = ps2.load_gate("W38").dose
    w39 = ps2.load_gate("W39").dose
    w50 = ps2.load_gate("W50").dose
    w57 = pg.demean(wide33.own_past_dev(wide33.load_ca()))
    return [("W41n", "W38", w41n, w38), ("W41n", "W39", w41n, w39), ("W50", "W57", w50, w57)]


# ------------------------------------------------------------------ runs


def timing(name: str) -> None:  # pragma: no cover - needs the cache
    d = load(name).design
    dz = pp.outer_batches(d, "PS", 5)[0]
    sy = pp.sd_y(d)
    sw = pp.resid_sd(d.p, pp.row0(d, dz))
    betas = np.vstack([pp.beta_for(r, sy, sw) for r in R2])
    t0 = time.time()
    pp.batch_stats(d, dz, betas, np.random.default_rng(1), np.random.default_rng(2), pp.N_IN,
                   need_all=True)  # fmt: skip
    print(f"{name}: {(time.time() - t0) / 5:.2f} s per draw (all nested)", flush=True)


def run_equity(name: str, n: int = 1000) -> None:  # pragma: no cover - needs the cache
    d = load(name).design
    gi = (EQUITY + BOND).index(name)
    sy = pp.sd_y(d)
    out = cache_dir()
    t0 = time.time()
    for bi, dz in enumerate(pp.outer_batches(d, "PS", n)):
        f = out / f"{name}-PS-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, gi, bi, 1]),
                           np.random.default_rng([SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        np.savez(f, betas=betas, sd_w=sw, **z)
        print(f"{name} PS batch {bi} {time.time() - t0:.0f}s", flush=True)


def run_bond(name: str, variant: str, b0: int, b1: int) -> None:  # pragma: no cover
    ok = json.loads((cache_dir() / "check-ok.json").read_text())
    jt = BondJoint(tuple(n for n in BOND if ok.get(n)))
    d = jt.gates[name].design
    gi = (EQUITY + BOND).index(name)
    sy = pp.sd_y(d)
    out = cache_dir()
    t0 = time.time()
    for bi in range(b0, b1):
        f = out / f"{name}-{variant}-{bi:03d}.npz"
        if f.exists():
            continue
        dz = jt.batch(bi, variant)[DOSE_OF[name]]
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, gi, bi, 1]),
                           np.random.default_rng([SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        np.savez(f, betas=betas, sd_w=sw, **z)
        print(f"{name} {variant} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_draws(tag: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    p8_guard(f"{tag}.npz")  # refuse P8-gate draws before touching the cache
    fs = sorted(cache_dir().glob(f"{tag}-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    if not zs:
        return {}
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        (RESULTS / "tally-3-check.md").write_text(check())
        print((RESULTS / "tally-3-check.md").read_text())
    elif cmd == "time":
        timing(argv[1])
    elif cmd == "run":
        run_equity(argv[1], int(argv[2]) if len(argv) > 2 else 1000)
    elif cmd == "bond":
        run_bond(argv[1], argv[2], int(argv[3]), int(argv[4]))
    elif cmd == "report":
        import tally3_report as rep

        md, js = rep.report()
        (RESULTS / "tally-3.md").write_text(md)
        (RESULTS / "tally-3.json").write_text(json.dumps(js, indent=1))
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
