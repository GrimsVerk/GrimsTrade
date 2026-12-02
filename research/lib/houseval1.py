"""Lane house-value-1: gate W56 `house-value` (research/cards/house-value-1.md; rule pushed
before this script's first run) and its replication R56 on JST R6.

Does a country's market lag its peers over the twelve months after its house prices stood high
relative to household income (against its own trailing ten-year mean)? Dose: the log gap of
HPI / PDI from the Dallas Fed International House Price Database (IHPD) release known at the
end of decision quarter d (release label <= d - 2 and the file's own modified date <= the last
day of d; before the first such release, the first archived release hp1102 with L = d - 3),
demeaned across markets by quarter. Outcome: the country's French USD market minus the other
gate markets' mean, twelve months after d. hh-credit-1's design (W53), reused by import from
`hhcredit1`, `hhcredit1_r53`, `corpcredit1` and `houseprice1` (none edited).

Descriptive only: no strategy, no backtest. Nothing after 2025-10 and no release dated after
2025-11-30 is used. The cached files are untrusted downloads: run with `python -I`.

    DRY=1 uv run python -I research/lib/houseval1.py   # counts, dating, acf, rows per shift
    uv run python -I research/lib/houseval1.py         # the one real run -> results/
    R56=1 uv run python -I research/lib/houseval1.py   # replication, only after a pass

The IHPD files were fetched with curl (default UA, 2 s apart) into the cache folder
`house-value-1/raw/hpYYQQ.xlsx`. Pure functions are tested offline in tests/test_houseval1.py.
"""

from __future__ import annotations

import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpcredit1 as cc  # noqa: E402
import hhcredit1 as h  # noqa: E402
import hhcredit1_r53 as r53  # noqa: E402
import houseprice1 as hp  # noqa: E402
from datawide2 import read_xlsx_rows  # noqa: E402
from wide25 import excess, null_stats, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
R56 = bool(os.environ.get("R56"))
RAW = "house-value-1/raw"
FIRST_RELEASE = "hp1102"
CUTOFF = "2025-11-30"  # no release dated later is used
KNOWN_LAG = 2  # a release labelled Q is usable from the end of Q + 2
FALLBACK_LAG = 3  # quarters, before the first as-known release
WINDOW = 40  # quarters: trailing ten-year mean
HP_LAMBDA = 400_000.0
SEED = 5656
SEED_R56 = 5657
WINDOW_R56 = 10  # years

DROPPED = ("AT", "HK", "SG")  # not in the IHPD
MARKETS = tuple(c for c in h.MARKETS if c not in DROPPED)
NAMES = {
    "Australia": "AU", "Belgium": "BE", "Canada": "CA", "Switzerland": "CH", "Germany": "DE",
    "Denmark": "DK", "Spain": "ES", "Finland": "FI", "France": "FR", "UK": "GB",
    "Ireland": "IE", "Italy": "IT", "Japan": "JP", "Netherlands": "NL", "Norway": "NO",
    "New Zealand": "NZ", "Sweden": "SE", "US": "US",
}  # fmt: skip
ROW_FIRST, ROW_LAST = h.qi(1985, 3), h.ROW_LAST
HALF = h.HALF


@dataclass(frozen=True)
class Release:
    name: str  # hpYYQQ
    label: int  # quarter index of the release label (its last data quarter)
    modified: str  # YYYY-MM-DD from docProps/core.xml
    ratio: dict[str, h.Series]  # market -> quarter -> 100 ln(HPI / PDI)
    real: dict[str, h.Series]  # market -> quarter -> 100 ln(RHPI)


# --- parsing ---


def label_of(name: str) -> int:
    """hpYYQQ -> quarter index of 20YY Q(QQ)."""
    m = re.fullmatch(r"hp(\d\d)0([1-4])", name)
    if not m:
        raise ValueError(name)
    return h.qi(2000 + int(m.group(1)), int(m.group(2)))


def period(s: object) -> int | None:
    """'1975:Q1' -> quarter index."""
    m = re.fullmatch(r"\s*(\d{4}):Q([1-4])\s*", str(s))
    return h.qi(int(m.group(1)), int(m.group(2))) if m else None


