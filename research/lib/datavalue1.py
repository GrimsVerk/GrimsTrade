# ruff: noqa: E501  (long citation strings and table rows)
"""Lane data-value-1: how much statistical power each class of data the project lacks would buy at
the pick bar (z 4.72, research/register/BAR.md) and the mechanism bar (one-sided p < 0.10 / 135,
research/gate-null.md). Card: research/cards/data-value-1.md (pushed before this script's first run).

Pure arithmetic on the card's fixed inputs plus one small seeded simulation that checks the width
formula. No data, no prices, no network.

    uv run --with numpy python -I research/lib/datavalue1.py report   # -> results/data-value-1.*

Pure functions are tested offline in tests/test_datavalue1.py.
"""

from __future__ import annotations

import json
import math
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

RESULTS = Path(__file__).resolve().parents[1] / "results"
ND = NormalDist()
Z_PICK = 4.72  # BAR.md, N = 539 effectively independent trials, DSR 0.95
MECHANISMS = 135  # research/gate-null.md on main efbb679
Z_MECH = ND.inv_cdf(1 - 0.10 / MECHANISMS)
Z80 = ND.inv_cdf(0.80)
Z95 = ND.inv_cdf(0.95)
K = 1.08  # power-map-1: median block-bootstrap SE / iid formula
K_HI = 1.27  # its p75
HAIRCUT_TOP = 0.5  # McLean and Pontiff 2016 (58% post-publication), Harvey, Liu and Zhu 2016
HAIRCUT_LOW = 0.1  # survey-6: median 8% of the paper Sharpe kept live after fees
HAIRCUT_OOS = 0.74  # statistical-bias part only (McLean and Pontiff's 26%)
SEED = 20261207
SQ252 = math.sqrt(252.0)


# ------------------------------------------------------------------ pure pieces


def n_eff(n: float, rho: float) -> float:
    """Effective number of equally weighted, equally risky streams with pairwise correlation rho."""
    if n <= 1:
        return float(n)
    return n / (1.0 + (n - 1.0) * rho)


def portfolio_ir(s: float, n: float, rho: float) -> float:
    """Annual IR of the equal-weight book of n streams, each with annual IR s."""
    return s * math.sqrt(n_eff(n, rho))


def z_expected(ir: float, years: float, k: float = K) -> float:
    return ir * math.sqrt(years) / k


def pass_chance(z_exp: float, z_star: float) -> float:
    """Chance that the observed z clears z_star when its mean is z_exp (unit SD)."""
    return ND.cdf(z_exp - z_star)


def mde(years: float, z_star: float, power: float = 0.80, k: float = K) -> float:
    """Smallest true annual IR detected with the given power at bar z_star over `years`."""
    return (z_star + ND.inv_cdf(power)) * k / math.sqrt(years)


def ub95(years: float, k: float = K) -> float:
    """One-sided 95% upper bound on the IR when the true IR is 0 (what a null rules out)."""
    return Z95 * k / math.sqrt(years)


def pooled_years(y_a: float, y_b: float, rho_ab: float) -> float:
    """Years-equivalent information of two samples of the same rule (card formula 6)."""
    return y_a + y_b * (1.0 - rho_ab**2)


def pool_z(z_a: float, z_b: float, rho_ab: float) -> float:
    """z of two samples of one rule combined: sqrt(z_a^2 + z_b^2 (1 - rho_ab^2)), signs kept."""
    q = math.copysign(z_a**2, z_a) + math.copysign(z_b**2, z_b) * (1.0 - rho_ab**2)
    return math.copysign(math.sqrt(abs(q)), q)


def drag_consecutive(c_bps: float, bets_per_day: float, sigma_d_bps: float) -> float:
    """Annual IR lost to costs: b fully invested, non-overlapping bets a day (card formula 7)."""
    return c_bps * bets_per_day * SQ252 / sigma_d_bps


