"""Lane tally-8: catch-up tally. Every panel fail landed since tally-5 and not yet in a tally
family (R106, R111, R114, R117, W121) put into the equity family by tally-7's rules, unchanged,
and the equity readings re-read. Card research/cards/tally-8.md (pushed before any number). Post
hoc, descriptive; nothing re-scored, no verdict or count change.

Every existing gate keeps its cached draws (tally-1 / tally-2 / panel-power-1, tally-6's corrected
tally-3 draws, tally-5's additions, tally-joint-1's J3, tally-7's W115 and R106b); only the five
new gates get draws (PS cell, rule (d), SEED 3628).

    uv run python -I research/lib/tally8.py check          # adapters + check E -> results
    uv run python -I research/lib/tally8.py run R111       # 1,000 PS draws -> cache tally-8/
    uv run python -I research/lib/tally8.py a R111         # per-draw V (tally-4's map)
    uv run python -I research/lib/tally8.py report         # -> results/tally-8.md / .json

Cached files are untrusted downloads: run with `python -I`. Pure pieces tested offline in
tests/test_tally8.py.
"""

from __future__ import annotations

import json
import math
import os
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

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3628
NEW = ("R106", "R111", "R114", "R117", "W121")
GI = {"R106": 22, "R111": 23, "R114": 24, "R117": 25, "W121": 26}
PER_YEAR = {"R106": 1, "R111": 12, "R114": 12, "R117": 12, "W121": 12}
# record (t in the gate's own printed orientation, rows) and predicted sign (that orientation)
RECORD = {"R106": (-1.09, 1095), "R111": (1.47, 5791), "R114": (-2.10, None),
          "R117": (-2.02, 2873), "W121": (0.52, 9225)}  # fmt: skip
PRED = {"R106": 1, "R111": 1, "R114": -1, "R117": -1, "W121": 1}
# y flip so that the fitter's negative side is the predicted side. R106's dose is fed negated
# (moneygrowth1.lag_neg), so the fitter's own frame already has the predicted side negative.
FLIP = {"R106": 1, "R111": -1, "R114": 1, "R117": 1, "W121": -1}
# printed orientation = TO_REC x the gate's own fitter t (R106 prints -t)
TO_REC = {"R106": -1.0, "R111": 1.0, "R114": 1.0, "R117": 1.0, "W121": 1.0}
DEMEANED = dict.fromkeys(NEW, False)
ONE_YEAR = ("R106", "R114", "R117", "W121")  # join tally-joint-1's J3 (12-month outcomes)
MONTHLY = ("R111", "R114", "R117", "W121")  # E-S2: one bounded group (country-return outcomes)
RESCALED = ("R114", "R117")  # z within country on each calendar's rows (stated deviation)
# gates whose own calendars use rows outside the k = 0 rows (dose gaps): check 3 on the k = 0
# rows, own calendars printed with the rank-side condition (found at the check, before any rate)
OWN_CAL = ("R111", "R114", "R117")
TOL = {"W121": 1e-6}  # its own demeaning stops at tolerance 1e-11
RHO_LINE = 0.20
MIN_CELLS = 30
LOO_RULE = 0.25
BIG = 0.10
RANK_LINE = 2

# family assignment by tally-7's rules (card table)
FAMILY: dict[str, tuple[str, str, bool]] = {
    # gate: (family, reason, pending)
    "R106": ("equity", "JST 15-country panel, one-year excess return; fail", False),
    "R111": ("equity", "19-country panel, next-month excess return; fail", False),
    "R114": ("equity", "16-country panel, 12-month return; fail (W114 dead)", False),
    "R117": ("equity", "16-country panel, 12-month return; fail (W117 dead)", False),
    "W121": ("equity", "18-country panel, 12-month return, country and month effects; fail", False),
    **{g: ("none", "single market (US), monthly", False)
       for g in ("W99", "W100", "W101", "W102", "W103", "W104", "W106", "W107", "W108", "W111")},
    **{g: ("none", "single market (US), FOMC events", False) for g in ("W105", "W109", "W110")},
    "R99": ("none", "single market (Canada)", False),
    "W114": ("dropped", "kill-only pass, killed by R114: out of the pass sensitivity", False),
    "W117": ("dropped", "kill-only pass, killed by R117: out of the pass sensitivity", False),
    "W112": ("none", "single market (US)", False),
    "W113": ("none", "single market (US)", False),
    "W116": ("none", "single market (US)", False),
    "W118": ("none", "17-market panel, but a variance outcome (not a return)", False),
    "W119": ("none", "single market (US)", True),
    "W120": ("none", "single market (US), event days", False),
    "W122": ("none", "single market (Japan)", False),
    "W123": ("none", "single market (US), daily; kill-only pass, killed by R123 (#504)", False),
    "R123": ("none", "single market (US), daily; replication of W123, fails (#504)", False),
    "W124": ("none", "single market (US), event days", False),
}  # fmt: skip


