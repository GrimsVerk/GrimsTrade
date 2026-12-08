"""reversal-3rd-1: R64, wide-37's skip-year country reversal (dose s-5..s-2) on a third sample.
Card: research/cards/reversal-3rd-1.md.

    uv run python -I research/lib/reversal3rd1.py dry   # counts, data checks, synthetic power
    uv run python -I research/lib/reversal3rd1.py       # -> research/results/reversal-3rd-1.md

Eight emerging-market price indices cached by insure-2 (Yahoo daily closes), USD price returns
e(i, y) = ln P(y) - ln P(y-1) - [ln X(y) - ln X(y-1)] (X: BIS end-of-December local per USD),
market-years with a December-to-December CPI ratio above 1.5 dropped (jstgates1's rule).
Relative return r = e minus the year's equal-weight mean (>= 6 markets); dose D(i, s) = sum of
r over s-5 .. s-2 (all four). (a) e(i, s) on D, year and market dummies, Driscoll-Kraay t by
year (2 lags), against 1,000 calendar-year permutations of the return matrix; (b) tercile book,
Sharpe, circular block bootstrap (block 4). wide37's functions are imported, not edited.
Statistics only (Yahoo and BIS terms: no redistribution of the data).
"""

from __future__ import annotations

import csv
import json
import math
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wide37 as w  # noqa: E402
from snaps import INSURE2_RAW_PIN  # noqa: E402

OUT = HERE.parent / "results" / "reversal-3rd-1.md"
YAHOO = f"{INSURE2_RAW_PIN}/yahoo"
BIS = "reversal-3rd-1/bis"
MARKETS = {  # BIS area -> cached Yahoo file
    "BR": "BVSP",
    "ID": "JKSE",
    "IL": "TA125.TA",
    "IN": "BSESN",
    "KR": "KS11",
    "MX": "MXX",
    "MY": "KLSE",
    "TW": "TWII",
}
CODES = sorted(MARKETS)
LAST = 2024  # last return / outcome year (2025 incomplete)
SKIP = (2, 3, 4, 5)  # R64's dose: r(s-2) + ... + r(s-5)
GATE = (1, 2, 3, 4)  # W64's own dose (shown)
MIN_N = w.MIN_N
HYPER = 1.5
JUMP = 0.25
SPANS = {"2003-2012": (2003, 2012), "2013-2024": (2013, 2024)}
N_POWER = 200
N_POWER_PERM = 200
SEED_POWER = 6464

Panel = dict[str, dict[int, float]]


# --- levels ---


def splice(days: Sequence[date], close: Sequence[float]) -> tuple[list[float], list[str]]:
    """Rescale earlier levels at a rebase (a daily ratio within 5% of 10^k, k = +-1..3).
    Returns the spliced closes and notes (rebases and other |log change| > JUMP)."""
    out = list(close)
    notes: list[str] = []
    for i in range(len(out) - 1, 0, -1):
        ratio = out[i] / out[i - 1]
        for k in (1, 2, 3, -1, -2, -3):
            if abs(ratio / 10.0**k - 1) < 0.05:
                notes.append(f"rebase {days[i]} x{10.0**k:g}")
                for j in range(i):
                    out[j] *= 10.0**k
                break
        else:
            if abs(math.log(ratio)) > JUMP:
                notes.append(f"jump {days[i]} {math.log(ratio):+.3f}")
    return out, notes


def year_end(days: Sequence[date], close: Sequence[float]) -> dict[int, float]:
    """Last close of each calendar year, if dated on or after 1 December."""
    out: dict[int, float] = {}
    last: dict[int, tuple[date, float]] = {}
    for d, c in zip(days, close, strict=True):
        last[d.year] = (d, c)
    for y, (d, c) in last.items():
        if d >= date(y, 12, 1):
            out[y] = c
    return out


def hyper_years(cpi_dec: dict[int, float]) -> frozenset[int]:
    """Years whose December CPI is more than HYPER times the previous December's."""
    return frozenset(y for y in cpi_dec if y - 1 in cpi_dec and cpi_dec[y] / cpi_dec[y - 1] > HYPER)


def log_returns(level: dict[int, float]) -> dict[int, float]:
    return {y: math.log(v / level[y - 1]) for y, v in level.items() if y - 1 in level}


def first_year(p: Panel, min_n: int = MIN_N) -> int:
    """First year in which at least min_n markets have a value."""
    ys = sorted({y for s in p.values() for y in s})
    for y in ys:
        if sum(y in s for s in p.values()) >= min_n:
            return y
    raise ValueError("no year with enough markets")


