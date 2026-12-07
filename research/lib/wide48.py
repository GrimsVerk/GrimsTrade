"""Lane wide-48, gate W77 `employment-turnover` (card pushed before any number:
research/cards/wide-48.md).

Community ecology's compositional turnover (Bray-Curtis on relative abundances) on US payroll
employment across 13 BLS supersectors, read as Lilien's reallocation risk: when the industry
mix of jobs is reorganised faster than usual, the market's excess return over the next year is
higher. T(m) = 100 x 1/2 sum_i |p_i(m) - p_i(m-12)|; dose D(m) = ln T(m) minus the mean of
ln T over m-60 .. m-1. Entry at the end of m+1; outcome French Mkt-RF over m+2 .. m+13;
controls c12, c1, rv (`wide28.build`); NW 12. Predicted b > 0 (ranks on t).

    uv run python -I research/lib/wide48_fetch.py   # BLS API v1 -> cache (once)
    DRY=1 uv run python -I research/lib/wide48.py   # counts, acf, rho_k, regime lines
    uv run python -I research/lib/wide48.py         # the one real run -> results/
"""

from __future__ import annotations

import json
import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import FRENCH_PIN  # noqa: E402
from wide27 import mi, null_stats, ym  # noqa: E402
from wide28 import Spec, build, fit  # noqa: E402
from wide46 import acf1_of, drop_rows, first_day, passes_pos, pos_rank, rho_k  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
BLS = "wide-48/bls/2026-12-03"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
SECTORS = (
    "CES1000000001",
    "CES2000000001",
    "CES3100000001",
    "CES3200000001",
    "CES4142000001",
    "CES4200000001",
    "CES5000000001",
    "CES5500000001",
    "CES6000000001",
    "CES6500000001",
    "CES7000000001",
    "CES8000000001",
    "CES9000000001",
)
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 4877
LAG = 12
WINDOW = 60
ROWS = (mi(1954, 1), mi(2024, 9))
SPEC = Spec(h=12, lags=12, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])


def parse_bls(objs: Sequence[Mapping[str, object]]) -> dict[str, dict[int, float]]:
    """BLS API v1 JSON responses -> series id -> month index -> value (M01..M12 only)."""
    out: dict[str, dict[int, float]] = {}
    for obj in objs:
        res = obj["Results"]
        assert isinstance(res, Mapping)
        for s in res["series"]:
            d = out.setdefault(s["seriesID"], {})
            for r in s["data"]:
                p = r["period"]
                if p.startswith("M") and p != "M13" and r["value"] not in ("-", ""):
                    d[mi(int(r["year"]), int(p[1:]))] = float(r["value"])
    return out


def shares(emp: Mapping[str, Mapping[int, float]], sectors: Sequence[str]) -> dict[int, np.ndarray]:
    """Month -> vector of employment shares, months where every sector is present."""
    common = set.intersection(*(set(emp[s]) for s in sectors))
    out = {}
    for m in sorted(common):
        v = np.array([emp[s][m] for s in sectors], dtype=float)
        out[m] = v / v.sum()
    return out


def turnover(p: Mapping[int, np.ndarray], lag: int = LAG) -> dict[int, float]:
    """T(m) = 100 x Bray-Curtis dissimilarity of the share vectors at m and m - lag."""
    return {m: float(50.0 * np.abs(v - p[m - lag]).sum()) for m, v in p.items() if m - lag in p}


def detrend(x: Mapping[int, float], window: int = WINDOW) -> dict[int, float]:
    """x(m) minus the mean of x(m - window) .. x(m - 1); all months must be present."""
    out = {}
    for m in sorted(x):
        past = [x.get(m - i) for i in range(1, window + 1)]
        if all(v is not None for v in past):
            out[m] = x[m] - float(np.mean([v for v in past if v is not None]))
    return out


def dose_from(t: Mapping[int, float], log: bool = True) -> dict[int, float]:
    return detrend({m: (math.log(v) if log else v) for m, v in t.items() if v > 0})


def emp_growth(emp: Mapping[str, Mapping[int, float]], sectors: Sequence[str]) -> dict[int, float]:
    """ln of the 13-sector total over its value twelve months earlier."""
    common = set.intersection(*(set(emp[s]) for s in sectors))
    tot = {m: sum(emp[s][m] for s in sectors) for m in common}
    return {m: math.log(v / tot[m - LAG]) for m, v in tot.items() if m - LAG in tot}


def payroll_span(m: int, k: int) -> tuple[int, int]:
    """Payroll months read by the dose D(m - k): m - k - WINDOW - LAG .. m - k."""
    return m - k - WINDOW - LAG, m - k


def own_outcome_end(m: int, k: int, h: int = 12) -> int:
    """Last return month of the shifted dose's own alignment (m - k + 2 .. m - k + 1 + h)."""
    return m - k + 1 + h


# --- cache and run ---


def load() -> tuple[
    dict[str, dict[int, float]], dict[int, float], dict[int, list[float]]
]:  # pragma: no cover - needs the cache
    from wide27 import parse_factors
    from wide28 import parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    objs = [json.loads(p.read_text()) for p in sorted((root / BLS).glob("ces_*.json"))]
    emp = parse_bls(objs)
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    return emp, mkt, daily


