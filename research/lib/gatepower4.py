"""Lane gate-power-4: power rows for the open follow-ups of gate-power-3 (research/cards/
gate-power-4.md; card pushed before this script's first run). Post hoc, descriptive. Nothing
re-scored, no verdict or count change.

Two-way within-transformed gates (W121, W125-W128) remove country and period effects before the
DK fit, so the captured `dk_fit` call holds no market ids. Here the gate module's own row-level fit
(`fit(rows, ctrl, fe, ...)`, rows = (market, period, outcome, dose, controls)) is wrapped instead;
the true rows become a `gatenull5.Panel` whose projection holds the market AND the period dummies
(`TwoWayPanel`, an exact rank-checked two-way projection per shift), the shift family comes from
the gate's own calendar fits (`gatepower2.infer_shift`), and the draws are gate-power-2's
(`panelpower1`, shared-phase surrogates, planted partial R^2 r, seed [4417, crc32(gate)]),
computed shift by shift over all 1,000 draws (the same numbers as gate-power-2's batch order).

    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py capture <gid>
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py check
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py run <gid> b|d
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py run3 <gid> d   # W123 / R123
    uv run python -I research/lib/p8audit.py research/lib/gatepower4.py report

Cached inputs are untrusted downloads: run with `python -I`, under the P8 open-audit hook.
"""

from __future__ import annotations

import inspect
import json
import math
import pickle
import statistics
import sys
import time
import zlib
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatenull5 as g5  # noqa: E402
import gatepower2 as gp2  # noqa: E402
from snaps import p8_guard  # noqa: E402

RESULTS = HERE.parent / "results"
DRAW_TAG = "v1"
RANK_TOL = 1e-10
CHUNK = 250  # draws per linear-algebra chunk inside one shift

# gate -> (module whose `fit` is wrapped, entry argv, module CTRL attr owner)
TWO_WAY: dict[str, tuple[str, list[str]]] = {
    "W121": ("partisanxc1", []),
    "W125": ("investratexc1", ["run"]),
    "W126": ("policyratexc1", []),
    "W127": ("turnoverxc2", ["run"]),
    "W128": ("topsharexc2", []),
}


# ------------------------------------------------------------------ pure pieces


def basis(z: np.ndarray, tol: float = RANK_TOL) -> np.ndarray:
    """Orthonormal basis of the column space of z (zero columns dropped; a Householder
    factorisation, with a rank-revealing fallback when its diagonal shows dependent columns)."""
    z = z[:, np.abs(z).sum(axis=0) > 0]
    if z.shape[1] == 0:
        return np.zeros((z.shape[0], 0))
    q, r = np.linalg.qr(z)
    d = np.abs(np.diag(r))
    if d.min() > tol * max(1.0, d.max()):
        return q
    u, s, _ = np.linalg.svd(z, full_matrices=False)
    out: np.ndarray = u[:, s > tol * s.max() * max(z.shape)]
    return out


def dummies(codes: np.ndarray, drop_first: bool) -> np.ndarray:
    """0/1 columns of the distinct values of `codes` (first, in sorted order, dropped if asked)."""
    u, inv = np.unique(codes, return_inverse=True)
    m = np.zeros((len(codes), len(u)))
    m[np.arange(len(codes)), inv] = 1.0
    return m[:, 1:] if drop_first else m


@dataclass
class TwoWayPanel(g5.Panel):
    """A `gatenull5.Panel` whose projection also holds period dummies (two-way effects)."""

    keep_subs: bool = True  # False: keep only k = 0 and the last shift built (big designs)
    dt: np.ndarray | None = None  # dose period per row when it is not the DK period (W127)
    keeps: dict[int, np.ndarray] | None = None  # rows of the gate's own calendar at each shift
    period_fe: bool = True  # False: market dummies only (W115: market-specific control slopes)
    rescale: bool = False  # True: each market's dose divided by its SD on the kept rows (W115)


_ORIG_SUB = g5.sub
_ORIG_DEFINED = g5.defined
_ORIG_ROW_VALUES = g5.row_values


def _dose_period(p: g5.Panel) -> np.ndarray:
    dt = getattr(p, "dt", None)
    return p.d if dt is None else dt


def defined_dt(p: g5.Panel, k: int) -> np.ndarray:
    """`gatenull5.defined` on the panel's dose period; at a shift whose rows the gate's own
    calendar fixed (`keeps`), exactly those rows."""
    keeps = getattr(p, "keeps", None)
    if keeps is not None and k in keeps:
        o = np.zeros(len(p.d), dtype=bool)
        o[keeps[k]] = True
        return o
    q = _dose_period(p) - k - p.q0
    ok = (q >= 0) & (q < p.mask.shape[0])
    out = np.zeros(len(p.d), dtype=bool)
    out[ok] = p.mask[q[ok], p.mk[ok]]
    return out


def row_values_dt(p: g5.Panel, dz: np.ndarray, k: int) -> np.ndarray:
    """`gatenull5.row_values` on the panel's dose period."""
    s = g5.sub(p, k)
    out: np.ndarray = dz[_dose_period(p)[s.keep] - k - p.q0, p.mk[s.keep]]
    if getattr(p, "rescale", False):
        out = rescale_by_market(out, p.mk[s.keep])
    return out


def rescale_by_market(x: np.ndarray, mk: np.ndarray) -> np.ndarray:
    """Each market's rows of every column divided by their SD (ddof 1): `lendstd1.scale`."""
    out = np.array(x, float)
    for m in np.unique(mk):
        r = mk == m
        out[r] = out[r] / np.std(out[r], axis=0, ddof=1)
    return out


def planted_rows_dt(p: g5.Panel, dz: np.ndarray, k: int) -> np.ndarray:
    """`panelpower1.planted_rows` on the panel's dose period. With `rescale` the planted dose is
    the dose as the gate enters it at k = 0 (each market divided by its SD on the true rows),
    so the planted slope's scale matches `beta_for`'s SD of the k = 0 dose."""
    s = g5.sub(p, k)
    dp = _dose_period(p)
    out: np.ndarray = dz[dp[s.keep] - p.q0, p.mk[s.keep]]
    if getattr(p, "rescale", False):
        s0 = g5.sub(p, 0)
        v0 = dz[dp[s0.keep] - p.q0, p.mk[s0.keep]]
        mk0, mkk = p.mk[s0.keep], p.mk[s.keep]
        out = np.array(out, float)
        for m in np.unique(mkk):
            out[mkk == m] /= np.std(v0[mk0 == m], axis=0, ddof=1)
    return out


