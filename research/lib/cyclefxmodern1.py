"""Lane cycle-fx-modern-1, step 1: the as-known relative output gap of 21 currencies against the
dollar (card pushed before any number: research/cards/cycle-fx-modern-1.md). Dose only: coverage,
autocorrelation, cross-currency correlation, N_eff and analytic power. No return is computed:
the exchange-rate and policy-rate files are read for **presence** of a value only, after their
sha256 is checked (data-wide-4's manifest; the bis-vintage snapshot's complete.json).

Source of the dose: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas
(Fernandez, Koenig and Nikolsko-Rzhevskyy 2011); underlying data OECD Main Economic Indicators.
Files cached by inputs-wide-1 (sha256 checked against its manifest; never committed). Coverage
of BIS US-dollar exchange rates (data-wide-4's copy) and BIS policy rates (bis-vintage snapshot).

    uv run python -I research/lib/p8audit.py research/lib/cyclefxmodern1.py
        -> research/results/cycle-fx-modern-1.md
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import sys
import zipfile
from collections.abc import Iterable, Mapping
from pathlib import Path
from statistics import NormalDist

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from moneyasknown1 import Levels, Vintages, check_manifest, mi  # noqa: E402

RESULTS = HERE.parent / "results"
DALLAS = "inputs-wide-1/2026-12-08"
XRU_BASE = "data-wide-4/2026-12-08"  # folder of data-wide-4's manifest.jsonl
XRU_FILE = f"{XRU_BASE}/files/bis-xru/WS_XRU_csv_flat.zip"
CBPOL_FILE = "bis-vintage/2026-12-09/WS_CBPOL_csv_flat.zip"
# ISO3 -> (Dallas Fed folder, BIS area code); Luxembourg out (franc at par with Belgium's)
COUNTRIES = {
    "AUS": ("australia", "AU"), "AUT": ("austria", "AT"), "BEL": ("belgium", "BE"),
    "CAN": ("canada", "CA"), "FIN": ("finland", "FI"), "FRA": ("france", "FR"),
    "DEU": ("germany", "DE"), "GRC": ("greece", "GR"), "IRL": ("ireland", "IE"),
    "ITA": ("italy", "IT"), "JPN": ("japan", "JP"), "MEX": ("mexico", "MX"),
    "NLD": ("netherlands", "NL"), "NZL": ("newzealand", "NZ"), "NOR": ("norway", "NO"),
    "PRT": ("portugal", "PT"), "ESP": ("spain", "ES"), "SWE": ("sweden", "SE"),
    "CHE": ("switzerland", "CH"), "TUR": ("turkey", "TR"), "GBR": ("uk", "GB"),
}  # fmt: skip
US = ("us", "US")
FIRST = mi(1974, 1)  # first decision month
LAST = mi(1998, 11)  # last decision month (outcome month 1998-12)
UNSEEN_LAST = mi(1982, 12)  # decision months <= this: before the paper's 1983-2016 sample
TREND_Q = 40  # trailing quarters of the one-sided trend
AVG_Q = 4  # seasonal guard: four-quarter average
MAX_AGE = 6  # newest issue v must satisfy m - MAX_AGE <= v <= m - 1
MIN_PAIR = 120  # shared months for a pairwise correlation
MIN_PAIR_UNSEEN = 60  # the unseen part has only 108 months
N_MECH = 150  # mechanisms on main 24681687 (ledgerconsistency1 recount)
IRS = (0.15, 0.30, 0.50)

Panel = dict[str, dict[int, float]]  # currency -> decision month -> value


# ---------------------------------------------------------------- the dose


def chain(vint: Vintages, v: int) -> dict[int, float]:
    """C_v(q): ln levels of issue v for its own quarters; earlier quarters chained back with the
    one-quarter growth from the newest issue on or before v holding both quarters. Stops at the
    first quarter no such issue covers."""
    own = vint[v]
    out = {q: math.log(x) for q, x in own.items()}
    older = sorted((u for u in vint if u <= v), reverse=True)
    q = min(own)
    while True:
        g = None
        for u in older:
            lv = vint[u]
            if q in lv and q - 1 in lv:
                g = math.log(lv[q]) - math.log(lv[q - 1])
                break
        if g is None:
            return out
        out[q - 1] = out[q] - g
        q -= 1


def gap(c: Mapping[int, float], last: int) -> float | None:
    """S(L) minus the trailing least-squares line of S on q at L, S the four-quarter average of
    the chain, over q = L - 39 .. L; None unless all values exist."""
    qs = range(last - TREND_Q + 1, last + 1)
    s = []
    for q in qs:
        w = [c.get(j) for j in range(q - AVG_Q + 1, q + 1)]
        if any(x is None for x in w):
            return None
        s.append(sum(w) / AVG_Q)  # type: ignore[arg-type]
    t = np.arange(TREND_Q, dtype=float)
    b, a = np.polyfit(t, np.asarray(s), 1)
    return float(s[-1] - (a + b * t[-1]))


def issue_gaps(vint: Vintages) -> dict[int, float]:
    """Issue month -> G(v) (issues where the gap exists)."""
    out = {}
    for v in sorted(vint):
        lv: Levels = vint[v]
        if not lv:
            continue
        g = gap(chain(vint, v), max(lv))
        if g is not None:
            out[v] = g
    return out


def as_known(gaps: Mapping[int, float], m: int) -> float | None:
    """The gap of the newest issue v with m - MAX_AGE <= v <= m - 1 (issue v counts from v + 1)."""
    ok = [v for v in gaps if m - MAX_AGE <= v <= m - 1]
    return gaps[max(ok)] if ok else None


def relative_dose(
    gaps: Mapping[str, Mapping[int, float]], us: Mapping[int, float], months: Iterable[int]
) -> Panel:
    """x_i(m) = G_i(v_i(m)) - G_US(v_US(m)) where both exist."""
    ms = list(months)
    out: Panel = {}
    for c, g in gaps.items():
        row = {}
        for m in ms:
            a, b = as_known(g, m), as_known(us, m)
            if a is not None and b is not None:
                row[m] = a - b
        out[c] = row
    return out


# ---------------------------------------------------------------- dose statistics


def acf1(d: Mapping[int, float], step: int = 1) -> tuple[float, int]:
    """Lag-`step` autocorrelation of one currency's dose (own mean removed), pairs (m, m + step)
    both present; (rho, number of values)."""
    xs = np.array(list(d.values()), dtype=float)
    if len(xs) < 3:
        return float("nan"), len(xs)
    mu = xs.mean()
    num = sum((d[m] - mu) * (d[m + step] - mu) for m in d if m + step in d)
    den = float(((xs - mu) ** 2).sum())
    return (float(num / den) if den > 0 else float("nan")), len(xs)


def pooled_acf1(p: Panel, step: int = 1) -> float:
    num = den = 0.0
    for d in p.values():
        if len(d) < 3:
            continue
        mu = float(np.mean(list(d.values())))
        num += sum((d[m] - mu) * (d[m + step] - mu) for m in d if m + step in d)
        den += sum((x - mu) ** 2 for x in d.values())
    return num / den if den > 0 else float("nan")


def mean_pair_corr(p: Panel, need: int = MIN_PAIR) -> tuple[float, int]:
    """Mean correlation over currency pairs with at least `need` shared months; (c, pairs)."""
    cs = [c for c in p if p[c]]
    rs = []
    for i, a in enumerate(cs):
        for b in cs[i + 1 :]:
            ms = sorted(set(p[a]) & set(p[b]))
            if len(ms) < need:
                continue
            x = np.array([p[a][m] for m in ms])
            y = np.array([p[b][m] for m in ms])
            if x.std() > 0 and y.std() > 0:
                rs.append(float(np.corrcoef(x, y)[0, 1]))
    return (float(np.mean(rs)) if rs else float("nan")), len(rs)


def month_demean(p: Panel) -> Panel:
    """x minus the month's cross-currency mean (shown only; not credited)."""
    by: dict[int, list[float]] = {}
    for d in p.values():
        for m, x in d.items():
            by.setdefault(m, []).append(x)
    mu = {m: sum(v) / len(v) for m, v in by.items()}
    return {c: {m: x - mu[m] for m, x in d.items()} for c, d in p.items()}