def era_lines(
    rows: Mapping[int, tuple[float, dict[str, float]]], dose: Mapping[int, float]
) -> list[str]:  # pragma: no cover - needs the cache
    from datetime import date

    import gatenull6 as g6

    ms = [m for m in sorted(rows) if m in dose]
    dates = [first_day(m) for m in ms]
    x = [dose[m] for m in ms]
    y = [rows[m][0] for m in ms]
    out = []
    for cut in (g6.CUT, date(1984, 1, 1)):
        line = g6.dry_run_line("W77", g6.regime_flag(dates, x, y, 1, cut=cut), 1)
        if cut != g6.CUT:
            line = line.replace("post-2008", f"from {cut}") + " (shown)"
        out.append(f"cut {cut}: {line}")
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2

    emp, mkt, daily = load()
    cover = {s: f"{ym(min(emp[s]))}..{ym(max(emp[s]))}" for s in sorted(emp)}
    p = shares(emp, SECTORS)
    tv = turnover(p)
    dose = dose_from(tv)
    eg = emp_growth(emp, SECTORS)
    full = sorted(dose)
    rows = {m: v for m, v in build(mkt, daily, SPEC).items() if m in dose}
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
    tmax = max(tv, key=lambda m: tv[m])
    dec = {}
    for m, v in tv.items():
        dec.setdefault(m // 120 * 10, []).append(v)
    deg = [m for m in rows if m in eg]
    r_eg = float(np.corrcoef([dose[m] for m in deg], [eg[m] for m in deg])[0, 1])
    head = [
        "coverage: " + ", ".join(f"{s} {c}" for s, c in cover.items()),
        f"shares {ym(min(p))} .. {ym(max(p))}: {len(p)} months, contiguous "
        f"{max(p) - min(p) + 1 == len(p)}",
        f"turnover T {ym(min(tv))} .. {ym(max(tv))}; max {tv[tmax]:.2f} at {ym(tmax)}; mean by "
        "decade: " + ", ".join(f"{d}s {np.mean(v):.2f}" for d, v in sorted(dec.items())),
        f"dose {ym(full[0])} .. {ym(full[-1])}: {len(full)}, contiguous "
        f"{full[-1] - full[0] + 1 == len(full)}",
        f"gate rows {len(rows)} ({ym(min(rows))} .. {ym(max(rows))}); all 40 shifts defined "
        f"{shift_ok}",
        f"dose (full) mean {dv.mean():+.3f}, SD {sd:.3f}; on gate rows mean {rd.mean():+.3f}, "
        f"SD {rd.std(ddof=1):.3f}; lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}",
        f"surrogate family: {family}; gating: {gating}",
        f"corr(D, 12-month employment growth) on gate rows {r_eg:+.3f}",
        "rho_k: " + ", ".join(f"{k}: {v:+.2f}" for k, v in rk.items()),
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
        label: str, sp: Spec, d: Mapping[int, float] = dose, drop: set[int] | None = None
    ) -> None:
        base = replace(sp, ctrl=tuple(k for k in sp.ctrl if k != "eg"))
        rr = {m: v for m, v in build(mkt, daily, base).items() if m in d}
        if "eg" in sp.ctrl:
            rr = {m: (y, {**c, "eg": eg[m]}) for m, (y, c) in rr.items() if m in eg}
        cells.append((label, *fit(drop_rows(rr, drop or set()), d, sp)))

    cell("1. Horizon 3 months (NW 3)", replace(SPEC, h=3, lags=3))
    cell("2. Horizon 6 months (NW 6)", replace(SPEC, h=6, lags=6))
    cell("3. No controls", replace(SPEC, ctrl=()))
    cell("4a. Rows 1954-01 .. 1988-12", replace(SPEC, last=mi(1988, 12)))
    cell("4b. Rows 1989-01 .. 2024-09", replace(SPEC, first=mi(1989, 1)))
    cell("5. Without rows 2019-10 .. 2021-12", replace(SPEC, drop=(mi(2019, 10), mi(2021, 12))))
    cell("6. Raw T, own-detrended", SPEC, dose_from(tv, log=False))
    cell("7. Cycle control: + 12-month employment growth", replace(SPEC, ctrl=(*SPEC.ctrl, "eg")))
    cell("8. Level dose ln T (no detrending)", SPEC, {m: math.log(v) for m, v in tv.items()})
    cell("9. Without rows 2008-01 .. 2009-12", replace(SPEC, drop=(mi(2008, 1), mi(2009, 12))))
    ns, nu, no = null_stats(ts_shift), null_stats(ts_surr), null_stats(ts_other)
    lines = [
        "# W77 `employment-turnover`: results",
        "",
        "Card: `research/cards/wide-48.md`. Code: `research/lib/wide48.py`. One real run.",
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
        + ", ".join(f"{k}: {v:+.2f} ({rk[k]:+.2f})" for k, v in zip(SHIFTS, ts_shift, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| Cell | b | t | rows |",
        "|---|---:|---:|---:|",
        *[f"| {lab} | {b:+.3f} | {tt:+.2f} | {n} |" for lab, b, tt, n in cells],
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "employment-turnover.md").write_text("\n".join(lines))
    print("\n".join(lines[4 + len(head) :]))


if __name__ == "__main__":
    main()
