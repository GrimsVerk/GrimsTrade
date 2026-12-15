# ruff: noqa: E501  (long table rows)
"""drought-uk-long-1 step 1: England-Wales rainfall dose properties and dose-only power.

Card: research/cards/drought-uk-long-1.md (pushed before any number). STEP 1 ONLY: no consol
return, no short rate and no statistic involving the outcome is read or computed here; the Bank of
England workbook is not opened. Power comes from `powercalib1`'s engine (through
`shortrateuklong1.guard_power`) on the true dose grid with synthetic outcomes only.

Data (read locally, never committed): Met Office HadUKP England and Wales monthly precipitation
(HadEWP), `<cache>/drought-uk-long-1/hadukp/HadEWP_monthly_totals.txt` (Open Government Licence;
cite Alexander and Jones 2001, www.metoffice.gov.uk/hadobs).

    uv run python -I research/lib/p8audit.py research/lib/droughtuklong1.py
        -> research/results/drought-uk-long-1-step1.md and .json (3 processes at most)
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import shortrateuklong1 as sr  # noqa: E402

RESULTS = HERE.parents[0] / "results"
Z = sr.Z
MECHANISMS = sr.MECHANISMS
FILE_REL = "drought-uk-long-1/hadukp/HadEWP_monthly_totals.txt"
WINDOW = 6  # the card's dose: 6-month rainfall total
SHOWN_WINDOWS = (3, 12)
CLIM_LO, CLIM_HI = 1767 * 12, 1961 * 12 + 9  # climatology over dose months 1767-01 .. 1961-10
LO, HI = 1767 * 12 + 4, 1961 * 12 + 11  # untouched leg: outcome months 1767-05 .. 1961-12
ALL_HI = 2015 * 12 + 5  # whole span (shown): outcome months to 2015-06 (consols end)
CORN = 1846 * 12 + 5  # 1846-06: outcome months up to it = before the Corn Law repeal (shown)
LAGS = 12
NULL_GUARD = 100_000
NULL_SHOWN = 20_000
WORKERS = 3
EARLIER_BEST = {"W32": 0.006, "R32": 0.005}  # power-floor-1, R1 lower reading at pooled IR 0.30

Series = dict[int, float]  # ym = year * 12 + month - 1 -> value


def ym_str(m: int) -> str:
    return f"{m // 12}-{m % 12 + 1:02d}"


# ------------------------------------------------------------------ dose


def parse_hadewp(text: str) -> Series:
    """Rows 'Year Jan .. Dec Annual'; a row counts only if its first token is a year. Missing
    values (negative, e.g. -99.9) are skipped."""
    out: Series = {}
    for line in text.splitlines():
        tok = line.split()
        if len(tok) < 13 or not tok[0].isdigit():
            continue
        yr = int(tok[0])
        for k in range(12):
            try:
                v = float(tok[1 + k])
            except ValueError:
                continue
            if math.isfinite(v) and v >= 0:
                out[yr * 12 + k] = v
    return out


def rolling_sum(r: Mapping[int, float], window: int) -> Series:
    """R_w(m) = sum of r over months m-window+1 .. m (all present)."""
    out: Series = {}
    for m in sorted(r):
        w = range(m - window + 1, m + 1)
        if all(x in r for x in w):
            out[m] = sum(r[x] for x in w)
    return out


def standardise(rw: Mapping[int, float], lo: int, hi: int) -> Series:
    """D(m) = (R_w(m) - mu_c) / sd_c, c = m's calendar month, mu and sd over dose months lo..hi."""
    mu, sd = {}, {}
    for c in range(12):
        v = np.array([x for m, x in rw.items() if lo <= m <= hi and m % 12 == c])
        mu[c], sd[c] = float(v.mean()), float(v.std(ddof=1))
    return {m: (x - mu[m % 12]) / sd[m % 12] for m, x in rw.items()}


def quarter_dose(d: Mapping[int, float], t: int) -> float:
    """Dq(t) = mean of D(t-4), D(t-3), D(t-2) (the next-quarter horizon, months m+2 .. m+4, in
    its non-overlapping monthly form); NaN if any is missing."""
    ks = (t - 4, t - 3, t - 2)
    if not all(k in d for k in ks):
        return float("nan")
    return sum(d[k] for k in ks) / 3.0


