"""top-share-xc-1 step 1: dose-side checks only (no return value is read).

1. Coverage of the top 1% income share (WID group percentile p99p100, share series `s...`), per
   country: the fiscal-income series (`sfiinc`, tax data; the concept Toda and Walsh use for the
   US) and the pre-tax national income series (`sptinc992j`, adults, equal split; the
   distributional national accounts). Source: the World Inequality Database's per-country bulk
   files (wid.world; ruled open in `research/top-share-xc-1-step1.md`), cached under
   `<cache>/top-share-xc-1/2026-12-09/wid/` with a sha256 manifest; never committed.
2. Gate rows of the long leg by presence of cells only (JST R6 `eq_tr`, `bill_rate`, `eq_dp`;
   `cpi` only for the house hyperinflation drop rule): outcome years T with the dose of T - L
   (L = 3 proposed, 2 shown) and the controls of the JST panel gates (own excess return of T-1,
   its sum over T-3..T-1, eq_dp of T-1), as `investratexc1.keys` does.
3. Replication leg by presence only: JKP country market returns (monthly, value-weighted; a year
   is present when all 12 months are), markets outside JST, with the pre-tax national income
   share as dose.
4. Persistence of the dose (pooled lag-1 acf within country, and after removing country and year
   means), effective independent markets M / (1 + (M - 1) * mean pairwise correlation of the
   dose), N_eff = min(cap, distinct years x M_eff) with ideas-triage-3's cap, and the analytic
   power P = Phi(IR sqrt(N_eff) / 1.08 - 3.205) at IR 0.15 / 0.30 / 0.50.

Prints counts, correlations and power only. No return, control or outcome value is read: the
return columns are tested for presence (non-empty), never used as numbers.

Usage: uv run python -I research/lib/topsharexc1_step1.py
"""

from __future__ import annotations

import csv
import io
import itertools
import sys
import zipfile
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import investratexc1 as ix  # noqa: E402
from snaps import DW3_JKP_PIN  # noqa: E402

Panel = dict[str, dict[int, float]]

WID_DIR = ("top-share-xc-1", "2026-12-09", "wid")
JKP_FILE = (*DW3_JKP_PIN.split("/"), "all_countries_mkt_monthly_vw_cap.zip")
JST_A2 = {
    "AUS": "AU", "BEL": "BE", "CHE": "CH", "DEU": "DE", "DNK": "DK", "ESP": "ES", "FIN": "FI",
    "FRA": "FR", "GBR": "GB", "ITA": "IT", "JPN": "JP", "NLD": "NL", "NOR": "NO", "PRT": "PT",
    "SWE": "SE", "USA": "US",
}  # fmt: skip
I3 = dict(
    are="AE", arg="AR", aus="AU", aut="AT", bel="BE", bgd="BD", bgr="BG", bhr="BH", bmu="BM",
    bra="BR", bwa="BW", can="CA", che="CH", chl="CL", chn="CN", civ="CI", col="CO", cyp="CY",
    cze="CZ", deu="DE", dnk="DK", ecu="EC", egy="EG", esp="ES", est="EE", fin="FI", fra="FR",
    gbr="GB", ggy="GG", gha="GH", grc="GR", hkg="HK", hrv="HR", hun="HU", idn="ID", ind="IN",
    irl="IE", irn="IR", isl="IS", isr="IL", ita="IT", jam="JM", jor="JO", jpn="JP", kaz="KZ",
    ken="KE", kor="KR", kwt="KW", lbn="LB", lka="LK", ltu="LT", lux="LU", lva="LV", mar="MA",
    mex="MX", mlt="MT", mus="MU", mwi="MW", mys="MY", nam="NA", nga="NG", nld="NL", nor="NO",
    nzl="NZ", omn="OM", pak="PK", per="PE", phl="PH", pol="PL", prt="PT", pse="PS", qat="QA",
    rou="RO", rus="RU", sau="SA", sgp="SG", srb="RS", svk="SK", svn="SI", swe="SE", tha="TH",
    tto="TT", tun="TN", tur="TR", twn="TW", tza="TZ", uga="UG", ukr="UA", ury="UY", usa="US",
    ven="VE", vnm="VN", zaf="ZA", zmb="ZM", zwe="ZW",
)  # fmt: skip
PTINC = "sptinc992j"
REP_FIRST, REP_LAST, REP_UNTOUCHED = 1990, 2025, 2017


