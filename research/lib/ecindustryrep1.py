# ruff: noqa: E501
"""Lane ec-industry-rep-1: R117, the mandatory replication of W117 (ec-industry-1, EI1) on R114's
new EC survey countries (card: research/cards/ec-industry-rep-1.md, pushed before this lane's
numbers; the card says which post-hoc numbers of R114's branch were seen before it).

W117's design, frozen (research/cards/ec-industry-1.md, research/lib/ecindustry1.py): dose =
published SA DG ECFIN industry confidence (Q2 - Q4 + Q5) / 3; outcome = mean monthly market return
over m+1 .. m+k, k = 12; controls as known at the end of m; every right-hand-side variable z-scored
within country; country dummies; pooled OLS, Driscoll-Kraay t by month, k lags; earlier-dose
calendars s = 25..103; shared-phase joint null (#284); rule (b) on the cross-country means.
R114's forced deviations (research/cards/sentiment-eu-rep-1.md, PR #480): JKP USD excess returns
(floor 5 stocks), four controls (no dividend yield), own 3-month rate before euro entry and the
euro area's after, calendars on the rows where each shifted dose exists, seed 8114.

The R114 helpers below (parse_jkp, splice_rate, controls4, the Inputs loader) are copied from
R114's `research/lib/sentimenteurep1.py` (branch sentiment-eu-rep-1, not on main when this was
written) so this lane does not depend on #480's merge order.

Only cached files are read; no network. Inputs (all open):
  <cache>/inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip  (DG ECFIN, CC BY 4.0)
  <cache>/inputs-wide-1/2026-12-08/ecfin-bcs/all_surveys_total_nsa_nace2.zip
  <cache>/sentiment-eu-1/2026-12-08/ecfin/consumer_total_sa_nace2.zip
  <cache>/sentiment-eu-rep-1/2026-12-08/eurostat/...                        (Eurostat, CC BY 4.0)
  <cache>/sentiment-eu-1/2026-12-08/eurostat/irt_st_m/EA.csv
  <cache>/data-wide-3/jkp/2026-12-08/all_countries_mkt_monthly_vw_cap.zip   (JKP, CC BY-NC 4.0)

    DRY=1 uv run python -I research/lib/ecindustryrep1.py   # dry run: no fit of y on the dose
    uv run python -I research/lib/ecindustryrep1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import ecindustry1 as ei  # noqa: E402
import sentimenteu1 as s1  # noqa: E402
from sentimenteu1 import Mon, Row, m_label, mi  # noqa: E402
from snaps import DW3_JKP_PIN  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

# R114's 18 candidates: (EC code, JKP location, euro-entry month or None)
COUNTRIES: tuple[tuple[str, str, int | None], ...] = (
    ("BG", "bgr", None), ("CY", "cyp", mi(2008, 1)), ("CZ", "cze", None),
    ("EE", "est", mi(2011, 1)), ("EL", "grc", mi(2001, 1)), ("HR", "hrv", mi(2023, 1)),
    ("HU", "hun", None), ("LT", "ltu", mi(2015, 1)), ("LU", "lux", mi(1999, 1)),
    ("LV", "lva", mi(2014, 1)), ("MT", "mlt", mi(2008, 1)), ("PL", "pol", None),
    ("PT", "prt", mi(1999, 1)), ("RO", "rou", None), ("RS", "srb", None),
    ("SI", "svn", mi(2007, 1)), ("SK", "svk", mi(2009, 1)), ("TR", "tur", None),
)  # fmt: skip
CODES = tuple(c for c, _, _ in COUNTRIES)
PRIMARY: tuple[str, ...] = ("BG", "CY", "CZ", "EE", "EL", "HR", "HU", "LT", "LU", "LV", "MT", "PL", "PT", "RO", "SI", "SK")  # fmt: skip
LARGE: tuple[str, ...] = (
    "BG",
    "CY",
    "EL",
    "HR",
    "HU",
    "PL",
    "PT",
    "RO",
)  # median n_stocks >= 30 (R114)
W114_JKP = {"AT": "aut", "BE": "bel", "DK": "dnk", "FI": "fin", "FR": "fra", "DE": "deu",
            "IE": "irl", "IT": "ita", "NL": "nld", "ES": "esp", "SE": "swe"}  # fmt: skip

CTRL = ("infl", "ipg", "term", "str")
F2 = ("r12", "r1")
# industry: no filled stretch in the candidates (card); the consumer dose keeps R114's RO drop
FILLED_INDU: dict[str, tuple[int, int]] = {}
FILLED_CONS: dict[str, tuple[int, int]] = {"RO": (mi(2020, 4), mi(2023, 4))}
MIN_STOCKS = 5
GATE_FROM = s1.GATE_FROM  # 2006-01
RET_END = s1.RET_END  # 2025-12
EARLY = (mi(1985, 1), mi(2005, 12))
SHIFTS = s1.SHIFTS  # 25, 27, ..., 103
N_S = 1000
SEED = 8114  # R114's
SIGN = -1


# ------------------------------------------------------------------ pure helpers


def parse_jkp(lines: Sequence[str], min_stocks: int) -> dict[str, Mon]:
    """JKP `mkt` monthly csv -> {location: {month: 100 x ret}}; months with fewer than
    `min_stocks` stocks or an empty ret dropped (R114's)."""
    out: dict[str, Mon] = {}
    for row in csv.DictReader(lines):
        if not row["ret"] or not row["n_stocks"]:
            continue
        if float(row["n_stocks"]) < min_stocks:
            continue
        y, m = int(row["date"][:4]), int(row["date"][5:7])
        out.setdefault(row["location"], {})[mi(y, m)] = 100.0 * float(row["ret"])
    return out


def splice_rate(own: Mon, ea: Mon, euro_from: int | None) -> Mon:
    """Own 3-month rate before euro entry, the euro area's from the entry month (R114's)."""
    out = {m: v for m, v in own.items() if euro_from is None or m < euro_from}
    if euro_from is not None:
        out.update({m: v for m, v in ea.items() if m >= max(euro_from, s1.EURO_FROM)})
    return out


def controls4(m: int, hicp: Mon, ip: Mon, lt: Mon, st: Mon) -> dict[str, float] | None:
    """W114's controls without the dividend yield, as known at the end of m (R114's)."""
    need = [hicp.get(m - 1), ip.get(m - 2), ip.get(m - 14), lt.get(m), st.get(m)]
    need += [st.get(m - j) for j in range(1, 7)]
    if any(x is None for x in need):
        return None
    return {
        "infl": hicp[m - 1],
        "ipg": 100.0 * (ip[m - 2] / ip[m - 14] - 1.0),
        "term": lt[m] - st[m],
        "str": st[m] - sum(st[m - j] for j in range(1, 7)) / 6.0,
    }


def drop(d: Mon, span: tuple[int, int] | None) -> Mon:
    if span is None:
        return dict(d)
    return {m: v for m, v in d.items() if not span[0] <= m <= span[1]}


def common_keys(rows: Sequence[Row], dose: Mapping[str, Mon], smax: int) -> set[tuple[str, int]]:
    """(country, month) of `rows` on which the dose of m - smax exists (cell 16)."""
    return {(r[0], r[1]) for r in rows if (r[1] - smax) in dose.get(r[0], {})}


# ------------------------------------------------------------------ inputs (cache)


class Inputs:  # pragma: no cover - needs the cache
    def __init__(self) -> None:
        root = s1.cache_root()
        zm = zipfile.ZipFile(
            root / "inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip"
        )
        main = s1.read_xlsx_sheet(zm.read("main_indicators_nace2.xlsx"), "MONTHLY")
        zn = zipfile.ZipFile(
            root / "inputs-wide-1/2026-12-08/ecfin-bcs/all_surveys_total_nsa_nace2.zip"
        )
        nsa = s1.read_xlsx_sheet(zn.read("industry_total_nsa_nace2.xlsx"), "INDUSTRY MONTHLY")
        zc = zipfile.ZipFile(root / "sentiment-eu-1/2026-12-08/ecfin/consumer_total_sa_nace2.zip")
        cons = s1.read_xlsx_sheet(zc.read(zc.namelist()[0]), "CONSUMER MONTHLY")
        self.dose: dict[str, Mon] = {
            c: drop(main.get(f"{c}.INDU", {}), FILLED_INDU.get(c)) for c in CODES
        }
        self.nsa_cof: dict[str, Mon] = {c: nsa.get(f"INDU.{c}.TOT.COF.B.M", {}) for c in CODES}
        self.nsa_rebuilt: dict[str, Mon] = {
            c: ei.indu_rebuild(*(nsa.get(f"INDU.{c}.TOT.{q}.B.M", {}) for q in (2, 4, 5)))
            for c in CODES
        }
        self.nsa_dose = {c: drop(d, FILLED_INDU.get(c)) for c, d in self.nsa_rebuilt.items()}
        self.cons: dict[str, Mon] = {
            c: drop(
                s1.old_cci(*(cons.get(f"CONS.{c}.TOT.{n}.BS.M", {}) for n in (2, 4, 7, 11))),
                FILLED_CONS.get(c),
            )
            for c in CODES
        }
        zj = zipfile.ZipFile(root / DW3_JKP_PIN / "all_countries_mkt_monthly_vw_cap.zip")
        lines = zj.read(zj.namelist()[0]).decode().splitlines()
        jk, jk0 = parse_jkp(lines, MIN_STOCKS), parse_jkp(lines, 0)
        loc = {c: j for c, j, _ in COUNTRIES} | W114_JKP
        self.ret = {c: jk.get(j, {}) for c, j in loc.items()}
        self.ret_all = {c: jk0.get(j, {}) for c, j in loc.items()}
        es = root / "sentiment-eu-rep-1/2026-12-08/eurostat"
        ea = s1.parse_eurostat(
            (root / "sentiment-eu-1/2026-12-08/eurostat/irt_st_m/EA.csv").read_text().splitlines()
        ).get("EA", {})

        def one(ds: str, cc: str) -> Mon:
            p = es / ds / f"{cc}.csv"
            if not p.exists():
                return {}
            return s1.parse_eurostat(p.read_text().splitlines()).get(cc, {})

        self.ctrl: dict[str, dict[int, dict[str, float]]] = {}
        for cc, _, eur in COUNTRIES:
            hicp, ip, lt = one("prc_hicp_manr", cc), one("sts_inpr_m", cc), one("irt_lt_mcby_m", cc)
            st = splice_rate(one("irt_st_m", cc), ea, eur)
            cm: dict[int, dict[str, float]] = {}
            for m in range(EARLY[0], RET_END + 1):
                c = controls4(m, hicp, ip, lt, st)
                if c is not None:
                    cm[m] = c
            self.ctrl[cc] = cm
        cci = {c: {m: {"cci": v} for m, v in d.items()} for c, d in self.cons.items()}
        self.ctrl_cci = ei.add_ctrl(self.ctrl, cci)
        self.ctrl_f2 = ei.add_ctrl(self.ctrl, {c: ei.past_returns(self.ret[c]) for c in CODES})
        self._w117: ei.Inputs | None = None

    def w117(self) -> ei.Inputs:
        if self._w117 is None:
            self._w117 = ei.Inputs()
        return self._w117


def rows_of(
    inp: Inputs, k: int = 12, shift: int = 0, **kw: object
) -> list[Row]:  # pragma: no cover
    doses = kw.get("doses", inp.dose)
    rets = kw.get("rets", inp.ret)
    ctrls = kw.get("ctrls", inp.ctrl)
    countries = kw.get("countries", PRIMARY)
    lo = int(kw.get("lo", GATE_FROM))  # type: ignore[call-overload]
    hi = int(kw.get("hi", RET_END))  # type: ignore[call-overload]
    return s1.make_rows(doses, rets, ctrls, k, lo, hi, countries, shift)  # type: ignore[arg-type]


# ------------------------------------------------------------------ statistics


def fit(rows: Sequence[Row], ctrl: Sequence[str], lags: int) -> tuple[float, float, int]:
    return s1.fit(rows, ctrl, lags)


def s_null(
    dose: Mapping[str, Mon], rows: Sequence[Row], k: int, draws: int = N_S, seed: int = SEED
) -> np.ndarray:  # pragma: no cover
    """R114's shared-phase joint null (paneldksize1.shared_phase, demeaned=False, gate months,
    zero-filled where a dose is missing), refitted exactly as the true dose."""
    from gatepower import dk_fit
    from paneldksize1 import shared_phase

    m0, m1 = min(r[1] for r in rows), max(r[1] for r in rows)
    locs = sorted({r[0] for r in rows})
    g = m1 - m0 + 1
    grid = np.zeros((g, len(locs)))
    mask = np.zeros((g, len(locs)), bool)
    for j, c in enumerate(locs):
        for m in range(m0, m1 + 1):
            v = dose[c].get(m)
            if v is not None:
                grid[m - m0, j], mask[m - m0, j] = v, True
    rng = np.random.default_rng(seed)
    sur = shared_phase(rng, grid, mask, draws, demeaned=False)
    x, y, p = s1.design(rows, CTRL)
    cs = [r[0] for r in rows]
    ri = np.array([r[1] - m0 for r in rows])
    ci = np.array([locs.index(c) for c in cs])
    out = np.empty(draws)
    for s in range(draws):
        xx = x.copy()
        xx[:, 0] = s1.zscore_within(sur[ri, ci, s], cs)
        out[s] = dk_fit(xx, y, p, s1.lags_for(k), 0)[1]
    return out


def dry(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6
    from gatepower import n_eff

    out = ["## Dry run (no fit of y on the dose)", ""]
    g0, g1 = GATE_FROM, mi(2024, 12)
    out += ["Definition check on the unadjusted file, gate months: (Q2 - Q4 + Q5) / 3 against the published "
            "unadjusted confidence, and corr of published unadjusted with published adjusted", "",
            "| Country | months | max abs (rebuilt - published NSA) | corr NSA vs SA |", "|---|---:|---:|---:|"]  # fmt: skip
    for c in CODES:
        reb, cof, sa = inp.nsa_rebuilt[c], inp.nsa_cof[c], inp.dose[c]
        ks = [m for m in range(g0, g1 + 1) if m in reb and m in cof]
        mx = max((abs(reb[m] - cof[m]) for m in ks), default=math.nan)
        k2 = [m for m in range(g0, g1 + 1) if m in cof and m in sa]
        cr = (
            float(np.corrcoef([cof[m] for m in k2], [sa[m] for m in k2])[0, 1])
            if len(k2) > 2
            else math.nan
        )
        out.append(f"| {c} | {len(ks)} | {mx:.3f} | {cr:.3f} |")
    rows = rows_of(inp)
    both = rows_of(inp, ctrls=inp.ctrl_cci)
    out += ["", f"Primary rows (k = 12): {len(rows)}; months {m_label(min(r[1] for r in rows))} .. "
            f"{m_label(max(r[1] for r in rows))}; countries {len({r[0] for r in rows})}", "",
            "| Country | rows | first | last | dose acf1 (gate rows) | dose SD | corr(z industry, z consumer) |",
            "|---|---:|---|---|---:|---:|---:|"]  # fmt: skip
    for c in PRIMARY:
        rc = [r for r in rows if r[0] == c]
        if not rc:
            out.append(f"| {c} | 0 | - | - | - | - | - |")
            continue
        d = {r[1]: r[3] for r in rc}
        bc = [r for r in both if r[0] == c]
        cr = (
            float(np.corrcoef([r[3] for r in bc], [r[4]["cci"] for r in bc])[0, 1])
            if len(bc) > 2
            else math.nan
        )
        out.append(f"| {c} | {len(rc)} | {m_label(rc[0][1])} | {m_label(rc[-1][1])} | {s1.acf1(d):.3f} | "
                   f"{np.std(list(d.values()), ddof=1):.2f} | {cr:+.3f} |")  # fmt: skip
    out.append(f"\nPooled corr of the within-country z industry dose and z consumer (R114) dose on the "
               f"{len(both)} rows where both exist: **{ei.pooled_corr(both, 'cci'):+.3f}**.")  # fmt: skip
    ycol = [d for d in ({r[1]: r[2] for r in rows if r[0] == c} for c in PRIMARY) if d]
    dcol = [d for d in ({r[1]: r[3] for r in rows if r[0] == c} for c in PRIMARY) if d]
    dates, xs, ys = s1.mean_series(rows)
    pr_y, pr_d = s1.participation(ycol), s1.participation(dcol)
    ny = len(dates) / 12
    out += ["", f"Participation ratio (effective countries): outcome y_12 {pr_y:.2f}, dose {pr_d:.2f} "
            f"(of {len(ycol)}); non-overlapping 12-month windows {ny:.1f}; **effective N about "
            f"{ny:.0f} x {pr_y:.1f} = {ny * pr_y:.0f} country-years** (W117: 27; R114: 51); n_eff of the "
            f"mean dose (months) {n_eff(np.array(xs)):.1f}; acf1 of the mean dose {s1.acf1(dict(enumerate(xs))):.3f}"]  # fmt: skip
    x, _, _ = s1.design(rows, CTRL)
    cc = [float(np.corrcoef(x[:, 0], x[:, 1 + j])[0, 1]) for j in range(len(CTRL))]
    out.append(
        "corr(z dose, z control) on gate rows: "
        + ", ".join(f"{n} {v:+.2f}" for n, v in zip(CTRL, cc, strict=True))
    )
    ncal = [len(rows_of(inp, shift=s)) for s in SHIFTS]
    out.append(
        f"Rows per earlier-dose calendar (s = 25..103): min {min(ncal)}, median {int(np.median(ncal))}, max {max(ncal)}"
    )
    keys = common_keys(rows, inp.dose, max(SHIFTS))
    out.append(f"Cell 16 common rows (primary rows where the s = 103 dose exists): {len(keys)}")
    out.append(
        f"SD of y_12 on gate rows (% a month): {float(np.std([r[2] for r in rows], ddof=1)):.2f}"
    )
    sc = g6.regime_step_check(xs, ys, dates, SIGN, "monthly", 12)
    out += [
        "",
        "Rule (b) on the cross-country means (sq_both unknown in the dry run): "
        + g6.step_check_text(sc),
    ]
    return "\n".join(out)


def run(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6

    cl = s1.cell_line
    out = ["## The run", ""]
    rows = rows_of(inp)
    b, t, n = fit(rows, CTRL, 12)
    cal = [fit(rows_of(inp, shift=s), CTRL, 12)[1] for s in SHIFTS]
    rk = s1.neg_rank(t, cal)
    sn = s_null(inp.dose, rows, 12)
    q05, q95a = float(np.quantile(sn, 0.05)), float(np.quantile(np.abs(sn), 0.95))
    pct = float(np.mean(sn <= t)) * 100
    dates, xs, ys = s1.mean_series(rows)
    c1, c2, c3 = b < 0, t <= -2, rk <= 2
    c4 = t < q05 and abs(t) > q95a
    sq = c1 and c2 and c3 and c4
    sc = g6.regime_step_check(xs, ys, dates, SIGN, "monthly", 12, sq_both=sq)
    c5 = sc.verdict != g6.B_KILLS
    verdict = "PASS (kill-only): W117 replicated once" if (sq and c5) else "FAIL: W117 killed"
    calnp = np.array(cal)
    out += [
        f"Primary (k = 12, {len({r[0] for r in rows})} countries, four controls, dummies, DK 12 lags): **b {b:+.3f} % a month per SD "
        f"(2-SD units {2 * b:+.3f}; W117 -0.654 per SD), t {t:+.2f}, {n} rows**.",
        f"Earlier-dose calendars s = 25..103 (rows where each shifted dose exists): rank of t {rk} of 41 (most negative = 1); "
        f"median {np.median(calnp):+.2f}, 5% {np.quantile(calnp, 0.05):+.2f}, 95% {np.quantile(calnp, 0.95):+.2f}.",
        f"Shared-phase joint S null (1,000, seed {SEED}): percentile of t {pct:.1f}%; 5% quantile {q05:+.2f}; "
        f"95% |t| {q95a:.2f}; P(|t| >= 2) {np.mean(np.abs(sn) >= 2):.3f}; median {np.median(sn):+.2f}; SD {np.std(sn, ddof=1):.2f}.",
        g6.step_check_text(sc),
        "",
        f"Conditions: 1 b < 0 {c1}; 2 t <= -2 {c2}; 3 rank <= 2 {c3}; 4 S null {c4}; 5 rule (b) not killing {c5}.",
        f"**Verdict R117: {verdict}.**",
        "",
        "### Shown cells (not gating)",
        "",
        "| Cell | b per SD | b per 2 SD | DK t | rows |",
        "|---|---:|---:|---:|---:|",
    ]  # fmt: skip
    for k in (1, 6, 24):
        out.append(cl(f"1: k = {k}", *fit(rows_of(inp, k=k), CTRL, s1.lags_for(k))))
    out.append(
        cl(
            "2: no controls, all 18 candidates",
            *fit(rows_of(inp, ctrls=None, countries=CODES), (), 12),
        )
    )
    both = rows_of(inp, ctrls=inp.ctrl_cci)
    ctl5 = (*CTRL, "cci")
    bi, ti = ei.fit_col(both, ctl5, 12, 0)
    bc, tc = ei.fit_col(both, ctl5, 12, 1 + len(CTRL))
    bc0, tc0, _ = fit([(r[0], r[1], r[2], r[4]["cci"], r[4]) for r in both], CTRL, 12)
    bi0, ti0, _ = fit(both, CTRL, 12)
    out.append(cl("4: industry, alone on the both-dose rows", bi0, ti0, len(both)))
    out.append(cl("4: consumer (R114 dose), alone on the both-dose rows", bc0, tc0, len(both)))
    out.append(cl("4: industry, both in one regression", bi, ti, len(both)))
    out.append(cl("4: consumer, both in one regression", bc, tc, len(both)))
    for k in (1, 6, 12, 24):
        out.append(cl(f"6a: earlier years (m + k <= 2005-12), no controls, 18 candidates, k = {k}",
                      *fit(rows_of(inp, k=k, ctrls=None, countries=CODES, lo=EARLY[0], hi=EARLY[1]), (), s1.lags_for(k))))  # fmt: skip
    for k in (1, 6, 12, 24):
        out.append(cl(f"6b: earlier years, four controls where present, k = {k}",
                      *fit(rows_of(inp, k=k, countries=CODES, lo=EARLY[0], hi=EARLY[1]), CTRL, s1.lags_for(k))))  # fmt: skip
    out.append(
        cl(
            "7: dose rebuilt from unadjusted balances",
            *fit(rows_of(inp, doses=inp.nsa_dose), CTRL, 12),
        )
    )
    for lab, (a, z) in (("9: without 2008-01..2009-12", (mi(2008, 1), mi(2009, 12))),
                        ("9: without 2020-01..2021-12", (mi(2020, 1), mi(2021, 12)))):  # fmt: skip
        out.append(cl(lab, *fit([r for r in rows if not a <= r[1] <= z], CTRL, 12)))
    out.append(
        cl("11: rows from 2009-01", *fit([r for r in rows if r[1] >= mi(2009, 1)], CTRL, 12))
    )
    out.append(
        cl(
            "12: past 12-month and 1-month JKP return added (F2)",
            *fit(rows_of(inp, ctrls=inp.ctrl_f2), (*CTRL, *F2), 12),
        )
    )
    lg = tuple(c for c in PRIMARY if c in LARGE)
    out.append(
        cl(f"13: larger markets only ({', '.join(lg)})", *fit(rows_of(inp, countries=lg), CTRL, 12))
    )
    out.append(cl("14: no minimum stock count", *fit(rows_of(inp, rets=inp.ret_all), CTRL, 12)))
    w = inp.w117()
    w_rows = ei.rows_of(w)
    out.append(
        cl("15a: bridge, W117's primary (French local, five controls)", *fit(w_rows, s1.CTRL, 12))
    )
    out.append(
        cl("15b: bridge, W117's rows, four controls (no dividend yield)", *fit(w_rows, CTRL, 12))
    )
    w_j = ei.rows_of(w, rets=inp.ret)
    out.append(cl("15c: bridge, W117's 11 countries, JKP USD, four controls", *fit(w_j, CTRL, 12)))
    keys = common_keys(rows, inp.dose, max(SHIFTS))
    rc16 = ei.on_keys(rows, keys)
    b16, t16, n16 = fit(rc16, CTRL, 12)
    cal16 = [fit(ei.on_keys(rows_of(inp, shift=s), keys), CTRL, 12)[1] for s in SHIFTS]
    out.append(cl("16: common rows (s = 103 dose exists), true fit", b16, t16, n16))
    out.append(f"\nCell 16 calendars on the same {n16} rows: rank of t {s1.neg_rank(t16, cal16)} of 41; "
               f"median {np.median(cal16):+.2f}, 5% {np.quantile(cal16, 0.05):+.2f}.")  # fmt: skip
    out += ["", "Cell 8, each country alone (k = 12, four controls, constant, NW 12 lags):", "",
            "| Country | b per SD | t | rows | STEP | FLAG |", "|---|---:|---:|---:|---|---|"]  # fmt: skip
    neg = nc = 0
    for c in PRIMARY:
        rc = [r for r in rows if r[0] == c]
        if len(rc) < 36:
            out.append(f"| {c} | - | - | {len(rc)} | - | - |")
            continue
        bb, tt, nn = fit(rc, CTRL, 12)
        nc += 1
        neg += bb < 0
        ds = [date(r[1] // 12, r[1] % 12 + 1, 1) for r in rc]
        st1 = g6.regime_step_check([r[3] for r in rc], [r[2] for r in rc], ds, SIGN, "monthly", 12)
        out.append(
            f"| {c} | {s1.f2(bb)} | {s1.f2(tt)} | {nn} | {'yes' if st1.step else 'no'} | {'yes' if st1.flag else 'no'} |"
        )
    out.append(f"\nCountries with b < 0: {neg} of {nc} (countries with >= 36 rows).")
    return "\n".join(out)


def main() -> None:  # pragma: no cover
    inp = Inputs()
    text = dry(inp)
    print(text)
    head = ("Card: `research/cards/ec-industry-rep-1.md`. Code: `research/lib/ecindustryrep1.py`. "
            "Statistics only; no data rows.\n\n")  # fmt: skip
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        (RESULTS / "ec-industry-rep-1-dry.md").write_text(
            "# ec-industry-rep-1: dry run (R117)\n\n" + head + text + "\n"
        )
        return
    res = run(inp)
    print(res)
    (RESULTS / "ec-industry-rep-1.md").write_text(
        "# ec-industry-rep-1: results (R117, replication of W117 on new EC countries)\n\n"
        + head
        + text
        + "\n\n"
        + res
        + "\n"
    )


if __name__ == "__main__":  # pragma: no cover
    main()