def enters(gate: str) -> bool:
    """True if the gate enters a family's headline numbers (never a pending gate)."""
    fam, _, pending = FAMILY[gate]
    return fam in ("equity", "bond") and not pending


def passes_counted() -> list[str]:
    return [g for g, (f, _, pend) in FAMILY.items() if f == "equity-pass" and not pend]


# ------------------------------------------------------------------ pure pieces

Dose = Mapping[str, Mapping[int, float]]


def combine(rho: float, n_cells: int) -> str:
    """'bound' if |rho| >= 0.20 on at least 30 common cells, else 'independent' (check E)."""
    if n_cells < MIN_CELLS or not math.isfinite(rho):
        return "independent"
    return "bound" if abs(rho) >= RHO_LINE else "independent"


def groups(nodes: Sequence[str], bound_pairs: Sequence[tuple[str, str]]) -> list[list[str]]:
    """Connected components of the bound pairs (union-find), in the order of `nodes`; nodes
    named only in pairs are appended."""
    allnodes = list(nodes) + [n for p in bound_pairs for n in p if n not in nodes]
    parent = {n: n for n in allnodes}

    def find(a: str) -> str:
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b in bound_pairs:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    out: dict[str, list[str]] = {}
    for n in dict.fromkeys(allnodes):
        out.setdefault(find(n), []).append(n)
    return list(out.values())


def frechet_group(old: Sequence[np.ndarray], new: Sequence[np.ndarray]) -> np.ndarray:
    """Fail curve of a bound group: min(product of the old (mutually independent) factors, each
    new gate's fail curve); no old factor: min of the new curves."""
    curves = list(new)
    if old:
        prod = np.ones_like(old[0])
        for f in old:
            prod = prod * f
        curves = [prod, *curves]
    out: np.ndarray = np.minimum.reduce(curves)
    return out


def zdose(dose: Dose, rows: Sequence[Any]) -> dict[str, dict[int, float]]:
    """sentimenteu1.design's z-within-country dose as a dict over every dose month: each
    country's (value - mean) / sd with mean and sd over the k = 0 rows (row[0] country,
    row[3] dose)."""
    by: dict[str, list[float]] = {}
    for r in rows:
        by.setdefault(r[0], []).append(r[3])
    out = {}
    for c, vs in by.items():
        v = np.array(vs, float)
        mu, sd = v.mean(), v.std(ddof=1)
        out[c] = {int(m): float((np.float64(x) - mu) / sd) for m, x in dose[c].items()}
    return out


