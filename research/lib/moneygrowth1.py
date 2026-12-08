"""Lane money-growth-1, gate W106 `money-growth` and its replication R106 (card pushed before any
number: research/cards/money-growth-1.md).

W106 (predicted b > 0): French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's
timing); controls c12, c1, rv; NW 2. Dose: in the latest Philadelphia Fed M2 vintage dated no later
than the middle of m+1 that holds the whole window (vintage YYQn dated the 15th of the quarter's
middle month), L its last month (>= dating month - 3), g(j) = 100 ln(M2(j) / M2(j-12)); D(m) =
g(L) minus the mean of g over L-120 .. L-1. Rows 1981-08 .. 2025-08.

R106 (predicted b > 0): JST broad money (`money`), 17 countries other than the US; d(i, t) = 100
ln growth minus its mean over t-10 .. t-1 (>= 8), hyperinflation years left out, z-scored per
country 1880-2019, clipped at +/-4; used for the outcome of t+2 (jstgates1's W39 design, fed the
lagged panel and -d so its b < 0 verdict reads b > 0 for money growth).

    DRY=1 uv run python -I research/lib/moneygrowth1.py   # dose heads, rho_k, regime lines
    uv run python -I research/lib/moneygrowth1.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import re
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from wide27 import mi  # noqa: E402
from wide61 import vintage_mid_month  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED = 6106
R_SEEDS = (6107, 61071)
PHIL = "money-growth-1/phil/2026-12-08"
LAST_DOSE = mi(2025, 8)
ROWS = (mi(1981, 8), mi(2025, 8))
WIN = 120  # months in the trailing window (ten years)
STALE = 3  # months between the vintage's dating month and its last observation, at most
CLIP = 4.0

Mon = dict[int, float]  # month index (12 * year + month - 1) -> value
Vintages = dict[int, Mon]  # vintage quarter index -> its monthly series
Panel = dict[str, dict[int, float]]

_VCOL = re.compile(r"^M2(\d{2})Q([1-4])$")
_MON = re.compile(r"^(\d{4}):(\d{2})$")


# --- W106: vintages and the dose ---


def vintage_q(col: object) -> int | None:
    """`M273Q1` -> quarter index of 1973Q1 (4 * year + quarter - 1); 60-99 are 19xx."""
    m = _VCOL.match(str(col))
    if not m:
        return None
    yy, q = int(m.group(1)), int(m.group(2))
    return 4 * (1900 + yy if yy >= 60 else 2000 + yy) + q - 1


def parse_vintages(rows: Sequence[Sequence[object]]) -> Vintages:
    """Header `DATE, M265Q4, ...`; rows `1959:01, x, ...`; empty vintages dropped."""
    cols = {i: vintage_q(c) for i, c in enumerate(rows[0])}
    out: Vintages = {v: {} for v in cols.values() if v is not None}
    for r in rows[1:]:
        mm = _MON.match(str(r[0]).strip()) if r else None
        if not mm:
            continue
        ref = mi(int(mm.group(1)), int(mm.group(2)))
        for i, v in cols.items():
            if v is None or i >= len(r):
                continue
            x = r[i]
            if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x):
                out[v][ref] = float(x)
    return {v: s for v, s in out.items() if s}


def growth(lv: Mapping[int, float], j: int) -> float | None:
    a, b = lv.get(j), lv.get(j - 12)
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return 100.0 * math.log(a / b)


def gap_at(lv: Mapping[int, float], last: int, win: int = WIN) -> float | None:
    """g(last) minus the mean of g over last-win .. last-1 (None if any month is missing)."""
    gs = [growth(lv, last - j) for j in range(win + 1)]
    if any(x is None for x in gs):
        return None
    v = [float(x) for x in gs if x is not None]
    return v[0] - float(np.mean(v[1:]))


def vintage_value(lv: Mapping[int, float], v: int, raw: bool) -> float | None:
    last = max(lv)
    if last < vintage_mid_month(v) - STALE:
        return None
    return growth(lv, last) if raw else gap_at(lv, last)


def asknown_dose(vint: Vintages, raw: bool = False, last_dose: int = LAST_DOSE) -> Mon:
    """D(m) from the newest vintage dated no later than the middle of m+1 that holds the
    window; from the first defined row to `last_dose` (a later undefined row stays a gap)."""
    vs = sorted(vint)
    cache: dict[int, float | None] = {}
    out: Mon = {}
    for m in range(vintage_mid_month(vs[0]) - 1, last_dose + 1):
        for v in reversed([v for v in vs if vintage_mid_month(v) <= m + 1]):
            if v not in cache:
                cache[v] = vintage_value(vint[v], v, raw)
            if cache[v] is not None:
                out[m] = float(cache[v])  # type: ignore[arg-type]
                break
    return out


def today_dose(lv: Mapping[int, float], last_dose: int = LAST_DOSE) -> Mon:
    """Shown cell 4: today's vintage, D(m) = g(m) minus the mean of g over m-120 .. m-1."""
    out: Mon = {}
    for m in sorted(lv):
        if m <= last_dose and (x := gap_at(lv, m)) is not None:
            out[m] = x
    return out


