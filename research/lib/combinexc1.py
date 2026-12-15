# ruff: noqa: E501
"""Lane combine-xc-1: post hoc, descriptive combination of four failed open country-panel doses
(card research/cards/combine-xc-1.md, pushed before any outcome number of this lane).

Question (Rapach, Strauss and Zhou 2010): many weak predictors that each fail alone can pass
when combined. Is a combination of the failed doses of W121 (cabinet left share), W126 (policy-
rate hiking flag), W127 (as-known share-turnover change) and W128 (top 1% income-share change)
stronger than the best single one on the same rows? Not a gate: it can neither pass nor count.

Frame: one row per JKP market and dose month m (outcome: the JKP USD value-weighted capped
market return of month m + 1, n_stocks >= 10). Each component's dose is the value known at the
end of m, as its own card defined it:
  W121  ParlGov left share of the cabinet in office at the end of m (`partisanxc1.monthly`),
        18 developed markets, dose months to 2022-12;
  W126  BIS policy rate at the end of m more than 0.25 points above m - 6 (`policyratexc1_step1.hike`);
  W127  the year-demeaned as-known turnover change of W127's gate key (m, R, t)
        (`turnoverxc2.build`), held over the dose months Dec(R-1) .. Nov(R) whose outcome month
        falls in R;
  W128  the top 1% share's deviation from its trailing mean of data year T - 3, the series W128's
        step A chose per JKP market (`topsharexc2.build`'s JKP part, filtered real data points),
        held over the dose months whose outcome month falls in T. Not restricted to W128's
        untouched keys (the card says why).
Each dose is signed by its card's predicted sign (W121 +, the others -).

Only cached files are read; no network. Agents see statistics only: no raw row is printed.
Run every command under the open-audit hook:

    uv run python -I research/lib/p8audit.py research/lib/combinexc1.py design   # doses and coverage only
    uv run python -I research/lib/p8audit.py research/lib/combinexc1.py run      # the one run -> results/
"""

from __future__ import annotations

import csv
import io
import math
import sys
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

if __name__ == "__main__":  # BLAS threads before numpy loads (cap: 2 worker processes)
    import os

    for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ.setdefault(_v, "2")

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatepower as gp  # noqa: E402

Mon = dict[int, float]
Panel = dict[str, Mon]
Row = tuple[str, int, float, dict[str, float], dict[str, float]]  # market, m, y, doses, controls

RESULTS = HERE.parent / "results"
COMP = ("W121", "W126", "W127", "W128")
SIGN = {"W121": 1.0, "W126": -1.0, "W127": -1.0, "W128": -1.0}
FRAMES = {"A": COMP, "B": ("W126", "W127", "W128")}
CTRL = ("c12", "c1", "rv")
LAGS = 12
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, s months (as W121 / W126)
N_S = 1000
SEED = 5661
MIN_STOCKS = 10
FIRST = 1996 * 12  # first dose month 1996-01 (W126's first; the earliest parent-read JKP month)
LAST = 2025 * 12 + 8  # last dose month 2025-09 (outcome month <= 2025-10; train ends 2025-11-09)
BURN = 60  # expanding-window combination: months of outcome history before the first forecast
IR95 = 0.249  # tally-11-open, equity IR95 "eleven"


def mi(y: int, m: int) -> int:
    return y * 12 + m - 1


def ym(k: int) -> str:
    return f"{k // 12}-{k % 12 + 1:02d}"


def ymi(d: str) -> int:
    return int(d[:4]) * 12 + int(d[5:7]) - 1


# --- annual doses held over the dose months of their outcome year ---


def spread_year(annual: Mapping[tuple[str, int], float]) -> Panel:
    """{(market, outcome year R): v} -> {market: {m: v}} for the dose months Dec(R-1) .. Nov(R)
    (the twelve months whose outcome month m + 1 falls in R)."""
    out: Panel = defaultdict(dict)
    for (c, r), v in annual.items():
        for m in range(mi(r, 1) - 1, mi(r, 12)):
            out[c][m] = v
    return dict(out)


