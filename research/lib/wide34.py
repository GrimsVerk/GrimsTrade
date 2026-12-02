"""Lane wide-34: gate W59 `income-growth` (research/cards/wide-34.md; rule pushed before this
script's first run) and its replication R59 on JST R6.

Does a country's market lag its peers over the twelve months after a year in which its
households' real disposable income grew faster than its peers'? Dose: one-year log growth of
IHPD RPDI from the release known at d (house-value-1's rule, `houseval1.known`), demeaned
across the 18 IHPD markets by quarter. Outcome, controls and nulls: W53's design
(`hhcredit1`), reused by import (no module edited).

Descriptive only: no strategy, no backtest. Nothing after 2025-10 and no release dated after
2025-11-30 is used. The cached files are untrusted downloads: run with `python -I`.

    DRY=1 uv run python -I research/lib/wide34.py   # counts, dating, acf, rows per shift
    uv run python -I research/lib/wide34.py         # the one real run -> results/
    R59=1 uv run python -I research/lib/wide34.py   # replication, only after a pass

Pure functions are tested offline in tests/test_wide34.py.
"""

from __future__ import annotations

import math
import os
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
import houseval1 as hv  # noqa: E402
import panelnull as pn  # noqa: E402
from datawide2 import read_xlsx_rows  # noqa: E402
from wide25 import excess, mi, null_stats, ym  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
R59 = bool(os.environ.get("R59"))
SEED, SEED_R59, SEED_PSEUDO = 5959, 5960, 5961
N_PSEUDO = 200
PSEUDO_YEARS = (1979, 2024)
GROWTH = 4  # quarters
FALLBACK_LAG = hv.FALLBACK_LAG  # 3
SAFE_EXTRA = 4  # one more year for flagged markets on fallback rows
MARKETS = hv.MARKETS
FLAGGED = ("BE", "CH", "DK", "ES", "IE", "IT", "NL", "NZ")  # smoothed in hp1102 (card)
RAW_ONLY = tuple(c for c in MARKETS if c not in FLAGGED)
ROW_FIRST, ROW_LAST = h.ROW_FIRST, h.ROW_LAST
HALF = h.HALF
JAPAN = pn.Episode("Japan 1990-98", ("JP",), mi(1990, 1), mi(1998, 12))
GFC_EP = pn.Episode("2008-2010", MARKETS, mi(2008, 1), mi(2010, 12))


@dataclass(frozen=True)
class Rel:
    name: str
    label: int
    modified: str
    s: dict[str, h.Series]  # market -> quarter -> 100 ln RPDI


# --- dose (pure) ---


def known(rels: Sequence[Rel], d: int, cutoff: str = hv.CUTOFF) -> Rel | None:
    """houseval1.known on these releases: latest label <= d - 2, dated by end of d and cut."""
    end = min(h.qend_date(d), cutoff)
    ok = [r for r in rels if r.label <= d - hv.KNOWN_LAG and r.modified <= end]
    return max(ok, key=lambda r: r.label) if ok else None


def growth(s: Mapping[int, float], last: int, n: int = GROWTH) -> float | None:
    """s(last) - s(last - n); both needed."""
    if last not in s or last - n not in s:
        return None
    return s[last] - s[last - n]


def surprise(s: Mapping[int, float], last: int, n: int = GROWTH, years: int = 5) -> float | None:
    """One-year growth at last minus the mean of the one-year growths at last-4 .. last-4*years."""
    g = growth(s, last, n)
    past = [growth(s, last - 4 * j, n) for j in range(1, years + 1)]
    if g is None or any(p is None for p in past):
        return None
    return g - sum(p for p in past if p is not None) / years


def doses(
    rels: Sequence[Rel],
    first: Rel,
    d0: int = 0,
    d1: int = h.LAST_D,
    n: int = GROWTH,
    extra: Mapping[str, int] | None = None,
    how: str = "growth",
) -> dict[str, dict[int, float]]:
    """g(i, d) as known at d: the known release at its last quarter for that market; before any
    release is known, `first` at L = d - FALLBACK_LAG - extra[i]."""
    f = surprise if how == "surprise" else growth
    ex = extra or {}
    out: dict[str, dict[int, float]] = {c: {} for c in MARKETS}
    for d in range(d0, d1 + 1):
        rel = known(rels, d)
        for c in MARKETS:
            if rel is not None:
                s = rel.s.get(c, {})
                v = f(s, max(s), n) if s else None
            else:
                s = first.s.get(c, {})
                last = d - FALLBACK_LAG - ex.get(c, 0)
                v = f(s, last, n) if s and last <= max(s) else None
            if v is not None:
                out[c][d] = v
    return out