# --- R106: the JST panel ---


def jst_money_dose(money: Panel, cpi: Panel, skip: Sequence[str] = ("USA",)) -> Panel:
    import jstgates1 as jg

    out: Panel = {}
    for i, s in money.items():
        if i in skip:
            continue
        hy = jg.hyper_years(cpi.get(i, {}))
        g = {
            t: 100.0 * math.log(s[t] / s[t - 1])
            for t in s
            if t - 1 in s and s[t] > 0 and s[t - 1] > 0 and t not in hy and t - 1 not in hy
        }
        z = jg.zscore(jg.trail_dev(g), 1880, 2019)
        if z:
            out[i] = {t: max(-CLIP, min(CLIP, v)) for t, v in z.items()}
    return out


def lag_neg(d: Panel) -> Panel:
    """z(i, t+1) = -d(i, t): jstgates1 regresses the outcome of t+1 on z of t, so the outcome of
    t+2 meets d of t, with b < 0 meaning money growth predicts a higher return."""
    return {i: {t + 1: -v for t, v in s.items()} for i, s in d.items()}


_NUM = re.compile(r"\b([bt]) ([+-])(\d)")


def flip_signs(text: str) -> str:
    """Sign-adjust jstgates1's printed `b +x` / `t +x` for the -d feed."""
    return _NUM.sub(lambda m: f"{m.group(1)} {'-' if m.group(2) == '+' else '+'}{m.group(3)}", text)


