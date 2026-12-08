"""Lane wide-55, gates W90 `hoard-cost` and W91 `duration-sink` (card pushed before any number:
research/cards/wide-55.md).

W90: gold's next-month return ln(G(m+2) / G(m+1)) (datahub monthly average) on the as-known real
10-year yield R(m) = H.15 RIFLGFCY10_N.B - CPI y/y (P8 vintage); controls c1, c12, v12; NW 2.
Predicted
b > 0.

W91: TLT log return from the first bar >= W+2 to the first bar >= W+30 on D(W) = the Fed's
Treasuries maturing in over 10 years (H.4.1, Wednesday level) / marketable debt held by the
public (MSPD table 1, latest month end e with e + 10 days <= W); controls rv4, rv52, c4, c52;
NW 4. Predicted b < 0.

Price helpers, ranks and screens come from `wide53.py`; the fit from `wide28.fit`.

    DRY=1 uv run python -I research/lib/wide55.py   # dose heads, rho_k, regime lines, screens
    uv run python -I research/lib/wide55.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import glob
import json
import math
import os
import re
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import macro  # noqa: E402
from snaps import DATAHUB_GOLD_PIN, FED_H41_PIN  # noqa: E402
from wide27 import null_stats  # noqa: E402
from wide28 import Spec, fit  # noqa: E402
from wide53 import Px, acf1_of, ctrl_at, end_gap, rho_k, screen_line, window, yahoo  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
LAST_DAY = date(2025, 10, 31)
N_SURR = 40
SEED90, SEED91 = 5590, 5591
SHIFTS90 = tuple(range(25, 104, 2))  # months
SHIFTS91 = tuple(range(27, 106, 2))  # weeks
GOLD_FILE = f"{DATAHUB_GOLD_PIN}/monthly.csv"
H41_ZIP = f"{FED_H41_PIN}/H41.zip"
MSPD_DIR = "fiscaldata/wide-55"
H41_LONG = "RESPPALGUMY10P_N.WW"  # Treasuries held outright, over 10 years, Wednesday level
H41_MID = "RESPPALGUMY05T10_N.WW"  # over 5 to 10 years
H41_TOT = "RESPPALGUM_N.WW"  # all Treasuries held outright

Rows = dict[int, tuple[float, dict[str, float]]]


# --- months ---


def mi(y: int, mo: int) -> int:
    return y * 12 + mo - 1


def m_end(m: int) -> date:
    y, mo = divmod(m + 1, 12)
    return date(y, mo + 1, 1) - timedelta(days=1)


def m_label(m: int) -> str:
    y, mo = divmod(m, 12)
    return f"{y}-{mo + 1:02d}"


# --- W90 inputs ---


def parse_gold(text: str, last: int = mi(2025, 10)) -> dict[int, float]:
    out: dict[int, float] = {}
    for row in csv.DictReader(text.splitlines()):
        y, mo = (int(x) for x in row["Date"].split("-"))
        if mi(y, mo) <= last:
            out[mi(y, mo)] = float(row["Price"])
    return out


def gold_rows(g: Mapping[int, float], first: int, last: int, h: int = 1) -> Rows:
    """Row m -> (ln(G(m+1+h) / G(m+1)), {c1, c12, v12})."""
    out: Rows = {}
    for m in range(first, last + 1):
        need = [m + 1, m + 1 + h, *range(m - 12, m + 1)]
        if any(k not in g for k in need):
            continue
        ch = [math.log(g[k] / g[k - 1]) for k in range(m - 11, m + 1)]
        sd = float(np.std(ch, ddof=1))
        c = {
            "c1": math.log(g[m] / g[m - 1]),
            "c12": math.log(g[m] / g[m - 12]),
            "v12": math.log(sd) if sd > 0 else math.nan,
        }
        if math.isnan(c["v12"]):
            continue
        out[m] = (math.log(g[m + 1 + h] / g[m + 1]), c)
    return out


def px_month_rows(px: Px, first: int, last: int) -> Rows:
    """Month-end decisions on a daily series: outcome from the first bar >= m_end + 1 day to the
    first bar >= m_end + 29 days (window's +7 tolerance); controls from month-end closes."""
    out: Rows = {}
    for m in range(first, last + 1):
        r = window(px, m_end(m), 1, 29)
        idx = [px.idx_le(m_end(k)) for k in range(m - 12, m + 1)]
        if r is None or any(i is None for i in idx):
            continue
        cl = [px.c[i] for i in idx if i is not None]
        ch = np.diff(np.log(cl))
        sd = float(np.std(ch, ddof=1))
        if sd <= 0:
            continue
        c = {"c1": float(ch[-1]), "c12": math.log(cl[-1] / cl[0]), "v12": math.log(sd)}
        out[m] = (float(sum(r)), c)
    return out


def real_yield_parts(first: int, last: int) -> tuple[dict[int, float], dict[int, float]]:
    """(H.15 RIFLGFCY10_N.B as known at m_end, CPI y/y of the vintage current on m_end - 1),
    percent."""
    dgs = macro.market_feature(macro.market_records("H.15 RIFLGFCY10_N.B"), macro.last_value)
    cpi = macro.vintage_feature(macro.vintage_records("BLS CUSR0000SA0"), macro.yoy)
    nom, inf = {}, {}
    for m in range(first, last + 1):
        a, b = dgs.at(m_end(m)), cpi.at(m_end(m))
        if not (math.isnan(a) or math.isnan(b)):
            nom[m], inf[m] = a, b
    return nom, inf


# --- W91 inputs ---


def wed_key(d: date) -> int:
    """Week index of a Wednesday (any day maps to the week starting Thursday before it)."""
    return (d.toordinal() - 3) // 7


def parse_h41(xml: str, names: Sequence[str]) -> dict[str, dict[date, float]]:
    out: dict[str, dict[date, float]] = {}
    for name in names:
        i = xml.index(f'SERIES_NAME="{name}"')
        j = xml.index("</kf:Series>", i)
        obs = re.findall(r'OBS_VALUE="([^"]+)" TIME_PERIOD="(\d{4}-\d{2}-\d{2})"', xml[i:j])
        out[name] = {
            date.fromisoformat(t): float(v)
            for v, t in obs
            if v not in ("", "NA") and date.fromisoformat(t) <= LAST_DAY
        }
    return out


def parse_mspd(pages: Sequence[Mapping]) -> dict[date, float]:
    """Month end -> total marketable debt held by the public (USD million)."""
    out = {}
    for p in pages:
        for r in p["data"]:
            if r["security_type_desc"] == "Total Marketable":
                d = date.fromisoformat(r["record_date"])
                if d <= LAST_DAY:
                    out[d] = float(r["debt_held_public_mil_amt"])
    return out


def share_dose(
    fed: Mapping[date, float], mspd: Mapping[date, float], lag_days: int = 10
) -> dict[date, float]:
    ends = sorted(mspd)
    out = {}
    for w, v in sorted(fed.items()):
        known = [e for e in ends if e + timedelta(days=lag_days) <= w]
        if known:
            out[w] = 100 * v / mspd[known[-1]]
    return out


def tlt_rows(px: Px, weds: Sequence[date], first: date, last: date, end: int = 30) -> Rows:
    out: Rows = {}
    for w in weds:
        if not first <= w <= last:
            continue
        r, c = window(px, w, 2, end), ctrl_at(px, w)
        if r is None or c is None:
            continue
        out[wed_key(w)] = (float(sum(r)), c)
    return out


# --- gate machinery ---


def neg_rank(t: float, others: Sequence[float]) -> int:
    """1 = most negative."""
    return 1 + sum(1 for x in others if not math.isnan(x) and x < t)


def pos_rank(t: float, others: Sequence[float]) -> int:
    return 1 + sum(1 for x in others if not math.isnan(x) and x > t)


@dataclass
class Gate:
    gid: str
    name: str
    rows: Rows
    dose: dict[int, float]
    seed: int
    shifts: tuple[int, ...]
    spec: Spec
    sign: int  # predicted sign of b
    label: Callable[[int], str]
    day: Callable[[int], date]


def run_gate(g: Gate) -> dict[str, object]:  # pragma: no cover - needs the cache
    import gatenull2

    d = g.dose
    fam = "iaaft" if end_gap(d) > 1 else "phase"
    other = "phase" if fam == "iaaft" else "iaaft"
    gating = acf1_of(d) >= 0.8
    b, t, n = fit(g.rows, d, g.spec)
    ts_shift = [fit(g.rows, d, g.spec, k)[1] for k in g.shifts]
    ts_surr = [fit(g.rows, x, g.spec)[1] for x in gatenull2.surrogate_doses(d, fam, N_SURR, g.seed)]
    ts_oth = [
        fit(g.rows, x, g.spec)[1] for x in gatenull2.surrogate_doses(d, other, N_SURR, g.seed)
    ]
    rk = pos_rank if g.sign > 0 else neg_rank
    r_shift, r_surr, r_oth = rk(t, ts_shift), rk(t, ts_surr), rk(t, ts_oth)
    ok = g.sign * b > 0 and g.sign * t >= 2 and r_shift <= 2 and (not gating or r_surr <= 2)
    sd = float(np.array([d[m] for m in g.rows if m in d]).std(ddof=1))
    return {
        "b": b, "t": t, "n": n, "fam": fam, "other": other, "gating": gating,
        "ts_shift": ts_shift, "ts_surr": ts_surr, "ts_oth": ts_oth,
        "r_shift": r_shift, "r_surr": r_surr, "r_oth": r_oth, "pass": ok, "sd": sd,
    }  # fmt: skip


def cell(g: Gate, rows: Rows | None = None, dose: Mapping[int, float] | None = None,
         spec: Spec | None = None) -> str:  # fmt: skip
    b, t, n = fit(rows if rows is not None else g.rows, dose if dose is not None else g.dose,
                  spec or g.spec)  # fmt: skip
    return f"b {b:+.4f}, t {t:+.2f}, n {n}"


def regime_lines(g: Gate, cuts: Sequence[date]) -> list[str]:  # pragma: no cover
    import gatenull6 as g6

    ms = [m for m in sorted(g.rows) if m in g.dose]
    dates = [g.day(m) for m in ms]
    x = [g.dose[m] for m in ms]
    y = [g.rows[m][0] for m in ms]
    out = []
    for i, cut in enumerate(cuts):
        rf = g6.regime_flag(dates, x, y, g.sign, cut=cut)
        line = g6.dry_run_line(g.gid, rf, g.sign)
        line = line.replace("post-2008", f"from-{cut}").replace(str(g6.CUT), str(cut))
        out.append(f"regime, cut {cut}{'' if i == 0 else ' (shown)'}: {line}")
    return out


def dose_head(g: Gate, cuts: Sequence[date], ctrls: Sequence[str]) -> list[str]:  # pragma: no cover
    d = g.dose
    full = sorted(d)
    dv = np.array([d[m] for m in full])
    acf, eg = acf1_of(d), end_gap(d)
    rows = sorted(g.rows)
    shift_ok = sum(all((m - k) in d for k in g.shifts) for m in rows)
    rd = np.array([d[m] for m in rows])
    gaps = int(sum(1 for a, b in zip(full, full[1:], strict=False) if b - a > 1))
    cv = {k: float(np.corrcoef(rd, [g.rows[m][1][k] for m in rows])[0, 1]) for k in ctrls}
    rk = {k: rho_k(d, rows, k) for k in g.shifts}
    return [
        f"dose {g.label(full[0])} .. {g.label(full[-1])}: {len(full)} periods, gaps > 1 {gaps}; "
        f"SD {dv.std(ddof=1):.4f}; on gate rows mean {rd.mean():+.4f}, SD {rd.std(ddof=1):.4f}",
        f"lag-1 acf {acf:.3f}; |end - start| / SD {eg:.2f}; surrogate family "
        f"{'iaaft' if eg > 1 else 'phase'}; gating {acf >= 0.8}",
        f"gate rows {len(rows)} ({g.label(rows[0])} .. {g.label(rows[-1])}); rows with all 40 "
        f"shifted doses defined {shift_ok}",
        ", ".join(f"corr(dose, {k}) {v:+.3f}" for k, v in cv.items()) + " on gate rows",
        "rho_k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in rk.items()),
        *regime_lines(g, cuts),
        screen_line(g.name, [d[m] for m in full]),
    ]


def result_block(g: Gate, r: Mapping[str, object]) -> list[str]:  # pragma: no cover
    sh, su, ot = (null_stats(r[k]) for k in ("ts_shift", "ts_surr", "ts_oth"))  # type: ignore[arg-type]
    side = "most positive" if g.sign > 0 else "most negative"
    return [
        f"b {r['b']:+.5f} per dose unit ({float(r['b']) * float(r['sd']):+.5f} per SD "
        f"{float(r['sd']):.4f}), NW t {float(r['t']):+.2f}, n {r['n']}",
        f"rank of t among 41 earlier-dose calendars ({side} = 1): {r['r_shift']} "
        f"(median {sh['q50']:+.2f}, SD {sh['sd']:.2f}, 5-95% {sh['q05']:+.2f} .. {sh['q95']:+.2f})",
        f"rank among 41 {r['fam']} surrogates ({'gating' if r['gating'] else 'shown'}): "
        f"{r['r_surr']} (median {su['q50']:+.2f}, SD {su['sd']:.2f})",
        f"rank among 41 {r['other']} surrogates (shown): {r['r_oth']} (median {ot['q50']:+.2f}, "
        f"SD {ot['sd']:.2f})",
        f"**{'PASS (kill-only)' if r['pass'] else 'FAIL'}**",
    ]


def main() -> None:  # pragma: no cover - needs the cache
    root = macro.cache_root()
    lines90: list[str] = []
    lines91: list[str] = []

    # ---- W90
    gold = parse_gold((root / GOLD_FILE).read_text())
    nom, inf = real_yield_parts(mi(1966, 6), mi(2025, 8))
    rdose = {m: nom[m] - inf[m] for m in nom}
    spec90 = Spec(h=1, lags=2, ctrl=("c1", "c12", "v12"), first=0, last=10**9)
    rows90 = gold_rows(gold, mi(1975, 1), mi(2025, 8))
    g90 = Gate("W90", "hoard-cost", rows90, rdose, SEED90, SHIFTS90, spec90, 1, m_label,
               lambda m: m_end(m))  # fmt: skip
    lines90 += dose_head(g90, (date(2000, 1, 1), date(2009, 1, 1)), ("c12", "v12"))

    # ---- W91
    xml = zipfile.ZipFile(root / H41_ZIP).read("H41_data.xml").decode()
    h41 = parse_h41(xml, (H41_LONG, H41_MID, H41_TOT))
    del xml
    pages = [
        json.loads(Path(p).read_text())
        for p in sorted(glob.glob(str(root / MSPD_DIR / "mspd1-p*.json")))
    ]
    mspd = parse_mspd(pages)
    dlong = {wed_key(w): v for w, v in share_dose(h41[H41_LONG], mspd).items()}
    weds = sorted(w for w in h41[H41_LONG] if w.weekday() == 2)
    k0 = min(dlong)
    first91 = next(
        w for w in weds if all(wed_key(w) - k in dlong for k in SHIFTS91) and wed_key(w) - 105 >= k0
    )
    tlt = yahoo(root, "TLT")
    spec91 = Spec(h=4, lags=4, ctrl=("rv4", "rv52", "c4", "c52"), first=0, last=10**9)
    rows91 = tlt_rows(tlt, weds, first91, date(2025, 9, 24))
    wday = {wed_key(w): w for w in weds}
    g91 = Gate("W91", "duration-sink", rows91, dlong, SEED91, SHIFTS91, spec91, -1,
               lambda k: str(wday.get(k, k)), lambda k: wday[k])  # fmt: skip
    lines91 += dose_head(g91, (date(2015, 1, 1), date(2009, 1, 1)), ("c52", "rv4"))

    if DRY:
        title = "# wide-55 dry run (doses, nulls, regime lines, screens; no dose-outcome fit)"
        out = [title, "",
               "## W90 `hoard-cost`", "", *[f"- {x}" for x in lines90], "",
               "## W91 `duration-sink`", "", *[f"- {x}" for x in lines91], ""]  # fmt: skip
        (RESULTS / "wide-55-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    # ---- W90 real run
    r90 = run_gate(g90)
    c90 = []
    rows_h3 = gold_rows(gold, mi(1975, 1), mi(2025, 6), h=3)
    c90.append(f"1. horizon 3 months, NW 4: {cell(g90, rows_h3, spec=replace(spec90, lags=4))}")
    c90.append(f"2. no controls: {cell(g90, spec=replace(spec90, ctrl=()))}")
    c90.append(f"3. H.15 RIFLGFCY10_N.B alone as dose: {cell(g90, dose=nom)}")
    c90.append(f"4. inflation alone as dose (predicted b < 0): {cell(g90, dose=inf)}")
    early = {m: v for m, v in rows90.items() if m <= mi(1999, 12)}
    late = {m: v for m, v in rows90.items() if m >= mi(2000, 1)}
    c90.append(f"5. rows 1975-1999: {cell(g90, early)}; rows 2000-2025: {cell(g90, late)}")
    novolcker = {m: v for m, v in rows90.items() if not mi(1979, 1) <= m <= mi(1982, 12)}
    c90.append(f"6. without 1979-01 .. 1982-12: {cell(g90, novolcker)}")
    spec_px = replace(spec90, lags=1)
    gld = yahoo(root, "GLD")
    rows_gld = px_month_rows(gld, mi(2005, 12), mi(2025, 9))
    c90.append(f"7. GLD 2005-12 .. 2025-09 (NW 1): {cell(g90, rows_gld, spec=spec_px)}")
    btc = yahoo(root, "BTC-USD")
    rows_btc = px_month_rows(btc, mi(2015, 12), mi(2025, 9))
    c90.append(f"8. BTC-USD 2015-12 .. 2025-09 (NW 1): {cell(g90, rows_btc, spec=spec_px)}")
    ch12 = {m: rdose[m] - rdose[m - 12] for m in rdose if m - 12 in rdose}
    c90.append(f"9. 12-month change of R as dose: {cell(g90, dose=ch12)}")

    # ---- W91 real run
    r91 = run_gate(g91)
    c91 = []
    rows_h13 = tlt_rows(tlt, weds, first91, date(2025, 7, 23), end=93)
    c91.append(f"1. horizon 13 weeks, NW 12: {cell(g91, rows_h13, spec=replace(spec91, lags=12))}")
    c91.append(f"2. no controls: {cell(g91, spec=replace(spec91, ctrl=()))}")
    dtot = {wed_key(w): v for w, v in share_dose(h41[H41_TOT], mspd).items()}
    c91.append(f"3. all Treasuries held / marketable as dose: {cell(g91, dose=dtot)}")
    dmid = {wed_key(w): v for w, v in share_dose(h41[H41_MID], mspd).items()}
    c91.append(f"4. 5-10-year bucket as dose: {cell(g91, dose=dmid)}")
    kcut = wed_key(date(2015, 1, 1))
    pre = {k: v for k, v in rows91.items() if k < kcut}
    post = {k: v for k, v in rows91.items() if k >= kcut}
    c91.append(f"5. rows to 2014-12: {cell(g91, pre)}; rows from 2015-01: {cell(g91, post)}")
    a, z = wed_key(date(2008, 9, 1)), wed_key(date(2009, 6, 30))
    no_gfc = {k: v for k, v in rows91.items() if not a <= k <= z}
    c91.append(f"6. without 2008-09 .. 2009-06: {cell(g91, no_gfc)}")
    ief = yahoo(root, "IEF")
    c91.append(
        f"7. IEF in place of TLT: {cell(g91, tlt_rows(ief, weds, first91, date(2025, 9, 24)))}"
    )
    ch52 = {k: dlong[k] - dlong[k - 52] for k in dlong if k - 52 in dlong}
    c91.append(f"8. 52-week change of D as dose: {cell(g91, dose=ch52)}")

    for g, r, head, cells, fname in (
        (g90, r90, lines90, c90, "hoard-cost.md"),
        (g91, r91, lines91, c91, "duration-sink.md"),
    ):
        out = [f"# {g.gid} `{g.name}` (wide-55; card research/cards/wide-55.md)", "",
               "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
               "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
               "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
               "Earlier-dose t's: " + ", ".join(f"{x:+.2f}" for x in r["ts_shift"]),  # type: ignore[attr-defined]
               ""]  # fmt: skip
        (RESULTS / fname).write_text("\n".join(out))
        print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