def grid(d: Mapping[int, float], lo: int, hi: int) -> np.ndarray:
    """(T, 1) grid of Dq on outcome months lo..hi, demeaned over its finite rows (the intercept)."""
    g = np.array([[quarter_dose(d, t)] for t in range(lo, hi + 1)])
    ok = np.isfinite(g)
    g[ok] -= g[ok].mean()
    return g


def props(d: Mapping[int, float], lo: int, hi: int) -> dict[str, Any]:
    """Dose-side properties only (D on dose months, Dq on outcome months lo..hi)."""
    ms = [m for m in sorted(d) if lo - 4 <= m <= hi - 2]
    x = np.array([d[m] for m in ms])
    q = np.array([quarter_dose(d, t) for t in range(lo, hi + 1)])
    q = q[np.isfinite(q)]
    eras = {}
    for a, b, lab in ((lo, 1815 * 12 + 11, "to 1815"), (1816 * 12, 1846 * 12 + 11, "1816-1846"),
                      (1847 * 12, 1913 * 12 + 11, "1847-1913"), (1914 * 12, hi, "1914-end")):  # fmt: skip
        v = np.array([d[m] for m in ms if a <= m <= b])
        if len(v) > 24:
            eras[lab] = {"n": len(v), "mean": float(v.mean()), "sd": float(v.std()),
                         "acf1": sr.acf(v, 1), "acf12": sr.acf(v, 12)}  # fmt: skip
    return {"dose_months": len(ms), "first": ym_str(ms[0]), "last": ym_str(ms[-1]),
            "sd": float(x.std()), "acf1": sr.acf(x, 1), "acf2": sr.acf(x, 2), "acf3": sr.acf(x, 3),
            "acf6": sr.acf(x, 6), "acf12": sr.acf(x, 12), "rows": int(len(q)),
            "dq_sd": float(q.std()), "dq_acf1": sr.acf(q, 1), "dq_acf3": sr.acf(q, 3),
            "dq_acf12": sr.acf(q, 12), "eras": eras}  # fmt: skip


# ------------------------------------------------------------------ run (needs the cache)


def load() -> Series:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    return parse_hadewp((cache_root() / FILE_REL).read_text())


def _job(
    args: tuple[str, int, int, int, int, int],
) -> tuple[str, int, dict[str, Any]]:  # pragma: no cover
    name, w, lo, hi, nd, ci = args
    rain = load()
    d = standardise(rolling_sum(rain, w), CLIM_LO, CLIM_HI)
    g = grid(d, lo, hi)
    return name, ci, sr.guard_power(g, 12, "market", LAGS, nd, sr.CELLS[ci])


def run(
    workers: int = WORKERS,
) -> dict[str, Any]:  # pragma: no cover - minutes of CPU, needs the cache
    from multiprocessing import get_context

    rain = load()
    out: dict[str, Any] = {
        "z": Z,
        "mechanisms": MECHANISMS,
        "rain_span": [ym_str(min(rain)), ym_str(max(rain)), len(rain)],
    }
    out["props"] = {}
    for w in (WINDOW, *SHOWN_WINDOWS):
        d = standardise(rolling_sum(rain, w), CLIM_LO, CLIM_HI)
        out["props"][f"{w}-month"] = props(d, LO, HI)
    jobs: list[tuple[str, int, int, int, int, int]] = [
        ("untouched 1767-1961 (guard)", WINDOW, LO, HI, NULL_GUARD, ci)
        for ci in range(len(sr.CELLS))
    ]
    jobs += [
        ("untouched, 3-month dose (shown)", 3, LO, HI, NULL_SHOWN, 0),
        ("untouched, 12-month dose (shown)", 12, LO, HI, NULL_SHOWN, 0),
        ("outcome months to 1846-06 (shown)", WINDOW, LO, CORN, NULL_SHOWN, 0),
        (
            "whole span 1767-2015 (shown; includes W32 / R32 years)",
            WINDOW,
            LO,
            ALL_HI,
            NULL_SHOWN,
            0,
        ),
    ]
    with get_context("spawn").Pool(workers) as pool:
        res = pool.map(_job, jobs, chunksize=1)
    out["power"] = {}
    for name, _ci, r in res:  # pool.map keeps the job order
        out["power"].setdefault(name, []).append(r)
    return out


def guard_of(o: Mapping[str, Any]) -> dict[str, Any]:
    new = sr.lowest(o["power"]["untouched 1767-1961 (guard)"])
    best = max(EARLIER_BEST.values())
    go = bool(new >= 0.70 and new >= 2 * best)
    return {"new": new, "best_earlier": best, "go": go}


