"""Lane wide-32, gate W51 `card-credit` (research/cards/wide-32.md, pushed before any number).

Does the US market earn less in the twelve months after fast revolving-credit growth? Dose:
in the P8 vintage of `G.19 DTCTLR.M` known at the end of month e, 12-month log growth of the
last observed month L minus its mean over L-60 .. L-1. Before the first vintage (1996-12-06)
the first vintage is used with L = e - 3. Outcome French Mkt-RF over e+1 .. e+12; controls
c12 (e-11 .. e), c1 (e), rv (e-2 .. e). Predicted b < 0: ranks are taken on -t.

Implementation: wide28's builder enters a row at the end of m'+1, so the dose is re-indexed
to m' = e - 1; every window in the card then matches wide28's (y over m'+2 .. m'+13 etc.).

    FETCH=1 uv run python -I research/lib/wide32.py  # P8 vintages -> cache (2 s apart)
    DRY=1 uv run python -I research/lib/wide32.py    # counts, acf, end mismatch only
    uv run python -I research/lib/wide32.py          # the one real run -> results/card-credit.md
"""

from __future__ import annotations

import calendar
import csv
import io
import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import (  # noqa: E402
    FRENCH_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8_id,
    p8path,
)
from wide27 import acf1, null_stats, parse_factors, rank_high, ym  # noqa: E402
from wide27 import mi as mi  # noqa: E402
from wide28 import Spec, build, fit, parse_daily  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
FETCH = bool(os.environ.get("FETCH"))
P8V_DIR = p8path("wide-32/<P8V>/2026-12-02")
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"
URL = "https://p8.invalid/vintages.csv?id={ids}&vintage_date={dates}"

SID = "G.19 DTCTLR.M"
FIRST_VINTAGE = "1996-12-06"
FIRST_E = mi(1996, 12)  # first decision month with a vintage
LAST = mi(2025, 10)
LATEST = "2025-11-30"  # today's series as of the train cut (shown cell)
FALLBACK_LAG = 3
USUAL_LAG = 2
BASE = 60
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 2751
ROW_FIRST, ROW_LAST = mi(1991, 1), mi(2024, 10)
REP_FIRST, REP_LAST = mi(1974, 4), mi(1989, 12)
HALF = mi(2008, 1)
GFC = (mi(2008, 7), mi(2010, 12))
COVID = (mi(2020, 3), mi(2021, 6))
BATCH = 12  # P8 vintage CSV returns at most 12 series per request


def month_end(e: int) -> str:
    y, m = e // 12, e % 12 + 1
    return f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"


def vintage_dates() -> list[str]:
    """Decision dates: the last calendar day of every month 1996-12 .. 2025-10, plus LATEST."""
    return [month_end(e) for e in range(FIRST_E, LAST + 1)] + [LATEST]


def parse_vintages(text: str) -> dict[str, dict[int, float]]:
    """P8 vintage CSV with columns <P8 id>_yyyymmdd -> {yyyy-mm-dd: {month index: value}}."""
    rows = list(csv.reader(io.StringIO(text)))
    head = rows[0]
    out: dict[str, dict[int, float]] = {}
    for j, name in enumerate(head[1:], start=1):
        tag = name.rsplit("_", 1)[-1]
        d = f"{tag[:4]}-{tag[4:6]}-{tag[6:8]}"
        col: dict[int, float] = {}
        for r in rows[1:]:
            if len(r) > j and r[j] not in ("", "."):
                y, m = int(r[0][:4]), int(r[0][5:7])
                col[mi(y, m)] = float(r[j])
        out[d] = col
    return out


def growth(r: Mapping[int, float]) -> dict[int, float]:
    """g(j) = ln R(j) - ln R(j - 12) where both are positive."""
    return {j: math.log(v / r[j - 12]) for j, v in r.items() if v > 0 and r.get(j - 12, 0.0) > 0}


def h_at(r: Mapping[int, float], last: int, base: int = BASE) -> float | None:
    """g(last) minus the mean of g(last-base) .. g(last-1), all from one vintage r."""
    g = growth(r)
    past = [g.get(last - i) for i in range(1, base + 1)]
    if last not in g or any(x is None for x in past):
        return None
    return g[last] - sum(x for x in past if x is not None) / base


