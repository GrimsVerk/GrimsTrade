"""Lane wide-50, gate W81 `capacity-drop` (card pushed before any number:
research/cards/wide-50.md).

Traffic flow's capacity drop as a kink in the utilisation premium. U = capacity utilisation in
manufacturing as known at the end of month m+1 (Philadelphia Fed real-time data set, the
vintage labelled m+1); gap G(m) = U(L) minus the mean of U over L-120 .. L-1 inside the same
vintage; hinge H(m) = max(G(m), 0). Entry at the end of m+1; outcome French Mkt-RF over
m+2 .. m+13; regression on H, G, c12, c1, rv (`wide28.build`); NW 12. Predicted b_H < 0 (ranks
on -t).

    uv run python -I research/lib/wide50_fetch.py   # Philadelphia Fed, P8 -> cache (once)
    DRY=1 uv run python -I research/lib/wide50.py   # counts, acf, rho_k, regime lines
    uv run python -I research/lib/wide50.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import re
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import (  # noqa: E402
    FRENCH_WIDE49_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8path,
)
from wide27 import mi, null_stats, ym  # noqa: E402
from wide28 import Spec, build, fit  # noqa: E402
from wide32 import neg_rank, passes_neg  # noqa: E402
from wide46 import acf1_of, drop_rows, first_day, rho_k  # noqa: E402
from wide49 import crash_rows, parse_p8, with_control  # noqa: E402
from wide50_fetch import P8_DIR, PHIL_DIR  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
FACTORS = f"{FRENCH_WIDE49_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_WIDE49_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 5081
WIN = 120
STALE = 2  # a row is used if its vintage's last observed month is m - 2 or later
FIRST_V = mi(1979, 8)  # first vintage
BASE_V = mi(1985, 7)  # first vintage with the history from 1948 (months before 1979-07 only)
ROWS = (mi(1979, 7), mi(2024, 9))
DOSE_FIRST = ROWS[0] - SHIFTS[-1]  # 1970-12: the gate rows plus the months the shifts reach
LONG_FIRST = mi(1966, 8)  # shown cell 8
BASE = Spec(h=12, lags=12, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
SPEC = replace(BASE, ctrl=(*BASE.ctrl, "gap"))
Rows = dict[int, tuple[float, dict[str, float]]]
Vintages = dict[int, dict[int, float]]  # vintage month -> {observed month -> percent}

_VCOL = re.compile(r"^CUM(\d{2})M(\d{1,2})$")


def vintage_month(col: object) -> int | None:
    """`CUM79M8` -> month index of 1979-08; two-digit years 70-99 are 19xx, else 20xx."""
    m = _VCOL.match(str(col))
    if not m:
        return None
    yy, mm = int(m.group(1)), int(m.group(2))
    return mi(1900 + yy if yy >= 70 else 2000 + yy, mm)


def parse_vintages(rows: Sequence[Sequence[object]]) -> Vintages:
    """The workbook's cells (first row: DATE, CUM79M8, ...; first column `1948:01`) as
    vintages. A cell that is not a number (`#N/A`, empty) is missing."""
    cols = {i: vintage_month(c) for i, c in enumerate(rows[0])}
    out: Vintages = {v: {} for v in cols.values() if v is not None}
    for r in rows[1:]:
        if not r or ":" not in str(r[0]):
            continue
        y, m = str(r[0]).split(":")
        ref = mi(int(y), int(m.lstrip("M")))
        for i, v in cols.items():
            if v is None or i >= len(r):
                continue
            x = r[i]
            if isinstance(x, (int, float)) and not isinstance(x, bool) and not math.isnan(x):
                out[v][ref] = float(x)
    return out


def last_month(r: Mapping[int, float], m: int, stale: int = STALE) -> int | None:
    """L for row m in its vintage: the last observed month, at most m; None if staler than
    m - stale."""
    obs = [j for j in r if j <= m]
    if not obs:
        return None
    last = max(obs)
    return last if last >= m - stale else None


def gap_at(r: Mapping[int, float], last: int, win: int = WIN) -> float | None:
    """U(last) minus the mean of U over last-win .. last-1 inside one vintage; None unless
    all are present."""
    xs = [r.get(last - i) for i in range(win + 1)]
    if any(x is None for x in xs):
        return None
    vals = [x for x in xs if x is not None]
    return vals[0] - float(np.mean(vals[1:]))


def vintage_for(m: int, first_v: int = FIRST_V, base_v: int = BASE_V) -> tuple[int, bool]:
    """(vintage month, real time?) for row m: the vintage labelled m+1, or the base vintage
    (cut at m by `last_month`) for months before the first vintage."""
    return (m + 1, True) if m + 1 >= first_v else (base_v, False)


def asknown(
    vint: Vintages, first: int, last: int, win: int = WIN
) -> tuple[dict[int, float], dict[int, float], dict[int, int]]:
    """Row month m -> gap G(m), growth U(L) - U(L-12) and the lag m - L, each from the
    vintage of m. Rows without a vintage, too stale or with a short history are left out."""
    g_out: dict[int, float] = {}
    d_out: dict[int, float] = {}
    lag: dict[int, int] = {}
    for m in range(first, last + 1):
        v, _ = vintage_for(m)
        r = vint.get(v)
        if r is None:
            continue
        ll = last_month(r, m)
        if ll is None:
            continue
        g = gap_at(r, ll, win)
        a, b = r.get(ll), r.get(ll - 12)
        if g is None or a is None or b is None:
            continue
        g_out[m], d_out[m], lag[m] = g, a - b, m - ll
    return g_out, d_out, lag


def latest(r: Mapping[int, float], win: int = WIN) -> dict[int, float]:
    """G(m) from one (today's) series with L = m for every m (look-ahead through revisions)."""
    out = {}
    for m in sorted(r):
        g = gap_at(r, m, win)
        if g is not None:
            out[m] = g
    return out


def hinge(g: Mapping[int, float], knot: Mapping[int, float] | None = None) -> dict[int, float]:
    """H(m) = max(G(m) - knot(m), 0); knot 0 when none is given. Months without a knot are
    left out."""
    if knot is None:
        return {m: max(x, 0.0) for m, x in g.items()}
    return {m: max(x - knot[m], 0.0) for m, x in g.items() if m in knot}


def past_quantile(g: Mapping[int, float], q: float, least: int = WIN) -> dict[int, float]:
    """For each month the q-quantile of G over all earlier months of the series (at least
    `least` of them): never the month itself or a later one."""
    ms = sorted(g)
    out: dict[int, float] = {}
    for i, m in enumerate(ms):
        if i >= least:
            out[m] = float(np.quantile([g[j] for j in ms[:i]], q))
    return out


def spells(h: Mapping[int, float], months: Sequence[int], gap: int = 12) -> int:
    """Number of separate spells with H > 0 on `months`; a spell ends after `gap` months at
    zero."""
    n, last = 0, None
    for m in sorted(months):
        if h.get(m, 0.0) > 0:
            if last is None or m - last > gap:
                n += 1
            last = m
    return n


def shift_map(d: Mapping[int, float], k: int) -> dict[int, float]:
    """m -> d(m - k)."""
    return {m + k: x for m, x in d.items()}


def own_outcome_end(m: int, k: int, h: int = 12) -> int:
    """Last return month of the shifted dose's own alignment (m - k + 2 .. m - k + 1 + h)."""
    return m - k + 1 + h


def last_obs_read(m: int, k: int) -> int:
    """Latest observed month the shifted dose H(m - k) can read."""
    return m - k


# --- cache and run ---


def load_market() -> tuple[dict[int, float], dict[int, list[float]]]:  # pragma: no cover
    import zipfile

    from wide27 import parse_factors
    from wide28 import parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    return mkt, daily


def load_vintages() -> Vintages:  # pragma: no cover - needs the cache
    from datawide2 import read_xlsx_rows

    from grimstrade.cache import cache_root

    return parse_vintages(read_xlsx_rows(cache_root() / PHIL_DIR / "cumMvMd.xlsx"))


def era_lines(rows: Rows, dose: Mapping[int, float]) -> list[str]:  # pragma: no cover
    from datetime import date

    import gatenull6 as g6

    ms = [m for m in sorted(rows) if m in dose]
    dates = [first_day(m) for m in ms]
    x = [dose[m] for m in ms]
    y = [rows[m][0] for m in ms]
    out = []
    for cut in (g6.CUT, date(1995, 1, 1)):
        line = g6.dry_run_line("W81", g6.regime_flag(dates, x, y, -1, cut=cut), -1)
        if cut != g6.CUT:
            line = line.replace("post-2008", f"from {cut}") + " (shown)"
        out.append(f"cut {cut}: {line}")
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2

    from grimstrade.cache import cache_root

    mkt, daily = load_market()
    vint = load_vintages()
    root = cache_root()
    cur_m = parse_p8(
        p8_guard(root / p8path(f"{P8_DIR}/G.17 CAPUTL.B00004.S.csv"), "W81").read_text()
    )
    cur_t = parse_p8(
        p8_guard(root / p8path(f"{P8_DIR}/G.17 CAPUTL.B50001.S.csv"), "W81").read_text()
    )
    g_all, growth, lag = asknown(vint, mi(1958, 1), ROWS[1])
    gap = {m: x for m, x in g_all.items() if m >= DOSE_FIRST}
    dose = hinge(gap)
    full = sorted(dose)
    gate_ms = list(range(ROWS[0], ROWS[1] + 1))
    missing = [m for m in gate_ms if m not in dose]
    base_rows = {m: r for m, r in build(mkt, daily, BASE).items() if m in dose}
    rows = with_control(base_rows, "gap", gap)
    dv = np.array([dose[m] for m in full])
    acf = acf1_of(dose)
    sd = float(dv.std(ddof=1))
    endgap = float(abs(dv[-1] - dv[0]) / sd)
    shift_ok = all(all((m - k) in dose for m in rows) for k in SHIFTS)
    rk = {k: rho_k(dose, sorted(rows), k) for k in SHIFTS}
    family = "iaaft" if endgap > 1 else "phase"
    other = "phase" if family == "iaaft" else "iaaft"
    gating = acf >= 0.8
    rm = sorted(rows)
    gv = np.array([gap[m] for m in rm])
    hv = np.array([dose[m] for m in rm])
    dec: dict[int, list[float]] = {}
    for m in rm:
        dec.setdefault(m // 120 * 10, []).append(1.0 if dose[m] > 0 else 0.0)
    cur_gap = latest(cur_m)
    both = [m for m in rm if m in cur_gap]
    mad = float(np.mean([abs(gap[m] - cur_gap[m]) for m in both]))
    lag_rows = [lag[m] for m in rm]
    r_hg = float(np.corrcoef(hv, gv)[0, 1])
    r_rv = float(np.corrcoef(hv, [rows[m][1]["rv"] for m in rm])[0, 1])
    head = [
        f"French Mkt-RF months {ym(min(mkt))} .. {ym(max(mkt))} (read up to 2025-10)",
        f"vintages {len(vint)} ({ym(min(vint))} .. {ym(max(vint))}); gap rows {ym(min(g_all))} .. "
        f"{ym(max(g_all))}: {len(g_all)}; gate months without a dose {len(missing)}"
        + (f" ({', '.join(ym(m) for m in missing[:12])})" if missing else ""),
        "lag m - L counts on the gate rows: "
        + str({k: lag_rows.count(k) for k in sorted(set(lag_rows))}),
        f"dose series {ym(full[0])} .. {ym(full[-1])}: {len(full)}, contiguous "
        f"{full[-1] - full[0] + 1 == len(full)}",
        f"gate rows {len(rows)} ({ym(min(rows))} .. {ym(max(rows))}); all 40 shifts defined "
        f"{shift_ok}",
        f"gap G on gate rows: mean {gv.mean():+.2f}, SD {gv.std(ddof=1):.2f}, min {gv.min():+.2f}, "
        f"max {gv.max():+.2f} (percentage points)",
        f"hinge H > 0 in {float(np.mean(hv > 0)):.2f} of gate rows, {spells(dose, rm)} separate "
        "spells; by decade: " + ", ".join(f"{d}s {np.mean(x):.2f}" for d, x in sorted(dec.items())),
        f"hinge H (dose series) mean {dv.mean():.3f}, SD {sd:.3f}; on gate rows mean "
        f"{hv.mean():.3f}, SD {hv.std(ddof=1):.3f}; lag-1 acf {acf:.3f}; abs(end - start) / SD "
        f"{endgap:.2f}",
        f"surrogate family: {family}; gating: {gating}",
        f"corr(H, G) on gate rows {r_hg:+.3f}; corr(H, rv) {r_rv:+.3f}",
        f"mean abs difference between the as-known and the current-vintage gap: {mad:.2f} "
        f"points ({len(both)} rows)",
        "rho_k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in rk.items()),
        *era_lines(rows, dose),
    ]
    print("\n".join(head))
    if DRY:
        return
    bb, t, nn = fit(rows, dose, SPEC)
    ts_shift = [fit(rows, dose, SPEC, k)[1] for k in SHIFTS]
    ts_pair = [
        fit(with_control(base_rows, "gap", shift_map(gap, k)), dose, SPEC, k)[1] for k in SHIFTS
    ]
    ts_surr = [fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(dose, family, N_SURR, SEED)]
    ts_other = [fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(dose, other, N_SURR, SEED)]
    r_shift, r_surr = neg_rank(t, ts_shift), neg_rank(t, ts_surr)
    r_other, r_pair = neg_rank(t, ts_other), neg_rank(t, ts_pair)
    ok = passes_neg(bb, t, r_shift, r_surr if gating else None)
    cells: list[tuple[str, float, float, int]] = []

    def cell(
        label: str,
        sp: Spec,
        h: Mapping[int, float] = dose,
        g: Mapping[int, float] = gap,
        drop: set[int] | None = None,
        crash: bool = False,
        extra: Mapping[int, float] | None = None,
    ) -> None:
        rr = build(mkt, daily, replace(sp, ctrl=tuple(k for k in sp.ctrl if k in BASE.ctrl)))
        rr = {m: x for m, x in rr.items() if m in h}
        if "gap" in sp.ctrl:
            rr = with_control(rr, "gap", g)
        if extra is not None:
            rr = with_control(rr, "growth", extra)
        if crash:
            rr = crash_rows(rr, mkt, sp.h)
        cells.append((label, *fit(drop_rows(rr, drop or set()), h, sp)))

    def span(a: int, b: int) -> set[int]:
        return set(range(a, b + 1))

    cell("1. Horizon 3 months (NW 3)", replace(SPEC, h=3, lags=3))
    cell("2. Horizon 6 months (NW 6)", replace(SPEC, h=6, lags=6))
    cell("3. Linear gap alone (b_G; predicted < 0)", BASE, gap)
    cell("4. Hinge without the linear gap", BASE)
    cell("5. No market controls (H and G only)", replace(SPEC, ctrl=("gap",)))
    cell("6a. Rows 1979-07 .. 2001-12", replace(SPEC, last=mi(2001, 12)))
    cell("6b. Rows 2002-01 .. 2024-09", replace(SPEC, first=mi(2002, 1)))
    cell("7. Post-sample rows 2009-01 .. 2024-09", replace(SPEC, first=mi(2009, 1)))
    cell(
        "8. Long sample 1966-08 .. 2024-09 (early rows from the 1985-07 vintage)",
        replace(SPEC, first=LONG_FIRST),
        hinge(g_all),
        g_all,
    )
    cell(
        "9. Current-vintage dose (P8 G.17 CAPUTL.B00004.S 2026-12-07, L = m)",
        SPEC,
        hinge(cur_gap),
        cur_gap,
    )
    cap_util = latest(cur_t)
    cell(
        "10. Total industry (P8 G.17 CAPUTL.B50001.S, current vintage)",
        SPEC,
        hinge(cap_util),
        cap_util,
    )
    q90 = past_quantile(gap, 0.9)
    h90 = hinge(gap, q90)
    r90 = [m for m in rm if m in h90]
    cell("11. wide-49's threshold: hinge above the past 90th percentile of G, beside G", SPEC, h90)
    cell("12. Knot at the past median of G", SPEC, hinge(gap, past_quantile(gap, 0.5)))
    g60 = {m: x for m, x in asknown(vint, mi(1958, 1), ROWS[1], 60)[0].items() if m >= DOSE_FIRST}
    cell("13. 60-month norm", SPEC, hinge(g60), g60)
    cell("14a. Without rows 2008-01 .. 2009-12", SPEC, drop=span(mi(2008, 1), mi(2009, 12)))
    cell("14b. Without rows 2019-10 .. 2021-12", SPEC, drop=span(mi(2019, 10), mi(2021, 12)))
    cell(
        "15. Growth of utilisation over twelve months added as a control",
        replace(SPEC, ctrl=(*SPEC.ctrl, "growth")),
        extra=growth,
    )
    cell("16. Crash cell (pp per point of H; predicted b_H > 0)", SPEC, crash=True)
    ns, nu, no, npair = (null_stats(x) for x in (ts_shift, ts_surr, ts_other, ts_pair))
    lines = [
        "# W81 `capacity-drop`: results",
        "",
        "Card: `research/cards/wide-50.md`. Code: `research/lib/wide50.py`. One real run. Inputs",
        "fetched in the cloud on 2026-12-07.",
        "",
        *[f"- {h}" for h in head],
        f"- **Gate: b_H {bb:+.3f} % over twelve months per point of utilisation above the norm "
        f"({bb * sd:+.3f} % per SD of {sd:.3f}), NW t {t:+.2f} (predicted b_H < 0), {nn} rows; "
        f"rank of -t {r_shift} of 41 (shifted), {r_surr} of 41 ({family} surrogates, gating: "
        f"{gating}). Pass: {ok}.**",
        f"- Shown, not gating: rank among 40 `{other}` surrogates: {r_other} of 41; among the 40 "
        f"pair-shifted calendars (H and G both at m - k): {r_pair} of 41.",
        f"- Cell 11's hinge is above zero in {sum(1 for m in r90 if h90[m] > 0)} of {len(r90)} "
        f"rows, {spells(h90, r90)} separate spells.",
        "",
        "## Nulls",
        "",
        "| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, s in (("shifted", ns), (family, nu), (other, no), ("pair-shifted (shown)", npair)):
        lines.append(
            f"| {name} | {s['sd']:.2f} | {s['share2']:.2f} | {s['q05']:+.2f} | {s['q50']:+.2f} "
            f"| {s['q95']:+.2f} | {s['min']:+.2f} | {s['max']:+.2f} |"
        )
    lines += [
        "",
        "Shifted t_k beside rho_k: "
        + ", ".join(f"{k}: {x:+.2f} ({rk[k]:+.2f})" for k, x in zip(SHIFTS, ts_shift, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| Cell | b | t | rows |",
        "|---|---:|---:|---:|",
        *[f"| {lab} | {b:+.3f} | {tt:+.2f} | {n} |" for lab, b, tt, n in cells],
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "capacity-drop.md").write_text("\n".join(lines))
    print("\n".join(lines[5 + len(head) :]))


if __name__ == "__main__":
    main()