# ------------------------------------------------------------------ report


def report_md(o: Mapping[str, Any]) -> str:
    L = ["# drought-uk-long-1 step 1: rainfall dose properties and dose-only power (no outcome read)", "",
         f"Bar 0.10 / {o['mechanisms']} mechanisms, z {o['z']:.3f}. Code `research/lib/droughtuklong1.py`. "
         "Synthetic outcomes only; no consol yield or short rate opened. Dose: Met Office HadUKP England and Wales "
         "monthly precipitation (Alexander and Jones 2001; www.metoffice.gov.uk/hadobs), "
         f"{o['rain_span'][0]} .. {o['rain_span'][1]} ({o['rain_span'][2]} months on file). No rainfall value is shown here.", "",
         "## Dose properties (D: standardised w-month rainfall, wet positive; Dq: mean of D over t-4 .. t-2)", "",
         "| Window | Dose months | First | Last | SD D | acf1 | acf2 | acf3 | acf6 | acf12 | Rows (Dq) | acf1 Dq | acf3 Dq | acf12 Dq |",
         "|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for k, p in o["props"].items():
        L.append(f"| {k} | {p['dose_months']} | {p['first']} | {p['last']} | {p['sd']:.3f} | {p['acf1']:.3f} | {p['acf2']:.3f} | {p['acf3']:.3f} | "
                 f"{p['acf6']:.3f} | {p['acf12']:.3f} | {p['rows']} | {p['dq_acf1']:.3f} | {p['dq_acf3']:.3f} | {p['dq_acf12']:.3f} |")  # fmt: skip
    p6 = o["props"][f"{WINDOW}-month"]
    L += [
        "",
        f"By era ({WINDOW}-month dose; mean and SD against the 1767-1961 climatology):",
        "",
        "| Era | Dose months | Mean | SD | acf1 | acf12 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for e, v in p6["eras"].items():
        L.append(
            f"| {e} | {v['n']} | {v['mean']:+.3f} | {v['sd']:.3f} | {v['acf1']:.3f} | {v['acf12']:.3f} |"
        )
    L += ["", "## Power at a pooled (per-year) IR, against each design's own null critical value", "",
          "Reading (i): mean t / sqrt(years); reading (ii): direct annualised Sharpe of the implied position. "
          "Power in %: at z / at the own critical value.", "",
          "| Design | Cell | Years | Rows | Own crit (null draws) | per-market / pooled (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |",
          "|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|"]  # fmt: skip
    for name, res in o["power"].items():
        nd = NULL_GUARD if "guard" in name else NULL_SHOWN
        for r in res:
            cells = []
            for x in r["readings"]:
                cells += [f"{100 * x['t_power_z']:.1f} / {100 * x['t_power_crit']:.1f}",
                          f"{100 * x['s_power_z']:.1f} / {100 * x['s_power_crit']:.1f}"]  # fmt: skip
            L.append(f"| {name} | {r['cell']} | {r['years']:.1f} | {r['rows_n']} | {r['null_crit']:.3f} ({nd:,}) | {r['ratio_t']:.3f} | {r['ratio_s']:.3f} | "
                     + " | ".join(cells) + f" | {100 * sr.analytic(0.30, r['years'], r['null_crit']):.1f} |")  # fmt: skip
    g = o["guard"]
    L += ["", "## Step-1 stop rule (card)", "",
          f"- Guard figure: lowest power at pooled IR 0.30 over the three cells and both readings, untouched leg, own critical value: **{100 * g['new']:.1f}%**.",
          f"- Earlier best (power-floor-1, W32 / R32 lower readings): {100 * g['best_earlier']:.1f}%; twice: {200 * g['best_earlier']:.1f}%.",
          f"- Needs >= 70% and >= twice the earlier best: **{'GO (the lead decides step 2)' if g['go'] else 'STOP at step 1'}**."]  # fmt: skip
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    js = RESULTS / "drought-uk-long-1-step1.json"
    if argv[1:2] == ["report"]:
        o = json.loads(js.read_text())
    else:
        o = run()
        o["guard"] = guard_of(o)
        js.write_text(json.dumps(o, indent=1) + "\n")
    (RESULTS / "drought-uk-long-1-step1.md").write_text(report_md(o))
    print(report_md(o))


if __name__ == "__main__":
    main(sys.argv)
