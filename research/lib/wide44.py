"""Lane wide-44, gate W72 `storage-premium` (card pushed before any number:
research/cards/wide-44.md).

Theory of storage: when a storable commodity's stocks are high against their seasonal five-year
norm, its futures risk premium is low. Dose D(m) = ln S(m) - mean_j ln S(m - 12 j), j = 1..5,
with S(m) the EIA crude stocks ex SPR of the last week ending in month m. Outcome: WTI futures
excess return r(n) = ln F1(n) - ln F2(n-1) (EIA contract 1 / 2, month ends), months m+2..m+4;
entry at the end of m+1; controls c12, c1, rv of the future's own monthly returns; NW 3.
Predicted b < 0 (ranks on -t). R72 (natural gas, N5020US2 lagged one month) only if W72 passes.

    DRY=1 uv run python -I research/lib/wide44.py   # counts, acf, rho_k, screen, era lines
    uv run python -I research/lib/wide44.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from wide27 import mi, null_stats, rank_high, ym  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
EIA = "wide-44/eia/2026-12-03"
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 4472
ROWS = (mi(1996, 3), mi(2023, 11))
REP_ROWS = (mi(1994, 2), mi(2023, 11))
NORM_YEARS = 5
CUT2 = date(2014, 7, 1)
CTRL = ("c12", "c1", "rv")


@dataclass(frozen=True)
class Spec:
    h: int = 3
    lags: int = 3
    ctrl: tuple[str, ...] = CTRL
    first: int = ROWS[0]
    last: int = ROWS[1]
    drop: tuple[int, int] | None = None


def month_ends(daily: Sequence[tuple[date, float]]) -> dict[int, float]:
    """Month index -> the last quoted price of that month (non-positive prices give NaN)."""
    out: dict[int, float] = {}
    for d, v in sorted(daily):
        out[mi(d.year, d.month)] = v if v > 0 else math.nan
    return out


def month_ends_common(
    a: Sequence[tuple[date, float]], b: Sequence[tuple[date, float]]
) -> tuple[dict[int, float], dict[int, float]]:
    """Both series on the last day of each month on which both are quoted (the card's wording;
    post-review check, not the gate's code path)."""
    da, db = dict(a), dict(b)
    last: dict[int, date] = {}
    for d in sorted(set(da) & set(db)):
        last[mi(d.year, d.month)] = d
    fa = {m: da[d] if da[d] > 0 else math.nan for m, d in last.items()}
    fb = {m: db[d] if db[d] > 0 else math.nan for m, d in last.items()}
    return fa, fb


def month_end_days(daily: Sequence[tuple[date, float]]) -> dict[int, int]:
    """Month index -> day of month of the last quote (for the roll-identity dry-run check)."""
    out: dict[int, int] = {}
    for d, _ in sorted(daily):
        out[mi(d.year, d.month)] = d.day
    return out


def futures_returns(f1: Mapping[int, float], f2: Mapping[int, float]) -> dict[int, float]:
    """r(n) = ln F1(n) - ln F2(n-1) in %, where both month-end prices exist and are positive."""
    out: dict[int, float] = {}
    for n, a in f1.items():
        b = f2.get(n - 1)
        if b is None or math.isnan(a) or math.isnan(b) or a <= 0 or b <= 0:
            continue
        out[n] = 100.0 * (math.log(a) - math.log(b))
    return out


def basis(f1: Mapping[int, float], f2: Mapping[int, float]) -> dict[int, float]:
    """q(n) = ln F2(n) - ln F1(n) (contango > 0)."""
    out: dict[int, float] = {}
    for n, a in f1.items():
        b = f2.get(n)
        if b is None or math.isnan(a) or math.isnan(b) or a <= 0 or b <= 0:
            continue
        out[n] = math.log(b) - math.log(a)
    return out


def weekly_to_monthly(weekly: Sequence[tuple[date, float]]) -> dict[int, float]:
    """Month index -> the value of the last week ending in that month."""
    out: dict[int, float] = {}
    for d, v in sorted(weekly):
        out[mi(d.year, d.month)] = v
    return out


def norm_dose(s: Mapping[int, float], years: int = NORM_YEARS) -> dict[int, float]:
    """D(m) = ln S(m) - mean over j = 1..years of ln S(m - 12 j); all needed months present."""
    out: dict[int, float] = {}
    for m, v in s.items():
        past = [s.get(m - 12 * j) for j in range(1, years + 1)]
        if v <= 0 or any(p is None or p <= 0 for p in past):
            continue
        out[m] = math.log(v) - sum(math.log(p) for p in past if p is not None) / years
    return out


def lag(d: Mapping[int, float], k: int) -> dict[int, float]:
    """D'(m) = D(m - k)."""
    return {m + k: v for m, v in d.items()}


def build(
    r: Mapping[int, float],
    spec: Spec,
    extra: Mapping[str, Mapping[int, float]] | None = None,
) -> dict[int, tuple[float, dict[str, float]]]:
    """Row m -> (y, controls). Entry at the end of m+1; y = sum of r over m+2 .. m+1+h.
    c12 = sum r(m-10 .. m+1); c1 = r(m+1); rv = ln sum r^2 over m-10 .. m+1."""
    out: dict[int, tuple[float, dict[str, float]]] = {}
    for m in range(spec.first, spec.last + 1):
        if spec.drop and spec.drop[0] <= m <= spec.drop[1]:
            continue
        fut = [r.get(m + 1 + i) for i in range(1, spec.h + 1)]
        past = [r.get(u) for u in range(m - 10, m + 2)]
        if any(x is None for x in fut + past):
            continue
        pv = [x for x in past if x is not None]
        ss = sum(x * x for x in pv)
        c = {
            "c12": float(sum(pv)),
            "c1": float(r[m + 1]),
            "rv": math.log(ss) if ss > 0 else math.nan,
        }
        for key, series in (extra or {}).items():
            c[key] = series.get(m, math.nan)
        if any(math.isnan(c[k]) for k in spec.ctrl):
            continue
        out[m] = (float(sum(x for x in fut if x is not None)), c)
    return out


def fit(
    rows: Mapping[int, tuple[float, dict[str, float]]],
    dose: Mapping[int, float],
    spec: Spec,
    shift: int = 0,
) -> tuple[float, float, int]:
    """(b, NW t, n) of y on D(m - shift), the controls and a constant."""
    from gatepower import dk_fit

    xs, ys, ps = [], [], []
    for m, (y, c) in sorted(rows.items()):
        d = dose.get(m - shift)
        if d is None or math.isnan(d):
            continue
        xs.append([d, 1.0] + [c[k] for k in spec.ctrl])
        ys.append(y)
        ps.append(m)
    if len(ys) < 10:
        return math.nan, math.nan, len(ys)
    b, t = dk_fit(np.array(xs), np.array(ys), np.array(ps), spec.lags, 0)
    return float(b), float(t), len(ys)


def neg_rank(t: float, others: Sequence[float]) -> int:
    """Rank of t among others, 1 = most negative."""
    return rank_high(-t, [-x for x in others])


def passes_neg(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b < 0 and t <= -2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def acf1_of(d: Mapping[int, float]) -> float:
    ks = [k for k in sorted(d) if k - 1 in d]
    x = np.array([d[k] for k in ks])
    x0 = np.array([d[k - 1] for k in ks])
    return float(np.corrcoef(x, x0)[0, 1])


def rho_k(d: Mapping[int, float], rows: Sequence[int], k: int) -> float:
    pairs = [(d[m], d[m - k]) for m in rows if m in d and m - k in d]
    a = np.array(pairs)
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


def first_day(m: int) -> date:
    return date(m // 12, m % 12 + 1, 1)


# --- cache and run ---


def cache() -> Path:
    return Path(os.environ.get("GRIMSTRADE_CACHE", "~/data/grimstrade")).expanduser()


def read_xls(name: str) -> list[tuple[date, float]]:  # pragma: no cover - needs the cache
    import xlrd

    book = xlrd.open_workbook(str(cache() / EIA / name))
    sh = book.sheet_by_name("Data 1")
    out: list[tuple[date, float]] = []
    for r in range(3, sh.nrows):
        v = sh.cell_value(r, 1)
        if v == "":
            continue
        d = xlrd.xldate_as_datetime(sh.cell_value(r, 0), book.datemode).date()
        out.append((d, float(v)))
    return out


def load(
    kind: str,
) -> tuple[
    dict[int, float], dict[int, float], dict[int, float], dict[int, float], dict[int, int]
]:  # pragma: no cover  # noqa: E501
    """(returns %, basis, raw monthly stocks, dose, month-end days of F1)."""
    if kind == "crude":
        c1, c2 = read_xls("RCLC1d.xls"), read_xls("RCLC2d.xls")
        stocks = weekly_to_monthly(read_xls("WCESTUS1w.xls"))
        dose = norm_dose(stocks)
    else:
        c1, c2 = read_xls("RNGC1d.xls"), read_xls("RNGC2d.xls")
        stocks = {mi(d.year, d.month): v for d, v in read_xls("N5020US2m.xls")}
        dose = lag(norm_dose(stocks), 1)
    f1, f2 = month_ends(c1), month_ends(c2)
    return futures_returns(f1, f2), basis(f1, f2), stocks, dose, month_end_days(c1)


def screen_lines(
    stocks: Mapping[int, float], periods: Sequence[tuple[int, int]], tag: str
) -> list[str]:  # pragma: no cover  # noqa: E501
    import smoothscreen1 as sc

    out = []
    for a, z in periods:
        lev = [math.log(v) for m, v in sorted(stocks.items()) if a <= m // 12 <= z and v > 0]
        s = sc.screen(lev, "price")
        cls, fl = sc.classify(s)
        out.append(
            f"| {tag} {a}-{z} | {s.n} | {s.acf1.rho:+.2f} | {s.acf2.rho:+.2f} "
            f"| {s.vr[6][0]:.2f} | {cls} | {' '.join(fl) or '-'} |"
        )
    return out


def era_lines(
    rows: Mapping[int, tuple[float, dict[str, float]]], dose: Mapping[int, float], gid: str
) -> list[str]:  # pragma: no cover  # noqa: E501
    import gatenull6 as g6

    ms = [m for m in sorted(rows) if m in dose]
    dates = [first_day(m) for m in ms]
    x = [dose[m] for m in ms]
    y = [rows[m][0] for m in ms]
    out = []
    for cut in (g6.CUT, CUT2):
        rf = g6.regime_flag(dates, x, y, -1, cut=cut)
        line = g6.dry_run_line(gid, rf, -1)
        if cut != g6.CUT:
            line = line.replace("post-2008", f"from {cut}")
        out.append(f"cut {cut}: {line}")
    return out


def dry_summary(kind: str, spec: Spec) -> dict[str, object]:  # pragma: no cover - needs the cache
    r, q, stocks, dose, days = load(kind)
    rows = {m: v for m, v in build(r, spec).items() if m in dose}
    full = sorted(dose)
    dv = np.array([dose[m] for m in full])
    acf = acf1_of(dose)
    endgap = abs(dv[-1] - dv[0]) / dv.std(ddof=1)
    shift_ok = all(all((m - k) in dose for m in rows) for k in SHIFTS)
    late = np.mean([days[m] >= 25 for m in days])
    rk = {k: rho_k(dose, sorted(rows), k) for k in SHIFTS}
    return {
        "r": r,
        "q": q,
        "stocks": stocks,
        "dose": dose,
        "rows": rows,
        "acf": acf,
        "endgap": endgap,
        "shift_ok": shift_ok,
        "late": float(late),
        "rk": rk,
        "full": full,
        "sd": float(dv.std(ddof=1)),
        "mean": float(dv.mean()),
    }


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2

    spec = Spec()
    s = dry_summary("crude", spec)
    dose: dict[int, float] = s["dose"]  # type: ignore[assignment]
    rows: dict[int, tuple[float, dict[str, float]]] = s["rows"]  # type: ignore[assignment]
    r: dict[int, float] = s["r"]  # type: ignore[assignment]
    q: dict[int, float] = s["q"]  # type: ignore[assignment]
    stocks: dict[int, float] = s["stocks"]  # type: ignore[assignment]
    full: list[int] = s["full"]  # type: ignore[assignment]
    acf = float(s["acf"])  # type: ignore[arg-type]
    endgap = float(s["endgap"])  # type: ignore[arg-type]
    rk: dict[int, float] = s["rk"]  # type: ignore[assignment]
    family = "iaaft" if endgap > 1 else "phase"
    other = "iaaft" if family == "phase" else "phase"
    gating = acf >= 0.8
    scr = screen_lines(stocks, ((1982, 1995), (1996, 2009), (2010, 2026)), "crude")
    eras = era_lines(rows, dose, "W72")
    head = [
        f"returns {ym(min(r))} .. {ym(max(r))}: {len(r)}; dose {ym(full[0])} .. {ym(full[-1])}: "
        f"{len(full)}, contiguous {full[-1] - full[0] + 1 == len(full)}",
        f"gate rows {len(rows)} ({ym(min(rows))} .. {ym(max(rows))}); all 40 shifts defined "
        f"{s['shift_ok']}",
        f"F1 month-end on or after the 25th: {100 * float(s['late']):.1f}% of months",  # type: ignore[arg-type]
        f"dose mean {s['mean']:+.3f}, SD {s['sd']:.3f}; lag-1 acf {acf:.3f}; "
        f"|end - start| / SD {endgap:.2f}",
        f"surrogate family: {family}; gating: {gating}",
        "rho_k: " + ", ".join(f"{k}: {v:+.2f}" for k, v in rk.items()),
        *eras,
    ]
    print("\n".join(head))
    print("\n".join(scr))
    if DRY:
        g = dry_summary("gas", Spec(first=REP_ROWS[0], last=REP_ROWS[1]))
        gs: dict[int, float] = g["stocks"]  # type: ignore[assignment]
        print(
            f"R72 (gas, not run unless W72 passes): rows {len(g['rows'])}, "  # type: ignore[arg-type]
            f"dose acf {float(g['acf']):.3f}, |end - start| / SD {float(g['endgap']):.2f}, "  # type: ignore[arg-type]
            f"shifts defined {g['shift_ok']}, F1 month-end >= 25th "
            f"{100 * float(g['late']):.1f}%"  # type: ignore[arg-type]
        )
        print("\n".join(screen_lines(gs, ((1975, 1993), (1994, 2009), (2010, 2026)), "gas")))
        return
    sur = gatenull2.surrogate_doses(dose, family, N_SURR, SEED)
    bb, t, nn = fit(rows, dose, spec)
    ts_shift = [fit(rows, dose, spec, k)[1] for k in SHIFTS]
    ts_surr = [fit(rows, x, spec)[1] for x in sur]
    ts_other = [fit(rows, x, spec)[1] for x in gatenull2.surrogate_doses(dose, other, N_SURR, SEED)]
    r_shift, r_surr, r_other = neg_rank(t, ts_shift), neg_rank(t, ts_surr), neg_rank(t, ts_other)
    ok = passes_neg(bb, t, r_shift, r_surr if gating else None)
    sd = float(s["sd"])  # type: ignore[arg-type]
    cells: list[tuple[str, float, float, int]] = []

    def cell(label: str, sp: Spec, d: Mapping[int, float] = dose, extra: bool = False) -> None:
        rr = {m: v for m, v in build(r, sp, {"q": lag(q, -1)} if extra else None).items() if m in d}
        cells.append((label, *fit(rr, d, sp)))

    a, z = ROWS
    cell("Horizon 1 month (NW 1)", Spec(h=1, lags=1))
    cell("Horizon 6 months (NW 6)", Spec(h=6, lags=6))
    cell("Horizon 12 months (NW 12)", Spec(h=12, lags=12))
    cell("No controls", Spec(ctrl=()))
    cell("With basis q at entry (ln F2 - ln F1, end of m+1)", Spec(ctrl=(*CTRL, "q")), extra=True)
    cell("Rows 1996-03 .. 2009-12", Spec(last=mi(2009, 12)))
    cell("Rows 2010-01 .. 2023-11", Spec(first=mi(2010, 1)))
    cell("Without rows 2014-06 .. 2017-12", Spec(drop=(mi(2014, 6), mi(2017, 12))))
    cell("Without rows 2019-10 .. 2020-12", Spec(drop=(mi(2019, 10), mi(2020, 12))))
    from wide30 import detrend

    cell("Dose minus its own mean over m-60 .. m-1", spec, detrend(dose))
    qq = lag(q, -1)
    cm = [m for m in rows if m in qq]
    chan = float(np.corrcoef([dose[m] for m in cm], [qq[m] for m in cm])[0, 1])
    rep = None
    if ok:
        gspec = Spec(first=REP_ROWS[0], last=REP_ROWS[1])
        g = dry_summary("gas", gspec)
        gd: dict[int, float] = g["dose"]  # type: ignore[assignment]
        grows: dict[int, tuple[float, dict[str, float]]] = g["rows"]  # type: ignore[assignment]
        gfam = "iaaft" if float(g["endgap"]) > 1 else "phase"  # type: ignore[arg-type]
        ggate = float(g["acf"]) >= 0.8  # type: ignore[arg-type]
        rb, rt, rn = fit(grows, gd, gspec)
        rs = neg_rank(rt, [fit(grows, gd, gspec, k)[1] for k in SHIFTS])
        ru = neg_rank(
            rt, [fit(grows, x, gspec)[1] for x in gatenull2.surrogate_doses(gd, gfam, N_SURR, SEED)]
        )
        rep = (rb, rt, rn, rs, ru, ggate, passes_neg(rb, rt, rs, ru if ggate else None))
    ns, nu, no = null_stats(ts_shift), null_stats(ts_surr), null_stats(ts_other)
    lines = [
        "# W72 `storage-premium`: results",
        "",
        "Card: `research/cards/wide-44.md`. Code: `research/lib/wide44.py`. One real run.",
        "",
        *[f"- {h}" for h in head],
        f"- **Gate: b {bb:+.3f} % over three months per unit of D ({bb * sd:+.3f} % per SD of "
        f"{sd:.3f}), NW t {t:+.2f} (predicted b < 0); rank of -t {r_shift} of 41 (shifted), "
        f"{r_surr} of 41 ({family} surrogates, gating: {gating}). Pass: {ok}.**",
        f"- Shown, not gating: rank among 40 `{other}` surrogates: {r_other} of 41.",
        f"- Channel check: corr(D(m), basis at the end of m+1) {chan:+.2f} ({len(cm)} rows).",
        "",
        "Smoothing screen (`smoothscreen1`, monthly ln stock levels):",
        "",
        "| Period | Changes | acf1 | acf2 | VR6 | Class | Flags |",
        "|---|---:|---:|---:|---:|---|---|",
        *scr,
        "",
        "| Cell | b, % | t | Rows |",
        "|---|---:|---:|---:|",
        f"| Gate | {bb:+.3f} | {t:+.2f} | {nn} |",
    ]
    lines += [f"| {c[0]} | {c[1]:+.3f} | {c[2]:+.2f} | {c[3]} |" for c in cells]
    lines += ["", "| Null | SD | share \\|t\\|>=2 | 5% | 50% | 95% | min | max |"]
    lines += ["|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label, st in (
        ("Shifted (k 25..103)", ns),
        (f"Surrogates ({family})", nu),
        (f"Surrogates ({other}, shown)", no),
    ):
        lines.append(
            f"| {label} | {st['sd']:.2f} | {st['share2']:.2f} | {st['q05']:+.2f} | "
            f"{st['q50']:+.2f} | {st['q95']:+.2f} | {st['min']:+.2f} | {st['max']:+.2f} |"
        )
    pairs = list(zip(SHIFTS, ts_shift, strict=True))
    lines += ["", "Shifted t by k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in pairs)]
    lines += ["", "R72: " + ("not run (the gate failed)" if rep is None else str(rep))]
    text = "\n".join(lines) + "\n"
    (RESULTS / "storage-premium.md").write_text(text)
    print(text)


def review_checks() -> None:  # pragma: no cover - needs the cache
    """Post-review (2026-12-03), not gating: (2) the gate rule with month ends on the last day
    both contracts are quoted, as the card words it (the gate used each series' own last quote);
    the months where the two differ; ranks against the same placebo families."""
    import gatenull2

    c1, c2 = read_xls("RCLC1d.xls"), read_xls("RCLC2d.xls")
    dose = norm_dose(weekly_to_monthly(read_xls("WCESTUS1w.xls")))
    o1, o2 = month_ends(c1), month_ends(c2)
    k1, k2 = month_ends_common(c1, c2)
    d1, d2 = dict(c1), dict(c2)
    own = {}
    for d in sorted(d1):
        own.setdefault(mi(d.year, d.month), [None, None])[0] = d
    for d in sorted(d2):
        own.setdefault(mi(d.year, d.month), [None, None])[1] = d
    differ = [ym(m) for m, (x, y) in sorted(own.items()) if x != y and ROWS[0] - 12 <= m]
    spec = Spec()
    r = futures_returns(k1, k2)
    rows = {m: v for m, v in build(r, spec).items() if m in dose}
    bb, t, nn = fit(rows, dose, spec)
    rs = neg_rank(t, [fit(rows, dose, spec, k)[1] for k in SHIFTS])
    endgap = abs(dose[max(dose)] - dose[min(dose)]) / float(np.std(list(dose.values()), ddof=1))
    fam = "iaaft" if endgap > 1 else "phase"
    ru = neg_rank(
        t, [fit(rows, x, spec)[1] for x in gatenull2.surrogate_doses(dose, fam, N_SURR, SEED)]
    )
    print(f"months whose own last quotes differ (from {ym(ROWS[0] - 12)}): {differ}")
    ro = futures_returns(o1, o2)
    changed = sum(1 for m in r if abs(r[m] - ro.get(m, math.nan)) > 1e-12)
    print(f"returns changed: {changed}")
    print(f"common-last-day gate: b {bb:+.3f}, t {t:+.3f}, rows {nn}, ranks {rs} / {ru} ({fam})")


if __name__ == "__main__":  # pragma: no cover
    review_checks() if sys.argv[1:] == ["review"] else main()