def cache() -> Path:
    import long_macro_build as lmb

    return lmb.root().parent  # lmb.root() = <cache>/<long-macro dir>


# --- the dose source ---


def load_wid(d: Path) -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover - cache
    """{alpha2: {variable: {year: share}}} for p99p100 share series of fiscal and pre-tax income."""
    out: dict[str, dict[str, dict[int, float]]] = {}
    for p in sorted(d.glob("WID_fulldataset_*.zip")):
        a2 = p.stem.removeprefix("WID_fulldataset_")
        s: dict[str, dict[int, float]] = {}
        with zipfile.ZipFile(p) as z, z.open(f"WID_data_{a2}.csv") as f:
            r = csv.reader(io.TextIOWrapper(f, "utf-8"), delimiter=";")
            next(r)
            for row in r:
                v = row[1]
                ok = row[0] == a2 and row[2] == "p99p100" and row[4] != ""
                if ok and v[0] == "s" and v[1:6] in ("fiinc", "ptinc"):
                    s.setdefault(v, {})[int(row[3])] = float(row[4])
                    if len(row) > 7 and row[7] != "":
                        s.setdefault(v + ":q", {})[int(row[3])] = float(row[7])
        out[a2] = s
    return out


def fiscal(s: Mapping[str, Mapping[int, float]]) -> tuple[str, dict[int, float]]:
    """The fiscal-income series with the most years (one population unit; no splicing)."""
    c = [(len(v), k) for k, v in s.items() if k.startswith("sfiinc") and ":" not in k]
    if not c:
        return "-", {}
    k = max(c)[1]
    return k, dict(s[k])


def annual_from(s: Mapping[int, float]) -> int | None:
    """First year from which every year to the last is present."""
    if not s:
        return None
    ys = sorted(s)
    t = ys[-1]
    while t - 1 in s:
        t -= 1
    return t


def span(s: Mapping[int, float]) -> str:
    if not s:
        return "-"
    ys = sorted(s)
    a = annual_from(s)
    gaps = ys[-1] - ys[0] + 1 - len(ys)
    return f"{ys[0]}-{ys[-1]} ({len(ys)} yrs, {gaps} missing; annual from {a})"


def dose(share: Mapping[int, float], iso: str, hy: frozenset[int]) -> dict[int, float]:
    """d(t) = 100 [share(t) - mean of the latest 10 kept shares in t-15..t-1, >= 8] in pp;
    `investratexc1.dose` with the share in place of iy (house drop rule)."""
    return ix.dose(share, iso, hy)


# --- presence panels (no values) ---


def jst_presence(jst: Mapping[str, Panel]) -> tuple[Panel, Panel]:
    """Outcome presence (eq_tr and bill_rate both present) and eq_dp presence, as 0.0 markers."""
    y = {
        i: {t: 0.0 for t in s if t in jst["bill_rate"].get(i, {})} for i, s in jst["eq_tr"].items()
    }
    dp = {i: {t: 0.0 for t in s} for i, s in jst["eq_dp"].items()}
    return y, dp


def jkp_presence(p: Path) -> dict[str, set[int]]:  # pragma: no cover - cache
    """{iso3: years with all 12 monthly returns present} (presence only)."""
    months: dict[tuple[str, int], int] = {}
    with zipfile.ZipFile(p) as z:
        n = next(x for x in z.namelist() if x.endswith(".csv"))
        with z.open(n) as f:
            for row in csv.DictReader(io.TextIOWrapper(f, "utf-8")):
                if row["ret"] != "":
                    k = (row["location"], int(row["date"][:4]))
                    months[k] = months.get(k, 0) + 1
    out: dict[str, set[int]] = {}
    for (c, t), m in months.items():
        if m == 12:
            out.setdefault(c, set()).add(t)
    return out


def rep_keys(
    yrs: Mapping[str, set[int]], d: Panel, lag: int, first: int, last: int
) -> list[tuple[str, int]]:
    """(market, T): outcome of T and of T-3..T-1 present, dose of T - lag present."""
    out = []
    for c, ys in sorted(yrs.items()):
        dc = d.get(c, {})
        for t in range(first, last + 1):
            if t in ys and all(u in ys for u in (t - 1, t - 2, t - 3)) and t - lag in dc:
                out.append((c, t))
    return out


