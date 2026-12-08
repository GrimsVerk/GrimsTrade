"""Lane money-asknown-1: R106 re-run on money as first printed (card pushed before any number:
research/cards/money-asknown-1.md).

Source: Real-Time Historical Database for the OECD, Federal Reserve Bank of Dallas (Fernandez,
Koenig and Nikolsko-Rzhevskyy 2011); underlying data OECD Main Economic Indicators. Files cached
by inputs-wide-1 (never committed). Outcome, controls and machinery: R106's (`jstgates1`, JST R6).

Dose R106-AK: g1(i, t) = 100 ln(M(t Q4) / M(t-1 Q4)), both levels from the earliest MEI issue
holding both quarters (growth is never computed across issues: definitions and units change);
used for the outcome of t+2 only if that issue (known from its month + 1) is known by December of
t+1; minus the mean of g1 over t-10..t-1 (>= 8, each printed no later); z-scored per country,
clipped at +/-4; fed as R106 (z(t+1) = -d(t)), predicted b > 0. Deciding rank null: 40 phase
surrogates (the shift calendars k = 5..44 years fall before the first vintage); halves <= 1983 /
>= 1984.

    uv run python -I research/lib/moneyasknown1.py      # the one real run -> results/
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

RESULTS = HERE.parent / "results"
DALLAS = "inputs-wide-1/2026-12-08"
CLIP = 4.0
R_SEEDS = (6107, 61071)  # R106's
SHOWN_SHIFTS = list(range(5, 13))
HALF_CUT = 1983  # outcome years <= 1983 / >= 1984
FOLDERS = {
    "AUS": "australia", "BEL": "belgium", "CHE": "switzerland", "DEU": "germany",
    "DNK": "denmark", "ESP": "spain", "FIN": "finland", "FRA": "france", "GBR": "uk",
    "ITA": "italy", "JPN": "japan", "NLD": "netherlands", "NOR": "norway", "PRT": "portugal",
    "SWE": "sweden",
}  # fmt: skip

Levels = dict[int, float]  # quarter index 4 * year + quarter - 1 -> level (end of quarter)
Vintages = dict[int, Levels]  # issue month index 12 * year + month - 1 -> its levels
Print = tuple[float, int]  # (growth in percent, issue month index of the print)
Panel = dict[str, dict[int, float]]


def qi(year: int, quarter: int) -> int:
    return 4 * year + quarter - 1


def mi(year: int, month: int) -> int:
    return 12 * year + month - 1


def _num(x: object) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def parse_sheet(
    grid: Sequence[Sequence[object]], to_ym: Callable[[float], tuple[int, int]]
) -> Vintages:
    """One Dallas Fed money sheet as cell values (row-major). Data rows: column B the quarter
    (1-4), column C the year; the row just above the first data row holds each issue's date
    (a spreadsheet date number, converted by `to_ym` to (year, month)) from column D on. Values
    that are not positive numbers ('.', blanks, text) are missing. Columns without a date are
    skipped; a repeated issue month keeps its first column."""
    first = next(
        r
        for r, row in enumerate(grid)
        if len(row) > 2
        and (q := _num(row[1])) is not None
        and q in (1, 2, 3, 4)
        and (y := _num(row[2])) is not None
        and y > 1900
    )
    hdr = grid[first - 1]
    out: Vintages = {}
    for c in range(3, max(len(r) for r in grid)):
        d = _num(hdr[c]) if c < len(hdr) else None
        if d is None or d <= 0:
            continue
        yy, mm = to_ym(d)
        v = mi(yy, mm)
        if v in out:
            continue
        lv: Levels = {}
        for row in grid[first:]:
            q, y = (_num(row[1]), _num(row[2])) if len(row) > 2 else (None, None)
            x = _num(row[c]) if c < len(row) else None
            if q is None or y is None or x is None or x <= 0:
                continue
            lv[qi(int(y), int(q))] = x
        if lv:
            out[v] = lv
    return out


def q4_growth(vint: Vintages, last: bool = False) -> dict[int, Print]:
    """g(t) = 100 ln(M(t Q4) / M(t-1 Q4)) from the earliest (or, `last`, the latest) issue holding
    both quarters, with that issue's month."""
    out: dict[int, Print] = {}
    for v in sorted(vint, reverse=last):
        lv = vint[v]
        for j in lv:
            if j % 4 == 3 and j - 4 in lv:
                t = j // 4
                if t not in out:
                    out[t] = (100.0 * math.log(lv[j] / lv[j - 4]), v)
    return out


def known_by(t: int) -> int:
    """Latest issue month whose issue is known (issue month + 1) by December of t+1: November."""
    return mi(t + 1, 11)