class FEProj:
    """Projection onto [controls, country dummies, month dummies] of one row subset, solved
    exactly (month effects by their counts, country effects by the Schur complement, then the
    controls by Frisch-Waugh). Used as a gatenull5.Sub.q stand-in: `q @ (q.T @ x)`."""

    def __init__(self, ctrl: np.ndarray, ci: np.ndarray, mi: np.ndarray) -> None:
        self.ci = np.unique(ci, return_inverse=True)[1]
        self.mi = np.unique(mi, return_inverse=True)[1]
        self.nc, self.nm = int(self.ci.max()) + 1, int(self.mi.max()) + 1
        self.n_m = np.bincount(self.mi, minlength=self.nm).astype(float)
        self.n_c = np.bincount(self.ci, minlength=self.nc).astype(float)
        cross = np.zeros((self.nm, self.nc))
        np.add.at(cross, (self.mi, self.ci), 1.0)
        self.cross = cross
        s = np.diag(self.n_c) - cross.T @ (cross / self.n_m[:, None])
        # one country effect fixed at 0 (the constant is in the month effects): the reduced
        # Schur complement is invertible when the country-month graph is connected
        self.s_inv = np.zeros_like(s)
        if self.nc > 1:
            self.s_inv[1:, 1:] = np.linalg.inv(s[1:, 1:])
        self.ct = self.fe_resid(ctrl) if ctrl.shape[1] else ctrl
        self.c_pinv = np.linalg.pinv(self.ct) if ctrl.shape[1] else None

    def fe_resid(self, x: np.ndarray) -> np.ndarray:
        x2 = x[:, None] if x.ndim == 1 else x
        dx = np.zeros((self.nm, x2.shape[1]))
        cx = np.zeros((self.nc, x2.shape[1]))
        np.add.at(dx, self.mi, x2)
        np.add.at(cx, self.ci, x2)
        a = self.s_inv @ (cx - self.cross.T @ (dx / self.n_m[:, None]))
        b = (dx - self.cross @ a) / self.n_m[:, None]
        out: np.ndarray = x2 - b[self.mi] - a[self.ci]
        return out[:, 0] if x.ndim == 1 else out

    def resid(self, x: np.ndarray) -> np.ndarray:
        xt = self.fe_resid(x)
        if self.c_pinv is None:
            return xt
        out: np.ndarray = xt - self.ct @ (self.c_pinv @ xt)
        return out

    @property
    def T(self) -> _Held:  # noqa: N802 - mirrors ndarray.T
        return _Held(self, None)

    def __matmul__(self, other: _Held) -> np.ndarray:
        x = other.x
        assert x is not None
        out: np.ndarray = x - self.resid(x)
        return out


@dataclass
class _Held:
    proj: FEProj
    x: np.ndarray | None

    def __matmul__(self, x: np.ndarray) -> _Held:
        return _Held(self.proj, np.asarray(x, float))


def fe_subs(p: g5.Panel, ks: Sequence[int]) -> None:
    """Fill p.sub[k] for every k with the two-way FE projector (country and month = the row's
    period d) in place of the QR basis of [controls, country dummies]."""
    for k in ks:
        keep = np.flatnonzero(g5.defined(p, k))
        dd = p.d[keep]
        p0 = dd - dd.min()
        q = FEProj(p.ctrl[keep], p.mk[keep], dd)
        p.sub[k] = g5.Sub(keep=keep, q=q, p0=p0, np_=int(p0.max()) + 1)  # type: ignore[arg-type]


# country codes -> ISO3 upper case (check E matching)
EC_ISO3 = {"BG": "BGR", "CY": "CYP", "CZ": "CZE", "EE": "EST", "EL": "GRC", "HR": "HRV",
           "HU": "HUN", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "PL": "POL",
           "PT": "PRT", "RO": "ROU", "RS": "SRB", "SI": "SVN", "SK": "SVK", "TR": "TUR",
           "AT": "AUT", "BE": "BEL", "DK": "DNK", "FI": "FIN", "FR": "FRA", "DE": "DEU",
           "IE": "IRL", "IT": "ITA", "NL": "NLD", "ES": "ESP", "SE": "SWE",
           "UK": "GBR"}  # fmt: skip


def iso3(c: str) -> str:
    if c in EC_ISO3:
        return EC_ISO3[c]
    return c.upper()


def by_iso3(d: Dose, shift: int = 0) -> dict[str, dict[int, float]]:
    """A dose dict re-keyed by ISO3 market, periods moved by `shift`."""
    return {iso3(c): {int(k) + shift: float(v) for k, v in s.items()} for c, s in d.items()}


# ------------------------------------------------------------------ cache


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-8"
    c.mkdir(parents=True, exist_ok=True)
    return c


# ------------------------------------------------------------------ adapters (need the cache)


@dataclass
class NewGate:
    name: str
    design: pp.Design
    fit_t: float  # the gate's own fit, its fitter's orientation
    fit_n: int
    shift_fit: Callable[[int], tuple[float, int]]  # k -> (t, rows), fitter orientation, k0 scale
    shifts: tuple[int, ...]
    extra: dict[str, Any]


def _design(name: str, p: g5.Panel, grid: np.ndarray, shifts: Sequence[int]) -> pp.Design:
    gi = GI[name]
    d = pp.Design(name, p, grid, DEMEANED[name], tuple(shifts), [SEED, gi, 1], Path("-"),
                  [SEED, gi, 4], None)  # fmt: skip
    d.real_t = t3.adapter_t(p, grid, 0)[0]
    return d


