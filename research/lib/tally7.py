"""Lane tally-7: the gates landed since tally-6 (W112-W118, R106b; W119 pending) put into the tally
families by the families' own rules, and the equity family's tallies re-read with the two gates
that enter (W115, R106b). Card research/cards/tally-7.md (pushed before any number). Post hoc,
descriptive; nothing re-scored, no verdict or count change.

Every existing gate keeps its cached draws (tally-1 / tally-2 / panel-power-1 cells, tally-6's
corrected tally-3 draws, tally-5's additions, tally-joint-1's J3); only the two new gates get
draws (PS cell, rule (d) for W115, rule (d') for R106b, SEED 3627).

    uv run python -I research/lib/tally7.py check          # adapters + check E -> results
    uv run python -I research/lib/tally7.py run W115       # 1,000 PS draws -> cache tally-7/
    uv run python -I research/lib/tally7.py a W115         # per-draw V (tally-4's map)
    uv run python -I research/lib/tally7.py report         # -> results/tally-7.md / .json

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tally7.py.
"""

from __future__ import annotations

import json
import math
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

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3627
NEW = ("W115", "R106b")
GI = {"W115": 20, "R106b": 21}
PER_YEAR = {"W115": 4, "R106b": 1}
# record (t in the gate's own orientation, rows) and predicted sign (gate orientation)
RECORD = {"W115": (-1.31, 243), "R106b": (-2.68, 416)}
PRED = {"W115": -1, "R106b": 1}
# the fitter's negative side is the predicted side for both as built (W115 predicted b < 0;
# R106b's dose is negated by moneyasknown1.feed), so neither gets a y flip (card)
FLIP = {"W115": 1, "R106b": 1}
DEMEANED = {"W115": False, "R106b": False}
RULE = {"W115": "d", "R106b": "d'"}  # R106b's shifts were shown, not gating: no shift condition
W115_MARKETS = {0: "USA", 1: "JPN"}
RHO_LINE = 0.20
MIN_CELLS = 30
LOO_RULE = 0.25
BIG = 0.10

# family assignment by the families' rules (card table); "pass" = sensitivity only
FAMILY: dict[str, tuple[str, str, bool]] = {
    # gate: (family, reason, pending)
    "W112": ("none", "single market (US)", False),
    "W113": ("none", "single market (US)", False),
    "W114": ("equity-pass", "11-market panel, 12-month return; kill-only pass", False),
    "W115": ("equity", "US + Japan panel, next-quarter excess return; fail", False),
    "W116": ("none", "single market (US)", False),
    "W117": ("equity-pass", "W114's design, other dose; kill-only pass", False),
    # W118 merged during the lane (#475, 21:56 UTC); outside by the rules either way
    "W118": ("none", "17-market panel, but a variance outcome (not a return)", False),
    "W119": ("none", "single market (US)", True),
    "R106b": ("equity", "15-market JST-outcome panel, one-year excess return; clean kill", False),
}


def enters(gate: str) -> bool:
    """True if the gate enters a family's headline numbers (never a pending gate)."""
    fam, _, pending = FAMILY[gate]
    return fam in ("equity", "bond") and not pending


def passes_counted() -> list[str]:
    return [g for g, (f, _, pend) in FAMILY.items() if f == "equity-pass" and not pend]


# ------------------------------------------------------------------ pure pieces

Cell = tuple[str, int]


def combine(rho: float, n_cells: int) -> str:
    """'bound' if |rho| >= 0.20 on at least 30 common cells (Frechet, min of fail
    probabilities), else 'independent' (card, check E)."""
    if n_cells < MIN_CELLS or not math.isfinite(rho):
        return "independent"
    return "bound" if abs(rho) >= RHO_LINE else "independent"


def count_dist(block: Sequence[np.ndarray], indep: Sequence[np.ndarray], kmax: int) -> np.ndarray:
    """P(number of passes = 0..kmax) per grid point. block: per-draw pass weights (G, N) of gates
    sharing draws (Poisson-binomial per draw, then the mean over draws); indep: marginal pass
    probabilities (G,) of independent gates (convolved)."""
    if block:
        n_g, n_d = block[0].shape
        dist = np.zeros((kmax + 1, n_g, n_d))
        dist[0] = 1.0
        for p in block:
            new = dist * (1 - p)[None]
            new[1:] += dist[:-1] * p[None]
            dist = new
        out = dist.mean(axis=2)
    else:
        n_g = len(indep[0])
        out = np.zeros((kmax + 1, n_g))
        out[0] = 1.0
    for p in indep:
        new = out * (1 - p)[None]
        new[1:] += out[:-1] * p[None]
        out = new
    return out