def demean(
    g: Mapping[int, Print],
    hyper: frozenset[int] = frozenset(),
    asknown: bool = True,
    n: int = 10,
    need: int = 8,
) -> dict[int, float]:
    """d(t) = g(t) minus the mean of g over t-n..t-1 (>= `need`). As known: g(t) printed by
    November of t+1, every trailing g printed no later than g(t). Years with t or t-1 in `hyper`
    are left out (R106)."""
    ok = {t: p for t, p in g.items() if t not in hyper and t - 1 not in hyper}
    out: dict[int, float] = {}
    for t, (x, p) in sorted(ok.items()):
        if asknown and p > known_by(t):
            continue
        past = [ok[u][0] for u in range(t - n, t) if u in ok and (not asknown or ok[u][1] <= p)]
        if len(past) >= need:
            out[t] = x - float(np.mean(past))
    return out


def fresh_dose(
    vint: Vintages, g1: Mapping[int, Print], hyper: frozenset[int] = frozenset()
) -> dict[int, float]:
    """Shown cell 5, keyed by dose year t (outcome t+2): in the newest issue known by December of
    t+1, its last quarter L, g = 100 ln(M(L) / M(L-4)), minus the mean of g1 over the ten years
    before L's year (>= 8, printed no later than that issue)."""
    out: dict[int, float] = {}
    vs = sorted(vint)
    years = sorted({t - 1 for t in g1} | {t for t in g1})
    for t in years:
        cand = [v for v in vs if v <= known_by(t)]
        if not cand:
            continue
        v = cand[-1]
        lv = vint[v]
        last = max(lv)
        ly = last // 4
        if last - 4 not in lv or ly in hyper or ly - 1 in hyper:
            continue
        g = 100.0 * math.log(lv[last] / lv[last - 4])
        past = [
            g1[u][0]
            for u in range(ly - 10, ly)
            if u in g1 and g1[u][1] <= v and u not in hyper and u - 1 not in hyper
        ]
        if len(past) >= 8:
            out[t] = g - float(np.mean(past))
    return out


def zclip(d: Mapping[int, float]) -> dict[int, float]:
    """z-score over all the country's dose years (R106: 1880-2019, i.e. all), clip at +/-4."""
    if len(d) < 3:
        return {}
    v = np.array(list(d.values()))
    if v.std() == 0:
        return {}
    m, s = float(v.mean()), float(v.std())
    return {t: max(-CLIP, min(CLIP, (x - m) / s)) for t, x in d.items()}


def feed(d: Panel) -> Panel:
    """R106's feed: z(i, t+1) = -d(i, t) (jstgates1 meets the outcome of t+2)."""
    return {i: {t + 1: -v for t, v in s.items()} for i, s in d.items() if s}


def corr_common(a: Panel, b: Panel) -> tuple[float, float, int]:
    """Pooled correlation over common (country, year), the median per-country correlation
    (>= 10 common years) and the number of common cells."""
    xs, ys, per = [], [], []
    for i in a:
        common = sorted(set(a[i]) & set(b.get(i, {})))
        xs += [a[i][t] for t in common]
        ys += [b[i][t] for t in common]
        if len(common) >= 10:
            per.append(
                float(np.corrcoef([a[i][t] for t in common], [b[i][t] for t in common])[0, 1])
            )
    pooled = float(np.corrcoef(xs, ys)[0, 1]) if len(xs) > 2 else math.nan
    return pooled, float(np.median(per)) if per else math.nan, len(xs)


def mean_pair_corr(z: Panel, need: int = 10) -> tuple[float, int]:
    """Mean pairwise cross-country dose correlation over pairs with >= `need` common years."""
    cs = sorted(z)
    rs = []
    for a in range(len(cs)):
        for b in range(a + 1, len(cs)):
            common = sorted(set(z[cs[a]]) & set(z[cs[b]]))
            if len(common) >= need:
                x = [z[cs[a]][t] for t in common]
                y = [z[cs[b]][t] for t in common]
                rs.append(float(np.corrcoef(x, y)[0, 1]))
    return (float(np.mean(rs)) if rs else math.nan), len(rs)


