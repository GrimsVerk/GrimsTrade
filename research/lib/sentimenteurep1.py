# ruff: noqa: E501
"""Lane sentiment-eu-rep-1: R114, the mandatory replication of W114 (sentiment-eu-1, SE1) on the
EC consumer-survey countries W114 and Schmeling (2009) did not use (card:
research/cards/sentiment-eu-rep-1.md, pushed before any number of the test).

W114's design, frozen (research/cards/sentiment-eu-1.md, research/lib/sentimenteu1.py): dose =
pre-2019 EC consumer confidence (Q2 + Q4 - Q7 + Q11) / 4, seasonally adjusted balances; outcome =
mean monthly market return over m+1 .. m+k, k = 12; controls as known at the end of m; every
right-hand-side variable z-scored within country; country dummies; pooled OLS, Driscoll-Kraay t by
month, k lags; earlier-dose calendars s = 25..103; shared-phase joint null (#284); rule (b) on the
cross-country means. Deviations, all fixed on the card: returns from JKP (USD, over the US bill;
French has no file for these countries), four controls (no dividend yield: JKP has no price-only
return), short rate = own 3-month rate before euro entry, the euro area's from entry.

Only cached files are read; no network. Inputs (all open):
  <cache>/sentiment-eu-1/2026-12-08/ecfin/consumer_total_sa_nace2.zip    (DG ECFIN, CC BY 4.0)
  <cache>/inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip
  <cache>/sentiment-eu-rep-1/2026-12-08/eurostat/...                     (Eurostat, CC BY 4.0)
  <cache>/sentiment-eu-1/2026-12-08/eurostat/irt_st_m/EA.csv             (euro-area 3-month rate)
  <cache>/data-wide-3/jkp/2026-12-08/all_countries_mkt_monthly_vw_cap.zip (JKP, CC BY-NC 4.0)

    uv run python -I research/lib/sentimenteurep1.py cover   # coverage only (spans, counts)
    DRY=1 uv run python -I research/lib/sentimenteurep1.py   # dry run: no fit of y on the dose
    uv run python -I research/lib/sentimenteurep1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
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

import sentimenteu1 as s1  # noqa: E402
from sentimenteu1 import Mon, Row, m_label, mi  # noqa: E402
from snaps import DW3_JKP_PIN  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

# (EC code, JKP location, euro-entry month or None) in the card's order
COUNTRIES: tuple[tuple[str, str, int | None], ...] = (
    ("BG", "bgr", None), ("CY", "cyp", mi(2008, 1)), ("CZ", "cze", None),
    ("EE", "est", mi(2011, 1)), ("EL", "grc", mi(2001, 1)), ("HR", "hrv", mi(2023, 1)),
    ("HU", "hun", None), ("LT", "ltu", mi(2015, 1)), ("LU", "lux", mi(1999, 1)),
    ("LV", "lva", mi(2014, 1)), ("MT", "mlt", mi(2008, 1)), ("PL", "pol", None),
    ("PT", "prt", mi(1999, 1)), ("RO", "rou", None), ("RS", "srb", None),
    ("SI", "svn", mi(2007, 1)), ("SK", "svk", mi(2009, 1)), ("TR", "tur", None),
)  # fmt: skip
CODES = tuple(c for c, _, _ in COUNTRIES)
# W114's 11 primary countries and their JKP locations (bridge cell only)
W114_JKP = {"AT": "aut", "BE": "bel", "DK": "dnk", "FI": "fin", "FR": "fra", "DE": "deu",
            "IE": "irl", "IT": "ita", "NL": "nld", "ES": "esp", "SE": "swe"}  # fmt: skip

CTRL = ("infl", "ipg", "term", "str")  # W114's five minus the dividend yield
FILLED: dict[str, tuple[int, int]] = {"RO": (mi(2020, 4), mi(2023, 4))}
MIN_STOCKS = 5
GATE_FROM = s1.GATE_FROM  # 2006-01
RET_END = s1.RET_END  # 2025-12
EARLY = (mi(1985, 1), mi(2005, 12))
SHIFTS = s1.SHIFTS
N_S = 1000
SEED = 8114
SIGN = -1
# fixed on the card from coverage: the candidates with at least one gate month with all four controls (RS, TR: no 10-year yield)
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
    "TR",
)  # median n_stocks >= 30


# ------------------------------------------------------------------ pure helpers


def parse_jkp(lines: Sequence[str], min_stocks: int) -> dict[str, Mon]:
    """JKP `mkt` monthly csv -> {location: {month: 100 x ret}}; months with fewer than
    `min_stocks` stocks (n_stocks) or an empty ret dropped."""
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
    """Own 3-month rate before euro entry, the euro area's from the entry month (EA from 1999-01)."""
    out = {m: v for m, v in own.items() if euro_from is None or m < euro_from}
    if euro_from is not None:
        out.update({m: v for m, v in ea.items() if m >= max(euro_from, s1.EURO_FROM)})
    return out


