"""wide-37: W64 `country-reversal` on JST 1880-1977. Card: research/cards/wide-37.md.

    uv run python -I research/lib/wide37.py dry   # counts only
    uv run python -I research/lib/wide37.py       # -> research/results/country-reversal.md

Excess e(i, y) = ln(1 + eq_tr) - ln(1 + bill_rate), jstgates1's drop list removed; relative
return r = e minus the year's equal-weight mean (>= 6 markets); dose D(i, s) = sum of r over
s-4 .. s-1 (all four defined). (a) e(i, s) on D, year and market dummies, Driscoll-Kraay t by
year (2 lags), against 1,000 calendar-year permutations of the whole 1880-1977 matrix.
(b) Tercile book: long the lowest third of D, short the highest, held one year; Sharpe and a
circular block bootstrap (block 4). Statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import math
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatepower as gp  # noqa: E402

OUT = HERE.parent / "results" / "country-reversal.md"
Y0, Y1 = 1880, 1977  # return years read
S0 = 1884  # first outcome year
MIN_N = 6
LAGS = 2
N_PERM = 1000
SEED_PERM = 3764
N_BOOT = 10_000
SEED_BOOT = 3765
BLOCK = 4
WINDOW = (1, 2, 3, 4)  # dose = r(s-1) + ... + r(s-4)
SPANS = {"1884-1913": (1884, 1913), "1923-1938": (1923, 1938), "1950-1977": (1950, 1977)}
VARS = ["eq_tr", "bill_rate", "cpi", "xrusd"]
YEARS = np.arange(Y0, Y1 + 1)

Panel = dict[str, dict[int, float]]


# --- matrices ---


def matrix(p: Panel, markets: Sequence[str]) -> np.ndarray:
    """(years 1880-1977) x markets, NaN where missing."""
    m = np.full((len(YEARS), len(markets)), np.nan)
    for j, c in enumerate(markets):
        for i, y in enumerate(YEARS):
            v = p.get(c, {}).get(int(y))
            if v is not None and math.isfinite(v):
                m[i, j] = v
    return m


def relative(e: np.ndarray, min_n: int = MIN_N) -> np.ndarray:
    """e minus the row's mean over finite values; rows with < min_n values are all NaN."""
    n = np.isfinite(e).sum(axis=1)
    with np.errstate(invalid="ignore"):
        mu = np.nanmean(np.where(n[:, None] > 0, e, 0.0), axis=1)
    out = e - mu[:, None]
    out[n < min_n] = np.nan
    return out


def dose(r: np.ndarray, window: Sequence[int] = WINDOW) -> np.ndarray:
    """D[s] = sum over o in window of r[s - o]; NaN if any term is missing or before the start."""
    d = np.full_like(r, np.nan)
    for s in range(r.shape[0]):
        if s - max(window) < 0:
            continue
        d[s] = sum(r[s - o] for o in window)
    return d


@dataclass(frozen=True)
class Rows:
    year: np.ndarray  # outcome year per row
    market: np.ndarray  # market index per row
    y: np.ndarray  # e(i, s)
    d: np.ndarray  # D(i, s)


def rows(e: np.ndarray, d: np.ndarray, s0: int = S0, s1: int = Y1, min_n: int = MIN_N) -> Rows:
    ok = np.isfinite(e) & np.isfinite(d)
    ok[(s0 > YEARS) | (s1 < YEARS)] = False
    ok[ok.sum(axis=1) < min_n] = False
    ii, jj = np.nonzero(ok)
    return Rows(YEARS[ii], jj, e[ii, jj], d[ii, jj])


def span(rw: Rows, a: int, b: int) -> Rows:
    k = (rw.year >= a) & (rw.year <= b)
    return Rows(rw.year[k], rw.market[k], rw.y[k], rw.d[k])


def fit(rw: Rows, market_fe: bool = True, lags: int = LAGS) -> tuple[float, float]:
    """(b, DK t) of e on D with year dummies (and market dummies, the first dropped)."""
    if len(rw.y) < 10:
        return math.nan, math.nan
    yrs = np.unique(rw.year)
    cols = [rw.d[:, None], (rw.year[:, None] == yrs[None, :]).astype(float)]
    if market_fe:
        mk = np.unique(rw.market)[1:]
        cols.append((rw.market[:, None] == mk[None, :]).astype(float))
    x = np.hstack(cols)
    return gp.dk_fit(x, rw.y, rw.year.astype(float), lags, 0)