def sheet_series(rows: Sequence[Sequence[object]]) -> dict[str, dict[int, float]]:
    """{market: {quarter: value}} of one IHPD sheet: the header row is the first with more
    than three strings; periods in column A; only the NAMES columns, positive numbers only."""
    hi = next(i for i, r in enumerate(rows) if r and sum(isinstance(x, str) for x in r) > 3)
    cols = {
        j: NAMES[str(c).strip()]
        for j, c in enumerate(rows[hi])
        if isinstance(c, str) and c.strip() in NAMES
    }
    out: dict[str, dict[int, float]] = {c: {} for c in cols.values()}
    for r in rows[hi + 1 :]:
        q = period(r[0]) if r else None
        if q is None:
            continue
        for j, c in cols.items():
            v = r[j] if j < len(r) else None
            if isinstance(v, (int, float)) and v > 0:
                out[c][q] = float(v)
    return out


def log_ratio(num: Mapping[int, float], den: Mapping[int, float]) -> h.Series:
    """100 ln(num / den) on the quarters where both are positive."""
    return {q: 100.0 * math.log(v / den[q]) for q, v in num.items() if den.get(q, 0.0) > 0}


def modified_date(path: Path) -> str:  # pragma: no cover - needs the cache
    ns = "{http://purl.org/dc/terms/}modified"
    with zipfile.ZipFile(path) as z:
        el = ET.fromstring(z.read("docProps/core.xml")).find(ns)
    return (el.text or "")[:10] if el is not None else "9999-12-31"


def load_release(path: Path) -> Release:  # pragma: no cover - needs the cache
    with zipfile.ZipFile(path) as z:
        nsm = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        names = [str(s.get("name")).strip() for s in wb.iter(f"{nsm}sheet")]
    sh = {n: read_xlsx_rows(path, names.index(n)) for n in ("HPI", "PDI", "RHPI")}
    hpi, pdi, rhpi = (sheet_series(sh[k]) for k in ("HPI", "PDI", "RHPI"))
    ratio = {c: log_ratio(hpi[c], pdi.get(c, {})) for c in hpi}
    real = {c: {q: 100.0 * math.log(v) for q, v in s.items()} for c, s in rhpi.items()}
    return Release(path.stem, label_of(path.stem), modified_date(path), ratio, real)


def load_releases() -> list[Release]:  # pragma: no cover - needs the cache
    return sorted(
        (load_release(p) for p in sorted((h.cache() / RAW).glob("hp????.xlsx"))),
        key=lambda r: r.label,
    )


# --- dose ---


def known(releases: Sequence[Release], d: int) -> Release | None:
    """The latest release (by label) with label <= d - KNOWN_LAG and modified date on or before
    the last day of d and on or before CUTOFF."""
    end = min(h.qend_date(d), CUTOFF)
    ok = [r for r in releases if r.label <= d - KNOWN_LAG and r.modified <= end]
    return max(ok, key=lambda r: r.label) if ok else None


def latest_release(releases: Sequence[Release]) -> Release:
    """The newest release (by label) whose file is dated on or before CUTOFF (train cut; set
    at review: the card named hp2504, dated 2026-04-10, past the cut)."""
    return max((r for r in releases if r.modified <= CUTOFF), key=lambda r: r.label)


def gap(s: Mapping[int, float], last: int, window: int = WINDOW) -> float | None:
    """s(last) minus the mean of s(last - window + 1 .. last); all quarters needed."""
    qs_ = range(last - window + 1, last + 1)
    if any(q not in s for q in qs_):
        return None
    return s[last] - sum(s[q] for q in qs_) / window


def hp_trend_end(y: Sequence[float], lam: float = HP_LAMBDA) -> float:
    """Last value of the HP trend of y (two-sided on y; used on data up to L only, so the end
    point is one-sided)."""
    n = len(y)
    dd = np.zeros((n - 2, n))
    for i in range(n - 2):
        dd[i, i : i + 3] = (1.0, -2.0, 1.0)
    tr = np.linalg.solve(np.eye(n) + lam * dd.T @ dd, np.asarray(y, dtype=float))
    return float(tr[-1])


def hp_gap(s: Mapping[int, float], last: int, min_len: int = WINDOW) -> float | None:
    """s(last) minus the end of the HP trend of s over its contiguous quarters up to last."""
    if last not in s:
        return None
    q = last
    while q - 1 in s:
        q -= 1
    if last - q + 1 < min_len:
        return None
    y = [s[k] for k in range(q, last + 1)]
    return y[-1] - hp_trend_end(y)


