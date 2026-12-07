"""Lane wide-46, gate W75 `rule-intensity` (card pushed before any number:
research/cards/wide-46.md).

Regulatory-risk premium: after a burst of final federal rules, the US market earns more.
Dose D(m) = ln[N(m-2..m)] - ln[N(m-14..m-12)], N = Federal Register documents of type RULE
published in month m (API monthly facet, complete from 1995-01). Entry at the end of m+1;
outcome French Mkt-RF over m+2 .. m+4; controls c12, c1, rv (W45's `wide28.build`); NW 3.
Predicted b > 0 (ranks on t). No replication sample (the API starts 1995).

    DRY=1 uv run python -I research/lib/wide46.py   # counts, acf, rho_k, screen, era lines
    uv run python -I research/lib/wide46.py         # the one real run -> results/
"""

from __future__ import annotations

import json
import math
import os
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

from snaps import FRENCH_PIN  # noqa: E402
from wide27 import mi, null_stats, rank_high, ym  # noqa: E402
from wide28 import Spec, build, dose_series, fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
FEDREG = "wide-46/fedreg/2026-12-03"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 4675
FIRST_COUNT = mi(1995, 1)
FIRST_SIG = mi(1996, 1)
LAST_COUNT = mi(2026, 11)
ROWS = (mi(2004, 10), mi(2025, 6))
CUT2 = date(2017, 1, 1)
TRANSITIONS = (2008, 2016, 2020, 2024)
SPEC = Spec(h=3, lags=3, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])


def parse_facet(obj: Mapping[str, object], first: int, last: int) -> dict[int, float]:
    """Monthly facet JSON {"YYYY-MM-01": {"count": n, ...}} -> month index -> n, months in
    [first, last] only (missing months are left out, not zero-filled)."""
    out: dict[int, float] = {}
    for k, v in obj.items():
        m = mi(int(k[:4]), int(k[5:7]))
        if first <= m <= last and isinstance(v, Mapping):
            out[m] = float(v["count"])
    return out


def transition_rows(years: Sequence[int] = TRANSITIONS) -> set[int]:
    """Rows m in Nov(T) .. Mar(T+1) or Nov(T+1) .. Mar(T+2): the current or year-ago
    three-month window of D(m) holds a Nov-Jan transition month."""
    out: set[int] = set()
    for t in years:
        for base in (mi(t, 11), mi(t + 1, 11)):
            out.update(range(base, base + 5))
    return out


def drop_rows(
    rows: Mapping[int, tuple[float, dict[str, float]]], months: set[int]
) -> dict[int, tuple[float, dict[str, float]]]:
    return {m: v for m, v in rows.items() if m not in months}


def pos_rank(t: float, others: Sequence[float]) -> int:
    """Rank of t among others, 1 = largest."""
    return rank_high(t, list(others))