# --- frame and standardisation ---


def frame_rows(
    doses: Mapping[str, Panel],
    comps: Sequence[str],
    ret: Mapping[str, Mon],
    ns: Mapping[str, Mon],
    ctrls: Mapping[str, Mapping[int, dict[str, float]]],
    lo: int = FIRST,
    hi: int = LAST,
    shift: int = 0,
) -> list[Row]:
    """Rows (c, m), lo <= m <= hi: every component's dose at m - shift, controls at m and the
    outcome of m + 1 (n_stocks >= MIN_STOCKS) present. y = NaN when `ret` is empty (design)."""
    out: list[Row] = []
    markets = set.intersection(*(set(doses[k]) for k in comps))
    for c in sorted(markets):
        cm = ctrls.get(c, {})
        r = ret.get(c, {})
        n = ns.get(c, {})
        for m in range(lo, hi + 1):
            d = {k: doses[k][c].get(m - shift) for k in comps}
            if any(v is None for v in d.values()):
                continue
            ct = cm.get(m)
            if ct is None or n.get(m + 1, 0) < MIN_STOCKS:
                continue
            y = r.get(m + 1, math.nan) if ret else math.nan
            if ret and math.isnan(y):
                continue
            out.append((c, m, y, {k: float(v) for k, v in d.items()}, ct))  # type: ignore[arg-type]
    return out


def twoway_basis(cs: Sequence[str], ms: Sequence[int]) -> np.ndarray:
    """Orthonormal basis of the market and month dummies (as `policyratexc1.twoway_basis`)."""
    ci = np.unique(np.asarray(cs), return_inverse=True)[1]
    mo = np.unique(np.asarray(ms), return_inverse=True)[1]
    d = np.zeros((len(cs), int(ci.max()) + 1 + int(mo.max())))
    d[np.arange(len(cs)), ci] = 1.0
    keep = mo > 0
    d[np.arange(len(cs))[keep], int(ci.max()) + mo[keep]] = 1.0
    q, _ = np.linalg.qr(d)
    return q