def drag_one_bet(c_bps: float, sigma_d_bps: float, h: float) -> float:
    """Annual IR lost to costs: one bet a day held for a fraction h of the session."""
    return c_bps * SQ252 / (sigma_d_bps * math.sqrt(h))


def ir_from_bet_bps(mu_bps: float, bets_per_day: float, sigma_d_bps: float) -> float:
    """Annual IR of b consecutive bets a day with mean mu_bps each (same scaling as the drag)."""
    return mu_bps * bets_per_day * SQ252 / sigma_d_bps


def implied_rho(s: float, ir_p: float, n: float) -> float:
    """Pairwise correlation implied by a per-instrument IR s and a book IR ir_p over n streams."""
    ne = (ir_p / s) ** 2
    return (n / ne - 1.0) / (n - 1.0)


def label(p_top: float, ub: float, top: float, published: float | None) -> str:
    """The card's labels at one bar (portfolio IR units)."""
    if published is None or top is None or math.isnan(top):
        return "NEITHER"
    if p_top >= 0.5 and ub < top:
        return "DECIDES"
    if p_top >= 0.05:
        return "COULD PASS"
    if ub < published:
        return "CLEANER NEGATIVES ONLY"
    return "NEITHER"


# ------------------------------------------------------------------ the class table


@dataclass
class Row:
    """One class / test of the card. `per_instrument`: published is per stream and the book IR is
    s sqrt(N_eff); otherwise published is the portfolio IR and N, rho only show the shrinkage."""

    key: str
    cls: str
    test: str
    years: float
    n: float
    rho: float
    rho_range: tuple[float, float]
    rho_src: str
    published: float | None
    pub_src: str
    drag: float = 0.0
    drag_src: str = ""
    drag_range: tuple[float, float] | None = None
    per_instrument: bool = False
    have: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


def _intraday_drags() -> dict[str, tuple[float, float, float]]:
    f1 = tuple(drag_one_bet(c, 100.0, 1 / 13) for c in (1.0, 0.5, 2.0))
    f2 = tuple(drag_consecutive(c, 13, 180.0) for c in (8.0, 5.0, 20.0))
    g1 = tuple(drag_consecutive(c, 24, 420.0) for c in (20.0, 10.0, 30.0))
    return {"F1": f1, "F2": f2, "G1": g1}  # type: ignore[dict-item]


