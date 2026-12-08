"""Lane wide-33, card A: gate W57 `deficit-premium` (research/cards/wide-33.md; rule pushed
before this script's first run).

Descriptive only: no strategy, no backtest. Nothing after 2025-10 is used. The cached files
(World Bank API JSON per market, publisher B's outlook database April 2005 `.xls`, Ken French
international country returns) are untrusted downloads: run with `python -I`.

Gate W57:  `uv run python -I research/lib/wide33.py`   (DRY=1: counts and revision check only)
Output:    research/results/deficit-premium.md

Design, rows, statistic and surrogates are patent-gate-1's (`patentgate1.py`) with the
current-account dose. Pure functions are tested offline in tests/test_wide33.py.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import patentgate1 as pg  # noqa: E402
from wide25 import excess, null_stats, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
WB_DIR = "wide-33/wb/2026-12-02"
WEO_2005 = "wide-33/weo/WEOApr2005all.xls"
MARKETS = pg.MARKETS
WEO_ISO3 = {
    "AU": "AUS", "AT": "AUT", "BE": "BEL", "CA": "CAN", "DK": "DNK", "FI": "FIN", "FR": "FRA",
    "DE": "DEU", "HK": "HKG", "IE": "IRL", "IT": "ITA", "JP": "JPN", "MY": "MYS", "NL": "NLD",
    "NZ": "NZL", "NO": "NOR", "SG": "SGP", "ES": "ESP", "SE": "SWE", "CH": "CHE", "GB": "GBR",
}  # fmt: skip

T0, T1 = 1977, 2023
WINDOW = 5
SHIFTS = tuple(range(2, 22))  # 20 earlier-dose calendars, k years
SEED = 5757

Panel = dict[str, dict[int, float]]


def parse_wb(text: str) -> dict[int, float]:
    """{year: value} from a World Bank API v2 JSON answer ([meta, [rows]]); null values skipped."""
    d = json.loads(text)
    if not isinstance(d, list) or len(d) < 2 or d[1] is None:
        return {}
    return {int(r["date"]): float(r["value"]) for r in d[1] if r.get("value") is not None}


def own_past_dev(ca: Panel, window: int = WINDOW) -> Panel:
    """x(i, t) = CA(i, t) - mean of CA(i, t - window) .. CA(i, t - 1); all window + 1 years
    present."""
    out: Panel = {}
    for i, s in ca.items():
        out[i] = {
            t: v - sum(s[t - k] for k in range(1, window + 1)) / window
            for t, v in s.items()
            if all(t - k in s for k in range(1, window + 1))
        }
    return out


def change(ca: Panel, lag: int) -> Panel:
    """CA(i, t) - CA(i, t - lag)."""
    return {i: {t: v - s[t - lag] for t, v in s.items() if t - lag in s} for i, s in ca.items()}


def rank_low(true: float, others: Sequence[float]) -> int:
    """1 + the number of others strictly below `true` (1 = the most negative)."""
    return 1 + sum(o < true for o in others if not math.isnan(o))


def passes(b: float, t: float, r_shift: int, r_surr: int) -> bool:
    """The card's gate: b < 0, t <= -2, -t rank 1 of 21 shifted, rank <= 2 of 41 surrogates."""
    return b < 0 and t <= -2 and r_shift == 1 and r_surr <= 2


def compare(a: Panel, b: Panel, last: int) -> tuple[int, float, float, float]:
    """(n, median |a - b|, max |a - b|, corr) over the common (i, t) with t <= last."""
    pairs = [(a[i][t], b[i][t]) for i in a if i in b for t in a[i] if t in b[i] and t <= last]
    if len(pairs) < 3:
        return len(pairs), math.nan, math.nan, math.nan
    x = np.array(pairs)
    d = np.abs(x[:, 0] - x[:, 1])
    return len(x), float(np.median(d)), float(d.max()), float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])


