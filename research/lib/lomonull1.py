"""Lane lomo-null-1 (research/cards/lomo-null-1.md; card pushed before any number).

Descriptive only, no gate: is panel-tdrop-1's "the true t rests on one or two markets" unusual
for these panels? For each gate, fits from the gate's own null family (earlier-dose shifts,
k > 0 only, and IAAFT / shared-phase surrogate doses) whose |t| is within a factor 1.25 of the
true |t| get the same 1/2/3-market drop table (halving rule against each fit's own t) and FWL
market split as the true fit; the true fit's percentile among them is reported.

The halving rule, the triple sample, the FWL split, the design capture and the gate loaders are
copied from panel-tdrop-1's `research/lib/paneltdrop1.py` (PR #293, branch `panel-tdrop-1`,
not merged when this lane started); the loaders are narrowed to the card's seven gates and
extended with each gate's own shifts and surrogate generator. No download: cached files only.
The cached files are untrusted downloads: run with `python -I`.

    uv run python -I research/lib/lomonull1.py            # -> results/lomo-null-1.md
    uv run python -I research/lib/lomonull1.py W53 W54    # only these gates
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from itertools import combinations
from math import comb
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatepower as gp  # noqa: E402
import panelnull as pn  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 7171  # extra surrogates, the cap sample and the triple sample (card)
N_OWN = 40  # the gate's own surrogates (own seed)
N_EXTRA = 360  # more surrogates from the same generator, lane seed
FACTOR = 1.25  # window: |t_true| / FACTOR <= |t| <= FACTOR |t_true|
CAP = 60
MIN_MATCHED = 10
TRIPLES = 300
HI, LO = 90.0, 10.0  # summary-rule percentile lines (on h2)
REPRO_TOL = 0.006

Fit = tuple[float, float, int]  # b, t, rows
Dose = Any  # {market: {period: value}}


# ------------------------------------------------------------------ pure statistics


def halves(t_ref: float, t_drop: float) -> bool:
    """panel-tdrop-1's rule against the fit's own t: s * t_drop <= |t_ref| / 2, s = sign(t_ref).
    NaN never halves."""
    if math.isnan(t_drop) or math.isnan(t_ref) or t_ref == 0:
        return False
    return math.copysign(1.0, t_ref) * t_drop <= abs(t_ref) / 2


def matched(ts: Sequence[float], t0: float, factor: float = FACTOR) -> list[int]:
    """Indices of pool fits with |t_true| / factor <= |t| <= factor |t_true| (either sign)."""
    a = abs(t0)
    return [j for j, t in enumerate(ts) if not math.isnan(t) and a / factor <= abs(t) <= a * factor]


def cap_sample(idx: Sequence[int], n: int = CAP, seed: int = SEED) -> list[int]:
    """All of idx when at most n, else a fixed-seed sample of n (sorted)."""
    if len(idx) <= n:
        return list(idx)
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(idx), size=n, replace=False)
    return sorted(idx[int(j)] for j in pick)


def drop_sets(markets: Sequence[str], size: int) -> list[tuple[str, ...]]:
    return list(combinations(sorted(markets), size))


def triple_sets(
    markets: Sequence[str], n: int = TRIPLES, seed: int = SEED
) -> list[tuple[str, ...]]:
    """Every triple when C(len, 3) <= n, else a fixed-seed sample of n distinct triples."""
    allsets = drop_sets(markets, 3)
    if len(allsets) <= n:
        return allsets
    rng = np.random.default_rng(seed)
    idx = sorted(int(i) for i in rng.choice(len(allsets), size=n, replace=False))
    return [allsets[i] for i in idx]


def tag_dose(dose: Dose, markets: Sequence[str]) -> dict[str, dict[int, float]]:
    """A dose with the same defined periods whose value is the market's code (1-based index in
    `markets`): fitting it keeps exactly the member's rows, and its dose column names each row's
    market."""
    code = {m: float(j + 1) for j, m in enumerate(markets)}
    return {i: {p: code[i] for p in s} for i, s in dose.items() if i in code}


def labels_from_codes(col: np.ndarray, markets: Sequence[str]) -> list[str]:
    return [markets[int(round(v)) - 1] for v in col]


def fwl_split(
    x: np.ndarray, y: np.ndarray, j: int, labels: Sequence[str]
) -> tuple[float, dict[str, float]]:
    """(b_j, {label: contribution}): copied from paneltdrop1 (#293). Column j and y residualised
    on the other columns; b_j = sum x~ y~ / sum x~^2, split exactly over rows by label."""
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
class DropStats:
    t: float
    h1: float
    h2: float
    h3: float
    few: bool  # some single or pair halves
    single: bool  # some single halves
    fwl: float  # largest single market share of b, %
    fwl_mkt: str


def drop_stats(
    t: float,
    t1: Sequence[float],
    t2: Sequence[float],
    t3: Sequence[float],
    parts: dict[str, float],
    b: float,
) -> DropStats:
    def share(ts: Sequence[float]) -> float:
        good = [v for v in ts if not math.isnan(v)]
        return sum(halves(t, v) for v in good) / len(good) if good else math.nan

    s1 = any(halves(t, v) for v in t1)
    s2 = any(halves(t, v) for v in t2)
    top = max(parts.items(), key=lambda kv: kv[1] / b)
    return DropStats(t, share(t1), share(t2), share(t3), s1 or s2, s1, 100 * top[1] / b, top[0])


def line(pct_h2: float) -> str:
    """The card's summary line from the true fit's h2 percentile."""
    if math.isnan(pct_h2):
        return "too few matched fits"
    if pct_h2 >= HI:
        return "more concentrated than its null"
    if pct_h2 <= LO:
        return "less concentrated than its null"
    return "ordinary for its null"


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


# ------------------------------------------------------------------ gates (need the cache)


@dataclass
class NullGate:
    name: str
    record: tuple[float, int]
    rows: list[Any]  # first item of a row is its market
    dose: Dose
    fit: Callable[[Sequence[Any], Dose, int], Fit]
    shifts: tuple[int, ...]
    surr: Callable[[int, int], list[Dose]]  # (m, seed) -> m surrogate doses
    own_seed: int
    tdrop3: float  # panel-tdrop-1's exact share of triples halving the true t

    @property
    def markets(self) -> tuple[str, ...]:
        return tuple(sorted({str(r[0]) for r in self.rows}))


def load_gate(name: str) -> NullGate:  # pragma: no cover - needs the cache
    """Loaders after paneltdrop1.load_gate (#293), plus each gate's own shifts and surrogates."""
    if name in ("W53", "W54", "W55"):
        import gatenull5 as g5
        import hhcredit1 as hc
        import panelepisodes1 as pe

        rec = {"W53": (-2.71, 3114), "W54": (-1.20, 3077), "W55": (-1.37, 2500)}[name]
        data = {"W53": g5.load_real, "W54": g5.load_w54, "W55": pe.load_w55}[name]()
        assert data is not None, f"{name}'s cached files are missing"
        dose, rows, spec = data
        seed = {"W53": hc.SEED, "W54": 5454, "W55": 5555}[name]
        t3 = {"W53": 0.0, "W54": 123 / 1330, "W55": 112 / 1330}[name]
        return NullGate(
            name,
            rec,
            list(rows),
            dose,
            lambda rr, d, k: hc.fit(rr, d, spec, k),
            tuple(hc.SHIFTS),
            lambda m, s: hc.surrogates(dose, m, s),
            seed,
            t3,
        )
    if name == "W56":
        import hhcredit1 as hc
        import houseval1 as hv
        import panelcycle1 as pc

        g = next(x for x in pc.load_gates(pc.panels()) if x.name == name)
        spec56 = hc.Spec(d0=hv.ROW_FIRST)
        return NullGate(
            name,
            (-2.24, 2615),
            list(g.rows),
            g.dose,
            lambda rr, d, k: hc.fit(rr, d, spec56, k),
            tuple(hc.SHIFTS),
            lambda m, s: hc.surrogates(g.dose, m, s),
            hv.SEED,
            25 / 816,
        )
    if name == "W57":
        import patentgate1 as pg
        import wide33 as w33
        from wide25 import excess

        dose57 = pg.demean(w33.own_past_dev(w33.load_ca()))
        spec57 = pg.Spec(t0=w33.T0, t1=w33.T1)
        rows = pg.base_rows(excess(pg.load_rets(0)), dose57, spec57)
        return NullGate(
            name,
            (1.91, 710),
            list(rows),
            dose57,
            lambda rr, d, k: pg.fit(rr, d, spec57, k),
            tuple(w33.SHIFTS),
            lambda m, s: pg.surrogates(dose57, m, s),
            w33.SEED,
            6 / 1330,
        )
    if name == "W38":
        import jstgates1 as jg

        jst = jg.load_jst()
        y = jg.excess(jst["eq_tr"], jst["bill_rate"])
        hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
        dp = jst["eq_dp"]
        w38, _ = jg.gates(jst)
        z = jg.cons_dose(jst)
        rows = jg.base_rows(w38.countries, w38.years, y, z, dp, None, hyper)
        des = jg.Design(rows, dp, None)

        def fj(rr: Sequence[Any], zz: Dose, k: int) -> Fit:
            r = jg.stat(des, y, zz, k, rows=rr)
            return r.b, r.t, r.n

        return NullGate(
            name,
            (-1.88, 355),
            list(rows),
            z,
            fj,
            tuple(w38.shifts),
            lambda m, s: jg.phase_panel(z, w38.countries, *w38.zspan, m, s),
            w38.seeds[1],
            44 / 364,
        )
    if name == "W66":
        import hhcredit1 as hc
        import inflmemxc1 as im
        import wide39 as w39

        cpi, ex, _, _ = im.load()
        own = {c: im.detrend(w39.country_unc(cpi[c])) for c in im.WITH_US}
        dose66 = im.demean(own, im.GATE)
        rows = im.rows_for(im.relative(ex, im.GATE), dose66, *im.ROWS)
        return NullGate(
            name,
            (-1.59, 2461),
            list(rows),
            dose66,
            lambda rr, d, k: im.fit(rr, d, k),
            tuple(im.SHIFTS),
            lambda m, s: hc.surrogates(dose66, m, s),
            w39.SEED,
            10 / 35,
        )
    raise KeyError(name)


GATES = ("W38", "W53", "W54", "W55", "W56", "W57", "W66")


def capture_design(
    call: Callable[[], object], run: bool = True
) -> tuple[np.ndarray, np.ndarray, int]:
    """The (x, y, j) of the last `gatepower.dk_fit` call made by `call` (paneltdrop1, #293).
    With run=False the fit itself is skipped (the tag dose is collinear with market dummies)."""
    seen: list[tuple[np.ndarray, np.ndarray, int]] = []
    orig = gp.dk_fit

    def rec(x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int, j: int) -> Any:
        seen.append((x.copy(), y.copy(), j))
        return orig(x, y, period, lags, j) if run else (math.nan, math.nan)

    gp.dk_fit = rec  # type: ignore[assignment]
    try:
        call()
    finally:
        gp.dk_fit = orig  # type: ignore[assignment]
    return seen[-1]


def fit_stats(
    g: NullGate, dose: Dose, k: int, triples: Sequence[tuple[str, ...]]
) -> DropStats:  # pragma: no cover - needs the cache
    mk = g.markets
    b, t, _ = g.fit(g.rows, dose, k)
    x, y, j = capture_design(lambda: g.fit(g.rows, dose, k))
    xt, _, _ = capture_design(lambda: g.fit(g.rows, tag_dose(dose, mk), k), run=False)
    assert xt.shape[0] == x.shape[0], (xt.shape, x.shape)
    labels = labels_from_codes(xt[:, 0], mk)
    bf, parts = fwl_split(x, y, j, labels)
    assert abs(bf - b) < 1e-8 * max(1.0, abs(b)), (bf, b)

    def tdrop(st: tuple[str, ...]) -> float:
        drop = set(st)
        return g.fit([r for r in g.rows if str(r[0]) not in drop], dose, k)[1]

    t1 = [tdrop(st) for st in drop_sets(mk, 1)]
    t2 = [tdrop(st) for st in drop_sets(mk, 2)]
    t3 = [tdrop(st) for st in triples]
    return drop_stats(t, t1, t2, t3, parts, b)


def gate_report(name: str) -> tuple[list[str], dict[str, Any]]:  # pragma: no cover - cache
    t_start = time.time()
    g = load_gate(name)
    mk = g.markets
    b0, t0, n0 = g.fit(g.rows, g.dose, 0)
    rt, rn = g.record
    ok = abs(t0 - rt) < REPRO_TOL and n0 == rn
    out = [
        "",
        f"## {g.name} ({len(mk)} markets)",
        "",
        f"Reproduction (record t {f(rt)}, rows {rn:,}): **{'yes' if ok else 'NO'}** "
        f"(t {f(t0)}, rows {n0:,}).",
    ]
    summ: dict[str, Any] = {"gate": name, "ok": ok, "t": t0, "n_m": len(mk)}
    if not ok:
        return out + ["", "Not reproduced: no cells run (card)."], summ
    # pool: shifts (k > 0), own surrogates, extra surrogates
    pool: list[tuple[str, Dose, int]] = [(f"k{k}", g.dose, k) for k in g.shifts]
    pool += [(f"own{j}", s, 0) for j, s in enumerate(g.surr(N_OWN, g.own_seed))]
    pool += [(f"x{j}", s, 0) for j, s in enumerate(g.surr(N_EXTRA, SEED))]
    assert all(k > 0 for _, _, k in pool[: len(g.shifts)])
    pts = [g.fit(g.rows, d, k)[1] for _, d, k in pool]
    m_all = matched(pts, t0)
    pick = cap_sample(m_all)
    n_sh = sum(1 for j in m_all if pool[j][0].startswith("k"))
    out += [
        "",
        f"Pool: {len(g.shifts)} shifts (k {g.shifts[0]}..{g.shifts[-1]}), {N_OWN} own surrogates "
        f"(seed {g.own_seed}), {N_EXTRA} extra (seed {SEED}). Window {abs(t0) / FACTOR:.2f} <= |t| "
        f"<= {abs(t0) * FACTOR:.2f}: matched {len(m_all)} ({n_sh} shifts, {len(m_all) - n_sh} "
        f"surrogates); used {len(pick)}"
        + (f" (fixed-seed sample of {CAP})" if len(pick) < len(m_all) else "")
        + ".",
    ]
    triples = triple_sets(mk)
    sampled3 = len(triples) < comb(len(mk), 3)
    true = fit_stats(g, g.dose, 0, triples)
    nulls = [(pool[j][0], fit_stats(g, pool[j][1], pool[j][2], triples)) for j in pick]
    used_sh = sum(1 for lab, _ in nulls if lab.startswith("k"))
    out.append(
        f"Triples: {'fixed-seed sample of' if sampled3 else 'all'} {len(triples)}"
        f" (true fit's exact share in panel-tdrop-1: {100 * g.tdrop3:.1f}%)."
    )
    summ.update(true=true, n_match=len(m_all), n_used=len(pick), used_sh=used_sh)
    if len(pick) < MIN_MATCHED:
        out += ["", f"Too few matched fits ({len(pick)} < {MIN_MATCHED}): no percentile (card)."]
        summ.update(pct=(math.nan, math.nan, math.nan), line=line(math.nan), nulls=nulls)
        return out, summ
    ns = [s for _, s in nulls]

    def col(attr: str) -> list[float]:
        return [float(getattr(s, attr)) for s in ns]

    pct = tuple(pn.percentile(float(getattr(true, a)), col(a)) for a in ("h2", "h3", "fwl"))
    few_rate = 100 * float(np.mean(col("few")))
    one_rate = 100 * float(np.mean(col("single")))
    sh_few = [s.few for lab, s in nulls if lab.startswith("k")]
    su_few = [s.few for lab, s in nulls if not lab.startswith("k")]

    def q(attr: str, scale: float = 100.0) -> str:
        a = np.array(col(attr)) * scale
        return " / ".join(f"{v:.0f}" for v in np.quantile(a, [0.1, 0.5, 0.9]))

    out += [
        "",
        "| | |t| | single halves | rests on <= 2 | h1 | h2 | h3 | largest FWL share |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
        f"| True fit | {abs(true.t):.2f} | {'yes' if true.single else 'no'} | "
        f"{'yes' if true.few else 'no'} | {100 * true.h1:.1f}% | {100 * true.h2:.1f}% | "
        f"{100 * true.h3:.1f}% | {true.fwl_mkt} {true.fwl:+.0f}% |",
        f"| Matched null ({len(ns)}; 10/50/90%) | "
        f"{' / '.join(f'{v:.2f}' for v in np.quantile(np.abs(col('t')), [0.1, 0.5, 0.9]))} | "
        f"{one_rate:.0f}% | {few_rate:.0f}% | {q('h1')}% | {q('h2')}% | {q('h3')}% | "
        f"{q('fwl', 1.0)}% |",
        f"| True fit's percentile | | | | | {pct[0]:.0f} | {pct[1]:.0f} | {pct[2]:.0f} |",
        "",
        f"Rests on <= 2 markets among matched null fits: shifts "
        f"{sum(sh_few)} of {len(sh_few)}, surrogates {sum(su_few)} of {len(su_few)}.",
        "",
        f"Summary (card's rule on h2): **{line(pct[0])}**.",
        "",
        f"Run time {time.time() - t_start:.0f} s.",
    ]
    summ.update(pct=pct, few_rate=few_rate, one_rate=one_rate, line=line(pct[0]), nulls=nulls)
    return out, summ


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    names = [a for a in argv if a in GATES] or list(GATES)
    full = names == list(GATES)
    tag = "-".join(n.lower() for n in names)
    target = RESULTS / ("lomo-null-1.md" if full else f"lomo-null-1-{tag}.md")
    out = [
        f"# lomo-null-1, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Card: `research/cards/lomo-null-1.md`. Null pool: the gate's own earlier-dose shifts "
        "(k > 0 only) and IAAFT / shared-phase surrogate doses; no real-aligned fit. Halving "
        "against each fit's own t (s x t_drop <= |t| / 2). h1/h2/h3: share of single / pair / "
        "triple drops that halve. Percentile: share of matched null fits strictly below the true "
        "value, ties half.",
    ]
    sums = []
    for nm in names:
        lines, s = gate_report(nm)
        out += lines
        sums.append(s)
        RESULTS.mkdir(exist_ok=True)
        target.write_text("\n".join(out) + "\n")
        print(nm, "done", flush=True)
    out += [
        "",
        "## Summary across gates",
        "",
        "| Gate | true t | matched (used; shifts) | true rests on <= 2 | null rate rests on <= 2 "
        "| true h2 | pct h2 | pct h3 | pct FWL max | line |",
        "|---|---:|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for s in sums:
        if not s["ok"]:
            out.append(f"| {s['gate']} | not reproduced | | | | | | | | |")
            continue
        tr: DropStats = s["true"]
        p = s["pct"]
        rate = s.get("few_rate", math.nan)
        out.append(
            f"| {s['gate']} | {f(s['t'])} | {s['n_match']} ({s['n_used']}; {s['used_sh']}) | "
            f"{'yes' if tr.few else 'no'} | {rate:.0f}% | {100 * tr.h2:.1f}% | "
            + " | ".join("n/a" if math.isnan(v) else f"{v:.0f}" for v in p)
            + f" | {s['line']} |"
        )
    target.write_text("\n".join(out) + "\n")
    print("\n".join(out[-len(sums) - 4 :]))


if __name__ == "__main__":
    main(sys.argv[1:])