def _from_src(name: str, src: t3.Src) -> NewGate:  # pragma: no cover - needs the cache
    res: list[tuple[float, float, int]] = []
    cap = t3.capture(lambda: res.append(src.fit(src.rows, src.dose, 0)))
    dz = src.dose
    cells = [src.cell(r) for r in src.rows if src.cell(r)[1] in dz.get(src.cell(r)[0], {})]
    if len(cells) != len(cap.y):
        raise RuntimeError(f"{name}: {len(cells)} dose-defined rows, {len(cap.y)} fitted")
    p, grid = t3.panel_from_capture(cap, cells, dz, FLIP[name])
    d = _design(name, p, grid, src.shifts)

    def shift_fit(k: int) -> tuple[float, int]:
        _, t, n = src.fit(src.rows, src.dose, k)
        return t, n

    return NewGate(name, d, float(res[0][1]), int(res[0][2]), shift_fit, tuple(src.shifts),
                   {"dose": dz})  # fmt: skip


def load_r106() -> NewGate:  # pragma: no cover - needs the cache
    """moneygrowth1.main up to R106's rows (JST broad money, fed negated)."""
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx
    import moneygrowth1 as mg

    jst = jg.load_jst()
    raw = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"),
                       ["money", "narrowm"])  # fmt: skip
    mon = {v: {i: {d.year: x for d, x in s} for i, s in raw[v].items()} for v in raw}
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
    dp = jst["eq_dp"]
    z = mg.lag_neg(mg.jst_money_dose(mon["money"], jst["cpi"]))
    years = [t for t in range(1925, 2021) if not 1939 <= t <= 1946]
    countries = [i for i in sorted(y) if z.get(i)]
    rows = jg.base_rows(countries, years, y, z, dp, None, hyper)
    des = jg.Design(rows, dp, None)

    def fit(rr: Sequence[Any], d: t3.Dose, k: int) -> tuple[float, float, int]:
        f = jg.stat(des, y, d, k, rows=rr)  # type: ignore[arg-type]
        return f.b, f.t, f.n

    src = t3.Src(list(rows), z, fit, tuple(range(5, 45)),
                 lambda r: (str(r[0]), int(r[1]) - 1))  # fmt: skip
    return _from_src("R106", src)


def load_r111() -> NewGate:  # pragma: no cover - needs the cache
    """r111.main up to the panel and doses."""
    import io
    import zipfile

    import r111 as r
    from snaps import DW3_JKP_PIN
    from wide28 import Spec, build

    from grimstrade.cache import cache_root

    root = cache_root()
    epu = r.read_epu(root / r.EPU_DIR / r.EPU_FILE)
    locs = [loc for _, loc in r.COUNTRIES]
    jkp = root / DW3_JKP_PIN

    def jkp_read(name: str) -> Any:
        with zipfile.ZipFile(jkp / name) as z, z.open(z.namelist()[0]) as f:
            return r.parse_jkp(io.TextIOWrapper(f, encoding="utf-8"), [*locs, "usa"])

    mon, _ = jkp_read("all_countries_mkt_monthly_vw_cap.zip")
    _, day = jkp_read("all_countries_mkt_daily_vw_cap.zip")
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=r.ROWS[0], last=r.ROWS[1])
    panel = {c: build(mon[c], day[c], spec) for c in locs}
    doses = {loc: r.trailing_gap(r.series(epu[col], False)) for col, loc in r.COUNTRIES}
    plocs = sorted(c for c in panel if c in doses)
    rows = [(c, m) for c in plocs for m in sorted(panel[c])
            if m in doses[c] and not math.isnan(doses[c][m])]  # fmt: skip

    keep0 = {c: [m for cc, m in rows if cc == c] for c in plocs}

    def fit(rr: Sequence[Any], d: t3.Dose, k: int) -> tuple[float, float, int]:
        """The gate's own fit on the k = 0 rows (check 3)."""
        return r.pooled_fit(panel, d, shift=k, keep=keep0)  # type: ignore[arg-type]

    src = t3.Src(rows, doses, fit, tuple(r.SHIFTS), lambda x: (str(x[0]), int(x[1])))
    g = _from_src("R111", src)
    own = [r.pooled_fit(panel, doses, shift=k) for k in r.SHIFTS]  # type: ignore[arg-type]
    g.extra.update(own_calendars=[o[1] for o in own], own_rows=[o[2] for o in own])
    return g


