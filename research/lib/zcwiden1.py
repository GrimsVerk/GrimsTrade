"""Lane zc-widen-1: more keyless zero curves for the curve panels (data only, no gate).

Added here:

- JP zero curve bootstrapped from the Ministry of Finance's constant-maturity JGB yields
  (`jgbcme_all.csv`, zc-curve-1's cache; no new download). MoF describes the series as
  "the semiannual compound interest rate on a constant maturity basis", read off a yield curve
  of selected JGBs' yields to maturity (MoF Q&A page). The bootstrap treats it as a par curve
  with semiannual coupons and semiannual compounding (the approximation zc-curve-1 already made
  when it priced JP as par bonds): par yields linearly interpolated at every half year, discount
  factors stripped one half year at a time, zero yields reported continuously compounded (the
  convention of `zccurve1.zero_return`). Maturities 1-9 years from 1974-09, 10 years from 1986-07.
- US Treasury TNC (Treasury Nominal Coupon-Issue) yield curve, end-of-month spot rates
  0.5-100 years by 0.5, 1976-01 on (U.S. Treasury, Office of Economic Policy; eleven files
  `tnceom_<yy>_<yy>.xls[x]` from home.treasury.gov `/system/files/226/`). Spot rates are on a
  bond-equivalent (semiannual) basis; the loader converts them to continuous compounding. A
  second US zero curve next to the Fed's GSW curve (different fit: Treasury's HQM-style spline),
  fitted at month ends, from 1976.
- US McCulloch, J. H. and H.-C. Kwon (1993), "U.S. Term Structure Data, 1947-1991", Ohio State
  University Working Paper 93-6; data https://www.asc.ohio-state.edu/mcculloch.2/ts/mcckwon/
  (1946-12 .. 1991-02; `zeroyld1` to 1985-08 with callable bonds, `zeroyld2` 1985-08 on without):
  month-end zero yields, continuously compounded, 0-40 years (tax-adjusted cubic spline).
  Academic, not official; free to reproduce with citation of the working paper. The loader
  splices at 1985-08 (file 2 from there). Extends the US zero curve back before GSW (1961).
- IL Bank of Israel nominal zero-coupon government curve, 1-15 years, 2008-01 on (SDMX API
  `edge.boi.gov.il`, dataflow ZCM, series `ZC_TSB_ZND_<nn>Y_MA`): **monthly averages**, not
  month-ends (unfit for monthly returns; fine for levels and slopes), compounding as published
  (not confirmed). A new country; no other IL curve is cached to check it against.

Not added (record `research/zc-widen-1.md`): ECB euro-area AAA curve and Norges Bank's full
zero-coupon set (both hosts' robots.txt disallow Anthropic's agent tokens; files deleted unused),
Danmarks Nationalbank (par benchmark yields only, no zero curve).

The cache root comes from `local.toml` `[cache] root` (default `~/data/grimstrade`); the MoF file
is read from the latest dated zc-curve-1 snapshot that holds it. Parsers and the bootstrap are
pure functions, tested offline (`tests/test_zcwiden1.py`).

    uv run python -I research/lib/zcwiden1.py   # coverage and sanity tables from the cache
"""

from __future__ import annotations

import csv
import io
import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import long_x as lx  # noqa: E402
import zccurve1 as zc  # noqa: E402
from wide27 import mi, ym  # noqa: E402

HALF = 0.5
Curve = zc.Curve


# ------------------------------------------------------------------ pure helpers


def par_at_halves(par: Mapping[float, float]) -> dict[float, float]:
    """Par yields (%) at 0.5, 1.0, ..., max tenor: linear between the quoted tenors, flat at the
    shortest quoted yield below it (MoF quotes nothing under 1 year; in months lacking MoF's 1y
    quote everything below the shortest quoted tenor is held flat at it). Tenors above the first
    gap in the quotes are kept (the interpolation bridges e.g. 10y-15y)."""
    ks = sorted(par)
    if not ks:
        return {}
    out: dict[float, float] = {}
    k = 1
    while k * HALF <= ks[-1] + 1e-9:
        t = k * HALF
        v = par[ks[0]] if t <= ks[0] else zc.interp(par, t)
        if v is not None:
            out[t] = v
        k += 1
    return out