def resid(q: np.ndarray, x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x[:, None]
    return x - q @ (q.T @ x)


def signed_matrix(rows: Sequence[Row], comps: Sequence[str]) -> np.ndarray:
    """(n, K) doses times their card's predicted sign."""
    return np.array([[SIGN[k] * r[3][k] for k in comps] for r in rows]).reshape(
        len(rows), len(comps)
    )


def ew_dose(rows: Sequence[Row], comps: Sequence[str], q: np.ndarray | None = None) -> np.ndarray:
    """Equal-weight mean of the signed doses, each divided by the SD of its two-way-demeaned
    values on these rows (one constant per component)."""
    s = signed_matrix(rows, comps)
    if q is None:
        q = twoway_basis([r[0] for r in rows], [r[1] for r in rows])
    sd = resid(q, s).std(axis=0)
    return (s / np.where(sd > 0, sd, 1.0)).mean(axis=1)


def expanding_forecasts(rows: Sequence[Row], comps: Sequence[str], burn: int = BURN) -> np.ndarray:
    """Expanding-window mean of per-component forecasts (Rapach, Strauss and Zhou's mean
    combination). For dose month m and component k: b_k(m) = pooled OLS slope (no constant) of
    the month-demeaned outcome on the month-demeaned signed dose over rows whose outcome month
    is <= m (dose months <= m - 1); forecast b_k(m) x (signed dose at m minus its month mean).
    NaN for months with fewer than `burn` dose months before them, or a zero denominator."""
    ms = np.array([r[1] for r in rows])
    y = np.array([r[2] for r in rows])
    s = signed_matrix(rows, comps)
    um, inv = np.unique(ms, return_inverse=True)
    cnt = np.bincount(inv).astype(float)
    ymd = y - (np.bincount(inv, y) / cnt)[inv]
    smd = s - np.stack([np.bincount(inv, s[:, j]) / cnt for j in range(s.shape[1])], axis=1)[inv]
    sxy = np.stack([np.bincount(inv, smd[:, j] * ymd) for j in range(s.shape[1])], axis=1)
    sxx = np.stack([np.bincount(inv, smd[:, j] ** 2) for j in range(s.shape[1])], axis=1)
    cxy, cxx = np.cumsum(sxy, axis=0), np.cumsum(sxx, axis=0)
    out = np.full(len(rows), np.nan)
    for g in range(len(um)):
        if g < burn:  # strictly earlier dose months available: g of them
            continue
        a, b = cxy[g - 1], cxx[g - 1]
        if (b <= 0).any():
            continue
        bk = a / b
        sel = inv == g
        out[sel] = (smd[sel] * bk).mean(axis=1)
    return out


# --- fits ---


def dk_t(
    q: np.ndarray, y: np.ndarray, d: np.ndarray, c: np.ndarray, m: np.ndarray
) -> tuple[float, float]:
    """(b, DK t) of d in y ~ d + c with market and month effects (exact projection), LAGS lags."""
    z = resid(q, np.column_stack([y, d, c]))
    return gp.dk_fit(z[:, 1:], z[:, 0], m, LAGS, 0)


def dk_many(
    q: np.ndarray, y: np.ndarray, dd: np.ndarray, c: np.ndarray, m: np.ndarray
) -> np.ndarray:
    yc = resid(q, np.column_stack([y, c]))
    dz = resid(q, dd)
    out = np.empty(dd.shape[1])
    for j in range(dd.shape[1]):
        out[j] = gp.dk_fit(np.column_stack([dz[:, j], yc[:, 1:]]), yc[:, 0], m, LAGS, 0)[1]
    return out


def surrogates(rows: Sequence[Row], dose: np.ndarray, s: int, seed: int = SEED) -> np.ndarray:
    """(n, s) shared-phase surrogates (#284, `paneldksize1.shared_phase`) of a dose on the grid
    of the rows' months x markets, as `partisanxc1.surrogate_doses`."""
    import paneldksize1 as pk

    cs = sorted({r[0] for r in rows})
    ms = [r[1] for r in rows]
    lo, hi = min(ms), max(ms)
    grid = np.zeros((hi - lo + 1, len(cs)))
    mask = np.zeros_like(grid, dtype=bool)
    idx = [(r[1] - lo, cs.index(r[0])) for r in rows]
    for (g, j), v in zip(idx, dose, strict=True):
        grid[g, j] = v
        mask[g, j] = True
    sp = pk.shared_phase(np.random.default_rng(seed), grid, mask, s, demeaned=False)
    return np.array([sp[g, j, :] for g, j in idx])


def rank_high(true: float, others: Iterable[float]) -> int:
    """Rank among itself and others, most positive = 1 (NaN ignored)."""
    return 1 + sum(1 for o in others if not math.isnan(o) and o > true)


# --- loaders (cache) ---


def cache() -> Path:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    return Path(cache_root())


def load_doses() -> dict[str, Panel]:  # pragma: no cover - needs the cache
    """Every component's monthly as-known dose, keyed by lower-case JKP location. Doses only:
    no return value is parsed (W127's and W128's builders read JKP presence only)."""
    import partisanxc1 as px
    import policyratexc1_step1 as ps
    import topsharexc1_step1 as ts
    import topsharexc2_stepa as sa
    import turnoverxc2 as tx

    out: dict[str, Panel] = {}
    cabs = px.load_cabs()
    out["W121"] = {cc.lower(): px.monthly(cabs, cc, px.left_share) for cc in px.COUNTRIES}
    rates = ps.rates_by_market(ps.load_bis(), ps.jkp_locations())
    out["W126"] = {c.lower(): ps.hike(r) for c, r in rates.items()}
    b = tx.build()
    out["W127"] = spread_year({(m.lower(), r): b["dd"][m][t] for m, r, t in b["keys"]})
    out["W128"] = spread_year({(c, t): v for c, t, v in w128_annual(ts, sa)})
    return out


def w128_annual(ts, sa) -> list[tuple[str, int, float]]:  # pragma: no cover - needs the cache
    """W128's JKP-part dose, the series step A chose per market (as `topsharexc2.build`, without
    its return loader): (market, outcome year T, dose of T - 3) for every T whose dose exists."""
    import investratexc1 as ix

    root = ts.cache()
    wid = ts.load_wid(root.joinpath(*ts.WID_DIR))
    jst_a2 = set(dict(ts.JST_A2).values())
    jk = ts.jkp_presence(root.joinpath(*ts.JKP_FILE))
    yrs = {c: ys for c, ys in jk.items() if c in ts.I3}
    a2k = {c: ts.I3[c] for c in yrs}
    out = []
    for c, a in a2k.items():
        s = wid.get(a, {})
        pts = s.get(ts.PTINC, {})
        pt = ix.dose(pts, "", frozenset())
        q = s.get(ts.PTINC + ":q", {})
        ptq = {t: v for t, v in pt.items() if q.get(t, -1) >= sa.QMIN}
        fis = ts.fiscal(s)[1]
        fi = ix.dose(fis, "", frozenset())
        ptr, fir = sa.real_points(pts, ptq), sa.real_points(fis, fi)
        n_pt = len(sa.jkp_part({c: yrs[c]}, {c: ptr}, a2k, jst_a2))
        n_fi = len(sa.jkp_part({c: yrs[c]}, {c: fir}, a2k, jst_a2))
        if n_pt == 0 and n_fi == 0:
            continue
        d = ptr if n_pt >= n_fi else fir
        out += [(c.lower(), t + sa.LAG, float(v)) for t, v in d.items()]
    return out


def _jkp(name: str) -> Iterable[dict[str, str]]:  # pragma: no cover - needs the cache
    from snaps import DW3_JKP_PIN

    p = cache() / DW3_JKP_PIN / name
    with zipfile.ZipFile(p) as z, z.open(z.namelist()[0]) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))