def main() -> None:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    from datawide2 import read_xlsx_rows
    from snaps import FRENCH_PIN
    from wide27 import parse_factors
    from wide28 import Spec, build, parse_daily
    from wide55 import Gate, cell, dose_head, m_end, m_label, result_block, run_gate
    from wide58 import keep

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip") as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip") as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    # ---- W106
    vint = parse_vintages([r for r in read_xlsx_rows(root / f"{PHIL}/m2QvMd.xlsx") if r])
    dose = asknown_dose(vint)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
    rows = build(mkt, daily, spec)
    g = Gate("W106", "money-growth", rows, dose, SEED, SHIFTS, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    vq = sorted(vint)
    head = [
        f"RTDSM M2 vintages {vq[0] // 4}Q{vq[0] % 4 + 1} .. {vq[-1] // 4}Q{vq[-1] % 4 + 1} "
        f"({len(vq)}); real-time dose rows {m_label(min(dose))} .. {m_label(max(dose))}",
        *dose_head(g, (date(2004, 1, 1), date(2009, 1, 1)), ("c12", "rv")),
    ]

    # ---- R106
    jst = jg.load_jst()
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    raw = lm.parse_jst(
        lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), ["money", "narrowm"]
    )
    mon = {v: {i: {d.year: x for d, x in s} for i, s in raw[v].items()} for v in raw}
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    bond = jg.excess(jst["bond_tr"], jst["bill_rate"])
    hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
    dp = jst["eq_dp"]
    d = jst_money_dose(mon["money"], jst["cpi"])
    dn = jst_money_dose(mon["narrowm"], jst["cpi"])
    z, zn = lag_neg(d), lag_neg(dn)
    years = [t for t in range(1925, 2021) if not 1939 <= t <= 1946]
    countries = [i for i in sorted(y) if z.get(i)]
    rg = jg.Gate("R106", "money-growth", countries, years,
                 ([t for t in years if t <= 1970], [t for t in years if t >= 1971]),
                 list(range(5, 45)), (1871, 2020), (1881, 2020), R_SEEDS, 10, False)  # fmt: skip
    rrows = jg.base_rows(countries, years, y, z, dp, None, hyper)
    rhead = [
        f"countries ({len(countries)}): {', '.join(countries)}; rows {len(rrows)} "
        f"({jg.per_country_rows(rrows)})",
        f"dose pooled lag-1 acf {jg.acf1(z, countries):+.2f}; dose years "
        f"{min(min(s) for s in d.values())} .. {max(max(s) for s in d.values())}",
        f"rows with all 40 shifted doses: "
        f"{sum(all(t1 - 1 - k in z[i] for k in rg.shifts) for i, t1 in rrows)}",
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# money-growth-1 dry run (doses, nulls, regime lines; no dose-outcome fit)",
               "", "## W106 `money-growth`", "", *[f"- {x}" for x in head], "",
               "## R106 (JST, 17 countries other than the US)", "",
               *[f"- {x}" for x in rhead], ""]  # fmt: skip
        (RESULTS / "money-growth-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    # ---- W106 real run
    r = run_gate(g)
    cells: list[str] = []
    s12 = replace(spec, h=12, lags=12)
    cells.append(f"1. horizon 12 months, NW 12: {cell(g, build(mkt, daily, s12), spec=s12)}")
    cells.append(f"2. no controls: {cell(g, spec=replace(spec, ctrl=()))}")
    cells.append(
        f"3. rows 1981-08 .. 1993-12: {cell(g, keep(rows, 0, mi(1993, 12)))}; rows 1994-01 .. "
        f"2025-08: {cell(g, keep(rows, mi(1994, 1), 10**9))}"
    )
    td = today_dose(vint[vq[-1]])
    s70 = replace(spec, first=mi(1970, 1), last=mi(1993, 12))
    cells.append(
        f"4. today's vintage ({vq[-1] // 4}Q{vq[-1] % 4 + 1}): rows 1970-01 .. 1993-12 "
        f"{cell(g, build(mkt, daily, s70), dose=td, spec=s70)}; gate rows {cell(g, dose=td)}"
    )
    cells.append(
        f"5. without 2020-03 .. 2021-12: "
        f"{cell(g, keep(rows, 0, 10**9, (mi(2020, 3), mi(2021, 12))))}"
    )
    cells.append(
        f"6. without 2008-09 .. 2009-06: "
        f"{cell(g, keep(rows, 0, 10**9, (mi(2008, 9), mi(2009, 6))))}"
    )
    cells.append(f"7. raw g(L), not demeaned: {cell(g, dose=asknown_dose(vint, raw=True))}")
    sd_dose = float(np.std([dose[m] for m in rows if m in dose], ddof=1))
    wout = [
        "# W106 `money-growth` (money-growth-1; card research/cards/money-growth-1.md)", "",
        "Code `research/lib/moneygrowth1.py`, one real run. Input: Philadelphia Fed Real-Time "
        "Data Set, M2 (`<cache>/money-growth-1/phil/2026-12-08/`; the Board's H.6 numbers as "
        "known), cached French factors (no Yahoo file, no FRED / ALFRED file).", "",
        "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
        "## Gate", "", *[f"- {x}" for x in result_block(g, r)],
        f"- dose SD on gate rows {sd_dose:.3f} percentage points of 12-month growth", "",
        "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
        "Earlier-dose t's: " + ", ".join(
            f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
        "",
    ]  # fmt: skip
    (RESULTS / "money-growth.md").write_text("\n".join(wout))
    print("\n".join(wout))

    # ---- R106 real run
    rr = jg.run_gate(rg, y, z, dp, None, hyper)
    n = len(rg.shifts)
    rlines = [
        "# R106 `money-growth` on JST broad money (money-growth-1; card "
        "research/cards/money-growth-1.md)", "",
        "Code `research/lib/moneygrowth1.py` (jstgates1's W39 machinery, fed -d of year t for the "
        "outcome of t+2; every b and t below is sign-adjusted: positive = money growth predicts a "
        "higher excess return; ranks count from the predicted side). Statistics only (JST R6, CC "
        "BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017).", "",
        "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in rhead], "",
        "## Gate", "",
        f"- **b {-rr.fit.b:+.4f} (log excess return per 1 SD of dose), DK t {-rr.fit.t:+.2f}, "
        f"rows {rr.fit.n}; shift rank {rr.rank} of {n + 1}.**",
        f"- Shift null ({n} earlier doses, k = 5..44 years): "
        f"{flip_spread(rr.shift_t)}.",
        f"- Bootstrap under H0 (B {len(rr.boot_t)}): p {rr.boot_p:.3f}; "
        f"{flip_spread(rr.boot_t)}.",
        f"- Phase surrogates ({jg.N_SURR}, shown): rank {rr.phase_rank} of {jg.N_SURR + 1}; "
        f"{flip_spread(rr.phase_t)}.",
        f"- Halves: b {-rr.halves[0].b:+.4f} (t {-rr.halves[0].t:+.2f}, {rr.halves[0].n} rows) "
        f"and b {-rr.halves[1].b:+.4f} (t {-rr.halves[1].t:+.2f}, {rr.halves[1].n} rows); "
        f"without suspect periods b {-rr.nosus.b:+.4f} (t {-rr.nosus.t:+.2f}, {rr.nosus.n} rows).",
        "- Shift placebo t by k: " + ", ".join(
            f"{k} {-t:+.2f}" for k, t in zip(rg.shifts, rr.shift_t, strict=True)) + ".",
        f"- **Verdict by the card: {verdict_text(rr.verdict)}.**", "",
        "Shown, not gating (sign-adjusted; (c) is narrow money `narrowm`; (j) counts countries "
        "whose own money slope is positive):", "", "| Cell | Result |", "|---|---|",
    ]  # fmt: skip
    for lab, txt in jg.shown(rg, y, z, zn, dp, None, hyper, bond):
        lab = lab.replace("second form: c(t) minus mean c(t-10..t-1)", "narrow money")
        lab = lab.replace("negative own slope", "positive own money slope")
        lab = lab.replace(FEEDBACK_OLD, FEEDBACK_NEW)
        rlines.append(f"| {lab} | {flip_signs(txt) if not lab.startswith('(j)') else txt} |")
    rlines.append("")
    (RESULTS / "money-growth-jst.md").write_text("\n".join(rlines))
    print("\n".join(rlines))


FEEDBACK_OLD = "feedback: z(t) on y(t), y(t-1)"
FEEDBACK_NEW = "feedback, lag-shifted: d(s) on y(s+1) (first) and y(s) (second)"


def verdict_text(v: str) -> str:
    """jstgates1's verdict, written for its -d feed, in money-growth terms."""
    return v.replace("b >= 0", "b <= 0 for money growth (wrong sign)")


def flip_spread(ts: Sequence[float]) -> str:  # pragma: no cover - formatting
    import jstgates1 as jg

    return jg.spread([-t for t in ts])


if __name__ == "__main__":  # pragma: no cover
    main()