def m_eff(m: int, c: float) -> float:
    return m / (1 + (m - 1) * c) if 1 + (m - 1) * c > 0 else float(m)


def n_eff(p: Panel, step: int = 1, need: int = MIN_PAIR) -> dict[str, float]:
    """turnover-xc-1's rule: dose years x M_eff, capped by sum_i T_i (1 - rho_i) / (1 + rho_i)."""
    p = {c: d for c, d in p.items() if len(d) >= 3}
    months = sorted({m for d in p.values() for m in d})
    years = len(months) / 12.0
    c, pairs = mean_pair_corr(p, need)
    me = m_eff(len(p), c)
    cap = 0.0
    rhos = []
    for d in p.values():
        r, t = acf1(d, step)
        r = min(max(r, 0.0), 0.999) if not math.isnan(r) else 0.0
        rhos.append(r)
        cap += t * (1 - r) / (1 + r)
    raw = years * me
    return {
        "currencies": len(p),
        "rows": sum(len(d) for d in p.values()),
        "months": len(months),
        "years": years,
        "c": c,
        "pairs": pairs,
        "m_eff": me,
        "rho_pooled": pooled_acf1(p, step),
        "rho_median": float(np.median(rhos)) if rhos else float("nan"),
        "raw": raw,
        "cap": cap,
        "n_eff": min(raw, cap),
    }