def load_jkp(
    values: bool,
) -> tuple[Panel, Panel, dict[str, dict[int, dict[str, float]]]]:  # pragma: no cover
    """(returns %, n_stocks, controls). With values=False the returns are not kept (design):
    the controls c12, c1 and rv are built and used only for row presence, never shown."""
    ret: Panel = defaultdict(dict)
    ns: Panel = defaultdict(dict)
    for row in _jkp("all_countries_mkt_monthly_vw_cap.zip"):
        if not row["ret"]:
            continue
        c, m = row["location"].lower(), ymi(row["date"])
        ret[c][m] = 100.0 * float(row["ret"])
        ns[c][m] = float(row["n_stocks"] or 0)
    ss: Panel = defaultdict(dict)
    for row in _jkp("all_countries_mkt_daily_vw_cap.zip"):
        if not row["ret"]:
            continue
        c, m = row["location"].lower(), ymi(row["date"])
        r = 100.0 * float(row["ret"])
        ss[c][m] = ss[c].get(m, 0.0) + r * r
    ctrls: dict[str, dict[int, dict[str, float]]] = {}
    for c, s in ret.items():
        cc: dict[int, dict[str, float]] = {}
        for m in s:
            past = [s.get(m - j) for j in range(12)]
            s3 = [ss.get(c, {}).get(m - j) for j in range(3)]
            if any(x is None for x in past) or any(x is None for x in s3):
                continue
            tot = sum(s3)  # type: ignore[arg-type]
            if tot <= 0:
                continue
            cc[m] = {"c12": float(sum(past)), "c1": float(s[m]), "rv": math.log(tot)}  # type: ignore[arg-type]
        ctrls[c] = cc
    return (dict(ret) if values else {}), dict(ns), ctrls


# --- reports ---


