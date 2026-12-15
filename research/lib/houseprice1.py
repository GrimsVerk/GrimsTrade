"""Lane house-price-1: gate W55 `house-price` (research/cards/house-price-1.md; rule pushed
before this script's first run) and its replication R55 on JST R6.

Does a country's market lag its peers over the twelve months after its real house prices rose
faster than theirs? Dose: three-year real log growth of BIS residential property prices
(P8 copy, `snaps.BIS_REAL_PROPERTY`, CPI-deflated, 2010 = 100), as known at the end of
decision quarter d (P8 vintages from 2014Q2; before, the first vintage 2014-06-08 with
L = d - 3), demeaned across markets by quarter. Outcome: the country's French USD market
minus the other markets' mean, twelve months after d. hh-credit-1's design (W53), reused by
import from `hhcredit1`, `hhcredit1_r53` and `corpcredit1` (none edited).

Descriptive only: no strategy, no backtest. Nothing after 2025-10 is used. The cached files are
untrusted downloads: run with `python -I`.

    FETCH=1 uv run python -I research/lib/houseprice1.py  # P8 vintages -> cache (2.5 s)
    DRY=1 uv run python -I research/lib/houseprice1.py    # counts, acf, rows per shift only
    uv run python -I research/lib/houseprice1.py          # the one real run -> results/
    R55=1 uv run python -I research/lib/houseprice1.py    # replication, only after a pass

Pure functions are tested offline in tests/test_houseprice1.py.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpcredit1 as cc  # noqa: E402
import hhcredit1 as h  # noqa: E402
import hhcredit1_r53 as r53  # noqa: E402
from snaps import BIS_REAL_PROPERTY, HOUSE_PRICE_P8V_PIN, p8_series  # noqa: E402
from wide25 import excess, null_stats, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
FETCH = bool(os.environ.get("FETCH"))
R55 = bool(os.environ.get("R55"))
P8V_DIR = HOUSE_PRICE_P8V_PIN
FIRST_VINTAGE = "2014-06-08"
FIRST_D = h.qi(2014, 2)  # first decision quarter with an as-known vintage
SEED = 5555
SEED_R55 = 5556


def sid(c: str) -> str:
    """P8's own id of market `c`'s series (file names of the P8 copies; private registry)."""
    return p8_series(BIS_REAL_PROPERTY, c)


def vintage_dates() -> list[str]:
    return [FIRST_VINTAGE] + [h.qend_date(d) for d in range(FIRST_D, h.LAST_D + 1)] + [h.LATEST]


def fetch() -> None:  # pragma: no cover - network
    import subprocess
    import time

    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(h.URL)

    out = h.cache() / P8V_DIR
    out.mkdir(parents=True, exist_ok=True)
    dates = vintage_dates()
    for c in h.MARKETS:
        for k in range(0, len(dates), h.BATCH):
            chunk = dates[k : k + h.BATCH]
            path = out / f"{sid(c)}_{chunk[0]}_{chunk[-1]}.csv"
            if path.exists():
                continue
            url = h.URL.format(ids=",".join([sid(c)] * len(chunk)), dates=",".join(chunk))
            subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", str(path), url], check=True)
            print(path.name, path.stat().st_size, flush=True)
            time.sleep(2.5)


def logs(s: Mapping[int, float]) -> h.Series:
    """100 ln P(q) for the positive values of one vintage."""
    return {q: 100.0 * math.log(v) for q, v in s.items() if v > 0}


def dose_asknown(
    vint: Mapping[str, Mapping[int, float]], first: Mapping[int, float], d0: int, d1: int
) -> dict[int, float]:
    """x(d) = 100 [ln P(L) - ln P(L - 12)] for d0 <= d <= d1: from FIRST_D on, the vintage of
    the last day of d at its last quarter; before, the first vintage at L = d - FALLBACK_LAG."""
    fl = logs(first)
    out: dict[int, float] = {}
    for d in range(d0, d1 + 1):
        if d >= FIRST_D:
            s = vint.get(h.qend_date(d))
            v = h.change(logs(s), max(s)) if s else None
        else:
            last = d - h.FALLBACK_LAG
            v = h.change(fl, last) if fl and last <= max(fl) else None
        if v is not None:
            out[d] = v
    return out


def doses(vint: Mapping[str, Mapping[str, h.Series]]) -> dict[str, dict[int, float]]:
    """x(i, d) as known at d for every market."""
    return {
        c: dose_asknown(vint[c], vint[c].get(FIRST_VINTAGE, {}), 0, h.LAST_D) for c in h.MARKETS
    }


def rho(rows: Sequence[h.Row], dose: h.Dose, k: int) -> float:
    """Correlation of D(i, d) with D(i, d - k) over the rows kept for shift k (pooled)."""
    a = [(dose[r[0]][r[1]], dose[r[0]][r[1] - k]) for r in rows if r[1] - k in dose[r[0]]]
    if len(a) < 3:
        return math.nan
    m = np.array(a)
    return float(np.corrcoef(m[:, 0], m[:, 1])[0, 1])


def real_change(hp: r53.Panel, cpi: r53.Panel, window: int = 3) -> r53.Panel:
    """x(i, s) = 100 [ln(hpnom/cpi)(s) - ln(hpnom/cpi)(s - window)] (both positive)."""
    out: r53.Panel = {}
    for iso, p in hp.items():
        c = cpi.get(iso, {})
        lr = {y: 100.0 * math.log(v / c[y]) for y, v in p.items() if v > 0 and c.get(y, 0.0) > 0}
        out[iso] = {y: v - lr[y - window] for y, v in lr.items() if y - window in lr}
    return out


def level_change(x: r53.Panel, scale: float = 100.0, window: int = 3) -> r53.Panel:
    """scale [x(s) - x(s - window)] (rental yield change in pp)."""
    return {
        iso: {y: scale * (v - s[y - window]) for y, v in s.items() if y - window in s}
        for iso, s in x.items()
    }


def run_r55() -> None:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    v = ["hpnom", "cpi", "housing_rent_yd", "eq_tr", "bill_rate"]
    j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), v)
    p = {k: {iso: {d.year: x for d, x in ser} for iso, ser in j[k].items()} for k in v}
    dose = h.demean(real_change(p["hpnom"], p["cpi"]))
    ex = jg.excess(p["eq_tr"], p["bill_rate"])
    clean: r53.Panel = {}
    for iso, s in ex.items():
        hyper = jg.hyper_years(p["cpi"].get(iso, {}))
        clean[iso] = {y: val for y, val in s.items() if not jg.dropped(iso, y, hyper)}
    e = r53.relative(clean)
    rows = r53.rows_for(e, dose)
    used = {r[0] for r in rows}
    b, t, n = r53.fit(rows, dose)
    st = [r53.fit(rows, s)[1] for s in h.surrogates(dose, seed=SEED_R55)]
    r = h.rank_low(t, st)
    ok = b < 0 and t <= -2 and r <= 2
    sd = float(np.std([dose[q[0]][q[1]] for q in rows], ddof=1))
    ry = h.demean(level_change(p["housing_rent_yd"]))
    rrows = r53.rows_for(e, ry)
    yb, yt, yn = r53.fit(rrows, ry)
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# R55 `house-price` replication on JST R6 (house-price-1), run {now} UTC", ""]
    lines.append(
        f"Rows {n}, {len(used)} countries, signal years {min(q[1] for q in rows)} .. "
        f"{max(q[1] for q in rows)} (outcome years {min(q[1] for q in rows) + r53.LAG} .. "
        f"{max(q[1] for q in rows) + r53.LAG}); SD of D over rows {sd:.2f} pp; pooled acf of D "
        f"lag 1 {h.pooled_acf(dose, 1):+.3f}."
    )
    lines += ["", "| Country | rows | first-last s |", "|---|---:|---|"]
    for c in sorted(used):
        ss = [q[1] for q in rows if q[0] == c]
        lines.append(f"| {c} | {len(ss)} | {min(ss)}-{max(ss)} |")
    lines += [
        "",
        f"**b {h.fmt(b, 3)}% per pp of D ({h.fmt(b * sd, 3)}% per SD), DK t {h.fmt(t)}; -t rank "
        f"{r} of {1 + len(st)} IAAFT surrogates; R55 {'PASS' if ok else 'FAIL'}.**",
        "",
        f"IAAFT surrogate null (seed {SEED_R55}): {h.spread(null_stats(st))}.",
        "",
        f"Shown, not gating: three-year change of `housing_rent_yd` (pp, demeaned by year; "
        f"predicted b > 0): b {h.fmt(yb, 3)}% per pp, DK t {h.fmt(yt)}, rows {yn}.",
        "",
    ]
    (RESULTS / "house-price-r55.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def main() -> None:  # pragma: no cover - needs the cache
    if FETCH:
        fetch()
        return
    if R55:
        run_r55()
        return
    vint = cc.load_vintages(P8V_DIR, sid)
    lags_seen: dict[int, int] = {}
    for c in h.MARKETS:
        for d in range(FIRST_D, h.LAST_D + 1):
            s = vint[c].get(h.qend_date(d))
            if s:
                lags_seen[d - max(s)] = lags_seen.get(d - max(s), 0) + 1
    dose = h.demean(doses(vint))
    rets, rf = h.load_rets(0)
    e = excess(rets)
    spec = h.Spec()
    rows = h.base_rows(e, dose, spec)
    sd_d = float(np.std([dose[r[0]][r[1]] for r in rows], ddof=1))
    lines = [f"# W55 `house-price` (house-price-1), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"]
    lines += ["", "## Counts (dry run)", ""]
    lines.append(
        f"Vintage lag d - L over market-quarters {h.qs(FIRST_D)} .. {h.qs(h.LAST_D)}: "
        + ", ".join(f"{k} quarters: {n}" for k, n in sorted(lags_seen.items()))
        + "."
    )
    lines += ["", "| Market | first-vintage quarters | dose quarters | rows | first-last row d |"]
    lines.append("|---|---|---:|---:|---|")
    for c in h.MARKETS:
        rr = [r[1] for r in rows if r[0] == c]
        span = f"{h.qs(min(rr))}-{h.qs(max(rr))}" if rr else "-"
        f = vint[c].get(FIRST_VINTAGE, {})
        fs = f"{h.qs(min(f))}-{h.qs(max(f))}" if f else "-"
        lines.append(f"| {c} | {fs} | {len(dose[c])} | {len(rr)} | {span} |")
    asknown = sum(1 for r in rows if r[1] >= FIRST_D)
    lines += [
        "",
        f"Rows {len(rows)} (d {h.qs(min(r[1] for r in rows))} .. "
        f"{h.qs(max(r[1] for r in rows))}; {asknown} as-known, {len(rows) - asknown} from the "
        f"lagged first vintage); SD of D over rows {sd_d:.3f} pp; pooled acf of D lag 1 "
        f"{h.pooled_acf(dose, 1):+.3f}, lag 4 {h.pooled_acf(dose, 4):+.3f}.",
        "",
        "Rows per earlier-dose shift k: "
        + ", ".join(f"k {k}: {sum(1 for r in rows if r[1] - k in dose[r[0]])}" for k in h.SHIFTS)
        + ".",
        "",
    ]
    if DRY:
        print("\n".join(lines))
        return

    b, t, n = h.fit(rows, dose, spec)
    pl = [h.fit(rows, dose, spec, k) for k in h.SHIFTS]
    pt = [p[1] for p in pl]
    r_shift = h.rank_low(t, pt)
    st = [h.fit(rows, s, spec)[1] for s in h.surrogates(dose, seed=SEED)]
    r_surr = h.rank_low(t, st)
    ok = h.passes(b, t, r_shift, r_surr)
    rhos = [rho(rows, dose, k) for k in h.SHIFTS]
    lines += ["## Gate", ""]
    lines.append(
        f"**b {h.fmt(b, 3)}% over twelve months per pp of D ({h.fmt(b * sd_d, 3)}% per SD of D, "
        f"SD {sd_d:.2f} pp), DK t {h.fmt(t)}, rows {n}; -t rank {r_shift} of {1 + len(pt)} "
        f"earlier-dose calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates; gate "
        f"{'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(
        f"Earlier-dose null (k = 13..52 quarters): {h.spread(null_stats(pt))}; true t is "
        f"{cc.null_sds(t, pt):+.2f} null SDs from the shifted median."
    )
    lines.append(
        f"IAAFT surrogate null (seed {SEED}): {h.spread(null_stats(st))}; true t is "
        f"{cc.null_sds(t, st):+.2f} null SDs from the surrogate median."
    )
    rr_ = np.array(rhos)
    tt_ = np.array(pt)
    lines.append(
        f"Echo diagnostic (shown, not gating): rho_k = corr(D(i, d), D(i, d - k)) on the rows kept "
        f"for k; corr(t_k, rho_k) {np.corrcoef(tt_, rr_)[0, 1]:+.2f}."
    )
    lines += ["", "| k (quarters) | b | t | rows | rho_k |", "|---:|---:|---:|---:|---:|"]
    for k, p, rk in zip(h.SHIFTS, pl, rhos, strict=True):
        lines.append(f"| {k} | {h.fmt(p[0], 3)} | {h.fmt(p[1])} | {p[2]} | {rk:+.2f} |")
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, n)]
    hh = h.demean(cc.doses(cc.load_vintages(h.P8V_DIR, h.sid)))
    xb, xt, hb, ht, xn = cc.fit_extra(rows, dose, hh, spec)
    cells.append(("With W53's household dose as a control: house-price D", xb, xt, xn))
    cells.append(("  same regression: household D", hb, ht, xn))
    sp = h.Spec(drop=h.GFC)
    cells.append(
        ("Without rows whose outcome overlaps 2008-2010 (d 2007Q1-2010Q3)",
         *h.fit(h.base_rows(e, dose, sp), dose, sp))
    )  # fmt: skip
    sp = h.Spec(d0=FIRST_D)
    ak = f"As-known rows only (d {h.qs(FIRST_D)}-2024Q3)"
    cells.append((ak, *h.fit(h.base_rows(e, dose, sp), dose, sp)))
    dl = h.demean({c: h.dose_fixed(logs(vint[c][h.LATEST]), 0, h.LAST_D) for c in h.MARKETS})
    cells.append(
        ("Latest-vintage dose (2025-11-30), L = d - 2", *h.fit(h.base_rows(e, dl, spec), dl, spec))
    )
    el = excess(h.load_rets(1)[0])
    cells.append(("Local-currency returns", *h.fit(h.base_rows(el, dose, spec), dose, spec)))
    eu = h.usd_excess(rets, rf)
    cells.append(
        ("USD excess over US bill (not relative)", *h.fit(h.base_rows(eu, dose, spec), dose, spec))
    )
    cells.append(("No controls", *h.fit(rows, dose, replace(spec, controls=False))))
    cells.append(("No market dummies (constant)", *h.fit(rows, dose, replace(spec, dummies=False))))
    for a, z in ((h.ROW_FIRST, h.HALF - 1), (h.HALF, h.ROW_LAST)):
        sp = h.Spec(d0=a, d1=z)
        cells.append((f"d {h.qs(a)}-{h.qs(z)}", *h.fit(h.base_rows(e, dose, sp), dose, sp)))
    fb, ft, fq = h.fama_macbeth(rows, dose)
    lines += ["## Shown cells (not gating)", ""]
    lines += ["| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {h.fmt(bb, 3)} | {h.fmt(tt)} | {nn} |")
    lines.append(
        f"| Fama-MacBeth (quarterly slope, constant only, NW 4; n = quarters) | {h.fmt(fb, 3)} | "
        f"{h.fmt(ft)} | {fq} |"
    )
    lines.append("")
    if ok:
        lines += ["## Drop one (pass only)", "", "| Dropped | b | t |", "|---|---:|---:|"]
        for c in h.MARKETS:
            bb, tt, _ = h.fit([r for r in rows if r[0] != c], dose, spec)
            lines.append(f"| {c} | {h.fmt(bb, 3)} | {h.fmt(tt)} |")
        for yr in range(h.ROW_FIRST // 4, h.ROW_LAST // 4 + 1):
            bb, tt, _ = h.fit([r for r in rows if r[1] // 4 != yr], dose, spec)
            lines.append(f"| year {yr} | {h.fmt(bb, 3)} | {h.fmt(tt)} |")
        lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "house-price.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(
        f"outcome months {ym(h.qend_month(h.ROW_FIRST) + 1)} .. {ym(h.qend_month(h.ROW_LAST) + 12)}"
    )


if __name__ == "__main__":
    main()