def doses(
    releases: Sequence[Release],
    field: str = "ratio",
    how: str = "mean",
    d0: int = 0,
    d1: int = h.LAST_D,
) -> dict[str, dict[int, float]]:
    """g(i, d) as known at d: the known release at L = its last quarter for that market; before
    any release is known, FIRST_RELEASE at L = d - FALLBACK_LAG."""
    first = next(r for r in releases if r.name == FIRST_RELEASE)
    f = gap if how == "mean" else hp_gap
    out: dict[str, dict[int, float]] = {c: {} for c in MARKETS}
    for d in range(d0, d1 + 1):
        rel = known(releases, d)
        for c in MARKETS:
            if rel is not None:
                s = getattr(rel, field).get(c, {})
                v = f(s, max(s)) if s else None
            else:
                s = getattr(first, field).get(c, {})
                last = d - FALLBACK_LAG
                v = f(s, last) if s and last <= max(s) else None
            if v is not None:
                out[c][d] = v
    return out


def dose_fixed(
    s: Mapping[int, float], d0: int, d1: int, lag: int = h.USUAL_LAG
) -> dict[int, float]:
    out: dict[int, float] = {}
    for d in range(d0, d1 + 1):
        v = gap(s, d - lag)
        if v is not None:
            out[d] = v
    return out


def restrict(x: Mapping[str, Mapping[int, float]]) -> dict[str, dict[int, float]]:
    return {c: dict(x[c]) for c in MARKETS if c in x}


# --- R56 ---


def p2r_gap(yd: r53.Panel, window: int = WINDOW_R56) -> r53.Panel:
    """g(i, s) = 100 [-ln yd(s) - mean of -ln yd(s - window + 1 .. s)] (all years needed)."""
    out: r53.Panel = {}
    for iso, s in yd.items():
        lp = {y: -100.0 * math.log(v) for y, v in s.items() if v > 0}
        out[iso] = {}
        for y in lp:
            ys = range(y - window + 1, y + 1)
            if all(k in lp for k in ys):
                out[iso][y] = lp[y] - sum(lp[k] for k in ys) / window
    return out