def _sentiment(name: str) -> NewGate:  # pragma: no cover - needs the cache
    """R114 (sentimenteurep1) / R117 (ecindustryrep1): rows k = 12, design z within country."""
    import sentimenteu1 as s1

    if name == "R114":
        import sentimenteurep1 as mod

        inp: Any = mod.Inputs()

        def rows_at(shift: int) -> list[Any]:
            return mod.gate_rows(inp, shift=shift)
    else:
        import ecindustryrep1 as mod  # type: ignore[no-redef]

        inp = mod.Inputs()

        def rows_at(shift: int) -> list[Any]:
            return mod.rows_of(inp, shift=shift)

    rows = rows_at(0)
    raw = inp.dose
    zd = zdose(raw, rows)
    res: list[tuple[float, float, int]] = []
    cap = t3.capture(lambda: res.append(s1.fit(rows, mod.CTRL, 12)))
    cells = [(str(r[0]), int(r[1])) for r in rows]
    p, grid = t3.panel_from_capture(cap, cells, zd, FLIP[name])
    d = _design(name, p, grid, mod.SHIFTS)
    keys = {(r[0], r[1]): i for i, r in enumerate(rows)}

    def shift_fit(k: int) -> tuple[float, int]:
        """The gate's own design (its dummies, dk_fit) with the k = 0 scaling of dose and
        controls, on the k = 0 rows whose shifted dose exists (card: stated deviation)."""
        from gatepower import dk_fit

        idx = [i for i, r in enumerate(rows) if (r[1] - k) in zd[r[0]]]
        x = cap.x[idx].copy()
        x[:, 0] = [zd[rows[i][0]][rows[i][1] - k] for i in idx]
        return float(dk_fit(x, cap.y[idx], cap.period[idx], 12, 0)[1]), len(idx)

    own = [s1.fit(rows_at(s), mod.CTRL, 12) for s in mod.SHIFTS]
    return NewGate(name, d, float(res[0][1]), int(res[0][2]), shift_fit, tuple(mod.SHIFTS),
                   {"dose": zd, "own_calendars": [o[1] for o in own],
                    "own_rows": [o[2] for o in own], "keys": len(keys)})  # fmt: skip


def load_r114() -> NewGate:  # pragma: no cover - needs the cache
    return _sentiment("R114")


def load_r117() -> NewGate:  # pragma: no cover - needs the cache
    return _sentiment("R117")


def load_w121() -> NewGate:  # pragma: no cover - needs the cache
    """partisanxc1's rows; raw y, dose, controls; two-way FE by an exact projector."""
    import partisanxc1 as px

    src_rows, dose = w121_rows()
    rows = src_rows
    f0 = px.fit(rows)
    y, dv, c, m = px.design(rows, px.CTRL)
    cs = sorted({r[0] for r in rows})
    dums = np.column_stack([(np.array([r[0] for r in rows]) == cc).astype(float) for cc in cs])
    cap = t3.Captured(np.column_stack([dv, c, dums]), y.astype(float), m, px.LAGS)
    cells = [(str(r[0]), int(r[1])) for r in rows]
    p, grid = t3.panel_from_capture(cap, cells, dose, FLIP["W121"])
    fe_subs(p, (0, *px.SHIFTS))
    d = _design("W121", p, grid, px.SHIFTS)
    keys = {(r[0], r[1]) for r in rows}
    L, usd, ctrls = W121_INPUTS["L"], W121_INPUTS["usd"], W121_INPUTS["ctrls"]

    def shift_fit(k: int) -> tuple[float, int]:
        rs = [r for r in px.make_rows(L, usd, ctrls, shift=k) if (r[0], r[1]) in keys]
        f = px.fit(rs)
        return f.t, f.n

    return NewGate("W121", d, float(f0.t), int(f0.n), shift_fit, tuple(px.SHIFTS),
                   {"dose": dose})  # fmt: skip


W121_INPUTS: dict[str, Any] = {}