# --- dose-only diagnostics ---


def m_eff(d: Panel, ks: Sequence[tuple[str, int]], lag: int) -> tuple[float, float, int]:
    """Mean pairwise correlation of the dose across markets on common dose years (>= 10), and
    M_eff = M / (1 + (M - 1) * rho_bar), M = markets with keys."""
    by: dict[str, dict[int, float]] = {}
    for i, t in ks:
        by.setdefault(i, {})[t - lag] = d[i][t - lag]
    cs = sorted(by)
    rs = []
    for a, b in itertools.combinations(cs, 2):
        common = sorted(set(by[a]) & set(by[b]))
        if len(common) >= 10:
            x = np.array([by[a][u] for u in common])
            y = np.array([by[b][u] for u in common])
            if x.std() > 0 and y.std() > 0:
                rs.append(float(np.corrcoef(x, y)[0, 1]))
    m = len(cs)
    rb = float(np.mean(rs)) if rs else 0.0
    return rb, m / (1 + (m - 1) * max(rb, 0.0)), len(rs)


def report(
    name: str,
    d: Panel,
    ks: Sequence[tuple[str, int]],
    lag: int,
    like: Sequence[tuple[str, int]] | None = None,
) -> list[str]:
    """`like`: take the dose acf and M_eff from these keys instead (a short window's own acf
    and cross-correlation are biased or undefined)."""
    if len(ks) < 30:
        return [f"- {name}: {len(ks)} rows, too few"]
    if like is not None:
        rho_l = ix.acf1_on(d, like, lag)
        _, me_l, _ = m_eff(d, like, lag)
        yrs_l = len({t for _, t in ks})
        ne_l = min(ix.cap(ks, rho_l), yrs_l * me_l)
        pw_l = " / ".join(f"{ix.power(r, ne_l):.3f}" for r in (0.15, 0.30, 0.50))
        extra = [
            f"  - with the full-window acf {rho_l:+.3f} and M_eff {me_l:.1f}: cap "
            f"{ix.cap(ks, rho_l):.0f}, years x M_eff {yrs_l * me_l:.0f}; **N_eff {ne_l:.0f}**; "
            f"power IR 0.15 / 0.30 / 0.50: **{pw_l}**"
        ]
    else:
        extra = []
    yrs = sorted({t for _, t in ks})
    per: dict[str, int] = {}
    for i, _ in ks:
        per[i] = per.get(i, 0) + 1
    rho = ix.acf1_on(d, ks, lag)
    rho2 = ix.acf1_twoway(d, ks, lag)
    rb, me, npair = m_eff(d, ks, lag)
    cap = ix.cap(ks, rho)
    side = len(yrs) * me
    ne = min(cap, side)
    pw = " / ".join(f"{ix.power(r, ne):.3f}" for r in (0.15, 0.30, 0.50))
    return [
        f"- {name}: {len(ks)} rows, {len(per)} markets, outcome years {yrs[0]}-{yrs[-1]} "
        f"({len(yrs)} distinct); per market: " + ", ".join(f"{i} {n}" for i, n in per.items()),
        f"  - dose acf1 {rho:+.3f} (two-way demeaned {rho2:+.3f}); mean pairwise corr "
        f"{rb:+.3f} ({npair} pairs), M_eff {me:.1f}",
        f"  - cap {cap:.0f} (two-way acf: {ix.cap(ks, rho2):.0f}); years x M_eff {side:.0f}; "
        f"**N_eff {ne:.0f}**; power IR 0.15 / 0.30 / 0.50: **{pw}**",
        *extra,
    ]