def neff_stats(rows: Sequence[Row], dose: np.ndarray) -> dict:  # pragma: no cover - needs the cache
    """N_eff of a dose on the rows, house rule (policy-rate-xc-1 step 1): month-demeaned dose,
    min(years x M_eff, sum of rows (1 - rho) / (1 + rho)); M_eff from the mean pairwise
    correlation and from the participation ratio."""
    import policyratexc1_step1 as ps

    p: Panel = defaultdict(dict)
    for r, v in zip(rows, dose, strict=True):
        p[r[0]][r[1]] = float(v)
    ms = [r[1] for r in rows]
    lo, hi = min(ms), max(ms)
    dm = ps.demean(dict(p))
    st = ps.stats(dm, lo, hi, min_months=60)
    pr = ps.participation(dm, lo, hi)
    years = (hi - lo + 1) / 12
    return {**st, "pr": pr, "neff_pr": min(years * pr, st["cap"]), "years": years}


def design_report() -> str:  # pragma: no cover - needs the cache
    doses = load_doses()
    _, ns, ctrls = load_jkp(values=False)
    out = [
        f"# combine-xc-1 design (doses and coverage only, no return value), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
    ]
    for k in COMP:
        d = doses[k]
        n = sum(len(s) for s in d.values())
        allm = [m for s in d.values() for m in s]
        out.append(
            f"- {k}: {len(d)} markets, {n} market-months, dose months {ym(min(allm))} .. {ym(max(allm))}"
        )
    for name, comps in FRAMES.items():
        rows = frame_rows(doses, comps, {}, ns, ctrls)
        out += ["", f"## Frame {name}: {', '.join(comps)}", ""]
        if not rows:
            out.append("no rows")
            continue
        ms = [r[1] for r in rows]
        mk = sorted({r[0] for r in rows})
        out.append(
            f"Rows {len(rows)}, markets {len(mk)}, months {len(set(ms))}, dose months {ym(min(ms))} .. {ym(max(ms))}."
        )
        out.append(f"Markets: {', '.join(mk)}.")
        q = twoway_basis([r[0] for r in rows], ms)
        z = resid(q, signed_matrix(rows, comps))
        cr = np.corrcoef(z.T)
        out.append("")
        out.append("Correlation of the two-way-demeaned signed doses:")
        out.append("")
        out.append("| | " + " | ".join(comps) + " |")
        out.append("|---" * (len(comps) + 1) + "|")
        for i, k in enumerate(comps):
            out.append(
                f"| {k} | " + " | ".join(f"{cr[i, j]:+.3f}" for j in range(len(comps))) + " |"
            )
        off = cr[np.triu_indices(len(comps), 1)]
        kf = len(comps) / (1 + (len(comps) - 1) * off.mean())
        out.append("")
        out.append(
            f"Mean off-diagonal {off.mean():+.3f}; effective components K/(1+(K-1)c) {kf:.2f}."
        )
        ew = ew_dose(rows, comps, q)
        for lab, v in [("EW combination", ew)] + [
            (k, signed_matrix(rows, comps)[:, i]) for i, k in enumerate(comps)
        ]:
            st = neff_stats(rows, v)
            out.append(
                f"- N_eff {lab}: markets {st['markets']}, mean pairwise corr {st['rbar']:.3f}, M_eff {st['meff']:.2f}, "
                f"participation ratio {st['pr']:.2f}, median acf1 {st['acf1']:.3f}, years {st['years']:.1f}, cap {st['cap']:.0f}, "
                f"N_eff {st['neff']:.0f} (corr) / {st['neff_pr']:.0f} (PR)"
            )
        f = expanding_forecasts([(r[0], r[1], 0.0, r[3], r[4]) for r in rows], comps)
        ok = np.isfinite(f).sum()
        out.append(
            f"- Expanding-window combination: forecasts need {BURN} earlier dose months; rows with a forecast {ok} (counted with a zero outcome, presence only)."
        )
    return "\n".join(out) + "\n"


