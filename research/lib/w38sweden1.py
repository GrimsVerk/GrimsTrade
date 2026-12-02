"""w38-sweden-1: is Sweden's weight in W38's true slope in the dose or in the outcome?

Card: research/cards/w38-sweden-1.md (descriptive only; no verdict changes).

    uv run python -I research/lib/w38sweden1.py

W38 (jst-gates-1) is rebuilt with its own loader and fit (`jstgates1`, imported, not edited); the
FWL split and design capture come from `paneltdrop1`, IAAFT from `gatenull6.iaaft_batch`, the
smoothing screen from `smoothscreen1`. Cells: (a) Sweden's dose by 200 IAAFT surrogates of
itself, (b) Sweden's return series by 200 of its own (b' outcome only, shown), (c1) a data look at
JST `rconsbarro`, (c2) Sweden's FWL contribution by year, (d) the exact anatomy of Sweden's
contribution. Writes research/results/w38-sweden-1.md (statistics only; JST R6 is CC BY-NC-SA).
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

OUT = HERE.parent / "results" / "w38-sweden-1.md"
WHO = "SWE"
N_DRAWS = 200
SEED_DOSE = 3801
SEED_OUT = 3802
DOSE_SPAN = (1880, 1946)
OUT_SPAN = (1871, 1947)
RECORD = (-1.88, 355, 0.51)  # t, rows, Sweden's FWL share (panel-tdrop-1)
REPRO_T = 0.006
REPRO_SHARE = 0.01
P_LINE = 0.75
JUMP_K = 4.0
FEW_YEARS = 0.50
SCREEN_OTHERS_MAX = 3

Panel = dict[str, dict[int, float]]


# ------------------------------------------------------------------ pure statistics


def below_half(contrib: Sequence[float], b_true: float, s_true: float) -> float:
    """Share of draws whose contribution, as a share of the TRUE b, is below s_true / 2 (a sign
    cross counts; NaN draws count as not below)."""
    if not contrib:
        return math.nan
    line = s_true / 2
    return sum(1 for c in contrib if math.isfinite(c) and c / b_true < line) / len(contrib)


def reading(p_a: float, p_b: float, line: float = P_LINE) -> str:
    """The card's four-way line from the two below-half shares."""
    a, b = p_a >= line, p_b >= line
    if a and not b:
        return "dose-driven"
    if b and not a:
        return "outcome-driven"
    if a and b:
        return "joint (alignment)"
    return "leverage"


