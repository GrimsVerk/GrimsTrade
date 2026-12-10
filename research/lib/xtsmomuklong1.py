# ruff: noqa: E501  (long table rows)
"""Lane xtsmom-uk-long-1, STEP 1 ONLY: the dose of a cross-asset time-series momentum re-test of
`xtsmom` on UK shares and consols (Bank of England "A millennium of macroeconomic data" v3.1:
free to download; the publisher's website terms allow personal or internal non-commercial use;
reuse or republication needs permission; third-party series inside it remain their owners'), its properties (coverage, persistence, splices) and its dose-only power by simulation.
Card: research/cards/xtsmom-uk-long-1.md (pushed before any number).

This module never reads an outcome against the dose: no later return is lined up with a dose, no
regression, correlation or plot of dose and later returns. Returns are computed only inside the
dose (the OTHER asset's past 12 months) and the controls (the own asset's past 12 months and month
m), all as known at the end of month m. The outcome month m+2 is used only as a coverage mask
(whether its level exists), never as a value.

    uv run python -I research/lib/p8audit.py research/lib/xtsmomuklong1.py dose    # -> results/xtsmom-uk-long-1-dose.json
    uv run python -I research/lib/p8audit.py research/lib/xtsmomuklong1.py power   # -> results/xtsmom-uk-long-1-power.json (2 processes)
    uv run python -I research/lib/xtsmomuklong1.py report                           # -> results/xtsmom-uk-long-1.md
"""

from __future__ import annotations

import json
import math
import re
import sys
from collections.abc import Mapping, Sequence
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import powercalib1 as pc  # noqa: E402
from insure1709 import MONTHS, xlsx_sheet, ym, ym_str  # noqa: E402

RESULTS = HERE.parent / "results"
DOSE_JSON = RESULTS / "xtsmom-uk-long-1-dose.json"
POWER_JSON = RESULTS / "xtsmom-uk-long-1-power.json"
REPORT = RESULTS / "xtsmom-uk-long-1.md"
CSV_REL = "jst-autocorr-2/boe/monthly.csv"
XLSX_REL = "insure-1709-1/boe/millennium.xlsx"
SHARES = "spliced-monthly-share-price-index-weighted-by-market"
CONSOL = "long-term-consols-yield-1753-2015-corrected-for-goschen-s"
CASH = "spliced-series-for-discount-rate-on-prime-short-term-paper"
BANK_RATE = "bank-rate-1694-2015"
M13 = "M13. Mthly share prices 1709+ "
M10 = "M10. Mthly long-term rates"
# source columns (0-based) and their labels, from the sheets' header rows (card, "Data")
M13_SOURCES = {2: "Neal 1709-1824", 3: "GRS with mines", 4: "GRS without mines", 5: "Hayek",
               6: "Acheson cap-weighted", 7: "Acheson paid-up", 8: "Acheson unweighted",
               9: "Smith and Horne 1867-1914", 10: "LCES interpolated annual", 11: "LCES 20 industrials",
               12: "Banker's Magazine 1896-1907", 13: "Banker's Magazine 1907-1921",
               14: "Morgan 1914-1925 (around the 20th)", 15: "Banker's Magazine 1921-1956",
               16: "BM fixed interest", 17: "BM variable dividend", 18: "Actuaries 1938 base",
               19: "Actuaries 1950 base", 20: "Actuaries 1957 base", 21: "FTSE All-Share",
               22: "FTSE industrials"}  # fmt: skip
M13_SPLICED = 23
INTERPOLATED = {"LCES interpolated annual"}
M10_SOURCES = {2: "Neal 1753-1823 (end month)", 3: "Odlyzko 1823-1860 (last week)",
               4: "Odlyzko weekly average", 5: "publisher D 1840-1852", 6: "publisher D 1852-1888",
               7: "Capie-Webber uncorrected 1870-1982 (mixture)", 8: "Klovland 1870-1914 corrected (last Friday)",
               9: "2.5% consols (monthly average)"}  # fmt: skip