def z_bar(n_mech: int = N_MECH) -> float:
    return NormalDist().inv_cdf(1 - 0.10 / n_mech)


def power(ir: float, neff: float, z: float) -> float:
    """Phi(IR x sqrt(N_eff) / 1.08 - z) (triage-2/3's analytic method)."""
    return NormalDist().cdf(ir * math.sqrt(neff) / 1.08 - z)


def quarterly(p: Panel) -> Panel:
    """One row per currency per quarter: decision months March, June, September, December."""
    return {c: {m: x for m, x in d.items() if m % 3 == 2} for c, d in p.items()}


def restrict(
    p: Panel, keep: Mapping[str, set[int]] | None = None, last: int | None = None
) -> Panel:
    out: Panel = {}
    for c, d in p.items():
        k = keep.get(c, set()) if keep is not None else None
        out[c] = {
            m: x for m, x in d.items() if (k is None or m in k) and (last is None or m <= last)
        }
    return out


# ---------------------------------------------------------------- presence of rates and spot


def present_months(
    lines: Iterable[str], filt: Mapping[str, str], period_len: int = 7
) -> dict[str, set[int]]:
    """BIS flat csv: area code -> month indexes with a non-empty value, for rows whose dimension
    codes match `filt` (e.g. {"FREQ": "M", "COLLECTION": "E"}). Values are never parsed."""
    rd = csv.reader(lines)
    head = [h.split(":", 1)[0].strip() for h in next(rd)]
    ix = {h: i for i, h in enumerate(head)}
    out: dict[str, set[int]] = {}
    for r in rd:
        if len(r) <= ix["OBS_VALUE"]:
            continue
        if any(r[ix[k]].split(":", 1)[0].strip() != v for k, v in filt.items()):
            continue
        if r[ix["OBS_VALUE"]].strip() in ("", "NaN", "NA"):
            continue
        t = r[ix["TIME_PERIOD"]].split(":", 1)[0].strip()
        if len(t) != period_len:
            continue
        area = r[ix["REF_AREA"]].split(":", 1)[0].strip()
        out.setdefault(area, set()).add(mi(int(t[:4]), int(t[5:7])))
    return out


def primary_months(
    code: str, spot: Mapping[str, set[int]], rate: Mapping[str, set[int]], months: Iterable[int]
) -> set[int]:
    """Decision months m where X(m - 12), X(m), X(m + 1) and both policy rates at m exist."""
    s, r = spot.get(code, set()), rate.get(code, set())
    ru = rate.get("US", set())
    return {m for m in months if {m - 12, m, m + 1} <= s and m in r and m in ru}


# ---------------------------------------------------------------- run


def check_snapshot_file(path: Path) -> None:
    """sha256 of a bis-vintage bulk file against its own snapshot's complete.json."""
    done = json.loads((path.parent / "complete.json").read_text())
    want = done["files"].get(path.name)
    if want is None or hashlib.sha256(path.read_bytes()).hexdigest() != want:
        raise SystemExit(f"sha256 mismatch or not in complete.json: {path.name}")


def check_bis(root: Path) -> None:
    """Both BIS files checked before they are read: exchange rates against data-wide-4's
    manifest, policy rates against the bis-vintage snapshot's complete.json."""
    check_manifest(root / XRU_BASE, [root / XRU_FILE])
    check_snapshot_file(root / CBPOL_FILE)


def _zip_lines(path: Path) -> Iterable[str]:  # pragma: no cover - needs the cache
    with zipfile.ZipFile(path) as zf, zf.open(zf.namelist()[0]) as f:
        yield from io.TextIOWrapper(f, "utf-8")