def parse_weo_rows(rows: Sequence[Sequence[object]], code: str = "BCA_NGDPD") -> Panel:
    """{ISO3: {year: value}} for one WEO subject code from the sheet's rows (header row first;
    columns 'ISO', 'WEO Subject Code' and four-digit years; 'n/a' or blanks are missing)."""
    head = [str(h).strip() for h in rows[0]]
    iso_c, sub_c = head.index("ISO"), head.index("WEO Subject Code")
    years = {j: int(float(h)) for j, h in enumerate(head) if h.replace(".0", "").isdigit()}
    out: Panel = {}
    for r in rows[1:]:
        if len(r) <= sub_c or str(r[sub_c]).strip() != code:
            continue
        s: dict[int, float] = {}
        for j, y in years.items():
            v = str(r[j]).strip().replace(",", "") if j < len(r) else ""
            try:
                s[y] = float(v)
            except ValueError:
                continue
        out[str(r[iso_c]).strip()] = s
    return out


# --- run ---


def load_ca() -> Panel:
    d = pg.cache() / WB_DIR
    return {c: parse_wb((d / f"ca_{c}.json").read_text()) for c in MARKETS}


def load_weo() -> Panel:  # pragma: no cover - needs the cache
    import xlrd  # type: ignore[import-untyped]

    book = xlrd.open_workbook(str(pg.cache() / WEO_2005))
    sh = book.sheet_by_index(0)
    rows = [sh.row_values(k) for k in range(sh.nrows)]
    weo = parse_weo_rows(rows)
    return {c: weo.get(iso, {}) for c, iso in WEO_ISO3.items()}


def fmt(v: float, d: int = 2) -> str:
    return pg.fmt(v, d)