def nw_t(v: np.ndarray, lags: int = LAGS) -> float:
    """Newey-West t of the mean of v."""
    v = v[np.isfinite(v)]
    n = len(v)
    u = v - v.mean()
    s = float(u @ u) / n
    for k in range(1, lags + 1):
        s += 2 * (1 - k / (lags + 1)) * float(u[k:] @ u[:-k]) / n
    return float(v.mean() / math.sqrt(s / n)) if s > 0 else math.nan


def fama_macbeth(rw: Rows) -> tuple[float, float]:
    """Mean yearly cross-sectional slope of e on D (both demeaned within the year), NW t."""
    sl = []
    for y in np.unique(rw.year):
        k = rw.year == y
        dd = rw.d[k] - rw.d[k].mean()
        yy = rw.y[k] - rw.y[k].mean()
        if float(dd @ dd) > 0:
            sl.append(float(dd @ yy) / float(dd @ dd))
    a = np.array(sl)
    return float(a.mean()), nw_t(a)


# --- book ---


def book(rw: Rows, frac: int = 3) -> tuple[np.ndarray, np.ndarray, float]:
    """(years, B(s), turnover): long the floor(n/frac) lowest D, short as many highest (ties by
    market index); B = mean e(long) - mean e(short). Turnover: mean share of names changed."""
    yrs, out, legs = [], [], []
    for y in np.unique(rw.year):
        k = np.nonzero(rw.year == y)[0]
        order = k[np.lexsort((rw.market[k], rw.d[k]))]
        n = len(order) // frac
        if n < 1:
            continue
        lo, hi = order[:n], order[-n:]
        yrs.append(int(y))
        out.append(float(rw.y[lo].mean() - rw.y[hi].mean()))
        legs.append((set(rw.market[lo].tolist()), set(rw.market[hi].tolist())))
    ch = []
    for (l0, h0), (l1, h1) in zip(legs[:-1], legs[1:], strict=True):
        ch.append((len(l1 - l0) + len(h1 - h0)) / max(len(l1) + len(h1), 1))
    return np.array(yrs), np.array(out), float(np.mean(ch)) if ch else math.nan


def sharpe(b: np.ndarray) -> float:
    return float(b.mean() / b.std(ddof=1)) if len(b) > 1 else math.nan


