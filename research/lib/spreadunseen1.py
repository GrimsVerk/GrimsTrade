"""spread-unseen-1: gate W79 `term-spread-unseen` (card `research/cards/spread-unseen-1.md`).

Own term spread S(m) = y10(m) - y1(m) (zero yields, continuous, month-end) predicting the own
10-year zero's excess return over cash, summed over m+2 .. m+13, on samples this repo has not
fitted: US McCulloch-Kwon 1952-01 .. 1990-01 and JP bootstrapped MoF zeros 1986-07 .. 2024-08.
OLS with Newey-West t (18 lags); 40 shifted calendars (k 25..103, odd, clean) and 40 IAAFT
surrogates per country; W79 passes only if both countries pass.

Usage: uv run python -I research/lib/spreadunseen1.py dry|real
Writes research/results/spread-unseen-1-dry.md or spread-unseen-1.md. Needs the zc-widen-1 and
zc-curve-1 caches (no download).
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import zccurve1 as zc  # noqa: E402
from wide27 import mi  # noqa: E402

RESULTS = HERE.parent / "results"
GAP = 2
H = 12
LAGS = 18
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEEDS = {"US": 7979, "JP": 7980}
SPANS = {"US": (mi(1952, 1), mi(1990, 1)), "JP": (mi(1986, 7), mi(2024, 8))}
LAST = mi(2025, 9)
ONE = zc.ONE
SIGN = 1

Curve = dict[int, dict[float, float]]


def spread(
    curve: Mapping[int, Mapping[float, float]], long_n: float = 10.0, short_n: float = 1.0
) -> dict[int, float]:
    """S(m) = y(long_n) - y(short_n), pp, where both exist."""
    return {m: c[long_n] - c[short_n] for m, c in curve.items() if long_n in c and short_n in c}


def excess(
    curve: Mapping[int, Mapping[float, float]], cash_n: float, n: float = 10.0
) -> dict[int, float]:
    """Monthly excess (decimal) of the n-year zero over cash at the cash_n zero, held t-1 .. t."""
    out: dict[int, float] = {}
    for t in sorted(curve):
        a, b = curve.get(t - 1), curve[t]
        if a is None or n not in a or cash_n not in a or n - ONE not in b:
            continue
        cash = math.exp(a[cash_n] / 1200.0) - 1.0
        out[t] = zc.zero_return(a[n], b[n - ONE], n) - cash
    return out


def outcome(e: Mapping[int, float], m: int, gap: int = GAP, h: int = H) -> float | None:
    """100 x sum of e over m+gap .. m+gap+h-1, None unless all months exist."""
    ms = range(m + gap, m + gap + h)
    if not all(t in e for t in ms):
        return None
    return 100.0 * sum(e[t] for t in ms)


def past(e: Mapping[int, float], m: int, h: int = 12) -> float | None:
    """c12: 100 x sum of e over m-h+1 .. m."""
    ms = range(m - h + 1, m + 1)
    if not all(t in e for t in ms):
        return None
    return 100.0 * sum(e[t] for t in ms)


def clean_shift(k: int, gap: int = GAP, h: int = H) -> bool:
    """The real outcome window of S(m - k) ends before the gate outcome window of m begins."""
    return -k + gap + h - 1 < gap


def nw(y: np.ndarray, x: np.ndarray, period: np.ndarray, lags: int = LAGS) -> tuple[float, float]:
    """(b, t) of the first column of x in OLS y ~ x (x holds the constant); Newey-West
    (Bartlett) over the integer period; scores summed per period (several rows per period
    allowed: the Driscoll-Kraay form)."""
    xtx_inv = np.linalg.inv(x.T @ x)
    beta = xtx_inv @ (x.T @ y)
    u = y - x @ beta
    sc = x * u[:, None]
    p0 = (period - period.min()).astype(int)
    full = np.zeros((int(p0.max()) + 1, x.shape[1]))
    np.add.at(full, p0, sc)
    s = full.T @ full
    for lag in range(1, lags + 1):
        w = 1.0 - lag / (lags + 1.0)
        g = full[lag:].T @ full[:-lag]
        s += w * (g + g.T)
    v = xtx_inv @ s @ xtx_inv
    return float(beta[0]), float(beta[0] / math.sqrt(v[0, 0]))


def fit(
    dose: Mapping[int, float],
    y: Mapping[int, float],
    rows: Sequence[int],
    shift: int = 0,
    ctrl: Mapping[int, float] | None = None,
    lags: int = LAGS,
) -> tuple[float, float, int]:
    """OLS y(m) ~ dose(m - shift) [+ ctrl(m)] + 1 on the rows where all exist; NW t."""
    ms = [m for m in rows if m - shift in dose and m in y and (ctrl is None or m in ctrl)]
    if len(ms) < 24:
        return math.nan, math.nan, len(ms)
    cols = [[dose[m - shift] for m in ms]]
    if ctrl is not None:
        cols.append([ctrl[m] for m in ms])
    cols.append([1.0] * len(ms))
    x = np.array(cols, dtype=float).T
    b, t = nw(np.array([y[m] for m in ms]), x, np.array(ms), lags)
    return b, t, len(ms)


def rank_high(true: float, others: Sequence[float]) -> int:
    """Rank of true among true + others, most positive = 1 (NaN others ignored)."""
    return 1 + sum(1 for o in others if not math.isnan(o) and o >= true)


def acf1(x: Sequence[float]) -> float:
    a = np.asarray(x, dtype=float) - float(np.mean(x))
    return float((a[1:] * a[:-1]).sum() / (a * a).sum())


def country_pass(b: float, t: float, r_shift: int, r_surr: int, surr_gating: bool) -> bool:
    return b > 0 and t >= 2.0 and r_shift <= 2 and (r_surr <= 2 or not surr_gating)


# ------------------------------------------------------------------ data (needs the cache)


def us_curve() -> Curve:  # pragma: no cover - needs the cache
    """McCulloch-Kwon (zc-widen-1 splice): 10y and 10y - 1/12 via `zccurve1.on_grid`, 1y and
    1/12 as printed."""
    import zcwiden1 as zw

    one, two = zw.us_mk_raw()
    spliced = {**{m: c for m, c in one.items() if m < zw.MK_SPLICE}, **two}
    out: Curve = {}
    for m, c in sorted(spliced.items()):
        g = zc.on_grid(c)
        d = {n: g[n] for n in (10.0, 10.0 - ONE, 5.0) if n in g}
        if 1.0 in c:
            d[1.0] = c[1.0]
        if 0.083 in c:
            d[ONE] = c[0.083]
        out[m] = d
    return out


def jp_curve() -> Curve:  # pragma: no cover - needs the cache
    import zcwiden1 as zw

    return {m: c for m, c in zw.jp_zero().items() if m <= LAST}


@dataclass
class Country:
    name: str
    dose: dict[int, float]
    dose5: dict[int, float]
    y: dict[int, float]
    y1: dict[int, float]  # m+1 .. m+12
    y_one: dict[int, float]  # m+2 only
    c12: dict[int, float]
    y_cash1y: dict[int, float]  # excess over the 1-year zero (US cell 8)
    rows: list[int]


def build(name: str, curve: Curve) -> Country:  # pragma: no cover - needs the cache
    curve = {m: c for m, c in curve.items() if m <= LAST}
    cash = ONE if name == "US" else 1.0
    e = excess(curve, cash)
    e1y = excess(curve, 1.0)
    dose = spread(curve)
    dose5 = spread(curve, 5.0, 1.0)
    lo, hi = SPANS[name]
    y: dict[int, float] = {}
    y1: dict[int, float] = {}
    yo: dict[int, float] = {}
    c12: dict[int, float] = {}
    yc: dict[int, float] = {}
    for m in range(lo - 120, hi + 1):
        for tgt, val in (
            (y, outcome(e, m)),
            (y1, outcome(e, m, 1)),
            (yo, outcome(e, m, GAP, 1)),
            (c12, past(e, m)),
            (yc, outcome(e1y, m)),
        ):
            if val is not None:
                tgt[m] = val
    rows = [m for m in range(lo, hi + 1) if m in dose and m in y]
    return Country(name, dose, dose5, y, y1, yo, c12, yc, rows)


def surrogates(c: Country) -> tuple[list[dict[int, float]], int]:  # pragma: no cover - cache
    from gatenull6 import iaaft_batch

    x = np.array([c.dose[m] for m in c.rows])[:, None]
    sur, used = iaaft_batch(np.random.default_rng(SEEDS[c.name]), x, N_SURR)
    return [dict(zip(c.rows, sur[:, 0, j].tolist(), strict=True)) for j in range(N_SURR)], used


def to_date(m: int) -> date:
    return date(m // 12, m % 12 + 1, 28)


def mstr(m: int) -> str:
    return f"{m // 12}-{m % 12 + 1:02d}"


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def dry(cs: Sequence[Country]) -> list[str]:  # pragma: no cover - needs the cache
    from gatenull6 import dry_run_line, regime_flag

    out = ["# spread-unseen-1 dry run (W79 `term-spread-unseen`)", ""]
    clean = all(clean_shift(k) for k in SHIFTS)
    out.append(f"Clean shifts (k = {SHIFTS[0]} .. {SHIFTS[-1]}, {len(SHIFTS)}): {clean}.")
    out.append("")
    for c in cs:
        s = [c.dose[m] for m in c.rows]
        yy = [c.y[m] for m in c.rows]
        a1 = acf1(s)
        _, used = surrogates(c)
        kept = [sum(1 for m in c.rows if m - k in c.dose) / len(c.rows) for k in SHIFTS]
        rf = regime_flag([to_date(m) for m in c.rows], s, yy, SIGN)
        out += [
            f"## {c.name}",
            "",
            f"- Rows {len(c.rows)}, {mstr(c.rows[0])} .. {mstr(c.rows[-1])}; "
            f"dose from {mstr(min(c.dose))}.",
            f"- S: mean {np.mean(s):.3f} pp, SD {np.std(s, ddof=1):.3f}; "
            f"y: mean {np.mean(yy):.3f}%, SD {np.std(yy, ddof=1):.3f}.",
            f"- acf1 of S on the gate rows {a1:.3f}: IAAFT "
            f"{'gating' if a1 >= 0.8 else 'not gating'}; IAAFT rounds used {used}.",
            f"- Shifted fits keep {min(kept):.3f} .. {max(kept):.3f} of the gate rows.",
            f"- {dry_run_line('W79 ' + c.name, rf, SIGN)}",
            "",
        ]
    return out


def real(cs: Sequence[Country]) -> list[str]:  # pragma: no cover - needs the cache
    from gatenull6 import dry_run_line, regime_flag

    out = ["# spread-unseen-1 real run (W79 `term-spread-unseen`)", ""]
    verdicts = []
    cells: list[str] = []
    for c in cs:
        b, t, n = fit(c.dose, c.y, c.rows)
        sd = float(np.std([c.dose[m] for m in c.rows], ddof=1))
        sh = [fit(c.dose, c.y, c.rows, k)[1] for k in SHIFTS]
        surs, _ = surrogates(c)
        su = [fit(s, c.y, c.rows)[1] for s in surs]
        a1 = acf1([c.dose[m] for m in c.rows])
        gating = a1 >= 0.8
        r_sh, r_su = rank_high(t, sh), rank_high(t, su)
        ok = country_pass(b, t, r_sh, r_su, gating)
        verdicts.append(ok)
        shv = np.array([v for v in sh if not math.isnan(v)])
        suv = np.array(su)
        rf = regime_flag(
            [to_date(m) for m in c.rows],
            [c.dose[m] for m in c.rows],
            [c.y[m] for m in c.rows],
            SIGN,
        )
        out += [
            f"## {c.name}: {'passes' if ok else 'fails'}",
            "",
            f"b {b:+.3f}% over twelve months per pp of spread "
            f"({b * sd:+.3f}% per SD of {sd:.3f} pp), "
            f"NW t {t:+.2f}, {n} rows; rank {r_sh} of 41 shifted, {r_su} of 41 IAAFT "
            f"({'gating' if gating else 'not gating'}, acf1 {a1:.3f}).",
            "",
            f"Shifted t: median {np.median(shv):+.2f}, SD {np.std(shv, ddof=1):.2f}, "
            f"share > +2 {np.mean(shv > 2):.2f}, share |t| >= 2 {np.mean(np.abs(shv) >= 2):.2f}. "
            f"IAAFT t: median {np.median(suv):+.2f}, SD {np.std(suv, ddof=1):.2f}, "
            f"share > +2 {np.mean(suv > 2):.2f}.",
            "",
            "Shifted t by k: "
            + ", ".join(f"{k}:{v:+.2f}" for k, v in zip(SHIFTS, sh, strict=True)),
            "",
            dry_run_line("W79 " + c.name, rf, SIGN),
            "",
        ]
        rho = []
        for k in (25, 49, 73, 97):
            ms = [m for m in c.rows if m - k in c.dose]
            r = np.corrcoef([c.dose[m] for m in ms], [c.dose[m - k] for m in ms])[0, 1]
            rho.append(f"k {k}: {r:+.2f}")
        lo, hi = SPANS[c.name]
        mid = mi(1971, 1) if c.name == "US" else mi(2005, 1)
        h1 = [m for m in c.rows if m < mid]
        h2 = [m for m in c.rows if m >= mid]
        rowsets: list[
            tuple[str, dict[int, float], dict[int, float], list[int], dict[int, float] | None, int]
        ] = [
            ("1. Outcome m+1 .. m+12", c.dose, c.y1, c.rows, None, LAGS),
            ("2. Dose y5 - y1", c.dose5, c.y, c.rows, None, LAGS),
            (f"3a. Rows to {mstr(mid - 1)}", c.dose, c.y, h1, None, LAGS),
            (f"3b. Rows from {mstr(mid)}", c.dose, c.y, h2, None, LAGS),
            ("4. + c12", c.dose, c.y, c.rows, c.c12, LAGS),
            ("5. One month (m+2), NW 3", c.dose, c.y_one, c.rows, None, 3),
        ]
        if c.name == "JP":
            rowsets.append(
                (
                    "6. Without rows 1986-07 .. 1990-12",
                    c.dose,
                    c.y,
                    [m for m in c.rows if m >= mi(1991, 1)],
                    None,
                    LAGS,
                )
            )
        else:
            rowsets.append(
                (
                    "8. Excess over the 1-year zero (JP's cash)",
                    c.dose,
                    c.y_cash1y,
                    c.rows,
                    None,
                    LAGS,
                )
            )
        cells.append(f"| **{c.name} gate** | {b:+.3f} | **{t:+.2f}** | {n} |")
        for lab, d, yy, rr, ct, lg in rowsets:
            bb, tt, nn = fit(d, yy, rr, 0, ct, lg)
            cells.append(f"| {c.name} {lab} | {bb:+.3f} | {tt:+.2f} | {nn} |")
        cells.append(f"| {c.name} 9. rho_k of S | {', '.join(rho)} | | |")
    # 7. two-country stack
    ys, xs, ps = [], [], []
    for i, c in enumerate(cs):
        for m in c.rows:
            ys.append(c.y[m])
            xs.append([c.dose[m], 1.0, float(i == 1)])
            ps.append(m)
    bs, ts = nw(np.array(ys), np.array(xs), np.array(ps))
    lab7 = "7. Two-country stack (country dummy, NW 18 on month sums)"
    cells.append(f"| {lab7} | {bs:+.3f} | {ts:+.2f} | {len(ys)} |")
    w = all(verdicts)
    vu, vj = ("pass" if v else "fail" for v in verdicts)
    out += [
        f"## W79: {'PASSES (kill-only)' if w else 'fails'} (US {vu}, JP {vj})",
        "",
        "| Cell (% over twelve months per pp of spread) | b | t | rows |",
        "|---|---:|---:|---:|",
        *cells,
        "",
    ]
    return out


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    cs = [build("US", us_curve()), build("JP", jp_curve())]
    lines = dry(cs) if arg == "dry" else real(cs)
    name = "spread-unseen-1-dry.md" if arg == "dry" else "spread-unseen-1.md"
    (RESULTS / name).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "dry")