# --- matrices and rows (wide37's, on this sample's years) ---


def matrix(p: Panel, years: np.ndarray, markets: Sequence[str] = CODES) -> np.ndarray:
    m = np.full((len(years), len(markets)), np.nan)
    for j, c in enumerate(markets):
        for i, y in enumerate(years):
            v = p.get(c, {}).get(int(y))
            if v is not None and math.isfinite(v):
                m[i, j] = v
    return m


def rows(e: np.ndarray, d: np.ndarray, years: np.ndarray, s1: int = LAST) -> w.Rows:
    ok = np.isfinite(e) & np.isfinite(d)
    ok[years > s1] = False
    ok[ok.sum(axis=1) < MIN_N] = False
    ii, jj = np.nonzero(ok)
    return w.Rows(years[ii], jj, e[ii, jj], d[ii, jj])


def build(e: np.ndarray, years: np.ndarray, window: Sequence[int] = SKIP) -> w.Rows:
    return rows(e, w.dose(w.relative(e), window), years)


def drop_market(rw: w.Rows, j: int) -> w.Rows:
    k = rw.market != j
    return w.Rows(rw.year[k], rw.market[k], rw.y[k], rw.d[k])


def gate(rw: w.Rows, null_t: np.ndarray) -> dict[str, float | bool]:
    b, t = w.fit(rw)
    _, bk, _ = w.book(rw)
    sh = w.sharpe(bk)
    z, _ = w.block_boot_z(bk)
    p_t = w.pct(t, null_t)
    g1, g2, g3 = bool(b < 0 and t <= -2), bool(p_t <= 5.0), bool(sh > 0 and z >= 1.645)
    return {"b": b, "t": t, "pct": p_t, "sharpe": sh, "z": z, "g1": g1, "g2": g2, "g3": g3,
            "pass": g1 and g2 and g3}  # fmt: skip


# --- synthetic power (no real returns) ---


def plant(mask: np.ndarray, b: float, sd: float, rng: np.random.Generator) -> np.ndarray:
    """Synthetic returns on the real presence mask: relative part r(s) = b * sum r(s-5..s-2)
    + N(0, sd), demeaned across markets, plus a common year term; NaN where the mask is False."""
    t, n = mask.shape
    rel = np.zeros((t, n))
    for s in range(t):
        past = rel[max(s - 5, 0) : max(s - 1, 0)].sum(axis=0)
        rel[s] = b * past + rng.normal(0, sd, n)
        rel[s] -= rel[s].mean()
    e = rel + rng.normal(0.05, 0.2, (t, 1))
    return np.where(mask, e, np.nan)


def power(
    mask: np.ndarray, years: np.ndarray, b: float, n: int = N_POWER, n_perm: int = N_POWER_PERM
) -> dict[str, float]:
    rng = np.random.default_rng(SEED_POWER)
    hits = {"g1": 0, "g2": 0, "g3": 0, "pass": 0}
    for _ in range(n):
        e = plant(mask, b, 0.30, rng)
        null = np.array([w.fit(build(w.permute(e, rng), years))[1] for _ in range(n_perm)])
        g = gate(build(e, years), null)
        for k in hits:
            hits[k] += int(bool(g[k]))
    return {k: v / n for k, v in hits.items()}


# --- data ---


def root() -> Path:  # pragma: no cover - needs the cache
    import macro

    return macro.cache_root()


def load_yahoo(path: Path) -> tuple[list[date], list[float]]:  # pragma: no cover - cache
    r = json.loads(path.read_text())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]["close"]
    days, close = [], []
    for ts, c in zip(r["timestamp"], q, strict=True):
        if c is None or not c > 0:
            continue
        days.append(datetime.fromtimestamp(ts, UTC).date())
        close.append(float(c))
    return days, close


def load_bis(path: Path, coll: str | None = None) -> dict[str, dict[int, float]]:
    """{area: {year: December value}} from a BIS SDMX csv (monthly)."""
    out: dict[str, dict[int, float]] = {}
    with path.open() as fh:
        for x in csv.DictReader(fh):
            if coll is not None and x.get("COLLECTION") != coll:
                continue
            v, tp = x["OBS_VALUE"], x["TIME_PERIOD"]
            if v in ("", "NaN") or not tp.endswith("-12"):
                continue
            out.setdefault(x["REF_AREA"], {})[int(tp[:4])] = float(v)
    return out