def dose_fixed(
    s: Mapping[int, float], d0: int, d1: int, lag: int = h.USUAL_LAG
) -> dict[int, float]:
    out: dict[int, float] = {}
    for d in range(d0, d1 + 1):
        v = growth(s, d - lag)
        if v is not None:
            out[d] = v
    return out


def window(d: int) -> tuple[int, int]:
    """Outcome months of decision quarter d."""
    m = h.qend_month(d)
    return m + 1, m + h.H


def real_wage_growth(wage: r53.Panel, cpi: r53.Panel) -> r53.Panel:
    """g(i, s) = 100 [ln(wage/cpi)(s) - ln(wage/cpi)(s - 1)] (both years, positive values)."""
    out: r53.Panel = {}
    for iso, w in wage.items():
        p = cpi.get(iso, {})
        lw = {y: 100.0 * math.log(v / p[y]) for y, v in w.items() if v > 0 and p.get(y, 0.0) > 0}
        out[iso] = {y: v - lw[y - 1] for y, v in lw.items() if y - 1 in lw}
    return out


# --- loading (cache) ---


def load_rel(path: Path) -> Rel:  # pragma: no cover - needs the cache
    with zipfile.ZipFile(path) as z:
        nsm = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        names = [str(s.get("name")).strip() for s in wb.iter(f"{nsm}sheet")]
    raw = hv.sheet_series(read_xlsx_rows(path, names.index("RPDI")))
    s = {c: {q: 100.0 * math.log(v) for q, v in ser.items()} for c, ser in raw.items()}
    return Rel(path.stem, hv.label_of(path.stem), hv.modified_date(path), s)


def load_rels() -> list[Rel]:  # pragma: no cover - needs the cache
    return sorted(
        (load_rel(p) for p in sorted((h.cache() / hv.RAW).glob("hp????.xlsx"))),
        key=lambda r: r.label,
    )


# --- R59 ---


