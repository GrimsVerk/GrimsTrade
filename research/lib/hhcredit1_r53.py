"""Lane hh-credit-1: replication R53 of W53 `hh-credit` on JST R6, annual, outcome years
1880-1977 (research/cards/hh-credit-1.md, fixed before W53's run; run only because W53 passed).

HH(i, s) = 100 thh / gdp; x(i, s) = HH(i, s) - HH(i, s - 3); D = x minus the year's
cross-country mean. Outcome: the JST local equity excess (ln(1 + eq_tr) - ln(1 + bill_rate)) of
year s + 2 minus the mean over the other JST countries with a value; controls the same relative
excess of year s + 1 and of years s - 1 .. s + 1; country dummies; DK by signal year, 2 lags.
Disrupted country-years (jstgates1.dropped: war, closure, hyperinflation, interpolation) are
removed from the excess panel before the cross-country mean. 40 IAAFT surrogates per country
(seed 5354). Pass: b < 0, t <= -2, -t among the 2 highest of 41.

    uv run python -I research/lib/hhcredit1_r53.py  # -> results/hh-credit-r53.md
"""

from __future__ import annotations

import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatepower as gp  # noqa: E402
import hhcredit1 as h  # noqa: E402
from wide25 import null_stats  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "hh-credit-r53.md"
Y0, Y1 = 1880, 1977  # outcome years
LAG = 2  # outcome year = s + LAG
LAGS = 2
SEED = 5354
VARS = ["thh", "gdp", "eq_tr", "bill_rate", "cpi"]

Panel = dict[str, dict[int, float]]
Row = tuple[str, int, float, float, float]  # (country, s, y, c1, c3)


def ratio_change(thh: Panel, gdp: Panel, window: int = 3) -> Panel:
    """x(i, s) = 100 thh/gdp at s minus at s - window (both defined, gdp > 0)."""
    out: Panel = {}
    for iso, t in thh.items():
        g = gdp.get(iso, {})
        hh = {y: 100.0 * v / g[y] for y, v in t.items() if g.get(y, 0.0) > 0}
        out[iso] = {y: v - hh[y - window] for y, v in hh.items() if y - window in hh}
    return out


def relative(ex: Panel) -> Panel:
    """ex(i, y) minus the mean over the other countries with a value in y."""
    years = sorted({y for s in ex.values() for y in s})
    out: Panel = {c: {} for c in ex}
    for y in years:
        have = [(c, s[y]) for c, s in ex.items() if y in s]
        if len(have) < 2:
            continue
        tot = sum(v for _, v in have)
        for c, v in have:
            out[c][y] = v - (tot - v) / (len(have) - 1)
    return out


def rows_for(e: Panel, dose: Panel, y0: int = Y0, y1: int = Y1, lag: int = LAG) -> list[Row]:
    """(i, s, y = e(s+lag), c1 = e(s+lag-1), c3 = e(s+lag-3 .. s+lag-1)) for every (i, s) with
    D defined, y0 <= s + lag <= y1, and all four excess years present."""
    out: list[Row] = []
    for i in sorted(dose):
        ei = e.get(i, {})
        for s in sorted(dose[i]):
            yo = s + lag
            if not y0 <= yo <= y1:
                continue
            need = [yo, yo - 1, yo - 2, yo - 3]
            if any(k not in ei for k in need):
                continue
            out.append((i, s, ei[yo], ei[yo - 1], ei[yo - 1] + ei[yo - 2] + ei[yo - 3]))
    return out


def fit(rows: Sequence[Row], dose: Mapping[str, Mapping[int, float]]) -> tuple[float, float, int]:
    """(b in % per pp of D, DK t by signal year (2 lags), rows) of 100 y ~ D + c1 + c3 +
    country dummies."""
    cs = sorted({r[0] for r in rows})
    ci = {c: j for j, c in enumerate(cs)}
    x = np.zeros((len(rows), 3 + len(cs)))
    y = np.empty(len(rows))
    per = np.empty(len(rows), dtype=int)
    for n, (i, s, yy, c1, c3) in enumerate(rows):
        x[n, :3] = (dose[i][s], c1, c3)
        x[n, 3 + ci[i]] = 1.0
        y[n] = 100.0 * yy
        per[n] = s
    b, t = gp.dk_fit(x, y, per, LAGS, 0)
    return b, t, len(rows)


def main() -> None:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), VARS)
    p = {v: {iso: {d.year: x for d, x in ser} for iso, ser in j[v].items()} for v in VARS}
    dose = h.demean(ratio_change(p["thh"], p["gdp"]))
    ex = jg.excess(p["eq_tr"], p["bill_rate"])
    clean: Panel = {}
    for iso, s in ex.items():
        hyper = jg.hyper_years(p["cpi"].get(iso, {}))
        clean[iso] = {y: v for y, v in s.items() if not jg.dropped(iso, y, hyper)}
    e = relative(clean)
    rows = rows_for(e, dose)
    used = {r[0] for r in rows}
    b, t, n = fit(rows, dose)
    st = [fit(rows, s)[1] for s in h.surrogates(dose, seed=SEED)]
    r = h.rank_low(t, st)
    ok = b < 0 and t <= -2 and r <= 2
    sd = float(np.std([dose[q[0]][q[1]] for q in rows], ddof=1))
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# R53 `hh-credit` replication on JST R6 (hh-credit-1), run {now} UTC", ""]
    lines.append(
        f"Rows {n}, {len(used)} countries, signal years {min(q[1] for q in rows)} .. "
        f"{max(q[1] for q in rows)} (outcome years {min(q[1] for q in rows) + LAG} .. "
        f"{max(q[1] for q in rows) + LAG}); SD of D over rows {sd:.2f} pp; pooled acf of D lag 1 "
        f"{h.pooled_acf(dose, 1):+.3f}."
    )
    lines.append("")
    lines.append("| Country | rows | first-last s |")
    lines.append("|---|---:|---|")
    for c in sorted(used):
        ss = [q[1] for q in rows if q[0] == c]
        lines.append(f"| {c} | {len(ss)} | {min(ss)}-{max(ss)} |")
    lines.append("")
    lines.append(
        f"**b {h.fmt(b, 3)}% per pp of D ({h.fmt(b * sd, 3)}% per SD), DK t {h.fmt(t)}; -t rank "
        f"{r} of {1 + len(st)} IAAFT surrogates; R53 {'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(f"IAAFT surrogate null (seed {SEED}): {h.spread(null_stats(st))}.")
    lines.append("")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
