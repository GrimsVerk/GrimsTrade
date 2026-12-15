# ruff: noqa: E501
"""Lane turnover-xc-2: gate TX1 (card research/cards/turnover-xc-2.md, pushed before any number
of the test).

Claim (market-wide liquidity premium; Amihud and Mendelson 1986, Jones 2002): when a market's
shares turn over more than usual (trading is cheap), its later equity premium is LOWER. Predicted
b < 0. Kill-only.

Dose: World Bank WDI `CM.MKT.TRNR` (stocks traded, turnover ratio of domestic shares, %; World
Federation of Exchanges; CC BY 4.0), first-published values only, from the WDI Database Archives
(the last vintage of each calendar year, cached by turnover-xc-1). d(m, t) = ln TR(m, t) minus
the mean of ln TR(m, t-5 .. t-1), all six values from the first vintage that holds t; minus the
as-known same-year cross-market mean. Outcome: the JKP country market return (USD, value
weighted, capped, `ret`, over the US one-month bill) summed over the 12 months of the return year
R = (first publication year of t) + 1.

Only cached files are read; no network. Agents see statistics only: no raw row is printed.

    uv run python -I research/lib/turnoverxc2.py design   # dose and coverage only (no return value)
    DRY=1 uv run python -I research/lib/turnoverxc2.py run   # rows and coverage, no fit
    uv run python -I research/lib/turnoverxc2.py run         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import math
import os
import statistics as st
import sys
import zipfile
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import partisanxc1 as px  # noqa: E402
import policyratexc1 as pr  # noqa: E402
from snaps import DW3_JKP_PIN  # noqa: E402
from turnoverxc1_step1 import (  # noqa: E402
    as_known_dose,
    first_vintages,
    n_eff,
    power,
    read_archive,
    read_indicator,
    z_bar,
)
from turnoverxc1_step1 import dose as raw_dose  # noqa: E402

Panel = dict[str, dict[int, float]]
Row = px.Row  # (market, return year R, y, dose, controls)
Key = tuple[str, int, int]  # (market, return year R, dose year t)

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
API = ("turnover-xc-1", "2026-12-09", "api")
FIRST_T = 1996  # lead's ruling 3: data years before 1996 excluded (first seen in 1998)
LAST_R = 2024  # 2025's Nov-Dec are in the held-out year (protocol: train ends 2025-11-09)
MIN_STOCKS = 10
LAGS = 2
SHIFTS = tuple(range(6, 26))  # earlier-dose calendars, k = 6..25 years (20)
N_S = 1000
SEED = 2302
CTRL = ("r0", "r1", "rv")  # own excess return of t, of t-1; ln realised variance of t
MECH = 149  # 148 on main + this new mechanism (lead's ruling 1)
ASSUMED_NEFF = 169.0  # lead's ruling 5 (turnover-xc-1 step 1, measured on the dose alone)
DEVELOPED = pr.DEVELOPED


# --- as-known dose ---


def pub_years(first: Mapping[tuple[str, int], str]) -> dict[tuple[str, int], int]:
    """(market, data year) -> calendar year of the first annual vintage that holds the value."""
    return {k: int(v[:4]) for k, v in first.items()}


def year_demean_asknown(
    d: Mapping[str, Mapping[int, float]], pub: Mapping[tuple[str, int], int]
) -> Panel:
    """d(m, t) minus the mean of d(m', t) over the markets in `d` whose year-t value was first
    published no later than m's (m included): the same-year cross-section as known when m's value
    appeared, never a later publication."""
    by_t: dict[int, list[tuple[int, float]]] = defaultdict(list)
    for m, s in d.items():
        for t, v in s.items():
            by_t[t].append((pub[(m, t)], v))
    out: Panel = defaultdict(dict)
    for m, s in d.items():
        for t, v in s.items():
            p = pub[(m, t)]
            peers = [x for q, x in by_t[t] if q <= p]
            out[m][t] = v - st.fmean(peers)
    return dict(out)


def year_demean_plain(d: Mapping[str, Mapping[int, float]]) -> Panel:
    by_t: dict[int, list[float]] = defaultdict(list)
    for s in d.values():
        for t, v in s.items():
            by_t[t].append(v)
    return {m: {t: v - st.fmean(by_t[t]) for t, v in s.items()} for m, s in d.items()}


# --- coverage and rows ---

Cov = dict[str, dict[int, tuple[int, float]]]  # market -> year -> (months with ret, min n_stocks)
Ann = dict[str, dict[int, tuple[float, float]]]  # market -> year -> (sum ret %, sum ret^2)


def full(cov: Cov, m: str, y: int, min_stocks: float = 0) -> bool:
    c = cov.get(m, {}).get(y)
    return c is not None and c[0] == 12 and c[1] >= min_stocks


def gate_keys(
    d: Mapping[str, Mapping[int, float]],
    pub: Mapping[tuple[str, int], int],
    cov: Cov,
    first_t: int = FIRST_T,
    last_r: int = LAST_R,
    lead: int = 0,
) -> list[Key]:
    """(m, R, t): dose year t >= first_t, R = pub(m, t) + 1 <= last_r; one row per market and R
    (the latest data year first published by the end of R - 1); R + lead a full JKP year with
    n_stocks >= 10 in every month; t and t - 1 full JKP years (controls)."""
    best: dict[tuple[str, int], int] = {}
    for m, s in d.items():
        for t in s:
            r = pub[(m, t)] + 1
            if t < first_t or r > last_r:
                continue
            if t > best.get((m, r), -1):
                best[(m, r)] = t
    out = []
    for (m, r), t in sorted(best.items()):
        if full(cov, m, r + lead, MIN_STOCKS) and full(cov, m, t) and full(cov, m, t - 1):
            out.append((m, r, t))
    return out


def controls(ann: Ann, m: str, r: int, t: int) -> dict[str, float]:
    a = ann[m]
    return {
        "r0": a[t][0],
        "r1": a[t - 1][0],
        "rv": math.log(a[t][1]),
        "rp": a[r - 1][0] if r - 1 in a else math.nan,
        "t": float(t),
    }


def make_rows(
    keys: Sequence[Key],
    dose: Mapping[str, Mapping[int, float]],
    ann: Ann,
    shift: int = 0,
    lead: int = 0,
    scale: tuple[float, float] = (0.0, 1.0),
    pub: Mapping[tuple[str, int], int] | None = None,
) -> list[Row]:
    """Rows (m, R, y, z-dose, controls): dose of t - shift (dropped if absent, or, with `pub`,
    if first published after R - 1), y = summed monthly excess return of R + lead, controls at
    t. `scale` = (mean, SD) of the true dose on the gate rows (one constant pair; t unchanged)."""
    mu, sd = scale
    out: list[Row] = []
    for m, r, t in keys:
        x = dose.get(m, {}).get(t - shift)
        if x is None or (r + lead) not in ann.get(m, {}):
            continue
        if pub is not None and pub[(m, t - shift)] > r - 1:
            continue
        out.append((m, r, ann[m][r + lead][0], (x - mu) / sd, controls(ann, m, r, t)))
    return out


def dose_scale(keys: Sequence[Key], dose: Mapping[str, Mapping[int, float]]) -> tuple[float, float]:
    v = [dose[m][t] for m, _, t in keys]
    return st.fmean(v), st.stdev(v)


# --- fit, nulls, verdict ---


def fit(
    rows: Sequence[Row], ctrl: Sequence[str] = CTRL, fe: str = "both", lags: int = LAGS
) -> px.Fit:
    """Pooled OLS, country and return-year effects (exact projection), DK t by return year."""
    return pr.fit(rows, ctrl=ctrl, fe=fe, lags=lags)


def fit_many(rows: Sequence[Row], doses: np.ndarray, lags: int = LAGS) -> np.ndarray:
    return pr.fit_many(rows, doses, ctrl=CTRL, lags=lags)


def rank_low(true: float, others: Sequence[float]) -> int:
    """Rank among itself and others, most negative = 1 (NaN calendars ignored)."""
    return 1 + sum(1 for o in others if not math.isnan(o) and o < true)


def verdict(b: float, t: float, rk: int, q05: float, qa: float) -> tuple[bool, list[bool]]:
    """Kill-only pass: b < 0; DK t <= -2; calendar rank 1 of 21; t below the shared-phase null's
    5% quantile and |t| above its 95% |t| quantile."""
    c = [b < 0, t <= -2, rk <= 1, t < q05 and abs(t) > qa]
    return all(c), c


# --- loaders (cache) ---


def cache() -> Path:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    return Path(cache_root())


def load_wb() -> tuple[Panel, dict[str, Panel]]:  # pragma: no cover - needs the cache
    api = cache().joinpath(*API)
    wdi = read_indicator(api / "wdi_current.json")
    vint = {p.stem[4:]: read_archive(p) for p in sorted(api.glob("wda_*.json"))}
    return wdi, vint


def _jkp_lines(name: str) -> Iterable[dict[str, str]]:  # pragma: no cover - needs the cache
    p = cache() / DW3_JKP_PIN / name
    with zipfile.ZipFile(p) as z, z.open(z.namelist()[0]) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8"))


def load_coverage() -> Cov:  # pragma: no cover - needs the cache
    """Coverage only: months with a return and the smallest n_stocks per market-year. The return
    value is not parsed."""
    n: dict[str, dict[int, int]] = defaultdict(lambda: defaultdict(int))
    lo: dict[str, dict[int, float]] = defaultdict(lambda: defaultdict(lambda: math.inf))
    for row in _jkp_lines("all_countries_mkt_monthly_vw_cap.zip"):
        if row["freq"] != "monthly" or not row["ret"]:
            continue
        m, y = row["location"].upper(), int(row["date"][:4])
        n[m][y] += 1
        lo[m][y] = min(lo[m][y], float(row["n_stocks"] or 0))
    return {m: {y: (k, lo[m][y]) for y, k in ys.items()} for m, ys in n.items()}


def load_annual() -> Ann:  # pragma: no cover - needs the cache
    """Market -> year -> (sum of monthly `ret` x 100, sum of squares), full years only."""
    s: dict[str, dict[int, list[float]]] = defaultdict(lambda: defaultdict(list))
    for row in _jkp_lines("all_countries_mkt_monthly_vw_cap.zip"):
        if row["freq"] != "monthly" or not row["ret"]:
            continue
        s[row["location"].upper()][int(row["date"][:4])].append(100.0 * float(row["ret"]))
    return {
        m: {y: (sum(v), sum(x * x for x in v)) for y, v in ys.items() if len(v) == 12}
        for m, ys in s.items()
    }


def build() -> dict:  # pragma: no cover - needs the cache
    wdi, vint = load_wb()
    first = first_vintages(vint)
    pub = pub_years(first)
    cov = load_coverage()
    ak = {m: s for m, s in as_known_dose(vint, first).items() if m in cov}
    dd = year_demean_asknown(ak, pub)
    keys = gate_keys(dd, pub, cov)
    return {
        "wdi": wdi,
        "vint": vint,
        "first": first,
        "pub": pub,
        "cov": cov,
        "ak": ak,
        "dd": dd,
        "keys": keys,
    }


# --- reports ---


def design_report() -> str:  # pragma: no cover - needs the cache
    """Dose and coverage only; no return value is parsed."""
    b = build()
    keys, ak, pub = b["keys"], b["ak"], b["pub"]
    z = z_bar(MECH)
    out = [f"# TX1 design (dose and coverage only), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    rs = sorted({r for _, r, _ in keys})
    ts = sorted({t for _, _, t in keys})
    out.append(
        f"Gate keys: {len(keys)} market-years, {len({m for m, _, _ in keys})} markets, "
        f"return years {rs[0]}-{rs[-1]} ({len(rs)}), dose years {ts[0]}-{ts[-1]}."
    )
    per_r = defaultdict(int)
    for _, r, _ in keys:
        per_r[r] += 1
    out.append(
        "Rows per return year: " + " ".join(f"{r}:{n}" for r, n in sorted(per_r.items())) + "."
    )
    lag = defaultdict(int)
    for _, r, t in keys:
        lag[r - t] += 1
    out.append(
        "Return year minus dose year: "
        + ", ".join(f"{k}: {n}" for k, n in sorted(lag.items()))
        + "."
    )
    # dropped by the one-row-per-(m, R) rule
    cand = sum(
        1 for m, s in b["dd"].items() for t in s if t >= FIRST_T and pub[(m, t)] + 1 <= LAST_R
    )
    out.append(
        f"Dose years >= {FIRST_T} with R <= {LAST_R} before the coverage and one-per-year rules: {cand}."
    )
    raw = {}
    for m, _, t in keys:
        raw.setdefault(m, {})[t] = ak[m][t]
    r = n_eff(raw)
    out.append(
        "Dose-only N_eff on these keys (step 1's method, own-past-demeaned dose by dose year, no credit for year effects): "
        + ", ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} {v}" for k, v in r.items())
    )
    out.append(
        f"Power at z({MECH}) = {z:.3f}, IR 0.15 / 0.30 / 0.50: measured N_eff {r['n_eff']:.0f}: "
        + " / ".join(f"{power(ir, r['n_eff'], z):.3f}" for ir in (0.15, 0.30, 0.50))
        + f"; assumed N_eff {ASSUMED_NEFF:.0f}: "
        + " / ".join(f"{power(ir, ASSUMED_NEFF, z):.3f}" for ir in (0.15, 0.30, 0.50))
    )
    dd = b["dd"]
    gate_d = [dd[m][t] for m, _, t in keys]
    out.append(
        f"Dose on gate keys (as-known, year-demeaned): SD {st.stdev(gate_d):.3f} log points."
    )
    for k in (SHIFTS[0], 15, SHIFTS[-1]):
        ok = [(m, r) for m, r, t in keys if (t - k) in dd.get(m, {}) and pub[(m, t - k)] <= r - 1]
        n, nr = len(ok), len({r for _, r in ok})
        out.append(f"Calendar k = {k}: {n} keys over {nr} return years.")
    return "\n".join(out)


def line(name: str, f: px.Fit) -> str:
    return f"| {name} | {px.fmt(f.b, 3)} | {px.fmt(f.t)} | {f.n} | {f.months} |"


def run() -> str:  # pragma: no cover - needs the cache
    b = build()
    keys, dd, ak, pub, cov = b["keys"], b["dd"], b["ak"], b["pub"], b["cov"]
    ann = load_annual()
    sc = dose_scale(keys, dd)
    rows = make_rows(keys, dd, ann, scale=sc)
    per: dict[str, int] = defaultdict(int)
    for r in rows:
        per[r[0]] += 1
    out = [f"# TX1 results (turnover-xc-2), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    out.append(
        f"Gate rows: {len(rows)} market-years, {len({r[1] for r in rows})} return years "
        f"({min(r[1] for r in rows)}-{max(r[1] for r in rows)}), {len(per)} markets; dose SD on the gate rows "
        f"{sc[1]:.3f} log points (b is per SD of the dose)."
    )
    out.append("Rows per market: " + ", ".join(f"{c} {n}" for c, n in sorted(per.items())) + ".")
    if DRY:
        return "\n".join(out)
    prim = fit(rows)
    cal, cal_n, cal_y = [], [], []
    for k in SHIFTS:
        rs = make_rows(keys, dd, ann, shift=k, scale=sc, pub=pub)
        f = fit(rs)
        cal.append(f.t)
        cal_n.append(f.n)
        cal_y.append(f.months)
    rk = rank_low(prim.t, cal)
    sur = px.surrogate_doses(rows, N_S, seed=SEED)
    ts = fit_many(rows, sur)
    q05 = float(np.quantile(ts, 0.05))
    qa = float(np.quantile(np.abs(ts), 0.95))
    pct = float(np.mean(ts <= prim.t))
    ok, c = verdict(prim.b, prim.t, rk, q05, qa)
    yn = ["yes" if x else "NO" for x in c]
    calv = [x for x in cal if not math.isnan(x)]
    out += [
        "",
        "## Primary",
        "",
        "| cell | b (% a year per dose SD) | DK t | rows | return years |",
        "|---|---:|---:|---:|---:|",
        line("TX1 primary (two-way FE, r0 r1 rv, DK 2)", prim),
        "",
        f"b per log point of the dose: {prim.b / sc[1]:+.3f} % a year.",
        "",
        "## Gate conditions",
        "",
        f"1. b < 0: {px.fmt(prim.b, 3)} -> {yn[0]}",
        f"2. DK t <= -2: {px.fmt(prim.t)} -> {yn[1]}",
        f"3. rank of t among 21 (20 earlier-dose calendars k = 6..25 years, most negative = 1): {rk} -> {yn[2]}",
        f"4. shared-phase joint null (1,000 draws, seed {SEED}): share of draws with t <= true {pct:.3f}; null 5% quantile {q05:+.2f}, 95% |t| quantile {qa:.2f} -> {yn[3]}",
        "",
        f"**TX1: {'KILL-ONLY PASS' if ok else 'FAIL'}**",
        "",
        f"Calendar t: median {np.median(calv):+.2f}, 5% {np.quantile(calv, 0.05):+.2f}, 95% {np.quantile(calv, 0.95):+.2f}, min {min(calv):+.2f}, max {max(calv):+.2f}; rows per calendar {min(cal_n)}..{max(cal_n)}, return years {min(cal_y)}..{max(cal_y)}.",
        "Calendar t by k: "
        + ", ".join(f"{k} {px.fmt(t)}" for k, t in zip(SHIFTS, cal, strict=True))
        + ".",
        f"Joint null t: median {np.median(ts):+.2f}, SD {np.std(ts):.2f}, 5% {q05:+.2f}, 95% {np.quantile(ts, 0.95):+.2f}; P(|t| >= 2) {np.mean(np.abs(ts) >= 2):.3f}.",
        "",
        "## Shown cells (never gating)",
        "",
        "| cell | b | t | rows | return years |",
        "|---|---:|---:|---:|---:|",
    ]
    out.append(line("1 no controls", fit(rows, ctrl=())))
    out.append(line("2 without the volatility control", fit(rows, ctrl=("r0", "r1"))))
    out.append(line("3 country effects only (no year effects)", fit(rows, fe="country")))
    ak_rows = make_rows(keys, ak, ann, scale=dose_scale(keys, ak))
    out.append(line("4 dose not year-demeaned (year effects in the fit only)", fit(ak_rows)))
    wdi = b["wdi"]
    cur = {
        m: {t: x for t in s if (x := raw_dose(s, t)) is not None}
        for m, s in wdi.items()
        if m in cov
    }
    cur = year_demean_plain(cur)
    ck = [k for k in keys if k[2] in cur.get(k[0], {})]
    out.append(
        line(
            "5 today's WDI values (not as-known), same rows",
            fit(make_rows(ck, cur, ann, scale=dose_scale(ck, cur))),
        )
    )
    lev = {}
    for m, s in ak.items():
        for t in s:
            v = b["vint"][b["first"][(m, t)]][m][t]
            if v > 0:
                lev.setdefault(m, {})[t] = math.log(v)
    lev = year_demean_asknown(lev, pub)
    lk = [k for k in keys if k[2] in lev.get(k[0], {})]
    out.append(
        line(
            "6 level form: ln TR first-published (no own-past demeaning)",
            fit(make_rows(lk, lev, ann, scale=dose_scale(lk, lev))),
        )
    )
    out.append(line("7a developed", fit([r for r in rows if r[0].lower() in DEVELOPED])))
    out.append(line("7b emerging", fit([r for r in rows if r[0].lower() not in DEVELOPED])))
    out.append(
        line(
            "8a dose years <= 2014 (S&P-era first prints)",
            fit([r for r in rows if r[4]["t"] <= 2014]),
        )
    )
    out.append(
        line(
            "8b dose years >= 2015 (WFE-era first prints)",
            fit([r for r in rows if r[4]["t"] >= 2015]),
        )
    )
    rp = [r for r in rows if not math.isnan(r[4]["rp"])]
    out.append(line("9 own return of R-1 added as a control", fit(rp, ctrl=(*CTRL, "rp"))))
    for lg in (1, 4):
        out.append(line(f"10 DK lags {lg}", fit(rows, lags=lg)))
    lead_keys = gate_keys(dd, pub, cov, last_r=LAST_R - 1, lead=1)
    out.append(
        line(
            "11 outcome R+1 (one year later)", fit(make_rows(lead_keys, dd, ann, lead=1, scale=sc))
        )
    )
    d = np.array([r[3] for r in rows])
    lo_, hi_ = np.quantile(d, [0.01, 0.99])
    out.append(
        line(
            "12 dose winsorised 1/99%",
            fit([(*r[:3], float(np.clip(r[3], lo_, hi_)), r[4]) for r in rows]),
        )
    )
    rs_ = sorted({r[1] for r in rows})
    mid = rs_[len(rs_) // 2]
    out.append(line(f"13a return years < {mid}", fit([r for r in rows if r[1] < mid])))
    out.append(line(f"13b return years >= {mid}", fit([r for r in rows if r[1] >= mid])))
    out += [
        "",
        "Cell 14, each market alone (NW t, 2 lags, constant, no controls; markets with >= 8 rows):",
        "",
    ]
    nneg = nall = 0
    for cc in sorted(per):
        rc = [r for r in rows if r[0] == cc]
        if len(rc) < 8:
            continue
        f = fit(rc, ctrl=(), fe="none")
        nall += 1
        nneg += f.b < 0
    out.append(f"b < 0 in {nneg} of {nall} markets.")
    dv = np.array([r[3] for r in rows])
    out.append("")
    out.append(
        f"Dose on gate rows: corr with r0 {np.corrcoef(dv, [r[4]['r0'] for r in rows])[0, 1]:+.2f}, "
        f"with rv {np.corrcoef(dv, [r[4]['rv'] for r in rows])[0, 1]:+.2f}."
    )
    return "\n".join(out)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[1] if len(argv) > 1 else "design"
    if cmd == "design":
        text = design_report()
        print(text)
        return
    text = run()
    print(text)
    name = "turnover-xc-2-dry.md" if DRY else "turnover-xc-2.md"
    (RESULTS / name).write_text(text + "\n")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
