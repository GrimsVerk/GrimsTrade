# ruff: noqa: E501
"""Lane policy-rate-xc-1: gate PRX1 (card research/cards/policy-rate-xc-1.md, pushed 133d953c
before any number of the test).

Claim (fed-hiking, adapted; Jensen, Mercer and Johnson 1996; Conover, Jensen and Johnson 1999):
while a country's central bank has been hiking (BIS policy rate at the end of m more than 0.25
points above its value at the end of m - 6), its market's dollar return of month m + 1 is LOWER,
relative to the other markets in the same month (month effects) and its own mean (country
effects). Predicted b < 0. Kill-only.

Only cached files are read; no network. Inputs (open): BIS WS_CBPOL (cite BIS;
`<cache>/policy-rate-xc-1/2026-12-09/files/`), JKP country market returns (`snaps.DW3_JKP_PIN`,
CC BY-NC 4.0; statistics only, no rows printed). Run with `python -I`.

    DRY=1 uv run python -I research/lib/policyratexc1.py   # rows and coverage, no fit
    uv run python -I research/lib/policyratexc1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import math
import os
import sys
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import partisanxc1 as px  # noqa: E402
from policyratexc1_step1 import (  # noqa: E402
    EURO,
    hike,
    jkp_locations,
    last_cut,
    load_bis,
    mi,
    rates_by_market,
    three_state,
)
from snaps import DW3_JKP_PIN  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
LAGS = 12
SHIFTS = tuple(range(25, 104, 2))
N_S = 1000
SEED = 1209
FIRST = mi("1996-01")
LAST_DOSE = mi("2025-09")  # outcome month <= 2025-10 (train ends 2025-11-09)
SEEN = (mi("1986-01"), mi("1995-12"))
MIN_STOCKS = 10
CTRL = ("c12", "c1", "rv", "lvl")
DEVELOPED = {
    "aus", "aut", "bel", "can", "dnk", "fin", "fra", "deu", "hkg", "irl", "ita", "jpn", "mys",
    "nld", "nzl", "nor", "sgp", "esp", "swe", "che", "gbr", "usa", "prt", "lux",
}  # fmt: skip

Mon = dict[int, float]
Row = px.Row  # (market, month, y, dose, controls)


def ymi(d: str) -> int:
    return int(d[:4]) * 12 + int(d[5:7]) - 1


def parse_jkp_monthly(
    lines: Iterable[str], keep: set[str]
) -> tuple[dict[str, Mon], dict[str, Mon]]:
    """({loc: {month: ret %}}, {loc: {month: n_stocks}})."""
    ret: dict[str, Mon] = {}
    ns: dict[str, Mon] = {}
    for row in csv.DictReader(lines):
        loc = row["location"]
        if loc not in keep or not row["ret"]:
            continue
        m = ymi(row["date"])
        ret.setdefault(loc, {})[m] = 100.0 * float(row["ret"])
        ns.setdefault(loc, {})[m] = float(row["n_stocks"] or 0)
    return ret, ns


def parse_jkp_daily_ss(lines: Iterable[str], keep: set[str]) -> dict[str, Mon]:
    """{loc: {month: sum of squared daily returns (%^2)}}."""
    out: dict[str, Mon] = {}
    for row in csv.DictReader(lines):
        loc = row["location"]
        if loc not in keep or not row["ret"]:
            continue
        m = ymi(row["date"])
        r = 100.0 * float(row["ret"])
        d = out.setdefault(loc, {})
        d[m] = d.get(m, 0.0) + r * r
    return out


def controls_at(m: int, ret: Mon, ss: Mon, rate: Mon) -> dict[str, float] | None:
    """Known at the end of m: c12, c1, rv (ln sum of squared daily returns m-2..m), lvl, and
    the rate itself (for shown cell 8, not a control)."""
    past = [ret.get(m - j) for j in range(12)]
    s3 = [ss.get(m - j) for j in range(3)]
    r = rate.get(m)
    if any(x is None for x in past) or any(x is None for x in s3) or r is None:
        return None
    tot = sum(s3)  # type: ignore[arg-type]
    if tot <= 0 or r <= -100:
        return None
    return {
        "c12": float(sum(past)),  # type: ignore[arg-type]
        "c1": float(ret[m]),
        "rv": math.log(tot),
        "lvl": math.log(1 + r / 100),
        "rate": r,
    }


def make_rows(
    doses: Mapping[str, Mon],
    ret: Mapping[str, Mon],
    ns: Mapping[str, Mon],
    ctrls: Mapping[str, Mapping[int, dict[str, float]]],
    lo: int = FIRST,
    hi: int = LAST_DOSE,
    shift: int = 0,
    markets: Iterable[str] | None = None,
) -> list[Row]:
    """Rows (i, m), lo <= m <= hi: dose(m - shift), return of m + 1 with n_stocks >= 10 and the
    controls at m all present."""
    out: list[Row] = []
    for cc in sorted(markets if markets is not None else doses):
        d, r, n, cm = doses.get(cc, {}), ret.get(cc, {}), ns.get(cc, {}), ctrls.get(cc, {})
        for m in range(lo, hi + 1):
            dv, c, y = d.get(m - shift), cm.get(m), r.get(m + 1)
            if dv is None or c is None or y is None or n.get(m + 1, 0) < MIN_STOCKS:
                continue
            out.append((cc, m, y, dv, c))
    return out


def twoway_basis(rows: Sequence[Row]) -> np.ndarray:
    """Orthonormal basis (QR) of the country and month dummies of the rows (one month dummy
    dropped). Residuals X - Q (Q'X) are the exact two-way fixed-effect residuals, the limit of
    `partisanxc1.demean_fe`'s alternating projections, which converge too slowly on this
    unbalanced panel for 1,000 surrogate columns."""
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    mo = np.unique([r[1] for r in rows], return_inverse=True)[1]
    d = np.zeros((len(rows), int(ci.max()) + 1 + int(mo.max())))
    d[np.arange(len(rows)), ci] = 1.0
    keep = mo > 0
    d[np.arange(len(rows))[keep], int(ci.max()) + mo[keep]] = 1.0
    q, _ = np.linalg.qr(d)
    return q


def resid(q: np.ndarray, x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x[:, None]
    return x - q @ (q.T @ x)


def fit(
    rows: Sequence[Row], ctrl: Sequence[str] = CTRL, fe: str = "both", lags: int = LAGS
) -> px.Fit:
    """As `partisanxc1.fit`; the two-way case by the exact projection (`twoway_basis`)."""
    if fe != "both" or not rows:
        return px.fit(rows, ctrl=ctrl, fe=fe, lags=lags)
    y, d, c, m = px.design(rows, ctrl)
    z = resid(twoway_basis(rows), np.column_stack([y, d, c]))
    b, t = px.gp.dk_fit(z[:, 1:], z[:, 0], m, lags, 0)
    return px.Fit(b, t, len(rows), len(set(m.tolist())))


def fit_many(
    rows: Sequence[Row], doses: np.ndarray, ctrl: Sequence[str] = CTRL, lags: int = LAGS
) -> np.ndarray:
    """DK t of each column of `doses` swapped in for the dose, two-way FE, same rows."""
    y, _, c, m = px.design(rows, ctrl)
    q = twoway_basis(rows)
    yc = resid(q, np.column_stack([y, c]))
    dd = resid(q, doses)
    out = np.empty(doses.shape[1])
    for j in range(doses.shape[1]):
        out[j] = px.gp.dk_fit(np.column_stack([dd[:, j], yc[:, 1:]]), yc[:, 0], m, lags, 0)[1]
    return out


def rank_low(true: float, others: Sequence[float]) -> int:
    """Rank of `true` among itself and `others`, most negative = 1."""
    return 1 + sum(1 for o in others if o < true)


def verdict(b: float, t: float, rk: int, q05: float, qa: float) -> tuple[bool, list[bool]]:
    c = [b < 0, t <= -2, rk <= 2, t < q05 and abs(t) > qa]
    return all(c), c


def line(name: str, f: px.Fit) -> str:
    return f"| {name} | {px.fmt(f.b, 3)} | {px.fmt(f.t)} | {f.n} | {f.months} |"


def cache() -> Path:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root as cr

    return Path(cr())


def load() -> tuple:  # pragma: no cover - needs the cache
    bis = load_bis()
    rates = rates_by_market(bis, jkp_locations())
    keep = set(rates)
    jkp = cache() / DW3_JKP_PIN
    with (
        zipfile.ZipFile(jkp / "all_countries_mkt_monthly_vw_cap.zip") as z,
        z.open(z.namelist()[0]) as f,
    ):
        ret, ns = parse_jkp_monthly(io.TextIOWrapper(f, encoding="utf-8"), keep)
    with (
        zipfile.ZipFile(jkp / "all_countries_mkt_daily_vw_cap.zip") as z,
        z.open(z.namelist()[0]) as f,
    ):
        ss = parse_jkp_daily_ss(io.TextIOWrapper(f, encoding="utf-8"), keep)
    ctrls = {
        cc: {
            m: c
            for m in ret.get(cc, {})
            if (c := controls_at(m, ret[cc], ss.get(cc, {}), rates[cc])) is not None
        }
        for cc in rates
    }
    return rates, ret, ns, ctrls


def run() -> str:  # pragma: no cover - needs the cache
    rates, ret, ns, ctrls = load()
    H = {k: hike(r) for k, r in rates.items()}
    rows = make_rows(H, ret, ns, ctrls)
    keys = {(r[0], r[1]) for r in rows}
    per: dict[str, int] = {}
    for r in rows:
        per[r[0]] = per.get(r[0], 0) + 1
    out = [f"# PRX1 results (policy-rate-xc-1), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    out.append(
        f"Gate rows: {len(rows)} market-months, {len({r[1] for r in rows})} months, {len(per)} markets, "
        f"dose months {px.ym(min(r[1] for r in rows))} .. {px.ym(max(r[1] for r in rows))}."
    )
    out.append("Rows per market: " + ", ".join(f"{c} {n}" for c, n in sorted(per.items())) + ".")
    missing = sorted(set(rates) - set(per))
    out.append(f"Markets with a policy rate but no gate row: {', '.join(missing) or 'none'}.")
    d = np.array([r[3] for r in rows])
    out.append(f"Dose on the gate rows: share of hiking months {d.mean():.3f}.")
    if DRY:
        return "\n".join(out)
    prim = fit(rows, ctrl=CTRL, lags=LAGS)
    cal, cal_n = [], []
    for s in SHIFTS:
        rs = [r for r in make_rows(H, ret, ns, ctrls, shift=s) if (r[0], r[1]) in keys]
        f = fit(rs, ctrl=CTRL, lags=LAGS)
        cal.append(f.t)
        cal_n.append(f.n)
    rk = rank_low(prim.t, cal)
    sur = px.surrogate_doses(rows, N_S, seed=SEED)
    ts = fit_many(rows, sur, ctrl=CTRL, lags=LAGS)
    q05 = float(np.quantile(ts, 0.05))
    qa = float(np.quantile(np.abs(ts), 0.95))
    pct = float(np.mean(ts <= prim.t))
    ok, c = verdict(prim.b, prim.t, rk, q05, qa)
    yn = ["yes" if x else "NO" for x in c]
    out += [
        "",
        "## Primary",
        "",
        "| cell | b (% a month, hiking vs not) | DK t | rows | months |",
        "|---|---:|---:|---:|---:|",
        line("PRX1 primary (two-way FE, c12 c1 rv lvl, DK 12)", prim),
        "",
        "## Gate conditions",
        "",
        f"1. b < 0: {px.fmt(prim.b, 3)} -> {yn[0]}",
        f"2. DK t <= -2: {px.fmt(prim.t)} -> {yn[1]}",
        f"3. rank of t among 41 (40 earlier-dose calendars s = 25..103 odd, most negative = 1): {rk} -> {yn[2]}",
        f"4. shared-phase joint null (1,000 draws, seed {SEED}): share of draws with t <= true {pct:.3f}; null 5% quantile {q05:+.2f}, 95% |t| quantile {qa:.2f} -> {yn[3]}",
        "",
        f"**PRX1: {'KILL-ONLY PASS' if ok else 'FAIL'}**",
        "",
        f"Calendar t: median {np.median(cal):+.2f}, 5% {np.quantile(cal, 0.05):+.2f}, 95% {np.quantile(cal, 0.95):+.2f}, min {min(cal):+.2f}, max {max(cal):+.2f}; rows per calendar {min(cal_n)}..{max(cal_n)}.",
        f"Joint null t: median {np.median(ts):+.2f}, SD {np.std(ts):.2f}, 5% {q05:+.2f}, 95% {np.quantile(ts, 0.95):+.2f}; P(|t| >= 2) {np.mean(np.abs(ts) >= 2):.3f}.",
        "",
        "## Shown cells (never gating)",
        "",
        "| cell | b | t | rows | months |",
        "|---|---:|---:|---:|---:|",
    ]
    out.append(line("1 no controls", fit(rows, ctrl=(), lags=LAGS)))
    out.append(line("2 without lvl", fit(rows, ctrl=("c12", "c1", "rv"), lags=LAGS)))
    out.append(
        line(
            "3 country effects only (no month effects)",
            fit(rows, ctrl=CTRL, fe="country", lags=LAGS),
        )
    )
    T3 = {k: three_state(r) for k, r in rates.items()}
    out.append(
        line(
            "4 three-state dose (+1 / 0 / -1)",
            fit(make_rows(T3, ret, ns, ctrls), ctrl=CTRL, lags=LAGS),
        )
    )
    LC = {k: last_cut(r) for k, r in rates.items()}
    out.append(
        line(
            "5 last change a cut (predicted b > 0)",
            fit(make_rows(LC, ret, ns, ctrls), ctrl=CTRL, lags=LAGS),
        )
    )
    out.append(
        line("6a developed", fit([r for r in rows if r[0] in DEVELOPED], ctrl=CTRL, lags=LAGS))
    )
    out.append(
        line("6b emerging", fit([r for r in rows if r[0] not in DEVELOPED], ctrl=CTRL, lags=LAGS))
    )
    out.append(
        line(
            "7 dose months 1986-1995 (seen)",
            fit(make_rows(H, ret, ns, ctrls, lo=SEEN[0], hi=SEEN[1]), ctrl=CTRL, lags=LAGS),
        )
    )
    out.append(
        line(
            "8 without rows with rate > 20%",
            fit([r for r in rows if r[4]["rate"] <= 20], ctrl=CTRL, lags=LAGS),
        )
    )
    out.append(
        line(
            "9 euro members other than deu dropped",
            fit([r for r in rows if r[0] not in EURO or r[0] == "deu"], ctrl=CTRL, lags=LAGS),
        )
    )
    for lg in (2, 24):
        out.append(line(f"11 DK lags {lg}", fit(rows, ctrl=CTRL, lags=lg)))
    out += [
        "",
        "Cell 10, each market alone (NW t, 12 lags, constant, no controls):",
        "",
        "| market | b | t | rows |",
        "|---|---:|---:|---:|",
    ]
    nneg = nvar = 0
    for cc in sorted(per):
        rc = [r for r in rows if r[0] == cc]
        if len({r[3] for r in rc}) < 2:
            out.append(f"| {cc} | no variation | | {len(rc)} |")
            continue
        f = fit(rc, ctrl=(), fe="none", lags=LAGS)
        nvar += 1
        nneg += f.b < 0
        out.append(f"| {cc} | {px.fmt(f.b, 3)} | {px.fmt(f.t)} | {f.n} |")
    out.append(f"\nb < 0 in {nneg} of {nvar} markets with variation.")
    return "\n".join(out)


def main() -> None:  # pragma: no cover - needs the cache
    text = run()
    print(text)
    name = "policy-rate-xc-1-dry.md" if DRY else "policy-rate-xc-1.md"
    (RESULTS / name).write_text(text + "\n")


if __name__ == "__main__":  # pragma: no cover
    main()
