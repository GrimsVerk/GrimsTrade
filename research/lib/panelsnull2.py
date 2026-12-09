"""Lane panel-snull-2 (research/cards/panel-snull-2.md; card pushed before any number).

Descriptive only, no gate, no re-scoring: panel-dk-size-1's shared-phase (S) null of each gate's
own dose (`paneldksize1.shared_phase`, 1,000 draws) on the older panel gates W38, W39, W41,
W41n, W50 and W63. Per draw the gate's own fit is called with the null dose (rows, controls,
dummies, DK lags all the gate's), at k = 0 and at each of the gate's own shifts; for W50 also on
40 surrogates of the null dose from its gating generator (`patentgate1.surrogates`). The
false-pass rates use `paneldksize1.rule_rates` (imported).

W38 comes from `lomonull1.load_gate`; the others from small loaders that call the gates' own
modules as `paneltdrop1.load_gate` does but keep the dose an argument of the fit. The records
(t, rows) are `paneltdrop1.load_gate`'s. No download: cached files only; they are untrusted
downloads, so run with `python -I`.

    uv run python -I research/lib/panelsnull2.py real           # reproduction (before nulls)
    uv run python -I research/lib/panelsnull2.py run W38 1000   # draws -> cache npz
    uv run python -I research/lib/panelsnull2.py report         # -> results/panel-snull-2.md
"""

from __future__ import annotations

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
import paneldksize1 as pdk  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 1442
BATCH = 25
N_SURR = 40
REPRO_TOL = 0.006
LEAK_CORR = 0.95
GATES = ("W38", "W39", "W41", "W41n", "W50", "W63")

Dose = Mapping[str, Mapping[int, float]]
Fit = tuple[float, float, int]


# ------------------------------------------------------------------ pure helpers


def dose_grid(dose: Dose) -> tuple[list[str], int, np.ndarray, np.ndarray]:
    """(markets sorted, first period p0, grid (G, M) with NaN where undefined, mask (G, M)) over
    the first to last defined period of any market (markets with no period are kept, empty)."""
    markets = sorted(dose)
    pers = [p for s in dose.values() for p in s]
    p0, p1 = min(pers), max(pers)
    grid = np.full((p1 - p0 + 1, len(markets)), np.nan)
    for j, c in enumerate(markets):
        for p, v in dose[c].items():
            grid[p - p0, j] = v
    return markets, p0, grid, ~np.isnan(grid)


def grid_doses(markets: Sequence[str], p0: int, x: np.ndarray, mask: np.ndarray) -> list[Dose]:
    """One dose dict per draw from x (G, M, S), defined where mask is True."""
    out: list[Dose] = []
    idx = [np.flatnonzero(mask[:, j]) for j in range(len(markets))]
    for s in range(x.shape[2]):
        out.append(
            {c: {int(g) + p0: float(x[g, j, s]) for g in idx[j]} for j, c in enumerate(markets)}
        )
    return out


