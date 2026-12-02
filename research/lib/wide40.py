"""Lane wide-40: Wright's (2011) level claim on W66's panel (card: research/cards/wide-40.md; no
gate, descriptive only).

The card argues, before any number, that every tradable consequence of a term-premium level on
this panel is W66's realised relative excess return (already spent). What is computed here is
descriptive: (A) the level relation itself, relative term spread at entry on the uncertainty
dose; (B) W66's outcome split into relative carry C and relative capital K (y = C + K); (C) the
relative spread's change over the outcome window. Doses, rows, fit and nulls are W66's
(`wide39`, `inflmemxc1`), imported unchanged.

    uv run python -I research/lib/wide40.py   # the one run -> results/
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
import wide39 as w39  # noqa: E402
from wide30 import detrend  # noqa: E402

RESULTS = HERE.parent / "results"
GATE = ix.GATE
SEED_SP = 6768
N_SP = 1000
ENTRY = 2  # S(i, m) uses the yields of month m + 2 (the first outcome month m + 3 starts there)

Panel = dict[str, dict[int, float]]
Row = tuple[str, int, float, float, float]


def carry_capital(
    ex: Mapping[str, Mapping[int, float]],
    ly: Mapping[str, Mapping[int, float]],
    sr: Mapping[str, Mapping[int, float]],
) -> tuple[Panel, Panel]:
    """Split monthly bond excess e(t) (%) into carry(t) = (ly(t-1) - sr(t-1)) / 12 and
    capital(t) = e(t) - carry(t), on the months where e and both rates of t-1 exist."""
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


def spread_at(
    ly: Mapping[str, Mapping[int, float]], sr: Mapping[str, Mapping[int, float]], lead: int
) -> Panel:
    """s(i, m) = ly(i, m + lead) - sr(i, m + lead) (% a year), keyed by the row month m."""
    return {c: {t - lead: v - sr[c][t] for t, v in ly[c].items() if t in sr.get(c, {})} for c in ly}


def with_outcome(
    rows: Sequence[Row], s: Mapping[str, Mapping[int, float]], first: int, last: int
) -> list[Row]:
    """Rows with y replaced by the sum of s over m + first .. m + last (dropped if any missing);
    controls kept."""
    out: list[Row] = []
    for c, m, _, c12, c36 in rows:
        v = ix.wsum(s.get(c, {}), m + first, m + last)
        if not math.isnan(v):
            out.append((c, m, v, c12, c36))
    return out


def with_level(rows: Sequence[Row], s: Mapping[str, Mapping[int, float]]) -> list[Row]:
    """Rows with y replaced by s(i, m) (dropped where undefined)."""
    return [(c, m, s[c][m], a, b) for c, m, _, a, b in rows if m in s.get(c, {})]


def with_change(rows: Sequence[Row], s: Mapping[str, Mapping[int, float]], h: int) -> list[Row]:
    """Rows with y replaced by s(i, m + h) - s(i, m) (dropped where either is undefined)."""
    out: list[Row] = []
    for c, m, _, a, b in rows:
        sc = s.get(c, {})
        if m in sc and m + h in sc:
            out.append((c, m, sc[m + h] - sc[m], a, b))
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import panelnull

    cpi, ex, ly, sr = ix.load()
    unc = {c: w39.country_unc(cpi[c]) for c in GATE}
    own = {c: detrend(unc[c]) for c in GATE}
    dose = ix.demean(own, GATE)
    lvl = ix.demean({c: {m: v for m, v in unc[c].items() if m in own[c]} for c in GATE}, GATE)
    rel = ix.relative(ex, GATE)
    grows = ix.rows_for(rel, dose, *ix.ROWS)
    car, cap = carry_capital({c: ex[c] for c in GATE}, ly, sr)
    rcar, rcap = ix.relative(car, GATE), ix.relative(cap, GATE)
    s_rel = ix.relative(spread_at(ly, sr, 0), GATE)  # relative spread by calendar month
    s_entry = {c: {t - ENTRY: v for t, v in s.items()} for c, s in s_rel.items()}

    a0, a1 = ix.GAP, ix.GAP + ix.H - 1
    rows_a = with_level(grows, s_entry)
    rows_c = with_outcome(grows, rcar, a0, a1)
    rows_k = with_outcome(grows, rcap, a0, a1)
    rows_ds = with_change(grows, s_entry, ix.H)
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    nod = ix.FitSpec(controls=False)
    s_rows: Panel = {}
    for c, m, v, _, _ in rows_a:
        s_rows.setdefault(c, {})[m] = v
    sps: dict[str, tuple[np.ndarray, np.ndarray, list[str], int, np.ndarray]] = {}
    for name, d in (("D", dose), ("L", lvl)):
        g, mask, cs, m0 = w39.to_grid(d)
        sps[name] = (
            g,
            mask,
            cs,
            m0,
            w39.shared_phase(np.random.default_rng(SEED_SP), g, mask, N_SP),
        )

    def describe(
        label: str, rows: Sequence[Row], name: str, spec: ix.FitSpec | None = None
    ) -> tuple[str, float, float, int]:
        d = dose if name == "D" else lvl
        b, t, n = ix.fit(rows, d, spec=spec)
        ts = [ix.fit(rows, d, k, spec)[1] for k in ix.SHIFTS]
        _, mask, cs, m0, spa = sps[name]
        tsp = [ix.fit(rows, w39.grid_dose(spa, mask, cs, m0, k), spec=spec)[1] for k in range(N_SP)]
        a = np.abs(np.array([v for v in tsp if not math.isnan(v)]))
        say(
            f"| {label} | {name} | {b:+.3f} | {t:+.2f} | {n} | {ix.rank_high(t, ts)} | "
            f"{np.nanmedian(ts):+.2f} | {w39.percentile(t, tsp):.1f} | {np.mean(a >= 2):.1%} | "
            f"{np.quantile(a, 0.95):.2f} |"
        )
        return label, b, t, n

    sd_d = float(np.std([dose[r[0]][r[1]] for r in grows], ddof=1))
    sd_l = float(np.std([lvl[r[0]][r[1]] for r in grows], ddof=1))
    say("## Descriptive cells (card: no gate; never a pass or kill)")
    say()
    say(
        f"W66 gate rows {len(grows)}; rows with S {len(rows_a)}, with C {len(rows_c)}, with K "
        f"{len(rows_k)}, with dS {len(rows_ds)}. D SD {sd_d:.3f}, "
        f"L SD {sd_l:.3f}; pooled acf1 of S on the rows "
        f"{ix.pooled_acf(s_rows, *ix.ROWS):.3f}."
    )
    say()
    say(
        "| Cell | dose | b | DK t | rows | shifted rank (1 = highest of 41) | shifted median t | "
        "shared-phase percentile | P(abs t >= 2) | 95% abs t |"
    )
    say("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    describe("A1 relative spread S at entry (% a year), dummies only", rows_a, "D", nod)
    describe("A2 relative spread S at entry (% a year), dummies only", rows_a, "L", nod)
    res: dict[tuple[str, str], float] = {}
    for name in ("D", "L"):
        for lab, rs in (
            ("y (W66 outcome)", grows),
            ("C relative carry", rows_c),
            ("K relative capital", rows_k),
        ):
            _, b, _, _ = describe(f"B {lab}, m+3..m+14, gate spec", rs, name)
            res[(name, lab[0])] = b
    describe("C dS = S(m+14) - S(m+2), gate spec", rows_ds, "D")
    say()
    same = len(rows_c) == len(rows_k) == len(grows)
    for name in ("D", "L"):
        by, bc, bk = res[(name, "y")], res[(name, "C")], res[(name, "K")]
        say(
            f"Decomposition check ({name}): b_y {by:+.3f} = b_C {bc:+.3f}"
            f" + b_K {bk:+.3f} (sum {bc + bk:+.3f}; same rows: {same})."
        )
    say()
    say(
        "Units: A in percentage points of relative spread per unit of dose; B and C in % over "
        "twelve months per unit (dS in points)."
    )

    def cell(rs: Sequence[Sequence[object]]) -> tuple[float, Sequence[float], int]:
        _, t, n = ix.fit(rs, dose, spec=nod)
        return t, [ix.fit(rs, dose, k, nod)[1] for k in ix.SHIFTS], n

    say()
    say("A1's panel diagnostic:")
    say()
    for s in panelnull.diagnostic_block(rows_a, dose, ix.SHIFTS, cell, ix.window):
        say(s)
    out = RESULTS / "inflation-uncertainty-level.md"
    out.write_text(
        "# wide-40: Wright's level claim on W66's panel, descriptive output (no gate)\n\n"
        "Lane wide-40, card `research/cards/wide-40.md`; produced by `research/lib/wide40.py` "
        "(the one run). Statistics only, no levels.\n\n" + "\n".join(lines) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