def sub_two_way(p: g5.Panel, k: int) -> g5.Sub:
    """`gatenull5.sub`, with period dummies in the projection for a TwoWayPanel."""
    if not isinstance(p, TwoWayPanel):
        return _ORIG_SUB(p, k)
    if k not in p.sub:
        if not p.keep_subs:
            for kk in [kk for kk in p.sub if kk != 0]:
                del p.sub[kk]
        keep = np.flatnonzero(defined_dt(p, k))
        mk = p.mk[keep]
        dd = p.d[keep]
        fe = [dummies(mk, False)] + ([dummies(dd, True)] if p.period_fe else [])
        z = np.column_stack([p.ctrl[keep], *fe])
        q = basis(z)
        p0 = dd - dd.min()
        p.sub[k] = g5.Sub(keep=keep, q=q, p0=p0, np_=int(p0.max()) + 1)
    return p.sub[k]


# module-level: gatenull5.dk_t and panelpower1 use these for every panel; each is the original
# for a panel without a separate dose period
g5.sub = sub_two_way
g5.defined = defined_dt
g5.row_values = row_values_dt


def surrogate_rows_dt(
    rng: np.random.Generator, p: g5.Panel, dz: np.ndarray, m: int, rounds: int
) -> np.ndarray:  # pragma: no cover - rule (d) runs only
    """`paneldksize1.surrogate_rows` on the panel's dose period (same IAAFT draws)."""
    import gatenull6

    n, s = len(p.d), dz.shape[2]
    dp = _dose_period(p)
    out = np.empty((n, s, m))
    for j in range(p.mask.shape[1]):
        rows = np.flatnonzero(p.mk == j)
        if not len(rows):
            continue
        idx = np.flatnonzero(p.mask[:, j])
        pos = np.searchsorted(idx, dp[rows] - p.q0)
        sur, _ = gatenull6.iaaft_batch(rng, dz[idx, j, :], m, rounds)
        out[rows] = sur[pos]
    return out


def _patch_pp() -> None:
    import paneldksize1 as pdk
    import panelpower1 as pp

    pp.planted_rows = planted_rows_dt
    pdk.surrogate_rows = surrogate_rows_dt


def rows_arrays(rows: Sequence[tuple[Any, ...]], ctrl: Sequence[str]) -> dict[str, np.ndarray]:
    """Row tuples (market, period, y, dose, controls dict) -> arrays."""
    return {
        "m": np.array([str(r[0]) for r in rows]),
        "p": np.array([int(r[1]) for r in rows], dtype=np.int64),
        "y": np.array([float(r[2]) for r in rows]),
        "d": np.array([float(r[3]) for r in rows]),
        "c": np.array([[float(r[4][k]) for k in ctrl] for r in rows]).reshape(len(rows), len(ctrl)),
        "dt": np.array([int(r[4].get("t", r[1])) for r in rows], dtype=np.int64),
    }


@dataclass
class RowCall:
    """One captured call of a gate's row-level fit."""

    m: np.ndarray
    p: np.ndarray
    y: np.ndarray
    d: np.ndarray
    c: np.ndarray
    args: tuple[Any, ...]  # (ctrl, fe, lags, trend) as bound
    t: float
    idx: int
    dt: np.ndarray | None = None  # dose period per row (the row's own "t" control, else period)


