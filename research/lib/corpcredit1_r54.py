"""Lane corp-credit-1: replication R54 of W54 `corp-credit` on JST R6, annual, outcome years
1880-1977 (research/cards/corp-credit-1.md, fixed before W54's run; run only if W54 passes).

R53's design (`hhcredit1_r53`, reused by import) with JST `tbus` (bank loans to business) for
`thh`: B(i, s) = 100 tbus / gdp; x(i, s) = B(i, s) - B(i, s - 3); D = x minus the year's
cross-country mean. Outcome: relative JST local equity excess of year s + 2; controls the
relative excess of s + 1 and of s - 1 .. s + 1; country dummies; DK by signal year, 2 lags;
disrupted country-years removed. 40 IAAFT surrogates per country (seed 5455). Pass: b < 0,
t <= -2, -t among the 2 highest of 41.

    uv run python -I research/lib/corpcredit1_r54.py  # -> results/corp-credit-r54.md
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hhcredit1 as h  # noqa: E402
import hhcredit1_r53 as r53  # noqa: E402
from wide25 import null_stats  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results" / "corp-credit-r54.md"
SEED = 5455
VARS = ["tbus", "gdp", "eq_tr", "bill_rate", "cpi"]


def main() -> None:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), VARS)
    p = {v: {iso: {d.year: x for d, x in ser} for iso, ser in j[v].items()} for v in VARS}
    dose = h.demean(r53.ratio_change(p["tbus"], p["gdp"]))
    ex = jg.excess(p["eq_tr"], p["bill_rate"])
    clean: r53.Panel = {}
    for iso, s in ex.items():
        hyper = jg.hyper_years(p["cpi"].get(iso, {}))
        clean[iso] = {y: v for y, v in s.items() if not jg.dropped(iso, y, hyper)}
    e = r53.relative(clean)
    rows = r53.rows_for(e, dose)
    used = {r[0] for r in rows}
    b, t, n = r53.fit(rows, dose)
    st = [r53.fit(rows, s)[1] for s in h.surrogates(dose, seed=SEED)]
    r = h.rank_low(t, st)
    ok = b < 0 and t <= -2 and r <= 2
    sd = float(np.std([dose[q[0]][q[1]] for q in rows], ddof=1))
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# R54 `corp-credit` replication on JST R6 (corp-credit-1), run {now} UTC", ""]
    lines.append(
        f"Rows {n}, {len(used)} countries, signal years {min(q[1] for q in rows)} .. "
        f"{max(q[1] for q in rows)}; SD of D over rows {sd:.2f} pp; pooled acf of D lag 1 "
        f"{h.pooled_acf(dose, 1):+.3f}."
    )
    lines += ["", "| Country | rows | first-last s |", "|---|---:|---|"]
    for c in sorted(used):
        ss = [q[1] for q in rows if q[0] == c]
        lines.append(f"| {c} | {len(ss)} | {min(ss)}-{max(ss)} |")
    lines += [
        "",
        f"**b {h.fmt(b, 3)}% per pp of D ({h.fmt(b * sd, 3)}% per SD), DK t {h.fmt(t)}; -t rank "
        f"{r} of {1 + len(st)} IAAFT surrogates; R54 {'PASS' if ok else 'FAIL'}.**",
        "",
        f"IAAFT surrogate null (seed {SEED}): {h.spread(null_stats(st))}.",
        "",
    ]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