def fmt(s: Mapping[str, float], z: float) -> str:
    pw = " / ".join(f"{power(ir, s['n_eff'], z):.3f}" for ir in IRS)
    return (
        f"| {int(s['currencies'])} | {int(s['rows']):,} | {int(s['months'])} | {s['c']:.3f} "
        f"({int(s['pairs'])}) | {s['m_eff']:.2f} | {s['rho_pooled']:.3f} / {s['rho_median']:.3f} "
        f"| {s['raw']:.0f} | {s['cap']:.0f} | **{s['n_eff']:.0f}** | {pw} |"
    )


def main() -> None:  # pragma: no cover - needs the cache
    from ipasknown1 import load_vint

    from grimstrade.cache import cache_root

    root = cache_root()
    base = root / DALLAS
    months = range(FIRST, LAST + 1)
    us = issue_gaps(load_vint(base, US[0]))
    gaps = {c: issue_gaps(load_vint(base, f)) for c, (f, _) in COUNTRIES.items()}
    x = relative_dose(gaps, us, months)
    check_bis(root)
    spot = present_months(_zip_lines(root / XRU_FILE), {"FREQ": "M", "COLLECTION": "E"})
    rate = present_months(_zip_lines(root / CBPOL_FILE), {"FREQ": "M"})
    keep = {c: primary_months(code, spot, rate, months) for c, (_, code) in COUNTRIES.items()}
    z = z_bar()
    designs = {
        "all dose rows 1974-01..1998-11": x,
        "**primary rows** (dose, both rates, spot m-12, m, m+1)": restrict(x, keep),
        "primary rows, unseen part 1974-01..1982-12": restrict(x, keep, UNSEEN_LAST),
    }
    need = dict.fromkeys(designs, MIN_PAIR)
    need["primary rows, unseen part 1974-01..1982-12"] = MIN_PAIR_UNSEEN
    lines = [
        "# cycle-fx-modern-1: dose-only statistics (no return computed)",
        "",
        f"Bar z = {z:.3f} (0.10 / {N_MECH} mechanisms). Power = Phi(IR sqrt(N_eff) / 1.08 - z) at "
        "IR 0.15 / 0.30 / 0.50. N_eff = dose years x M_eff, capped by sum_i T_i (1 - rho_i) / "
        "(1 + rho_i); c over pairs with >= 120 shared months (unseen part: >= 60; "
        "quarterly: a third of that; quarterly rho at lag 3 months).",
        "",
        "## Monthly rows",
        "",
        "| Design | Cur. | Rows | Months | c (pairs) | M_eff | rho pooled / median | years x M_eff "
        "| cap | N_eff | Power 0.15 / 0.30 / 0.50 |",
        "|---|---:|---:|---:|---|---:|---|---:|---:|---:|---|",
    ]
    for name, p in designs.items():
        lines.append(f"| {name} " + fmt(n_eff(p, need=need[name]), z))
    lines += ["", "## Quarterly sampling (sensitivity: decision months Mar, Jun, Sep, Dec)", ""]
    lines += lines[6:8]
    for name, p in designs.items():
        lines.append(f"| {name} " + fmt(n_eff(quarterly(p), step=3, need=need[name] // 3), z))
    lines += ["", "## Month effects removed (shown, NOT credited)", ""]
    lines += lines[6:8]
    for name, p in designs.items():
        lines.append(f"| {name} " + fmt(n_eff(month_demean(p), need=need[name]), z))
    lines += [
        "",
        "## Coverage per currency (primary rows; first and last decision month)",
        "",
        "| Currency | Dose rows | Primary rows | First | Last | rho (monthly) |",
        "|---|---:|---:|---|---|---:|",
    ]
    prim = designs["**primary rows** (dose, both rates, spot m-12, m, m+1)"]
    for c in COUNTRIES:
        d, pr = x[c], prim[c]
        first = min(pr) if pr else None
        last = max(pr) if pr else None
        r, _ = acf1(pr) if len(pr) >= 3 else (float("nan"), 0)

        def ym(v: int | None) -> str:
            return "-" if v is None else f"{v // 12}-{v % 12 + 1:02d}"

        lines.append(f"| {c} | {len(d)} | {len(pr)} | {ym(first)} | {ym(last)} | {r:.3f} |")
    RESULTS.mkdir(exist_ok=True)
    out = RESULTS / "cycle-fx-modern-1.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":  # pragma: no cover
    main()