def load() -> tuple[np.ndarray, dict[str, np.ndarray], list[str]]:  # pragma: no cover - cache
    base = root()
    cpi = load_bis(base / BIS / "cpi-monthly.csv")
    fx = load_bis(base / BIS / "xru-monthly.csv", "E")
    usd: Panel = {}
    real: Panel = {}
    nom: Panel = {}
    notes: list[str] = []
    for c in CODES:
        days, close = load_yahoo(base / YAHOO / f"{MARKETS[c]}.json")
        close, nt = splice(days, close)
        notes += [f"{c}: {s}" for s in nt]
        lv = year_end(days, close)
        ret = log_returns(lv)
        hy = hyper_years(cpi.get(c, {}))
        notes += [f"{c}: hyperinflation drop {y}" for y in sorted(hy) if y in ret]
        fxr = log_returns(fx[c])
        cr = log_returns(cpi[c]) if c in cpi else {}
        usd[c], real[c], nom[c] = {}, {}, {}
        for y, v in ret.items():
            if y > LAST or y in hy:
                continue
            nom[c][y] = v
            if y in fxr:
                usd[c][y] = v - fxr[y]
            if y in cr:
                real[c][y] = v - cr[y]
    y0 = first_year(usd)
    years = np.arange(y0, LAST + 1)
    m = {"usd": matrix(usd, years), "real": matrix(real, years), "nominal": matrix(nom, years)}
    return years, m, notes


# --- run ---


def f(v: float, d: int = 3) -> str:
    return w.f(v, d)


def dry() -> None:  # pragma: no cover - needs the cache
    years, m, notes = load()
    print("data checks:", *notes, sep="\n  ")
    e = m["usd"]
    print(f"years read {years[0]}-{years[-1]}")
    per = np.isfinite(e).sum(axis=1)
    print("markets per year:", " ".join(f"{y}:{int(k)}" for y, k in zip(years, per, strict=True)))
    rw = build(e, years)
    print(f"rows {len(rw.y)}; outcome years {len(np.unique(rw.year))} "
          f"({rw.year.min()}-{rw.year.max()})")  # fmt: skip
    print("rows per market:", {CODES[j]: int((rw.market == j).sum()) for j in range(len(CODES))})
    mask = np.isfinite(e)
    for b in (-0.065, -0.0325):
        p = power(mask, years, b)
        print(f"synthetic power b {b}: " + ", ".join(f"{k} {v:.2f}" for k, v in p.items()))