def passes_pos(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b > 0 and t >= 2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def acf1_of(d: Mapping[int, float]) -> float:
    ks = [k for k in sorted(d) if k - 1 in d]
    return float(np.corrcoef([d[k] for k in ks], [d[k - 1] for k in ks])[0, 1])


def rho_k(d: Mapping[int, float], rows: Sequence[int], k: int) -> float:
    a = np.array([(d[m], d[m - k]) for m in rows if m in d and m - k in d])
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


def first_day(m: int) -> date:
    return date(m // 12, m % 12 + 1, 1)


# --- cache and run ---


def load() -> tuple[
    dict[int, float], dict[int, float], dict[int, float], dict[int, list[float]]
]:  # pragma: no cover - needs the cache
    """(N all RULE, N significant RULE, monthly Mkt-RF, daily Mkt-RF by month)."""
    from wide27 import parse_factors
    from wide28 import parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    n_all = parse_facet(
        json.loads((root / FEDREG / "rule_monthly.json").read_text()), FIRST_COUNT, LAST_COUNT
    )
    n_sig = parse_facet(
        json.loads((root / FEDREG / "rule_sig1_monthly.json").read_text()), FIRST_SIG, LAST_COUNT
    )
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    return n_all, n_sig, mkt, daily


def screen_lines(n: Mapping[int, float]) -> list[str]:  # pragma: no cover - needs the cache
    import smoothscreen1 as sc

    out = []
    for a, z in ((1995, 2009), (2010, 2025)):
        lev = [math.log(v) for m, v in sorted(n.items()) if a <= m // 12 <= z and v > 0]
        s = sc.screen(lev, "price")
        cls, fl = sc.classify(s)
        out.append(
            f"| ln N {a}-{z} | {s.n} | {s.acf1.rho:+.2f} | {s.acf2.rho:+.2f} "
            f"| {s.vr[6][0]:.2f} | {cls} | {' '.join(fl) or '-'} |"
        )
    return out


def era_lines(
    rows: Mapping[int, tuple[float, dict[str, float]]], dose: Mapping[int, float]
) -> list[str]:  # pragma: no cover - needs the cache
    import gatenull6 as g6

    ms = [m for m in sorted(rows) if m in dose]
    dates = [first_day(m) for m in ms]
    x = [dose[m] for m in ms]
    y = [rows[m][0] for m in ms]
    out = []
    for cut in (g6.CUT, CUT2):
        line = g6.dry_run_line("W75", g6.regime_flag(dates, x, y, 1, cut=cut), 1)
        if cut != g6.CUT:
            line = line.replace("post-2008", f"from {cut}")
        out.append(f"cut {cut}: {line}")
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2

    n_all, n_sig, mkt, daily = load()
    dose = dose_series(n_all, 3)
    full = sorted(dose)
    rows = {m: v for m, v in build(mkt, daily, SPEC).items() if m in dose}
    dv = np.array([dose[m] for m in full])
    acf = acf1_of(dose)
    endgap = float(abs(dv[-1] - dv[0]) / dv.std(ddof=1))
    sd = float(dv.std(ddof=1))
    shift_ok = all(all((m - k) in dose for m in rows) for k in SHIFTS)
    rk = {k: rho_k(dose, sorted(rows), k) for k in SHIFTS}
    family = "iaaft" if endgap > 1 else "phase"
    other = "phase" if family == "iaaft" else "iaaft"
    gating = acf >= 0.8
    rd = np.array([dose[m] for m in rows])
    head = [
        f"counts {ym(min(n_all))} .. {ym(max(n_all))}: {len(n_all)} months, contiguous "
        f"{max(n_all) - min(n_all) + 1 == len(n_all)}; significant {ym(min(n_sig))} .. "
        f"{ym(max(n_sig))}: {len(n_sig)}",
        f"dose {ym(full[0])} .. {ym(full[-1])}: {len(full)}, contiguous "
        f"{full[-1] - full[0] + 1 == len(full)}",
        f"gate rows {len(rows)} ({ym(min(rows))} .. {ym(max(rows))}); all 40 shifts defined "
        f"{shift_ok}",
        f"dose (full) mean {dv.mean():+.3f}, SD {sd:.3f}; on gate rows mean {rd.mean():+.3f}, "
        f"SD {rd.std(ddof=1):.3f}; lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}",
        f"surrogate family: {family}; gating: {gating}",
        "rho_k: " + ", ".join(f"{k}: {v:+.2f}" for k, v in rk.items()),
        *era_lines(rows, dose),
    ]
    scr = screen_lines(n_all)
    print("\n".join(head))
    print("\n".join(scr))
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
        rr = {m: v for m, v in build(mkt, daily, sp).items() if m in d}
        cells.append((label, *fit(drop_rows(rr, drop or set()), d, sp)))

    cell("Horizon 1 month (NW 0)", replace(SPEC, h=1, lags=0))
    cell("Horizon 6 months (NW 6)", replace(SPEC, h=6, lags=6))
    cell("Horizon 12 months (NW 12)", replace(SPEC, h=12, lags=12))
    cell("No controls", replace(SPEC, ctrl=()))
    cell("Significant final rules only (not as-known)", SPEC, dose_series(n_sig, 3))
    cell("Rows 2004-10 .. 2014-12", replace(SPEC, last=mi(2014, 12)))
    cell("Rows 2015-01 .. 2025-06", replace(SPEC, first=mi(2015, 1)))
    cell("Without transition-window rows (2008, 2016, 2020, 2024)", SPEC, drop=transition_rows())
    cell("Without rows 2019-10 .. 2020-12", replace(SPEC, drop=(mi(2019, 10), mi(2020, 12))))
    cell("Twelve-month window (D12)", SPEC, dose_series(n_all, 12))
    ns, nu, no = null_stats(ts_shift), null_stats(ts_surr), null_stats(ts_other)
    lines = [
        "# W75 `rule-intensity`: results",
        "",
        "Card: `research/cards/wide-46.md`. Code: `research/lib/wide46.py`. One real run.",
        "",
        *[f"- {h}" for h in head],
        f"- **Gate: b {bb:+.3f} % over three months per unit of D ({bb * sd:+.3f} % per SD of "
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
        "Shifted t by k: "
        + ", ".join(f"{k}: {v:+.2f}" for k, v in zip(SHIFTS, ts_shift, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| Cell | b | t | rows |",
        "|---|---:|---:|---:|",
        *[f"| {lab} | {b:+.3f} | {tt:+.2f} | {n} |" for lab, b, tt, n in cells],
        "",
        "## Smoothing screen (monthly ln N)",
        "",
        "| Series | n | acf1 | acf2 | VR6 | class | flags |",
        "|---|---:|---:|---:|---:|---|---|",
        *scr,
        "",
    ]
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "rule-intensity.md").write_text("\n".join(lines))
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()