def run_r59() -> None:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    v = ["wage", "eq_tr", "bill_rate", "cpi"]
    j = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), v)
    p = {k: {iso: {d.year: x for d, x in ser} for iso, ser in j[k].items()} for k in v}
    dose = h.demean(real_wage_growth(p["wage"], p["cpi"]))
    ex = jg.excess(p["eq_tr"], p["bill_rate"])
    clean: r53.Panel = {}
    for iso, s in ex.items():
        hyper = jg.hyper_years(p["cpi"].get(iso, {}))
        clean[iso] = {y: val for y, val in s.items() if not jg.dropped(iso, y, hyper)}
    e = r53.relative(clean)
    rows = r53.rows_for(e, dose)
    b, t, n = r53.fit(rows, dose)
    st = [r53.fit(rows, s)[1] for s in h.surrogates(dose, seed=SEED_R59)]
    r = h.rank_low(t, st)
    ok = b < 0 and t <= -2 and r <= 2
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# R59 `income-growth` replication on JST R6, run {now} UTC"]
    lines += [
        "",
        f"**b {h.fmt(b, 3)}% per pp of D, DK t {h.fmt(t)}, rows {n}; -t rank {r} of "
        f"{1 + len(st)} IAAFT surrogates; R59 {'PASS' if ok else 'FAIL'}.**",
        "",
        f"IAAFT surrogate null (seed {SEED_R59}): {h.spread(null_stats(st))}.",
        "",
    ]
    (RESULTS / "income-growth-r59.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


# --- run ---


def fam_line(name: str, t: float, ts: Sequence[float]) -> str:
    f = pn.family(t, ts)
    return (
        f"{name}: t {h.fmt(t)}, shifted median {f.median:+.2f}, SD {f.sd:.2f}, lean "
        f"{f.lean:+.2f}, rank {f.rank_low} of {1 + len(ts)}"
    )


def main() -> None:  # pragma: no cover - needs the cache
    if R59:
        run_r59()
        return
    rels = load_rels()
    first = next(r for r in rels if r.name == hv.FIRST_RELEASE)
    dose = h.demean(doses(rels, first))
    rets_all, rf = h.load_rets(0)
    rets = hv.restrict(rets_all)
    e = excess(rets)
    spec = h.Spec()
    rows = h.base_rows(e, dose, spec)
    sd_d = float(np.std([dose[r[0]][r[1]] for r in rows], ddof=1))
    first_ak = next(d for d in range(0, h.LAST_D + 1) if known(rels, d) is not None)
    lags: dict[int, int] = {}
    for d in range(first_ak, h.LAST_D + 1):
        rel = known(rels, d)
        assert rel is not None
        for c in MARKETS:
            s = rel.s.get(c, {})
            if s:
                lags[d - max(s)] = lags.get(d - max(s), 0) + 1
    ak = sum(1 for r in rows if r[1] >= first_ak)
    w55 = h.demean(hv.restrict(hp.doses(cc.load_vintages(hp.ALFRED_DIR, hp.sid))))
    both = [(dose[r[0]][r[1]], w55[r[0]][r[1]]) for r in rows if r[1] in w55.get(r[0], {})]
    cw = float(np.corrcoef(np.array(both).T)[0, 1]) if len(both) > 2 else math.nan
    lines = [f"# W59 `income-growth` (wide-34), run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"]
    lines += ["", "## Counts (dry run)", ""]
    lines.append(
        f"Releases {len(rels)} ({rels[0].name} .. {rels[-1].name}); first as-known decision "
        f"quarter {h.qs(first_ak)}; lag d - L: "
        + ", ".join(f"{k} quarters: {n}" for k, n in sorted(lags.items()))
        + "."
    )
    lines += ["", "| Market | dose quarters | rows | first-last row d |", "|---|---:|---:|---|"]
    for c in MARKETS:
        rr = [r[1] for r in rows if r[0] == c]
        span = f"{h.qs(min(rr))}-{h.qs(max(rr))}" if rr else "-"
        lines.append(f"| {c} | {len(dose[c])} | {len(rr)} | {span} |")
    lines += [
        "",
        f"Rows {len(rows)} (d {h.qs(min(r[1] for r in rows))} .. {h.qs(max(r[1] for r in rows))};"
        f" {ak} as-known, {len(rows) - ak} from {hv.FIRST_RELEASE} lagged); SD of D over rows "
        f"{sd_d:.3f} pp; pooled acf of D lag 1 {h.pooled_acf(dose, 1):+.3f}, lag 4 "
        f"{h.pooled_acf(dose, 4):+.3f}, lag 8 {h.pooled_acf(dose, 8):+.3f}; corr with W55's dose "
        f"on {len(both)} common rows {cw:+.2f}.",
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
    safe = h.demean(doses(rels, first, extra={c: SAFE_EXTRA for c in FLAGGED}))
    srows = h.base_rows(e, safe, spec)
    sb, stt, sn = h.fit(srows, safe, spec)
    ok = h.passes(b, t, r_shift, r_surr) and sb < 0 and stt <= -2
    rhos = pn.rho_table(rows, dose, h.SHIFTS)
    lines += ["## Gate", ""]
    lines.append(
        f"**b {h.fmt(b, 3)}% over twelve months per pp of D ({h.fmt(b * sd_d, 3)}% per SD of D, "
        f"SD {sd_d:.2f} pp), DK t {h.fmt(t)}, rows {n}; -t rank {r_shift} of {1 + len(pt)} "
        f"earlier-dose calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates; "
        f"smoothing-safe D_s b {h.fmt(sb, 3)}, t {h.fmt(stt)}, rows {sn}; gate "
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
    pooled = np.array([r.pooled for r in rhos])
    within = np.array([r.within for r in rhos])
    lines.append(
        f"Echo diagnostics (descriptive): corr(t_k, rho_k pooled) "
        f"{np.corrcoef(np.array(pt), pooled)[0, 1]:+.2f}, within "
        f"{np.corrcoef(np.array(pt), within)[0, 1]:+.2f}."
    )
    lines += [
        "",
        "| k (quarters) | b | t | rows | rho_k pooled | rho_k within |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for k, p, rk in zip(h.SHIFTS, pl, rhos, strict=True):
        lines.append(
            f"| {k} | {h.fmt(p[0], 3)} | {h.fmt(p[1])} | {p[2]} | {rk.pooled:+.2f} | "
            f"{rk.within:+.2f} |"
        )
    lines.append("")

    # descriptive panel diagnostics (lead 2 convention)
    jrows = pn.drop_episodes(rows, (JAPAN,), window)
    jb, jt, jn = h.fit(jrows, dose, spec)  # type: ignore[arg-type]
    jts = [h.fit(jrows, dose, spec, k)[1] for k in h.SHIFTS]  # type: ignore[arg-type]
    grows = pn.drop_episodes(rows, (GFC_EP,), window)
    gb, gt, gn = h.fit(grows, dose, spec)  # type: ignore[arg-type]
    rng = np.random.default_rng(SEED_PSEUDO)
    dts = []
    for _ in range(N_PSEUDO):
        pe = pn.pseudo_episodes(rng, (GFC_EP,), list(MARKETS), *PSEUDO_YEARS)
        dts.append(h.fit(pn.drop_episodes(rows, pe, window), dose, spec)[1] - t)  # type: ignore[arg-type]
    pct = pn.percentile(gt - t, dts)
    lines += ["## Panel diagnostics (descriptive; never change the verdict)", ""]
    lines.append("- " + fam_line(f"Gate ({n} rows)", t, pt) + ".")
    lines.append(
        "- " + fam_line(f"Drop Japan 1990-98 ({jn} rows): b {h.fmt(jb, 3)}", jt, jts) + "."
    )
    lines.append(
        f"- Without 2008-2010 (all markets, outcome overlapping 2008-01 .. 2010-12; {gn} rows): b "
        f"{h.fmt(gb, 3)}, t {h.fmt(gt)} (change {gt - t:+.2f}); {N_PSEUDO} pseudo-episodes "
        f"(all markets, three whole years, start {PSEUDO_YEARS[0]}-{PSEUDO_YEARS[1] - 2}, seed "
        f"{SEED_PSEUDO}): t change median {np.median(dts):+.2f}, 5/95% "
        f"{np.quantile(dts, 0.05):+.2f}/{np.quantile(dts, 0.95):+.2f}; the real change at "
        f"percentile {pct:.0f}."
    )
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate", b, t, n)]
    sts = [h.fit(srows, safe, spec, k)[1] for k in h.SHIFTS]
    ssu = [h.fit(srows, s, spec)[1] for s in h.surrogates(safe, seed=SEED)]
    cells.append(
        (
            f"Smoothing-safe D_s (condition 4; ranks {h.rank_low(stt, sts)}/41 shifted, "
            f"{h.rank_low(stt, ssu)}/41 IAAFT)",
            sb,
            stt,
            sn,
        )
    )
    rr = [r for r in rows if r[0] in RAW_ONLY]
    cells.append(("Raw-only markets (10, not flagged in hp1102)", *h.fit(rr, dose, spec)))
    sp = h.Spec(d0=first_ak)
    cells.append(
        (
            f"As-known rows only (d {h.qs(first_ak)}-2024Q3)",
            *h.fit(h.base_rows(e, dose, sp), dose, sp),
        )
    )
    latest = max((r for r in rels if r.modified <= hv.CUTOFF), key=lambda r: r.label)
    dl = h.demean({c: dose_fixed(latest.s[c], 0, h.LAST_D) for c in MARKETS})
    cells.append(
        (
            f"Latest release dated by the cut ({latest.name}), L = d - 2",
            *h.fit(h.base_rows(e, dl, spec), dl, spec),
        )
    )
    for name, dd in (
        ("Two-year growth", h.demean(doses(rels, first, n=8))),
        (
            "Growth minus own trailing five-year mean growth",
            h.demean(doses(rels, first, how="surprise")),
        ),
    ):
        cells.append((name, *h.fit(h.base_rows(e, dd, spec), dd, spec)))
    xb, xt, ob, ot, xn = cc.fit_extra(rows, dose, w55, spec)
    cells.append(("With W55's house-price growth dose as a control: income D", xb, xt, xn))
    cells.append(("  same regression: W55 growth D", ob, ot, xn))
    for a, z in ((ROW_FIRST, HALF - 1), (HALF, ROW_LAST)):
        sp = h.Spec(d0=a, d1=z)
        cells.append((f"d {h.qs(a)}-{h.qs(z)}", *h.fit(h.base_rows(e, dose, sp), dose, sp)))
    el = excess(hv.restrict(h.load_rets(1)[0]))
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
    (RESULTS / "income-growth.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"outcome months {ym(h.qend_month(ROW_FIRST) + 1)} .. {ym(h.qend_month(ROW_LAST) + 12)}")


if __name__ == "__main__":
    main()
