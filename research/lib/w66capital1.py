"""Lane w66-capital-1: where W66's capital part comes from (card: research/cards/w66-capital-1.md;
descriptive only, no gate).

W66's relative 10-year excess y = C + K (carry + capital, wide-40). Here K is split exactly into a
short-rate part Kr and a spread part Ks (Shapley over the 10-year yield change = 3-month change +
10y-3m spread change, on the par-bond rebuild), and the pooled slopes of y, C, K, Kr, Ks on W66's
dose D and W63's dose A are attributed exactly (Frisch-Waugh-Lovell weights) to the calendar
years in which the returns were earned and to the countries. Data, rows, doses and fit are W63's
and W66's (`inflmemxc1`, `wide39`), imported unchanged. `carry_capital` is copied from #294's
`research/lib/wide40.py` (lane wide-40, not merged when this lane started).

    uv run python -I research/lib/w66capital1.py   # the one run -> results/
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import inflmemxc1 as ix  # noqa: E402
from long_x import par_price  # noqa: E402
from wide27 import mi  # noqa: E402

RESULTS = HERE.parent / "results"
GATE = ix.GATE
MATURITY = 10.0
SEED_D = 6869
SEED_A = 6870
N_SP = 1000
EPISODES = ((1991, 2007), (2008, 2019), (2020, 2025))
YEARS_OUT = ((2021, 2021), (2022, 2022), (2023, 2023), (2021, 2023))
ROW_EPISODES = (
    (mi(1991, 1), mi(2007, 12)),
    (mi(2008, 1), mi(2019, 12)),
    (mi(2020, 1), mi(2024, 7)),
)
LATE = mi(2020, 1)

Panel = dict[str, dict[int, float]]
Row = tuple[str, int, float, float, float]


# ------------------------------------------------------------------ outcome parts


def carry_capital(
    ex: Mapping[str, Mapping[int, float]],
    ly: Mapping[str, Mapping[int, float]],
    sr: Mapping[str, Mapping[int, float]],
) -> tuple[Panel, Panel]:
    """Copied from wide40.carry_capital (lane wide-40, #294). Split monthly bond excess e(t) (%)
    into carry(t) = (ly(t-1) - sr(t-1)) / 12 and capital(t) = e(t) - carry(t), on the months
    where e and both rates of t-1 exist."""
    car: Panel = {}
    cap: Panel = {}
    for c, s in ex.items():
        car[c], cap[c] = {}, {}
        for t, e in s.items():
            if t - 1 in ly.get(c, {}) and t - 1 in sr.get(c, {}):
                k = (ly[c][t - 1] - sr[c][t - 1]) / 12.0
                car[c][t] = k
                cap[c][t] = e - k
    return car, cap


def price_change(y0: float, dy: float, maturity: float = MATURITY) -> float:
    """G(dy) in %: capital return of the month on a par bond bought at y0 (% a year) when the
    yield moves by dy (points), the bond one month shorter (long_x.bond_step's price part)."""
    return 100.0 * (par_price(y0 / 100.0, (y0 + dy) / 100.0, maturity - 1.0 / 12.0) - 1.0)


def shapley_split(y0: float, dr: float, ds: float) -> tuple[float, float]:
    """(Kr, Ks): exact two-factor Shapley split of G(dr + ds), both orders averaged."""
    g = price_change(y0, dr + ds)
    gr, gs = price_change(y0, dr), price_change(y0, ds)
    return 0.5 * (gr + g - gs), 0.5 * (gs + g - gr)


def rate_spread_parts(
    months: Mapping[str, Mapping[int, float]],
    ly: Mapping[str, Mapping[int, float]],
    sr: Mapping[str, Mapping[int, float]],
) -> tuple[Panel, Panel]:
    """(Kr, Ks) by country and month t for the months t in `months` where ly and sr exist at t-1
    and t."""
    kr: Panel = {}
    ks: Panel = {}
    for c, s in months.items():
        kr[c], ks[c] = {}, {}
        lc, sc = ly.get(c, {}), sr.get(c, {})
        for t in s:
            if t - 1 in lc and t in lc and t - 1 in sc and t in sc:
                dr = sc[t] - sc[t - 1]
                ds = (lc[t] - sc[t]) - (lc[t - 1] - sc[t - 1])
                kr[c][t], ks[c][t] = shapley_split(lc[t - 1], dr, ds)
    return kr, ks


def with_outcome(
    rows: Sequence[Row], s: Mapping[str, Mapping[int, float]], first: int, last: int
) -> list[Row]:
    """Rows with y replaced by the sum of s over m + first .. m + last (dropped if any missing);
    controls kept (as wide40.with_outcome)."""
    out: list[Row] = []
    for c, m, _, c12, c36 in rows:
        v = ix.wsum(s.get(c, {}), m + first, m + last)
        if not math.isnan(v):
            out.append((c, m, v, c12, c36))
    return out


def change(rows: Sequence[Row], s: Mapping[str, Mapping[int, float]], a: int, b: int) -> list[Row]:
    """Rows with y replaced by s(i, m + b) - s(i, m + a) (dropped where either is undefined)."""
    out: list[Row] = []
    for c, m, _, c12, c36 in rows:
        sc = s.get(c, {})
        if m + a in sc and m + b in sc:
            out.append((c, m, sc[m + b] - sc[m + a], c12, c36))
    return out


# ------------------------------------------------------------------ exact attribution


def fwl_weights(
    rows: Sequence[Row], dose: Mapping[str, Mapping[int, float]], controls: bool = True
) -> dict[tuple[str, int], float]:
    """w(i, m) with b = sum w * y for the OLS slope of y on the dose [+ c12 + c36] + country
    dummies (inflmemxc1.fit's point estimate), rows where the dose is defined."""
    keep = [r for r in rows if r[1] in dose.get(r[0], {})]
    cs = sorted({r[0] for r in keep})
    ci = {c: j for j, c in enumerate(cs)}
    nz = (2 if controls else 0) + len(cs)
    z = np.zeros((len(keep), nz))
    x = np.empty(len(keep))
    for n, (c, m, _, c12, c36) in enumerate(keep):
        x[n] = dose[c][m]
        j = 0
        if controls:
            z[n, 0], z[n, 1] = c12, c36
            j = 2
        z[n, j + ci[c]] = 1.0
    coef, *_ = np.linalg.lstsq(z, x, rcond=None)
    xr = x - z @ coef
    w = xr / float(xr @ xr)
    return {(r[0], r[1]): float(v) for r, v in zip(keep, w, strict=True)}


def attribute(
    weights: Mapping[tuple[str, int], float],
    r: Mapping[str, Mapping[int, float]],
    first: int,
    last: int,
) -> dict[tuple[str, int], float]:
    """Contribution to b by (country, calendar return month t): sum over rows (i, m) whose
    window m+first..m+last holds t of w(i, m) * r(i, t). Sums to sum_i w_i * y_i exactly."""
    out: dict[tuple[str, int], float] = {}
    for (c, m), w in weights.items():
        rc = r.get(c, {})
        for t in range(m + first, m + last + 1):
            out[(c, t)] = out.get((c, t), 0.0) + w * rc[t]
    return out


def by_years(
    contrib: Mapping[tuple[str, int], float],
    y0: int,
    y1: int,
    country: str | None = None,
) -> float:
    """Sum of the contributions with return month in calendar years y0..y1 (one country or all)."""
    lo, hi = mi(y0, 1), mi(y1, 12)
    return sum(
        v for (c, t), v in contrib.items() if lo <= t <= hi and (country is None or c == country)
    )


def overlaps(m: int, y0: int, y1: int, first: int, last: int) -> bool:
    """True if the window m+first..m+last holds any month of calendar years y0..y1."""
    return m + first <= mi(y1, 12) and m + last >= mi(y0, 1)


# ------------------------------------------------------------------ the run


def main() -> None:  # pragma: no cover - needs the cache
    import wide39 as w39
    from wide30 import detrend

    cpi, ex, ly, sr = ix.load()
    a0, a1 = ix.GAP, ix.GAP + ix.H - 1
    own_d = {c: detrend(w39.country_unc(cpi[c])) for c in GATE}
    dose_d = ix.demean(own_d, GATE)
    alpha = {c: ix.country_stats(cpi[c], "dfa") for c in ix.WITH_US}
    own_a = {c: detrend(alpha[c]) for c in ix.WITH_US}
    dose_a = ix.demean({c: own_a[c] for c in GATE}, GATE)
    rel = ix.relative(ex, GATE)
    grows = ix.rows_for(rel, dose_d, *ix.ROWS)
    arows = ix.rows_for(rel, dose_a, *ix.ROWS)
    car, cap = carry_capital({c: ex[c] for c in ix.WITH_US}, ly, sr)
    kr, ks = rate_spread_parts(cap, ly, sr)
    err = max(abs(kr[c][t] + ks[c][t] - cap[c][t]) for c in kr for t in kr[c])
    parts = {
        "y": rel,
        "C": ix.relative(car, GATE),
        "K": ix.relative(cap, GATE),
        "Kr": ix.relative(kr, GATE),
        "Ks": ix.relative(ks, GATE),
    }
    names = ("y", "C", "K", "Kr", "Ks")
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    say("## Rows and the split")
    say()
    say(
        f"W66 gate rows (dose D) {len(grows)}; W63 gate rows (dose A) {len(arows)}; same (i, m): "
        f"{[r[:2] for r in grows] == [r[:2] for r in arows]}. Max |Kr + Ks - capital| over all "
        f"country-months {err:.2e} (% a month)."
    )
    outs: dict[str, list[Row]] = {}
    for n in names:
        outs[n] = grows if n == "y" else with_outcome(grows, parts[n], a0, a1)
    say(
        "Rows with each outcome: "
        + ", ".join(f"{n} {len(outs[n])}" for n in names)
        + f" (all equal {len(set(len(v) for v in outs.values())) == 1})."
    )
    say()

    def null_cols(rows: Sequence[Row], dose: Panel, spa: np.ndarray, mask, cs, m0) -> str:
        b, t, _ = ix.fit(rows, dose)
        ts = [ix.fit(rows, dose, k)[1] for k in ix.SHIFTS]
        tsp = [ix.fit(rows, w39.grid_dose(spa, mask, cs, m0, k))[1] for k in range(N_SP)]
        a = np.abs(np.array([v for v in tsp if not math.isnan(v)]))
        return (
            f"{ix.rank_high(t, ts)} | {w39.percentile(t, tsp):.1f} | {np.mean(a >= 2):.1%} | "
            f"{np.quantile(a, 0.95):.2f}"
        )

    for label, dose, seed in (("D (W66)", dose_d, SEED_D), ("A (W63)", dose_a, SEED_A)):
        rows_n = {n: [r for r in outs[n] if r[1] in dose.get(r[0], {})] for n in names}
        g, mask, cs, m0 = w39.to_grid(dose)
        spa = w39.shared_phase(np.random.default_rng(seed), g, mask, N_SP)
        sd = float(np.std([dose[r[0]][r[1]] for r in rows_n["y"]], ddof=1))
        say(f"## Dose {label}: SD on the rows {sd:.3f}")
        say()
        say("### 1. Pooled gate fits (% over twelve months per unit of dose)")
        say()
        say(
            "| Outcome | b | DK t | rows | shifted rank (1 = highest of 41) | shared-phase "
            "percentile | P(abs t >= 2) | 95% abs t |"
        )
        say("|---|---:|---:|---:|---:|---:|---:|---:|")
        full: dict[str, float] = {}
        for n in names:
            b, t, nr = ix.fit(rows_n[n], dose)
            full[n] = b
            extra = (
                null_cols(rows_n[n], dose, spa, mask, cs, m0)
                if n in ("Kr", "Ks")
                else "- | - | - | -"
            )
            say(f"| {n} | {b:+.3f} | {t:+.2f} | {nr} | {extra} |")
        say()
        say(
            f"Identity: b_y {full['y']:+.3f} = b_C + b_K {full['C'] + full['K']:+.3f}; "
            f"b_K {full['K']:+.3f} = b_Kr + b_Ks {full['Kr'] + full['Ks']:+.3f}."
        )
        lv = {c: {t: v for t, v in ly[c].items()} for c in GATE}
        sv = {c: {t: v for t, v in sr[c].items()} for c in GATE}
        sp = {c: {t: v - sv[c][t] for t, v in lv[c].items() if t in sv[c]} for c in GATE}
        for nm, s in (("dR (3-month rate)", sv), ("dS (10y-3m spread)", sp), ("dL (10-year)", lv)):
            rs = change(rows_n["y"], ix.relative(s, GATE), a0 - 1, a1)
            b, t, nr = ix.fit(rs, dose)
            say(
                f"- relative {nm} change m+2 -> m+14, points per unit: "
                f"b {b:+.3f}, t {t:+.2f}, rows {nr}"
            )
        say()

        con = {n: attribute(fwl_weights(rows_n[n], dose), parts[n], a0, a1) for n in names}
        tot = {n: sum(con[n].values()) for n in names}
        say(
            "### 2. Exact attribution of the pooled b to the calendar year the return was earned "
            "(FWL)"
        )
        say()
        say(
            "Check sum of contributions = pooled b: "
            + ", ".join(f"{n} {tot[n]:+.3f} vs {full[n]:+.3f}" for n in names)
            + "."
        )
        say()
        say("| Return months | " + " | ".join(names) + " | share of b_K |")
        say("|---|" + "---:|" * (len(names) + 1))
        spans = [*EPISODES, (2020, 2020), *YEARS_OUT, (2024, 2025)]
        for y0, y1 in spans:
            v = [by_years(con[n], y0, y1) for n in names]
            lab = f"{y0}" if y0 == y1 else f"{y0}-{y1}"
            say(f"| {lab} | " + " | ".join(f"{x:+.3f}" for x in v) + f" | {v[2] / tot['K']:.0%} |")
        say()
        say(
            "By year (K, Kr, Ks): "
            + "; ".join(
                f"{y} {by_years(con['K'], y, y):+.2f} ({by_years(con['Kr'], y, y):+.2f} / "
                f"{by_years(con['Ks'], y, y):+.2f})"
                for y in range(1991, 2026)
            )
            + "."
        )
        say()

        say("### 3. Episode refits (rows by row month m, gate spec)")
        say()
        say("| Rows m | " + " | ".join(f"{n} b (t)" for n in ("y", "K", "Kr", "Ks")) + " | rows |")
        say("|---|---:|---:|---:|---:|---:|")
        for lo, hi in ROW_EPISODES:
            cells, nr = [], 0
            for n in ("y", "K", "Kr", "Ks"):
                b, t, nr = ix.fit([r for r in rows_n[n] if lo <= r[1] <= hi], dose)
                cells.append(f"{b:+.2f} ({t:+.2f})")
            say(
                f"| {lo // 12}-{lo % 12 + 1:02d}..{hi // 12}-{hi % 12 + 1:02d} | "
                + " | ".join(cells)
                + f" | {nr} |"
            )
        say()
        say("### 4. Leave-year-out refits (drop rows whose window m+3..m+14 holds any month of Y)")
        say()
        say(
            "| Without Y | "
            + " | ".join(f"{n} b (t)" for n in ("y", "K", "Kr", "Ks"))
            + " | rows |"
        )
        say("|---|---:|---:|---:|---:|---:|")
        for y0, y1 in YEARS_OUT:
            cells, nr = [], 0
            for n in ("y", "K", "Kr", "Ks"):
                b, t, nr = ix.fit(
                    [r for r in rows_n[n] if not overlaps(r[1], y0, y1, a0, a1)], dose
                )
                cells.append(f"{b:+.2f} ({t:+.2f})")
            lab = f"{y0}" if y0 == y1 else f"{y0}-{y1}"
            say(f"| {lab} | " + " | ".join(cells) + f" | {nr} |")
        say()
        say("### 5. Per country")
        say()
        say(
            "| Country | rows | FWL K (Kr / Ks) | of which returns < 2020: K (Kr / Ks) | "
            "returns 2020-2025: K (Kr / Ks) | own fit t: y, K, Kr, Ks |"
        )
        say("|---|---:|---|---|---|---|")
        for c in GATE:

            def three(y0: int, y1: int, c: str = c, con: dict = con) -> str:  # type: ignore[type-arg]
                k, r_, s_ = (by_years(con[n], y0, y1, c) for n in ("K", "Kr", "Ks"))
                return f"{k:+.2f} ({r_:+.2f} / {s_:+.2f})"

            ts = []
            for n in ("y", "K", "Kr", "Ks"):
                ts.append(f"{ix.fit([r for r in rows_n[n] if r[0] == c], dose)[1]:+.2f}")
            nr = sum(1 for r in rows_n["y"] if r[0] == c)
            say(
                f"| {c} | {nr} | {three(1991, 2025)} | {three(1991, 2019)} | "
                f"{three(2020, 2025)} | {', '.join(ts)} |"
            )
        say()

    # W60 analogue: US, local excess, own DFA dose (not demeaned), constant
    say(
        "## W60 analogue (US OECD rebuild, local excess, own-detrended DFA dose; not W60's outcome)"
    )
    say()
    us_dose = {"US": own_a["US"]}
    lparts = {
        "y": {"US": ex["US"]},
        "C": {"US": car["US"]},
        "K": {"US": cap["US"]},
        "Kr": {"US": kr["US"]},
        "Ks": {"US": ks["US"]},
    }
    urows = ix.rows_for(lparts["y"], us_dose, *ix.ROWS)
    say(f"Rows {len(urows)}.")
    say()
    say("| Outcome | b | NW t | rows | FWL 2021-2023 | FWL 2020-2025 | FWL 1991-2019 |")
    say("|---|---:|---:|---:|---:|---:|---:|")
    for n in names:
        rs = urows if n == "y" else with_outcome(urows, lparts[n], a0, a1)
        b, t, nr = ix.fit(rs, us_dose)
        cu = attribute(fwl_weights(rs, us_dose), lparts[n], a0, a1)
        say(
            f"| {n} | {b:+.3f} | {t:+.2f} | {nr} | {by_years(cu, 2021, 2023):+.3f} | "
            f"{by_years(cu, 2020, 2025):+.3f} | {by_years(cu, 1991, 2019):+.3f} |"
        )
    out = RESULTS / "w66-capital-split.md"
    out.write_text(
        "# w66-capital-1: W66's capital part by episode, country and source (descriptive)\n\n"
        "Lane w66-capital-1, card `research/cards/w66-capital-1.md`; produced by "
        "`research/lib/w66capital1.py` (the one run). Statistics only, no levels.\n\n"
        + "\n".join(lines)
        + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