M10_SPLICED = 10
M9 = "M9. Mthly short-term rates"
M9_BANK_RATE, M9_PRIME = (
    2,
    14,
)  # Bank Rate / official rates; spliced prime-paper discount rate 1718-2005
TOL = 1e-6
FIRST, LAST = ym(1709, 1), ym(2017, 12)
LAGS = 12
WARS = ((ym(1793, 2), ym(1815, 6)), (ym(1914, 7), ym(1918, 11)), (ym(1939, 9), ym(1945, 8)))
SEED = 20261209
WORKERS = 2  # the brief's cap: at most 2 processes

Levels = dict[int, float]


# ------------------------------------------------------------------ reading


def cache_root() -> Path:
    from grimstrade.cache import cache_root as cr

    return cr()


def read_csv(path: Path, ids: Sequence[str]) -> dict[str, Levels]:
    import csv

    out: dict[str, Levels] = {v: {} for v in ids}
    with path.open(newline="") as fh:
        for r in csv.DictReader(fh):
            v = r["variable_id"]
            if v in out and r["value"].strip():
                out[v][ym(int(r["year"]), int(r["month"]))] = float(r["value"])
    return out


def sheet_columns(rows: Sequence[dict[int, str]], cols: Sequence[int]) -> dict[int, Levels]:
    """Numeric columns of a monthly sheet (year in column 0, carried down; month name in 1)."""
    out: dict[int, Levels] = {c: {} for c in cols}
    year: int | None = None
    for r in rows:
        y, mo = r.get(0, ""), r.get(1, "")
        if re.fullmatch(r"[0-9]{4}(\.0)?", y):
            year = int(float(y))
        if year is None or mo not in MONTHS:
            continue
        m = ym(year, MONTHS.index(mo) + 1)
        for c in cols:
            x = r.get(c)
            if x is not None and re.fullmatch(r"-?[0-9.]+(E-?[0-9]+)?", x):
                out[c][m] = float(x)
    return out


# ------------------------------------------------------------------ splices (dose side)


def match_sources(spliced: Levels, sources: Mapping[int, Levels], names: Mapping[int, str],
                  by: str) -> dict[int, str]:  # fmt: skip
    """Per month of the spliced column, the first source whose change (by='change') or level
    (by='level') equals the spliced one within TOL (relative); 'unmatched' otherwise."""
    lab: dict[int, str] = {}
    for m in sorted(spliced):
        hit = "unmatched"
        for c, src in sources.items():
            if by == "change":
                if (
                    all(k in src and k in spliced for k in (m, m - 1))
                    and src[m - 1]
                    and spliced[m - 1]
                    and abs(src[m] / src[m - 1] - spliced[m] / spliced[m - 1]) < TOL
                ):
                    hit = names[c]
                    break
            elif m in src and abs(src[m] - spliced[m]) <= TOL * max(1.0, abs(spliced[m])):
                hit = names[c]
                break
        lab[m] = hit
    return lab


def runs(lab: Mapping[int, str], lev: Levels) -> list[dict[str, Any]]:
    """Maximal runs of consecutive months with the same label; zero-change share per run."""
    out: list[dict[str, Any]] = []
    for m in sorted(lab):
        if out and out[-1]["label"] == lab[m] and m == out[-1]["last"] + 1:
            out[-1]["last"] = m
        else:
            out.append({"label": lab[m], "first": m, "last": m})
    for r in out:
        ms = [k for k in range(r["first"], r["last"] + 1) if k - 1 in lev]
        r["n"] = r["last"] - r["first"] + 1
        r["zero_share"] = (sum(lev[k] == lev[k - 1] for k in ms) / len(ms)) if ms else math.nan
    return out


def constant_change_months(lev: Levels, run: int = 6, tol: float = 1e-9) -> set[int]:
    """Months inside runs of >= `run` equal non-zero log changes (a geometric-interpolation mark)."""
    ms = sorted(m for m in lev if m - 1 in lev and lev[m] > 0 and lev[m - 1] > 0)
    ch = {m: math.log(lev[m] / lev[m - 1]) for m in ms}
    out: set[int] = set()
    cur: list[int] = []
    for m in ms:
        if cur and m == cur[-1] + 1 and abs(ch[m] - ch[cur[-1]]) < tol and ch[m] != 0.0:
            cur.append(m)
        else:
            if len(cur) >= run:
                out.update(cur)
            cur = [m]
    if len(cur) >= run:
        out.update(cur)
    return out