def at_most(block: Sequence[np.ndarray], indep: Sequence[np.ndarray], k: int) -> np.ndarray:
    out: np.ndarray = count_dist(block, indep, k).sum(axis=0)
    return out


def scaled_dose(
    dose: Mapping[int, Mapping[int, float]],
    country: np.ndarray,
    x: np.ndarray,
    names: Mapping[int, str] = W115_MARKETS,
) -> dict[str, dict[int, float]]:
    """W115's dose dict, each country's raw dose divided by its SD over the k = 0 gate rows
    (lendstd1.scale's divisor), keyed by market name."""
    out = {}
    for c, s in dose.items():
        m = country == c
        sd = float(np.nanstd(x[m], ddof=1))
        out[names[int(c)]] = {int(q): float(v) / sd for q, v in s.items()}
    return out


def w115_capture(
    rw: Any, sdose: Mapping[str, Mapping[int, float]], names: Mapping[int, str] = W115_MARKETS
) -> tuple[t3.Captured, list[Cell]]:
    """W115's k = 0 design as tally-3's Captured: x = [scaled dose, per-country c12 and rv
    columns, country intercepts], DK period = data quarter, 2 lags; and the (market, quarter)
    cell of each row."""
    cs = np.unique(rw.country)
    xd = np.array([sdose[names[int(c)]][int(q)] for c, q in zip(rw.country, rw.slot, strict=True)])
    ctrl, dums = [], []
    for c in cs:
        dm = (rw.country == c).astype(float)
        ctrl += [dm * rw.c12, dm * rw.rv]
        dums.append(dm)
    x = np.column_stack([xd, *ctrl, *dums])
    cells = [(names[int(c)], int(q)) for c, q in zip(rw.country, rw.slot, strict=True)]
    return t3.Captured(x, np.asarray(rw.y, float), np.asarray(rw.slot), 2), cells


# ------------------------------------------------------------------ cache


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-7"
    c.mkdir(parents=True, exist_ok=True)
    return c


# ------------------------------------------------------------------ adapters (need the cache)


@dataclass
class NewGate:
    name: str
    design: pp.Design
    fit_t: float  # the gate's own fit, gate orientation
    fit_n: int
    shift_fit: Any  # k -> (t gate orientation, rows) of the gate's own code at shift k
    shifts_check: tuple[int, ...]
    extra: dict[str, Any]


def r106b_source() -> tuple[t3.Src, Any]:  # pragma: no cover - needs the cache
    """moneyasknown1.main up to the rows (as-first-printed dose, R106's countries and years)."""
    import jstgates1 as jg
    import moneyasknown1 as ma

    from grimstrade.cache import cache_root

    vint = ma.load_vintages(cache_root() / ma.DALLAS)
    jst = jg.load_jst()
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
    dp = jst["eq_dp"]
    g1 = {i: ma.q4_growth(v) for i, v in vint.items()}
    h0: frozenset[int] = frozenset()
    d_ak = {i: ma.zclip(ma.demean(g1[i], hyper.get(i, h0))) for i in vint}
    z = ma.feed(d_ak)
    years = [t for t in range(1925, 2021) if not 1939 <= t <= 1946]
    countries = [i for i in sorted(y) if z.get(i)]
    rows = jg.base_rows(countries, years, y, z, dp, None, hyper)
    des = jg.Design(rows, dp, None)

    def fit(rr: Sequence[Any], d: t3.Dose, k: int) -> tuple[float, float, int]:
        f = jg.stat(des, y, d, k, rows=rr)  # type: ignore[arg-type]
        return f.b, f.t, f.n

    src = t3.Src(list(rows), z, fit, tuple(ma.SHOWN_SHIFTS), lambda r: (str(r[0]), int(r[1]) - 1))
    return src, ma


