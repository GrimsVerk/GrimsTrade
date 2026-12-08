# ruff: noqa: E501
"""Lane ec-industry-1: gate EI1, the EC industry confidence indicator in W114's design
(card: research/cards/ec-industry-1.md, pushed before any number of the test).

Claim: a country's DG ECFIN industry confidence indicator, (Q2 - Q4 + Q5) / 3 of the seasonally
adjusted balances (order books, stocks of finished products inverted, production expectations),
predicts LOWER average raw local-currency market returns over the next 12 months; W114's design
(Schmeling 2009, out of sample) with the dose swapped. Kill-only.

Only cached files are read; no network. Inputs (all open):
  <cache>/inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip  (DG ECFIN, CC BY 4.0)
  <cache>/inputs-wide-1/2026-12-08/ecfin-bcs/all_surveys_total_nsa_nace2.zip
  and everything W114 read (sentimenteu1.load_inputs).

    DRY=1 uv run python -I research/lib/ecindustry1.py   # dry run: definition and dose checks, no fit
    uv run python -I research/lib/ecindustry1.py         # the one real run -> results/
"""

from __future__ import annotations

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

import sentimenteu1 as se  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

Mon = dict[int, float]
Row = se.Row

# only Ireland's industry survey stopped (business and consumer, restored by regression);
# Spain's stops (consumers, services, retail) did not cover industry
FILLED: dict[str, tuple[int, int]] = {"IE": (se.mi(2023, 2), se.mi(2024, 7))}
F2 = ("r12", "r1")


def indu_rebuild(q2: Mon, q4: Mon, q5: Mon) -> Mon:
    """Industry confidence (Q2 - Q4 + Q5) / 3, months with all three balances."""
    return {m: (q2[m] - q4[m] + q5[m]) / 3 for m in q2 if m in q4 and m in q5}


def drop_filled(d: Mon, cc: str) -> Mon:
    if cc not in FILLED:
        return dict(d)
    a, b = FILLED[cc]
    return {m: v for m, v in d.items() if not a <= m <= b}


def on_keys(rows: Sequence[Row], keys: set[tuple[str, int]]) -> list[Row]:
    """Rows whose (country, month) is in `keys` (calendars on exactly the primary rows)."""
    return [r for r in rows if (r[0], r[1]) in keys]


def add_ctrl(
    ctrls: Mapping[str, Mapping[int, dict[str, float]]],
    extra: Mapping[str, Mapping[int, dict[str, float]]],
) -> dict[str, dict[int, dict[str, float]]]:
    """Merge extra control values into each (country, month); months missing any extra drop."""
    out: dict[str, dict[int, dict[str, float]]] = {}
    for cc, cm in ctrls.items():
        ex = extra.get(cc, {})
        out[cc] = {m: {**c, **ex[m]} for m, c in cm.items() if m in ex}
    return out


def past_returns(r: Mon) -> dict[int, dict[str, float]]:
    """F2 controls at the end of m: r12 = sum of r over m-11..m, r1 = r(m)."""
    out: dict[int, dict[str, float]] = {}
    for m in r:
        v = [r.get(m - j) for j in range(12)]
        if all(x is not None for x in v):
            out[m] = {"r12": float(sum(v)), "r1": r[m]}  # type: ignore[arg-type]
    return out


def fit_col(rows: Sequence[Row], ctrl: Sequence[str], lags: int, col: int) -> tuple[float, float]:
    """(b, DK t) of column `col` of sentimenteu1.design (0 = dose, 1 + i = control i)."""
    from gatepower import dk_fit

    x, y, p = se.design(rows, ctrl)
    return dk_fit(x, y, p, lags, col)


def pooled_corr(rows: Sequence[Row], key: str) -> float:
    """Correlation of the within-country z dose with the within-country z of control `key`."""
    cs = [r[0] for r in rows]
    a = se.zscore_within(np.array([r[3] for r in rows], float), cs)
    b = se.zscore_within(np.array([r[4][key] for r in rows], float), cs)
    return float(np.corrcoef(a, b)[0, 1])


