"""Lane wide-49, gate W80 `output-variability` (card pushed before any number:
research/cards/wide-49.md).

Physiology's loss of variability on US industrial production: V(m) = SD of the twelve monthly
log changes of `G.17 IP.B50001.S` as known at the end of month m+1 (P8 vintage of that month-end);
dose D(m) = ln V(m) minus the mean of ln V over m-60 .. m-1, each from its own vintage. Entry
at the end of m+1; outcome French Mkt-RF over m+2 .. m+13; controls c12, c1, rv
(`wide28.build`) and the cycle G(m) = twelve-month log growth of production in the same
vintage; NW 12. Predicted b > 0 (ranks on t).

    uv run python -I research/lib/wide49_fetch.py   # French, P8 and its vintages -> cache (once)
    REPRO=1 uv run python -I research/lib/wide49.py # W51's gate t from the re-fetched files
    DRY=1 uv run python -I research/lib/wide49.py   # counts, acf, rho_k, regime lines
    uv run python -I research/lib/wide49.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import math
import os
import sys
import zipfile
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import (  # noqa: E402
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_id,
    p8path,
)
from wide27 import mi, null_stats, ym  # noqa: E402
from wide28 import Spec, build, fit  # noqa: E402
from wide32 import parse_vintages  # noqa: E402
from wide46 import acf1_of, drop_rows, first_day, passes_pos, pos_rank, rho_k  # noqa: E402
from wide48 import detrend  # noqa: E402
from wide49_fetch import FRENCH_DIR, P8_DIR, P8V_DIR, credit_dir, month_end  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
REPRO = bool(os.environ.get("REPRO"))
FACTORS = f"{FRENCH_DIR}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_DIR}/F-F_Research_Data_Factors_daily_CSV.zip"
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 4980
WIN = 12
FLOOR = 0.01
ROWS = (mi(1940, 7), mi(2024, 9))
BASE = Spec(h=12, lags=12, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
SPEC = replace(BASE, ctrl=(*BASE.ctrl, "G"))
Rows = dict[int, tuple[float, dict[str, float]]]


def growths(r: Mapping[int, float]) -> dict[int, float]:
    """g(j) = 100 x ln(R(j) / R(j - 1)) where both are positive (one vintage)."""
    return {
        j: 100.0 * math.log(v / r[j - 1]) for j, v in r.items() if v > 0 and r.get(j - 1, 0.0) > 0
    }


def variability(r: Mapping[int, float], last: int, win: int = WIN) -> float | None:
    """Sample SD of g over last-win+1 .. last inside one vintage, floored at FLOOR."""
    g = growths(r)
    xs = [g.get(last - i) for i in range(win)]
    if any(x is None for x in xs):
        return None
    return max(float(np.std([x for x in xs if x is not None], ddof=1)), FLOOR)


def cycle(r: Mapping[int, float], last: int) -> float | None:
    """100 x ln(R(last) / R(last - 12)) inside one vintage."""
    a, b = r.get(last), r.get(last - 12)
    if a is None or b is None or a <= 0 or b <= 0:
        return None
    return 100.0 * math.log(a / b)


def last_month(r: Mapping[int, float], m: int) -> int | None:
    """L for row m in its vintage: the last observed month, at most m; None if staler than
    m - 1 (the row is dropped)."""
    if not r:
        return None
    last = min(max(r), m)
    return last if last >= m - 1 else None


def asknown(
    vint: Mapping[str, Mapping[int, float]], first: int, last: int, win: int = WIN
) -> tuple[dict[int, float], dict[int, float], dict[int, int]]:
    """Row month m -> V(m), G(m) and the lag m - L, each from the vintage as of the last day of
    month m+1. Rows without a vintage, staler than one month or with a short history are left
    out."""
    v_out: dict[int, float] = {}
    g_out: dict[int, float] = {}
    lag: dict[int, int] = {}
    for m in range(first, last + 1):
        r = vint.get(month_end(m + 1))
        if r is None:
            continue
        ll = last_month(r, m)
        if ll is None:
            continue
        v, g = variability(r, ll, win), cycle(r, ll)
        if v is None or g is None:
            continue
        v_out[m], g_out[m], lag[m] = v, g, m - ll
    return v_out, g_out, lag


def latest(r: Mapping[int, float], win: int = WIN) -> dict[int, float]:
    """V(m) from one (today's) series with L = m for every m (look-ahead through revisions)."""
    out = {}
    for m in sorted(r):
        v = variability(r, m, win)
        if v is not None:
            out[m] = v
    return out


def dose_from(v: Mapping[int, float], norm: bool = True) -> dict[int, float]:
    """D(m) = ln V(m) minus the mean of ln V(m-60) .. ln V(m-1); the level ln V if not norm."""
    lv = {m: math.log(x) for m, x in v.items()}
    return detrend(lv) if norm else lv


def vintage_span(m: int, k: int) -> tuple[int, int]:
    """Month-ends of the vintages read by the shifted dose D(m - k): rows m-k-60 .. m-k, each
    read at the end of the month after."""
    return m - k - 60 + 1, m - k + 1


def own_outcome_end(m: int, k: int, h: int = 12) -> int:
    """Last return month of the shifted dose's own alignment (m - k + 2 .. m - k + 1 + h)."""
    return m - k + 1 + h


def with_control(rows: Rows, name: str, ctl: Mapping[int, float]) -> Rows:
    """Rows with one more control; rows where it is missing are left out."""
    return {m: (y, {**c, name: ctl[m]}) for m, (y, c) in rows.items() if m in ctl}


def crash_rows(rows: Rows, mkt: Mapping[int, float], h: int = 12, level: float = -20.0) -> Rows:
    """Same rows with y = 100 if the summed Mkt-RF from m+2 reaches `level` or lower at any
    month up to m+1+h, else 0 (b then reads in percentage points of crash probability)."""
    out: Rows = {}
    for m, (_, c) in rows.items():
        run, low = 0.0, 0.0
        for i in range(1, h + 1):
            run += mkt[m + 1 + i]
            low = min(low, run)
        out[m] = (100.0 if low <= level else 0.0, c)
    return out


def parse_p8(text: str) -> dict[int, float]:
    """P8 graph CSV (observation_date, value) -> month index -> value."""
    out: dict[int, float] = {}
    for r in list(csv.reader(io.StringIO(text)))[1:]:
        if len(r) > 1 and r[1] not in ("", "."):
            out[mi(int(r[0][:4]), int(r[0][5:7]))] = float(r[1])
    return out


# --- cache and run ---


def load_market() -> tuple[dict[int, float], dict[int, list[float]]]:  # pragma: no cover
    from wide27 import parse_factors
    from wide28 import parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    return mkt, daily


def load_vintages(folder: str, sid: str) -> dict[str, dict[int, float]]:  # pragma: no cover
    from grimstrade.cache import cache_root

    vint: dict[str, dict[int, float]] = {}
    for p in sorted(p8_guard(cache_root() / folder, "W80").glob(f"{p8_id(sid)}_*.csv")):
        vint.update(parse_vintages(p.read_text()))
    return vint


def repro() -> None:  # pragma: no cover - needs the cache
    """W51 `card-credit`'s gate (wide-32) from the files fetched in the cloud on 2026-12-07:
    published b -12.4% per unit of the dose, t -0.42, 406 rows, -t rank 16 of 41 shifted
    (research/wide-32.md)."""
    import wide32 as w

    mkt, daily = load_market()
    vint = load_vintages(credit_dir(), w.SID)
    first = vint[w.month_end(w.FIRST_E)]
    dose = w.reindex(w.dose_asknown(vint, first, mi(1968, 1), w.LAST))
    spec = Spec(h=12, lags=12, first=w.ROW_FIRST - 1, last=w.ROW_LAST - 1)
    rows = {m: r for m, r in build(mkt, daily, spec).items() if m in dose}
    b, t, n = fit(rows, dose, spec)
    ts = [fit(rows, dose, spec, k)[1] for k in w.SHIFTS]
    print(
        f"W51 from re-fetched files: b {b:+.4f}, t {t:+.3f}, rows {n}, -t rank "
        f"{w.neg_rank(t, ts)} of 41 shifted; French months {ym(min(mkt))} .. {ym(max(mkt))}"
    )


def era_lines(rows: Rows, dose: Mapping[int, float]) -> list[str]:  # pragma: no cover
    from datetime import date

    import gatenull6 as g6

    ms = [m for m in sorted(rows) if m in dose]
    dates = [first_day(m) for m in ms]
    x = [dose[m] for m in ms]
    y = [rows[m][0] for m in ms]
    out = []
    for cut in (g6.CUT, date(1984, 1, 1)):
        line = g6.dry_run_line("W80", g6.regime_flag(dates, x, y, 1, cut=cut), 1)
        if cut != g6.CUT:
            line = line.replace("post-2008", f"from {cut}") + " (shown)"
        out.append(f"cut {cut}: {line}")
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2

    from grimstrade.cache import cache_root

    if REPRO:
        repro()
        return
    mkt, daily = load_market()
    vint = load_vintages(P8V_DIR, "G.17 IP.B50001.S")
    cur = parse_p8(
        p8_guard(cache_root() / p8path(f"{P8_DIR}/G.17 IP.B50001.S.csv"), "W80").read_text()
    )
    m0, m1 = mi(1926, 12), ROWS[1]
    v, g, lag = asknown(vint, m0, m1)
    dose = dose_from(v)
    full = sorted(dose)
    missing = [m for m in range(m0, m1 + 1) if m not in v]
    base_rows = {m: r for m, r in build(mkt, daily, BASE).items() if m in dose}
    rows = with_control(base_rows, "G", g)
    dv = np.array([dose[m] for m in full])
    acf = acf1_of(dose)
    sd = float(dv.std(ddof=1))
    endgap = float(abs(dv[-1] - dv[0]) / sd)
    shift_ok = all(all((m - k) in dose for m in rows) for k in SHIFTS)
    rk = {k: rho_k(dose, sorted(rows), k) for k in SHIFTS}
    family = "iaaft" if endgap > 1 else "phase"
    other = "phase" if family == "iaaft" else "iaaft"
    gating = acf >= 0.8
    rd = np.array([dose[m] for m in rows])
    vmax = max(v, key=lambda m: v[m])
    dec: dict[int, list[float]] = {}
    zero: dict[int, list[float]] = {}
    for m, x in v.items():
        dec.setdefault(m // 120 * 10, []).append(x)
        r = vint[month_end(m + 1)]
        ll = m - lag[m]
        zero.setdefault(m // 120 * 10, []).append(1.0 if r[ll] == r[ll - 1] else 0.0)
    r_g = float(np.corrcoef([dose[m] for m in rows], [g[m] for m in rows])[0, 1])
    r_rv = float(np.corrcoef([dose[m] for m in rows], [rows[m][1]["rv"] for m in rows])[0, 1])
    head = [
        f"French Mkt-RF months {ym(min(mkt))} .. {ym(max(mkt))} (read up to 2025-10)",
        f"vintages {len(vint)} ({min(vint)} .. {max(vint)}); V rows {ym(min(v))} .. "
        f"{ym(max(v))}: {len(v)}; rows without V {len(missing)}"
        + (f" ({', '.join(ym(m) for m in missing[:12])})" if missing else ""),
        "lag m - L counts: "
        + str({k: list(lag.values()).count(k) for k in sorted(set(lag.values()))}),
        f"V max {v[vmax]:.2f} at {ym(vmax)}; mean by decade: "
        + ", ".join(f"{d}s {np.mean(x):.2f}" for d, x in sorted(dec.items())),
        "share of zero latest monthly changes by decade (rounding): "
        + ", ".join(f"{d}s {np.mean(x):.2f}" for d, x in sorted(zero.items())),
        f"dose {ym(full[0])} .. {ym(full[-1])}: {len(full)}, contiguous "
        f"{full[-1] - full[0] + 1 == len(full)}",
        f"gate rows {len(rows)} ({ym(min(rows))} .. {ym(max(rows))}); all 40 shifts defined "
        f"{shift_ok}",
        f"dose (full) mean {dv.mean():+.3f}, SD {sd:.3f}; on gate rows mean {rd.mean():+.3f}, "
        f"SD {rd.std(ddof=1):.3f}; lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}",
        f"surrogate family: {family}; gating: {gating}",
        f"corr(D, G) on gate rows {r_g:+.3f}; corr(D, rv) {r_rv:+.3f}",
        "rho_k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in rk.items()),
        *era_lines(rows, dose),
    ]
    print("\n".join(head))
    if DRY:
        return
    bb, t, nn = fit(rows, dose, SPEC)
    ts_shift = [fit(rows, dose, SPEC, k)[1] for k in SHIFTS]
    ts_surr = [fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(dose, family, N_SURR, SEED)]
    ts_other = [fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(dose, other, N_SURR, SEED)]
    r_shift, r_surr, r_other = pos_rank(t, ts_shift), pos_rank(t, ts_surr), pos_rank(t, ts_other)
    ok = passes_pos(bb, t, r_shift, r_surr if gating else None)
    cells: list[tuple[str, float, float, int]] = []

    def cell(
        label: str,
        sp: Spec,
        d: Mapping[int, float] = dose,
        drop: set[int] | None = None,
        crash: bool = False,
    ) -> None:
        rr = build(mkt, daily, replace(sp, ctrl=tuple(k for k in sp.ctrl if k != "G")))
        rr = {m: x for m, x in rr.items() if m in d}
        if "G" in sp.ctrl:
            rr = with_control(rr, "G", g)
        if crash:
            rr = crash_rows(rr, mkt, sp.h)
        cells.append((label, *fit(drop_rows(rr, drop or set()), d, sp)))

    def span(a: int, b: int) -> set[int]:
        return set(range(a, b + 1))

    cell("1. Horizon 3 months (NW 3)", replace(SPEC, h=3, lags=3))
    cell("2. Horizon 6 months (NW 6)", replace(SPEC, h=6, lags=6))
    cell("3. No cycle control (c12, c1, rv)", BASE)
    cell("4. No controls", replace(SPEC, ctrl=()))
    cell("5a. Rows 1940-07 .. 1982-12", replace(SPEC, last=mi(1982, 12)))
    cell("5b. Rows 1983-01 .. 2024-09", replace(SPEC, first=mi(1983, 1)))
    cell("6. Post-sample rows 2009-01 .. 2024-09", replace(SPEC, first=mi(2009, 1)))
    cell("7. Current-vintage dose (P8 2026-12-07, L = m)", SPEC, dose_from(latest(cur)))
    cell("8. Without rows 2019-10 .. 2021-12", SPEC, drop=span(mi(2019, 10), mi(2021, 12)))
    cell("9. Without rows 2008-01 .. 2009-12", SPEC, drop=span(mi(2008, 1), mi(2009, 12)))
    cell("10. Level dose ln V (no detrending)", SPEC, dose_from(v, norm=False))
    cell("11. 24-month window for V", SPEC, dose_from(asknown(vint, m0, m1, 24)[0]))
    cell("12. Crash cell (pp per unit of D; predicted b < 0)", SPEC, crash=True)
    ns, nu, no = null_stats(ts_shift), null_stats(ts_surr), null_stats(ts_other)
    lines = [
        "# W80 `output-variability`: results",
        "",
        "Card: `research/cards/wide-49.md`. Code: `research/lib/wide49.py`. One real run. Inputs",
        "fetched in the cloud on 2026-12-07.",
        "",
        *[f"- {h}" for h in head],
        f"- **Gate: b {bb:+.3f} % over twelve months per unit of D ({bb * sd:+.3f} % per SD of "
        f"{sd:.3f}), NW t {t:+.2f} (predicted b > 0), {nn} rows; rank of t {r_shift} of 41 "
        f"(shifted), {r_surr} of 41 ({family} surrogates, gating: {gating}). Pass: {ok}.**",
        f"- Shown, not gating: rank among 40 `{other}` surrogates: {r_other} of 41.",
        "",
        "## Nulls",
        "",
        "| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, s in (("shifted", ns), (family, nu), (other, no)):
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
    (RESULTS / "output-variability.md").write_text("\n".join(lines))
    print("\n".join(lines[5 + len(head) :]))


if __name__ == "__main__":
    main()