def load_r106b() -> NewGate:  # pragma: no cover - needs the cache
    src, _ma = r106b_source()
    res: list[tuple[float, float, int]] = []
    cap = t3.capture(lambda: res.append(src.fit(src.rows, src.dose, 0)))
    dz = src.dose
    cells = [src.cell(r) for r in src.rows if src.cell(r)[1] in dz.get(src.cell(r)[0], {})]
    if len(cells) != len(cap.y):
        raise RuntimeError(f"R106b: {len(cells)} dose-defined rows, {len(cap.y)} fitted")
    p, grid = t3.panel_from_capture(cap, cells, dz, FLIP["R106b"])
    gi = GI["R106b"]
    # rule (d'): no shifted calendars in the draws (its shifts were shown, not gating)
    d = pp.Design("R106b", p, grid, DEMEANED["R106b"], (), [SEED, gi, 1], Path("-"),
                  [SEED, gi, 4], None)  # fmt: skip
    d.real_t = t3.adapter_t(p, grid, 0)[0]

    def shift_fit(k: int) -> tuple[float, int]:
        _, t, n = src.fit(src.rows, src.dose, k)
        return -t, n  # gate orientation (moneyasknown1 prints -t)

    return NewGate("R106b", d, -float(res[0][1]), int(res[0][2]), shift_fit,
                   tuple(src.shifts), {"dose": dz})  # fmt: skip


def load_w115() -> NewGate:  # pragma: no cover - needs the cache
    import lendstd1 as ls

    dt = ls.load()
    rw = ls.gate_rows(dt)
    x0 = ls.scale(rw, rw.x)
    b, t = ls.fit(rw, x0)
    sd = scaled_dose(dt.dose, rw.country, rw.x)
    cap, cells = w115_capture(rw, sd)
    if not np.allclose(cap.x[:, 0], x0, rtol=0, atol=1e-12):
        raise RuntimeError("W115: scaled dose dict does not give the gate's scaled dose column")
    p, grid = t3.panel_from_capture(cap, cells, sd, FLIP["W115"])
    gi = GI["W115"]
    d = pp.Design("W115", p, grid, DEMEANED["W115"], tuple(ls.SHIFTS), [SEED, gi, 1], Path("-"),
                  [SEED, gi, 4], None)  # fmt: skip
    d.real_t = t3.adapter_t(p, grid, 0)[0]
    inv = {v: k for k, v in W115_MARKETS.items()}
    sd_int = {inv[c]: s for c, s in sd.items()}

    def shift_fit(k: int) -> tuple[float, int]:
        """The gate's own fit on the k = 0-scaled shifted dose (card: stated deviation)."""
        raw = ls.shifted_dose(rw, sd_int, k)
        ok = np.isfinite(raw)
        sub = ls.subset(rw, ok)
        return ls.fit(sub, raw[ok])[1], int(ok.sum())

    own_cal = ls.calendars(rw, dt.dose)
    return NewGate("W115", d, float(t), len(rw.y), shift_fit, tuple(ls.SHIFTS),
                   {"own_calendars": own_cal, "b": b, "dose": sd, "raw_dose": dt.dose})  # fmt: skip


LOADERS = {"W115": load_w115, "R106b": load_r106b}


def load_new(name: str) -> NewGate:  # pragma: no cover - needs the cache
    return LOADERS[name]()


# ------------------------------------------------------------------ check (before any rate)