def main() -> None:  # pragma: no cover - cache
    root = cache()
    wid = load_wid(root.joinpath(*WID_DIR))
    jst = ix.load()
    hy = ix.hyper(jst["cpi"])
    yp, dpp = jst_presence(jst)
    out = ["## Coverage, JST countries (p99p100 share)", ""]
    out.append("| JST | fiscal series | fiscal span | pre-tax (sptinc992j) span |")
    out.append("|---|---|---|---|")
    dfis: Panel = {}
    dpt_jst: Panel = {}
    for i3, a2 in JST_A2.items():
        s = wid.get(a2, {})
        k, f = fiscal(s)
        pt = s.get(PTINC, {})
        out.append(f"| {i3} | {k} | {span(f)} | {span(pt)} |")
        dfis[i3] = dose(f, i3, hy.get(i3, frozenset()))
        dpt_jst[i3] = dose(pt, i3, hy.get(i3, frozenset()))
    cs = sorted(i for i in JST_A2 if jst["eq_tr"].get(i) and jst["eq_dp"].get(i))
    out += ["", "## Long leg (JST, presence only)", ""]
    for lag in (3, 2):
        ks = ix.keys(cs, yp, dfis, dpp, hy, lag=lag)
        out += report(f"fiscal share, dose of T-{lag}", dfis, ks, lag)
    for lag in (3,):
        ks = ix.keys(cs, yp, dpt_jst, dpp, hy, lag=lag)
        out += report(f"pre-tax share (sptinc992j), dose of T-{lag} (shown)", dpt_jst, ks, lag)
    # replication leg
    jk = jkp_presence(root.joinpath(*JKP_FILE))
    jst_a2 = set(JST_A2.values())
    outside = {c: ys for c, ys in jk.items() if c in I3 and I3[c] not in jst_a2}
    dpt: Panel = {c: ix.dose(wid.get(I3[c], {}).get(PTINC, {}), "", frozenset()) for c in outside}
    out += ["", "## Coverage, JKP markets outside JST (pre-tax share sptinc992j)", ""]
    have = [c for c in sorted(outside) if wid.get(I3[c], {}).get(PTINC)]
    afr = {c: annual_from(wid[I3[c]][PTINC]) for c in have}
    out.append(
        f"- {len(outside)} markets outside JST in JKP; {len(have)} with the series; annual-from "
        "year: " + ", ".join(f"{c} {afr[c]}" for c in have)
    )
    fis_out = [c for c in sorted(outside) if fiscal(wid.get(I3[c], {}))[1]]
    out.append(
        f"- with a fiscal series too: {len(fis_out)}: "
        + ", ".join(f"{c} {span(fiscal(wid[I3[c]])[1])}" for c in fis_out)
    )
    out += ["", "## Replication leg (JKP outside JST, presence only)", ""]
    full = rep_keys(outside, dpt, 3, REP_FIRST, REP_LAST)
    out += report("pre-tax share, dose of T-3, all JKP years", dpt, full, 3)
    late = rep_keys(outside, dpt, 3, REP_UNTOUCHED, REP_LAST)
    out += report(
        f"pre-tax share, dose of T-3, outcome years >= {REP_UNTOUCHED}", dpt, late, 3, full
    )
    out += report(
        "pre-tax share, dose of T-2, all JKP years",
        dpt,
        rep_keys(outside, dpt, 2, REP_FIRST, REP_LAST),
        2,
    )
    # dose years whose own value has a data-quality score >= 3 (the database's 0-5 score)
    qual = {c: wid.get(I3[c], {}).get(PTINC + ":q", {}) for c in outside}
    for qmin in (3, 4):
        dq: Panel = {
            c: {t: v for t, v in dpt[c].items() if qual[c].get(t, -1) >= qmin} for c in dpt
        }
        kq = rep_keys(outside, dq, 3, REP_FIRST, REP_LAST)
        out += report(f"pre-tax share, dose of T-3, dose-year quality >= {qmin}", dq, kq, 3)
    qc: dict[float, int] = {}
    for c, t in full:
        q = qual[c].get(t - 3, -1.0)
        qc[q] = qc.get(q, 0) + 1
    out.append(
        "- quality score of the dose year over the all-years rows: "
        + ", ".join(f"{k:g}: {v}" for k, v in sorted(qc.items()))
    )
    # same score for the long leg's pre-tax rows (JST)
    qj = {i3: wid.get(a2, {}).get(PTINC + ":q", {}) for i3, a2 in JST_A2.items()}
    kj = ix.keys(cs, yp, dpt_jst, dpp, hy, lag=3)
    qcj: dict[float, int] = {}
    for i, t in kj:
        q = qj[i].get(t - 3, -1.0)
        qcj[q] = qcj.get(q, 0) + 1
    out.append(
        "- (JST pre-tax rows) quality score of the dose year: "
        + ", ".join(f"{k:g}: {v}" for k, v in sorted(qcj.items()))
    )
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