def dose_asknown(
    vint: Mapping[str, Mapping[int, float]],
    first: Mapping[int, float],
    e_first: int,
    e_last: int,
) -> dict[int, float]:
    """H(e): vintage of month-end e (L = its last month) from FIRST_E on; before that the first
    vintage with L = e - FALLBACK_LAG."""
    out: dict[int, float] = {}
    for e in range(e_first, e_last + 1):
        if e >= FIRST_E:
            r = vint.get(month_end(e))
            if not r:
                continue
            h = h_at(r, max(r))
        else:
            h = h_at(first, e - FALLBACK_LAG) if e - FALLBACK_LAG <= max(first) else None
        if h is not None:
            out[e] = h
    return out


def dose_latest(r: Mapping[int, float], e_first: int, e_last: int) -> dict[int, float]:
    """H(e) from one (today's) vintage with L = e - USUAL_LAG for every e."""
    out: dict[int, float] = {}
    for e in range(e_first, e_last + 1):
        h = h_at(r, e - USUAL_LAG)
        if h is not None:
            out[e] = h
    return out


def reindex(h: Mapping[int, float], lag: int = -1) -> dict[int, float]:
    """Decision month e -> wide28's row month m' = e - 1."""
    return {m + lag: v for m, v in h.items()}


def neg_rank(t: float, others: Sequence[float]) -> int:
    """Rank of t among others (1 = most negative t)."""
    return rank_high(-t, [-x for x in others])