def check() -> str:  # pragma: no cover - needs the cache
    L = ["# tally-7: adapter and dependence checks (before any power number)", "",
         "| Gate | rows (record) | DK lags | controls | record t | gate's own fit t | adapter t "
         "(gate orientation) | gap to own fit | shifted calendars: max gap (rows equal) | side "
         "check: adapter t on the fitter's side, expected | reproduces |",
         "|---|---|---:|---:|---:|---:|---:|---:|---|---|---|"]  # fmt: skip
    ok_gate: dict[str, bool] = {}
    info: dict[str, Any] = {}
    gs: dict[str, NewGate] = {}
    for name in NEW:
        try:
            g = load_new(name)
        except Exception as e:  # noqa: BLE001 - a gate that cannot load is dropped (card)
            ok_gate[name] = False
            L.append(f"| {name} | - | - | - | {RECORD[name][0]:+.2f} | - | - | - | - | - | "
                     f"**NO** (load: {type(e).__name__}: {str(e)[:120]}) |")  # fmt: skip
            continue
        gs[name] = g
        d = g.design
        s = FLIP[name]
        # adapter t on the fitter's side -> gate orientation: R106b's fitter frame is the
        # negated dose (feed), so gate orientation = -adapter t; W115's frame is the gate's own
        to_gate = -1.0 if name == "R106b" else 1.0
        t_ad = to_gate * s * d.real_t
        rec_t, rec_n = RECORD[name]
        dmax, rows_ok = 0.0, True
        for k in g.shifts_check:
            tk, nk = g.shift_fit(k)
            ta, na = t3.adapter_t(d.p, d.grid, k)
            if math.isnan(tk) and math.isnan(ta):
                continue
            dmax = max(dmax, abs(to_gate * s * ta - tk))
            rows_ok &= nk == na
        n0 = len(g5.sub(d.p, 0).keep)
        side_exp = -(PRED[name] * rec_t)
        side_ok = abs(d.real_t - side_exp) <= t3.REC_TOL + 1e-9
        ok = (abs(t_ad - g.fit_t) < t3.FIT_TOL and abs(t_ad - rec_t) <= t3.REC_TOL + 1e-9
              and n0 == rec_n and n0 == g.fit_n and dmax < t3.FIT_TOL and rows_ok
              and side_ok)  # fmt: skip
        extra = ""
        if name == "W115":
            own = np.asarray(g.extra["own_calendars"])
            k0 = np.array([g.shift_fit(k)[0] for k in g.shifts_check])
            r_own = int(1 + np.sum(own <= g.fit_t))
            r_k0 = int(1 + np.sum(k0 <= g.fit_t))
            gap = float(np.nanmax(np.abs(own - k0)))
            ok &= r_own == r_k0
            info["W115_rescale"] = {
                "max_gap": gap,
                "rank_own": r_own,
                "rank_k0": r_k0,
                "median_gap": float(np.nanmedian(np.abs(own - k0))),
            }
            extra = (f" W115's own re-scaled calendars against the k = 0 scale: largest gap "
                     f"{gap:.3f}, median {np.nanmedian(np.abs(own - k0)):.3f}; real t's rank "
                     f"{r_own} of 41 (own) / {r_k0} of 41 (k = 0 scale).")  # fmt: skip
        ok_gate[name] = bool(ok)
        info[name] = {"rows": n0, "lags": d.p.lags, "controls": int(d.p.ctrl.shape[1]),
                      "fit_t": g.fit_t, "adapter_t_gate": t_ad, "adapter_t_fitter": d.real_t,
                      "shift_gap": dmax, "rows_ok": bool(rows_ok), "side_ok": bool(side_ok),
                      "markets": list(d.p.markets), "ok": bool(ok)}  # fmt: skip
        sh = f"{dmax:.1e} ({'yes' if rows_ok else 'NO'}; {len(g.shifts_check)} shifts)"
        L.append(f"| {name} | {n0:,} ({rec_n:,}) | {d.p.lags} | {d.p.ctrl.shape[1]} | "
                 f"{rec_t:+.2f} | {g.fit_t:+.6f} | {t_ad:+.6f} | {abs(t_ad - g.fit_t):.1e} | "
                 f"{sh} | "
                 f"{d.real_t:+.3f}, {side_exp:+.2f} ({'yes' if side_ok else 'NO'}) | "
                 f"**{'yes' if ok else 'NO'}** |")  # fmt: skip
        if extra:
            L.append("")
            L.append(extra.strip())
            L.append("")
    # check E
    L += ["", "## Check E: real pooled dose correlation on common cells", "",
          "| New gate | with | rho | common cells | combination (|rho| >= 0.20 on >= 30 cells: "
          "bound) |", "|---|---|---:|---:|---|"]  # fmt: skip
    ce: dict[str, Any] = {}
    if "R106b" in gs:
        a = gs["R106b"].extra["dose"]
        for other in ("W38", "W39", "W41n"):
            bd = jst_dose(other)
            rho, n = t3.dict_corr(a, bd)
            ce[f"R106b-{other}"] = {"rho": rho, "n": n, "how": combine(rho, n)}
            L.append(f"| R106b | {other} | {rho:+.3f} | {n} | {combine(rho, n)} |")
    if "W115" in gs:
        a = gs["W115"].extra["dose"]
        for other, bd in quarterly_doses().items():
            rho, n = t3.dict_corr(a, bd)
            ce[f"W115-{other}"] = {"rho": rho, "n": n, "how": combine(rho, n)}
            L.append(f"| W115 | {other} | {rho:+.3f} | {n} | {combine(rho, n)} |")
    info["check_E"] = ce
    L += [
        "",
        "Entering: "
        + (", ".join(n for n, o in ok_gate.items() if o) or "none")
        + "; dropped: "
        + (", ".join(n for n, o in ok_gate.items() if not o) or "none")
        + ".",
    ]
    (cache_dir() / "check-ok.json").write_text(json.dumps({"ok": ok_gate, "info": info},
                                                          default=float))  # fmt: skip
    return "\n".join(L) + "\n"