def w121_rows() -> tuple[list[Any], dict[str, dict[int, float]]]:  # pragma: no cover
    """partisanxc1.run up to the rows (left share L, USD returns, controls), copied."""
    import partisanxc1 as px

    cabs = px.load_cabs()
    rets = px.load_rets()
    usd, usdx = rets["usd"], rets["usdx"]
    ctrls = {
        cc: {m: c for m in usd[cc] if (c := px.controls_at(m, usd[cc], usdx[cc])) is not None}
        for cc in px.COUNTRIES
    }
    L = {cc: px.monthly(cabs, cc, px.left_share) for cc in px.COUNTRIES}
    W121_INPUTS.update(L=L, usd=usd, ctrls=ctrls)
    rows = px.make_rows(L, usd, ctrls)
    return rows, {c: {int(m): float(v) for m, v in s.items()} for c, s in L.items() if s}


LOADERS: dict[str, Callable[[], NewGate]] = {
    "R106": load_r106, "R111": load_r111, "R114": load_r114, "R117": load_r117,
    "W121": load_w121,
}  # fmt: skip


def load_new(name: str) -> NewGate:  # pragma: no cover - needs the cache
    return LOADERS[name]()


# ------------------------------------------------------------------ check (before any rate)


def check_gate(name: str) -> tuple[bool, dict[str, Any], list[str]]:  # pragma: no cover
    """Checks 1-3 and the side check for one gate (card)."""
    g = load_new(name)
    d = g.design
    tol = TOL.get(name, t3.FIT_TOL)
    s = FLIP[name]
    t_ad = s * d.real_t  # the gate's fitter orientation
    rec_t, rec_n = RECORD[name]
    dmax, rows_ok, nsh = 0.0, True, 0
    k0 = []
    for k in g.shifts:
        tk, nk = g.shift_fit(k)
        ta, na = t3.adapter_t(d.p, d.grid, k)
        k0.append(tk)
        if math.isnan(tk) and math.isnan(ta):
            continue
        nsh += 1
        dmax = max(dmax, abs(s * ta - tk))
        rows_ok &= nk == na
    n0 = len(g5.sub(d.p, 0).keep)
    side_exp = -(PRED[name] * rec_t)
    side_ok = abs(d.real_t - side_exp) <= t3.REC_TOL + 1e-9
    rec_ok = abs(TO_REC[name] * t_ad - rec_t) <= t3.REC_TOL + 1e-9
    n_ok = (rec_n is None or n0 == rec_n) and n0 == g.fit_n
    ok = (abs(t_ad - g.fit_t) < tol and rec_ok and n_ok and dmax < tol and rows_ok
          and side_ok)  # fmt: skip
    info: dict[str, Any] = {"rows": n0, "lags": d.p.lags, "controls": int(d.p.ctrl.shape[1]),
                            "fit_t": g.fit_t, "adapter_t": t_ad, "adapter_t_fitter": d.real_t,
                            "shift_gap": dmax, "rows_ok": bool(rows_ok), "side_ok": bool(side_ok),
                            "markets": list(d.p.markets), "n_shifts": nsh}  # fmt: skip
    L = []
    if name in OWN_CAL:
        own = np.asarray(g.extra["own_calendars"])
        k0a = np.asarray(k0)
        sgn = PRED[name]

        def rank(ts: np.ndarray) -> int:
            return int(1 + np.sum(ts * sgn > g.fit_t * sgn))

        r_own, r_k0 = rank(own), rank(k0a)
        gap = float(np.nanmax(np.abs(own - k0a)))
        same_side = (r_own <= RANK_LINE) == (r_k0 <= RANK_LINE)
        ok &= same_side
        own_rows = g.extra["own_rows"]
        extra_rows = int(sum(max(0, a - b) for a, b in zip(own_rows,
                                                           [g.shift_fit(k)[1] for k in g.shifts],
                                                           strict=True)))  # fmt: skip
        info["rescale"] = {"max_gap": gap, "median_gap": float(np.nanmedian(np.abs(own - k0a))),
                           "rank_own": r_own, "rank_k0": r_k0, "same_side": bool(same_side),
                           "own_extra_rows_total": extra_rows}  # fmt: skip
        L.append(f"{name}: its own calendars (own rows; R114 / R117 re-scaled) against the "
                 f"adapter's (k = 0 scale, "
                 f"k = 0 rows): largest gap {gap:.3f}, median {info['rescale']['median_gap']:.3f}; "
                 f"real t's rank {r_own} of 41 (own) / {r_k0} of 41 (k = 0 scale): "
                 f"{'same side' if same_side else 'DIFFERENT SIDE'} of the rank line; its own "
                 f"calendars use {extra_rows} rows in all (over the 40) that the k = 0 rows "
                 "lack.")  # fmt: skip
    info["ok"] = bool(ok)
    row = (f"| {name} | {n0:,} ({rec_n if rec_n else '-'}) | {d.p.lags} | {d.p.ctrl.shape[1]} | "
           f"{rec_t:+.2f} | {g.fit_t:+.6f} | {t_ad:+.6f} | {abs(t_ad - g.fit_t):.1e} | "
           f"{dmax:.1e} ({'yes' if rows_ok else 'NO'}; {nsh} shifts) | "
           f"{d.real_t:+.3f}, {side_exp:+.2f} ({'yes' if side_ok else 'NO'}) | "
           f"**{'yes' if ok else 'NO'}** |")  # fmt: skip
    info["dose_iso3"] = by_iso3(g.extra["dose"])
    return bool(ok), info, [row, *L]