def bootstrap_par(par: Mapping[float, float]) -> dict[float, float]:
    """Zero yields (%, continuously compounded) at every half year from a par curve with
    semiannual coupons: 1 = c/2 * sum_{j<=k} D_j + D_k, solved for D_k one step at a time.
    Stops at the first non-positive discount factor (does not happen on real curves)."""
    halves = par_at_halves(par)
    zeros: dict[float, float] = {}
    acc = 0.0  # sum of discount factors so far
    for t in sorted(halves):
        c = halves[t] / 100.0 / 2.0
        d = (1.0 - c * acc) / (1.0 + c)
        if d <= 0.0:
            break
        zeros[t] = -100.0 * math.log(d) / t
        acc += d
    return zeros


def par_from_zeros(zeros: Mapping[float, float], n: float) -> float:
    """Par yield (%, semiannual) at maturity n (a multiple of 0.5) implied by zero yields
    (%, continuous) at every half year up to n; the inverse of `bootstrap_par`."""
    ds = [math.exp(-zeros[k * HALF] / 100.0 * k * HALF) for k in range(1, round(n / HALF) + 1)]
    return 200.0 * (1.0 - ds[-1]) / sum(ds)


def semi_to_cont(y: float) -> float:
    """Semiannually compounded yield (%) to continuously compounded (%)."""
    return 200.0 * math.log1p(y / 200.0)


MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def parse_tnc_rows(rows: Sequence[Sequence[object]]) -> Curve:
    """Treasury TNC end-of-month sheet: a row of years (each over its January column), a
    'Maturity' row of month names, then one row per maturity (years in column 0, a blank column,
    one column per month). Returns {month index: {maturity: yield %}} exactly as printed
    (bond-equivalent); blank cells (months not yet published) are skipped."""
    years: list[int | None] = []
    cols: dict[int, int] = {}  # column -> month index
    out: Curve = {}
    for r in rows:
        cells = [str(c).strip() for c in r]
        if not cells:
            continue
        if not cols and any(len(c) in (4, 6) and c[:4].isdigit() and c[:2] in ("19", "20")
                            for c in cells[1:]):  # fmt: skip
            cur: int | None = None
            years = []
            for c in cells:
                if c[:4].isdigit() and len(c) in (4, 6):
                    cur = int(c[:4])
                years.append(cur)
            continue
        if cells[0].lower().startswith("maturity"):
            for j, c in enumerate(cells):
                if c[:3] in MONTHS and j < len(years) and years[j] is not None:
                    cols[j] = mi(int(years[j] or 0), MONTHS.index(c[:3]) + 1)
            continue
        if not cols:
            continue
        n = zc._float(cells[0])
        if n is None or n <= 0:
            continue
        for j, m in cols.items():
            v = zc._float(cells[j]) if j < len(cells) else None
            if v is not None:
                out.setdefault(m, {})[n] = v
    return dict(sorted(out.items()))


MK_MISSING = -88.0
MK_SPLICE = mi(1985, 8)


def parse_mk(text: str) -> Curve:
    """McCulloch-Kwon zero-yield file: a header of six labels and the maturity list, then per
    month six numbers (YEAR MONTH NMATS NOBS SE TAX) and one yield per maturity; -88.888 marks
    maturities beyond the month's longest bond."""
    tok = text.split()
    i = tok.index("TAX") + 1
    mats: list[float] = []
    while "." in tok[i] and float(tok[i]) < 1000:
        mats.append(float(tok[i]))
        i += 1
    out: Curve = {}
    step = 6 + len(mats)
    while i + step <= len(tok):
        rec = [float(x) for x in tok[i : i + step]]
        m = mi(int(rec[0]), int(rec[1]))
        out[m] = {n: v for n, v in zip(mats, rec[6:], strict=True) if v > MK_MISSING}
        i += step
    return out


def parse_boi_csv(text: str, prefix: str = "ZC_TSB_ZND_") -> Curve:
    """Bank of Israel SDMX csv: {month: {maturity: yield %}} for series `<prefix><nn>Y_MA`."""
    rd = csv.reader(io.StringIO(text.lstrip("\ufeff")))
    hdr = next(rd)
    ic, ip, iv = hdr.index("SERIES_CODE"), hdr.index("TIME_PERIOD"), hdr.index("OBS_VALUE")
    out: Curve = {}
    for r in rd:
        if len(r) <= max(ic, ip, iv) or not r[ic].startswith(prefix):
            continue
        rest = r[ic][len(prefix) :]
        if not (rest.endswith("Y_MA") and rest[:-4].isdigit()) or len(r[ip]) != 7:
            continue
        v = zc._float(r[iv])
        if v is not None:
            m = mi(int(r[ip][:4]), int(r[ip][5:7]))
            out.setdefault(m, {})[float(int(rest[:-4]))] = v
    return dict(sorted(out.items()))