# ------------------------------------------------------------------ the run (cache)


class Inputs:  # pragma: no cover - needs the cache
    def __init__(self) -> None:
        self.w = se.Inputs()  # W114's inputs: returns, controls, consumer dose
        root = se.cache_root()
        zm = zipfile.ZipFile(
            root / "inputs-wide-1/2026-12-08/ecfin-bcs/main_indicators_sa_nace2.zip"
        )
        main = se.read_xlsx_sheet(zm.read("main_indicators_nace2.xlsx"), "MONTHLY")
        zn = zipfile.ZipFile(
            root / "inputs-wide-1/2026-12-08/ecfin-bcs/all_surveys_total_nsa_nace2.zip"
        )
        nsa = se.read_xlsx_sheet(zn.read("industry_total_nsa_nace2.xlsx"), "INDUSTRY MONTHLY")
        self.raw_dose: dict[str, Mon] = {c: main.get(f"{c}.INDU", {}) for c in se.CODES}
        self.dose = {c: drop_filled(d, c) for c, d in self.raw_dose.items()}
        self.nsa_cof: dict[str, Mon] = {c: nsa.get(f"INDU.{c}.TOT.COF.B.M", {}) for c in se.CODES}
        self.nsa_rebuilt: dict[str, Mon] = {
            c: indu_rebuild(*(nsa.get(f"INDU.{c}.TOT.{q}.B.M", {}) for q in (2, 4, 5)))
            for c in se.CODES
        }
        self.nsa_dose = {c: drop_filled(d, c) for c, d in self.nsa_rebuilt.items()}
        # consumer dose (W114's, its filled months dropped) as an extra control value "cci"
        cci = {c: {m: {"cci": v} for m, v in d.items()} for c, d in self.w.dose.items()}
        self.ctrl_cci = add_ctrl(self.w.ctrl, cci)
        self.ctrl_f2 = add_ctrl(self.w.ctrl, {c: past_returns(self.w.ret_l[c]) for c in se.CODES})

    @property
    def ctrl(self) -> dict[str, dict[int, dict[str, float]]]:
        return self.w.ctrl


def rows_of(
    inp: Inputs, k: int = 12, shift: int = 0, **kw: object
) -> list[Row]:  # pragma: no cover
    doses = kw.get("doses", inp.dose)
    rets = kw.get("rets", inp.w.ret_l)
    ctrls = kw.get("ctrls", inp.ctrl)
    countries = kw.get("countries", se.PRIMARY)
    lo = int(kw.get("lo", se.GATE_FROM))  # type: ignore[call-overload]
    hi = int(kw.get("hi", se.RET_END))  # type: ignore[call-overload]
    return se.make_rows(doses, rets, ctrls, k, lo, hi, countries, shift)  # type: ignore[arg-type]


class _DoseView:  # what sentimenteu1.s_null reads: .dose
    def __init__(self, dose: Mapping[str, Mon]) -> None:
        self.dose = dose