def run() -> None:  # pragma: no cover - needs the cache
    years, m, notes = load()
    e = m["usd"]
    rw = build(e, years)
    rng = np.random.default_rng(w.SEED_PERM)
    keys = ["b", "t", "t_nofe", "book", "t_gate"] + [f"t_{k}" for k in SPANS]
    null: dict[str, list[float]] = {k: [] for k in keys}
    nrows = []
    for _ in range(w.N_PERM):
        ep = w.permute(e, rng)
        rp = build(ep, years)
        nrows.append(len(rp.y))
        bb, tt = w.fit(rp)
        null["b"].append(bb)
        null["t"].append(tt)
        null["t_nofe"].append(w.fit(rp, market_fe=False)[1])
        _, bkp, _ = w.book(rp)
        null["book"].append(float(bkp.mean()) if len(bkp) else math.nan)
        null["t_gate"].append(w.fit(build(ep, years, GATE))[1])
        for k, (a, c) in SPANS.items():
            null[f"t_{k}"].append(w.fit(w.span(rp, a, c))[1])
    nu = {k: np.array(v) for k, v in null.items()}
    g = gate(rw, nu["t"])
    yb, bk, turn = w.book(rw)
    se = w.block_boot_z(bk)[1]

    def cell(name: str, r: w.Rows, null_t: np.ndarray | None = None, fe: bool = True) -> str:
        b, t = w.fit(r, market_fe=fe)
        _, q, _ = w.book(r)
        pc = f"{w.pct(t, null_t):.1f}%" if null_t is not None else "-"
        sh = w.sharpe(q) if len(q) > 1 else math.nan
        z = w.block_boot_z(q)[0] if len(q) > 1 else math.nan
        mk = len(np.unique(r.market))
        bm = f(float(q.mean()), 4) if len(q) else "-"
        cells = [name, str(len(r.y)), str(mk), f(b), f(t, 2), pc, bm, f(sh, 2), f(z, 2)]
        return "| " + " | ".join(cells) + " |"

    fm_b, fm_t = w.fama_macbeth(rw)
    my = CODES.index("MY")
    worst = int(yb[int(np.argmin(bk))])
    verdict = "PASS (kill-only replication survived)"
    if not g["pass"]:
        verdict = "FAIL (skip-year lead closed)"
    ysd = float(np.std(rw.y - np.array([rw.y[rw.year == y].mean() for y in rw.year])))
    L = [
        "# R64 (reversal-3rd-1): skip-year country reversal on eight emerging markets, results",
        "",
        f"Run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC, `research/lib/reversal3rd1.py`, card "
        "`research/cards/reversal-3rd-1.md`. Yahoo index closes (insure-2's cache) and BIS "
        "CPI / FX. Statistics only.",
        "",
        f"Return years read {years[0]}-{years[-1]}; rows {len(rw.y)} market-years, "
        f"{len(np.unique(rw.year))} outcome years ({rw.year.min()}-{rw.year.max()}), "
        f"{len(np.unique(rw.market))} markets ({', '.join(CODES)}). Dose SD {rw.d.std():.3f} "
        f"log points; outcome SD within year {ysd:.3f}.",
        "",
        "Data checks: " + ("; ".join(notes) if notes else "none"),
        "",
        "## Gate (USD price returns, dose s-5..s-2)",
        "",
        f"- b {f(float(g['b']))}, DK t {f(float(g['t']), 2)}: condition 1 "
        f"{'met' if g['g1'] else 'not met'}",
        f"- permutation percentile of t {float(g['pct']):.1f}% (null 5th percentile "
        f"{f(float(np.nanpercentile(nu['t'], 5)), 2)}): condition 2 "
        f"{'met' if g['g2'] else 'not met'}",
        f"- book mean {f(float(bk.mean()), 4)}, Sharpe {f(float(g['sharpe']), 2)}, z "
        f"{f(float(g['z']), 2)} (bootstrap SE {se:.4f}): condition 3 "
        f"{'met' if g['g3'] else 'not met'}",
        f"- **{verdict}**",
        "",
        "## Cells",
        "",
        "| Cell | rows | markets | b | t | perm. pct of t | book mean | book Sharpe | z |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        cell("**Gate: USD, s-5..s-2**", rw, nu["t"]),
        cell("Local real (CPI), s-5..s-2", build(m["real"], years)),
        cell("Local nominal, s-5..s-2", build(m["nominal"], years)),
        cell("W64's gate dose s-4..s-1 (USD)", build(e, years, GATE), nu["t_gate"]),
        cell("No market dummies", rw, nu["t_nofe"], fe=False),
        cell("Without Malaysia", drop_market(rw, my)),
    ]
    for k, (a, c) in SPANS.items():
        L.append(cell(f"Outcome years {k}", w.span(rw, a, c), nu[f"t_{k}"]))
    nb, nt = nu["b"], nu["t"]
    L += [
        "",
        f"Fama-MacBeth: mean yearly slope {f(fm_b)}, NW 2 t {f(fm_t, 2)}.",
        "",
        f"Null (1,000 calendar-year permutations, seed {w.SEED_PERM}): mean b "
        f"{f(float(np.nanmean(nb)))}, mean t {f(float(np.nanmean(nt)), 2)}, SD "
        f"{float(np.nanstd(nt)):.2f}, 5th percentile {f(float(np.nanpercentile(nt, 5)), 2)}, "
        f"share t <= -2 {100 * float(np.mean(nt[np.isfinite(nt)] <= -2)):.1f}%; real b at "
        f"percentile {w.pct(float(g['b']), nb):.1f}; book mean at percentile "
        f"{w.pct(float(bk.mean()), nu['book']):.1f}; median rows per draw "
        f"{int(np.median(nrows))}.",
        "",
        f"Book: {len(bk)} years, mean {f(float(bk.mean()), 4)}, SD {float(bk.std(ddof=1)):.4f}, "
        f"worst year {worst} ({f(float(bk.min()), 3)}), positive in "
        f"{100 * float(np.mean(bk > 0)):.0f}% of years, turnover {turn:.2f}. Yearly: "
        + " ".join(f"{y}:{v:+.3f}" for y, v in zip(yb, bk, strict=True)),
    ]
    OUT.write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv and argv[0] == "dry":
        dry()
    else:
        run()


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