def corr(a: Sequence[float], b: Sequence[float]) -> float:
    return statistics.correlation(a, b) if len(a) > 2 else float("nan")


def overlap(x: Mapping[int, float], y: Mapping[int, float]) -> tuple[int, float, float, float]:
    """(months, level corr, monthly-change corr, mean x - y in pp) on the months both hold."""
    ms = sorted(set(x) & set(y))
    if len(ms) < 3:
        return len(ms), float("nan"), float("nan"), float("nan")
    lv = corr([x[m] for m in ms], [y[m] for m in ms])
    ch = [m for m in ms if m - 1 in x and m - 1 in y]
    dc = corr([x[m] - x[m - 1] for m in ch], [y[m] - y[m - 1] for m in ch])
    return len(ms), lv, dc, statistics.fmean(x[m] - y[m] for m in ms)


# ------------------------------------------------------------------ cache (needs the files)


def mof_file() -> Path:  # pragma: no cover - needs the cache
    """`jgbcme_all.csv` in the latest dated zc-curve-1 snapshot that holds it."""
    from snaps import latest_dated

    return latest_dated(zc.root().parent, need="jp/jgbcme_all.csv") / "jp" / "jgbcme_all.csv"


def jp_par() -> Curve:  # pragma: no cover - needs the cache
    """Month-end MoF JGB yields, all quoted tenors."""
    text = mof_file().read_text(encoding="utf-8-sig", errors="replace")
    return zc.month_end(zc.parse_mof(text))


def jp_zero(par: Curve | None = None) -> Curve:  # pragma: no cover - needs the cache
    """Month-end JP zero curve on `zccurve1.ZERO_GRID` (2y, 5y, 10y and each minus one month,
    where the bootstrap reaches) plus the 1-year point, continuously compounded."""
    par = jp_par() if par is None else par
    out: Curve = {}
    for m, c in par.items():
        z = bootstrap_par(c)
        g = zc.on_grid(z)
        if 1.0 in z:
            g[1.0] = z[1.0]
        if g:
            out[m] = g
    return out


def us_tnc_raw() -> Curve:  # pragma: no cover - needs the cache
    """All TNC end-of-month spot curves (bond-equivalent, as printed), latest dated snapshot."""
    import xlrd
    from snaps import latest_dated

    d = latest_dated(zc.root().parents[1] / "zc-widen-1", need="us") / "us"
    out: Curve = {}
    for p in sorted(d.glob("tnceom_*")):
        if p.suffix == ".xlsx":
            rows: list[list[object]] = [list(r) for r in lx.xlsx_rows(p, "Sheet1")]
        else:
            sh = xlrd.open_workbook(str(p)).sheet_by_index(0)
            rows = [sh.row_values(i) for i in range(sh.nrows)]
        out.update(parse_tnc_rows(rows))
    return dict(sorted(out.items()))


def us_tnc(raw: Curve | None = None) -> Curve:  # pragma: no cover - needs the cache
    """TNC month-end zero curve on `zccurve1.ZERO_GRID` plus 0.5y, continuously compounded."""
    raw = us_tnc_raw() if raw is None else raw
    out: Curve = {}
    for m, c in raw.items():
        cc = {n: semi_to_cont(v) for n, v in c.items()}
        g = zc.on_grid(cc)
        if 0.5 in cc:
            g[0.5] = cc[0.5]
        out[m] = g
    return out


def us_mk_raw() -> tuple[Curve, Curve]:  # pragma: no cover - needs the cache
    """McCulloch-Kwon files 1 and 2 as printed (continuous, all maturities)."""
    from snaps import latest_dated

    d = latest_dated(zc.root().parents[1] / "zc-widen-1", need="us_mk") / "us_mk"
    return tuple(  # type: ignore[return-value]
        parse_mk((d / f"zeroyld{k}.txt").read_text(encoding="ascii")) for k in (1, 2)
    )