def build_two_way(gid: str, true: RowCall, calls: Sequence[RowCall], sign: int,
                  keep_subs: bool = True) -> gp2.Built:  # fmt: skip
    """gatepower2.build for a two-way gate captured at the row level."""
    markets = sorted(set(true.m.tolist()))
    mi = {c: i for i, c in enumerate(markets)}
    mk = np.array([mi[c] for c in true.m.tolist()])
    per = true.p
    dper = per if true.dt is None else true.dt
    sep = not np.array_equal(dper, per)
    cells = list(zip(mk.tolist(), per.tolist(), strict=True))
    if len(set(cells)) != len(cells):
        raise RuntimeError("more than one row per (market, period)")
    dcells = list(zip(mk.tolist(), dper.tolist(), strict=True))
    if len(set(dcells)) != len(dcells):
        raise RuntimeError("more than one row per (market, dose period)")
    known: dict[tuple[int, int], float] = {c: float(v) for c, v in zip(dcells, true.d, strict=True)}
    row_y = {c: float(v) for c, v in zip(cells, true.y, strict=True)}
    row_i = {c: i for i, c in enumerate(cells)}
    keeps: dict[int, np.ndarray] = {}
    shifts: list[int] = []
    pl_t: list[tuple[int, float]] = []
    for c in calls:
        if c is true or c.args != true.args or c.idx <= true.idx:
            continue
        if any(x not in mi for x in set(c.m.tolist())):
            continue
        cl2 = list(zip([mi[x] for x in c.m.tolist()], c.p.tolist(), strict=True))
        if not all(cc in row_y and row_y[cc] == float(v) for cc, v in zip(cl2, c.y, strict=True)):
            continue  # another outcome or sample: not a calendar of this fit
        if len(cl2) < 10:
            continue
        idx = np.array(sorted(row_i[cc] for cc in cl2))
        cdt = c.p if c.dt is None else c.dt
        cl2 = list(zip([mi[x] for x in c.m.tolist()], cdt.tolist(), strict=True))
        k = gp2.infer_shift(known, cl2, c.d)
        if k is None or k == 0 or k in shifts:
            continue
        if any(
            (w := known.get((cc[0], cc[1] - k))) is not None and w != float(v)
            for cc, v in zip(cl2, c.d, strict=True)
        ):
            continue
        for cc, v in zip(cl2, c.d, strict=True):
            known.setdefault((cc[0], cc[1] - k), float(v))
        shifts.append(k)
        keeps[k] = idx
        pl_t.append((k, c.t))
    nm = len(markets)
    q0 = min(p for _, p in known)
    q1 = max(p for _, p in known)
    grid = np.full((q1 - q0 + 1, nm), np.nan)
    for (m, p), v in known.items():
        grid[p - q0, m] = v
    mask = ~np.isnan(grid)
    flip = -1 if sign > 0 else 1
    panel = TwoWayPanel(markets=markets, mk=mk, d=per, y=flip * true.y, ctrl=true.c.copy(),
                        lags=int(true.args[2]), q0=int(q0), mask=mask,
                        keep_subs=keep_subs, dt=dper.copy() if sep else None,
                        keeps=keeps)  # fmt: skip
    x0 = g5.row_values(panel, grid[:, :, None], 0)
    if len(x0) != len(true.y) or not np.array_equal(x0[:, 0], true.d):
        raise RuntimeError("dose grid does not give the captured dose column")
    t_ad = float(g5.dk_t(panel, 0, x0)[1][0]) * flip
    if not abs(t_ad - true.t) <= gp2.FIT_TOL * max(1.0, abs(true.t)):
        raise RuntimeError(f"adapter t {t_ad:+.6f} != captured {true.t:+.6f}")
    worst = 0.0
    good: list[int] = []
    for k, tk in pl_t:
        xk = g5.row_values(panel, grid[:, :, None], k)
        tk_ad = float(g5.dk_t(panel, k, xk)[1][0]) * flip
        if abs(tk_ad - tk) <= gp2.SHIFT_TOL:
            good.append(k)
            worst = max(worst, abs(tk_ad - tk))
    found = len(shifts)
    demeaned = False
    if nm > 1:
        sums = np.nansum(grid, axis=1)
        cnt = mask.sum(axis=1)
        demeaned = bool(np.all(np.abs(sums[cnt > 1]) < 1e-9 * max(1.0, np.nanmax(np.abs(grid)))))
    note = "" if len(good) >= gp2.MIN_SHIFTS else f"only {len(good)} shifts recovered"
    if found > len(good):
        note = (note + f"; {found - len(good)} calendar fits dropped (t off by > "
                f"{gp2.SHIFT_TOL})").strip("; ")  # fmt: skip
    ne = 0.0
    for m in range(nm):
        rr = np.flatnonzero(mk == m)
        if len(rr) > 2:
            v = gp2.n_eff_series(true.d[rr][np.argsort(dper[rr])])
            ne += v if math.isfinite(v) else 0.0  # a constant dose adds nothing within market
    return gp2.Built(gid, panel, grid, demeaned, tuple(good), flip, true.t, t_ad, len(true.y),
                     len(set(per.tolist())), nm, int(true.args[2]), ne, note, worst)  # fmt: skip


def stats_b_all(d: Any, dz: np.ndarray, betas: np.ndarray, chunk: int = CHUNK) -> dict[str, Any]:
    """gatepower2.stats_b over all draws at once, shifts outer (one projection per shift)."""
    import panelpower1 as pp

    _patch_pp()
    p = d.p
    nr, s = betas.shape[0], dz.shape[2]

    def t_at(k: int) -> tuple[np.ndarray, np.ndarray]:
        tt = np.empty((nr, s))
        bb = np.empty((nr, s))
        for a in range(0, s, chunk):
            sl = slice(a, min(s, a + chunk))
            dzc = dz[:, :, sl]
            xk = g5.row_values(p, dzc, k)
            wk = pp.planted_rows(p, dzc, k)
            lk = pp.dk_lin(p, k, xk, wk)
            tt[:, sl] = lk.t(betas[:, sl])
            bb[:, sl] = lk.coef(betas[:, sl])
        return bb, tt

    b0, t0 = t_at(0)
    sh = np.empty((nr, s, len(d.shifts)))
    for i, k in enumerate(d.shifts):
        sh[:, :, i] = t_at(k)[1]
    return {"b": b0, "t": t0, "rS": pp.rank_pred(t0, sh)}


# ------------------------------------------------------------------ capture