def fwl_resid(x: np.ndarray, y: np.ndarray, j: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(x~, y~, ok) of column j and y residualised on the other columns, as
    `paneltdrop1.fwl_split` does (NaN rows and all-zero columns dropped); ok marks kept rows."""
    ok = ~(np.isnan(x).any(axis=1) | np.isnan(y))
    xa, ya = x[ok], y[ok]
    keep = xa.any(axis=0)
    keep[j] = True
    jj = int(keep[:j].sum())
    xk = xa[:, keep]
    xj = xk[:, jj]
    z = np.delete(xk, jj, axis=1)
    both = np.column_stack([xj, ya])
    if z.shape[1]:
        both = both - z @ np.linalg.lstsq(z, both, rcond=None)[0]
    return both[:, 0], both[:, 1], ok


@dataclass(frozen=True)
class Anatomy:
    share: float  # c_who / b
    rows: int
    rows_mean: float
    sx_ratio: float  # Sx_who / mean Sx
    sy_ratio: float
    r_who: float
    r_typ: float
    terms: dict[str, float]  # co-movement, dose leverage, outcome leverage (log terms)
    source: str


def anatomy(xr: np.ndarray, yr: np.ndarray, labels: Sequence[str], who: str) -> Anatomy:
    """Exact split ln(c_who / c_typ) = ln(r_who / r_typ) + 0.5 ln(Sx ratio) + 0.5 ln(Sy ratio)
    against the mean country (card cell d). Terms are NaN when r_who or r_typ lacks b's sign."""
    lab = np.asarray(labels)
    den = float(xr @ xr)
    b = float(xr @ yr) / den
    groups = list(dict.fromkeys(lab.tolist()))
    sx = {g: float(xr[lab == g] @ xr[lab == g]) for g in groups}
    sy = {g: float(yr[lab == g] @ yr[lab == g]) for g in groups}
    cg = {g: float(xr[lab == g] @ yr[lab == g]) / den for g in groups}
    n = len(groups)
    sx_t, sy_t = float(np.mean(list(sx.values()))), float(np.mean(list(sy.values())))
    c_typ = b / n
    r_typ = c_typ * den / math.sqrt(sx_t * sy_t)
    r_who = cg[who] * den / math.sqrt(sx[who] * sy[who])
    s = math.copysign(1.0, b)
    if s * r_who > 0 and s * r_typ > 0:
        terms = {
            "co-movement": math.log(r_who / r_typ),
            "dose leverage": 0.5 * math.log(sx[who] / sx_t),
            "outcome leverage": 0.5 * math.log(sy[who] / sy_t),
        }
        source = main_source(terms)
    else:
        terms = {k: math.nan for k in ("co-movement", "dose leverage", "outcome leverage")}
        source = "undefined (sign)"
    cnt = {g: int((lab == g).sum()) for g in groups}
    return Anatomy(
        cg[who] / b,
        cnt[who],
        float(np.mean(list(cnt.values()))),
        sx[who] / sx_t,
        sy[who] / sy_t,
        r_who,
        r_typ,
        terms,
        source,
    )


def main_source(terms: dict[str, float]) -> str:
    """The largest log term; "mixed" when it is under half the sum of the positive terms."""
    pos = sum(v for v in terms.values() if v > 0)
    k, v = max(terms.items(), key=lambda kv: kv[1])
    if v <= 0:
        return "none (Sweden at or below the mean country on every term)"
    return k if v >= 0.5 * pos else f"mixed (largest: {k})"


def top_share(parts: dict[int, float], sign: float, k: int) -> float:
    """Share of sum(parts) carried by its k largest parts in the direction `sign`."""
    tot = sum(parts.values())
    if tot == 0:
        return math.nan
    top = sorted(parts.values(), key=lambda v: -sign * v)[:k]
    return sum(top) / tot


def jumps(changes: dict[int, float], k: float = JUMP_K) -> tuple[float, list[int]]:
    """(robust SD, years with |change| > k x robust SD); robust SD = 1.4826 x MAD (card)."""
    v = np.array(list(changes.values()))
    sd = 1.4826 * float(np.median(np.abs(v - np.median(v))))
    return sd, sorted(t for t, c in changes.items() if abs(c) > k * sd)


def q3(a: Sequence[float]) -> tuple[float, float, float]:
    x = np.array([v for v in a if math.isfinite(v)])
    return (
        float(np.quantile(x, 0.05)),
        float(np.quantile(x, 0.5)),
        float(np.quantile(x, 0.95)),
    )


def f(v: float, d: int = 2) -> str:
    return "nan" if not math.isfinite(v) else f"{v:+.{d}f}"


def pct(v: float, d: int = 0) -> str:
    return "nan" if not math.isfinite(v) else f"{100 * v:.{d}f}%"


# ------------------------------------------------------------------ W38 (needs the cache)


@dataclass
class W38:
    jst: dict[str, Panel]
    y: Panel
    z: Panel
    des: Any
    rows: list[tuple[str, int]]
    countries: list[str]


def load() -> W38:  # pragma: no cover - needs the cache
    import jstgates1 as jg

    jst = jg.load_jst()
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
    dp = jst["eq_dp"]
    w38, _ = jg.gates(jst)
    z = jg.cons_dose(jst)
    rows = jg.base_rows(w38.countries, w38.years, y, z, dp, None, hyper)
    return W38(jst, y, z, jg.Design(rows, dp, None), rows, list(w38.countries))


@dataclass(frozen=True)
class Draw:
    b: float
    t: float
    n: int
    c: float  # Sweden's FWL contribution


def fit_draw(
    w: W38, z: Panel, y: Panel, out_y: Panel | None = None, rows: Sequence[Any] | None = None
) -> tuple[Draw, np.ndarray, np.ndarray, list[tuple[str, int]]]:  # pragma: no cover - cache
    """W38's fit on (z, y, out_y), its FWL residuals and the row keys in the fit's order."""
    import jstgates1 as jg
    import paneltdrop1 as pt

    oy = out_y if out_y is not None else y
    rr = list(rows if rows is not None else w.rows)
    keys = [(i, t1) for i, t1 in rr if t1 - 1 in z.get(i, {}) and t1 in oy.get(i, {})]
    res: list[Any] = []
    x, yy, j = pt.capture_design(lambda: res.append(jg.stat(w.des, y, z, rows=rr, out_y=out_y)))
    fit = res[0]
    xr, yr, ok = fwl_resid(x, yy, j)
    if not ok.all() or len(keys) != len(x):
        raise RuntimeError("row bookkeeping mismatch")
    lab = np.array([i for i, _ in keys])
    c = float(xr[lab == WHO] @ yr[lab == WHO]) / float(xr @ xr)
    return Draw(fit.b, fit.t, fit.n, c), xr, yr, keys


def iaaft_series(s: dict[int, float], span: tuple[int, int], m: int, seed: int) -> list[dict]:
    import gatenull6 as g6

    yrs = list(range(span[0], span[1] + 1))
    x = np.array([s[t] for t in yrs])[:, None]
    sur, _ = g6.iaaft_batch(np.random.default_rng(seed), x, m)
    return [{t: float(sur[k, 0, d]) for k, t in enumerate(yrs)} for d in range(m)]


def family_lines(
    name: str, draws: Sequence[Draw], true: Draw, s_true: float
) -> tuple[list[str], float]:
    ts = [d.t for d in draws]
    sh_true = [d.c / true.b for d in draws]
    sh_own = [d.c / d.b for d in draws]
    p = below_half([d.c for d in draws], true.b, s_true)
    q = q3(ts)
    qs = q3(sh_true)
    qo = q3(sh_own)
    rows = sorted({d.n for d in draws})
    lines = [
        f"| {name} | {len(draws)} | {f(q[0])} / {f(q[1])} / {f(q[2])} | "
        f"{f(min(ts))} / {f(max(ts))} | {pct(np.mean([t <= true.t for t in ts]))} | "
        f"{pct(np.mean([t <= true.t / 2 for t in ts]))} | "
        f"{pct(qs[0])} / {pct(qs[1])} / {pct(qs[2])} | {pct(qo[0])} / {pct(qo[1])} / "
        f"{pct(qo[2])} | **{pct(p, 1)}** | {', '.join(map(str, rows))} |"
    ]
    return lines, p


def run() -> list[str]:  # pragma: no cover - needs the cache
    import smoothscreen1 as ss

    t0 = time.time()
    w = load()
    true, xr, yr, keys = fit_draw(w, w.z, w.y)
    lab = [i for i, _ in keys]
    s_true = true.c / true.b
    repro = (
        abs(true.t - RECORD[0]) <= REPRO_T
        and true.n == RECORD[1]
        and abs(s_true - RECORD[2]) <= REPRO_SHARE
    )
    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    L = [
        "# w38-sweden-1 results: Sweden's weight in W38's true slope (descriptive)\n",
        f"Card: `research/cards/w38-sweden-1.md`. Generated by `research/lib/w38sweden1.py` "
        f"({stamp}). Statistics only (JST R6, CC BY-NC-SA 4.0; Jorda, Schularick and Taylor "
        "2017). Descriptive: no verdict changes (W38 stays failed).\n",
        f"Reproduction: t {true.t:+.3f} (record {RECORD[0]:+.2f}), rows {true.n} "
        f"({RECORD[1]}), Sweden's FWL share {100 * s_true:.1f}% ({100 * RECORD[2]:.0f}%), "
        f"b {true.b:+.5f}: **{'reproduced' if repro else 'NOT reproduced: no cell run'}**.\n",
    ]
    if not repro:
        return L
    # (a) and (b)
    sa = iaaft_series(w.z[WHO], DOSE_SPAN, N_DRAWS, SEED_DOSE)
    da = [fit_draw(w, {**w.z, WHO: s}, w.y)[0] for s in sa]
    yb = []
    for s in iaaft_series(w.y[WHO], OUT_SPAN, N_DRAWS, SEED_OUT):
        yb.append({**w.y, WHO: {**w.y[WHO], **s}})
    db = [fit_draw(w, w.z, yy)[0] for yy in yb]
    dbo = [fit_draw(w, w.z, w.y, out_y=yy)[0] for yy in yb]
    la, p_a = family_lines("(a) Sweden's dose by IAAFT (seed 3801)", da, true, s_true)
    lb, p_b = family_lines("(b) Sweden's returns by IAAFT (seed 3802)", db, true, s_true)
    lbo, p_bo = family_lines("(b') same draws, outcome only (shown)", dbo, true, s_true)
    line = reading(p_a, p_b)
    L += [
        "## (a) and (b): Sweden's dose or returns by their own surrogates\n",
        f"True: t {true.t:+.2f}, b {true.b:+.5f}, Sweden c {true.c:+.5f} = "
        f"{100 * s_true:.1f}% of b; half line {100 * s_true / 2:.1f}% of the true b.\n",
        "| Family | draws | t 5/50/95% | t min / max | t <= true t | t <= true t / 2 "
        "(not halved) | Sweden c / true b, 5/50/95% | Sweden c / own b, 5/50/95% (shown) | "
        "below half (p) | rows |",
        "|---|---:|---|---|---:|---:|---|---|---:|---|",
        *la,
        *lb,
        *lbo,
        "",
        f"**Card's line: p_a {pct(p_a, 1)}, p_b {pct(p_b, 1)}: {line}.** "
        f"(b') p {pct(p_bo, 1)} (shown, not read).\n",
    ]
    # (d) anatomy
    an = anatomy(xr, yr, lab, WHO)
    L += [
        "## (d) Anatomy of Sweden's contribution (exact)\n",
        f"Sweden: share of b {pct(an.share, 1)}; rows {an.rows} (mean country "
        f"{an.rows_mean:.1f}); Sx / mean {an.sx_ratio:.2f}; Sy / mean {an.sy_ratio:.2f}; "
        f"r {an.r_who:+.3f} (mean-country r {an.r_typ:+.3f}).\n",
        "| term | log value | share of the sum of positive terms |",
        "|---|---:|---:|",
    ]
    pos = sum(v for v in an.terms.values() if v > 0)
    for k, v in an.terms.items():
        L.append(f"| {k} | {f(v, 3)} | {pct(v / pos) if v > 0 else '-'} |")
    tot = sum(an.terms.values())
    L += [
        f"| sum = ln(c_SWE / c_typ) | {f(tot, 3)} | (c_SWE / c_typ = {math.exp(tot):.2f}) |",
        "",
        f"**Main source (card): {an.source}.**\n",
    ]
    # per-country table
    labs = np.asarray(lab)
    den = float(xr @ xr)
    rows_c = []
    for g in w.countries:
        m = labs == g
        if not m.any():
            continue
        sxg, syg = float(xr[m] @ xr[m]), float(yr[m] @ yr[m])
        cg = float(xr[m] @ yr[m]) / den
        rows_c.append((g, int(m.sum()), cg / true.b, sxg, syg, cg * den / math.sqrt(sxg * syg)))
    sxm = float(np.mean([r[3] for r in rows_c]))
    sym = float(np.mean([r[4] for r in rows_c]))
    L += [
        "Per country (residualised by FWL; Sx, Sy relative to the 14-country mean):\n",
        "| country | rows | share of b | Sx / mean | Sy / mean | r (within) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for g, n, sh, sxg, syg, rg in sorted(rows_c, key=lambda r: -r[2]):
        L.append(f"| {g} | {n} | {pct(sh)} | {sxg / sxm:.2f} | {syg / sym:.2f} | {rg:+.3f} |")
    L.append("")
    # (c2) by year
    s = math.copysign(1.0, true.b)
    parts_by: dict[str, dict[int, float]] = {}
    for (i, t1), xv, yv in zip(keys, xr, yr, strict=True):
        parts_by.setdefault(i, {})[t1] = float(xv * yv) / den
    ps = parts_by[WHO]
    top = sorted(ps.items(), key=lambda kv: -s * kv[1])
    tops = {k: top_share(ps, s, k) for k in (1, 3, 5)}
    bench = {
        g: top_share(p, s, 3) for g, p in parts_by.items() if g != WHO and s * sum(p.values()) > 0
    }
    few = tops[3] >= FEW_YEARS
    drop3 = {(WHO, t) for t, _ in top[:3]}
    f3 = fit_draw(w, w.z, w.y, rows=[r for r in w.rows if r not in drop3])[0]
    L += [
        "## (c2) Sweden's contribution by outcome year\n",
        f"Sweden's top 1 / 3 / 5 outcome years carry {pct(tops[1])} / {pct(tops[3])} / "
        f"{pct(tops[5])} of its contribution. **Card's line: "
        f"{'a few years' if few else 'spread'}.**\n",
        "Top years (outcome year t+1; dose year t; contribution as a share of Sweden's c and "
        "of the true b; Sweden's dose z(t) and log excess return y(t+1)):\n",
        "| outcome year | share of Sweden's c | share of b | z(t) | y(t+1) |",
        "|---:|---:|---:|---:|---:|",
    ]
    for t1, v in top[:8]:
        L.append(
            f"| {t1} | {pct(v / true.c)} | {pct(v / true.b)} | "
            f"{f(w.z[WHO][t1 - 1])} | {f(w.y[WHO][t1], 3)} |"
        )
    L += [
        "",
        "Most offsetting Sweden years: "
        + ", ".join(f"{t1} {pct(v / true.c)}" for t1, v in top[-3:][::-1])
        + ".\n",
        "Benchmark, top-3 share for the other countries whose contribution has b's sign: "
        + ", ".join(f"{g} {pct(v)}" for g, v in sorted(bench.items(), key=lambda kv: -kv[1]))
        + f" (median {pct(float(np.median(list(bench.values()))))}).\n",
        f"Shown: without Sweden's top-3 rows ({', '.join(str(t) for t, _ in top[:3])}): "
        f"t {f3.t:+.2f}, b {f3.b:+.5f}, rows {f3.n}; Sweden then holds "
        f"{pct(f3.c / f3.b)} of that b.\n",
    ]
    # (c1) data look
    cons = w.jst["rconsbarro"]
    L += [
        "## (c1) Data look at JST `rconsbarro` (1880-1946)\n",
        f"Jumps: |change of log consumption| > {JUMP_K:g} x robust SD (1.4826 x MAD of the "
        "changes 1881-1946). Screen: `smoothscreen1` on the annual log level, 1880-1946.\n",
        "| country | screen class (flags) | acf1 of changes | zero changes | robust SD | "
        "jump years 1881-1946 | jumps in 1903-1946 |",
        "|---|---|---:|---:|---:|---|---:|",
    ]
    flagged: dict[str, bool] = {}
    jump_years: dict[str, list[int]] = {}
    for g in w.countries:
        c = cons[g]
        lev = np.array([c.get(t, math.nan) for t in range(DOSE_SPAN[0], DOSE_SPAN[1] + 1)])
        sc = ss.screen(lev, "price", annual=True)
        cls, fl = ss.classify(sc)
        flagged[g] = cls in ("smoothed", "stale")
        ch = {
            t: math.log(c[t]) - math.log(c[t - 1])
            for t in range(DOSE_SPAN[0] + 1, DOSE_SPAN[1] + 1)
            if t in c and t - 1 in c and c[t] > 0 and c[t - 1] > 0
        }
        sd, jy = jumps(ch)
        jump_years[g] = jy
        L.append(
            f"| {g} | {cls} ({', '.join(fl) or '-'}) | {f(sc.acf1.rho)} | {pct(sc.zero)} | "
            f"{sd:.3f} | {', '.join(f'{t} ({ch[t]:+.2f})' for t in jy) or '-'} | "
            f"{sum(1 for t in jy if 1903 <= t <= 1946)} |"
        )
    others_flag = sum(flagged[g] for g in w.countries if g != WHO)
    top3_dose = {t1 - 1 for t1, _ in top[:3]}
    hit = sorted(t for t in jump_years[WHO] if t in top3_dose)
    quirk = (flagged[WHO] and others_flag <= SCREEN_OTHERS_MAX) or bool(hit)
    zs = w.z[WHO]
    cs = cons[WHO]
    ext = sorted((t for t in zs if 1903 <= t <= 1946), key=lambda t: -abs(zs[t]))[:5]
    L += [
        "",
        f"Sweden flagged smoothed/stale: {'yes' if flagged[WHO] else 'no'}; others flagged: "
        f"{others_flag} of {len(w.countries) - 1}. Sweden's jump years in its top-3 dose years "
        f"({', '.join(map(str, sorted(top3_dose)))}): {', '.join(map(str, hit)) or 'none'}. "
        f"**Card's line: {'data quirk' if quirk else 'no quirk found by these checks'}.**\n",
        "Sweden's five largest |z| dose years in 1903-1946 (z(t); log change of consumption in "
        "t, t-1, t-2):\n",
        "| dose year | z | dlog c(t) | dlog c(t-1) | dlog c(t-2) |",
        "|---:|---:|---:|---:|---:|",
    ]
    for t in ext:
        dl = [math.log(cs[u]) - math.log(cs[u - 1]) for u in (t, t - 1, t - 2)]
        L.append(f"| {t} | {f(zs[t])} | {f(dl[0], 3)} | {f(dl[1], 3)} | {f(dl[2], 3)} |")
    L += [
        "",
        "## Summary\n",
        f"- (a)/(b): p_a {pct(p_a, 1)}, p_b {pct(p_b, 1)}: **{line}**.",
        f"- (d) main source: **{an.source}**.",
        f"- (c2): top-3 years {pct(tops[3])} of Sweden's c: "
        f"**{'a few years' if few else 'spread'}**.",
        f"- (c1): **{'data quirk' if quirk else 'no quirk found by these checks'}**.",
        f"- Run time {time.time() - t0:.0f} s; no download.",
        "",
    ]
    return L


def posthoc() -> list[str]:  # pragma: no cover - needs the cache
    """Post hoc context (after the card's run, not carded): the 1919-1921 episode."""
    w = load()
    true, xr, yr, keys = fit_draw(w, w.z, w.y)
    den = float(xr @ xr)
    by: dict[int, dict[str, float]] = {}
    for (i, t1), a, b in zip(keys, xr, yr, strict=True):
        by.setdefault(t1, {})[i] = float(a * b) / den
    L = [
        "# w38-sweden-1 post hoc: the 1919-1921 episode (not carded)\n",
        "Generated by `research/lib/w38sweden1.py posthoc` after the card's run; context for the "
        "(c1) and (c2) lines, not part of the card. Descriptive only.\n",
        "## Outcome years' share of the true b (all countries; the five largest country parts)\n",
        "| outcome year | share of b | largest parts |",
        "|---:|---:|---|",
    ]
    tot = {t: sum(d.values()) / true.b for t, d in by.items()}
    for t1, v in sorted(tot.items(), key=lambda kv: -kv[1])[:6]:
        parts = sorted(by[t1].items(), key=lambda kv: kv[1] / true.b, reverse=True)[:5]
        L.append(
            f"| {t1} | {pct(v)} | " + ", ".join(f"{g} {pct(p / true.b)}" for g, p in parts) + " |"
        )
    cells = [
        ("without outcome years 1920 and 1921 (all countries)", {1920, 1921}, None),
        ("without Sweden's 1920 and 1921 rows", None, {(WHO, 1920), (WHO, 1921)}),
        ("without Sweden (panel-tdrop-1's drop)", None, {r for r in w.rows if r[0] == WHO}),
    ]
    L += [
        "",
        "## Cells\n",
        "| cell | t | b | rows | Sweden's share of b |",
        "|---|---:|---:|---:|---:|",
    ]
    for lab, yrs, drop in cells:
        rr = [
            r
            for r in w.rows
            if (yrs is None or r[1] not in yrs) and (drop is None or r not in drop)
        ]
        d = fit_draw(w, w.z, w.y, rows=rr)[0] if WHO in {i for i, _ in rr} else None
        if d is None:
            import jstgates1 as jg

            g = jg.stat(w.des, w.y, w.z, rows=rr)
            L.append(f"| {lab} | {g.t:+.2f} | {g.b:+.5f} | {g.n} | - |")
        else:
            L.append(f"| {lab} | {d.t:+.2f} | {d.b:+.5f} | {d.n} | {pct(d.c / d.b)} |")
    c = w.jst["rconsbarro"]
    L += [
        "",
        "## Real consumption (`rconsbarro`, 1913 = 100), dose z(t) and log excess return y(t)\n",
        "| country | " + " | ".join(str(t) for t in range(1914, 1924)) + " |",
        "|---|" + "---:|" * 10,
    ]
    for g in ("SWE", "NOR", "DNK", "GBR", "NLD", "USA"):
        L.append(
            f"| {g} | "
            + " | ".join(f"{100 * c[g][t] / c[g][1913]:.0f}" for t in range(1914, 1924))
            + " |"
        )
    L += ["", "| series | " + " | ".join(str(t) for t in range(1916, 1924)) + " |"]
    L.append("|---|" + "---:|" * 8)
    for g in ("SWE", "NOR", "DNK"):
        L.append(f"| {g} z(t) | " + " | ".join(f(w.z[g][t], 1) for t in range(1916, 1924)) + " |")
        L.append(f"| {g} y(t) | " + " | ".join(f(w.y[g][t]) for t in range(1916, 1924)) + " |")
    L.append("")
    return L


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[:1] == ["posthoc"]:
        lines = posthoc()
        (OUT.parent / "w38-sweden-1-posthoc.md").write_text("\n".join(lines) + "\n")
    else:
        lines = run()
        OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