def us_mk(raw: tuple[Curve, Curve] | None = None) -> Curve:  # pragma: no cover - needs the cache
    """McCulloch-Kwon month-end zero curve on `zccurve1.ZERO_GRID` plus 1/12 and 0.25 years,
    file 1 before 1985-08, file 2 from 1985-08."""
    one, two = us_mk_raw() if raw is None else raw
    spliced = {**{m: c for m, c in one.items() if m < MK_SPLICE}, **two}
    out: Curve = {}
    for m, c in sorted(spliced.items()):
        g = zc.on_grid(c)
        for n in (0.083, 0.25):
            if n in c:
                g[zc.ONE if n == 0.083 else n] = c[n]
        out[m] = g
    return out


def il_zero() -> Curve:  # pragma: no cover - needs the cache
    """Bank of Israel nominal zero curve, monthly averages, latest dated snapshot."""
    from snaps import latest_dated

    d = latest_dated(zc.root().parents[1] / "zc-widen-1", need="il") / "il"
    return parse_boi_csv((d / "zcm.csv").read_text(encoding="utf-8-sig"))


def _riksbank_jp5() -> dict[int, float]:  # pragma: no cover - needs the cache
    """Riksbank SWEA JP 5-year benchmark (zc-curve-1's cache, third-party source)."""
    p = zc.root() / "se" / "JPGVB5Y.json"
    return zc.month_end(zc.parse_swea(p.read_text(encoding="utf-8")))