def rows() -> list[Row]:
    d = _intraday_drags()
    f2_pub = ir_from_bet_bps(2.0, 13, 180.0)  # mid of 1-3 bps per half-hour bet
    return [
        Row("A1", "US individual stocks with delistings, 1926-2025",
            "one new cross-sectional signal, long-short", 99, 4000, 0.02, (0.01, 0.05),
            "single-stock market-residual correlation, assumed (raw 0.2-0.4, Pollet and Wilson 2010)",
            0.5, "median predictor, Chen and Zimmermann 2022", 0.05, "low turnover, Novy-Marx and Velikov 2016",
            have="sorted portfolios and factors 1926- (cannot test a new stock-level signal)"),
        Row("A2", "US individual stocks 1866-2025 (adds 1866-1925)",
            "A1's signal pooled over both eras", 99, 4000, 0.02, (0.01, 0.05), "as A1",
            0.5, "Baltussen, Van Vliet and Van Vliet 2023 (pre-1926 premia of similar size)", 0.05,
            "as A1", extra={"pool": ("A1", 60.0, 0.0)}, have="none at stock level before 1926"),
        Row("B1", "International individual stocks, about 1990-2025",
            "the same signal ex-US, 4 regions", 35, 4, 0.3, (0.2, 0.5),
            "across regions' factor returns, assumed (power-map-1 measured 0.26 for trend differences)",
            0.5, "per region; Jacobs and Mueller 2020; Jensen, Kelly and Pedersen 2023", 0.05,
            "as A1", per_instrument=True, have="index level only (41 markets)"),
        Row("B2", "US and international individual stocks", "A1 and B1 pooled", 99, 4000, 0.02,
            (0.01, 0.05), "rho_ab 0.3 between US and ex-US books (assumed)", 0.5, "as A1 / B1",
            0.05, "as A1", extra={"pool": ("B1", None, 0.3)}, have="see A1, B1"),
        Row("C1", "Broad futures 1985-2025 (60 markets, daily, roll returns)",
            "trend variant's edge over plain trend, pooled", 40, 60, 0.15, (0.10, 0.26),
            "difference series, assumed for a mixed universe (0.26 measured on stock markets, power-map-1)",
            0.2, "per market; top = power-map-1's plausible +0.10", 0.0, "inside the difference",
            per_instrument=True,
            have="monthly stock indices (41), bonds and currencies (11 economies), commodity spot indices"),
        Row("C2", "Broad futures 1985-2025", "cross-asset carry book as alpha over trend", 40, 1,
            0.0, (0.0, 0.0), "inside the published book", 1.0,
            "diversified carry, Koijen, Moskowitz, Pedersen and Vrugt 2018", 0.05, "monthly",
            have="bond and currency carry inputs for 11 economies; no commodity roll yields"),
        Row("D1", "Century-long multi-asset indices, monthly, 1900-2025",
            "trend variant over tsmom12, about 60 series pooled", 125, 60, 0.26, (0.15, 0.40),
            "measured, power-map-1", 0.2, "per series; top = power-map-1's +0.10", 0.0,
            "inside the difference", per_instrument=True,
            have="annual 16-country panel 1870-; monthly US 1926- and 13 markets 1966-"),
        Row("D2", "Century-long multi-asset indices, monthly, 1900-2025",
            "cross-asset style book (value, momentum, carry), 5 asset classes, long-short", 125, 5,
            0.1, (0.05, 0.3), "across asset-class books, assumed (Asness, Moskowitz and Pedersen 2013)",
            0.4, "per asset class, Baltussen, Swinkels and Van Vliet 2021", 0.05, "monthly",
            per_instrument=True, have="US equity style portfolios 1926- (xs-century-1: IR +0.31, z 2.75)"),
        Row("E1", "Options / implied volatility, about 1996-2025",
            "index variance-premium book as alpha over the stock book", 30, 1, 0.0, (0.0, 0.0), "-",
            0.6, "short index variance, gross; Carr and Wu 2009", 0.10, "option spreads, assumed",
            have="index implied-volatility levels and some option series"),
        Row("E2", "Options, about 1996-2025", "cross-sectional single-stock option book", 30, 1, 0.0,
            (0.0, 0.0), "inside the published book", 1.0, "Goyal and Saretto 2009, before spreads",
            0.25, "option spreads, assumed", have="none"),
        Row("F1", "Intraday bars, broad futures, about 1990-2025",
            "one half-hour bet a day per market (intraday momentum type), pooled", 35, 60, 0.2,
            (0.1, 0.4), "assumed (equity indices high, across classes low)", 1.0,
            "per market; Gao, Han, Li and Zhou 2018; Baltussen, Da, Lammers and Martens 2021",
            d["F1"][0], "c 1 bp round trip, sigma_d 100 bps, h 1/13", (d["F1"][1], d["F1"][2]),
            per_instrument=True, have="1-minute bars for some ETFs (recent years)"),
        Row("F2", "Intraday bars / ticks, US single stocks, about 1995-2025",
            "13 half-hour bets a day, cross-sectional", 30, 1000, 0.02, (0.01, 0.05), "as A1",
            f2_pub, "2 bps a half-hour bet gross (Heston, Korajczyk and Sadka 2010: 1-3 bps)",
            d["F2"][0], "c 8 bps round trip, sigma_d 180 bps, b 13", (d["F2"][1], d["F2"][2]),
            per_instrument=True, have="none at stock level"),
        Row("G1", "Crypto ticks / order book, about 2018-2025",
            "taker rule, hourly bets on 10 coins", 8, 10, 0.6, (0.5, 0.8),
            "raw coin correlation, assumed", None, "unknown", d["G1"][0],
            "c 20 bps round trip, sigma_d 420 bps, b 24", (d["G1"][1], d["G1"][2]),
            per_instrument=True, have="1-minute bars 2017- (same years; book adds only microstructure)"),
        Row("H1", "Fundamentals / estimates, US 1963-2025", "one fundamental signal, long-short", 62,
            4000, 0.02, (0.01, 0.05), "as A1", 0.5, "as A1", 0.05, "as A1",
            have="sorted portfolios on a few accounting variables"),
        Row("H2", "Fundamentals + prices, US", "one pre-specified composite, 40 walk-forward test years",
            40, 4000, 0.02, (0.01, 0.05), "as A1", 1.35,
            "value-weighted long-short out of sample, Gu, Kelly and Xiu 2020", 0.25,
            "high turnover, microcaps (Avramov, Cheng and Metzker 2023)", have="none at stock level"),
        Row("I1", "Alternative data (text, web, transactions, images), about 2013-2025",
            "one book from one new data set", 12, 1, 0.0, (0.0, 0.0), "-", 1.0,
            "assumed typical published claim (Ke, Kelly and Xiu 2019 report larger, gross)", 0.10,
            "assumed", have="some public text and event indices (data-wide-1/2)"),
    ]  # fmt: skip