def check(names: Sequence[str] = NEW) -> str:  # pragma: no cover - needs the cache
    f = cache_dir() / "check-ok.json"
    prev = json.loads(f.read_text()) if f.exists() else {"ok": {}, "info": {}}
    for name in names:
        try:
            ok, info, lines = check_gate(name)
        except Exception as e:  # noqa: BLE001 - a gate that cannot load is dropped (card)
            ok, info = False, {"error": f"{type(e).__name__}: {str(e)[:200]}"}
            lines = [f"| {name} | - | - | - | {RECORD[name][0]:+.2f} | - | - | - | - | - | "
                     f"**NO** (load: {info['error']}) |"]  # fmt: skip
        doses = info.pop("dose_iso3", None)
        if doses is not None:
            (cache_dir() / f"dose-{name}.json").write_text(json.dumps(doses))
        prev["ok"][name] = ok
        prev["info"][name] = {**info, "lines": lines}
    f.write_text(json.dumps(prev, default=float))
    return check_md(prev)


def check_md(ck: Mapping[str, Any]) -> str:
    L = ["# tally-8: adapter and dependence checks (before any power number)", "",
         "| Gate | rows (record) | DK lags | controls | record t | gate's own fit t (its fitter) | "
         "adapter t (same orientation) | gap to own fit | shifted calendars: max gap (rows "
         "equal) | side check: adapter t on the fitter's side, expected | reproduces |",
         "|---|---|---:|---:|---:|---:|---:|---:|---|---|---|"]  # fmt: skip
    notes = []
    for name in NEW:
        if name not in ck["info"]:
            continue
        lines = ck["info"][name]["lines"]
        L.append(lines[0])
        notes += lines[1:]
    L += [
        "",
        "R106 prints -t of its fitter (record -1.09 = fitter +1.09).",
        *[f"- {n}" for n in notes],
    ]
    if "check_E" in ck:
        L += ["", "## Check E: real pooled dose correlation on common cells", "",
              "| New gate | with | rho | common cells | combination (abs(rho) >= 0.20 on >= 30 "
              "cells: bound) |", "|---|---|---:|---:|---|"]  # fmt: skip
        for k, v in ck["check_E"].items():
            a, b = k.split("~")
            L.append(f"| {a} | {b} | {v['rho']:+.3f} | {v['n']} | {v['how']} |")
    ent = [n for n in NEW if ck["ok"].get(n)]
    L += ["", f"Entering: {', '.join(ent) or 'none'}; dropped: "
          f"{', '.join(n for n in NEW if n in ck['ok'] and not ck['ok'][n]) or 'none'}."
          ]  # fmt: skip
    return "\n".join(L) + "\n"


