"""Lane wide-31, gates W48 `inventory-build` and W49 `bank-births` (cards pushed before any number:
research/cards/wide-31.md and research/cards/wide-31b.md).

W48: does the US market earn less in the twelve months after fast real inventory growth? Dose:
yoy log growth of BEA real manufacturing and trade inventories (P8 BEA real manufacturing and trade
inventories (P8 copy)) minus its mean
over the previous 60 months. Row m enters at the end of m+3; outcome French Mkt-RF m+4 .. m+15.

W49: does it earn less after a wave of new commercial banks? Dose: ln(1 + twelve-month count of
de novo commercial banks, FDIC institutions file) minus its mean over the previous 60 months.
Row m enters at the end of m+4; outcome m+5 .. m+16.

Both predict b < 0 (ranks on -t). wide28's builder enters a row at the end of m'+1, so each dose
is re-indexed to m' = m + LAG (2 for W48, 3 for W49) and every window matches the card.

    DRY=1 uv run python -I research/lib/wide31.py w48   # counts, acf, end mismatch only
    uv run python -I research/lib/wide31.py w48         # the one real run -> results/
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import math
import os
import sys
import zipfile
from collections.abc import Iterable, Mapping
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import (  # noqa: E402
    FRENCH_PIN,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8path,
)
from wide27 import acf1, null_stats, parse_factors, ym  # noqa: E402
from wide27 import mi as mi  # noqa: E402
from wide28 import Spec, build, fit, parse_daily  # noqa: E402
from wide29 import heat, neg_rank, passes_neg  # noqa: E402
from wide30 import detrend, reindex  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
INVENTORY = p8path(
    "wide-31/<P8>/2026-12-02/BEA real manufacturing and trade inventories (P8 copy).csv"
)
FDIC_DIR = "wide-31/fdic/2026-12-02"
FACTORS = f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip"
DAILY = f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip"

LAST = mi(2025, 10)
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
COMMERCIAL = frozenset({"N", "NM", "SM"})


def parse_p8(text: str, last: int = LAST) -> dict[int, float]:
    """Month index -> value from a P8 graph CSV (date, value); blanks and '.' skipped."""
    out: dict[int, float] = {}
    for row in csv.reader(io.StringIO(text)):
        if len(row) < 2 or not row[0][:4].isdigit():
            continue
        v = row[1].strip()
        if v in ("", "."):
            continue
        k = mi(int(row[0][:4]), int(row[0][5:7]))
        if k <= last:
            out[k] = float(v)
    return out


def log_growth(x: Mapping[int, float], lag: int = 12) -> dict[int, float]:
    """G(m) = ln x(m) - ln x(m-lag), where both are present and positive."""
    out: dict[int, float] = {}
    for m, v in x.items():
        p = x.get(m - lag)
        if p is not None and p > 0 and v > 0:
            out[m] = math.log(v / p)
    return out


def _date(s: str | None) -> dt.date | None:
    if not s:
        return None
    mo, d, y = s.split("/")
    if int(y) >= 9999:
        return None
    return dt.date(int(y), int(mo), int(d))


def births(
    recs: Iterable[Mapping[str, object]],
    classes: frozenset[str] | None = COMMERCIAL,
    first: int = mi(1940, 1),
    last: int = LAST,
) -> dict[int, float]:
    """Month index -> count of de novo institutions (card wide-31b): class in `classes` (None:
    any), insured 0..365 days after establishment, not ended within 180 days of it. Every
    month first .. last is present (0 if none)."""
    out = {m: 0.0 for m in range(first, last + 1)}
    for r in recs:
        if classes is not None and str(r.get("BKCLASS") or "") not in classes:
            continue
        est = _date(str(r.get("ESTYMD") or ""))
        ins = _date(str(r.get("INSDATE") or ""))
        end = _date(str(r.get("ENDEFYMD") or ""))
        if est is None or ins is None:
            continue
        if not 0 <= (ins - est).days <= 365:
            continue
        if end is not None and (end - est).days <= 180:
            continue
        k = mi(est.year, est.month)
        if k in out:
            out[k] += 1.0
    return out


def w48_dose(inv: Mapping[int, float], lag: int = 12) -> dict[int, float]:
    return detrend(log_growth(inv, lag))


def _load_returns(root: Path) -> tuple[dict[int, float], dict[int, list[float]]]:
    with zipfile.ZipFile(root / FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    return mkt, daily


def _fdic(root: Path) -> list[dict[str, object]]:
    import json

    recs: list[dict[str, object]] = []
    for f in sorted((root / FDIC_DIR).glob("inst-*.json")):
        recs += [d["data"] for d in json.loads(f.read_text())["data"]]
    return recs


def main(gate: str) -> None:  # pragma: no cover - needs the cache
    import gatenull2

    from grimstrade.cache import cache_root

    root = cache_root()
    mkt, daily = _load_returns(root)
    alt: dict[str, dict[int, float]] = {}
    if gate == "w48":
        lag, seed, name, gid = 2, 2748, "inventory-build", "W48"
        rows_card = (mi(1991, 1), mi(2024, 7))
        rep_card = (mi(1973, 1), mi(1989, 12))
        inv = parse_p8(p8_guard(root / INVENTORY, "W48").read_text())
        src = (
            "BEA real manufacturing and trade inventories (P8 copy) months "
            f"{ym(min(inv))} .. {ym(max(inv))}: {len(inv)}"
        )
        base = w48_dose(inv)
        alt["Quarterly-growth dose ln I(m) - ln I(m-3), detrended"] = reindex(w48_dose(inv, 3), lag)
        drop_card = (mi(2008, 1), mi(2009, 12))
        drop_name = "Without rows 2008-01 .. 2009-12"
        extra_card = [("Rows 2010-01 .. 2024-07 (post-publication)", mi(2010, 1), rows_card[1])]
    elif gate == "w49":
        lag, seed, name, gid = 3, 2749, "bank-births", "W49"
        rows_card = (mi(1991, 1), mi(2024, 6))
        rep_card = (mi(1950, 1), mi(1989, 12))
        recs = _fdic(root)
        b = births(recs)
        src = (
            f"FDIC records {len(recs)}; births 1940-01 .. 2025-10: {int(sum(b.values()))} "
            f"(all classes {int(sum(births(recs, None).values()))})"
        )
        base = heat(b)
        alt["All classes (savings institutions included)"] = reindex(heat(births(recs, None)), lag)
        drop_card = (mi(2009, 1), mi(2013, 12))
        drop_name = "Without rows 2009-01 .. 2013-12"
        extra_card = []
    else:
        raise SystemExit("usage: wide31.py w48|w49")
    dose = reindex(base, lag)
    first, last = rows_card[0] + lag, rows_card[1] + lag
    full = sorted(dose)
    contiguous = full[-1] - full[0] + 1 == len(full)
    acf = acf1(dose, full)
    dv = np.array([dose[m] for m in full])
    endgap = abs(dv[-1] - dv[0]) / dv.std(ddof=1)
    spec = Spec(h=12, lags=12, first=first, last=last)
    grows = {m: r for m, r in build(mkt, daily, spec).items() if m in dose}
    shift_ok = all(all((m - k) in dose for m in grows) for k in SHIFTS)
    print(src)
    span = f"{ym(full[0] - lag)} .. {ym(full[-1] - lag)}"
    print(f"dose (card m) {span}: {len(full)}, contiguous {contiguous}")
    print(f"gate rows {len(grows)} (card m {ym(min(grows) - lag)} .. {ym(max(grows) - lag)})")
    print(f"lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; shifts defined {shift_ok}")
    family = "iaaft" if endgap > 1 else "phase"
    gating_surr = acf >= 0.8
    print(f"surrogate family: {family}; gating: {gating_surr}")
    if DRY:
        return
    sur = gatenull2.surrogate_doses(dose, family, N_SURR, seed)
    bb, t, nn = fit(grows, dose, spec)
    ts_shift = [fit(grows, dose, spec, k)[1] for k in SHIFTS]
    ts_surr = [fit(grows, s, spec)[1] for s in sur]
    r_shift, r_surr = neg_rank(t, ts_shift), neg_rank(t, ts_surr)
    ok = passes_neg(bb, t, r_shift, r_surr if gating_surr else None)
    cells: list[tuple[str, float, float, int]] = [("Gate", bb, t, nn)]

    def cell(label: str, sp: Spec, d: Mapping[int, float] = dose) -> None:
        rr = {m: r for m, r in build(mkt, daily, sp).items() if m in d}
        cells.append((label, *fit(rr, d, sp)))

    half = mi(2008, 1) + lag
    cell("Horizon 3 months (NW 3)", Spec(h=3, lags=3, first=first, last=last))
    cell("Horizon 6 months (NW 6)", Spec(h=6, lags=6, first=first, last=last))
    cell("No controls", Spec(h=12, lags=12, ctrl=(), first=first, last=last))
    cell("Without rv", Spec(h=12, lags=12, ctrl=("c12", "c1"), first=first, last=last))
    for label, d in alt.items():
        cell(label, spec, d)
    cell(f"Rows {ym(rows_card[0])} .. 2007-12", Spec(h=12, lags=12, first=first, last=half - 1))
    cell(f"Rows 2008-01 .. {ym(rows_card[1])}", Spec(h=12, lags=12, first=half, last=last))
    for label, a, z in extra_card:
        cell(label, Spec(h=12, lags=12, first=a + lag, last=z + lag))
    drop = (drop_card[0] + lag, drop_card[1] + lag)
    cell(drop_name, Spec(h=12, lags=12, drop=drop, first=first, last=last))
    rep = None
    if ok:
        rsp = Spec(h=12, lags=12, first=rep_card[0] + lag, last=rep_card[1] + lag)
        rrows = {m: r for m, r in build(mkt, daily, rsp).items() if m in dose}
        rb, rt, rn = fit(rrows, dose, rsp)
        rr = neg_rank(rt, [fit(rrows, s, rsp)[1] for s in sur])
        rep = (rb, rt, rn, rr, rb < 0 and rt <= -2 and rr <= 2)
    ns, nu = null_stats(ts_shift), null_stats(ts_surr)
    card = "wide-31.md" if gate == "w48" else "wide-31b.md"
    lines = [
        f"# {gid} `{name}`: results",
        "",
        f"Card: `research/cards/{card}`. Code: `research/lib/wide31.py {gate}`. One real run.",
        f"Row months below are the card's m (the code's m' minus {lag}).",
        "",
        f"- {src}; dose SD {dv.std(ddof=1):.3f}; gate rows {nn}.",
        f"- Lag-1 acf {acf:.3f}; |end - start| / SD {endgap:.2f}; surrogates `{family}`, "
        f"gating: {gating_surr}.",
        f"- **Gate: b {bb:+.3f} % per unit of H over 12 months, t {t:+.2f}; rank of -t "
        f"{r_shift} of 41 (shifted), {r_surr} of 41 (surrogates). Pass: {ok}.**",
        "",
        "| Cell | b, % | t | Rows |",
        "|---|---:|---:|---:|",
    ]
    lines += [f"| {c[0]} | {c[1]:+.3f} | {c[2]:+.2f} | {c[3]} |" for c in cells]
    lines += ["", "| Null | SD | share \\|t\\|>=2 | 5% | 50% | 95% | min | max |"]
    lines += ["|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label, s in (("Shifted (k 25..103)", ns), (f"Surrogates ({family})", nu)):
        lines.append(
            f"| {label} | {s['sd']:.2f} | {s['share2']:.2f} | {s['q05']:+.2f} | {s['q50']:+.2f} "
            f"| {s['q95']:+.2f} | {s['min']:+.2f} | {s['max']:+.2f} |"
        )
    pairs = list(zip(SHIFTS, ts_shift, strict=True))
    lines += ["", "Shifted t by k: " + ", ".join(f"{k}: {x:+.2f}" for k, x in pairs)]
    rid = gid.replace("W", "R")
    lines += ["", f"{rid}: " + ("not run (the gate failed)" if rep is None else str(rep))]
    text = "\n".join(lines) + "\n"
    (RESULTS / f"{name}.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