def controls4(m: int, hicp: Mon, ip: Mon, lt: Mon, st: Mon) -> dict[str, float] | None:
    """W114's Psi without the dividend yield, as known at the end of m: infl = HICP annual rate of
    m-1; ipg = 100 (IP(m-2)/IP(m-14) - 1); term = 10y(m) - 3m(m); str = 3m(m) - mean 3m(m-6..m-1)."""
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


def drop_filled(d: Mon, cc: str) -> Mon:
    if cc not in FILLED:
        return dict(d)
    a, b = FILLED[cc]
    return {m: v for m, v in d.items() if not a <= m <= b}


def lags_for(k: int) -> int:
    return s1.lags_for(k)


# ------------------------------------------------------------------ inputs (cache)


class Inputs:  # pragma: no cover - needs the cache
    def __init__(self) -> None:
        root = s1.cache_root()
        z = zipfile.ZipFile(root / "sentiment-eu-1/2026-12-08/ecfin/consumer_total_sa_nace2.zip")
        cons = s1.read_xlsx_sheet(z.read(z.namelist()[0]), "CONSUMER MONTHLY")
        zm = zipfile.ZipFile(
            root / "inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip"
        )
        main = s1.read_xlsx_sheet(zm.read("main_indicators_nace2.xlsx"), "MONTHLY")
        self.raw_dose: dict[str, Mon] = {}
        self.pub_dose: dict[str, Mon] = {}
        for cc in CODES:
            q = [cons.get(f"CONS.{cc}.TOT.{n}.BS.M", {}) for n in (2, 4, 7, 11)]
            self.raw_dose[cc] = s1.old_cci(*q)
            self.pub_dose[cc] = main.get(f"{cc}.CONS", {})
        self.dose = {c: drop_filled(d, c) for c, d in self.raw_dose.items()}
        self.pub = {c: drop_filled(d, c) for c, d in self.pub_dose.items()}
        # post hoc (lead's request after the run, W117 sibling): published SA industry confidence
        self.indu: dict[str, Mon] = {cc: main.get(f"{cc}.INDU", {}) for cc in CODES}
        zj = zipfile.ZipFile(root / DW3_JKP_PIN / "all_countries_mkt_monthly_vw_cap.zip")
        lines = zj.read(zj.namelist()[0]).decode().splitlines()
        jk = parse_jkp(lines, MIN_STOCKS)
        jk0 = parse_jkp(lines, 0)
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

        self.series: dict[str, dict[str, Mon]] = {}
        self.ctrl: dict[str, dict[int, dict[str, float]]] = {}
        for cc, _, eur in COUNTRIES:
            hicp, ip, lt = one("prc_hicp_manr", cc), one("sts_inpr_m", cc), one("irt_lt_mcby_m", cc)
            own = one("irt_st_m", cc)
            st = splice_rate(own, ea, eur)
            self.series[cc] = {"hicp": hicp, "ip": ip, "lt": lt, "st_own": own, "st": st}
            cm: dict[int, dict[str, float]] = {}
            for m in range(EARLY[0], RET_END + 1):
                c = controls4(m, hicp, ip, lt, st)
                if c is not None:
                    cm[m] = c
            self.ctrl[cc] = cm
        self._w114: s1.Inputs | None = None

    def w114(self) -> s1.Inputs:
        if self._w114 is None:
            self._w114 = s1.Inputs()
        return self._w114