# ------------------------------------------------------------------ dose construction


def cash_rate(cash: Levels, bank: Levels) -> Levels:
    """Prime-paper discount rate, Bank Rate where it is missing (card)."""
    out = dict(bank)
    out.update(cash)
    return out


def share_returns(p: Levels, c: Levels) -> dict[int, float]:
    """Excess log return of the share index, dated m (m-1 to m)."""
    return {m: math.log(p[m] / p[m - 1]) - math.log(1 + c[m - 1] / 1200)
            for m in p if m - 1 in p and m - 1 in c and p[m] > 0 and p[m - 1] > 0}  # fmt: skip


def consol_returns(y: Levels, c: Levels) -> dict[int, float]:
    """Excess log return of a perpetuity priced from its yield y (% a year): the coupon cancels."""
    return {m: math.log(y[m - 1] / y[m] + y[m - 1] / 1200) - math.log(1 + c[m - 1] / 1200)
            for m in y if m - 1 in y and m - 1 in c and y[m] > 0 and y[m - 1] > 0}  # fmt: skip


def vol_and_z12(
    r: Mapping[int, float],
) -> tuple[dict[int, float], dict[int, float], dict[int, float]]:
    """As known at m: s(m) = SD of r over m-35..m (>= 24 present); z12(m) = sum r(m-11..m) /
    (s(m) sqrt 12) (all 12 present); z1(m) = r(m) / s(m)."""
    s: dict[int, float] = {}
    z12: dict[int, float] = {}
    z1: dict[int, float] = {}
    for m in sorted(r):
        w = [r[k] for k in range(m - 35, m + 1) if k in r]
        if len(w) < 24:
            continue
        sd = float(np.std(w, ddof=1))
        if not sd > 0:
            continue
        s[m] = sd
        z1[m] = r[m] / sd
        if all(k in r for k in range(m - 11, m + 1)):
            z12[m] = sum(r[k] for k in range(m - 11, m + 1)) / (sd * math.sqrt(12))
    return s, z12, z1


def build(rE: Mapping[int, float], rB: Mapping[int, float], flagged: set[int],
          first: int = FIRST, last: int = LAST) -> dict[str, Any]:  # fmt: skip
    """The dose grid (months x 2 legs: E = shares outcome, B = consols outcome), signed as the card
    says (leg B's dose = -z12_E), its controls, and the row mask. Outcome month m+2 enters only
    as 'its return exists' (coverage), never as a value. `flagged` = return months on an
    interpolated source (shares or consols): a row touching one in m-11..m or m+2 is dropped."""
    _, zE, z1E = vol_and_z12(rE)
    _, zB, z1B = vol_and_z12(rB)
    months = np.arange(first, last + 1)
    T = len(months)
    dose = np.full((T, 2), np.nan)
    ctrl = np.full((T, 2, 2), np.nan)
    for i, m in enumerate(months):
        m = int(m)
        if any(k in flagged for k in range(m - 11, m + 1)):
            continue
        # leg E: outcome shares at m+2; dose = bond past 12m; controls = own z12, own z1
        if m in zB and m in zE and m in z1E and (m + 2) in rE and (m + 2) not in flagged:
            dose[i, 0] = zB[m]
            ctrl[i, 0] = (zE[m], z1E[m])
        # leg B: outcome consols at m+2; dose = -(share past 12m); controls = own z12, own z1
        if m in zE and m in zB and m in z1B and (m + 2) in rB and (m + 2) not in flagged:
            dose[i, 1] = -zE[m]
            ctrl[i, 1] = (zB[m], z1B[m])
    return {"months": months, "dose": dose, "ctrl": ctrl}