def old_doses() -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover - needs the cache
    """Existing gates' real doses keyed by ISO3 and a common period: annual JST gates on the
    JST cell (outcome year - 1); R53 / W64 / R64 moved to that cell; W41 monthly."""
    import tally5 as t5
    import tally7 as t7

    out: dict[str, dict[str, dict[int, float]]] = {}
    for n in ("W38", "W39", "W41n"):
        out[n] = by_iso3(t7.jst_dose(n))
    out["R106b"] = by_iso3(t7.load_r106b().extra["dose"])
    import hhcredit1_r53 as r53

    # R53: dose of s meets the outcome of s + LAG -> JST cell s + LAG - 1
    out["R53"] = by_iso3(t5.src_r53().dose, r53.LAG - 1)
    # W64 / R64: keyed by outcome year -> JST cell year - 1
    out["W64"] = by_iso3(t5.src_w64().dose, -1)
    out["R64"] = by_iso3(t5.src_r64().dose, -1)
    out["W41"] = by_iso3(t3.source("W41").dose)
    return out


ANNUAL_OLD = ("W38", "W39", "W41n", "R53", "W64", "R64", "R106b")


def check_e() -> str:  # pragma: no cover - needs the cache
    f = cache_dir() / "check-ok.json"
    ck = json.loads(f.read_text())
    new = {n: json.loads((cache_dir() / f"dose-{n}.json").read_text()) for n in NEW
           if ck["ok"].get(n)}  # fmt: skip
    new = {n: {c: {int(k): v for k, v in s.items()} for c, s in d.items()} for n, d in new.items()}
    old = old_doses()
    ce: dict[str, Any] = {}

    def add(a: str, b: str, da: Dose, db: Dose) -> None:
        rho, n = t3.dict_corr(da, db)
        ce[f"{a}~{b}"] = {"rho": rho, "n": n, "how": combine(rho, n)}

    if "R106" in new:
        for o in ANNUAL_OLD:
            add("R106", o, new["R106"], old[o])
    mon = [n for n in MONTHLY if n in new]
    for i, a in enumerate(mon):
        for b in mon[i + 1 :]:
            add(a, b, new[a], new[b])
        add(a, "W41", new[a], old["W41"])
    ck["check_E"] = ce
    ck["codes"] = {n: sorted(d) for n, d in {**new, **old}.items()}
    f.write_text(json.dumps(ck, default=float))
    return check_md(ck)


# ------------------------------------------------------------------ draws


def threads() -> int:
    return int(os.environ.get("TALLY8_BATCH_PROCS", "1"))


def run(name: str, part: int = 0, parts: int = 1) -> None:  # pragma: no cover - needs the cache
    """1,000 PS draws, rule (d) summaries, batches of 25 -> tally-8/<name>-NNN.npz; batches
    split over `parts` processes (each batch has its own seeds, so the split changes nothing)."""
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
        if bi % parts != part:
            continue
        f = cache_dir() / f"{name}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in t2.R2])
        z = pp.batch_stats(d, dz, betas, np.random.default_rng([SEED, gi, bi, 1]),
                           np.random.default_rng([SEED, gi, bi, 2]), pp.N_IN)  # fmt: skip
        tmp = f.with_suffix(".tmp.npz")
        np.savez(tmp, betas=betas, sd_w=sw, **z)
        tmp.rename(f)
        print(f"{name} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_draws(name: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    fs = sorted(cache_dir().glob(f"{name}-[0-9][0-9][0-9].npz"))
    if len(fs) != 40:
        raise RuntimeError(f"{name}: {len(fs)} of 40 batches")
    zs = [np.load(f) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def run_a(name: str) -> None:  # pragma: no cover - needs the cache
    """Per-draw V with the gate's own lags (tally-4's map; check A0 against the cached t at r 0
    and r 1%), as tally-7's run_a -> tally-8/A-<name>.npz."""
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
        md = check(argv[1:] or NEW)
        (RESULTS / "tally-8-check.md").write_text(md)
        print(md)
    elif cmd == "checkE":
        md = check_e()
        (RESULTS / "tally-8-check.md").write_text(md)
        print(md)
    elif cmd == "run":
        run(argv[1], int(argv[2]) if len(argv) > 2 else 0, int(argv[3]) if len(argv) > 3 else 1)
    elif cmd == "a":
        run_a(argv[1])
    elif cmd == "report":
        import tally8_report as r8

        md, js = r8.report()
        (RESULTS / "tally-8.md").write_text(md)
        (RESULTS / "tally-8.json").write_text(json.dumps(js, indent=1, default=float))
        print(md)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