def jst_dose(name: str) -> dict[str, dict[int, float]]:  # pragma: no cover - needs the cache
    """A JST gate's real dose as a dict keyed by (country, dose year) cell (the year whose
    outcome follows: W38 / W39 / W41n cells (iso, t1 - 1), as R106b's)."""
    if name == "W41n":
        d = t3.load("W41n").design
    elif name == "W39":
        d = pp.load("W39")
    else:
        import tally1 as t1

        d = t1.load(name)
    return grid_dict(d)


def grid_dict(d: pp.Design) -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {}
    for j, c in enumerate(d.p.markets):
        idx = np.flatnonzero(d.p.mask[:, j])
        out[str(c)] = {int(d.p.q0 + i): float(d.grid[i, j]) for i in idx}
    return out


def quarterly_doses() -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover
    """The quarterly five's real doses keyed by (country, quarter index on lendstd1's qi)."""
    jt = t2.Joint()
    out = {}
    for n in t2.JOINT:
        d = jt.designs[n]
        out[n] = {iso3(c): {to_qi(int(d.p.q0 + i)): v for i, v in s.items()}
                  for c, s in _cols(d).items()}  # fmt: skip
    return out


def _cols(d: pp.Design) -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {}
    for j, c in enumerate(d.p.markets):
        idx = np.flatnonzero(d.p.mask[:, j])
        out[str(c)] = {int(i): float(d.grid[i, j]) for i in idx}
    return out


ISO2_3 = {"US": "USA", "JP": "JPN", "USA": "USA", "JPN": "JPN"}


def iso3(c: str) -> str:
    return ISO2_3.get(c, c)


def to_qi(q: int) -> int:
    """hhcredit1's quarter index -> lendstd1's qi (set by `quarter_offset`)."""
    return q + QUARTER_OFFSET


QUARTER_OFFSET = 0  # set at check time from the two modules' own definitions


def set_quarter_offset() -> None:  # pragma: no cover - needs the modules
    import hhcredit1 as hc
    import lendstd1 as ls

    global QUARTER_OFFSET
    QUARTER_OFFSET = ls.qi(2000, 1) - hc.qi(2000, 1)


# ------------------------------------------------------------------ draws


def run(name: str) -> None:  # pragma: no cover - needs the cache
    """1,000 PS draws, rule (d) / (d') summaries, batches of 25 -> tally-7/<name>-NNN.npz."""
    okf = json.loads((cache_dir() / "check-ok.json").read_text())["ok"]
    if not okf.get(name):
        raise SystemExit(f"{name} did not pass its checks")
    d = load_new(name).design
    gi = GI[name]
    n = 1000
    sy = pp.sd_y(d)
    bs = pp.outer_batches(d, "PS", n)
    t0 = time.time()
    for bi, dz in enumerate(bs):
        f = cache_dir() / f"{name}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in t2.R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, gi, bi, 1]),
                           np.random.default_rng([SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        np.savez(f, betas=betas, sd_w=sw, **z)
        print(f"{name} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_draws(name: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(cache_dir().glob(f"{name}-[0-9][0-9][0-9].npz"))
    zs = [np.load(f) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def run_a(name: str) -> None:  # pragma: no cover - needs the cache
    """Per-draw V with the gate's own lags (tally-4's map; check A0 against the cached t at r 0
    and r 1%), as tally-5's run_a -> tally-7/A-<name>.npz."""
    import tally5 as t5

    d = load_new(name).design
    n = 1000
    bs = pp.outer_batches(d, "PS", n)
    z = load_draws(name)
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
    np.savez(cache_dir() / f"A-{name}.npz", gap0=gap0, gap1=gap1, lags=p.lags,
             per_year=PER_YEAR[name], n_periods=s.np_, distinct=len(np.unique(s.p0)),
             rows=len(s.keep), **zz)  # fmt: skip
    print(f"{name}: A0 gaps {gap0:.1e} / {gap1:.1e}", flush=True)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        set_quarter_offset()
        md = check()
        (RESULTS / "tally-7-check.md").write_text(md)
        print(md)
    elif cmd == "run":
        run(argv[1])
    elif cmd == "a":
        run_a(argv[1])
    elif cmd == "report":
        import tally7_report as r7

        md, js = r7.report()
        (RESULTS / "tally-7.md").write_text(md)
        (RESULTS / "tally-7.json").write_text(json.dumps(js, indent=1, default=float))
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