def check_manifest(base: Path, files: Sequence[Path]) -> int:
    """sha256 of each file against inputs-wide-1's manifest; returns the number checked."""
    man = {}
    for line in (base / "manifest.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            man[r["path"]] = r["sha256"]
    for f in files:
        rel = str(f.relative_to(base))
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        if man.get(rel) != h:
            raise SystemExit(f"sha256 mismatch or not in manifest: {rel}")
    return len(files)


def load_vintages(base: Path) -> dict[str, Vintages]:  # pragma: no cover - needs the cache
    import xlrd

    files = {
        i: next((base / "dallasfed-oecd" / f).glob("*moneySup.xls")) for i, f in FOLDERS.items()
    }
    check_manifest(base, list(files.values()))
    out: dict[str, Vintages] = {}
    for i, f in files.items():
        bk = xlrd.open_workbook(str(f))
        sh = bk.sheet_by_index(0)
        grid = [sh.row_values(r) for r in range(sh.nrows)]
        out[i] = parse_sheet(grid, lambda d, m=bk.datemode: xlrd.xldate_as_tuple(d, m)[:2])
    return out


def main() -> None:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx
    import moneygrowth1 as mg

    from grimstrade.cache import cache_root

    base = cache_root() / DALLAS
    vint = load_vintages(base)
    jst = jg.load_jst()
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    bond = jg.excess(jst["bond_tr"], jst["bill_rate"])
    hyper = {i: jg.hyper_years(c) for i, c in jst["cpi"].items()}
    dp = jst["eq_dp"]

    g1 = {i: q4_growth(v) for i, v in vint.items()}
    gl = {i: q4_growth(v, last=True) for i, v in vint.items()}
    h0: frozenset[int] = frozenset()
    d_ak = {i: zclip(demean(g1[i], hyper.get(i, h0))) for i in vint}
    d_last = {i: zclip(demean(gl[i], hyper.get(i, h0), asknown=False)) for i in vint}
    d_fresh = {i: zclip(fresh_dose(vint[i], g1[i], hyper.get(i, h0))) for i in vint}
    late = sum(1 for i in vint for t, (_, p) in g1[i].items() if p > known_by(t) and t >= 1964)
    z, zl, zf = feed(d_ak), feed(d_last), feed(d_fresh)

    raw = lm.parse_jst(lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1"), ["money"])
    mon = {i: {d.year: x for d, x in s} for i, s in raw["money"].items()}
    d_jst = mg.jst_money_dose(mon, jst["cpi"])
    zj = mg.lag_neg(d_jst)

    years = [t for t in range(1925, 2021) if not 1939 <= t <= 1946]
    countries = [i for i in sorted(y) if z.get(i)]
    zmin = min(min(s) for s in z.values())
    zmax = max(max(s) for s in z.values())
    rows = jg.base_rows(countries, years, y, z, dp, None, hyper)
    oy = sorted({t for _, t in rows})
    halves = ([t for t in years if t <= HALF_CUT], [t for t in years if t > HALF_CUT])
    g = jg.Gate("R106-AK", "money-growth", countries, years, halves, SHOWN_SHIFTS,
                (1871, 2020), (zmin, zmax), R_SEEDS, 10, False)  # fmt: skip
    r = jg.run_gate(g, y, z, dp, None, hyper)
    r.rank = r.phase_rank  # the deciding rank null (card, substitution 1)
    r.verdict = jg.verdict(r, g, jg.N_SURR)
    des = jg.Design(rows, dp, None)

    rho, npairs = mean_pair_corr({i: z[i] for i in countries})
    neff = len(countries) / (1 + (len(countries) - 1) * rho)

    def fmt(f: jg.Fit) -> str:
        return f"b {-f.b:+.4f}, t {-f.t:+.2f}, rows {f.n}"

    def prank(zz: Panel, rws: Sequence[tuple[str, int]]) -> str:
        cs = sorted({i for i, _ in rws})
        lo = min(min(zz[i]) for i in cs)
        hi = max(max(zz[i]) for i in cs)
        dd = jg.Design(list(rws), dp, None)
        f = jg.stat(dd, y, zz)
        pt = [jg.stat(dd, y, s).t for s in jg.phase_panel(zz, cs, lo, hi, jg.N_SURR, R_SEEDS[1])]
        return f"{fmt(f)}, phase rank {jg.rank_low(f.t, pt)} of {jg.N_SURR + 1}"

    rows_l = jg.base_rows(countries, years, y, zl, dp, None, hyper)
    rows_f = jg.base_rows(countries, years, y, zf, dp, None, hyper)
    same_rows_j = [(i, t) for i, t in rows if t - 1 in zj.get(i, {})]
    yrs_ak = [t for t in years if oy[0] <= t <= oy[-1]]
    rows_j_all = jg.base_rows(countries, yrs_ak, y, zj, dp, None, hyper)
    c_l = corr_common(d_ak, d_last)
    c_j = corr_common(d_ak, {i: d_jst.get(i, {}) for i in d_ak})
    c_lj = corr_common(d_last, {i: d_jst.get(i, {}) for i in d_last})

    n = jg.N_SURR
    head = [
        f"countries ({len(countries)}): {', '.join(countries)}; rows {len(rows)} "
        f"({jg.per_country_rows(rows)}); outcome years {oy[0]} .. {oy[-1]} ({len(oy)})",
        f"vintages read: {sum(len(v) for v in vint.values())} issues in {len(vint)} files "
        f"(sha256 checked against inputs-wide-1's manifest); first prints after November of t+1 "
        f"(not known in time, left out), dose years >= 1964: {late}",
        f"dose years {min(min(s) for s in d_ak.values() if s)} .. "
        f"{max(max(s) for s in d_ak.values() if s)}; pooled lag-1 acf {jg.acf1(z, countries):+.2f}",
        f"dependence: mean pairwise cross-country dose correlation {rho:+.2f} ({npairs} pairs "
        f">= 10 common years); cross-sectional N_eff per year 15 / (1 + 14 rho) = {neff:.1f}; "
        f"DK t clustered by year (2 lags) and bootstrap years drawn jointly, so inference rests "
        f"on about {len(oy)} outcome years",
    ]
    lines = [
        "# R106-AK: R106 `money-growth` on money as first printed (money-asknown-1; card "
        "research/cards/money-asknown-1.md)", "",
        "Code `research/lib/moneyasknown1.py` (one real run; `jstgates1` and `moneygrowth1` "
        "unchanged). Every b and t is sign-adjusted: positive = faster money growth, higher excess "
        "return; ranks count from the predicted side. Statistics only. Sources: Real-Time "
        "Historical Database for the OECD, Federal Reserve Bank of Dallas, underlying data OECD "
        "Main Economic Indicators; JST Macrohistory R6 (CC BY-NC-SA 4.0; Jorda, Schularick and "
        "Taylor 2017).", "",
        "## Panel", "", *[f"- {x}" for x in head], "",
        "## Gate (R106's statistic, horizon t+2 and kill-only rule; phase rank deciding)", "",
        f"- **b {-r.fit.b:+.4f} (log excess return per 1 SD of dose), DK t {-r.fit.t:+.2f}, "
        f"rows {r.fit.n}; phase-surrogate rank {r.phase_rank} of {n + 1}.**",
        f"- Phase surrogates ({n}, deciding): {mg.flip_spread(r.phase_t)}.",
        f"- Bootstrap under H0 (B {len(r.boot_t)}): p {r.boot_p:.3f}; {mg.flip_spread(r.boot_t)}.",
        f"- Halves (outcome years <= {HALF_CUT} / >= {HALF_CUT + 1}): b {-r.halves[0].b:+.4f} "
        f"(t {-r.halves[0].t:+.2f}, {r.halves[0].n} rows) and b {-r.halves[1].b:+.4f} "
        f"(t {-r.halves[1].t:+.2f}, {r.halves[1].n} rows); without suspect periods "
        f"b {-r.nosus.b:+.4f} (t {-r.nosus.t:+.2f}, {r.nosus.n} rows).",
        "- Shift t by k (shown, not deciding; rows fall with k): " + ", ".join(
            f"{k} {-t:+.2f} ({jg.stat(des, y, z, k).n})"
            for k, t in zip(SHOWN_SHIFTS, r.shift_t, strict=True)) + ".",
        f"- **Verdict by the card: {mg.verdict_text(r.verdict).replace('rank', 'phase rank')}.**",
        "",
        "## Revision effect (shown, not gating)", "",
        "| Cell | Result |", "|---|---|",
        f"| 1. last print in the database (latest MEI issue holding both Q4s; not as known) "
        f"| {prank(zl, rows_l)} |",
        f"| 2a. R106's JST dose on R106-AK's rows | {fmt(jg.stat(des, y, zj, rows=same_rows_j))} |",
        f"| 2b. R106's JST dose, all JST rows in outcome years {yrs_ak[0]} .. {yrs_ak[-1]} "
        f"| {prank(zj, rows_j_all)} |",
        f"| 3. dose agreement (pooled corr / median per-country corr / cells): as known vs last "
        f"print | {c_l[0]:+.2f} / {c_l[1]:+.2f} / {c_l[2]} |",
        f"| 3. as known vs JST | {c_j[0]:+.2f} / {c_j[1]:+.2f} / {c_j[2]} |",
        f"| 3. last print vs JST | {c_lj[0]:+.2f} / {c_lj[1]:+.2f} / {c_lj[2]} |",
        f"| 5. fresher as-known dose (newest issue by November of t+1, its last 4-quarter growth) "
        f"| {prank(zf, rows_f)} |",
    ]  # fmt: skip
    for lab, txt in jg.shown(g, y, z, None, dp, None, hyper, bond):
        lab = lab.replace("negative own slope", "positive own money slope")
        lab = lab.replace(mg.FEEDBACK_OLD, mg.FEEDBACK_NEW)
        if lab.startswith("(i)"):
            lab += " (all 8 shown shifts k = 5..12; shift rank)"
        lines.append(f"| 4{lab} | {mg.flip_signs(txt) if not lab.startswith('(j)') else txt} |")
    lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "money-asknown-1.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":  # pragma: no cover
    main()