def book_ir(row: Row, haircut: float, rho: float | None = None, drag: float | None = None) -> float:
    """Plausible true book IR at a haircut (portfolio units); NaN when the edge is unknown."""
    if row.published is None:
        return float("nan")
    dr = row.drag if drag is None else drag
    if row.per_instrument:
        r = row.rho if rho is None else rho
        return (haircut * row.published - dr) * math.sqrt(n_eff(row.n, r))
    return haircut * row.published - dr


def published_book(row: Row) -> float | None:
    if row.published is None:
        return None
    return row.published * (math.sqrt(n_eff(row.n, row.rho)) if row.per_instrument else 1.0)


def evaluate(row: Row, by_key: dict[str, Row], k: float = K, haircut: float = HAIRCUT_TOP,
             rho: float | None = None, drag: float | None = None) -> dict[str, Any]:  # fmt: skip
    """All card quantities for one row at one setting."""
    top = book_ir(row, haircut, rho, drag)
    low = book_ir(row, HAIRCUT_LOW * haircut / HAIRCUT_TOP, rho, drag)
    pool = row.extra.get("pool")
    low_cut = HAIRCUT_LOW * haircut / HAIRCUT_TOP
    if pool is None:
        y_eff = row.years
        z_top, z_low = z_expected(top, row.years, k), z_expected(low, row.years, k)
    else:
        other, y_b, rho_ab = pool
        if y_b is None:  # pooled with another row's sample (its own years and IR); row = sample a
            o = by_key[other]
            y_a, y_b = row.years, o.years
            a_top, a_low = top, low
            b_top, b_low = book_ir(o, haircut), book_ir(o, low_cut)
        else:  # the same book in a second era of y_b years; `other` is sample a
            a = by_key[other]
            y_a = a.years
            a_top, a_low = book_ir(a, haircut, rho, drag), book_ir(a, low_cut, rho, drag)
            b_top, b_low = top, low
        y_eff = pooled_years(y_a, y_b, rho_ab)
        z_top = pool_z(z_expected(a_top, y_a, k), z_expected(b_top, y_b, k), rho_ab)
        z_low = pool_z(z_expected(a_low, y_a, k), z_expected(b_low, y_b, k), rho_ab)
    pub = published_book(row)
    out: dict[str, Any] = {
        "key": row.key, "years_eff": y_eff, "n_eff": n_eff(row.n, row.rho if rho is None else rho),
        "top": top, "low": low, "published_book": pub, "ub95": ub95(y_eff, k),
    }  # fmt: skip
    for name, zs in (("pick", Z_PICK), ("mech", Z_MECH)):
        m80 = mde(y_eff, zs, 0.80, k)
        out[f"mde80_{name}"] = m80
        out[f"mde50_{name}"] = mde(y_eff, zs, 0.50, k)
        out[f"mde80_{name}_per_instr"] = (
            m80 / math.sqrt(out["n_eff"]) if row.per_instrument else None
        )
        if math.isnan(top):
            out[f"p_top_{name}"] = out[f"p_low_{name}"] = None
            out[f"label_{name}"] = "NEITHER"
            per = m80 / math.sqrt(out["n_eff"])
            out[f"gross_needed_{name}_per_instr"] = per + row.drag
        else:
            out[f"p_top_{name}"] = pass_chance(z_top, zs)
            out[f"p_low_{name}"] = pass_chance(z_low, zs)
            out[f"label_{name}"] = label(out[f"p_top_{name}"], out["ub95"], top, pub)
    return out