def gate_rows(
    inp: Inputs, k: int = 12, shift: int = 0, **kw: object
) -> list[Row]:  # pragma: no cover
    doses = kw.get("doses", inp.dose)
    rets = kw.get("rets", inp.ret)
    ctrls = kw.get("ctrls", inp.ctrl)
    countries = kw.get("countries", PRIMARY)
    lo = int(kw.get("lo", GATE_FROM))  # type: ignore[call-overload]
    hi = int(kw.get("hi", RET_END))  # type: ignore[call-overload]
    return s1.make_rows(doses, rets, ctrls, k, lo, hi, countries, shift)  # type: ignore[arg-type]


def coverage() -> str:  # pragma: no cover - needs the cache
    inp = Inputs()
    out = [
        "| Country | dose (Q2, Q4, Q7, Q11) | JKP mkt (n_stocks >= 5) | HICP | IP | 10y | 3m own | 3m spliced | gate months 2006-01..2024-12 with all four controls |",
        "|---|---|---|---|---|---|---|---|---:|",
    ]
    for cc, _, _ in COUNTRIES:
        s = inp.series[cc]
        n = sum(1 for m in range(GATE_FROM, mi(2024, 12) + 1) if m in inp.ctrl[cc])
        out.append(
            f"| {cc} | {s1.span(inp.raw_dose[cc])} | {s1.span(inp.ret[cc])} | {s1.span(s['hicp'])} | "
            f"{s1.span(s['ip'])} | {s1.span(s['lt'])} | {s1.span(s['st_own'])} | {s1.span(s['st'])} | {n} |"
        )
    return "\n".join(out)


# ------------------------------------------------------------------ statistics


def fit(rows: Sequence[Row], ctrl: Sequence[str], lags: int) -> tuple[float, float, int]:
    return s1.fit(rows, ctrl, lags)