def main() -> None:  # pragma: no cover - needs the cache
    ca = load_ca()
    x = own_past_dev(ca)
    dose = pg.demean(x)
    e = excess(pg.load_rets(0))
    spec = pg.Spec(t0=T0, t1=T1)
    rows = pg.base_rows(e, dose, spec)
    sd_d = float(np.std([dose[r[0]][r[1]] for r in rows], ddof=1))
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# W57 `deficit-premium` (wide-33, card A), run {now} UTC", ""]
    lines += ["## Counts (dry run)", ""]
    lines.append("| Market | CA years | dose years | rows | first-last row t |")
    lines.append("|---|---:|---:|---:|---|")
    for c in MARKETS:
        rr = [r[1] for r in rows if r[0] == c]
        span = f"{min(rr)}-{max(rr)}" if rr else "-"
        lines.append(f"| {c} | {len(ca[c])} | {len(dose[c])} | {len(rr)} | {span} |")
    lines.append("")
    t_lo, t_hi = min(r[1] for r in rows), max(r[1] for r in rows)
    lines.append(
        f"Rows {len(rows)} (signal years {t_lo} .. {t_hi}, outcomes "
        f"{ym(pg.entry(t_lo, spec))} .. {ym(pg.entry(t_hi, spec) + 11)}); SD of D over rows "
        f"{sd_d:.2f} pp; pooled acf of D lag 1 {pg.pooled_acf(dose, 1):+.3f}, lag 2 "
        f"{pg.pooled_acf(dose, 2):+.3f}."
    )
    lines.append("")
    lines.append(
        "Rows per earlier-dose shift k: "
        + ", ".join(f"k {k}: {sum(1 for r in rows if r[1] - k in dose[r[0]])}" for k in SHIFTS)
        + "."
    )
    lines.append("")
    lines += ["## Revision check (WEO April 2005 vintage against today's World Bank values)", ""]
    try:
        weo = load_weo()
        n1, med1, mx1, r1 = compare(ca, weo, 2004)
        n2, med2, mx2, r2 = compare(x, own_past_dev(weo), 2004)
        lines.append(
            f"CA (% of GDP), country-years <= 2004: n {n1}, median |diff| {med1:.2f} pp, largest "
            f"{mx1:.2f} pp, corr {r1:.3f}. Dose x before demeaning: n {n2}, median |diff| "
            f"{med2:.2f} pp, largest {mx2:.2f} pp, corr {r2:.3f}."
        )
    except Exception as exc:  # noqa: BLE001 - descriptive check only
        lines.append(f"Not done: the WEO file could not be read ({type(exc).__name__}: {exc}).")
    lines.append("")
    if DRY:
        print("\n".join(lines))
        return

    b, t, n = pg.fit(rows, dose, spec)
    pl = [pg.fit(rows, dose, spec, k) for k in SHIFTS]
    pt = [p[1] for p in pl]
    r_shift = rank_low(t, pt)
    st = [pg.fit(rows, s, spec)[1] for s in pg.surrogates(dose, seed=SEED)]
    r_surr = rank_low(t, st)
    ok = passes(b, t, r_shift, r_surr)
    lines += ["## Gate", ""]
    lines.append(
        f"**b {fmt(b, 3)}% over twelve months per pp of D ({fmt(b * sd_d, 3)}% per SD of D, "
        f"SD {sd_d:.2f} pp), DK t {fmt(t)}, rows {n}; -t rank {r_shift} of {1 + len(pt)} "
        f"earlier-dose calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates; gate "
        f"{'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(f"Earlier-dose null (k = 2..21 years): {pg.spread(null_stats(pt))}.")
    lines.append(f"IAAFT surrogate null (seed {SEED}): {pg.spread(null_stats(st))}.")
    lines += ["", "| k (years) | b | t | rows |", "|---:|---:|---:|---:|"]
    for k, p in zip(SHIFTS, pl, strict=True):
        lines.append(f"| {k} | {fmt(p[0], 3)} | {fmt(p[1])} | {p[2]} |")
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, n)]
    sp = pg.Spec(entry_month=1, entry_year=2, t0=T0, t1=T1 - 1)
    jan = pg.fit(pg.base_rows(e, dose, sp), dose, sp)
    cells.append(("Usable from 1 January t+2 (Jan-Dec t+2)", *jan))
    lev = pg.demean(ca)
    cells.append(("Level: CA demeaned by year", *pg.fit(pg.base_rows(e, lev, spec), lev, spec)))
    d3 = pg.demean(change(ca, 3))
    cells.append(("Three-year change, demeaned", *pg.fit(pg.base_rows(e, d3, spec), d3, spec)))
    cells.append(("No controls", *pg.fit(rows, dose, pg.Spec(t0=T0, t1=T1, controls=False))))
    cells.append(("No country dummies", *pg.fit(rows, dose, pg.Spec(t0=T0, t1=T1, dummies=False))))
    for a, z in ((T0, 1999), (2000, T1)):
        sp = pg.Spec(t0=a, t1=z)
        cells.append((f"Signal years {a}-{z}", *pg.fit(pg.base_rows(e, dose, sp), dose, sp)))
    el = excess(pg.load_rets(1))
    cells.append(("Local-currency returns", *pg.fit(pg.base_rows(el, dose, spec), dose, spec)))
    fb, ft, fy = pg.fama_macbeth(rows, dose)
    lines += ["## Shown cells (not gating)", ""]
    lines += ["| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {fmt(bb, 3)} | {fmt(tt)} | {nn} |")
    lines.append(f"| Fama-MacBeth (yearly slope; n = years) | {fmt(fb, 3)} | {fmt(ft)} | {fy} |")
    lines.append("")
    if ok:
        lines += ["## Drop one (pass only)", "", "| Dropped | b | t |", "|---|---:|---:|"]
        for c in MARKETS:
            bb, tt, _ = pg.fit([r for r in rows if r[0] != c], dose, spec)
            lines.append(f"| {c} | {fmt(bb, 3)} | {fmt(tt)} |")
        for yr in range(T0, T1 + 1):
            bb, tt, _ = pg.fit([r for r in rows if r[1] != yr], dose, spec)
            lines.append(f"| year {yr} | {fmt(bb, 3)} | {fmt(tt)} |")
        lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "deficit-premium.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