def intraday_table() -> list[dict[str, Any]]:
    """Net daily alpha needed for MDE80 at the pick bar per market, and what b bets a day cost."""
    out = []
    for market, sigma, c, years, bets in (
        ("index futures", 100.0, 1.0, 35, (1, 2, 13, 78)),
        ("liquid single stocks", 180.0, 8.0, 30, (1, 2, 13, 78)),
        ("major coins (taker)", 420.0, 20.0, 8, (1, 4, 24, 288)),
    ):
        ir = mde(years, Z_PICK)
        need = ir * sigma / SQ252
        for b in bets:
            out.append({
                "market": market, "sigma_d": sigma, "c": c, "years": years, "ir_needed": ir,
                "bets_per_day": b, "net_daily_bps": need, "cost_daily_bps": b * c,
                "gross_per_bet_bps": need / b + c, "drag_ir": drag_consecutive(c, b, sigma),
            })  # fmt: skip
    return out


def simulate(n: int = 50, rho: float = 0.1, s: float = 0.2, years: int = 40, draws: int = 4000,
             z_star: float = Z_MECH, seed: int = SEED, chunk: int = 250) -> dict[str, float]:  # fmt: skip
    """Detection rate of an equicorrelated Gaussian panel's equal-weight book against the formula."""
    rng = np.random.default_rng(seed)
    t_months = 12 * years
    mu = s / math.sqrt(12.0)  # unit monthly SD per stream
    hits = 0
    done = 0
    while done < draws:
        m = min(chunk, draws - done)
        f = rng.standard_normal((m, t_months, 1))
        e = rng.standard_normal((m, t_months, n))
        r = mu + math.sqrt(rho) * f + math.sqrt(1 - rho) * e
        book = r.mean(axis=2)
        t = book.mean(axis=1) / book.std(axis=1, ddof=1) * math.sqrt(t_months)
        hits += int((t >= z_star).sum())
        done += m
    rate = hits / draws
    formula = pass_chance(z_expected(portfolio_ir(s, n, rho), years, 1.0), z_star)
    se = math.sqrt(formula * (1 - formula) / draws)
    return {
        "rate": rate,
        "formula": formula,
        "mc_se": se,
        "ok": float(abs(rate - formula) <= 3 * se),
    }


# ------------------------------------------------------------------ report


def _f(x: Any, nd: int = 2) -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "-"
    if isinstance(x, float):
        if 0 < abs(x) < 0.001:
            return f"{x:.0e}"
        return f"{x:.{nd}f}"
    return str(x)


def _p(x: float | None) -> str:
    if x is None:
        return "-"
    if x < 0.001:
        return "<0.001"
    return f"{x:.3f}"