def s_null(
    dose: Mapping[str, Mon], rows: Sequence[Row], k: int, draws: int = N_S, seed: int = SEED
) -> np.ndarray:  # pragma: no cover
    """W114's shared-phase joint null (paneldksize1.shared_phase, demeaned=False, gate months,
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
        out[s] = dk_fit(xx, y, p, lags_for(k), 0)[1]
    return out


def dry(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6
    from gatepower import n_eff

    out = ["## Dry run (no fit of y on the dose)", ""]
    rows = gate_rows(inp)
    out.append(f"Primary rows (k = 12): {len(rows)}; months {m_label(min(r[1] for r in rows))} .. "
               f"{m_label(max(r[1] for r in rows))}; countries {len({r[0] for r in rows})}")  # fmt: skip
    out += [
        "",
        "| Country | rows | first | last | dose acf1 (gate rows) | dose SD |",
        "|---|---:|---|---|---:|---:|",
    ]
    for c in PRIMARY:
        rc = [r for r in rows if r[0] == c]
        if not rc:
            out.append(f"| {c} | 0 | - | - | - | - |")
            continue
        d = {r[1]: r[3] for r in rc}
        out.append(f"| {c} | {len(rc)} | {m_label(rc[0][1])} | {m_label(rc[-1][1])} | "
                   f"{s1.acf1(d):.3f} | {np.std(list(d.values()), ddof=1):.2f} |")  # fmt: skip
    ycol = [d for d in ({r[1]: r[2] for r in rows if r[0] == c} for c in PRIMARY) if d]
    dcol = [d for d in ({r[1]: r[3] for r in rows if r[0] == c} for c in PRIMARY) if d]
    dates, xs, ys = s1.mean_series(rows)
    pr_y, pr_d = s1.participation(ycol), s1.participation(dcol)
    ny = len(dates) / 12
    out += ["", f"Participation ratio (effective countries): outcome y_12 {pr_y:.2f}, dose {pr_d:.2f} "
            f"(of {len(ycol)}); non-overlapping 12-month windows {ny:.1f}; **effective N about "
            f"{ny:.0f} x {pr_y:.1f} = {ny * pr_y:.0f} country-years** (W114: 27); n_eff of the mean dose "
            f"(months) {n_eff(np.array(xs)):.1f}; acf1 of the mean dose {s1.acf1(dict(enumerate(xs))):.3f}"]  # fmt: skip
    x, _, _ = s1.design(rows, CTRL)
    cc = [float(np.corrcoef(x[:, 0], x[:, 1 + j])[0, 1]) for j in range(len(CTRL))]
    out.append(
        "corr(z dose, z control) on gate rows: "
        + ", ".join(f"{n} {v:+.2f}" for n, v in zip(CTRL, cc, strict=True))
    )
    ncal = [len(gate_rows(inp, shift=s)) for s in SHIFTS]
    out.append(
        f"Rows per earlier-dose calendar (s = 25..103): min {min(ncal)}, median {int(np.median(ncal))}, max {max(ncal)}"
    )
    sd_y = float(np.std([r[2] for r in rows], ddof=1))
    out.append(f"SD of y_12 on gate rows (% a month): {sd_y:.2f}")
    sc = g6.regime_step_check(xs, ys, dates, SIGN, "monthly", 12)
    out += [
        "",
        "Rule (b) on the cross-country means (sq_both unknown in the dry run): "
        + g6.step_check_text(sc),
    ]
    return "\n".join(out)


def cell_line(name: str, b: float, t: float, n: int) -> str:
    return f"| {name} | {s1.f2(b)} | {s1.f2(2 * b)} | {s1.f2(t)} | {n} |"


def run(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6

    out = ["## The run", ""]
    rows = gate_rows(inp)
    b, t, n = fit(rows, CTRL, 12)
    cal = [fit(gate_rows(inp, shift=s), CTRL, 12)[1] for s in SHIFTS]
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
    verdict = "PASS (kill-only): W114 replicated once" if (sq and c5) else "FAIL: W114 killed"
    calnp = np.array(cal)
    out += [
        f"Primary (k = 12, {len({r[0] for r in rows})} countries, four controls, dummies, DK 12 lags): **b {b:+.3f} % a month per SD "
        f"(2-SD units {2 * b:+.3f}; W114 -0.440 per SD), t {t:+.2f}, {n} rows**.",
        f"Earlier-dose calendars s = 25..103: rank of t {rk} of 41 (most negative = 1); median {np.median(calnp):+.2f}, "
        f"5% {np.quantile(calnp, 0.05):+.2f}, 95% {np.quantile(calnp, 0.95):+.2f}.",
        f"Shared-phase joint S null (1,000, seed {SEED}): percentile of t {pct:.1f}%; 5% quantile {q05:+.2f}; "
        f"95% |t| {q95a:.2f}; P(|t| >= 2) {np.mean(np.abs(sn) >= 2):.3f}; median {np.median(sn):+.2f}.",
        g6.step_check_text(sc),
        "",
        f"Conditions: 1 b < 0 {c1}; 2 t <= -2 {c2}; 3 rank <= 2 {c3}; 4 S null {c4}; 5 rule (b) not killing {c5}.",
        f"**Verdict R114: {verdict}.**",
        "",
        "### Shown cells (not gating)",
        "",
        "| Cell | b per SD | b per 2 SD | DK t | rows |",
        "|---|---:|---:|---:|---:|",
    ]
    for k in (1, 6, 24):
        out.append(cell_line(f"1: k = {k}", *fit(gate_rows(inp, k=k), CTRL, lags_for(k))))
    out.append(
        cell_line(
            "2: no controls, all 18 countries",
            *fit(gate_rows(inp, ctrls=None, countries=CODES), (), 12),
        )
    )
    out.append(
        cell_line(
            "3: published CONS (post-2019 definition)",
            *fit(gate_rows(inp, doses=inp.pub), CTRL, 12),
        )
    )
    out.append(
        cell_line("4: filled months kept (RO)", *fit(gate_rows(inp, doses=inp.raw_dose), CTRL, 12))
    )
    for k in (1, 6, 12, 24):
        out.append(cell_line(f"5a: earlier years (m + k <= 2005-12), no controls, 18 countries, k = {k}",
                             *fit(gate_rows(inp, k=k, ctrls=None, countries=CODES, lo=EARLY[0], hi=EARLY[1]), (), lags_for(k))))  # fmt: skip
    for k in (1, 6, 12, 24):
        out.append(cell_line(f"5b: earlier years, all four controls where present, k = {k}",
                             *fit(gate_rows(inp, k=k, countries=CODES, lo=EARLY[0], hi=EARLY[1]), CTRL, lags_for(k))))  # fmt: skip
    for lab, (a, z) in (("7: without 2008-01..2009-12", (mi(2008, 1), mi(2009, 12))),
                        ("7: without 2020-01..2021-12", (mi(2020, 1), mi(2021, 12)))):  # fmt: skip
        out.append(cell_line(lab, *fit([r for r in rows if not a <= r[1] <= z], CTRL, 12)))
    out.append(
        cell_line("8: rows from 2009-01", *fit([r for r in rows if r[1] >= mi(2009, 1)], CTRL, 12))
    )
    lg = tuple(c for c in PRIMARY if c in LARGE)
    out.append(
        cell_line(
            f"9: larger markets only ({', '.join(lg)})",
            *fit(gate_rows(inp, countries=lg), CTRL, 12),
        )
    )
    out.append(
        cell_line("10: no minimum stock count", *fit(gate_rows(inp, rets=inp.ret_all), CTRL, 12))
    )
    w = inp.w114()
    w_rows = s1.gate_rows(w)
    out.append(
        cell_line(
            "11a: bridge, W114's rows, French local, W114's five controls (W114's primary)",
            *fit(w_rows, s1.CTRL, 12),
        )
    )
    out.append(
        cell_line(
            "11b: bridge, W114's rows, French local, four controls (no dividend yield)",
            *fit(w_rows, CTRL, 12),
        )
    )
    w_j = s1.gate_rows(w, rets=inp.ret)
    out.append(
        cell_line("11c: bridge, W114's countries, JKP USD, four controls", *fit(w_j, CTRL, 12))
    )
    out += ["", "Cell 6, each country alone (k = 12, four controls, constant, NW 12 lags):", "",
            "| Country | b per SD | t | rows | STEP | FLAG |", "|---|---:|---:|---:|---|---|"]  # fmt: skip
    neg = 0
    nc = 0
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


def posthoc_indu(inp: Inputs) -> str:  # pragma: no cover
    """POST HOC, not carded, never gating: the EC industry confidence indicator (published SA
    (Q2 - Q4 + Q5) / 3, as W117 / ec-industry-1) as the dose, through R114's full machinery
    (same rows rule, controls, calendars, joint null with seed 8114, rule (b)), on R114's 16."""
    import gatenull6 as g6

    rows = gate_rows(inp, doses=inp.indu)
    b, t, n = fit(rows, CTRL, 12)
    cal = [fit(gate_rows(inp, doses=inp.indu, shift=s), CTRL, 12)[1] for s in SHIFTS]
    rk = s1.neg_rank(t, cal)
    sn = s_null(inp.indu, rows, 12)
    q05, q95a = float(np.quantile(sn, 0.05)), float(np.quantile(np.abs(sn), 0.95))
    pct = float(np.mean(sn <= t)) * 100
    dates, xs, ys = s1.mean_series(rows)
    c1, c2, c3, c4 = b < 0, t <= -2, rk <= 2, (t < q05 and abs(t) > q95a)
    sc = g6.regime_step_check(xs, ys, dates, SIGN, "monthly", 12, sq_both=c1 and c2 and c3 and c4)
    c5 = sc.verdict != g6.B_KILLS
    out = [
        "## POST HOC shown cell (not carded, not gating, no verdict): EC industry confidence as the dose",
        "",
        "Added after the one real run at the lead's request (sibling gate W117, ec-industry-1, passed",
        "kill-only on W114's 11 countries). R114's card was already pushed and is unchanged; this cell",
        "decides nothing.",
        "",
        f"Rows {n}, countries {len({r[0] for r in rows})}; b {b:+.3f} % a month per SD, DK t {t:+.2f}; "
        f"rank of t {rk} of 41 (calendar median {np.median(cal):+.2f}); joint null percentile {pct:.1f}% "
        f"(5% quantile {q05:+.2f}, 95% |t| {q95a:.2f}); {g6.step_check_text(sc)}",
        f"Would-be conditions under W114's rule (for reading only): 1 {c1}; 2 {c2}; 3 {c3}; 4 {c4}; 5 {c5}.",
        "",
        "| Cell | b per SD | b per 2 SD | DK t | rows |",
        "|---|---:|---:|---:|---:|",
    ]
    for k in (1, 6, 24):
        out.append(
            cell_line(
                f"industry, k = {k}", *fit(gate_rows(inp, doses=inp.indu, k=k), CTRL, lags_for(k))
            )
        )
    out.append(
        cell_line(
            "industry, no controls, all 18",
            *fit(gate_rows(inp, doses=inp.indu, ctrls=None, countries=CODES), (), 12),
        )
    )
    neg = sum(
        1
        for c in PRIMARY
        if (rc := [r for r in rows if r[0] == c]) and len(rc) >= 36 and fit(rc, CTRL, 12)[0] < 0
    )
    nc = sum(1 for c in PRIMARY if len([r for r in rows if r[0] == c]) >= 36)
    out.append(f"\nCountries with b < 0 (each alone, >= 36 rows): {neg} of {nc}.")
    return "\n".join(out)