def dry(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6
    from gatepower import n_eff

    out = ["## Dry run (no fit of y on the dose)", ""]
    g0, g1 = se.GATE_FROM, se.mi(2024, 12)
    out += ["Definition check on the unadjusted file, gate months 2006-01..2024-12: (Q2 - Q4 + Q5) / 3 "
            "against the published unadjusted confidence; and corr of the published unadjusted with the "
            "published adjusted indicator; filled IE months present in the SA file", "",
            "| Country | months | max abs (rebuilt - published NSA) | corr NSA vs SA | SA months in IE fill window |",
            "|---|---:|---:|---:|---:|"]  # fmt: skip
    for c in se.CODES:
        reb, cof, sa = inp.nsa_rebuilt[c], inp.nsa_cof[c], inp.raw_dose[c]
        ks = [m for m in range(g0, g1 + 1) if m in reb and m in cof]
        mx = max((abs(reb[m] - cof[m]) for m in ks), default=math.nan)
        k2 = [m for m in range(g0, g1 + 1) if m in cof and m in sa]
        cr = (
            float(np.corrcoef([cof[m] for m in k2], [sa[m] for m in k2])[0, 1])
            if len(k2) > 2
            else math.nan
        )
        fill = sum(1 for m in sa if FILLED["IE"][0] <= m <= FILLED["IE"][1]) if c == "IE" else 0
        out.append(f"| {c} | {len(ks)} | {mx:.3f} | {cr:.3f} | {fill if c == 'IE' else '-'} |")
    rows = rows_of(inp)
    out += ["", f"Primary rows (k = 12): {len(rows)}; months {se.m_label(min(r[1] for r in rows))} .. "
            f"{se.m_label(max(r[1] for r in rows))}", "",
            "| Country | rows | dose acf1 (gate rows) | dose SD | corr(z industry, z consumer) |",
            "|---|---:|---:|---:|---:|"]  # fmt: skip
    both = rows_of(inp, ctrls=inp.ctrl_cci)
    for c in se.PRIMARY:
        rc = [r for r in rows if r[0] == c]
        d = {r[1]: r[3] for r in rc}
        bc = [r for r in both if r[0] == c]
        cr = (
            float(np.corrcoef([r[3] for r in bc], [r[4]["cci"] for r in bc])[0, 1])
            if len(bc) > 2
            else math.nan
        )
        out.append(
            f"| {c} | {len(rc)} | {se.acf1(d):.3f} | {np.std(list(d.values()), ddof=1):.2f} | {cr:+.3f} |"
        )
    out.append(f"\nPooled corr of the within-country z industry dose and z consumer (W114) dose on the "
               f"{len(both)} rows where both exist: **{pooled_corr(both, 'cci'):+.3f}**.")  # fmt: skip
    ycol = [{r[1]: r[2] for r in rows if r[0] == c} for c in se.PRIMARY]
    dcol = [{r[1]: r[3] for r in rows if r[0] == c} for c in se.PRIMARY]
    dates, xs, ys = se.mean_series(rows)
    pr_y, pr_d = se.participation(ycol), se.participation(dcol)
    ny = len(dates) / 12
    out += ["", f"Participation ratio (effective countries): outcome y_12 {pr_y:.2f}, dose {pr_d:.2f} (of "
            f"{len(ycol)}); non-overlapping 12-month windows {ny:.1f}; **effective N about {ny:.0f} x "
            f"{pr_y:.1f} = {ny * pr_y:.0f} country-years**; n_eff of the mean dose (months) "
            f"{n_eff(np.array(xs)):.1f}; acf1 of the mean dose {se.acf1(dict(enumerate(xs))):.3f}"]  # fmt: skip
    x, _, _ = se.design(rows, se.CTRL)
    cc = [float(np.corrcoef(x[:, 0], x[:, 1 + j])[0, 1]) for j in range(len(se.CTRL))]
    out.append(
        "corr(z dose, z control) on gate rows: "
        + ", ".join(f"{n} {v:+.2f}" for n, v in zip(se.CTRL, cc, strict=True))
    )
    sc = g6.regime_step_check(xs, ys, dates, se.SIGN, "monthly", 12)
    out += [
        "",
        "Rule (b) on the cross-country means (sq_both unknown in the dry run): "
        + g6.step_check_text(sc),
    ]
    return "\n".join(out)


def run(inp: Inputs) -> str:  # pragma: no cover
    import gatenull6 as g6

    cl = se.cell_line
    out = ["## The run", ""]
    rows = rows_of(inp)
    keys = {(r[0], r[1]) for r in rows}
    b, t, n = se.fit(rows, se.CTRL, 12)
    cal_rows = [on_keys(rows_of(inp, shift=s), keys) for s in se.SHIFTS]
    cal = [se.fit(r, se.CTRL, 12)[1] for r in cal_rows]
    ncal = sorted({len(r) for r in cal_rows})
    rk = se.neg_rank(t, cal)
    sn = se.s_null(_DoseView(inp.dose), rows, 12)  # type: ignore[arg-type]
    q05, q95a = float(np.quantile(sn, 0.05)), float(np.quantile(np.abs(sn), 0.95))
    pct = float(np.mean(sn <= t)) * 100
    dates, xs, ys = se.mean_series(rows)
    c1, c2, c3 = b < 0, t <= -2, rk <= 2
    c4 = t < q05 and abs(t) > q95a
    sq = c1 and c2 and c3 and c4
    sc = g6.regime_step_check(xs, ys, dates, se.SIGN, "monthly", 12, sq_both=sq)
    c5 = sc.verdict != g6.B_KILLS
    verdict = "PASS (kill-only)" if (sq and c5) else "FAIL"
    calnp = np.array(cal)
    out += [
        f"Primary (k = 12, 11 countries, five controls, dummies, DK 12 lags): **b {b:+.3f} % a month per SD "
        f"(2-SD units {2 * b:+.3f}), t {t:+.2f}, {n} rows**.",
        f"Earlier-dose calendars s = 25..103 on the primary rows (row counts {ncal}): rank of t {rk} of 41 "
        f"(most negative = 1); median {np.median(calnp):+.2f}, 5% {np.quantile(calnp, 0.05):+.2f}, "
        f"95% {np.quantile(calnp, 0.95):+.2f}.",
        f"Shared-phase joint S null (1,000, seed {se.SEED}): percentile of t {pct:.1f}%; 5% quantile {q05:+.2f}; "
        f"95% |t| {q95a:.2f}; P(|t| >= 2) {np.mean(np.abs(sn) >= 2):.3f}; median {np.median(sn):+.2f}; "
        f"SD {np.std(sn, ddof=1):.2f}.",
        g6.step_check_text(sc),
        "",
        f"Conditions: 1 b < 0 {c1}; 2 t <= -2 {c2}; 3 rank <= 2 {c3}; 4 S null {c4}; 5 rule (b) not killing {c5}.",
        f"**Verdict EI1: {verdict}.**",
        "",
        "### Shown cells (not gating)",
        "",
        "| Cell | b per SD | b per 2 SD | DK t | rows |",
        "|---|---:|---:|---:|---:|",
    ]
    for k in (1, 6, 24):
        out.append(cl(f"1: k = {k}", *se.fit(rows_of(inp, k=k), se.CTRL, se.lags_for(k))))
    out.append(
        cl(
            "2: no controls, 12 countries",
            *se.fit(rows_of(inp, ctrls=None, countries=se.CODES), (), 12),
        )
    )
    out.append(cl("3: dividend yield only, 12 countries",
                  *se.fit(rows_of(inp, ctrls=inp.w.dp_only, countries=se.CODES), ("dp",), 12)))  # fmt: skip
    both = rows_of(inp, ctrls=inp.ctrl_cci)
    ctl4 = (*se.CTRL, "cci")
    bi, ti = fit_col(both, ctl4, 12, 0)
    bc, tc = fit_col(both, ctl4, 12, 1 + len(se.CTRL))
    bc0, tc0, _ = se.fit([(r[0], r[1], r[2], r[4]["cci"], r[4]) for r in both], se.CTRL, 12)
    bi0, ti0, _ = se.fit(both, se.CTRL, 12)
    out.append(cl("4: industry, alone on the both-dose rows", bi0, ti0, len(both)))
    out.append(cl("4: consumer (W114 dose), alone on the both-dose rows", bc0, tc0, len(both)))
    out.append(cl("4: industry, both in one regression", bi, ti, len(both)))
    out.append(cl("4: consumer, both in one regression", bc, tc, len(both)))
    out.append(
        cl("5: filled IE months kept", *se.fit(rows_of(inp, doses=inp.raw_dose), se.CTRL, 12))
    )
    for k in (1, 6, 12, 24):
        out.append(cl(f"6a: 1985-2005, no controls, 12 countries, k = {k}",
                      *se.fit(rows_of(inp, k=k, ctrls=None, countries=se.CODES, lo=se.PAPER[0], hi=se.PAPER[1]), (), se.lags_for(k))))  # fmt: skip
    for k in (1, 6, 12, 24):
        out.append(cl(f"6b: 1985-2005, all controls, k = {k}",
                      *se.fit(rows_of(inp, k=k, countries=se.CODES, lo=se.PAPER[0], hi=se.PAPER[1]), se.CTRL, se.lags_for(k))))  # fmt: skip
    out.append(
        cl(
            "7: dose rebuilt from unadjusted balances",
            *se.fit(rows_of(inp, doses=inp.nsa_dose), se.CTRL, 12),
        )
    )
    for lab, (a, z) in (("9: without 2008-01..2009-12", (se.mi(2008, 1), se.mi(2009, 12))),
                        ("9: without 2020-01..2021-12", (se.mi(2020, 1), se.mi(2021, 12)))):  # fmt: skip
        out.append(cl(lab, *se.fit([r for r in rows if not a <= r[1] <= z], se.CTRL, 12)))
    out.append(cl("10: dollar returns", *se.fit(rows_of(inp, rets=inp.w.ret_d), se.CTRL, 12)))
    out.append(
        cl(
            "11: rows from 2009-01",
            *se.fit([r for r in rows if r[1] >= se.mi(2009, 1)], se.CTRL, 12),
        )
    )
    out.append(cl("12: past 12-month and 1-month local return added (F2)",
                  *se.fit(rows_of(inp, ctrls=inp.ctrl_f2), (*se.CTRL, *F2), 12)))  # fmt: skip
    out += ["", "Cell 8, each country alone (k = 12, controls, constant, NW 12 lags):", "",
            "| Country | b per SD | t | rows | STEP | FLAG |", "|---|---:|---:|---:|---|---|"]  # fmt: skip
    neg = 0
    for c in se.PRIMARY:
        rc = [r for r in rows if r[0] == c]
        bb, tt, nn = se.fit(rc, se.CTRL, 12)
        neg += bb < 0
        ds = [date(r[1] // 12, r[1] % 12 + 1, 1) for r in rc]
        s1 = g6.regime_step_check(
            [r[3] for r in rc], [r[2] for r in rc], ds, se.SIGN, "monthly", 12
        )
        out.append(
            f"| {c} | {se.f2(bb)} | {se.f2(tt)} | {nn} | {'yes' if s1.step else 'no'} | {'yes' if s1.flag else 'no'} |"
        )
    out.append(f"\nCountries with b < 0: {neg} of {len(se.PRIMARY)}.")
    return "\n".join(out)


def main() -> None:  # pragma: no cover
    inp = Inputs()
    text = dry(inp)
    print(text)
    head = ("Card: `research/cards/ec-industry-1.md`. Code: `research/lib/ecindustry1.py`. "
            "Statistics only; no data rows.\n\n")  # fmt: skip
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        (RESULTS / "ec-industry-1-dry.md").write_text(
            "# ec-industry-1: dry run (EI1)\n\n" + head + text + "\n"
        )
        return
    res = run(inp)
    print(res)
    (RESULTS / "ec-industry-1.md").write_text(
        "# ec-industry-1: results (EI1, EC industry confidence in W114's design)\n\n"
        + head
        + text
        + "\n\n"
        + res
        + "\n"
    )


if __name__ == "__main__":  # pragma: no cover
    main()