def block_boot_z(
    b: np.ndarray, block: int = BLOCK, n: int = N_BOOT, seed: int = SEED_BOOT
) -> tuple[float, float]:
    """(z, SE): mean / SD of circular-block-bootstrap means."""
    rng = np.random.default_rng(seed)
    t = len(b)
    nb = math.ceil(t / block)
    starts = rng.integers(0, t, size=(n, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % t
    means = b[idx.reshape(n, -1)[:, :t]].mean(axis=1)
    se = float(means.std(ddof=1))
    return float(b.mean() / se), se


# --- null ---


def permute(e: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Whole calendar years permuted: new year Y gets every market's e of old year perm(Y)."""
    return e[rng.permutation(e.shape[0])]


def permute_kept(e: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Post-review null: empty years (no market with a value, the world wars after the drop
    list) stay in place; only the populated years are permuted among themselves."""
    full = np.nonzero(np.isfinite(e).any(axis=1))[0]
    out = e.copy()
    out[full] = e[full[rng.permutation(len(full))]]
    return out


def build(e: np.ndarray, window: Sequence[int] = WINDOW) -> Rows:
    return rows(e, dose(relative(e), window))


def pct(real: float, null: np.ndarray) -> float:
    """Share (%) of finite null values <= real."""
    z = null[np.isfinite(null)]
    return 100.0 * float((z <= real).mean())


# --- data ---


def load() -> tuple[list[str], dict[str, np.ndarray]]:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    p = lmb.root() / "jst" / "JSTdatasetR6.xlsx"
    j = lm.parse_jst(lx.xlsx_rows(p, "Sheet1"), VARS)
    d = {v: {iso: {dd.year: x for dd, x in s} for iso, s in j[v].items()} for v in VARS}
    markets = sorted(d["eq_tr"])
    loc: Panel = {}
    usd: Panel = {}
    us_bill = d["bill_rate"]["USA"]
    for c in markets:
        hy = jg.hyper_years(d["cpi"].get(c, {}))
        b = d["bill_rate"].get(c, {})
        fx = d["xrusd"].get(c, {})
        loc[c], usd[c] = {}, {}
        for y, v in d["eq_tr"][c].items():
            if not Y0 <= y <= Y1 or jg.dropped(c, y, hy):
                continue
            if y in b:
                loc[c][y] = math.log1p(v) - math.log1p(b[y])
            if fx.get(y, 0) > 0 and fx.get(y - 1, 0) > 0 and y in us_bill:
                usd[c][y] = (
                    math.log1p(v) - (math.log(fx[y]) - math.log(fx[y - 1])) - math.log1p(us_bill[y])
                )
    return markets, {"local": matrix(loc, markets), "usd": matrix(usd, markets)}


# --- run ---


def f(v: float, d: int = 3) -> str:
    return "nan" if not math.isfinite(v) else f"{v:+.{d}f}"


def dry() -> None:  # pragma: no cover - needs the cache
    markets, m = load()
    rw = build(m["local"])
    print(f"markets {len(markets)}; rows {len(rw.y)}; outcome years {len(np.unique(rw.year))}")
    for a, b in SPANS.values():
        s = span(rw, a, b)
        print(f"  {a}-{b}: rows {len(s.y)}, years {len(np.unique(s.year))}")
    yrs = np.unique(rw.year)
    print("years:", " ".join(f"{y}:{int((rw.year == y).sum())}" for y in yrs))


def run() -> None:  # pragma: no cover - needs the cache
    markets, m = load()
    e = m["local"]
    rw = build(e)
    b, t = fit(rw)
    yb, bk, turn = book(rw)
    sh = sharpe(bk)
    z, se = block_boot_z(bk)

    rng = np.random.default_rng(SEED_PERM)
    keys = ["b", "t", "t_nofe", "book"] + [f"t_{k}" for k in SPANS]
    null: dict[str, list[float]] = {k: [] for k in keys}
    nrows = []
    for _ in range(N_PERM):
        rp = build(permute(e, rng))
        nrows.append(len(rp.y))
        bb, tt = fit(rp)
        null["b"].append(bb)
        null["t"].append(tt)
        null["t_nofe"].append(fit(rp, market_fe=False)[1])
        _, bkp, _ = book(rp)
        null["book"].append(float(bkp.mean()) if len(bkp) else math.nan)
        for k, (a, c) in SPANS.items():
            null[f"t_{k}"].append(fit(span(rp, a, c))[1])
    nu = {k: np.array(v) for k, v in null.items()}
    p_t = pct(t, nu["t"])
    g1 = b < 0 and t <= -2
    g2 = p_t <= 5.0
    g3 = sh > 0 and z >= 1.645
    passed = g1 and g2 and g3

    L = [
        "# W64 `country-reversal` (wide-37): results",
        "",
        f"Run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC, `research/lib/wide37.py`, card "
        "`research/cards/wide-37.md`. JST R6 (CC BY-NC-SA 4.0), returns 1880-1977 only. "
        "Statistics only.",
        "",
        f"Rows {len(rw.y)} market-years, {len(np.unique(rw.year))} outcome years "
        f"({rw.year.min()}-{rw.year.max()}), {len(markets)} markets. Dose SD "
        f"{rw.d.std():.3f} log points (4-year relative return).",
        "",
        "## Gate",
        "",
        "| Condition | Value | Holds |",
        "|---|---|---|",
        f"| 1. b < 0 and t <= -2 | b {f(b)}, t {f(t, 2)} | {'yes' if g1 else 'no'} |",
        f"| 2. t at or below the 5th percentile of {N_PERM} permutations | percentile "
        f"{p_t:.1f}% | {'yes' if g2 else 'no'} |",
        f"| 3. book Sharpe > 0 and z >= 1.645 | Sharpe {f(sh, 2)}, z {f(z, 2)} | "
        f"{'yes' if g3 else 'no'} |",
        "",
        f"**Verdict: {'PASS (kill-only; needs a third sample)' if passed else 'FAIL'}.**",
        "",
        "## Permutation null (seed 3764)",
        "",
        f"Rows per draw: median {int(np.median(nrows))} (min {min(nrows)}, max {max(nrows)}); "
        "the war years scatter, so permuted panels lose rows.",
        "",
        f"- b: null mean {f(float(np.nanmean(nu['b'])))}, "
        f"5% {f(float(np.nanpercentile(nu['b'], 5)))}"
        f"; real b at percentile {pct(b, nu['b']):.1f}%",
        f"- t: null mean {f(float(np.nanmean(nu['t'])), 2)}, SD {float(np.nanstd(nu['t'])):.2f}, "
        f"5% {f(float(np.nanpercentile(nu['t'], 5)), 2)}; share of null t <= -2: "
        f"{100 * float(np.nanmean(nu['t'] <= -2)):.1f}%",
        f"- book mean: null mean {f(float(np.nanmean(nu['book'])), 4)}, 95% "
        f"{f(float(np.nanpercentile(nu['book'], 95)), 4)}; real {f(float(bk.mean()), 4)} at "
        f"percentile {pct(float(bk.mean()), nu['book']):.1f}%",
        "",
        "## Book (terciles, local excess returns)",
        "",
        f"{len(bk)} book years; mean {f(float(bk.mean()), 4)} log points a year, SD "
        f"{bk.std(ddof=1):.4f}, Sharpe {f(sh, 2)}, block-bootstrap SE {se:.4f}, z {f(z, 2)}; "
        f"worst year {f(float(bk.min()), 3)} ({yb[int(np.argmin(bk))]}); positive in "
        f"{100 * float((bk > 0).mean()):.0f}% of years; turnover {turn:.2f} of names a year.",
        "",
        "## Shown cells",
        "",
        "| Cell | rows | b | t | perm. pct of t | book mean | Sharpe | z |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    def cell(
        name: str, r: Rows, fe: bool = True, nt: np.ndarray | None = None, frac: int = 3
    ) -> str:
        bb, tt = fit(r, market_fe=fe)
        _, bq, _ = book(r, frac)
        s_ = sharpe(bq) if len(bq) > 1 else math.nan
        zz = block_boot_z(bq)[0] if len(bq) > BLOCK else math.nan
        pc = f"{pct(tt, nt):.1f}%" if nt is not None else "-"
        mb = float(bq.mean()) if len(bq) else math.nan
        return (
            f"| {name} | {len(r.y)} | {f(bb)} | {f(tt, 2)} | {pc} | {f(mb, 4)} | "
            f"{f(s_, 2)} | {f(zz, 2)} |"
        )

    L.append(cell("**Gate (1884-1977)**", rw, nt=nu["t"]))
    for k, (a, c) in SPANS.items():
        L.append(cell(f"Outcome years {k}", span(rw, a, c), nt=nu[f"t_{k}"]))
    L.append(cell("Without 1884-1899", span(rw, 1900, 1977)))
    L.append(cell("No market dummies", rw, fe=False, nt=nu["t_nofe"]))
    for name, w in [
        ("3-year dose (s-3..s-1)", (1, 2, 3)),
        ("5-year dose (s-5..s-1)", (1, 2, 3, 4, 5)),
        ("Skip last year (s-5..s-2)", (2, 3, 4, 5)),
        ("Years 3-5 back (s-5..s-3, #277's L4)", (3, 4, 5)),
    ]:
        L.append(cell(name, build(e, w)))
    ru = build(m["usd"])
    L.append(cell("USD returns", ru))
    L.append(cell("Quintile book (bottom vs top fifth)", rw, frac=5))
    fb, ft = fama_macbeth(rw)
    L += [
        "",
        f"Fama-MacBeth (yearly slopes, NW {LAGS}): mean slope {f(fb)}, t {f(ft, 2)}.",
        "",
        "Book by year (B, log points):",
        "",
        " ".join(f"{y}:{v:+.3f}" for y, v in zip(yb, bk, strict=True)),
        "",
    ]
    OUT.write_text("\n".join(L))
    print("\n".join(L[:40]))


def posthoc() -> None:  # pragma: no cover - needs the cache
    """Post hoc, not carded (after the run): the skip-last-year cell (s-5 .. s-2) against its
    own calendar-year permutation null (same seed and draws as the gate's)."""
    _, m = load()
    e = m["local"]
    w = (2, 3, 4, 5)
    rw = build(e, w)
    b, t = fit(rw)
    _, bk, _ = book(rw)
    rng = np.random.default_rng(SEED_PERM)
    nt, nb, nbook = [], [], []
    for _ in range(N_PERM):
        rp = build(permute(e, rng), w)
        bb, tt = fit(rp)
        nt.append(tt)
        nb.append(bb)
        _, bq, _ = book(rp)
        nbook.append(float(bq.mean()) if len(bq) else math.nan)
    a, c, d = np.array(nt), np.array(nb), np.array(nbook)
    print(
        f"skip-last-year: b {f(b)} (null mean {f(float(np.nanmean(c)))}, pct "
        f"{pct(b, c):.1f}%), t {f(t, 2)} (null mean {f(float(np.nanmean(a)), 2)}, 5% "
        f"{f(float(np.nanpercentile(a, 5)), 2)}, pct {pct(t, a):.1f}%); book mean "
        f"{f(float(bk.mean()), 4)} (null mean {f(float(np.nanmean(d)), 4)}, pct of the real "
        f"mean {pct(float(bk.mean()), d):.1f}%)"
    )
    for name, (lo, hi) in SPANS.items():
        s_ = span(rw, lo, hi)
        _, bq, _ = book(s_)
        print(
            f"  {name}: t {f(fit(s_)[1], 2)}, book mean {f(float(bq.mean()), 4)}, "
            f"Sharpe {f(sharpe(bq), 2)}"
        )


def null_kept() -> None:  # pragma: no cover - needs the cache
    """Post-review (lead's review of #282), not carded: the permutation null with the empty
    war years kept in place (`permute_kept`), seed SEED_PERM per dose, for the gate's dose and
    the skip-last-year shown cell."""
    _, m = load()
    e = m["local"]
    print(f"gap-kept calendar-year permutation null: {N_PERM} draws, seed {SEED_PERM} per dose")
    for name, w in [("gate (s-4..s-1)", WINDOW), ("skip last year (s-5..s-2)", (2, 3, 4, 5))]:
        rw = build(e, w)
        b, t = fit(rw)
        _, bk, _ = book(rw)
        rng = np.random.default_rng(SEED_PERM)
        nt, nb, nbook, nr = [], [], [], []
        for _ in range(N_PERM):
            rp = build(permute_kept(e, rng), w)
            bb, tt = fit(rp)
            nt.append(tt)
            nb.append(bb)
            nr.append(len(rp.y))
            _, bq, _ = book(rp)
            nbook.append(float(bq.mean()) if len(bq) else math.nan)
        a, c, d = np.array(nt), np.array(nb), np.array(nbook)
        print(
            f"{name}: rows real {len(rw.y)}, null median {int(np.median(nr))}; null b mean "
            f"{f(float(np.nanmean(c)))}, real b pct {pct(b, c):.1f}%; null t mean "
            f"{f(float(np.nanmean(a)), 2)}, SD {float(np.nanstd(a)):.2f}, 5% "
            f"{f(float(np.nanpercentile(a, 5)), 2)}, share t <= -2 "
            f"{100 * float(np.nanmean(a <= -2)):.1f}%, |t| >= 2 "
            f"{100 * float(np.nanmean(np.abs(a) >= 2)):.1f}%; real t {f(t, 2)} pct "
            f"{pct(t, a):.1f}%; book mean real {f(float(bk.mean()), 4)} pct "
            f"{pct(float(bk.mean()), d):.1f}% (null 95% {f(float(np.nanpercentile(d, 95)), 4)})"
        )


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv and argv[0] == "dry":
        dry()
    elif argv and argv[0] == "nullkept":
        null_kept()
    elif argv and argv[0] == "posthoc":
        posthoc()
    else:
        run()


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