def passes_neg(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b < 0 and t <= -2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def fetch() -> None:  # pragma: no cover - network
    import subprocess
    import time

    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(URL)

    from grimstrade.cache import cache_root

    out = cache_root() / P8V_DIR
    out.mkdir(parents=True, exist_ok=True)
    dates = vintage_dates()
    for i in range(0, len(dates), BATCH):
        chunk = dates[i : i + BATCH]
        path = out / f"{p8_id(SID)}_{chunk[0]}_{chunk[-1]}.csv"
        if path.exists():
            continue
        url = URL.format(ids=",".join([p8_id(SID)] * len(chunk)), dates=",".join(chunk))
        subprocess.run(["curl", "-s", "-f", "-m", "120", "-o", str(path), url], check=True)
        print(path.name, path.stat().st_size)
        time.sleep(3)


def load_vintages() -> dict[str, dict[int, float]]:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    vint: dict[str, dict[int, float]] = {}
    for p in sorted(p8_guard(cache_root() / P8V_DIR, "W51").glob(f"{p8_id(SID)}_*.csv")):
        vint.update(parse_vintages(p.read_text()))
    return vint


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2

    from grimstrade.cache import cache_root

    if FETCH:
        fetch()
        return
    root = cache_root()
    vint = load_vintages()
    first = vint[month_end(FIRST_E)]  # vintage as of 1996-12-31 = the 1996-12-06 release
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    lags = [mi_e - max(vint[month_end(mi_e)]) for mi_e in range(FIRST_E, LAST + 1)]
    h = dose_asknown(vint, first, mi(1968, 1), LAST)
    dose = reindex(h)
    full = sorted(dose)
    contiguous = full[-1] - full[0] + 1 == len(full)
    acf = acf1(dose, full)
    dv = np.array([dose[m] for m in full])
    endgap = abs(dv[-1] - dv[0]) / dv.std(ddof=1)

    def sp(**kw: object) -> Spec:
        base: dict[str, object] = {"h": 12, "lags": 12, "first": ROW_FIRST - 1}
        base["last"] = ROW_LAST - 1
        base.update(kw)
        return Spec(**base)  # type: ignore[arg-type]

    spec = sp()
    grows = {m: r for m, r in build(mkt, daily, spec).items() if m in dose}
    shift_ok = all(all((m - k) in dose for m in grows) for k in SHIFTS)
    print(
        f"vintages {len(vint)}; L lag (e - L) counts: "
        f"{ {k: lags.count(k) for k in sorted(set(lags))} }"
    )
    print(f"first vintage months {ym(min(first))} .. {ym(max(first))}")
    print(
        f"dose (decision e) {ym(full[0] + 1)} .. {ym(full[-1] + 1)}: {len(full)}, "
        f"contiguous {contiguous}"
    )
    print(f"gate rows {len(grows)} (e {ym(min(grows) + 1)} .. {ym(max(grows) + 1)})")
    print(f"lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; shifts defined {shift_ok}")
    family = "iaaft" if endgap > 1 else "phase"
    gating_surr = acf >= 0.8
    print(f"surrogate family: {family}; gating: {gating_surr}")
    if DRY:
        return
    sur = gatenull2.surrogate_doses(dose, family, N_SURR, SEED)
    b, t, nn = fit(grows, dose, spec)
    ts_shift = [fit(grows, dose, spec, k)[1] for k in SHIFTS]
    ts_surr = [fit(grows, s, spec)[1] for s in sur]
    r_shift, r_surr = neg_rank(t, ts_shift), neg_rank(t, ts_surr)
    ok = passes_neg(b, t, r_shift, r_surr if gating_surr else None)
    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, nn)]

    def cell(name: str, s: Spec, d: Mapping[int, float] = dose) -> None:
        rr = {m: r for m, r in build(mkt, daily, s).items() if m in d}
        cells.append((name, *fit(rr, d, s)))

    cell("Horizon 3 months (NW 3)", sp(h=3, lags=3))
    cell("Horizon 6 months (NW 6)", sp(h=6, lags=6))
    cell("No controls", sp(ctrl=()))
    cell("Without rv", sp(ctrl=("c12", "c1")))
    cell("As-known rows only (1996-12 .. 2024-10)", sp(first=FIRST_E - 1))
    latest = reindex(dose_latest(vint[LATEST], mi(1968, 1), LAST))
    cell("Latest-vintage dose (2025-11-30, L = e - 2)", spec, latest)
    cell("Rows 1991-01 .. 2007-12", sp(last=HALF - 2))
    cell("Rows 2008-01 .. 2024-10", sp(first=HALF - 1))
    cell("Without rows 2008-07 .. 2010-12", sp(drop=(GFC[0] - 1, GFC[1] - 1)))
    cell("Without rows 2020-03 .. 2021-06", sp(drop=(COVID[0] - 1, COVID[1] - 1)))
    rep = None
    if ok:
        rsp = sp(first=REP_FIRST - 1, last=REP_LAST - 1)
        rrows = {m: r for m, r in build(mkt, daily, rsp).items() if m in dose}
        rb, rt, rn = fit(rrows, dose, rsp)
        rr = neg_rank(rt, [fit(rrows, s, rsp)[1] for s in sur])
        rep = (rb, rt, rn, rr, rb < 0 and rt <= -2 and rr <= 2)
    ns, nu = null_stats(ts_shift), null_stats(ts_surr)
    lagcount = {k: lags.count(k) for k in sorted(set(lags))}
    lines = [
        "# W51 `card-credit`: results",
        "",
        "Card: `research/cards/wide-32.md`. Code: `research/lib/wide32.py`. One real run.",
        "Row months below are the card's decision month e (the code's m' plus 1).",
        "",
        f"- P8 vintages {len(vint)}; e - L counts {lagcount}.",
        f"- Dose defined e {ym(full[0] + 1)} .. {ym(full[-1] + 1)}; SD {dv.std(ddof=1):.4f}; "
        f"gate rows {nn}.",
        f"- Lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; surrogates `{family}`, "
        f"gating: {gating_surr}.",
        f"- **Gate: b {b:+.3f} % per unit of H over 12 months, t {t:+.2f}; rank of -t "
        f"{r_shift} of 41 (shifted), {r_surr} of 41 (surrogates). Pass: {ok}.**",
        "",
        "| Cell | b, % | t | Rows |",
        "|---|---:|---:|---:|",
    ]
    lines += [f"| {c[0]} | {c[1]:+.3f} | {c[2]:+.2f} | {c[3]} |" for c in cells]
    lines += ["", "| Null | SD | share \\|t\\|>=2 | 5% | 50% | 95% | min | max |"]
    lines += ["|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, s in (("Shifted (k 25..103)", ns), (f"Surrogates ({family})", nu)):
        lines.append(
            f"| {name} | {s['sd']:.2f} | {s['share2']:.2f} | {s['q05']:+.2f} | {s['q50']:+.2f} "
            f"| {s['q95']:+.2f} | {s['min']:+.2f} | {s['max']:+.2f} |"
        )
    pairs = list(zip(SHIFTS, ts_shift, strict=True))
    lines += ["", "Shifted t by k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in pairs)]
    lines += ["", "R51: " + ("not run (the gate failed)" if rep is None else str(rep))]
    text = "\n".join(lines) + "\n"
    (RESULTS / "card-credit.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
