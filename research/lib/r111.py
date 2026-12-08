"""Lane r111-1, gate R111: the replication of W111 `news-uncertainty` outside the US (card
pushed before any number: research/cards/r111-1.md).

R111 (predicted b > 0): JKP country market excess return (USD, value-weighted, `mkt`) of month
m+2 (row m enters at the end of m+1, W111's timing) on D(i, m) = ln E_i(m) minus the mean of
ln E_i over m-60 .. m-1, E_i = the Baker-Bloom-Davis news-based EPU of country i (the
`All_Country_Data.xlsx` column, imputed months dropped); controls c12, c1, rv from the country's
own JKP monthly and daily series; country dummies; Driscoll-Kraay t by month, 2 lags. 19
countries outside the US; rows up to 2025-08.

Only cached files are read (`<cache>/r111-1/2026-12-08/All_Country_Data.xlsx`,
`snaps.DW3_JKP_PIN`, `snaps.DW3_EPU_PIN` for shown cell 7, `snaps.FRENCH_PIN` for the source
check); no network. Licensed inputs (JKP, CC BY-NC): statistics only, no rows printed.

    DRY=1 uv run python -I research/lib/r111.py   # coverage, dose stats, source check; no fit
    uv run python -I research/lib/r111.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from newsunc1 import end_gap, pos_rank, trailing_gap  # noqa: E402
from wide27 import mi, null_stats  # noqa: E402
from wide28 import Spec, build  # noqa: E402
from wide28 import fit as fit_one  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months (W111's)
N_SURR = 40
SEED = 7111
LAST_DOSE = mi(2025, 8)
ROWS = (mi(1985, 1), mi(2025, 8))
EPU_DIR = "r111-1/2026-12-08"
EPU_FILE = "All_Country_Data.xlsx"
# (file column, JKP location), the card's order (surrogate seed SEED + j)
COUNTRIES: tuple[tuple[str, str], ...] = (
    ("Australia", "aus"), ("Brazil", "bra"), ("Canada", "can"), ("Chile", "chl"),
    ("China", "chn"), ("France", "fra"), ("Germany", "deu"), ("Greece", "grc"),
    ("India", "ind"), ("Ireland", "irl"), ("Italy", "ita"), ("Japan", "jpn"),
    ("Korea", "kor"), ("Mexico", "mex"), ("Pakistan", "pak"), ("Russia", "rus"),
    ("Spain", "esp"), ("Singapore", "sgp"), ("UK", "gbr"),
)  # fmt: skip
DEVELOPED = ("aus", "can", "deu", "esp", "fra", "gbr", "irl", "ita", "jpn", "sgp")
EMERGING = ("bra", "chl", "chn", "grc", "ind", "kor", "mex", "pak", "rus")

Mon = dict[int, float]
Rows = dict[int, tuple[float, dict[str, float]]]
Panel = dict[str, Rows]
Doses = dict[str, Mon]

_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def m_label(m: int) -> str:
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


# --- inputs ---


def _col(ref: str) -> tuple[int, int]:
    g = re.match(r"([A-Z]+)(\d+)", ref)
    if g is None:
        raise ValueError(ref)
    c = 0
    for ch in g.group(1):
        c = c * 26 + ord(ch) - 64
    return int(g.group(2)), c


def parse_epu_sheet(
    sheet_xml: bytes, styles_xml: bytes, shared: Sequence[str] = ()
) -> dict[str, dict[int, tuple[float, bool]]]:
    """`Year, Month, <series>...` sheet -> {header: {month: (value, imputed)}}; imputed = the
    cell has a solid fill (the file marks imputed entries yellow). Note rows are skipped."""
    st = ET.fromstring(styles_xml)
    fills = []
    for f in st.iter(_NS + "fill"):
        pf = f.find(_NS + "patternFill")
        fills.append(pf is not None and pf.get("patternType") == "solid")
    xfs_el = st.find(_NS + "cellXfs")
    xfs = [int(x.get("fillId", "0")) for x in (xfs_el if xfs_el is not None else [])]
    grid: dict[tuple[int, int], tuple[object, bool]] = {}
    for c in ET.fromstring(sheet_xml).iter(_NS + "c"):
        r, k = _col(c.get("r") or "")
        v, t = c.find(_NS + "v"), c.get("t")
        val: object = None
        if t == "inlineStr":
            val = "".join(x.text or "" for x in c.iter(_NS + "t"))
        elif v is not None and v.text is not None:
            val = shared[int(v.text)] if t == "s" else (v.text if t == "str" else float(v.text))
        s = int(c.get("s", "0"))
        grid[(r, k)] = (val, fills[xfs[s]] if s < len(xfs) and xfs[s] < len(fills) else False)
    head = {k: str(v) for (r, k), (v, _) in grid.items() if r == 1 and v is not None}
    out: dict[str, dict[int, tuple[float, bool]]] = {h: {} for k, h in head.items() if k > 2}
    for r in sorted({r for r, _ in grid if r > 1}):
        y, mo = grid.get((r, 1), (None, False))[0], grid.get((r, 2), (None, False))[0]
        if not isinstance(y, float) or not isinstance(mo, float):
            continue
        for k, h in head.items():
            val, imp = grid.get((r, k), (None, False))
            if k > 2 and isinstance(val, float):
                out[h][mi(int(y), int(mo))] = (val, imp)
    return out


def read_epu(path: Path) -> dict[str, dict[int, tuple[float, bool]]]:  # pragma: no cover
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(_NS + "si"):
                shared.append("".join(t.text or "" for t in si.iter(_NS + "t")))
        return parse_epu_sheet(z.read("xl/worksheets/sheet1.xml"), z.read("xl/styles.xml"), shared)


def series(col: Mapping[int, tuple[float, bool]], imputed: bool, last: int = LAST_DOSE) -> Mon:
    """{month: value} up to `last`; imputed months kept only if `imputed`."""
    return {m: v for m, (v, imp) in col.items() if m <= last and (imputed or not imp)}


def parse_jkp(
    lines: Iterable[str], keep: Iterable[str]
) -> tuple[dict[str, Mon], dict[str, dict[int, list[float]]]]:
    """JKP `mkt` csv rows -> ({loc: {month: ret %}} if monthly, {loc: {month: [daily ret %]}} if
    daily), for the locations in `keep`."""
    want = set(keep)
    mon: dict[str, Mon] = {}
    day: dict[str, dict[int, list[float]]] = {}
    for row in csv.DictReader(lines):
        loc = row["location"]
        if loc not in want or not row["ret"]:
            continue
        d = row["date"]
        m = mi(int(d[:4]), int(d[5:7]))
        r = 100.0 * float(row["ret"])
        if row["freq"] == "monthly":
            mon.setdefault(loc, {})[m] = r
        else:
            day.setdefault(loc, {}).setdefault(m, []).append(r)
    return mon, day


# --- pooled fit ---


def pooled_fit(
    panel: Panel,
    doses: Mapping[str, Mapping[int, float]],
    ctrl: Sequence[str] = ("c12", "c1", "rv"),
    shift: int = 0,
    lags: int = 2,
    extra: Mapping[int, float] | None = None,
    keep: Mapping[str, Iterable[int]] | None = None,
) -> tuple[float, float, int]:
    """(b, Driscoll-Kraay t by month, n) of y(i, m) on D(i, m - shift), the controls, `extra`(m)
    if given, and country dummies. `keep` restricts each country's rows."""
    from gatepower import dk_fit

    locs = sorted(c for c in panel if c in doses)
    xs, ys, ps = [], [], []
    for j, c in enumerate(locs):
        d = doses[c]
        ok = set(keep[c]) if keep is not None and c in keep else None
        for m, (y, cv) in sorted(panel[c].items()):
            if ok is not None and m not in ok:
                continue
            dv = d.get(m - shift)
            if dv is None or math.isnan(dv):
                continue
            e: list[float] = []
            if extra is not None:
                ev = extra.get(m)
                if ev is None:
                    continue
                e = [ev]
            dummies = [0.0] * len(locs)
            dummies[j] = 1.0
            xs.append([dv, *[cv[k] for k in ctrl], *e, *dummies])
            ys.append(y)
            ps.append(m)
    if len(ys) < 10:
        return math.nan, math.nan, len(ys)
    b, t = dk_fit(np.array(xs), np.array(ys), np.array(ps), lags, 0)
    return b, t, len(ys)