def main() -> None:  # pragma: no cover
    inp = Inputs()
    text = dry(inp)
    print(text)
    if DRY:
        (RESULTS / "sentiment-eu-rep-1-dry.md").write_text(
            "# sentiment-eu-rep-1: dry run (R114)\n\nCard: `research/cards/sentiment-eu-rep-1.md`. "
            "Code: `research/lib/sentimenteurep1.py`. Statistics only; no data rows.\n\n"
            + text
            + "\n"
        )
        return
    res = run(inp)
    print(res)
    (RESULTS / "sentiment-eu-rep-1.md").write_text(
        "# sentiment-eu-rep-1: results (R114, replication of W114 on new EC countries)\n\n"
        "Card: `research/cards/sentiment-eu-rep-1.md`. Code: `research/lib/sentimenteurep1.py`. "
        "Statistics only; no data rows.\n\n" + text + "\n\n" + res + "\n"
    )


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:] == ["cover"]:
        print(coverage())
    elif sys.argv[1:] == ["posthoc-indu"]:
        txt = posthoc_indu(Inputs())
        print(txt)
        (RESULTS / "sentiment-eu-rep-1-posthoc-indu.md").write_text(
            "# sentiment-eu-rep-1: POST HOC industry-confidence cell (not gating)\n\n"
            "Code: `research/lib/sentimenteurep1.py posthoc-indu`. Statistics only.\n\n"
            + txt
            + "\n"
        )
    else:
        main()
