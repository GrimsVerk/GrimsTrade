"""Lane wide-56, gate W89 `foreign-tide` (card pushed before any number:
research/cards/wide-56.md).

W89: US Mkt-RF (French, %) of month m+2 on D(m) = foreigners' net purchases of US corporate
stocks over their gross purchases plus sales, summed over flow months m-4 .. m-2 (Treasury TIC
S file `s1_globl.txt`, Grand Total 99996). Row m enters at the end of month m+1 (wide-28's
timing), so the newest flow month is three full months old. Controls c12, c1, rv (wide-28);
NW 2. Predicted b > 0. R89 (only after a pass): US residents' net purchases of foreign stocks
against EFA.

    DRY=1 uv run python -I research/lib/wide56.py   # counts, acf, rho_k, regime lines, screen
    uv run python -I research/lib/wide56.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import sys
import zipfile
from collections.abc import Callable, Iterable, Mapping
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import FRENCH_PIN  # noqa: E402
from wide27 import mi, null_stats, parse_factors, rank_high, ym  # noqa: E402
from wide28 import Spec, build, fit, parse_daily  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
TIC = "treasury/tic-wide-56/s1_globl.txt"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
GRAND, EUROPE = "99996", "19992"
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
N_SURR = 40
SEED = 5689
ROW_FIRST, ROW_LAST = mi(1985, 12), mi(2023, 3)
HALF = mi(2004, 8)
CRISIS = (mi(2008, 9), mi(2009, 6))
SPEC = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROW_FIRST, last=ROW_LAST)
# column [n] of the TIC S file (1-based in the file's header)
COL = {n: n - 1 for n in range(1, 13)}

Flows = dict[int, dict[int, float]]  # month index -> column number -> amount


def _amount(s: str) -> float:
    s = s.strip().strip('"').replace(",", "")
    if s in ("", "n.a.", "*", "-"):
        return 0.0
    return float(s)


def parse_tic(lines: Iterable[str], code: str = GRAND) -> Flows:
    """Month index -> {column number 1..12: amount} for one country code. Data rows have the
    country name, the code, 'YYYY-MM' and twelve amount columns (tab separated)."""
    out: Flows = {}
    for line in lines:
        r = line.rstrip("\r\n").split("\t")
        if len(r) < 15 or r[1].strip() != code:
            continue
        ymo = r[2].strip()
        if len(ymo) != 7 or ymo[4] != "-":
            continue
        k = mi(int(ymo[:4]), int(ymo[5:]))
        out[k] = {n: _amount(r[2 + n]) for n in range(1, 13)}
    return out


def net_gross(
    f: Flows, buy: int, sell: int, sign: int = 1
) -> tuple[dict[int, float], dict[int, float]]:
    """Net (sign x (col buy - col sell)) and gross (buy + sell) per flow month."""
    net = {k: sign * (v[buy] - v[sell]) for k, v in f.items()}
    gross = {k: v[buy] + v[sell] for k, v in f.items()}
    return net, gross


def dose(
    net: Mapping[int, float],
    gross: Mapping[int, float],
    newest: int = 2,
    window: int = 3,
    scale_window: int | None = None,
) -> dict[int, float]:
    """D(m) = sum N over flow months m-newest-window+1 .. m-newest, over the sum of G over the
    same months (or, with `scale_window`, `window` x the mean G over the scale_window flow months
    ending m-newest). Defined only where every month needed is present."""
    out: dict[int, float] = {}
    lo = min(net) + newest + max(window, scale_window or 0) - 1
    hi = max(net) + newest
    for m in range(lo, hi + 1):
        js = [m - newest - i for i in range(window)]
        if any(j not in net or j not in gross for j in js):
            continue
        if scale_window is None:
            den = sum(gross[j] for j in js)
        else:
            ss = [m - newest - i for i in range(scale_window)]
            if any(j not in gross for j in ss):
                continue
            den = window * sum(gross[j] for j in ss) / scale_window
        if den > 0:
            out[m] = sum(net[j] for j in js) / den
    return out


def acf1(d: Mapping[int, float]) -> float:
    ks = [k for k in sorted(d) if k - 1 in d]
    return float(np.corrcoef([d[k] for k in ks], [d[k - 1] for k in ks])[0, 1])


def end_gap(d: Mapping[int, float]) -> float:
    v = np.array([d[k] for k in sorted(d)])
    return float(abs(v[-1] - v[0]) / v.std(ddof=1))


def rho_k(d: Mapping[int, float], rows: Iterable[int], k: int) -> float:
    a = np.array([(d[m], d[m - k]) for m in rows if m in d and m - k in d])
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1])


def passes(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b > 0 and t >= 2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def month_end(k: int) -> date:
    """Last day of month index k."""
    y, mo = k // 12, k % 12 + 1
    return date(y + (mo == 12), mo % 12 + 1, 1) - timedelta(days=1)


def dry_head(
    d: Mapping[int, float], rows: Mapping[int, tuple[float, dict[str, float]]]
) -> list[str]:  # pragma: no cover - needs the cache
    import gatenull6 as g6
    import smoothscreen1 as sc

    full = sorted(d)
    dv = np.array([d[m] for m in full])
    rs = sorted(m for m in rows if m in d)
    rd = np.array([d[m] for m in rs])
    eg, a1 = end_gap(d), acf1(d)
    shift_ok = sum(all((m - k) in d for k in SHIFTS) for m in rs)
    cv = {c: float(np.corrcoef(rd, [rows[m][1][c] for m in rs])[0, 1]) for c in ("c12", "rv")}
    out = [
        f"dose {ym(full[0])} .. {ym(full[-1])}: {len(full)} months; SD {dv.std(ddof=1):.4f}; "
        f"on gate rows mean {rd.mean():+.4f}, SD {rd.std(ddof=1):.4f}; share of gate rows "
        f"with D > 0 {np.mean(rd > 0):.2f}",
        f"lag-1 acf {a1:.3f}; |end - start| / SD {eg:.2f}; surrogate family "
        f"{'iaaft' if eg > 1 else 'phase'}; gating {a1 >= 0.8}",
        f"gate rows {len(rs)} ({ym(rs[0])} .. {ym(rs[-1])}); rows with all 40 shifted doses "
        f"defined {shift_ok}",
        f"corr(D, c12) {cv['c12']:+.3f}, corr(D, rv) {cv['rv']:+.3f} on gate rows",
        "rho_k: " + ", ".join(f"{k}: {rho_k(d, rs, k):+.2f}" for k in SHIFTS),
    ]
    dates = [month_end(m + 1) for m in rs]
    y = [rows[m][0] for m in rs]
    for i, cut in enumerate((date(2005, 1, 1), date(2009, 1, 1))):
        rf = g6.regime_flag(dates, list(rd), y, 1, cut=cut)
        line = g6.dry_run_line("W89", rf, 1).replace("post-2008", f"from-{cut}")
        out.append(f"regime, cut {cut}{'' if i == 0 else ' (shown)'}: {line}")
    s = sc.screen(dv, "yield")
    cls, fl = sc.classify(s)
    out.append(
        f"smoothing screen (D, monthly, first differences): n {s.n}, acf1 {s.acf1.rho:+.2f}, "
        f"acf2 {s.acf2.rho:+.2f}, VR(6) {s.vr[6][0]:.2f}, zero share {s.zero:.2f}, class {cls} "
        f"({' '.join(fl) or '-'})"
    )
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2

    from grimstrade.cache import cache_root

    root = cache_root()
    lines = (root / TIC).read_text(encoding="latin-1").splitlines()
    tic = parse_tic(lines)
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    net, gross = net_gross(tic, 4, 10)
    d = dose(net, gross)
    rows = {m: r for m, r in build(mkt, daily, SPEC).items() if m in d}
    head = [
        f"TIC S Grand Total flow months {ym(min(tic))} .. {ym(max(tic))} ({len(tic)}); "
        f"French Mkt-RF months {ym(min(mkt))} .. {ym(max(mkt))}",
        *dry_head(d, rows),
    ]
    text = "\n".join(["## W89", *[f"- {h}" for h in head]])
    print(text)
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        (RESULTS / "wide-56-dry.md").write_text(
            "# wide-56 dry run (W89): no outcome statistic beyond the regime line\n\n" + text + "\n"
        )
        return

    fam = "iaaft" if end_gap(d) > 1 else "phase"
    other = "phase" if fam == "iaaft" else "iaaft"
    gating = acf1(d) >= 0.8
    b, t, n = fit(rows, d, SPEC)
    ts_shift = [fit(rows, d, SPEC, k)[1] for k in SHIFTS]
    ts_surr = [fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(d, fam, N_SURR, SEED)]
    ts_oth = [fit(rows, x, SPEC)[1] for x in gatenull2.surrogate_doses(d, other, N_SURR, SEED)]
    r_shift = rank_high(t, ts_shift)
    r_surr, r_oth = rank_high(t, ts_surr), rank_high(t, ts_oth)
    ok = passes(b, t, r_shift, r_surr if gating else None)
    sd = float(np.std([d[m] for m in rows], ddof=1))

    cells: list[tuple[str, float, float, int]] = []

    def cell(
        label: str,
        sp: Spec = SPEC,
        dd: Mapping[int, float] = d,
        keep: Callable[[int], bool] | None = None,
    ) -> None:
        rr = {m: r for m, r in build(mkt, daily, sp).items() if m in dd}
        if keep is not None:
            rr = {m: r for m, r in rr.items() if keep(m)}
        cells.append((label, *fit(rr, dd, sp)))

    def sp(**kw: object) -> Spec:
        base = {"h": 1, "lags": 2, "ctrl": SPEC.ctrl, "first": ROW_FIRST, "last": ROW_LAST}
        base.update(kw)
        return Spec(**base)  # type: ignore[arg-type]

    cell("1. Horizon 3 months (m+2 .. m+4), NW 3", sp(h=3, lags=3))
    cell("2. One-month dose N(m-2) / G(m-2)", dd=dose(net, gross, window=1))
    cell("3. No controls", sp(ctrl=()))
    cell(
        "4. One month less delay (flow months m-3 .. m-1)",
        sp(last=ROW_LAST + 1),
        dd=dose(net, gross, newest=1),
    )
    cell("5a. Rows 1985-12 .. 2004-07", sp(last=HALF - 1))
    cell("5b. Rows 2004-08 .. 2023-03", sp(first=HALF))
    cell("6. Without rows 2008-09 .. 2009-06", sp(drop=CRISIS))
    tn, tg = net_gross(tic, 1, 7)
    cell("7. Treasury bonds and notes net / gross as the dose (no predicted sign)", dd=dose(tn, tg))
    cell("8. N scaled by the 12-month mean of G", dd=dose(net, gross, scale_window=12))
    cell("9. All rows where D is defined", sp(first=mi(1977, 1)))
    en, eg_ = net_gross(parse_tic(lines, EUROPE), 4, 10)
    cell("10. Total Europe (19992) alone", dd=dose(en, eg_))

    rep = "not run (W89 failed)" if not ok else "R89 to be run (W89 passed)"
    ns, nu, no = null_stats(ts_shift), null_stats(ts_surr), null_stats(ts_oth)
    out = [
        "# W89 `foreign-tide`: results",
        "",
        "Card: `research/cards/wide-56.md`. Code: `research/lib/wide56.py`. One real run. Inputs:",
        "Treasury TIC S file `s1_globl.txt` (downloaded 2026-12-07); French factors monthly and",
        "daily cached 2026-11-12, read to 2025-10.",
        "",
        *[f"- {h}" for h in head],
        f"- **Gate: b {b:+.3f} % of Mkt-RF per unit of D ({b * sd:+.3f} % per SD {sd:.4f} on the "
        f"gate rows), NW t {t:+.2f} (predicted b > 0), {n} rows; rank of t {r_shift} of 41 "
        f"(shifted), {r_surr} of 41 ({fam} surrogates, gating: {gating}). Pass: {ok}.**",
        f"- Shown, not gating: rank of t among 40 `{other}` surrogates: {r_oth} of 41.",
        f"- R89: {rep}.",
        "",
        "## Nulls",
        "",
        "| Family | SD | share abs t >= 2 | 5% | median | 95% | min | max |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, s in (("shifted", ns), (fam, nu), (other, no)):
        out.append(
            f"| {name} | {s['sd']:.2f} | {s['share2']:.2f} | {s['q05']:+.2f} | {s['q50']:+.2f} "
            f"| {s['q95']:+.2f} | {s['min']:+.2f} | {s['max']:+.2f} |"
        )
    out += [
        "",
        "Shifted t_k: "
        + ", ".join(f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, ts_shift, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| Cell | b, % | t | rows |",
        "|---|---:|---:|---:|",
        *[f"| {lab} | {bb:+.3f} | {tt:+.2f} | {nn} |" for lab, bb, tt, nn in cells],
        "",
    ]
    text = "\n".join(out)
    (RESULTS / "wide-56.md").write_text(text)
    print(text)
    if not math.isnan(t):
        print(f"\nPASS {ok}")


if __name__ == "__main__":
    main()