def residualise(dose: np.ndarray, ctrl: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """The dose as it enters the fit: per leg, residual of the dose on an intercept and the leg's
    two controls over the leg's rows in `mask` (Frisch-Waugh); NaN off the mask."""
    out = np.full(dose.shape, np.nan)
    for j in range(dose.shape[1]):
        mk = mask[:, j]
        if mk.sum() < 10:
            continue
        X = np.column_stack([np.ones(mk.sum()), ctrl[mk, j, :]])
        y = dose[mk, j]
        beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        out[mk, j] = y - X @ beta
    return out


def acf(x: np.ndarray, lag: int) -> float:
    """Lag autocorrelation of one leg's series over pairs where both are present (demeaned)."""
    mk = np.isfinite(x)
    v = np.where(mk, x - np.nanmean(x), 0.0)
    both = mk[lag:] & mk[:-lag]
    den = float((v[mk] ** 2).sum())
    return float((v[lag:] * v[:-lag] * both).sum()) / den if den > 0 else math.nan


def r2_on_controls(dose: np.ndarray, ctrl: np.ndarray, mask: np.ndarray) -> list[float]:
    res = residualise(dose, ctrl, mask)
    out = []
    for j in range(dose.shape[1]):
        mk = mask[:, j]
        d = dose[mk, j] - dose[mk, j].mean()
        out.append(1 - float((res[mk, j] ** 2).sum()) / float((d * d).sum()))
    return out


# ------------------------------------------------------------------ spans (masks on the outcome month)


def span_mask(months: np.ndarray, base: np.ndarray, span: str) -> np.ndarray:
    """Row masks for the card's spans; the outcome month is m+2."""
    out_m = months + 2
    keep = np.ones(len(months), dtype=bool)
    if span == "full":
        pass
    elif span == "unseen":
        keep = out_m <= ym(1979, 12)
    elif span == "pre1800":
        keep = out_m <= ym(1799, 12)
    elif span == "from1826":
        keep = months - 11 >= ym(1826, 1)
    elif span == "nowar":
        for a, b in WARS:
            keep &= ~((out_m >= a) & (out_m <= b))
    elif span in ("last64", "last64E"):
        keep = (out_m >= ym(1953, 1)) & (out_m <= ym(2016, 12))
    elif span == "last32":
        keep = (out_m >= ym(1985, 1)) & (out_m <= ym(2016, 12))
    else:
        raise ValueError(span)
    m = base & keep[:, None]
    if span == "last64E":
        m[:, 1] = False
    return m


def trim(x: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Cut leading/trailing months with no row; legs with no row dropped."""
    rows = np.flatnonzero(mask.any(axis=1))
    cols = np.flatnonzero(mask.any(axis=0))
    y = np.where(mask, x, np.nan)
    return y[rows[0] : rows[-1] + 1][:, cols]


# ------------------------------------------------------------------ the dose step


def load_all() -> dict[str, Any]:
    root = cache_root()
    lv = read_csv(root / CSV_REL, [SHARES, CONSOL, CASH, BANK_RATE])
    wb = root / XLSX_REL
    m13 = sheet_columns(xlsx_sheet(wb, M13), [*M13_SOURCES, M13_SPLICED])
    m10 = sheet_columns(xlsx_sheet(wb, M10), [*M10_SOURCES, M10_SPLICED])
    m9 = sheet_columns(xlsx_sheet(wb, M9), [M9_BANK_RATE, M9_PRIME])
    # values from the publisher's own workbook (amendment 1 of the card); the CSV mirror is a cross-check only
    ser = {"p": m13[M13_SPLICED], "y": m10[M10_SPLICED], "c": cash_rate(m9[M9_PRIME], m9[M9_BANK_RATE]),
           "prime": m9[M9_PRIME]}  # fmt: skip
    return {"lv": lv, "m13": m13, "m10": m10, "m9": m9, "ser": ser}


def dose_step() -> dict[str, Any]:
    d = load_all()
    lv, m13, m10, m9 = d["lv"], d["m13"], d["m10"], d["m9"]
    p, y, c = d["ser"]["p"], d["ser"]["y"], d["ser"]["c"]
    # splices: workbook spliced column against its sources; CSV against the workbook
    lab13 = match_sources(m13[M13_SPLICED], {k: m13[k] for k in M13_SOURCES}, M13_SOURCES, "change")
    lab10 = match_sources(m10[M10_SPLICED], {k: m10[k] for k in M10_SOURCES}, M10_SOURCES, "level")
    csv_vs_wb = {
        "shares": _agree(lv[SHARES], p, "change"),
        "consols": _agree(lv[CONSOL], y, "level"),
        "prime": _agree(lv[CASH], m9[M9_PRIME], "level"),
        "bank_rate": _agree(lv[BANK_RATE], m9[M9_BANK_RATE], "level"),
    }
    interp_src = {m for m, s in lab13.items() if s in INTERPOLATED}
    cc_sh, cc_co = constant_change_months(p), constant_change_months(y)
    flagged = interp_src | cc_sh | cc_co
    rE, rB = share_returns(p, c), consol_returns(y, c)
    g = build(rE, rB, flagged)
    months, dose, ctrl = g["months"], g["dose"], g["ctrl"]
    base = np.isfinite(dose) & np.isfinite(ctrl).all(axis=2)
    ent = residualise(dose, ctrl, base)
    legs = (
        "E (shares outcome; dose = consol past 12m)",
        "B (consols outcome; dose = minus share past 12m)",
    )
    leg_stats = []
    r2 = r2_on_controls(dose, ctrl, base)
    for j, name in enumerate(legs):
        mk = base[:, j]
        ms = months[mk]
        gaps = int((np.diff(ms) > 1).sum())
        leg_stats.append({
            "leg": name, "rows": int(mk.sum()), "first": ym_str(int(ms[0])), "last": ym_str(int(ms[-1])),
            "first_outcome": ym_str(int(ms[0]) + 2), "last_outcome": ym_str(int(ms[-1]) + 2), "gaps": gaps,
            "sd_raw": float(np.std(dose[mk, j], ddof=1)), "acf1_raw": acf(np.where(base[:, j], dose[:, j], np.nan), 1),
            "acf12_raw": acf(np.where(base[:, j], dose[:, j], np.nan), 12), "acf1_entering": acf(ent[:, j], 1),
            "acf12_entering": acf(ent[:, j], 12), "r2_on_controls": r2[j],
        })  # fmt: skip
    both = base.all(axis=1)
    cross = float(np.corrcoef(dose[both, 0], dose[both, 1])[0, 1])
    cross_ent = float(np.corrcoef(ent[both, 0], ent[both, 1])[0, 1])
    spans = {}
    for sp in ("full", "unseen", "pre1800", "from1826", "nowar", "last64", "last64E", "last32"):
        mk = span_mask(months, base, sp)
        rows = np.flatnonzero(mk.any(axis=1))
        spans[sp] = {"rows": int(mk.sum()), "months": int(len(rows)), "years": len(rows) / 12,
                     "first": ym_str(int(months[rows[0]])), "last": ym_str(int(months[rows[-1]]))}  # fmt: skip
    out = {
        "splices_shares": _runs_json(runs(lab13, m13[M13_SPLICED])),
        "splices_consols": _runs_json(runs(lab10, m10[M10_SPLICED])),
        "csv_vs_workbook": csv_vs_wb,
        "flagged_interpolated_source": len(interp_src), "flagged_constant_change_shares": len(cc_sh),
        "flagged_constant_change_consols": len(cc_co), "flagged_runs": _month_runs(flagged),
        "cash_coverage": {"prime_first": ym_str(min(m9[M9_PRIME])), "prime_last": ym_str(max(m9[M9_PRIME])),
                          "bank_rate_months_used": sum(1 for m in c if m not in m9[M9_PRIME] and FIRST <= m <= LAST)},
        "series_coverage": {"shares": [ym_str(min(p)), ym_str(max(p)), len(p)], "consols": [ym_str(min(y)), ym_str(max(y)), len(y)]},
        "returns_coverage": {"shares": [ym_str(min(rE)), ym_str(max(rE)), len(rE)],
                             "consols": [ym_str(min(rB)), ym_str(max(rB)), len(rB)]},
        "legs": leg_stats, "cross_corr_raw": cross, "cross_corr_entering": cross_ent, "spans": spans,
    }  # fmt: skip
    return out


def _agree(a: Levels, b: Levels, by: str) -> dict[str, int]:
    common = sorted(set(a) & set(b))
    if by == "level":
        bad = sum(abs(a[m] - b[m]) > TOL * max(1.0, abs(b[m])) for m in common)
    else:
        bad = sum(
            abs(a[m] / a[m - 1] - b[m] / b[m - 1]) > TOL
            for m in common
            if m - 1 in a and m - 1 in b and a[m - 1] and b[m - 1]
        )
    return {"common_months": len(common), "differ": int(bad)}


def _runs_json(rr: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"label": r["label"], "first": ym_str(r["first"]), "last": ym_str(r["last"]), "n": r["n"],
             "zero_share": r["zero_share"]} for r in rr]  # fmt: skip


def _month_runs(ms: set[int]) -> list[list[str]]:
    out: list[list[int]] = []
    for m in sorted(ms):
        if out and m == out[-1][1] + 1:
            out[-1][1] = m
        else:
            out.append([m, m])
    return [[ym_str(a), ym_str(b)] for a, b in out]


# ------------------------------------------------------------------ power (dose only)

CELLS = {  # name: (eg, df, w_slow, flip leg B's sign back = negative co-movement form)
    "primary t5 eg0.40": (0.40, 5.0, 0.0, False),
    "gauss eg0.40": (0.40, None, 0.0, False),
    "t5 eg0": (0.0, 5.0, 0.0, False),
    "t5 eg0.40 negative co-movement": (0.40, 5.0, 0.0, True),
    "t5 eg0.40 slow 0.2": (0.40, 5.0, 0.2, False),
}
JOBS = [("full", c) for c in CELLS] + [
    (s, "primary t5 eg0.40")
    for s in ("unseen", "pre1800", "from1826", "nowar", "last64", "last64E", "last32")
]
GUARD_SPANS = ("full", "unseen", "pre1800", "from1826", "nowar")
PILOT, DRAWS, SHARPE_DRAWS = 1000, 2000, 1000
NULL_GUARD, NULL_OTHER = 100_000, 20_000


def direct_sharpe(x: np.ndarray, ir: float, cell: pc.Cell, draws: int, seed: int) -> float:
    """Mean annualised Sharpe of the portfolio sum_legs d~ x y, y = beta d~ + e, with the helper's
    own plant (beta = ir / sqrt 12 x noise SD, d~ the entering dose at unit SD), synthetic e."""
    mask = np.isfinite(x)
    tt, mm = x.shape
    rng = np.random.default_rng([seed, tt, mm])
    sig = pc.noise_sd(pc.synth_noise(rng, tt, mm, 100, cell, 12), mask, "market")
    beta = ir / math.sqrt(12) * sig
    d0 = pc.within(np.where(mask, x, 0.0)[:, :, None], mask, "market")
    d0 = d0 / np.sqrt((d0 * d0).sum() / mask.sum())
    live = mask.any(axis=1)
    out = []
    for start in range(0, draws, 50):
        s = min(50, draws - start)
        e = pc.synth_noise(rng, tt, mm, s, cell, 12)
        y = np.where(mask[:, :, None], beta * d0 + e, 0.0)
        g = (d0 * y).sum(axis=1)[live]  # (T_live, s)
        out.append(g.mean(axis=0) / g.std(axis=0, ddof=1) * math.sqrt(12))
    return float(np.concatenate(out).mean())


def power_job(args: tuple[str, str, np.ndarray]) -> dict[str, Any]:
    span, cname, x = args
    eg, df, w_slow, neg = CELLS[cname]
    if neg and x.shape[1] == 2:
        x = x.copy()
        x[:, 1] = -x[:, 1]
    cell = pc.Cell("lane", eg, 0.0, df, w_slow)
    kw = {
        "ppy": 12,
        "lags": LAGS,
        "effects": "market",
        "eg": eg,
        "df": df,
        "w_slow": w_slow,
        "seed": SEED,
    }
    pilot = pc.design_power(x, irs=(0.0, 0.30), draws=PILOT, **kw)  # type: ignore[arg-type]
    k_y = pilot["rows"][1]["yardstick_ir"] / 0.30
    k_s = direct_sharpe(x, 0.30, cell, SHARPE_DRAWS, SEED) / 0.30
    plants = {f"{rd}{th}": th / k for th in (0.15, 0.30) for rd, k in (("Y", k_y), ("S", k_s))}
    irs = (0.0, *plants.values())
    nd = (
        NULL_GUARD
        if (span in GUARD_SPANS and cname.startswith("primary"))
        or (span == "full" and cname.startswith("gauss"))
        else NULL_OTHER
    )
    res = pc.design_power(x, irs=irs, draws=DRAWS, null_draws=nd, **kw)  # type: ignore[arg-type]
    crit = res["null_crit"]
    rows = {}
    for (key, plant), row in zip(plants.items(), res["rows"][1:], strict=True):
        rows[key] = {"plant_per_leg": plant, "power_z": row["power_a"], "power_null": row["power_a_null"],
                     "power_guard": min(row["power_a"], row["power_a_null"]), "mean_t": row["mean_t"],
                     "yardstick_ir": row["yardstick_ir"]}  # fmt: skip
    return {"span": span, "cell": cname, "months": int(x.shape[0]), "legs": int(x.shape[1]),
            "rows_n": int(np.isfinite(x).sum()), "years": float(np.isfinite(x).any(axis=1).sum() / 12),
            "k_yardstick": k_y, "k_sharpe": k_s, "null_draws": nd, "null_crit": crit, "z": pc.Z,
            "size_z": res["rows"][0]["power_a"], "dose": res["dose"], "rows": rows,
            "formula_f1_030": pc.formula_power(0.30, res["n_eff_f1"])}  # fmt: skip


def power_step() -> list[dict[str, Any]]:
    d = load_all()
    m13 = d["m13"]
    p, y, c = d["ser"]["p"], d["ser"]["y"], d["ser"]["c"]
    lab13 = match_sources(m13[M13_SPLICED], {k: m13[k] for k in M13_SOURCES}, M13_SOURCES, "change")
    flagged = (
        {m for m, s in lab13.items() if s in INTERPOLATED}
        | constant_change_months(p)
        | constant_change_months(y)
    )
    g = build(share_returns(p, c), consol_returns(y, c), flagged)
    months, dose, ctrl = g["months"], g["dose"], g["ctrl"]
    base = np.isfinite(dose) & np.isfinite(ctrl).all(axis=2)
    jobs = []
    for span, cname in JOBS:
        mk = span_mask(months, base, span)
        ent = residualise(dose, ctrl, mk)  # controls fitted on the span's own rows
        jobs.append((span, cname, trim(ent, mk)))
    with Pool(WORKERS) as pool:
        return pool.map(power_job, jobs)


# ------------------------------------------------------------------ report


def f(v: float | None, n: int = 2) -> str:
    return "-" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.{n}f}"


def report_md(dz: Mapping[str, Any], pw: Sequence[Mapping[str, Any]]) -> str:
    L = ["# xtsmom-uk-long-1: dose properties and dose-only power (step 1)", "",
         "Generated by `research/lib/xtsmomuklong1.py report` from `results/xtsmom-uk-long-1-dose.json` and",
         "`results/xtsmom-uk-long-1-power.json`. Card `research/cards/xtsmom-uk-long-1.md`. Dose only: no outcome read.", "",
         "## Splices of the share index (M13 spliced column, matched by monthly change)", "",
         "| source | first | last | months | zero-change share |", "|---|---|---|---:|---:|"]  # fmt: skip
    for r in dz["splices_shares"]:
        L.append(f"| {r['label']} | {r['first']} | {r['last']} | {r['n']} | {f(r['zero_share'])} |")
    L += ["", "## Splices of the consol yield (M10 spliced column, matched by level)", "",
          "| source | first | last | months | zero-change share |", "|---|---|---|---:|---:|"]  # fmt: skip
    for r in dz["splices_consols"]:
        L.append(f"| {r['label']} | {r['first']} | {r['last']} | {r['n']} | {f(r['zero_share'])} |")
    L += ["", f"CSV against the workbook: shares {dz['csv_vs_workbook']['shares']}, consols {dz['csv_vs_workbook']['consols']}.",
          f"Flagged months (interpolated source {dz['flagged_interpolated_source']}, constant-change runs shares "
          f"{dz['flagged_constant_change_shares']}, consols {dz['flagged_constant_change_consols']}): "
          + ", ".join(f"{a}..{b}" for a, b in dz["flagged_runs"]) + ".",
          f"Cash: prime-paper rate {dz['cash_coverage']['prime_first']}..{dz['cash_coverage']['prime_last']}; Bank Rate fills "
          f"{dz['cash_coverage']['bank_rate_months_used']} months.", "",
          "## The dose per leg", "",
          "| leg | rows | dose months | outcome months | gaps | SD raw | acf1 raw | acf12 raw | acf1 entering | acf12 entering | R2 on controls |",
          "|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for s in dz["legs"]:
        L.append(f"| {s['leg']} | {s['rows']} | {s['first']}..{s['last']} | {s['first_outcome']}..{s['last_outcome']} | {s['gaps']} | "
                 f"{f(s['sd_raw'])} | {f(s['acf1_raw'])} | {f(s['acf12_raw'])} | {f(s['acf1_entering'])} | {f(s['acf12_entering'])} | {f(s['r2_on_controls'])} |")  # fmt: skip
    L += ["", f"Same-month correlation of the two legs' signed doses: raw {f(dz['cross_corr_raw'])}, entering {f(dz['cross_corr_entering'])}.", "",
          "| span | rows | months | years | first dose month | last dose month |", "|---|---:|---:|---:|---|---|"]  # fmt: skip
    for k, s in dz["spans"].items():
        L.append(
            f"| {k} | {s['rows']} | {s['months']} | {s['years']:.1f} | {s['first']} | {s['last']} |"
        )
    L += ["", "## Dose-only power at the pooled IR (power in %)", "",
          f"z = {pc.Z:.3f}. Guard power = share of draws with t >= max(z, the design's simulated null critical value). "
          "Y = plant scaled so mean t / sqrt(years) equals the pooled IR; S = plant scaled so the implied portfolio's "
          "direct Sharpe equals it. 2,000 draws per IR.", "",
          "| span | cell | years | legs | null draws | null crit | size at z | Y 0.15 | S 0.15 | Y 0.30 | S 0.30 | lower at 0.30 | at z only, max 0.30 | per-leg plant Y / S at 0.30 |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    for r in pw:
        rw = r["rows"]
        lo = min(rw["Y0.3"]["power_guard"], rw["S0.3"]["power_guard"])
        hi_z = max(rw["Y0.3"]["power_z"], rw["S0.3"]["power_z"])
        L.append(f"| {r['span']} | {r['cell']} | {r['years']:.1f} | {r['legs']} | {r['null_draws']} | {f(r['null_crit'], 3)} | {100 * r['size_z']:.2f} | "
                 f"{100 * rw['Y0.15']['power_guard']:.1f} | {100 * rw['S0.15']['power_guard']:.1f} | {100 * rw['Y0.3']['power_guard']:.1f} | "
                 f"{100 * rw['S0.3']['power_guard']:.1f} | **{100 * lo:.1f}** | {100 * hi_z:.1f} | {f(rw['Y0.3']['plant_per_leg'], 3)} / {f(rw['S0.3']['plant_per_leg'], 3)} |")  # fmt: skip
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:
    cmd = argv[0] if argv else ""
    RESULTS.mkdir(exist_ok=True)
    if cmd == "dose":
        out = dose_step()
        DOSE_JSON.write_text(json.dumps(out, indent=1) + "\n")
        print(
            json.dumps(
                {k: out[k] for k in ("legs", "cross_corr_raw", "cross_corr_entering", "spans")},
                indent=1,
            )
        )
    elif cmd == "power":
        pw = power_step()
        POWER_JSON.write_text(json.dumps(pw, indent=1, default=float) + "\n")
    elif cmd == "report":
        REPORT.write_text(
            report_md(json.loads(DOSE_JSON.read_text()), json.loads(POWER_JSON.read_text()))
        )
        print(REPORT.read_text())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