def pooled_acf1(doses: Mapping[str, Mapping[int, float]]) -> float:
    """Lag-1 correlation over all consecutive within-country dose pairs."""
    a, b = [], []
    for d in doses.values():
        for m in sorted(d):
            if m - 1 in d:
                a.append(d[m])
                b.append(d[m - 1])
    return float(np.corrcoef(a, b)[0, 1])


def pooled_rho(doses: Mapping[str, Mapping[int, float]], panel: Panel, k: int) -> float:
    a = [
        (d[m], d[m - k])
        for c, d in doses.items()
        for m in panel.get(c, {})
        if m in d and m - k in d
    ]
    v = np.array(a)
    return float(np.corrcoef(v[:, 0], v[:, 1])[0, 1])


def zscore(d: Mapping[int, float]) -> Mon:
    v = np.array(list(d.values()))
    mu, sd = float(v.mean()), float(v.std(ddof=1))
    return {m: (x - mu) / sd for m, x in d.items()}


def surrogate_panels(doses: Doses, order: Sequence[str], fam_of: Mapping[str, str]) -> list[Doses]:
    """N_SURR panels; country j's dose replaced by its own surrogates (seed SEED + j)."""
    import gatenull2

    per = {
        c: gatenull2.surrogate_doses(doses[c], fam_of[c], N_SURR, SEED + j)
        for j, c in enumerate(order)
        if c in doses
    }
    return [{c: s[i] for c, s in per.items()} for i in range(N_SURR)]