def cache_dir(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / "gate-power-4" / sub if sub else cache_root() / "gate-power-4"
    c.mkdir(parents=True, exist_ok=True)
    return c


class Enough(Exception):
    """Raised when the gate enters its joint null (`fit_many`): the calendars are done."""


def capture(gid: str) -> None:  # pragma: no cover - needs the cache
    import gatepower2_capture as cap

    module, argv = TWO_WAY[gid]
    out = cache_dir("capture")
    sink = out.parent / "sink" / module
    sink.mkdir(parents=True, exist_ok=True)
    cap._block_network()
    cap._redirect_writes(sink)
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    m = __import__(module)
    orig = m.fit
    sig = inspect.signature(orig)
    calls: list[dict[str, Any]] = []

    def fit(*a: Any, **k: Any) -> Any:
        res = orig(*a, **k)
        ba = sig.bind(*a, **k)
        ba.apply_defaults()
        ar = dict(ba.arguments)
        rows = ar.pop("rows")
        ctrl = tuple(ar.get("ctrl", m.CTRL))
        args = (
            ctrl,
            ar.get("fe", "both"),
            int(ar.get("lags", m.LAGS)),
            bool(ar.get("trend", False)),
        )
        if len(rows) >= 10:
            calls.append({"rows": rows_arrays(rows, ctrl), "args": args, "t": float(res.t)})
        return res

    def stop(*_a: Any, **_k: Any) -> Any:
        raise Enough

    m.fit = fit
    m.fit_many = stop
    t0 = time.time()
    err = ""
    sys.argv = [module, *argv]
    try:
        if module == "partisanxc1":
            m.main([])
        elif module in ("investratexc1", "turnoverxc2"):
            m.main([module, *argv])
        else:
            m.main()
    except Enough:
        err = ""
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a gate's failure is data here
        err = f"{type(e).__name__}: {str(e)[:300]}"
    with (out / f"{gid}.pkl").open("wb") as f:
        pickle.dump({"gid": gid, "module": module, "calls": calls, "err": err,
                     "secs": time.time() - t0}, f)  # fmt: skip
    print(f"{gid}: {len(calls)} fit calls, {time.time() - t0:.0f}s, {err or 'ok'}",
          file=sys.__stdout__)  # fmt: skip


# ------------------------------------------------------------------ W115 (lendstd1)


def capture_w115() -> None:  # pragma: no cover - needs the cache
    """lendstd1.real's gate lines (rows, scaled dose, fit, calendars) through the module's own
    functions; the bootstrap and shown cells are not run."""
    import gatepower2_capture as cap

    cap._block_network()
    import lendstd1 as ls

    dt = ls.load()
    rw = ls.gate_rows(dt)
    x = ls.scale(rw, rw.x)
    b, t = ls.fit(rw, x)
    ts = ls.calendars(rw, dt.dose)
    d = {"country": rw.country, "slot": rw.slot, "raw": rw.x, "x": x, "y": rw.y,
         "c12": rw.c12, "rv": rw.rv, "t": t, "ts": ts, "shifts": list(ls.SHIFTS),
         "lags": ls.LAGS, "dose": {int(c): {int(q): float(v) for q, v in dd.items()}
                                   for c, dd in dt.dose.items()}}  # fmt: skip
    with (cache_dir("capture") / "W115.pkl").open("wb") as f:
        pickle.dump(d, f)
    print(f"W115: t {t:+.4f}, {len(ts)} calendars", file=sys.__stdout__)


def build_w115(d: Mapping[str, Any], sign: int) -> gp2.Built:
    """W115's design: market intercepts and market-specific c12 / rv slopes, no period effects,
    the dose rescaled per market on each shift's rows, as lendstd1.fit / calendars."""
    mk = np.asarray(d["country"], int)
    per = np.asarray(d["slot"], np.int64)
    ms = sorted(set(mk.tolist()))
    ctrl = np.column_stack([(mk == m) * np.asarray(d[c], float) for m in ms for c in ("c12", "rv")])
    dose = d["dose"]
    q0 = min(min(v) for v in dose.values())
    q1 = max(max(v) for v in dose.values())
    grid = np.full((q1 - q0 + 1, len(ms)), np.nan)
    for m in ms:
        for q, v in dose[m].items():
            grid[q - q0, m] = v
    flip = -1 if sign > 0 else 1
    panel = TwoWayPanel(markets=[str(m) for m in ms], mk=mk, d=per,
                        y=flip * np.asarray(d["y"], float), ctrl=ctrl, lags=int(d["lags"]),
                        q0=int(q0), mask=~np.isnan(grid), period_fe=False,
                        rescale=True)  # fmt: skip
    x0 = g5.row_values(panel, grid[:, :, None], 0)
    if len(x0) != len(per) or not np.allclose(x0[:, 0], d["x"], rtol=1e-12, atol=1e-12):
        raise RuntimeError("dose grid does not give the gate's scaled dose")
    t_ad = float(g5.dk_t(panel, 0, x0)[1][0]) * flip
    if not abs(t_ad - d["t"]) <= gp2.FIT_TOL * max(1.0, abs(d["t"])):
        raise RuntimeError(f"adapter t {t_ad:+.6f} != gate t {d['t']:+.6f}")
    good, worst = [], 0.0
    for k, tk in zip(d["shifts"], d["ts"], strict=True):
        xk = g5.row_values(panel, grid[:, :, None], k)
        tk_ad = float(g5.dk_t(panel, k, xk)[1][0]) * flip
        if abs(tk_ad - tk) <= gp2.SHIFT_TOL:
            good.append(int(k))
            worst = max(worst, abs(tk_ad - tk))
    note = "" if len(good) >= gp2.MIN_SHIFTS else f"only {len(good)} shifts recovered"
    ne = 0.0
    for m in ms:
        rr = np.flatnonzero(mk == m)
        v = gp2.n_eff_series(np.asarray(d["raw"])[rr][np.argsort(per[rr])])
        ne += v if math.isfinite(v) else 0.0
    return gp2.Built("W115", panel, grid, False, tuple(good), flip, float(d["t"]), t_ad,
                     len(per), len(set(per.tolist())), len(ms), int(d["lags"]), ne, note,
                     worst)  # fmt: skip


# ------------------------------------------------------------------ early own-statistic gates

# gate -> (module run, entry, (module, function) wrapped, kind); kinds: "xy" = f(x, y) -> (b, t,
# ...) with an HC1 t on [1, x]; "w9" = f(x, y, lags) -> (b, t); "cols" = f(cols, y, lags) ->
# (beta, t) on [1, *cols], dose = cols[0]
OWN: dict[str, tuple[str, str, tuple[str, str], str]] = {
    "W19": ("wide9_enso", "main", ("wide9_enso", "fit"), "w9"),
    "W31": ("wide20", "main", ("wide20_events", "ols_hc1"), "xy"),
    "W37": ("wide23", "run", ("wide23_events", "ols_nw"), "cols"),
    "weather-2": ("weather2_rev", "main", ("weather2_rev", "ols_hc1"), "xy"),
}
STAT = {
    "W115": "DK, own design (market slopes, rescaled dose)",
    "W19": "own NW",
    "W31": "own HC1",
    "W37": "own NW",
    "weather-2": "own HC1",
}
_OWN_ORIG: dict[tuple[str, str], Callable[..., Any]] = {}


def own_refit(kind: str, mod: str, fn: str) -> Callable[..., tuple[float, float]]:
    """(b, t) of column 1 from (x, y, period, lags, j) with the gate's own (unwrapped) function."""
    f = _OWN_ORIG.get((mod, fn)) or getattr(__import__(mod), fn)

    def g(x: np.ndarray, y: np.ndarray, p: np.ndarray, lags: int, j: int) -> tuple[float, float]:
        if j != 1:
            raise ValueError("own fits report column 1 (after the constant)")
        if kind == "xy":
            r = f(x[:, 1], y)
            return float(r[0]), float(r[1])
        if kind == "w9":
            r = f(x[:, 1], y, lags)
            return float(r[0]), float(r[1])
        beta, tt = f([x[:, c] for c in range(1, x.shape[1])], y, lags)
        return float(beta[1]), float(tt[1])

    return g


def capture_own(gid: str) -> None:  # pragma: no cover - needs the cache
    import gatepower2_capture as cap

    module, entry, (wm, wf), kind = OWN[gid]
    out = cache_dir("capture")
    sink = out.parent / "sink" / module
    sink.mkdir(parents=True, exist_ok=True)
    cap._block_network()
    cap._redirect_writes(sink)
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    wmod = __import__(wm)
    orig = getattr(wmod, wf)
    lags_default = getattr(wmod, "LAGS", 0)
    calls: list[dict[str, Any]] = []

    def note(x: np.ndarray, y: np.ndarray, lags: int, b: float, t: float) -> None:
        ok = ~(np.isnan(x).any(axis=1) | np.isnan(y))
        calls.append({"f": "own", "own": kind, "name": f"{wm}.{wf}", "x": x[ok], "y": y[ok],
                      "p": np.arange(int(ok.sum())), "lags": int(lags), "j": 1, "b": b,
                      "t": t})  # fmt: skip
        if len(calls) >= cap.MAX_CALLS:
            raise cap.Enough

    def wrapped(*a: Any, **k: Any) -> Any:
        res = orig(*a, **k)
        if kind == "xy":
            x = np.column_stack([np.ones(len(a[0])), np.asarray(a[0], float)])
            note(x, np.asarray(a[1], float), 0, float(res[0]), float(res[1]))
        elif kind == "w9":
            lags = a[2] if len(a) > 2 else k.get("lags", lags_default)
            x = np.column_stack([np.ones(len(a[0])), np.asarray(a[0], float)])
            note(x, np.asarray(a[1], float), lags, float(res[0]), float(res[1]))
        else:
            cols = [np.asarray(c, float) for c in a[0]]
            lags = a[2] if len(a) > 2 else k["lags"]
            x = np.column_stack([np.ones(len(a[1])), *cols])
            note(x, np.asarray(a[1], float), lags, float(res[0][1]), float(res[1][1]))
        return res

    setattr(wmod, wf, wrapped)
    m = __import__(module)
    t0 = time.time()
    err = ""
    sys.argv = [module]
    try:
        getattr(m, entry)()
    except cap.Enough:
        err = ""
    except (Exception, SystemExit) as e:  # noqa: BLE001 - a gate's failure is data here
        err = f"{type(e).__name__}: {str(e)[:300]}"
    with (out / f"{gid}.pkl").open("wb") as f:
        pickle.dump({"gid": gid, "calls": calls, "err": err, "secs": time.time() - t0}, f)
    print(f"{gid}: {len(calls)} own calls, {time.time() - t0:.0f}s, {err or 'ok'}",
          file=sys.__stdout__)  # fmt: skip


def _patch_gp3() -> Any:
    import gatepower3 as gp3

    orig = gp3.refit_fn

    def refit(kind: str) -> Callable[..., tuple]:
        for gid, (_m, _e, (wm, wf), k) in OWN.items():
            if kind == f"{gid}:{k}":
                return own_refit(k, wm, wf)
        return orig(kind)

    gp3.refit_fn = refit
    return gp3


def load_own(gid: str) -> tuple[Any, str, str | None, Any]:  # pragma: no cover - needs cache
    """gatepower3.load on this lane's own-fit capture: (Built or None, reason, kind, true)."""
    gp3 = _patch_gp3()
    rec = records()[gid]
    f = cache_dir("capture") / f"{gid}.pkl"
    if not f.exists():
        return None, "no capture file", None, None
    d = pickle.loads(f.read_bytes())
    kind = f"{gid}:{OWN[gid][3]}"
    calls = [gp2.Call(c["x"], c["y"], np.asarray(c["p"]), c["lags"], c["j"], c["t"], gid, i)
             for i, c in enumerate(d["calls"])]  # fmt: skip
    if not calls:
        return None, f"no own fit captured ({d['err'] or '-'})", None, None
    cands = gp2.find_true(calls, rec["t"])
    if not cands:
        near = sorted({round(c.t, 2) for c in calls[:40]}, key=lambda v: abs(v - rec["t"]))[:3]
        return (
            None,
            f"record t {rec['t']:+.2f} not among the captured fits (nearest {near})",
            None,
            None,
        )
    best, best_true, errs = None, None, []
    for true in cands:
        same = [c for c in calls if c.x.shape[1] == true.x.shape[1]]
        try:
            with gp3.own_stat(kind, true.x, true.j):
                b = gp2.build(gid, true, same, rec["sign"])
        except (RuntimeError, np.linalg.LinAlgError, ValueError) as e:
            errs.append(str(e))
            continue
        if best is None or len(b.shifts) > len(best.shifts):
            best, best_true = b, true
    if best is None:
        return None, f"adapter: {errs[0]}", None, None
    return best, "", kind, best_true


def run_own(gid: str) -> None:  # pragma: no cover - needs the cache
    """gatepower3.run (own statistic, rule (b) / (a)) on this lane's capture and cache."""
    gp3 = _patch_gp3()
    orig_cd = gp3.cache_dir
    gp3.load = load_own
    gp3.cache_dir = lambda sub="": cache_dir(sub) if sub.startswith("draws-") else orig_cd(sub)
    gp3.run(gid, "b")


def records() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = json.loads((RESULTS / "gate-power-4-records.json").read_text())
    return out


def load(gid: str) -> tuple[gp2.Built | None, str]:  # pragma: no cover - needs the cache
    rec = records()[gid]
    f = cache_dir("capture") / f"{gid}.pkl"
    if not f.exists():
        return None, "no capture file"
    d = pickle.loads(f.read_bytes())
    if gid == "W115":
        if abs(d["t"] - rec["t"]) > gp2.REC_TOL:
            return None, f"gate t {d['t']:+.4f} is not the record t {rec['t']:+.2f}"
        try:
            return build_w115(d, rec["sign"]), ""
        except (RuntimeError, np.linalg.LinAlgError, ValueError) as e:
            return None, f"adapter: {e}"
    if d["err"]:
        return None, f"capture stopped: {d['err']}"
    calls = [RowCall(**{k: v for k, v in c["rows"].items()}, args=tuple(c["args"]), t=c["t"],
                     idx=i) for i, c in enumerate(d["calls"])]  # fmt: skip
    mod = __import__(TWO_WAY[gid][0])
    want = (tuple(mod.CTRL), "both", int(mod.LAGS), False)
    cands = [c for c in calls if c.args == want and abs(c.t - rec["t"]) <= gp2.REC_TOL]
    if not cands:
        near = sorted({round(c.t, 2) for c in calls[:20]}, key=lambda v: abs(v - rec["t"]))[:3]
        return None, f"record t {rec['t']:+.2f} not among the captured fits (nearest {near})"
    big = len(cands[0].y) > 4000
    try:
        b = build_two_way(gid, cands[0], calls, rec["sign"], keep_subs=not big)
    except (RuntimeError, np.linalg.LinAlgError, ValueError) as e:
        return None, f"adapter: {e}"
    return b, ""


def check() -> str:  # pragma: no cover - needs the cache
    rows = ["| Gate | lane | record t | side | captured t | adapter t | N | T | M | lags | K | "
            "demeaned | N_eff | calendar t gap | status |", "|" + "---|" * 15]  # fmt: skip
    info: dict[str, Any] = {}
    for gid, rec in records().items():
        if gid in OWN:
            b, why, _k, _t = load_own(gid)
        else:
            b, why = load(gid)
        if b is None:
            rows.append(f"| {gid} | {rec['lane']} | {rec['t']} | {rec['sign']} | | | | | | | | "
                        f"| | | not re-run: {why} |")  # fmt: skip
            info[gid] = {"ok": False, "why": why, "lane": rec["lane"]}
            continue
        st = b.shift_note or "ok"
        rows.append(f"| {gid} | {rec['lane']} | {rec['t']:+.2f} | {rec['sign']:+d} | "
                    f"{b.t_capture:+.6f} | {b.t_adapter:+.6f} | {b.n} | {b.periods} | "
                    f"{b.markets} | {b.lags} | {len(b.shifts)} | "
                    f"{'yes' if b.demeaned else 'no'} | {b.n_eff:.0f} | "
                    f"{b.placebo_check:.1e} | {st} |")  # fmt: skip
        info[gid] = {"ok": True, "lane": rec["lane"], "t": b.t_capture, "sign": rec["sign"],
                     "n": b.n, "T": b.periods, "M": b.markets, "lags": b.lags,
                     "K": len(b.shifts), "shifts": list(b.shifts), "n_eff": b.n_eff,
                     "note": st, "stat": STAT.get(gid, "DK, two-way (row adapter)"),
                     "demeaned": b.demeaned,
                     "placebo_gap": b.placebo_check, "pmin": int(b.panel.d.min()),
                     "pmax": int(b.panel.d.max())}  # fmt: skip
    old = cache_dir() / "check.json"
    prev = json.loads(old.read_text()) if old.exists() else {}
    prev.update(info)
    old.write_text(json.dumps(prev, indent=1))
    return "\n".join(rows)


# ------------------------------------------------------------------ draws


def run(gid: str, rule: str, n: int = gp2.N_DRAWS) -> None:  # pragma: no cover - needs the cache
    import panelpower1 as pp

    _patch_pp()
    b, why = load(gid)
    if b is None:
        raise SystemExit(f"{gid}: {why}")
    d = gp2.design_of(b)
    gi = zlib.crc32(gid.encode())
    sy = pp.sd_y(d)
    out = cache_dir(f"draws-{rule}-{DRAW_TAG}")
    t0 = time.time()
    dzs = pp.outer_batches(d, "PS", n)
    if rule == "b":
        dz = np.concatenate(dzs, axis=2)
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in gp2.R_GRID])
        z = stats_b_all(d, dz, betas)
        a = 0
        for bi, dzb in enumerate(dzs):
            s = dzb.shape[2]
            sl = slice(a, a + s)
            np.savez(out / f"{gid}-{bi:03d}.npz", betas=betas[:, sl], sd_w=sw[sl],
                     **{k: v[:, sl] for k, v in z.items()})  # fmt: skip
            a += s
    else:
        for bi, dz in enumerate(dzs):
            f = out / f"{gid}-{bi:03d}.npz"
            if f.exists():
                continue
            w0 = pp.row0(d, dz)
            sw = pp.resid_sd(d.p, w0)
            betas = np.vstack([pp.beta_for(r, sy, sw) for r in gp2.R_GRID])
            z2 = pp.batch_stats(d, dz, betas, np.random.default_rng([gp2.SEED, gi, bi, 1]),
                                np.random.default_rng([gp2.SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
            np.savez(f, betas=betas, sd_w=sw, **z2)
            print(f"{gid} d batch {bi} {time.time() - t0:.0f}s", flush=True)
    print(f"{gid} rule {rule}: {n} draws {time.time() - t0:.0f}s", flush=True)


def run3(gid: str, rule: str) -> None:  # pragma: no cover - needs the cache
    """gatepower3.run unchanged (its captures), draws written to this lane's cache."""
    import gatepower3 as gp3

    orig = gp3.cache_dir

    def cd(sub: str = "") -> Path:
        return cache_dir(sub) if sub.startswith("draws-") else orig(sub)

    gp3.cache_dir = cd  # type: ignore[assignment]
    gp3.run(gid, rule)


def load_draws(gid: str, rule: str) -> dict[str, np.ndarray] | None:  # pragma: no cover
    fs = sorted(cache_dir(f"draws-{rule}-{DRAW_TAG}").glob(f"{gid}-[0-9][0-9][0-9].npz"))
    if len(fs) * gp2.BATCH < gp2.N_DRAWS:
        return None
    zs = [np.load(p8_guard(f)) for f in fs]
    return {
        k: np.concatenate([z[k] for z in zs], axis=1) for k in zs[0].files if k not in ("sd_w",)
    }


# ------------------------------------------------------------------ report

HELD = ("W48", "W51", "W73", "R73", "W82", "W83", "W90", "W96", "W97", "W102", "R99", "W63",
        "W66", "W78")  # gate-power-custody's held rows (out of every aggregate)  # fmt: skip
WITHDRAWN = ("R36", "W50", "W53", "W54", "W55")
IR_TARGETS = (0.15, 0.30, 0.50)
ANALYTIC_IR30 = {"W125": 0.83, "W126": 0.759, "W127": 0.536}  # the gates' cards, before any number
P0_OUT = ("weather-2",)  # held price bars (P0): no figure reported (see NOT_RUN)
RULE_D3 = ("W123", "R123")  # rule (d) for gate-power-3's rows (its rule (b) rows stand)


def kept_rows(rows: Sequence[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    """Rows of an earlier result file that enter the aggregates (custody's kept set)."""
    return [g for g in rows if g.get("main") and g["gid"] not in HELD + WITHDRAWN]


def aggregate(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """gate-power-2's aggregates: n, median main-rule power per r, classes, expected passes."""
    k = len(gp2.R_GRID)
    return {
        "n": len(rows),
        "median": [statistics.median(g["main"][i] for g in rows) for i in range(k)],
        "expected": [sum(g["main"][i] for g in rows) for i in range(k)],
        "classes": {
            c: sum(1 for g in rows if g["class"] == c)
            for c in ("realistic", "moderate", "large only")
        },  # fmt: skip
        "size_above_6": sum(1 for g in rows if g["main"][0] > 0.06),
    }


def report() -> tuple[list[dict[str, Any]], dict[str, Any]]:  # pragma: no cover - needs cache
    import gatepower3 as gp3

    info = json.loads((cache_dir() / "check.json").read_text())
    out = []
    for gid, rec in records().items():
        if gid in P0_OUT:
            continue
        g = info.get(gid)
        z = load_draws(gid, "b") if g and g["ok"] else None
        if z is None:
            continue
        k = int(g["K"])
        need = gp2.need_of(k)
        main_rule = "b" if k >= gp2.MIN_SHIFTS else "a"
        rr = gp2.gate_rates(z, k, need)
        pw = rr[main_rule]
        zd = load_draws(gid, "d")
        dd = gp2.rule_d_rates(zd, k, need) if zd is not None else None
        yrs = gp2.years_of(g)
        ir = gp2.ir_at(z, yrs)
        out.append({**g, "gid": gid, "need": need, "main_rule": main_rule, **rr, "d": dd,
                    "class": gp2.classify(pw[2], pw[4]), "r50": gp2.r_at(pw, 0.5),
                    "r80": gp2.r_at(pw, 0.8), "years": yrs, "ir": ir, "main": pw,
                    "ir_power": {str(v): gp3.ir_power(pw, ir, v) for v in IR_TARGETS},
                    "record_note": rec["note"]})  # fmt: skip
    g3 = {g["gid"]: g for g in json.loads((RESULTS / "gate-power-3.json").read_text())["gates"]}
    d3 = {}
    for gid in RULE_D3:
        zd = load_draws(gid, "d")
        if zd is None or gid not in g3:
            d3[gid] = None
            continue
        k = int(g3[gid]["K"])
        d3[gid] = gp2.rule_d_rates(zd, k, int(g3[gid]["need"]))
    return out, d3


SCALES = (
    "**Scales (CoS ruling, power-calib-1 #575: the guard scale is the pooled per-period "
    "portfolio IR).**",
    "",
    "- Power columns `size r 0` .. `4%`, `rule (d)`, `t >= 3.19` and the rule (d) table: **per "
    "row** (planted partial R^2 r of each row of the gate's own design). Not an IR. A fixed r is "
    "a far larger pooled effect on designs with many rows per year (W126's 17,445 "
    "market-months, the daily W123 / R123), so **these columns "
    "overstate power on the pooled scale**; they are comparable across gate-power-2 / -3 / -4, "
    "not with a guard.",
    "- `IR at 1%` and the post hoc IR table: **pooled** (tally-4's yardstick, the mean planted t "
    "shift over sqrt(years) = the per-year Sharpe of the whole pooled position; power-calib-1 "
    "reads it as the pooled scale). Interpolated linearly on the r grid; where the target IR "
    "lies below the r 0.5% point (IR at 1% above about 0.6: W126, W127) the reading is coarse "
    "and, the power curve being S-shaped, likely low.",
    "- The cards' analytic powers (last column of the IR table): **per market** (IR of one "
    "market's position, the formula P = Phi(IR sqrt(N_eff) / 1.08 - z)); not on the pooled "
    "scale and not comparable with the simulated columns at the same number (power-calib-1: "
    "on an R106-shaped panel the pooled IR is 2.37 x the per-market IR).",
)


def section_md(rows: Sequence[dict[str, Any]], d3: Mapping[str, Any],
               prev: Sequence[Mapping[str, Any]],
               not_run: Sequence[tuple[str, str, str]], day: str) -> str:  # fmt: skip
    """The appended section: table, rule (d) for W123 / R123, summary, aggregate line, IR."""
    n = len(rows)
    nb = sum(1 for g in rows if g["main_rule"] == "b")
    own = aggregate(rows) if rows else None
    allr = aggregate([*prev, *rows])
    cls = {c: [g["gid"] for g in rows if g["class"] == c]
           for c in ("realistic", "moderate", "large only")}  # fmt: skip
    fmt_r = ", ".join
    md = [
        "",
        f"## gate-power-4 ({day}): two-way designs W121, W125-W128; rule (d) for W123 / R123",
        "",
        "Lane `gate-power-4` (card `research/cards/gate-power-4.md`, pushed before any number;",
        "record `research/gate-power-4.md`). Appended; every part above is unchanged. Same",
        "method, columns and reading as gate-power-2; generated by `research/lib/gatepower4.py`.",
        "Two-way gates: the gate's own row-level fit is wrapped, its true rows become a panel",
        "whose projection holds market and period dummies (exact two-way), and each recovered",
        "shift uses the rows of the gate's own calendar at that shift. Every capture and draw",
        "ran under the P8 open-audit hook (no refusal).",
        "",
        f"### Table ({n} gates; {nb} with the full rule (b), {n - nb} rule (a) only)",
        "",
        gp2_size_flagged(rows),
        "",
        *SCALES,
        "",
        "Record notes: " + "; ".join(f"{g['gid']} {g['record_note']}" for g in rows) + ".",
        "",
        "### Rule (d) for W123 and R123 (gate-power-3's rule (b) rows stand)",
        "",
        "| Gate | rule (d) r 0 | 0.5% | 1% | 2% | 4% |",
        "|---|---:|---:|---:|---:|---:|",
        *[
            f"| {g} | "
            + (
                " | ".join(gp2.pct(v) for v in d3[g])
                if d3.get(g)
                else "not finished in this lane | | | |"
            )
            + " |"
            for g in RULE_D3
        ],  # fmt: skip
        "",
        RULE_D_NOT_RUN,
        "",
        "### Summary (this lane's rows)",
        "",
        f"- Realistic ({len(cls['realistic'])}): {fmt_r(cls['realistic']) or '-'}.",
        f"- Moderate ({len(cls['moderate'])}): {fmt_r(cls['moderate']) or '-'}.",
        f"- Large only ({len(cls['large only'])}): {fmt_r(cls['large only']) or '-'}.",
    ]
    if own:
        md += [
            f"- Median main-rule power at r 1%: {gp2.pct(own['median'][2])}%.",
            "- Expected passes (sum of the main-rule power), this lane's rows: "
            + ", ".join(
                f"r {100 * r:g}%: {e:.1f}" for r, e in zip(gp2.R_GRID, own["expected"], strict=True)
            )  # fmt: skip
            + ". Observed: none of these gates passed its own gate.",
        ]
    md += [
        f"- **With gate-power-4 rows** (all kept rows of gate-power-2, -3 and -4: {allr['n']} "
        f"gates; held and withdrawn rows out, as gate-power-custody): median main-rule power at "
        f"r 1% {gp2.pct(allr['median'][2])}%; classes realistic / moderate / large only "
        f"{allr['classes']['realistic']} / {allr['classes']['moderate']} / "
        f"{allr['classes']['large only']}; expected passes "
        + " / ".join(f"{e:.1f}" for e in allr["expected"])
        + " at r 0 / 0.5 / 1 / 2 / 4%; size above 6% at r 0 on "
        f"{allr['size_above_6']} rows.",
        "",
        "### Post hoc: power at a pooled annual IR (tally-4's yardstick, not on the card's "
        "classes)",
        "",
        "| Gate | power at pooled IR 0.15 | 0.30 | 0.50 | card's analytic power at per-market "
        "IR 0.30 |",
        "|---|---:|---:|---:|---:|",
        *[
            f"| {g['gid']} | "
            + " | ".join(
                gp2.pct(g["ir_power"][str(v)]) if math.isfinite(g["ir_power"][str(v)]) else "-"
                for v in IR_TARGETS
            )
            + f" | {gp2.pct(ANALYTIC_IR30[g['gid']]) if g['gid'] in ANALYTIC_IR30 else '-'} |"
            for g in rows
        ],
        "",
        "### Not run in gate-power-4, and why",
        "",
        "| Gate | lane | reason |",
        "|---|---|---|",
        *[f"| {g} | {lane} | {why} |" for g, lane, why in not_run],
        "",
    ]
    return "\n".join(md)


def gp2_size_flagged(rows: Sequence[dict[str, Any]]) -> str:
    import gatepower3 as gp3

    return gp3.size_flagged(gp2.table_md(rows), rows)


_P0 = (
    "its outcome rows are the held price bars (P0, reproduction only); a power simulation "
    "uses them as the noise of new draws, which this lane does not count as a reproduction "
    "(left out, as the card did for W3 / W16)"
)
NOT_RUN: list[tuple[str, str, str]] = [
    ("weather-2", "weather-2", "its outcome is a cached price file of the old price host, "
     "i.e. held price bars (P0, reproduction only); a power simulation uses them as the noise of "
     "new draws, which this lane does not count as a reproduction; the adapter was built "
     "(own HC1, t reproduced) and draws run before this was applied, and no figure is "
     "reported"),
    ("W19", "wide-9", _P0),
    ("W31", "wide-20", _P0),
    ("W37", "wide-23", _P0),
    ("seasonal-20y", "survey-7", _P0),
    ("W3, W16", "wide-6, wide-8", "card: held price bars (P0), wide-6 rules OLS"),
    ("ann-1", "ann-1", "a two-sample Welch test of event windows: no dose column to plant on"),
    ("critical-slowing, W12", "wide-6, wide-7", "the record gives no regression t"),
    ("W13, W14, W15, W17, weather-1", "wide-7, wide-8, wide-9, weather-1",
     "the record gives no predicted side (no side to plant an effect on; not guessed)"),
    ("held rows", "-", "W48, W51, W63, W66, W73, R73, W78, W82, W83, W90, W96, W97, W102, R99: "
     "held-rows-rebuild-1 (#561) owns them"),
    ("R36, W50, W53-W55", "-", "withdrawn (P8-origin)"),
]  # fmt: skip
RULE_D_NOT_RUN = (
    "Rule (d) is not run for W126 (cost: 17,445 rows with month effects, an estimated 40-60 "
    "minutes on the one worker; its rule (b) power is 100% from r 0.5%, so rule (d) would add "
    "little) nor for W115 (own design, gate-power-3's rule for own-statistic rows)."
)


def write_results(day: str) -> str:  # pragma: no cover - needs the cache
    rows, d3 = report()
    prev = [
        *kept_rows(json.loads((RESULTS / "gate-power.json").read_text())["gates"]),
        *kept_rows(json.loads((RESULTS / "gate-power-3.json").read_text())["gates"]),
    ]
    text = section_md(rows, d3, prev, NOT_RUN, day)
    with (RESULTS / "gate-power.md").open("a") as f:
        f.write(text)
    js = {"gates": rows, "rule_d_w123_r123": d3, "not_run": NOT_RUN,
          "aggregate_this_lane": aggregate(rows) if rows else None,
          "aggregate_with_gate_power_4": aggregate([*prev, *rows]),
          "r_grid": list(gp2.R_GRID)}  # fmt: skip
    (RESULTS / "gate-power-4.json").write_text(json.dumps(js, indent=1, default=str))
    return text


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "capture":
        if argv[1] == "W115":
            capture_w115()
        elif argv[1] in OWN:
            capture_own(argv[1])
        else:
            capture(argv[1])
    elif argv[0] == "check":
        print(check())
    elif argv[0] == "run":
        run_own(argv[1]) if argv[1] in OWN else run(argv[1], argv[2])
    elif argv[0] == "run3":
        run3(argv[1], argv[2])
    elif argv[0] == "report":
        print(write_results(argv[1]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
