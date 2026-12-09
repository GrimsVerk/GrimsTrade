"""invest-rate-xc-1: the one real run of IX1 (card research/cards/invest-rate-xc-1.md).

Called by `investratexc1.py run`. Writes statistics only (JST R6, CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

import gatepower as gp
import investratexc1 as ix
import jstgates1 as jg
import numpy as np

Panel = ix.Panel


def cpi_real(eq: Panel, cpi: Panel) -> Panel:
    """ln(1 + eq_tr(T)) - ln(cpi(T) / cpi(T-1))."""
    out: Panel = {}
    for i, s in eq.items():
        c = cpi.get(i, {})
        out[i] = {
            t: math.log1p(v) - math.log(c[t] / c[t - 1])
            for t, v in s.items()
            if t in c and t - 1 in c and c[t] > 0 and c[t - 1] > 0
        }
    return out


def level_dose(iy: Panel, hy: Mapping[str, frozenset[int]]) -> Panel:
    return {
        i: {t: 100.0 * v for t, v in s.items() if not jg.dropped(i, t, hy.get(i, frozenset()))}
        for i, s in iy.items()
    }


def per_country(rows: Sequence[ix.Row]) -> tuple[int, int]:
    """(countries with b < 0, countries fitted): OLS on constant + controls, NW 2 lags."""
    neg = n = 0
    for c in sorted({r[0] for r in rows}):
        rs = [r for r in rows if r[0] == c]
        if len(rs) < 20:
            continue
        x = np.column_stack(
            [[r[3] for r in rs], *[[r[4][k] for r in rs] for k in ix.CTRL], np.ones(len(rs))]
        )
        b, _ = gp.dk_fit(x, np.array([r[2] for r in rs]), np.array([r[1] for r in rs]), 2, 0)
        n += 1
        neg += b < 0
    return neg, n


def fmt(f: ix.Fit) -> str:
    return f"b {f.b:+.5f}, t {f.t:+.2f}, rows {f.n}, years {f.years}"


def run(jst: Mapping[str, Panel]) -> str:  # pragma: no cover - needs the cache
    hy = ix.hyper(jst["cpi"])
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    dp = jst["eq_dp"]
    d = ix.doses(jst, hy)
    cs = ix.countries(jst)
    ks = ix.keys(cs, y, d, dp, hy)
    rows = ix.rows_of(ks, y, d, dp)
    f = ix.fit(rows)
    sd = float(np.std([r[3] for r in rows]))

    # earlier-dose calendars
    cal = []
    for k in ix.SHIFTS:
        rk = ix.rows_of(ks, y, d, dp, shift=k)
        cal.append((k, ix.fit(rk)))
    cal_t = [c.t for _, c in cal]
    r_cal = ix.rank_low(f.t, cal_t)
    ct = np.array([t for t in cal_t if not math.isnan(t)])

    # #284 shared-phase joint null
    sur = ix.surrogates(rows, ix.N_SURR)
    st = ix.fit_many(rows, sur)
    st = st[~np.isnan(st)]
    q05 = float(np.quantile(st, 0.05))
    aq95 = float(np.quantile(np.abs(st), 0.95))
    pct = float((st <= f.t).mean() * 100)

    h1 = ix.fit([r for r in rows if r[1] <= ix.HALF])
    h2 = ix.fit([r for r in rows if r[1] > ix.HALF])
    ns = ix.fit([r for r in rows if not jg.suspect(r[0], r[1])])
    ok, miss = ix.verdict(f, r_cal, q05, aq95, (h1, h2), ns)

    # shown cells
    cells = []
    cells.append(f"1. no controls: {fmt(ix.fit(rows, ctrl=()))}")
    cells.append(f"2. country effects only: {fmt(ix.fit(rows, fe='country'))}")
    yr = cpi_real(jst["eq_tr"], jst["cpi"])
    kr = ix.keys(cs, yr, d, dp, hy)
    cells.append(f"3. CPI-deflated real total return: {fmt(ix.fit(ix.rows_of(kr, yr, d, dp)))}")
    k1 = ix.keys(cs, y, d, dp, hy, lag=1)
    cells.append(f"4. T = t + 1 (look-ahead): {fmt(ix.fit(ix.rows_of(k1, y, d, dp, lag=1)))}")
    cells.append(f"5. without the US: {fmt(ix.fit([r for r in rows if r[0] != 'USA']))}")
    cells.append(f"6. outcome years >= 1950: {fmt(ix.fit([r for r in rows if r[1] >= 1950]))}")
    cells.append(
        "7. dose years 1946-1950 out: "
        f"{fmt(ix.fit([r for r in rows if not 1946 <= r[1] - 2 <= 1950]))}"
    )
    neg, n = per_country(rows)
    cells.append(f"8. per-country OLS (controls, NW 2): b < 0 in {neg} of {n} countries")
    lv = level_dose(jst["iy"], hy)
    kl = ix.keys(cs, y, lv, dp, hy)
    cells.append(f"9. level 100 x iy (not as known): {fmt(ix.fit(ix.rows_of(kl, y, lv, dp)))}")
    cells.append(f"10. DK 4 lags: {fmt(ix.fit(rows, lags=4))}")
    yb = jg.excess(jst["bond_tr"], jst["bill_rate"])
    kb = ix.keys(cs, yb, d, dp, hy)
    cells.append(f"11. bond excess as outcome: {fmt(ix.fit(ix.rows_of(kb, yb, d, dp)))}")
    v = np.array([r[3] for r in rows])
    lo, hi = np.quantile(v, [0.01, 0.99])
    rw = [(r[0], r[1], r[2], float(np.clip(r[3], lo, hi)), r[4]) for r in rows]
    cells.append(f"12. dose winsorised at pooled 1/99%: {fmt(ix.fit(rw))}")
    cells.append(
        f"13. b per pooled dose SD ({sd:.2f} pp of GDP): {f.b * sd:+.4f} log excess return; "
        f"halves <= {ix.HALF}: {fmt(h1)}; >= {ix.HALF + 1}: {fmt(h2)}"
    )

    per_k = ", ".join(f"{k}:{c.n}" for k, c in cal[::5])
    verdict = (
        "KILL-ONLY PASS (needs its own replication on untouched data)"
        if ok
        else "FAIL (dead): missed " + ", ".join(miss)
    )
    lines = [
        "# invest-rate-xc-1 results: IX1 (W-new, lead assigns), JST investment rate, 16 countries",
        "",
        "Card `research/cards/invest-rate-xc-1.md` (pushed before any outcome number). Statistics "
        "only; JST R6 (CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017).",
        "",
        f"- countries ({len(cs)}): {', '.join(cs)}; rows {f.n}; outcome years {f.years} "
        f"({min(r[1] for r in rows)} .. {max(r[1] for r in rows)})",
        f"- **IX1: b {f.b:+.5f} log excess return per pp of GDP ({f.b * sd:+.4f} per SD "
        f"{sd:.2f} pp), DK t {f.t:+.2f} (predicted b < 0)**",
        f"- earlier-dose calendars k 5..44: rank {r_cal} of 41 (most negative = 1); shifted t "
        f"median {np.median(ct):+.2f}, SD {ct.std():.2f}, 5-95% {np.quantile(ct, 0.05):+.2f} .. "
        f"{np.quantile(ct, 0.95):+.2f}; rows per calendar (every 5th k) {per_k}",
        f"- #284 shared-phase null ({len(st)} draws, seed {ix.SEED}): true t at percentile "
        f"{pct:.1f}; null 5% quantile of t {q05:+.2f}, 95% quantile of |t| {aq95:.2f}; null "
        f"median {np.median(st):+.2f}",
        f"- halves: <= {ix.HALF} b {h1.b:+.5f} t {h1.t:+.2f}; >= {ix.HALF + 1} b {h2.b:+.5f} "
        f"t {h2.t:+.2f}; without suspect periods b {ns.b:+.5f} t {ns.t:+.2f}",
        "- rule (b): out of scope (annual panel with year effects; card)",
        f"- **Verdict: {verdict}**",
        "",
        "## Shown cells (not gating)",
        "",
        *[f"- {c}" for c in cells],
        "",
    ]
    return "\n".join(lines)