def common_rows(panel: Panel, doses: Doses) -> dict[str, list[int]]:
    return {
        c: [m for m in panel[c] if m in doses[c] and all(m - k in doses[c] for k in SHIFTS)]
        for c in panel
        if c in doses
    }


def verdict(b: float, t: float, r_shift: int, r_surr: int, gating: bool) -> bool:
    return b > 0 and t >= 2 and r_shift <= 2 and (not gating or r_surr <= 2)


def fmt(r: tuple[float, float, int]) -> str:
    return f"b {r[0]:+.4f}, t {r[1]:+.2f}, n {r[2]}"


# --- run ---


def main() -> None:  # pragma: no cover - needs the cache
    from datawide2 import read_xlsx_rows
    from newsunc1 import parse_monthly
    from snaps import DW3_EPU_PIN, DW3_JKP_PIN, FRENCH_PIN
    from wide27 import parse_factors

    from grimstrade.cache import cache_root

    root = cache_root()
    epu = read_epu(root / EPU_DIR / EPU_FILE)
    locs = [loc for _, loc in COUNTRIES]
    jkp = root / DW3_JKP_PIN

    def jkp_read(name: str) -> tuple[dict[str, Mon], dict[str, dict[int, list[float]]]]:
        with zipfile.ZipFile(jkp / name) as z, z.open(z.namelist()[0]) as f:
            return parse_jkp(io.TextIOWrapper(f, encoding="utf-8"), [*locs, "usa"])

    mon, _ = jkp_read("all_countries_mkt_monthly_vw_cap.zip")
    _, day = jkp_read("all_countries_mkt_daily_vw_cap.zip")
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip") as z:
        ff = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))

    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
    panel: Panel = {c: build(mon[c], day[c], spec) for c in locs}
    doses: Doses = {loc: trailing_gap(series(epu[col], False)) for col, loc in COUNTRIES}
    doses_imp: Doses = {loc: trailing_gap(series(epu[col], True)) for col, loc in COUNTRIES}
    gate_rows = {c: [m for m in panel[c] if m in doses[c]] for c in locs}
    fam_of = {c: "iaaft" if end_gap(doses[c]) > 1 else "phase" for c in locs}
    oth_of = {c: "phase" if f == "iaaft" else "iaaft" for c, f in fam_of.items()}
    acf = pooled_acf1(doses)
    gating = acf >= 0.8

    # source check: JKP usa mkt against French Mkt-RF
    us = mon["usa"]
    cm = [m for m in range(mi(1986, 1), LAST_DOSE + 1) if m in us and m in ff]
    a, f = np.array([us[m] for m in cm]), np.array([ff[m] for m in cm])
    head = [
        f"source check, JKP `usa` `mkt` (x 100) against French Mkt-RF, {m_label(cm[0])} .. "
        f"{m_label(cm[-1])}: {len(cm)} months, corr {np.corrcoef(a, f)[0, 1]:.4f}, mean "
        f"difference {float((a - f).mean()):+.3f} % a month, SD of difference "
        f"{float((a - f).std(ddof=1)):.3f}",
    ]
    n_all = 0
    for col, c in COUNTRIES:
        gr = gate_rows[c]
        n_all += len(gr)
        d = doses[c]
        dv = np.array([d[m] for m in sorted(d)])
        head.append(
            f"{col} ({c}): dose {m_label(min(d))} .. {m_label(max(d))} ({len(d)} months), SD "
            f"{dv.std(ddof=1):.3f}, acf1 {pooled_acf1({c: d}):.3f}, end gap {end_gap(d):.2f} "
            f"({fam_of[c]}); gate rows {len(gr)}"
            + (f" ({m_label(gr[0])} .. {m_label(gr[-1])})" if gr else "")
        )
    allr = [(c, m) for c in locs for m in gate_rows[c]]
    dd = np.array([doses[c][m] for c, m in allr])
    cc = {
        k: float(np.corrcoef(dd, [panel[c][m][1][k] for c, m in allr])[0, 1]) for k in ("c12", "rv")
    }
    months = sorted({m for _, m in allr})
    head += [
        f"gate rows {n_all} country-months over {len(months)} months ({m_label(months[0])} .. "
        f"{m_label(months[-1])}); pooled dose SD on gate rows {dd.std(ddof=1):.3f}",
        f"pooled lag-1 acf {acf:.3f}; surrogates {'gating' if gating else 'shown (acf1 < 0.8)'}",
        f"corr(dose, c12) {cc['c12']:+.3f}, corr(dose, rv) {cc['rv']:+.3f} on gate rows",
        "pooled rho_k: " + ", ".join(f"{k}: {pooled_rho(doses, panel, k):+.2f}" for k in SHIFTS),
    ]
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = ["# r111-1 dry run (coverage, doses, source check; no dose-outcome fit)", "",
               *[f"- {x}" for x in head], ""]  # fmt: skip
        (RESULTS / "r111-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    b, t, n = pooled_fit(panel, doses)
    ts_shift = [pooled_fit(panel, doses, shift=k)[1] for k in SHIFTS]
    ts_surr = [pooled_fit(panel, s)[1] for s in surrogate_panels(doses, locs, fam_of)]
    ts_oth = [pooled_fit(panel, s)[1] for s in surrogate_panels(doses, locs, oth_of)]
    r_shift, r_surr, r_oth = pos_rank(t, ts_shift), pos_rank(t, ts_surr), pos_rank(t, ts_oth)
    ok = verdict(b, t, r_shift, r_surr, gating)
    sh, su, ot = null_stats(ts_shift), null_stats(ts_surr), null_stats(ts_oth)
    sd = float(dd.std(ddof=1))
    gate = [
        f"b {b:+.4f} % a month per log point ({b * sd:+.4f} per pooled SD {sd:.3f}), DK t "
        f"{t:+.2f} (2 lags, by month), n {n}",
        f"rank of t among 41 earlier-dose calendars (most positive = 1): {r_shift} (median "
        f"{sh['q50']:+.2f}, SD {sh['sd']:.2f}, 5-95% {sh['q05']:+.2f} .. {sh['q95']:+.2f})",
        f"rank among 41 surrogate panels, per-country end-gap family "
        f"({'gating' if gating else 'shown'}): {r_surr} (median {su['q50']:+.2f}, SD "
        f"{su['sd']:.2f})",
        f"rank among 41 surrogate panels, the other family (shown): {r_oth} (median "
        f"{ot['q50']:+.2f}, SD {ot['sd']:.2f})",
        f"**{'PASS (kill-only)' if ok else 'FAIL'}**",
    ]

    cells: list[str] = []
    s12 = replace(spec, h=12, lags=12)
    p12 = {c: build(mon[c], day[c], s12) for c in locs}
    cells.append(f"1. horizon 12 months, DK 12: {fmt(pooled_fit(p12, doses, lags=12))}")
    cells.append(f"2. no controls (dummies kept): {fmt(pooled_fit(panel, doses, ctrl=()))}")
    per = {c: fit_one(panel[c], doses[c], spec) for c in locs}
    npos = sum(1 for r in per.values() if r[0] > 0)
    cells.append(
        f"3. each country alone (NW 2): {npos} of {len(locs)} with b > 0; "
        + ", ".join(f"{c} {r[1]:+.2f} ({r[2]})" for c, r in per.items())
    )
    cells.append(f"4. imputed months kept: {fmt(pooled_fit(panel, doses_imp))}")
    zs = {c: zscore(d) for c, d in doses.items()}
    rz = pooled_fit(panel, zs)
    cells.append(f"5. dose z-scored per country: {fmt(rz)} (b per SD)")
    drops = ((mi(2020, 3), mi(2021, 12)), (mi(2008, 9), mi(2009, 6)))
    cells.append(
        "6. "
        + "; ".join(
            f"without {m_label(lo)} .. {m_label(hi)}: "
            + fmt(
                pooled_fit(
                    panel,
                    doses,
                    keep={c: [m for m in panel[c] if not lo <= m <= hi] for c in locs},
                )
            )
            for lo, hi in drops
        )
    )
    us_rows = [r for r in read_xlsx_rows(root / DW3_EPU_PIN / "US_Policy_Uncertainty_Data.xlsx",
                                         "Main News Index") if r]  # fmt: skip
    d_us = trailing_gap(parse_monthly(us_rows, "News_Based_Policy_Uncert_Index"))
    cells.append(f"7. W111's US dose D_US(m) as an extra control: "
                 f"{fmt(pooled_fit(panel, doses, extra=d_us))}")  # fmt: skip
    cells.append(
        "8. developed: "
        + fmt(pooled_fit({c: panel[c] for c in DEVELOPED}, doses))
        + "; emerging: "
        + fmt(pooled_fit({c: panel[c] for c in EMERGING}, doses))
    )
    cr = common_rows(panel, doses)
    tc = pooled_fit(panel, doses, keep=cr)
    tcs = [pooled_fit(panel, doses, shift=k, keep=cr)[1] for k in SHIFTS]
    cells.append(f"9. common rows (all 41 doses defined): {fmt(tc)}; rank {pos_rank(tc[1], tcs)} "
                 f"of 41 calendars on those rows")  # fmt: skip
    k13 = {c: [m for m in panel[c] if m >= mi(2013, 1)] for c in locs}
    cells.append(f"10. rows from 2013-01: {fmt(pooled_fit(panel, doses, keep=k13))}")

    out = [
        "# R111 `news-uncertainty` outside the US (r111-1; card research/cards/r111-1.md)",
        "",
        "Code `research/lib/r111.py`, one real run. Inputs: Baker-Bloom-Davis country news-based "
        "EPU indices (`All_Country_Data.xlsx`, CC BY 4.0; cite Baker, Bloom and Davis 2016, the "
        "per-country authors listed in the file, and www.PolicyUncertainty.com); Jensen, Kelly "
        "and Pedersen (JF 2023) country market returns (CC BY-NC 4.0; statistics only); French "
        "factors (source check). No Yahoo file, no FRED / ALFRED file, no network.",
        "",
        "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
        "## Gate", "", *[f"- {x}" for x in gate], "",
        "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
        "Earlier-dose t's: " + ", ".join(
            f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, ts_shift, strict=True)),
        "",
    ]  # fmt: skip
    (RESULTS / "r111-news-uncertainty-intl.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