def build() -> dict[str, Any]:
    rs = rows()
    by_key = {r.key: r for r in rs}
    main = [evaluate(r, by_key) for r in rs]
    sens = []
    for r in rs:
        e = {"key": r.key}
        e["k127"] = evaluate(r, by_key, k=K_HI)
        e["oos074"] = evaluate(r, by_key, haircut=HAIRCUT_OOS)
        if r.per_instrument and r.rho_range[0] != r.rho_range[1]:
            e["rho_lo"] = evaluate(r, by_key, rho=r.rho_range[0])
            e["rho_hi"] = evaluate(r, by_key, rho=r.rho_range[1])
        if r.drag_range is not None:
            e["cost_lo"] = evaluate(r, by_key, drag=r.drag_range[0])
            e["cost_hi"] = evaluate(r, by_key, drag=r.drag_range[1])
        sens.append(e)
    order = sorted(
        range(len(rs)),
        key=lambda i: (-(main[i]["p_top_pick"] or 0.0), -(main[i]["p_top_mech"] or 0.0)),
    )
    return {
        "generated_utc": "deterministic (no clock read)",
        "bars": {"z_pick": Z_PICK, "z_mech": Z_MECH, "mechanisms": MECHANISMS, "k": K, "k_hi": K_HI},
        "haircuts": {"top": HAIRCUT_TOP, "low": HAIRCUT_LOW, "oos": HAIRCUT_OOS},
        "calibration_mop2012": {"s": 0.3, "ir_p": 1.2, "n": 58,
                                 "n_eff": (1.2 / 0.3) ** 2, "implied_rho": implied_rho(0.3, 1.2, 58)},
        "rows": [asdict(r) for r in rs], "main": main, "sensitivity": sens, "rank": [rs[i].key for i in order],
        "intraday": intraday_table(), "simulation": simulate(),
        "bar_by_years": [{"years": y, "mde80_pick": mde(y, Z_PICK), "mde80_mech": mde(y, Z_MECH),
                          "ub95": ub95(y)} for y in (5, 8, 10, 12, 20, 30, 40, 62, 99, 125, 159)],
    }  # fmt: skip


