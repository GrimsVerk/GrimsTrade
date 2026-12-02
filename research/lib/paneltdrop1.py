"""Lane panel-tdrop-1 (research/cards/panel-tdrop-1.md; card pushed before any number).

Descriptive only, no gate: for every past panel gate, how often do drops of 1, 2 and 3
markets halve the TRUE t (|t| to half or less, or a sign cross), which markets do it, and the
exact Frisch-Waugh-Lovell split of the true b by market. Dropping a market drops its outcome
rows only (the dose and the other markets' relative outcomes stay as built), as panel-lomo-2.

Each gate is rebuilt with its own loader and fit (imported, not edited). No download: cached
files only. The cached files are untrusted downloads: run with `python -I`.

    uv run python -I research/lib/paneltdrop1.py          # -> results/panel-tdrop-1.md
    uv run python -I research/lib/paneltdrop1.py W53 W64  # only these gates (smoke runs)
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatepower as gp  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SIZES = (1, 2, 3)
SAMPLE_SEED = 2861  # fallback only (card): a fixed-seed sample of triples
SAMPLE_N = 300
MAX_TRIPLE_SECONDS = 15 * 60
WEAK = 1.0  # |t_true| below this: "weak t"
REPRO_TOL = 0.006
MAX_NAMED = 10

Fit = tuple[float, float, int]  # b, t, rows


# ------------------------------------------------------------------ pure statistics


def halves(t_true: float, t_drop: float) -> bool:
    """True when t_drop has |t| <= |t_true| / 2 or the opposite sign (card's halving rule):
    s * t_drop <= |t_true| / 2 with s = sign(t_true). NaN t_drop never halves."""
    if math.isnan(t_drop) or math.isnan(t_true) or t_true == 0:
        return False
    return math.copysign(1.0, t_true) * t_drop <= abs(t_true) / 2


def crosses(t_true: float, t_drop: float) -> bool:
    if math.isnan(t_drop) or math.isnan(t_true) or t_true == 0:
        return False
    return math.copysign(1.0, t_true) * t_drop < 0


def drop_sets(markets: Sequence[str], size: int) -> list[tuple[str, ...]]:
    return list(combinations(sorted(markets), size))


def sample_sets(
    markets: Sequence[str], size: int, n: int, seed: int = SAMPLE_SEED
) -> list[tuple[str, ...]]:
    """A fixed-seed sample of n distinct drop sets (the card's fallback), sorted."""
    allsets = drop_sets(markets, size)
    if n >= len(allsets):
        return allsets
    rng = np.random.default_rng(seed)
    idx = sorted(int(i) for i in rng.choice(len(allsets), size=n, replace=False))
    return [allsets[i] for i in idx]


def fwl_split(
    x: np.ndarray, y: np.ndarray, j: int, labels: Sequence[str]
) -> tuple[float, dict[str, float]]:
    """(b_j, {label: contribution}) of OLS y ~ x, split exactly over rows by label: the column j
    and y are residualised on the other columns (Frisch-Waugh-Lovell); b_j = sum x~ y~ / sum x~^2.
    Rows with NaN and all-zero columns are dropped as in `gatepower.dk_fit`."""
    lab = np.asarray(labels)
    ok = ~(np.isnan(x).any(axis=1) | np.isnan(y))
    xa, ya, la = x[ok], y[ok], lab[ok]
    keep = xa.any(axis=0)
    keep[j] = True
    jj = int(keep[:j].sum())
    xk = xa[:, keep]
    xj = xk[:, jj]
    z = np.delete(xk, jj, axis=1)
    if z.shape[1]:
        coef = np.linalg.lstsq(z, np.column_stack([xj, ya]), rcond=None)[0]
        res = np.column_stack([xj, ya]) - z @ coef
    else:
        res = np.column_stack([xj, ya])
    xr, yr = res[:, 0], res[:, 1]
    den = float(xr @ xr)
    parts: dict[str, float] = {}
    for g in dict.fromkeys(la.tolist()):
        m = la == g
        parts[str(g)] = float(xr[m] @ yr[m]) / den
    return float(xr @ yr) / den, parts


@dataclass(frozen=True)
class SizeSummary:
    size: int
    n: int
    sampled: bool
    computable: int
    share_halve: float  # of computable drops
    share_cross: float
    q: tuple[float, float, float]  # t 5/50/95%
    tmin: tuple[float, tuple[str, ...]]  # most toward zero / beyond (smallest s*t)
    tmax: tuple[float, tuple[str, ...]]
    halving: list[tuple[tuple[str, ...], float]]  # (set, t), ordered by s*t
    freq: dict[str, float]  # market -> share of halving sets containing it


def summarize(
    t_true: float, size: int, results: Sequence[tuple[tuple[str, ...], float]], sampled: bool
) -> SizeSummary:
    s = math.copysign(1.0, t_true) if t_true else 1.0
    good = [(st, t) for st, t in results if not math.isnan(t)]
    ts = np.array([t for _, t in good]) if good else np.array([math.nan])
    halving = sorted(((st, t) for st, t in good if halves(t_true, t)), key=lambda p: s * p[1])
    nc = len(good)
    by_st = sorted(good, key=lambda p: s * p[1])
    freq: dict[str, float] = {}
    for st, _ in halving:
        for m in st:
            freq[m] = freq.get(m, 0.0) + 1.0
    freq = {m: v / len(halving) for m, v in sorted(freq.items(), key=lambda kv: -kv[1])}
    return SizeSummary(
        size,
        len(results),
        sampled,
        nc,
        len(halving) / nc if nc else math.nan,
        sum(1 for _, t in good if crosses(t_true, t)) / nc if nc else math.nan,
        (
            float(np.quantile(ts, 0.05)),
            float(np.quantile(ts, 0.5)),
            float(np.quantile(ts, 0.95)),
        ),
        (by_st[0][1], by_st[0][0]) if by_st else (math.nan, ()),
        (by_st[-1][1], by_st[-1][0]) if by_st else (math.nan, ()),
        halving,
        freq,
    )


def summary_line(t_true: float, sums: Sequence[SizeSummary]) -> str:
    """The card's one line per gate."""
    few = [st for sm in sums if sm.size <= 2 for st, _ in sm.halving]
    weak = " (**weak t**: |t_true| < 1)" if abs(t_true) < WEAK else ""
    if few:
        names = ", ".join(" + ".join(st) for st in few[:MAX_NAMED])
        more = f" and {len(few) - MAX_NAMED} more" if len(few) > MAX_NAMED else ""
        return f"**true t rests on <= 2 markets** ({names}{more}){weak}"
    s3 = next((sm for sm in sums if sm.size == 3), None)
    tail = f"; {100 * s3.share_halve:.1f}% of 3-drops halve it" if s3 else ""
    return f"**not halved by any 1- or 2-market drop**{tail}{weak}"


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


# ------------------------------------------------------------------ gates (need the cache)


@dataclass
class GateDef:
    name: str
    kind: str  # "gate" or "replication (shown)"
    record: tuple[float, int]  # t, rows
    markets: tuple[str, ...]
    fit: Callable[[frozenset[str]], Fit]
    labels: list[str]  # market of each full-sample design row, in the fit's row order


def _rowlist_gate(
    name: str,
    record: tuple[float, int],
    rows: Sequence[Any],
    fit: Callable[[Sequence[Any]], Fit],
    kind: str = "gate",
) -> GateDef:
    markets = tuple(sorted({str(r[0]) for r in rows}))

    def fd(drop: frozenset[str]) -> Fit:
        return fit([r for r in rows if r[0] not in drop])

    return GateDef(name, kind, record, markets, fd, [str(r[0]) for r in rows])


def load_gate(name: str) -> GateDef:  # pragma: no cover - needs the cache
    if name in ("W53", "W54", "W55"):
        import gatenull5 as g5
        import hhcredit1 as hc
        import panelepisodes1 as pe

        rec = {"W53": (-2.71, 3114), "W54": (-1.20, 3077), "W55": (-1.37, 2500)}[name]
        data = {"W53": g5.load_real, "W54": g5.load_w54, "W55": pe.load_w55}[name]()
        assert data is not None, f"{name}'s cached files are missing"
        dose, rows, spec = data
        return _rowlist_gate(name, rec, rows, lambda rr: hc.fit(rr, dose, spec))
    if name in ("W56", "W59"):
        import hhcredit1 as hc
        import houseval1 as hv
        import panelcycle1 as pc

        g = next(x for x in pc.load_gates(pc.panels()) if x.name == name)
        spec = hc.Spec(d0=hv.ROW_FIRST) if name == "W56" else hc.Spec()
        rec = {"W56": (-2.24, 2615), "W59": (-0.23, 3030)}[name]
        return _rowlist_gate(name, rec, g.rows, lambda rr: hc.fit(rr, g.dose, spec))
    if name == "W57":
        import patentgate1 as pg
        import wide33 as w33
        from wide25 import excess

        dose = pg.demean(w33.own_past_dev(w33.load_ca()))
        spec = pg.Spec(t0=w33.T0, t1=w33.T1)
        rows = pg.base_rows(excess(pg.load_rets(0)), dose, spec)
        return _rowlist_gate(name, (1.91, 710), rows, lambda rr: pg.fit(rr, dose, spec))
    if name == "W50":
        import patentgate1 as pg
        from wide25 import excess

        dose = pg.demean(pg.growth(pg.load_counts()))
        spec = pg.Spec()
        rows = pg.base_rows(excess(pg.load_rets(0)), dose, spec)
        return _rowlist_gate(name, (0.39, 534), rows, lambda rr: pg.fit(rr, dose, spec))
    if name == "W41":
        import wide25 as w25

        cabs = w25.load_cabs()
        dose = w25.dose_months(w25.events(cabs), w25.first_start(cabs), list(w25.DOSED))
        spec = w25.Spec()
        rows = w25.base_rows(w25.excess(w25.load_rets(0)), dose, spec)
        return _rowlist_gate(name, (-1.74, 9300), rows, lambda rr: w25.fit(rr, dose, spec))
    if name == "W41n":
        import jstgates1 as jg
        import w41neg1 as wn
        import wide25 as w25

        cabs = w25.load_cabs()
        evs = w25.events(cabs)
        first = {i: k // 12 for i, k in w25.first_start(cabs).items()}
        starts: dict[str, list[int]] = {}
        for c in evs:
            starts.setdefault(c.country, []).append(c.start.year)
        z = wn.dose_years(starts, first, wn.COUNTRIES)
        jst = jg.load_jst()
        xr = jg.excess(jst["eq_tr"], jst["bill_rate"])
        hyper = {i: jg.hyper_years(jst["cpi"].get(i, {})) for i in wn.COUNTRIES}
        x = {
            i: {t: v for t, v in xr.get(i, {}).items() if not jg.dropped(i, t, hyper[i])}
            for i in wn.COUNTRIES
        }
        d = wn.demean(x, wn.COUNTRIES)
        rows = wn.rows_for(d, z, wn.COUNTRIES, wn.YEARS)

        def fn(rr: Sequence[Any]) -> Fit:
            r = wn.fit(d, z, rr)
            return r.b, r.t, r.n

        return _rowlist_gate(name, (-1.27, 305), rows, fn)
    if name in ("W38", "W39"):
        import jstgates1 as jg

        jst = jg.load_jst()
        y = jg.excess(jst["eq_tr"], jst["bill_rate"])
        hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
        dp = jst["eq_dp"]
        w38, w39 = jg.gates(jst)
        if name == "W38":
            g, z, cr = w38, jg.cons_dose(jst), None
        else:
            g, z, cr = w39, jg.bank_dose(jst), jst["crisisJST"]
        rows = jg.base_rows(g.countries, g.years, y, z, dp, cr, hyper)
        des = jg.Design(rows, dp, cr)

        def fj(rr: Sequence[Any]) -> Fit:
            r = jg.stat(des, y, z, rows=rr)
            return r.b, r.t, r.n

        rec = {"W38": (-1.88, 355), "W39": (0.17, 1285)}[name]
        return _rowlist_gate(name, rec, rows, fj)
    if name == "W63":
        import inflmemxc1 as im

        cpi, ex, _, _ = im.load()
        alpha = {c: im.country_stats(cpi[c], "dfa") for c in im.WITH_US}
        own = {c: im.detrend(alpha[c]) for c in im.WITH_US}
        dose = im.demean(own, im.GATE)
        rows = im.rows_for(im.relative(ex, im.GATE), dose, *im.ROWS)
        return _rowlist_gate(name, (-0.70, 2461), rows, lambda rr: im.fit(rr, dose))
    if name == "W66":  # post hoc: merged (#291) after the card was pushed
        import inflmemxc1 as im
        import wide39 as w39

        cpi, ex, _, _ = im.load()
        own = {c: im.detrend(w39.country_unc(cpi[c])) for c in im.WITH_US}
        dose = im.demean(own, im.GATE)
        rows = im.rows_for(im.relative(ex, im.GATE), dose, *im.ROWS)
        return _rowlist_gate(
            name, (-1.59, 2461), rows, lambda rr: im.fit(rr, dose), "gate, post hoc"
        )
    if name == "R53":
        import hhcredit1 as hc
        import hhcredit1_r53 as r53
        import jstgates1 as jg
        import long_macro as lm
        import long_macro_build as lmb
        import long_x as lx

        j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), r53.VARS)
        p = {v: {iso: {d.year: x for d, x in ser} for iso, ser in j[v].items()} for v in r53.VARS}
        dose = hc.demean(r53.ratio_change(p["thh"], p["gdp"]))
        exr = jg.excess(p["eq_tr"], p["bill_rate"])
        clean = {}
        for iso, s in exr.items():
            hy = jg.hyper_years(p["cpi"].get(iso, {}))
            clean[iso] = {yy: v for yy, v in s.items() if not jg.dropped(iso, yy, hy)}
        rows = r53.rows_for(r53.relative(clean), dose)
        return _rowlist_gate(
            name, (0.73, 415), rows, lambda rr: r53.fit(rr, dose), "replication (shown)"
        )
    if name == "W64":
        import wide37 as w37

        mk, m = w37.load()
        rw = w37.build(m["local"])
        used = sorted({int(i) for i in rw.market})
        markets = tuple(mk[i] for i in used)
        idx = {mk[i]: i for i in used}

        def fw(drop: frozenset[str]) -> Fit:
            bad = [idx[c] for c in drop]
            k = ~np.isin(rw.market, bad)
            sub = w37.Rows(rw.year[k], rw.market[k], rw.y[k], rw.d[k])
            b, t = w37.fit(sub)
            return b, t, int(k.sum())

        return GateDef(name, "gate", (-0.54, 1056), markets, fw, [mk[int(i)] for i in rw.market])
    raise KeyError(name)


GATES = (
    "W38",
    "W39",
    "W41",
    "W41n",
    "W50",
    "W53",
    "W54",
    "W55",
    "W56",
    "W57",
    "W59",
    "W63",
    "W64",
    "R53",
)


POSTHOC = ("W66",)  # run only by name, after the card's run (wide-39 merged later)


def capture_design(call: Callable[[], object]) -> tuple[np.ndarray, np.ndarray, int]:
    """The (x, y, j) of the last `gatepower.dk_fit` call made by `call`."""
    seen: list[tuple[np.ndarray, np.ndarray, int]] = []
    orig = gp.dk_fit

    def rec(x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int, j: int) -> Any:
        seen.append((x.copy(), y.copy(), j))
        return orig(x, y, period, lags, j)

    gp.dk_fit = rec  # type: ignore[assignment]
    try:
        call()
    finally:
        gp.dk_fit = orig  # type: ignore[assignment]
    return seen[-1]


def drop_t(g: GateDef, st: Sequence[str]) -> float:
    """The true t after dropping the markets in st; NaN ("not computable", card) when the fit has
    fewer than 10 rows or the dose column is empty. The gates' fits already return NaN in both
    cases (their own 10-row floor; `gatepower.dk_fit` drops an all-zero column and returns NaN
    for it); this guard makes the card's rule explicit here too."""
    _, t, n = g.fit(frozenset(st))
    return t if n >= 10 and math.isfinite(t) else math.nan


def gate_report(name: str) -> tuple[list[str], dict[str, Any]]:  # pragma: no cover - cache
    t0 = time.time()
    g = load_gate(name)
    b0, t0_, n0 = g.fit(frozenset())
    rt, rn = g.record
    ok = abs(t0_ - rt) < REPRO_TOL and n0 == rn
    n_m = len(g.markets)
    out = [
        "",
        f"## {g.name} ({g.kind}, {n_m} markets: {', '.join(g.markets)})",
        "",
        f"Reproduction of the record (t {f(rt)}, rows {rn:,}): **{'yes' if ok else 'NO'}** "
        f"(b {f(b0, 4)}, t {f(t0_)}, rows {n0:,}; load {time.time() - t0:.0f} s).",
    ]
    summ: dict[str, Any] = {"gate": g.name, "kind": g.kind, "ok": ok, "t": t0_, "n_m": n_m}
    if not ok:
        return out + ["", "Not reproduced: no cells run (card)."], summ
    # FWL split of the true b
    x, y, j = capture_design(lambda: g.fit(frozenset()))
    assert x.shape[0] == len(g.labels), (x.shape, len(g.labels))
    bf, parts = fwl_split(x, y, j, g.labels)
    assert abs(bf - b0) < 1e-8 * max(1.0, abs(b0)), (bf, b0)
    sh = sorted(((m, 100 * v / bf) for m, v in parts.items()), key=lambda kv: -kv[1])
    top2 = sh[0][1] + sh[1][1] if len(sh) > 1 else sh[0][1]
    out += [
        "",
        f"FWL split of the true b ({f(bf, 4)}; shares of b, sum 100%): "
        + ", ".join(f"{m} {v:+.0f}%" for m, v in sh)
        + f". Largest single share {sh[0][0]} {sh[0][1]:+.0f}%, top two {top2:+.0f}%.",
        "",
        f"Halving line: s x t <= {abs(t0_) / 2:.2f} (s = sign of the true t, {f(t0_)}).",
        "",
        "| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | "
        "nearest zero (set) | furthest (set) |",
        "|---:|---:|---:|---:|---:|---|---|---|",
    ]
    sums: list[SizeSummary] = []
    for size in SIZES:
        ts0 = time.time()
        sets = drop_sets(g.markets, size)
        sampled = False
        if size == 3 and len(sets) > SAMPLE_N:
            # time 20 triples first; fall back to the card's sample if the full run is too slow
            probe = [(st, drop_t(g, st)) for st in sets[:20]]
            per = (time.time() - ts0) / 20
            if per * len(sets) > MAX_TRIPLE_SECONDS:
                sets = sample_sets(g.markets, 3, SAMPLE_N)
                sampled = True
                res = [(st, drop_t(g, st)) for st in sets]
            else:
                res = probe + [(st, drop_t(g, st)) for st in sets[20:]]
        else:
            res = [(st, drop_t(g, st)) for st in sets]
        sm = summarize(t0_, size, res, sampled)
        sums.append(sm)
        out.append(
            f"| {size}{' (sample)' if sampled else ''} | {sm.n} | {sm.computable} | "
            f"{100 * sm.share_halve:.1f}% | {100 * sm.share_cross:.1f}% | "
            f"{' / '.join(f(v) for v in sm.q)} | {f(sm.tmin[0])} ({' + '.join(sm.tmin[1])}) | "
            f"{f(sm.tmax[0])} ({' + '.join(sm.tmax[1])}) |"
        )
        print(g.name, "size", size, f"{time.time() - ts0:.0f} s", flush=True)
    out.append("")
    for sm in sums:
        if sm.size <= 2:
            if sm.halving:
                lst = sm.halving[:MAX_NAMED]
                more = (
                    f" (and {len(sm.halving) - MAX_NAMED} more)"
                    if len(sm.halving) > MAX_NAMED
                    else ""
                )
                out.append(
                    f"- Halving {sm.size}-drops ({len(sm.halving)}): "
                    + ", ".join(f"{' + '.join(st)} {f(t)}" for st, t in lst)
                    + more
                    + "."
                )
            else:
                out.append(f"- Halving {sm.size}-drops: none.")
            if sm.size == 2 and sm.halving:
                out.append(
                    "  Top 8 markets in halving pairs (share of halving pairs; base rate "
                    f"{200 / n_m:.0f}%): "
                    + ", ".join(f"{m} {100 * v:.0f}%" for m, v in list(sm.freq.items())[:8])
                    + "."
                )
        else:
            if sm.halving:
                out.append(
                    f"- Halving 3-drops: {len(sm.halving)} of {sm.computable}; "
                    "top 8 markets in them "
                    f"(share of halving triples; base rate {300 / n_m:.0f}%): "
                    + ", ".join(f"{m} {100 * v:.0f}%" for m, v in list(sm.freq.items())[:8])
                    + "."
                )
            else:
                out.append("- Halving 3-drops: none.")
    line = summary_line(t0_, sums)
    out += ["", f"Summary: {line}.", "", f"Run time {time.time() - t0:.0f} s."]
    summ.update(b=b0, top=sh[:3], top2=top2, sums=sums, line=line)
    return out, summ


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    names = [a for a in argv if a in (*GATES, *POSTHOC)] or list(GATES)
    full = names == list(GATES)
    out = [
        f"# panel-tdrop-1, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Card: `research/cards/panel-tdrop-1.md`. Dropping a market drops its outcome rows only; "
        "the dose and the other markets' relative outcomes stay as built. A drop halves the true "
        "t when s x t_drop <= |t_true| / 2 (s = sign of the true t; covers a sign cross).",
    ]
    sums: list[dict[str, Any]] = []
    tag = "-".join(n.lower() for n in names)
    target = RESULTS / ("panel-tdrop-1.md" if full else f"panel-tdrop-1-{tag}.md")
    for nm in names:
        lines, s = gate_report(nm)
        out += lines
        sums.append(s)
        RESULTS.mkdir(exist_ok=True)
        target.write_text("\n".join(out) + "\n")
    out += [
        "",
        "## Summary across gates",
        "",
        "| Gate | markets | true t | 1-drops halving | 2-drops halving | 3-drops halving | "
        "FWL top three (share of b) | top two | summary |",
        "|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for s in sums:
        if not s["ok"]:
            out.append(f"| {s['gate']} | {s['n_m']} | not reproduced | | | | | | |")
            continue
        ss: list[SizeSummary] = s["sums"]
        out.append(
            f"| {s['gate']}{'' if s['kind'] == 'gate' else ' (' + s['kind'] + ')'} | "
            f"{s['n_m']} | {f(s['t'])} | "
            + " | ".join(
                f"{len(sm.halving)} of {sm.computable} ({100 * sm.share_halve:.1f}%)"
                + (" sample" if sm.sampled else "")
                for sm in ss
            )
            + " | "
            + ", ".join(f"{m} {v:+.0f}%" for m, v in s["top"])
            + f" | {s['top2']:+.0f}% | {s['line']} |"
        )
    target.write_text("\n".join(out) + "\n")
    print("\n".join(out[-len(sums) - 4 :]))


if __name__ == "__main__":
    main(sys.argv[1:])