def arrays(rows: Sequence[Row]) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[str]]:
    y = np.array([r[2] for r in rows])
    c = np.array([[r[4][k] for k in CTRL] for r in rows]).reshape(len(rows), len(CTRL))
    m = np.array([r[1] for r in rows])
    return y, c, m, [r[0] for r in rows]


def comb_t(
    rows: Sequence[Row], comps: Sequence[str], kind: str
) -> tuple[float, float, int, np.ndarray, list[Row]]:
    """(b, DK t, rows used, combined dose, rows) of combination `kind` ("EW" or "XW")."""
    if kind == "EW":
        sub = list(rows)
        q = twoway_basis([r[0] for r in sub], [r[1] for r in sub])
        d = ew_dose(sub, comps, q)
    else:
        f = expanding_forecasts(rows, comps)
        ok = np.isfinite(f)
        sub = [r for r, k in zip(rows, ok, strict=True) if k]
        d = f[ok]
        q = twoway_basis([r[0] for r in sub], [r[1] for r in sub])
    y, c, m, _ = arrays(sub)
    b, t = dk_t(q, y, d, c, m)
    return b, t, len(sub), d, sub


def frame_report(
    name: str, comps: Sequence[str], doses, ret, ns, ctrls, neff: float
) -> tuple[list[str], list[dict]]:  # pragma: no cover
    rows = frame_rows(doses, comps, ret, ns, ctrls)
    ms = [r[1] for r in rows]
    out = ["", f"## Frame {name}: {', '.join(comps)}", ""]
    out.append(
        f"Rows {len(rows)}, markets {len({r[0] for r in rows})}, months {len(set(ms))}, dose months {ym(min(ms))} .. {ym(max(ms))}."
    )
    present = set(ms)
    gap = [k for k in range(min(ms), max(ms) + 1) if k not in present]
    if gap:
        runs: list[list[int]] = []
        for g in gap:
            if runs and g == runs[-1][1] + 1:
                runs[-1][1] = g
            else:
                runs.append([g, g])
        txt = ", ".join(f"{ym(a)} .. {ym(b)}" for a, b in runs)
        out.append(
            f"Dose months in the span with no row (a component has no dose there): {len(gap)}: {txt}."
        )
    y, c, m, cs = arrays(rows)
    q = twoway_basis(cs, list(m))
    s = signed_matrix(rows, comps)
    sd = resid(q, s).std(axis=0)
    out += [
        "",
        "Each component alone (signed: predicted direction positive; b in % a month per SD of its demeaned dose):",
        "",
    ]
    out += ["| component | b | DK t |", "|---|---:|---:|"]
    singles = {}
    for i, k in enumerate(comps):
        b, t = dk_t(q, y, s[:, i] / sd[i], c, m)
        singles[k] = t
        out.append(f"| {k} | {b:+.3f} | {t:+.2f} |")
    t_best = max(singles.values())
    k_best = max(singles, key=lambda k: singles[k])
    cr = np.corrcoef(resid(q, s).T)
    kk = len(comps)
    keff = kk / (1 + (kk - 1) * float(cr[np.triu_indices(kk, 1)].mean()))
    t_add = sum(singles.values()) / math.sqrt(float(cr.sum()))
    out += [
        "",
        f"Best single: {k_best}, t {t_best:+.2f}. Additive benchmark t_add = sum t / sqrt(1'R1) = {t_add:+.2f}.",
        "",
    ]
    out += [
        "| combination | b | DK t | rows | calendar rank (of 41) | calendar t median, 5% / 95% | null median, SD | null 95% q | null 95% abs q | share of null >= true t | t > t_best | t >= 2 | rank <= 2 | beyond null | reading |",
        "|---|---:|---:|---:|---:|---|---|---:|---:|---:|---|---|---|---|---|",
    ]
    logs = []
    for kind in ("EW", "XW"):
        b, t, n, d, sub = comb_t(rows, comps, kind)
        cal = []
        for sh in SHIFTS:
            rs = frame_rows(doses, comps, ret, ns, ctrls, shift=sh)
            cal.append(comb_t(rs, comps, kind)[1] if len(rs) > 100 else math.nan)
        rk = rank_high(t, cal)
        ys, cs2, ms2, mk2 = arrays(sub)
        q2 = twoway_basis(mk2, list(ms2))
        sur = surrogates(sub, d, N_S)
        nt = dk_many(q2, ys, sur, cs2, ms2)
        nt = nt[np.isfinite(nt)]
        q95 = float(np.quantile(nt, 0.95))
        qa = float(np.quantile(np.abs(nt), 0.95))
        share = float((nt >= t).mean())
        conds = [t > t_best, t >= 2, rk <= 2, t > q95 and abs(t) > qa]
        if not conds[0]:
            reading = "no signal is the better reading"
        elif all(conds[1:]):
            reading = "many small signals survives (post hoc)"
        else:
            reading = "adds, but not beyond noise"
        ca = np.array([x for x in cal if not math.isnan(x)])
        yn = lambda v: "yes" if v else "no"  # noqa: E731
        out.append(
            f"| {kind} | {b:+.3f} | {t:+.2f} | {n} | {rk} | {np.median(ca):+.2f}, {np.quantile(ca, 0.05):+.2f} / {np.quantile(ca, 0.95):+.2f} "
            f"| {np.median(nt):+.2f}, {nt.std():.2f} | {q95:+.2f} | {qa:.2f} | {share:.3f} | {yn(conds[0])} | {yn(conds[1])} | {yn(conds[2])} | {yn(conds[3])} | {reading} |"
        )
        nnan = sum(1 for x in cal if math.isnan(x))
        if nnan:
            out.append(
                f"| ({kind}: {nnan} calendars with <= 100 rows or no t) | | | | | | | | | | | | | | |"
            )
        logs.append(
            {
                "frame": name,
                "kind": kind,
                "b": b,
                "t": t,
                "rows": n,
                "rank": rk,
                "share": share,
                "reading": reading,
                "lo": ym(min(r[1] for r in sub)),
                "hi": ym(max(r[1] for r in sub)),
                "t_best": t_best,
                "k_best": k_best,
            }
        )
        if kind == "EW":
            ir = t * 1.08 / math.sqrt(neff)
            up = (t + 1.645) * 1.08 / math.sqrt(neff)
            logs[-1]["ir"], logs[-1]["ir_up"] = ir, up
    lg = logs[0]
    out += [
        "",
        f"EW implied IR (N_eff {neff:.0f}): {lg['ir']:+.3f}; one-sided 95% upper bound {lg['ir_up']:+.3f} "
        f"(tally-11-open IR95 {IR95}; {kk} components, {keff:.2f} effective, each at IR95 would give about {IR95 * math.sqrt(keff):.2f}).",
    ]
    return out, logs


def run() -> str:  # pragma: no cover - needs the cache
    doses = load_doses()
    ret, ns, ctrls = load_jkp(values=True)
    out = [
        f"# combine-xc-1 results (post hoc, descriptive, no gate), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
    ]
    out.append(
        "Card `research/cards/combine-xc-1.md` (pushed 83796e2e before any outcome number). Outcome: JKP USD market return of m + 1, % a month; market and month effects; controls c12, c1, rv; DK t by month, 12 lags; 40 earlier-dose calendars s = 25..103; 1,000 shared-phase surrogates, seed 5661."
    )
    allogs = []
    for name, neff in (("A", 121.0), ("B", 227.0)):
        o, lg = frame_report(name, FRAMES[name], doses, ret, ns, ctrls, neff)
        out += o
        allogs += lg
    out += ["", "Log lines:", ""]
    for lg in allogs:
        out.append(f"- {lg}")
    return "\n".join(out) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0] if argv else ""
    if cmd == "design":
        txt = design_report()
        (RESULTS / "combine-xc-1-design.md").write_text(txt, encoding="utf-8")
        print(txt)
    elif cmd == "run":
        txt = run()
        (RESULTS / "combine-xc-1.md").write_text(txt, encoding="utf-8")
        print(txt)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