def main() -> None:  # pragma: no cover - needs the cache
    par = jp_par()
    zero = jp_zero(par)
    print(f"MoF file: {mof_file()}")
    print("\n| JP bootstrapped zero | span (month-end, from 1974) |\n|---|---|")
    for n in (1.0, 2.0, 5.0, 10.0):
        print(f"| {n:g}y | {zc.span(zero, n, first=mi(1974, 1))} |")

    # round trip: par rebuilt from the zeros at the quoted tenors
    worst = 0.0
    for c in par.values():
        z = bootstrap_par(c)
        for n in c:
            if n in z and n == round(n / HALF) * HALF:
                worst = max(worst, abs(par_from_zeros(z, n) - par_at_halves(c)[n]))
    print(f"\nround trip max |par rebuilt - par| at quoted tenors: {worst:.2e} pp")

    print(
        "\n| decade | zero - par 2y (both continuous) | 5y | 10y | months |"
        "\n|---|---:|---:|---:|---:|"
    )
    for d0 in (1970, 1980, 1990, 2000, 2010, 2020):
        ms = [m for m in zero if d0 <= int(ym(m)[:4]) < d0 + 10]
        row = []
        for n in (2.0, 5.0, 10.0):
            v = [zero[m][n] - semi_to_cont(par[m][n]) for m in ms if n in zero[m] and n in par[m]]
            row.append(f"{statistics.fmean(v):+.3f}" if v else "-")
        print(f"| {d0}s | {' | '.join(row)} | {len(ms)} |")

    print("\n| overlap (month-end) | months | level corr | change corr | mean diff pp |")
    print("|---|---:|---:|---:|---:|")
    z5 = {m: c[5.0] for m, c in zero.items() if 5.0 in c}
    p5 = {m: semi_to_cont(c[5.0]) for m, c in par.items() if 5.0 in c}
    rb = _riksbank_jp5()
    for lab, x, y in (
        ("JP zero 5y vs MoF par 5y (continuous)", z5, p5),
        ("JP zero 5y vs Riksbank JP 5y benchmark", z5, rb),
        ("MoF par 5y (continuous) vs Riksbank JP 5y benchmark", p5, rb),
    ):
        n, lv, dc, md = overlap(x, y)
        print(f"| {lab} | {n} | {lv:.4f} | {dc:.4f} | {md:+.3f} |")

    # pricing check: the duration-neutral 10y-5y trade priced on zeros vs on par bonds
    rf = {m: c[1.0] for m, c in zero.items() if 1.0 in c}  # 1y zero as cash, both legs alike
    tz = zc.trade(zero, "zero", 10.0, 5.0, rf)
    tp = zc.trade({m: {n: c[n] for n in (5.0, 10.0) if n in c} for m, c in par.items()}, "par",
                  10.0, 5.0, rf)  # fmt: skip
    ms = sorted(set(tz) & set(tp))
    ms = [m for m in ms if m <= mi(2025, 9)]
    print(
        f"\n10y-5y trade (1y zero as cash), {ym(ms[0])} .. {ym(ms[-1])}, {len(ms)} months: "
        f"corr zero vs par {corr([tz[m] for m in ms], [tp[m] for m in ms]):.3f}; "
        f"mean zero {12 * statistics.fmean(tz[m] for m in ms):+.2f}%/yr, "
        f"par {12 * statistics.fmean(tp[m] for m in ms):+.2f}%/yr"
    )

    # US: Treasury TNC vs the Fed's GSW curve (both month-end zero curves)
    raw = us_tnc_raw()
    tnc = us_tnc(raw)
    gsw = zc.curve("US")[1]
    print("\n| US TNC zero | span |\n|---|---|")
    for n in (0.5, 2.0, 5.0, 10.0):
        print(f"| {n:g}y | {zc.span(tnc, n, first=mi(1970, 1))} |")
    print("\n| overlap with GSW (month-end, to 2025-09) | months | level corr | change corr | "
          "mean TNC - GSW pp | same, TNC as printed (semiannual) |")  # fmt: skip
    print("|---|---:|---:|---:|---:|---:|")
    for n in (2.0, 5.0, 10.0):
        x = {m: c[n] for m, c in tnc.items() if n in c and m <= mi(2025, 9)}
        xr = {m: c[n] for m, c in raw.items() if n in c and m <= mi(2025, 9)}
        y = {m: c[n] for m, c in gsw.items() if n in c}
        k, lv, dc, md = overlap(x, y)
        md_raw = overlap(xr, y)[3]
        print(f"| {n:g}y | {k} | {lv:.4f} | {dc:.4f} | {md:+.3f} | {md_raw:+.3f} |")
    rf_us = {m: c[0.5] for m, c in tnc.items() if 0.5 in c}
    a, b = zc.trade(tnc, "zero", 10.0, 5.0, rf_us), zc.trade(gsw, "zero", 10.0, 5.0, rf_us)
    ms = [m for m in sorted(set(a) & set(b)) if m <= mi(2025, 9)]
    print(
        f"\n10y-5y zero trade (TNC 0.5y as cash), {ym(ms[0])} .. {ym(ms[-1])}, {len(ms)} months: "
        f"corr TNC vs GSW {corr([a[m] for m in ms], [b[m] for m in ms]):.3f}; "
        f"mean TNC {12 * statistics.fmean(a[m] for m in ms):+.2f}%/yr, "
        f"GSW {12 * statistics.fmean(b[m] for m in ms):+.2f}%/yr"
    )

    # US: McCulloch-Kwon vs GSW and TNC
    one, two = us_mk_raw()
    mk = us_mk((one, two))
    print("\n| US McCulloch-Kwon zero | span |\n|---|---|")
    for n in (zc.ONE, 2.0, 5.0, 10.0):
        print(f"| {12 * n:.0f}m | {zc.span(mk, n, first=mi(1940, 1))} |")
    a85, b85 = one.get(MK_SPLICE, {}), two.get(MK_SPLICE, {})
    print(
        "1985-08 file 1 - file 2 (pp): "
        + ", ".join(
            f"{n:g}y {a85[n] - b85[n]:+.3f}" for n in (2.0, 5.0, 10.0) if n in a85 and n in b85
        )
    )
    print("\n| McCulloch-Kwon overlap | months | level corr | change corr | mean MK - other pp |")
    print("|---|---:|---:|---:|---:|")
    for lab, other in (("GSW", gsw), ("TNC", tnc)):
        for n in (2.0, 5.0, 10.0):
            x = {m: c[n] for m, c in mk.items() if n in c}
            y = {m: c[n] for m, c in other.items() if n in c}
            k, lv, dc, md = overlap(x, y)
            print(f"| vs {lab} {n:g}y | {k} | {lv:.4f} | {dc:.4f} | {md:+.3f} |")

    il = il_zero()
    print("\n| IL zero (monthly average) | span | mean % to 2025-09 |\n|---|---|---:|")
    for n in (1.0, 2.0, 5.0, 10.0, 15.0):
        v = [c[n] for m, c in il.items() if n in c and m <= mi(2025, 9)]
        print(f"| {n:g}y | {zc.span(il, n, first=mi(2000, 1))} | {statistics.fmean(v):.2f} |")


if __name__ == "__main__":  # pragma: no cover
    main()
