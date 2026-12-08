"""Lane news-uncertainty-1, gate W111 `news-uncertainty` (card pushed before any number:
research/cards/news-uncertainty-1.md).

W111 (predicted b > 0): French Mkt-RF of month m+2 (row m enters at the end of m+1, wide-28's
timing); controls c12, c1, rv; NW 2. Dose: D(m) = ln E(m) minus the mean of ln E over m-60 ..
m-1, E = Baker-Bloom-Davis news-based EPU (`Main News Index`, a dictionary count of newspaper
articles; no language model). Rows 1927-05 .. 2025-08.

Shown only: the legacy sheet's copy of the news index, the Overall EMV tracker (fails F2), and the
SF Fed daily news sentiment index as a monthly mean (lexicon fixed after most of the sample).

The gate code (`Gate`, `run_gate`, `cell`, `result_block`, `dose_head`) is wide55's, copied
without wide55's top-level `macro` / `wide53` imports (fred-exit-1, section 5: no lane runs a
quarantined module). Only cached files are read (`snaps.DW3_EPU_PIN`, `snaps.DW3_SFFED_PIN`,
`snaps.FRENCH_PIN`); no network.

    DRY=1 uv run python -I research/lib/newsunc1.py   # dose heads, rho_k, regime lines
    uv run python -I research/lib/newsunc1.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from wide27 import mi, null_stats  # noqa: E402
from wide28 import Spec, fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
N_SURR = 40
SEED = 6111
WIN = 60  # months in the trailing mean (five years)
LAST_DOSE = mi(2025, 8)
ROWS = (mi(1927, 5), mi(2025, 8))
CUTS = (date(1976, 7, 1), date(2009, 1, 1), date(1985, 1, 1))  # mid-sample; #272; splice
EPU_FILE = "US_Policy_Uncertainty_Data.xlsx"
EMV_FILE = "EMV_Data.xlsx"
SENT_FILE = "news_sentiment_data.xlsx"

Mon = dict[int, float]  # month index (12 * year + month - 1) -> value
Rows = dict[int, tuple[float, dict[str, float]]]


# --- months (as wide55) ---


def m_end(m: int) -> date:
    y, mo = divmod(m + 1, 12)
    return date(y, mo + 1, 1) - timedelta(days=1)


def m_label(m: int) -> str:
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


# --- inputs ---


def _num(x: object) -> float | None:
    if isinstance(x, bool) or x is None:
        return None
    try:
        v = float(str(x).replace(",", "").strip())
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def parse_monthly(rows: Sequence[Sequence[object]], col: str, last: int = LAST_DOSE) -> Mon:
    """`Year, Month, <col>, ...` sheet -> {month: value} for months <= last; note rows skipped."""
    head = [str(c).strip() if c is not None else "" for c in rows[0]]
    j = head.index(col.strip())
    out: Mon = {}
    for r in rows[1:]:
        if len(r) <= j:
            continue
        y, mo, v = _num(r[0]), _num(r[1]), _num(r[j])
        if y is None or mo is None or v is None or not 1 <= mo <= 12:
            continue
        m = mi(int(y), int(mo))
        if m <= last:
            out[m] = v
    return out


def monthly_mean(rows: Sequence[Sequence[object]], last: int = LAST_DOSE) -> Mon:
    """`date, value` daily rows -> {month: mean of the month's values} for months <= last."""
    from datawide3 import parse_date

    acc: dict[int, list[float]] = {}
    for r in rows[1:]:
        if len(r) < 2:
            continue
        d, v = parse_date(r[0]), _num(r[1])
        if d is None or v is None:
            continue
        m = mi(d.year, d.month)
        if m <= last:
            acc.setdefault(m, []).append(v)
    return {m: float(np.mean(v)) for m, v in acc.items()}


def trailing_gap(x: Mapping[int, float], win: int = WIN, log: bool = True) -> Mon:
    """D(m) = f(x(m)) minus the mean of f(x) over m-win .. m-1 (all win months needed);
    f = ln if `log` (values must be positive), else the identity."""
    f = {m: (math.log(v) if log else v) for m, v in x.items() if not log or v > 0}
    out: Mon = {}
    for m in sorted(f):
        past = [f.get(m - j) for j in range(1, win + 1)]
        if all(p is not None for p in past):
            out[m] = f[m] - float(np.mean([p for p in past if p is not None]))
    return out


def log_level(x: Mapping[int, float]) -> Mon:
    return {m: math.log(v) for m, v in x.items() if v > 0}


def keep(rows: Rows, lo: int, hi: int, drop: tuple[int, int] | None = None) -> Rows:
    return {
        m: v for m, v in rows.items() if lo <= m <= hi and not (drop and drop[0] <= m <= drop[1])
    }


def source_check(a: Mapping[int, float], b: Mapping[int, float], lo: int, hi: int) -> str:
    """Correlation of ln a and ln b, and their log ratio's mean and max |.|, on common months."""
    ms = [m for m in range(lo, hi + 1) if a.get(m, 0) > 0 and b.get(m, 0) > 0]
    la = np.log([a[m] for m in ms])
    lb = np.log([b[m] for m in ms])
    r = la - lb
    return (
        f"{len(ms)} common months; corr(ln main, ln legacy) {np.corrcoef(la, lb)[0, 1]:.4f}; "
        f"log ratio mean {r.mean():+.4f}, max abs {np.abs(r).max():.4f}"
    )


# --- gate machinery (wide55's, copied) ---


def neg_rank(t: float, others: Sequence[float]) -> int:
    """1 = most negative."""
    return 1 + sum(1 for x in others if not math.isnan(x) and x < t)


def pos_rank(t: float, others: Sequence[float]) -> int:
    return 1 + sum(1 for x in others if not math.isnan(x) and x > t)


def acf1_of(d: Mapping[int, float]) -> float:
    ks = [k for k in sorted(d) if k - 1 in d]
    return float(np.corrcoef([d[k] for k in ks], [d[k - 1] for k in ks])[0, 1])


def rho_k(d: Mapping[int, float], rows: Sequence[int], k: int) -> float:
    a = np.array([(d[m], d[m - k]) for m in rows if m in d and m - k in d])
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


def end_gap(d: Mapping[int, float]) -> float:
    v = np.array([d[k] for k in sorted(d)])
    return float(abs(v[-1] - v[0]) / v.std(ddof=1))


def verdict(sign: int, b: float, t: float, r_shift: int, r_surr: int, gating: bool) -> bool:
    return sign * b > 0 and sign * t >= 2 and r_shift <= 2 and (not gating or r_surr <= 2)


@dataclass
class Gate:
    gid: str
    name: str
    rows: Rows
    dose: dict[int, float]
    seed: int
    shifts: tuple[int, ...]
    spec: Spec
    sign: int  # predicted sign of b
    label: Callable[[int], str]
    day: Callable[[int], date]


def run_gate(g: Gate) -> dict[str, object]:  # pragma: no cover - needs the cache
    import gatenull2

    d = g.dose
    fam = "iaaft" if end_gap(d) > 1 else "phase"
    other = "phase" if fam == "iaaft" else "iaaft"
    gating = acf1_of(d) >= 0.8
    b, t, n = fit(g.rows, d, g.spec)
    ts_shift = [fit(g.rows, d, g.spec, k)[1] for k in g.shifts]
    ts_surr = [fit(g.rows, x, g.spec)[1] for x in gatenull2.surrogate_doses(d, fam, N_SURR, g.seed)]
    ts_oth = [
        fit(g.rows, x, g.spec)[1] for x in gatenull2.surrogate_doses(d, other, N_SURR, g.seed)
    ]
    rk = pos_rank if g.sign > 0 else neg_rank
    r_shift, r_surr, r_oth = rk(t, ts_shift), rk(t, ts_surr), rk(t, ts_oth)
    sd = float(np.array([d[m] for m in g.rows if m in d]).std(ddof=1))
    return {
        "b": b, "t": t, "n": n, "fam": fam, "other": other, "gating": gating,
        "ts_shift": ts_shift, "ts_surr": ts_surr, "ts_oth": ts_oth,
        "r_shift": r_shift, "r_surr": r_surr, "r_oth": r_oth,
        "pass": verdict(g.sign, b, t, r_shift, r_surr, gating), "sd": sd,
    }  # fmt: skip


def cell(g: Gate, rows: Rows | None = None, dose: Mapping[int, float] | None = None,
         spec: Spec | None = None) -> str:  # fmt: skip
    b, t, n = fit(rows if rows is not None else g.rows, dose if dose is not None else g.dose,
                  spec or g.spec)  # fmt: skip
    return f"b {b:+.4f}, t {t:+.2f}, n {n}"


def regime_lines(g: Gate, cuts: Sequence[date]) -> list[str]:  # pragma: no cover
    import gatenull6 as g6

    ms = [m for m in sorted(g.rows) if m in g.dose]
    dates = [g.day(m) for m in ms]
    x = [g.dose[m] for m in ms]
    y = [g.rows[m][0] for m in ms]
    ts_shift = [fit(g.rows, g.dose, g.spec, k)[1] for k in g.shifts]
    pre = g6.pre_window_check(
        g.dose, sorted(g.rows), g.shifts, ts_shift, lambda d: fit(g.rows, d, g.spec)[1]
    )
    out = []
    for i, cut in enumerate(cuts):
        rf = g6.regime_flag(dates, x, y, g.sign, cut=cut)
        line = g6.dry_run_line(g.gid, rf, g.sign, pre if i == 0 else None)
        line = line.replace("post-2008", f"from-{cut}").replace(str(g6.CUT), str(cut))
        out.append(f"regime, cut {cut}{'' if i == 0 else ' (shown)'}: {line}")
    return out


def screen_line(label: str, lev: Sequence[float]) -> str:  # pragma: no cover
    import smoothscreen1 as sc

    s = sc.screen(lev, "yield")
    cls, fl = sc.classify(s)
    return (
        f"smoothing screen ({label}): n {s.n}, acf1 {s.acf1.rho:+.2f}, acf2 {s.acf2.rho:+.2f}, "
        f"VR(6) {s.vr[6][0]:.2f}, zero share {s.zero:.2f}, class {cls} ({' '.join(fl) or '-'})"
    )


def dose_head(g: Gate, cuts: Sequence[date], ctrls: Sequence[str]) -> list[str]:  # pragma: no cover
    d = g.dose
    full = sorted(d)
    dv = np.array([d[m] for m in full])
    acf, eg = acf1_of(d), end_gap(d)
    rows = sorted(g.rows)
    shift_ok = sum(all((m - k) in d for k in g.shifts) for m in rows)
    rd = np.array([d[m] for m in rows])
    gaps = int(sum(1 for a, b in zip(full, full[1:], strict=False) if b - a > 1))
    cv = {k: float(np.corrcoef(rd, [g.rows[m][1][k] for m in rows])[0, 1]) for k in ctrls}
    rk = {k: rho_k(d, rows, k) for k in g.shifts}
    return [
        f"dose {g.label(full[0])} .. {g.label(full[-1])}: {len(full)} periods, gaps > 1 {gaps}; "
        f"SD {dv.std(ddof=1):.4f}; on gate rows mean {rd.mean():+.4f}, SD {rd.std(ddof=1):.4f}",
        f"lag-1 acf {acf:.3f}; |end - start| / SD {eg:.2f}; surrogate family "
        f"{'iaaft' if eg > 1 else 'phase'}; gating {acf >= 0.8}",
        f"gate rows {len(rows)} ({g.label(rows[0])} .. {g.label(rows[-1])}); rows with all 40 "
        f"shifted doses defined {shift_ok}",
        ", ".join(f"corr(dose, {k}) {v:+.3f}" for k, v in cv.items()) + " on gate rows",
        "rho_k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in rk.items()),
        *regime_lines(g, cuts),
        screen_line(g.name, [d[m] for m in full]),
    ]


def result_block(g: Gate, r: Mapping[str, object]) -> list[str]:  # pragma: no cover
    sh, su, ot = (null_stats(r[k]) for k in ("ts_shift", "ts_surr", "ts_oth"))  # type: ignore[arg-type]
    side = "most positive" if g.sign > 0 else "most negative"
    return [
        f"b {r['b']:+.5f} per dose unit ({float(r['b']) * float(r['sd']):+.5f} per SD "
        f"{float(r['sd']):.4f}), NW t {float(r['t']):+.2f}, n {r['n']}",
        f"rank of t among 41 earlier-dose calendars ({side} = 1): {r['r_shift']} "
        f"(median {sh['q50']:+.2f}, SD {sh['sd']:.2f}, 5-95% {sh['q05']:+.2f} .. {sh['q95']:+.2f})",
        f"rank among 41 {r['fam']} surrogates ({'gating' if r['gating'] else 'shown'}): "
        f"{r['r_surr']} (median {su['q50']:+.2f}, SD {su['sd']:.2f})",
        f"rank among 41 {r['other']} surrogates (shown): {r['r_oth']} (median {ot['q50']:+.2f}, "
        f"SD {ot['sd']:.2f})",
        f"**{'PASS (kill-only)' if r['pass'] else 'FAIL'}**",
    ]


def main() -> None:  # pragma: no cover - needs the cache
    from datawide2 import read_xlsx_rows
    from snaps import DW3_EPU_PIN, DW3_SFFED_PIN, FRENCH_PIN
    from wide27 import parse_factors
    from wide28 import build, parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip") as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip") as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))

    def sheet(path: Path, name: str | int) -> list[list[object]]:
        return [r for r in read_xlsx_rows(path, name) if r]

    epu_p = root / DW3_EPU_PIN / EPU_FILE
    news_col = "News_Based_Policy_Uncert_Index"
    epu = parse_monthly(sheet(epu_p, "Main News Index"), news_col)
    legacy = parse_monthly(sheet(epu_p, "Legacy Three Component EPU"), news_col)
    emv = parse_monthly(sheet(root / DW3_EPU_PIN / EMV_FILE, 0), "Overall EMV Tracker")
    sent = monthly_mean(sheet(root / DW3_SFFED_PIN / SENT_FILE, "Data"))

    dose = trailing_gap(epu)
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
    rows = build(mkt, daily, spec)
    g = Gate("W111", "news-uncertainty", rows, dose, SEED, SHIFTS, spec, +1, m_label,
             lambda m: m_end(m + 1))  # fmt: skip
    head = [
        f"EPU `Main News Index` {m_label(min(epu))} .. {m_label(max(epu))} ({len(epu)} months, "
        f"non-positive values {sum(v <= 0 for v in epu.values())}); legacy news index "
        f"{m_label(min(legacy))} .. {m_label(max(legacy))}; EMV {m_label(min(emv))} .. "
        f"{m_label(max(emv))}; SF Fed sentiment months {m_label(min(sent))} .. "
        f"{m_label(max(sent))}",
        "source check, 1985-01 .. 2025-08 (main against legacy news index): "
        + source_check(epu, legacy, mi(1985, 1), LAST_DOSE),
        *dose_head(g, CUTS, ("c12", "rv")),
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = [
            "# news-uncertainty-1 dry run (dose, nulls, regime lines; no dose-outcome fit at "
            "shift 0)",
            "",
            "## W111 `news-uncertainty`",
            "",
            *[f"- {x}" for x in head],
            "",
        ]
        (RESULTS / "news-uncertainty-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    r = run_gate(g)
    cells: list[str] = []
    s12 = replace(spec, h=12, lags=12)
    cells.append(f"1. horizon 12 months, NW 12: {cell(g, build(mkt, daily, s12), spec=s12)}")
    cells.append(f"2. no controls: {cell(g, spec=replace(spec, ctrl=()))}")
    cells.append(
        f"3. rows 1927-05 .. 1984-12: {cell(g, keep(rows, 0, mi(1984, 12)))}; 1985-01 .. "
        f"2012-12: {cell(g, keep(rows, mi(1985, 1), mi(2012, 12)))}; 2013-01 .. 2025-08: "
        f"{cell(g, keep(rows, mi(2013, 1), 10**9))}"
    )
    cells.append(f"4. ln E(m), not demeaned: {cell(g, dose=log_level(epu))}")
    drops = ((mi(2020, 3), mi(2021, 12)), (mi(2008, 9), mi(2009, 6)), (mi(1929, 10), mi(1932, 12)))
    cells.append(
        "5. "
        + "; ".join(
            f"without {m_label(a)} .. {m_label(b)}: {cell(g, keep(rows, 0, 10**9, (a, b)))}"
            for a, b in drops
        )
    )
    r90 = keep(rows, mi(1990, 1), 10**9)
    cells.append(
        f"6. rows 1990-01 .. 2025-08, legacy news index: {cell(g, r90, dose=trailing_gap(legacy))}"
        f"; main index: {cell(g, r90)}"
    )
    cells.append(f"7. EMV overall tracker (fails F2), rows 1990-01 .. 2025-08: "
                 f"{cell(g, r90, dose=trailing_gap(emv))}")  # fmt: skip
    sd = trailing_gap(sent, log=False)
    cells.append(
        f"8. SF Fed news sentiment (predicted b < 0; lexicon look-ahead before 2017), rows "
        f"1985-01 .. 2025-08: {cell(g, keep(rows, mi(1985, 1), 10**9), dose=sd)}; rows 2017-01 "
        f".. 2025-08: {cell(g, keep(rows, mi(2017, 1), 10**9), dose=sd)}"
    )
    out = [
        "# W111 `news-uncertainty` (news-uncertainty-1; card research/cards/news-uncertainty-1.md)",
        "",
        "Code `research/lib/newsunc1.py`, one real run. Inputs: Baker-Bloom-Davis news-based EPU "
        "(`Main News Index`, CC BY 4.0; cite Baker, Bloom and Davis 2016 and "
        "www.PolicyUncertainty.com), EMV (Baker, Bloom, Davis and Kost 2019), SF Fed Daily News "
        "Sentiment Index (Shapiro, Sudhof and Wilson; Buckman et al. 2020), cached French factors. "
        "No Yahoo file, no FRED / ALFRED file, no network.", "",
        "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
        "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
        "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
        "Earlier-dose t's: " + ", ".join(
            f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
        "",
    ]  # fmt: skip
    (RESULTS / "news-uncertainty.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