def render(res: dict[str, Any]) -> str:
    rs = {r["key"]: r for r in res["rows"]}
    mn = {m["key"]: m for m in res["main"]}
    b = res["bars"]
    lines = [
        "# data-value-1 results",
        "",
        "Generated by `uv run --with numpy python -I research/lib/datavalue1.py report` (card",
        "`research/cards/data-value-1.md`). Pure arithmetic on the card's inputs; no data read.",
        "",
        f"Bars: pick z {b['z_pick']:.2f}; mechanism z {b['z_mech']:.3f} (one-sided p < 0.10 / "
        f"{b['mechanisms']}); k {b['k']} (sensitivity {b['k_hi']}). Plausible top = "
        f"{res['haircuts']['top']} x published minus cost drag; low = {res['haircuts']['low']} x.",
        "",
        "## The bar against years (portfolio annual IR)",
        "",
        "| Years | MDE80 pick | MDE80 mechanism | UB95 (null rules out) |",
        "|---:|---:|---:|---:|",
    ]
    for r in res["bar_by_years"]:
        lines.append(
            f"| {r['years']} | {_f(r['mde80_pick'])} | {_f(r['mde80_mech'])} | {_f(r['ub95'])} |"
        )
    lines += [
        "",
        "## Main table (ranked by chance to pass the pick bar at the plausible top)",
        "",
        "| Rank | Row | Class: test | Y (eff) | N | rho | N_eff | Published (book) | Cost drag | "
        "Plausible top / low | MDE80 pick / mech | UB95 | P pick top / low | P mech top / low | "
        "Label pick | Label mech |",
        "|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|---:|---|---|---|---|",
    ]
    for i, key in enumerate(res["rank"], 1):
        r, m = rs[key], mn[key]
        lines.append(
            f"| {i} | {key} | {r['cls']}: {r['test']} | {_f(m['years_eff'], 0)} | {_f(float(r['n']), 0)} | "
            f"{_f(r['rho'])} | {_f(m['n_eff'], 1)} | {_f(m['published_book'])} | {_f(r['drag'])} | "
            f"{_f(m['top'])} / {_f(m['low'])} | {_f(m['mde80_pick'])} / {_f(m['mde80_mech'])} | "
            f"{_f(m['ub95'])} | {_p(m['p_top_pick'])} / {_p(m['p_low_pick'])} | "
            f"{_p(m['p_top_mech'])} / {_p(m['p_low_mech'])} | {m['label_pick']} | {m['label_mech']} |"
        )
    lines += ["", "Per-instrument MDE80 (pick bar) where the book is pooled over instruments:", ""]
    for key in res["rank"]:
        m = mn[key]
        if m["mde80_pick_per_instr"] is not None:
            extra = ""
            if m.get("gross_needed_pick_per_instr") is not None:
                extra = f"; gross needed per instrument incl. cost drag {_f(m['gross_needed_pick_per_instr'])}"
            lines.append(f"- {key}: {_f(m['mde80_pick_per_instr'])} per instrument (mechanism "
                         f"{_f(m['mde80_mech_per_instr'])}){extra}")  # fmt: skip
    lines += [
        "",
        "## Sensitivity (P pass at the plausible top: pick / mechanism)",
        "",
        "| Row | Main | k 1.27 | haircut 0.74 | rho low | rho high | cost low | cost high |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for e in res["sensitivity"]:
        m = mn[e["key"]]

        def pp(x: dict[str, Any] | None) -> str:
            if x is None:
                return "-"
            return f"{_p(x['p_top_pick'])} / {_p(x['p_top_mech'])}"

        lines.append(
            f"| {e['key']} | {pp(m)} | {pp(e['k127'])} | {pp(e['oos074'])} | {pp(e.get('rho_lo'))} | "
            f"{pp(e.get('rho_hi'))} | {pp(e.get('cost_lo'))} | {pp(e.get('cost_hi'))} |"
        )
    lines += [
        "",
        "## Many bets: what the pick bar asks per bet, and what costs take (one instrument)",
        "",
        "| Market | sigma_d (bps) | c round trip (bps) | Y | IR needed (MDE80) | Bets a day | "
        "Net alpha needed a day (bps) | Cost a day (bps) | Gross edge needed per bet (bps) | Cost drag (IR) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in res["intraday"]:
        lines.append(
            f"| {r['market']} | {r['sigma_d']:.0f} | {r['c']:.0f} | {r['years']} | {_f(r['ir_needed'])} | "
            f"{r['bets_per_day']} | {_f(r['net_daily_bps'], 1)} | {_f(float(r['cost_daily_bps']), 0)} | "
            f"{_f(r['gross_per_bet_bps'], 2)} | {_f(r['drag_ir'])} |"
        )
    c = res["calibration_mop2012"]
    s = res["simulation"]
    lines += [
        "",
        "## Checks",
        "",
        f"- Width formula calibration (Moskowitz, Ooi and Pedersen 2012, rough published figures): "
        f"per-instrument 0.3, book 1.2, N 58 -> N_eff {c['n_eff']:.0f}, implied rho {c['implied_rho']:.3f}.",
        f"- Simulation (N 50, rho 0.1, IR 0.2 per stream, 40 years monthly, 4,000 draws, seed {SEED}, "
        f"Gaussian, k 1): detection at the mechanism bar {s['rate']:.3f} against the formula "
        f"{s['formula']:.3f} (MC SE {s['mc_se']:.3f}); within 3 SE: {'yes' if s['ok'] else 'NO'}.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if argv[1:] != ["report"]:
        print(__doc__)
        return 2
    res = build()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "data-value-1.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    (RESULTS / "data-value-1.md").write_text(render(res))
    print(render(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