def pooled_corr(x: np.ndarray, grid: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Per draw: pooled within-market correlation of the null dose x (G, M, S) with the real
    grid over every defined period (each market demeaned over its own periods)."""
    num = np.zeros(x.shape[2])
    sx = np.zeros(x.shape[2])
    sr = 0.0
    for j in range(grid.shape[1]):
        mk = mask[:, j]
        if mk.sum() < 2:
            continue
        r = grid[mk, j] - grid[mk, j].mean()
        v = x[mk, j, :] - x[mk, j, :].mean(axis=0)
        num += r @ v
        sx += (v * v).sum(axis=0)
        sr += float(r @ r)
    out: np.ndarray = num / np.sqrt(sx * sr)
    return out


def rates(
    b: np.ndarray,
    t: np.ndarray,
    shift_t: np.ndarray,
    surr_t: np.ndarray | None,
    rank_need: int,
    sign: int,
) -> dict[str, float]:
    """False-pass shares (%) on side `sign`: t-only, t + shifted rank, and the rule (also the
    gating surrogate rank <= 2 where there is a family; else the rule is t + shifted), via
    `paneldksize1.rule_rates` (a NaN placebo never counts as beyond, so an all-NaN family
    always ranks 1)."""
    st = surr_t if surr_t is not None else np.full((len(t), 1), np.nan)
    r = pdk.rule_rates(pdk.Draws(b, t, shift_t, st), rank_need, sign)
    return {"t": r["t"], "shift": r["shift"], "rule": r["both"]}


def percentile_below(t_true: float, ts: np.ndarray) -> float:
    """Share (%) of null t strictly below the true t (#284's 'real t percentile')."""
    return 100.0 * float((ts < t_true).mean())


def reading(p2: float) -> str:
    """The card's size line on P(|t| >= 2) in % (no SE band; see `vs_line`)."""
    if p2 >= 20:
        return "badly oversized"
    if p2 >= 10:
        return "oversized"
    return "near nominal"


def mc_se(p: float, n: int) -> float:
    """Monte Carlo SE (percentage points) of a rate p (%) over n draws."""
    q = p / 100
    return 100 * math.sqrt(max(q * (1 - q), 0.0) / n)


def vs_line(rate: float, line: float, n: int) -> str:
    """'over' / 'under' / 'at the line' (within one Monte Carlo SE at the line's rate)."""
    if abs(rate - line) < mc_se(line, n):
        return "at the line"
    return "over" if rate > line else "under"


# ------------------------------------------------------------------ gates (need the cache)


@dataclass
class SGate:
    name: str
    record: tuple[float, int]
    rows: list[Any]
    dose: Dose
    fit: Callable[[Sequence[Any], Dose, int], Fit]
    shifts: tuple[int, ...]
    sign: int  # predicted side
    rank_need: int  # shifted rank needed (strictly beyond on the predicted side)
    demeaned: bool  # the gate's dose is demeaned across markets by period
    surr: Callable[[Dose, int, int], list[Dose]] | None  # gating family: (dose, m, seed)
    left_out: str


def load_gate(name: str) -> SGate:  # pragma: no cover - needs the cache
    import paneltdrop1 as pt

    rec = pt.load_gate(name).record
    if name == "W38":
        import lomonull1 as ln

        g = ln.load_gate("W38")
        return SGate(name, rec, g.rows, g.dose, g.fit, g.shifts, -1, 2, False, None,
                     "both halves b < 0, no-suspect b < 0, bootstrap p")  # fmt: skip
    if name == "W39":
        import jstgates1 as jg

        jst = jg.load_jst()
        y = jg.excess(jst["eq_tr"], jst["bill_rate"])
        hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
        dp, cr = jst["eq_dp"], jst["crisisJST"]
        _, w39 = jg.gates(jst)
        z = jg.bank_dose(jst)
        rows = jg.base_rows(w39.countries, w39.years, y, z, dp, cr, hyper)
        des = jg.Design(rows, dp, cr)

        def fj(rr: Sequence[Any], zz: Dose, k: int) -> Fit:
            r = jg.stat(des, y, zz, k, rows=rr)  # type: ignore[arg-type]
            return r.b, r.t, r.n

        return SGate(name, rec, list(rows), z, fj, tuple(w39.shifts), -1, 2, False, None,
                     "both halves b < 0, no-suspect b < 0, bootstrap p")  # fmt: skip
    if name == "W41":
        import wide25 as w25

        cabs = w25.load_cabs()
        dose = w25.dose_months(w25.events(cabs), w25.first_start(cabs), list(w25.DOSED))
        spec = w25.Spec()
        rows = w25.base_rows(w25.excess(w25.load_rets(0)), dose, spec)
        return SGate(name, rec, list(rows), dose,
                     lambda rr, d, k: w25.fit(rr, d, spec, k),  # type: ignore[arg-type]
                     tuple(w25.SHIFTS), +1, 2, False, None, "none")  # fmt: skip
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

        def fn(rr: Sequence[Any], zz: Dose, k: int) -> Fit:
            r = wn.fit(d, zz, rr, k)  # type: ignore[arg-type]
            return r.b, r.t, r.n

        return SGate(name, rec, list(rows), z, fn, tuple(wn.SHIFTS), -1, 2, False, None,
                     "bootstrap p, both halves b < 0")  # fmt: skip
    if name == "W50":
        import patentgate1 as pg
        from wide25 import excess

        dose = pg.demean(pg.growth(pg.load_counts()))
        spec = pg.Spec()
        rows = pg.base_rows(excess(pg.load_rets(0)), dose, spec)
        return SGate(name, rec, list(rows), dose,
                     lambda rr, d, k: pg.fit(rr, d, spec, k),  # type: ignore[arg-type]
                     tuple(pg.SHIFTS), +1, 1, True,
                     lambda d, m, s: pg.surrogates(d, m, s),  # type: ignore[arg-type]
                     "none")  # fmt: skip
    if name == "W63":
        import inflmemxc1 as im

        cpi, ex, _, _ = im.load()
        alpha = {c: im.country_stats(cpi[c], "dfa") for c in im.WITH_US}
        own = {c: im.detrend(alpha[c]) for c in im.WITH_US}
        dose = im.demean(own, im.GATE)
        rows = im.rows_for(im.relative(ex, im.GATE), dose, *im.ROWS)
        return SGate(name, rec, list(rows), dose,
                     lambda rr, d, k: im.fit(rr, d, k),
                     tuple(im.SHIFTS), +1, 2, True, None, "none")  # fmt: skip
    raise KeyError(name)


def rank_beyond(t: float, others: Sequence[float], sign: int) -> int:
    """1 + placebos strictly beyond t on the predicted side (NaN ignored)."""
    return 1 + sum((o < t) if sign < 0 else (o > t) for o in others if not math.isnan(o))


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    d = hc.cache() / "panel-snull-2"
    d.mkdir(parents=True, exist_ok=True)
    return d


def real_report() -> str:  # pragma: no cover - needs the cache
    lines = [
        f"# panel-snull-2: reproduction (before any null), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Record (t, rows) from `paneltdrop1.load_gate`. Shifted rank: 1 + shifts strictly beyond "
        "the true t on the predicted side. Pooled acf1: within-market lag-1 autocorrelation of "
        "the dose over all its defined periods, not only the gate rows (so it can differ from a "
        "record's acf on gate rows: W63 0.722 here, 0.694 on its rows). Period means: largest "
        "abs mean of the dose across markets by period (about 0 = demeaned by period).",
        "",
        "| Gate | record t / rows | rebuilt b | rebuilt t | rows | reproduces | shifted rank | "
        "gating surrogate rank | markets in dose (rows) | periods | pooled acf1 | max abs period "
        "mean | S demeaned |",
        "|---|---|---:|---:|---:|---|---|---|---|---:|---:|---:|---|",
    ]
    for name in GATES:
        g = load_gate(name)
        b, t, n = g.fit(g.rows, g.dose, 0)
        ok = abs(t - g.record[0]) < REPRO_TOL and n == g.record[1]
        sh = [g.fit(g.rows, g.dose, k)[1] for k in g.shifts]
        rk = rank_beyond(t, sh, g.sign)
        srk = "n/a"
        if g.surr is not None:
            import patentgate1 as pg

            st = [g.fit(g.rows, s, 0)[1] for s in g.surr(g.dose, N_SURR, pg.SEED)]
            srk = f"{rank_beyond(t, st, g.sign)} of {N_SURR + 1}"
        mk, _, grid, mask = dose_grid(g.dose)
        acf = float(pdk.pooled_acf(grid[:, :, None], mask, 1)[0])
        with np.errstate(invalid="ignore"):
            pm = np.nanmean(np.where(mask, grid, np.nan), axis=1)
        nrm = len({str(r[0]) for r in g.rows})
        lines.append(
            f"| {name} | {g.record[0]:+.2f} / {g.record[1]:,} | {b:+.4f} | {t:+.4f} | {n:,} | "
            f"**{'yes' if ok else 'NO'}** | {rk} of {len(g.shifts) + 1} | {srk} | {len(mk)} "
            f"({nrm}) | {grid.shape[0]} | {acf:+.3f} | {float(np.nanmax(np.abs(pm))):.2e} | "
            f"{'yes' if g.demeaned else 'no'} |"
        )
    return "\n".join(lines) + "\n"


def run(name: str, sims: int) -> None:  # pragma: no cover - needs the cache
    g = load_gate(name)
    b0, t0, n0 = g.fit(g.rows, g.dose, 0)
    if not (abs(t0 - g.record[0]) < REPRO_TOL and n0 == g.record[1]):
        print(f"{name}: does not reproduce (t {t0:+.4f}, rows {n0}): no null (card)")
        return
    mk, p0, grid, mask = dose_grid(g.dose)
    gi = GATES.index(name)
    rng_d = np.random.default_rng([SEED, gi, 1])
    rng_s = np.random.default_rng([SEED, gi, 1, 99])
    bs, ts, shs, sus, cors, ns = [], [], [], [], [], []
    t_start = time.time()
    for a in range(0, sims, BATCH):
        s = min(BATCH, sims - a)
        x = pdk.shared_phase(rng_d, grid, mask, s, demeaned=g.demeaned)
        cors.append(pooled_corr(x, grid, mask))
        for dz in grid_doses(mk, p0, x, mask):
            b, t, n = g.fit(g.rows, dz, 0)
            bs.append(b)
            ts.append(t)
            ns.append(n)
            shs.append([g.fit(g.rows, dz, k)[1] for k in g.shifts])
            if g.surr is not None:
                seed = int(rng_s.integers(2**31))
                sus.append([g.fit(g.rows, sd, 0)[1] for sd in g.surr(dz, N_SURR, seed)])
        print(f"{name} {a + s}/{sims} {time.time() - t_start:.0f}s", flush=True)
    np.savez(
        cache_dir() / f"{name}-S.npz",
        b=np.array(bs),
        t=np.array(ts),
        n=np.array(ns),
        shift_t=np.array(shs),
        surr_t=np.array(sus) if sus else np.zeros((0, 0)),
        corr=np.concatenate(cors),
    )


def report() -> str:  # pragma: no cover - needs the cache
    lines = [f"# panel-snull-2: S null draws, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    head_a = [
        "## (a)-(c): the DK t's size under S, the S null's 95% abs t, the true t's percentile",
        "",
        "| Gate | draws | rows per draw | true t | P(abs t >= 2) (SE) | P(t <= -2) / P(t >= 2) | "
        "SD t | mean t | S 95% abs t | true t pct in S | true abs t above S 95%? | reading |",
        "|---|---:|---|---:|---|---|---:|---:|---:|---:|---|---|",
    ]
    head_b = [
        "## (d): false passes (%) of the gate's dose-side rule",
        "",
        "| Gate | predicted side | t-only | t + shifted | rule (SE) | rule vs 5.9% | "
        "mirror: t-only / t + shifted / rule | conditions left out |",
        "|---|---|---:|---:|---|---|---|---|",
    ]
    head_c = [
        "## Leak check: pooled correlation of each S dose with the real dose",
        "",
        "| Gate | median | 1% / 99% | min / max | draws >= 0.95 |",
        "|---|---:|---|---|---:|",
    ]
    ra: list[str] = []
    rb: list[str] = []
    rc: list[str] = []
    for name in GATES:
        path = cache_dir() / f"{name}-S.npz"
        if not path.exists():
            ra.append(f"| {name} | not run | | | | | | | | | | |")
            continue
        g = load_gate(name)
        _, t0, n0 = g.fit(g.rows, g.dose, 0)
        z = np.load(p8_guard(path))
        b, t, sh = z["b"], z["t"], z["shift_t"]
        su = z["surr_t"] if z["surr_t"].size else None
        n = len(t)
        at = np.abs(t)
        p2 = 100 * float((at >= 2).mean())
        crit = float(np.quantile(at, 0.95))
        nr = sorted(set(z["n"].tolist()))
        rows_txt = f"{nr[0]:,}" + ("" if len(nr) == 1 else f"-{nr[-1]:,}")
        ra.append(
            f"| {name} | {n} | {rows_txt} (real {n0:,}) | {t0:+.2f} | {p2:.1f} "
            f"({mc_se(p2, n):.1f}) | {100 * float((t <= -2).mean()):.1f} / "
            f"{100 * float((t >= 2).mean()):.1f} | {t.std(ddof=1):.2f} | {t.mean():+.2f} | "
            f"{crit:.2f} | {percentile_below(t0, t):.1f} | "
            f"{'yes' if abs(t0) > crit else 'no'} | {reading(p2)} |"
        )
        lo = rates(b, t, sh, su, g.rank_need, g.sign)
        hi = rates(b, t, sh, su, g.rank_need, -g.sign)
        side = "b < 0" if g.sign < 0 else "b > 0"
        rb.append(
            f"| {name} | {side} | {lo['t']:.1f} | {lo['shift']:.1f} | {lo['rule']:.1f} "
            f"({mc_se(lo['rule'], n):.1f}) | {vs_line(lo['rule'], 5.9, n)} | {hi['t']:.1f} / "
            f"{hi['shift']:.1f} / {hi['rule']:.1f} | {g.left_out} |"
        )
        c = z["corr"]
        nl = int((c >= LEAK_CORR).sum())
        rc.append(
            f"| {name} | {np.median(c):+.2f} | {np.quantile(c, 0.01):+.2f} / "
            f"{np.quantile(c, 0.99):+.2f} | {c.min():+.2f} / {c.max():+.2f} | {nl} |"
        )
        if nl:
            k = c < LEAK_CORR
            lk = rates(b[k], t[k], sh[k], su[k] if su is not None else None, g.rank_need, g.sign)
            rc.append(
                f"| {name} without them | P(abs t >= 2) {100 * float((at[k] >= 2).mean()):.1f} "
                f"| rule {lk['rule']:.1f} | | |"
            )
    lines += head_a + ra + [""] + head_b + rb + [""] + head_c + rc
    lines += [
        "",
        "S: `paneldksize1.shared_phase`, 1,000 draws, demeaned by period only for W50 and W63 "
        "(as their doses). 'true t pct in S': share of S t below the true t. Rule: t past 2 and "
        "b on the side, shifted rank (strictly beyond, on that side) within the gate's need "
        "(W50 1 of 13, others <= 2), and for W50 rank <= 2 of 41 among 40 `patentgate1` IAAFT "
        "surrogates of the null dose; 'conditions left out' make the rule rate an upper bound. "
        "Monte Carlo SE at 1,000 draws. Descriptive only: none of these gates is re-scored.",
    ]
    return "\n".join(lines) + "\n"


def posthoc_w38() -> str:  # pragma: no cover - needs the cache
    """Post hoc (after the card's run; not carded): W38's full rule on the same S draws, with the
    three conditions the card left out (both halves b < 0, no-suspect-years b < 0, returns-side
    AR bootstrap p <= 0.05 from `jstgates1.bootstrap`, 199 paths, run on the null dose), computed
    only for draws that already pass t + shifted rank."""
    import jstgates1 as jg

    g = load_gate("W38")
    jst = jg.load_jst()
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
    w38, _ = jg.gates(jst)
    des = jg.Design(list(g.rows), jst["eq_dp"], None)
    z = np.load(p8_guard(cache_dir() / "W38-S.npz"))
    mk, p0, grid, mask = dose_grid(g.dose)
    rng_d = np.random.default_rng([SEED, 0, 1])
    n = len(z["t"])
    doses: list[Dose] = []
    for a in range(0, n, BATCH):
        doses += grid_doses(
            mk, p0, pdk.shared_phase(rng_d, grid, mask, min(BATCH, n - a), demeaned=False), mask
        )
    tcheck = np.array([g.fit(g.rows, d, 0)[1] for d in doses])
    assert np.allclose(tcheck, z["t"], atol=1e-12), "regenerated draws differ from the run"
    counts = {"t+shift": 0, "+halves": 0, "+no-suspect": 0, "+bootstrap": 0}
    for j, d in enumerate(doses):
        t, b = z["t"][j], z["b"][j]
        if not (t <= -2 and b < 0 and rank_beyond(t, z["shift_t"][j].tolist(), -1) <= 2):
            continue
        counts["t+shift"] += 1
        hv = [g.fit([r for r in g.rows if r[1] in set(h)], d, 0)[0] for h in w38.halves]
        if not all(v < 0 for v in hv):
            continue
        counts["+halves"] += 1
        if not g.fit([r for r in g.rows if not jg.suspect(*r)], d, 0)[0] < 0:
            continue
        counts["+no-suspect"] += 1
        boot = jg.bootstrap(des, y, d, w38.countries, *w38.span, hyper, SEED * 1000 + j)  # type: ignore[arg-type]
        bp = (1 + sum(v <= t for v in boot)) / (len(boot) + 1)
        if bp <= 0.05:
            counts["+bootstrap"] += 1
    out = [
        f"# panel-snull-2: post hoc W38 full rule, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Post hoc (after the card's run; not carded): the same 1,000 S draws of W38 (regenerated "
        "from the run's seed; t's equal to the stored ones), predicted side b < 0. Conditions "
        "added in W38's own order (`jstgates1.verdict`): both halves (1904-1913; 1920-1938 and "
        "1947) b < 0, rows outside suspect years b < 0, returns-side AR bootstrap p <= 0.05 "
        "(`jstgates1.bootstrap` on the null dose, 199 paths, seed 1442000 + draw).",
        "",
        "| condition (cumulative) | draws | share |",
        "|---|---:|---:|",
    ]
    for k, v in counts.items():
        out.append(f"| {k} | {v} | {100 * v / n:.1f}% (SE {mc_se(100 * v / n, n):.1f}) |")
    return "\n".join(out) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "real":
        txt = real_report()
        (RESULTS / "panel-snull-2-real.md").write_text(txt)
        print(txt)
    elif argv[0] == "run":
        run(argv[1], int(argv[2]) if len(argv) > 2 else 1000)
    elif argv[0] == "posthoc":
        txt = posthoc_w38()
        (RESULTS / "panel-snull-2-posthoc.md").write_text(txt)
        print(txt)
    elif argv[0] == "report":
        txt = report()
        (RESULTS / "panel-snull-2.md").write_text(txt)
        print(txt)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