def run_r56() -> None:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    v = ["housing_rent_yd", "eq_tr", "bill_rate", "cpi"]
    j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), v)
    p = {k: {iso: {d.year: x for d, x in ser} for iso, ser in j[k].items()} for k in v}
    dose = h.demean(p2r_gap(p["housing_rent_yd"]))
    ex = jg.excess(p["eq_tr"], p["bill_rate"])
    clean: r53.Panel = {}
    for iso, s in ex.items():
        hyper = jg.hyper_years(p["cpi"].get(iso, {}))
        clean[iso] = {y: val for y, val in s.items() if not jg.dropped(iso, y, hyper)}
    e = r53.relative(clean)
    rows = r53.rows_for(e, dose)
    b, t, n = r53.fit(rows, dose)
    st = [r53.fit(rows, s)[1] for s in h.surrogates(dose, seed=SEED_R56)]
    r = h.rank_low(t, st)
    ok = b < 0 and t <= -2 and r <= 2
    lines = [
        f"# R56 `house-value` replication on JST R6, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"
    ]
    lines += [
        "",
        f"**b {h.fmt(b, 3)}% per pp of D, DK t {h.fmt(t)}, rows {n}; -t rank {r} of "
        f"{1 + len(st)} IAAFT surrogates; R56 {'PASS' if ok else 'FAIL'}.**",
        "",
        f"IAAFT surrogate null (seed {SEED_R56}): {h.spread(null_stats(st))}.",
        "",
    ]
    (RESULTS / "house-value-r56.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


# --- run ---


def main() -> None:  # pragma: no cover - needs the cache
    if R56:
        run_r56()
        return
    rels = load_releases()
    dose = h.demean(doses(rels))
    rets_all, rf = h.load_rets(0)
    rets = restrict(rets_all)
    e = excess(rets)
    spec = h.Spec(d0=ROW_FIRST)
    rows = h.base_rows(e, dose, spec)
    sd_d = float(np.std([dose[r[0]][r[1]] for r in rows], ddof=1))
    first_ak = next(d for d in range(0, h.LAST_D + 1) if known(rels, d) is not None)
    lags: dict[int, int] = {}
    used: dict[str, int] = {}
    for d in range(first_ak, h.LAST_D + 1):
        rel = known(rels, d)
        assert rel is not None
        used[rel.name] = used.get(rel.name, 0) + 1
        for c in MARKETS:
            s = rel.ratio.get(c, {})
            if s:
                lags[d - max(s)] = lags.get(d - max(s), 0) + 1
    lines = [f"# W56 `house-value` (house-value-1), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"]
    lines += ["", "## Counts (dry run)", ""]
    lines.append(
        f"Releases cached {len(rels)} ({rels[0].name} .. {rels[-1].name}); modified dates "
        + ", ".join(f"{r.name} {r.modified}" for r in rels)
        + "."
    )
    lines.append("")
    lines.append(
        f"First as-known decision quarter {h.qs(first_ak)}; releases used (quarters): "
        + ", ".join(f"{k} {n}" for k, n in sorted(used.items()))
        + ". Lag d - L over market-quarters: "
        + ", ".join(f"{k} quarters: {n}" for k, n in sorted(lags.items()))
        + "."
    )
    lines += ["", "| Market | dose quarters | rows | first-last row d |", "|---|---:|---:|---|"]
    for c in MARKETS:
        rr = [r[1] for r in rows if r[0] == c]
        span = f"{h.qs(min(rr))}-{h.qs(max(rr))}" if rr else "-"
        lines.append(f"| {c} | {len(dose[c])} | {len(rr)} | {span} |")
    ak = sum(1 for r in rows if r[1] >= first_ak)
    w55 = h.demean(restrict(hp.doses(cc.load_vintages(hp.ALFRED_DIR, hp.sid))))
    both = [(dose[r[0]][r[1]], w55[r[0]][r[1]]) for r in rows if r[1] in w55.get(r[0], {})]
    cw = float(np.corrcoef(np.array(both).T)[0, 1]) if len(both) > 2 else math.nan
    lines += [
        "",
        f"Rows {len(rows)} (d {h.qs(min(r[1] for r in rows))} .. {h.qs(max(r[1] for r in rows))};"
        f" {ak} as-known, {len(rows) - ak} from {FIRST_RELEASE} lagged); SD of D over rows "
        f"{sd_d:.3f} pp; pooled acf of D lag 1 {h.pooled_acf(dose, 1):+.3f}, lag 4 "
        f"{h.pooled_acf(dose, 4):+.3f}; corr with W55's dose on {len(both)} common rows {cw:+.2f}.",
        "",
        "Rows per earlier-dose shift k: "
        + ", ".join(f"k {k}: {sum(1 for r in rows if r[1] - k in dose[r[0]])}" for k in h.SHIFTS)
        + ".",
        "",
    ]
    if DRY:
        print("\n".join(lines))
        return

    b, t, n = h.fit(rows, dose, spec)
    pl = [h.fit(rows, dose, spec, k) for k in h.SHIFTS]
    pt = [p[1] for p in pl]
    r_shift = h.rank_low(t, pt)
    st = [h.fit(rows, s, spec)[1] for s in h.surrogates(dose, seed=SEED)]
    r_surr = h.rank_low(t, st)
    ok = h.passes(b, t, r_shift, r_surr)
    rhos = [hp.rho(rows, dose, k) for k in h.SHIFTS]
    lines += ["## Gate", ""]
    lines.append(
        f"**b {h.fmt(b, 3)}% over twelve months per pp of D ({h.fmt(b * sd_d, 3)}% per SD of D, "
        f"SD {sd_d:.2f} pp), DK t {h.fmt(t)}, rows {n}; -t rank {r_shift} of {1 + len(pt)} "
        f"earlier-dose calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates; gate "
        f"{'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(
        f"Earlier-dose null (k = 13..52 quarters): {h.spread(null_stats(pt))}; true t is "
        f"{cc.null_sds(t, pt):+.2f} null SDs from the shifted median."
    )
    lines.append(
        f"IAAFT surrogate null (seed {SEED}): {h.spread(null_stats(st))}; true t is "
        f"{cc.null_sds(t, st):+.2f} null SDs from the surrogate median."
    )
    lines.append(
        f"Echo diagnostic (shown, not gating): corr(t_k, rho_k) "
        f"{np.corrcoef(np.array(pt), np.array(rhos))[0, 1]:+.2f}."
    )
    lines += ["", "| k (quarters) | b | t | rows | rho_k |", "|---:|---:|---:|---:|---:|"]
    for k, p, rk in zip(h.SHIFTS, pl, rhos, strict=True):
        lines.append(f"| {k} | {h.fmt(p[0], 3)} | {h.fmt(p[1])} | {p[2]} | {rk:+.2f} |")
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, n)]
    xb, xt, ob, ot, xn = cc.fit_extra(rows, dose, w55, spec)
    cells.append(("With W55's growth dose as a control: value D", xb, xt, xn))
    cells.append(("  same regression: W55 growth D", ob, ot, xn))
    hh = h.demean(restrict(cc.doses(cc.load_vintages(h.ALFRED_DIR, h.sid))))
    xb, xt, ob, ot, xn = cc.fit_extra(rows, dose, hh, spec)
    cells.append(("With W53's household dose as a control: value D", xb, xt, xn))
    cells.append(("  same regression: household D", ob, ot, xn))
    for name, dd in (
        ("One-sided HP gap (lambda 400,000)", h.demean(doses(rels, how="hp"))),
        ("Real house price (RHPI) gap, no income", h.demean(doses(rels, field="real"))),
    ):
        cells.append((name, *h.fit(h.base_rows(e, dd, spec), dd, spec)))
    sp = h.Spec(d0=first_ak)
    cells.append(
        (
            f"As-known rows only (d {h.qs(first_ak)}-2024Q3)",
            *h.fit(h.base_rows(e, dose, sp), dose, sp),
        )
    )
    latest = latest_release(rels)
    dl = h.demean({c: dose_fixed(latest.ratio[c], 0, h.LAST_D) for c in MARKETS})
    cells.append(
        (
            f"Latest release dated by {CUTOFF} ({latest.name}), L = d - 2",
            *h.fit(h.base_rows(e, dl, spec), dl, spec),
        )
    )
    sp = h.Spec(d0=ROW_FIRST, drop=h.GFC)
    cells.append(
        ("Without rows whose outcome overlaps 2008-2010 (d 2007Q1-2010Q3)",
         *h.fit(h.base_rows(e, dose, sp), dose, sp))
    )  # fmt: skip
    for a, z in ((ROW_FIRST, HALF - 1), (HALF, ROW_LAST)):
        sp = h.Spec(d0=a, d1=z)
        cells.append((f"d {h.qs(a)}-{h.qs(z)}", *h.fit(h.base_rows(e, dose, sp), dose, sp)))
    el = excess(restrict(h.load_rets(1)[0]))
    cells.append(("Local-currency returns", *h.fit(h.base_rows(el, dose, spec), dose, spec)))
    eu = h.usd_excess(rets, rf)
    cells.append(
        ("USD excess over US bill (not relative)", *h.fit(h.base_rows(eu, dose, spec), dose, spec))
    )
    cells.append(("No controls", *h.fit(rows, dose, replace(spec, controls=False))))
    cells.append(("No market dummies (constant)", *h.fit(rows, dose, replace(spec, dummies=False))))
    fb, ft, fq = h.fama_macbeth(rows, dose)
    lines += ["## Shown cells (not gating)", ""]
    lines += ["| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {h.fmt(bb, 3)} | {h.fmt(tt)} | {nn} |")
    lines.append(
        f"| Fama-MacBeth (quarterly slope, constant only, NW 4; n = quarters) | {h.fmt(fb, 3)} | "
        f"{h.fmt(ft)} | {fq} |"
    )
    lines.append("")
    if ok:
        lines += ["## Drop one (pass only)", "", "| Dropped | b | t |", "|---|---:|---:|"]
        for c in MARKETS:
            bb, tt, _ = h.fit([r for r in rows if r[0] != c], dose, spec)
            lines.append(f"| {c} | {h.fmt(bb, 3)} | {h.fmt(tt)} |")
        for yr in range(ROW_FIRST // 4, ROW_LAST // 4 + 1):
            bb, tt, _ = h.fit([r for r in rows if r[1] // 4 != yr], dose, spec)
            lines.append(f"| year {yr} | {h.fmt(bb, 3)} | {h.fmt(tt)} |")
        lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "house-value.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"outcome months {ym(h.qend_month(ROW_FIRST) + 1)} .. {ym(h.qend_month(ROW_LAST) + 12)}")


if __name__ == "__main__":
    main()
