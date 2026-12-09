"""top-share-xc-2 step A: the untouched sample and its power, from the dose alone.

No return, control or outcome value is read. Return columns are tested for presence only
(`investratexc1.keys` on JST, `topsharexc1_step1.jkp_presence` on JKP), as in step 1.

The paper's panel. Toda and Walsh's 2017 working paper (AEA 2017 annual meeting; section 5 and
appendix D) regress the next-year (t to t+1) real local-currency stock return on the top 1% pre-tax
income share (excluding capital gains) of year t, for 29 countries, 1969-2013. PAPER below holds
each country's first and last year with a top-share value (the paper's own coverage table, typed
in with the citation). A country-year is TOUCHED when its outcome year lies in the paper's span of
outcome years for that country, first + 1 .. last + 1 (within-span gaps count as touched).

The untouched sample (outcome year T, dose of year T - 3, as step 1 proposed):
  (i)   the 29 countries after the paper's span: T >= last + 2;
  (ii)  countries outside the 29: every year;
  (iii) before the paper's span: T <= first (for the 16 JST countries: the long fiscal share x
        JST returns).
Two disjoint parts, one row per (country, T):
  JST part: the 16 JST countries, T <= first (or every year for a JST country outside the 29: only
        BEL, whose fiscal series starts in 1990; its modern rows go to the JKP part instead), dose
        = WID fiscal-income share (tax-based), JST returns (presence) with the house drop rule.
  JKP part: every JKP market with an untouched T, except JST countries before the paper's span
        (those are the JST part); dose = ONE WID series per market, chosen on presence only: the
        pre-tax share (sptinc992j) on dose years with WID data quality >= 4, or the fiscal share
        (tax-based), whichever gives more untouched rows (ties: pre-tax).
Dose look-ahead filter (lead's ruling (c) on #532): only tax-based (fiscal) series or pre-tax dose
years with quality >= 4 enter.

N_eff: ideas-triage-3's min(cap, distinct years x M_eff) per part (dose-only); the union's N_eff is
the smaller of (a) the sum of the two parts' N_eff and (b) the same formula on the union directly.
Power: P = Phi(IR sqrt(N_eff) / 1.08 - z), z the one-sided z of the mechanism bar 0.10 / 149
(148 mechanisms on main + this one; 0.10 / 148 shown for comparison).

Usage: uv run python -I research/lib/topsharexc2_stepa.py
"""

from __future__ import annotations

import math
import statistics
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import investratexc1 as ix  # noqa: E402
import topsharexc1_step1 as ts  # noqa: E402

Panel = dict[str, dict[int, float]]
Keys = list[tuple[str, int]]

# The 2017 working paper's coverage (alpha-2 code: first, last year with a top-share value).
PAPER: dict[str, tuple[int, int]] = {
    "AR": (1998, 2005), "AU": (1970, 2011), "CA": (1970, 2011), "CN": (1993, 2004),
    "CO": (1994, 2011), "DK": (1971, 2011), "FI": (1988, 2010), "FR": (1970, 2010),
    "DE": (1972, 2009), "IN": (1993, 2000), "ID": (1988, 2005), "IE": (1988, 2010),
    "IT": (1975, 2010), "JP": (1970, 2011), "KR": (1996, 2013), "MY": (1989, 2013),
    "MU": (2003, 2012), "NL": (1971, 2013), "NZ": (1988, 2012), "NO": (1970, 2012),
    "PT": (1990, 2006), "ZA": (1993, 2012), "SG": (1970, 2013), "ES": (1982, 2013),
    "SE": (1970, 2013), "CH": (1970, 2011), "TW": (1988, 2014), "GB": (1970, 2013),
    "US": (1970, 2013),
}  # fmt: skip
LAG = 3
REAL = "--no-real" not in sys.argv  # apply the held/interpolated-year filter (default on)
QMIN = 4
MECH = 149  # 148 on main (gate-null.md, "Count after summary-32") + this mechanism
IRS = (0.15, 0.30, 0.50)
JKP_FIRST, JKP_LAST = 1950, 2025
JST_LAST = 2020


def real_points(share: Mapping[int, float], d: Mapping[int, float]) -> dict[int, float]:
    """Dose years whose share is a data point, not a held-constant or linearly interpolated one:
    drop t when share(t) == share(t-1), or when t-1 and t+1 exist and share(t) lies on their
    straight line (|second difference| < 1e-7). Dose-only (lead's ruling (c) on #532)."""
    out = {}
    for t, v in d.items():
        a, b, c = share.get(t - 1), share.get(t), share.get(t + 1)
        if b is None or (a is not None and abs(b - a) < 1e-9):
            continue
        if a is not None and c is not None and abs(c - 2 * b + a) < 1e-7:
            continue
        out[t] = v
    return out


def z_bar(mech: int) -> float:
    return statistics.NormalDist().inv_cdf(1 - 0.10 / mech)


def power(ir: float, n_eff: float, mech: int = MECH) -> float:
    return 0.5 * math.erfc(-(ir * math.sqrt(n_eff) / ix.DK_INFL - z_bar(mech)) / math.sqrt(2))


def untouched(a2: str, t: int, buffer: int = 0) -> bool:
    """Outcome year t of market a2 lies outside the paper's outcome span (first+1 .. last+1);
    `buffer` widens the span's end (a later published panel)."""
    if a2 not in PAPER:
        return True
    first, last = PAPER[a2]
    return t <= first or t >= last + 2 + buffer


def before_span(a2: str, t: int) -> bool:
    return a2 in PAPER and t <= PAPER[a2][0]


def jst_part(ks: Sequence[tuple[str, int]], a2: Mapping[str, str], strict69: bool) -> Keys:
    """JST keys before the paper's span (strict69: outcome years <= 1969 only)."""
    return [(i, t) for i, t in ks if before_span(a2[i], t) and (not strict69 or t <= 1969)]


def jkp_part(
    yrs: Mapping[str, set[int]],
    d: Panel,
    a2: Mapping[str, str],
    jst: set[str],
    buffer: int = 0,
    lag: int = LAG,
) -> Keys:
    """JKP keys with an untouched outcome year, JST countries' pre-span years excluded."""
    ks = ts.rep_keys(yrs, d, lag, JKP_FIRST, JKP_LAST)
    return [
        (c, t)
        for c, t in ks
        if untouched(a2[c], t, buffer) and not (a2[c] in jst and before_span(a2[c], t))
    ]


def neff(d: Panel, ks: Sequence[tuple[str, int]]) -> dict[str, float]:
    rho = ix.acf1_on(d, ks, LAG)
    rb, me, _ = ts.m_eff(d, ks, LAG)
    yrs = len({t for _, t in ks})
    cap = ix.cap(ks, rho)
    return dict(rows=len(ks), mk=len({c for c, _ in ks}), yrs=yrs, rho=rho, rb=rb, me=me,
                cap=cap, side=yrs * me, ne=min(cap, yrs * me))  # fmt: skip


def pw(ne: float, mech: int = MECH) -> str:
    return " / ".join(f"{power(r, ne, mech):.3f}" for r in IRS)


def line(name: str, s: Mapping[str, float], ks: Sequence[tuple[str, int]]) -> str:
    yr = sorted({t for _, t in ks})
    span = f"{yr[0]}-{yr[-1]}" if yr else "-"
    return (
        f"| {name} | {s['rows']:.0f} | {s['mk']:.0f} / {span} ({s['yrs']:.0f}) | "
        f"{s['rho']:+.2f} / {s['rb']:+.2f} / {s['me']:.1f} | {s['cap']:.0f} / {s['side']:.0f} | "
        f"**{s['ne']:.0f}** | **{pw(s['ne'])}** |"
    )


def cal_rows(d: Panel, ks: Sequence[tuple[str, int]], k: int) -> int:
    return sum(1 for c, t in ks if t - LAG - k in d.get(c, {}))


def per_market(ks: Sequence[tuple[str, int]]) -> str:
    n: dict[str, int] = {}
    for c, _ in ks:
        n[c] = n.get(c, 0) + 1
    return ", ".join(f"{c} {k}" for c, k in sorted(n.items(), key=lambda x: (-x[1], x[0])))


def main() -> None:  # pragma: no cover - cache
    root = ts.cache()
    wid = ts.load_wid(root.joinpath(*ts.WID_DIR))
    jst = ix.load()
    hy = ix.hyper(jst["cpi"])
    yp, dpp = ts.jst_presence(jst)
    a2j = dict(ts.JST_A2)
    jst_a2 = set(a2j.values())
    # JST part: fiscal share
    dfis: Panel = {}
    for i, a in a2j.items():
        f = ts.fiscal(wid.get(a, {}))[1]
        df = ts.dose(f, i, hy.get(i, frozenset()))
        dfis[i] = real_points(f, df) if REAL else df
    cs = sorted(i for i in a2j if jst["eq_tr"].get(i) and jst["eq_dp"].get(i))
    kj_all = ix.keys(cs, yp, dfis, dpp, hy, lag=LAG)
    kj = jst_part(kj_all, a2j, strict69=False)
    kj69 = jst_part(kj_all, a2j, strict69=True)
    # JKP part: one series per market
    jk = ts.jkp_presence(root.joinpath(*ts.JKP_FILE))
    yrs = {c: ys for c, ys in jk.items() if c in ts.I3}
    a2k = {c: ts.I3[c] for c in yrs}
    choice: dict[str, str] = {}
    drop_n = [0]
    dk: Panel = {}
    dk_full: Panel = {}  # the chosen series' doses on every year (the shifted calendars' source)
    for c, a in a2k.items():
        s = wid.get(a, {})
        pts = s.get(ts.PTINC, {})
        pt = ix.dose(pts, "", frozenset())
        q = s.get(ts.PTINC + ":q", {})
        ptq = {t: v for t, v in pt.items() if q.get(t, -1) >= QMIN}
        fis = ts.fiscal(s)[1]
        fi = ix.dose(fis, "", frozenset())
        drop_n[0] += len(ptq) - len(real_points(pts, ptq)) + len(fi) - len(real_points(fis, fi))
        if REAL:
            ptq, fi = real_points(pts, ptq), real_points(fis, fi)
        n_pt = len(jkp_part({c: yrs[c]}, {c: ptq}, a2k, jst_a2))
        n_fi = len(jkp_part({c: yrs[c]}, {c: fi}, a2k, jst_a2))
        if n_pt == 0 and n_fi == 0:
            continue
        choice[c] = "pre-tax q>=4" if n_pt >= n_fi else f"fiscal ({ts.fiscal(s)[0]})"
        dk[c] = ptq if n_pt >= n_fi else fi
        dk_full[c] = pt if n_pt >= n_fi else fi
    kk = jkp_part(yrs, dk, a2k, jst_a2)
    kk3 = jkp_part(yrs, dk, a2k, jst_a2, buffer=3)
    k_out = [(c, t) for c, t in kk if a2k[c] not in PAPER]
    k_after = [(c, t) for c, t in kk if a2k[c] in PAPER]
    # union (one row per market and year: JST codes and JKP codes are both ISO-3)
    du: Panel = {**{("J" + i): v for i, v in dfis.items()}, **dk}
    ku = [("J" + i, t) for i, t in kj] + kk
    sj, sk, su = neff(dfis, kj), neff(dk, kk), neff(du, ku)
    du_full: Panel = {**{("J" + i): v for i, v in dfis.items()}, **dk_full}
    sum_ne = sj["ne"] + sk["ne"]
    gate_ne = min(sum_ne, su["ne"])
    ku3 = [("J" + i, t) for i, t in kj] + kk3
    ne3 = min(sj["ne"] + neff(dk, kk3)["ne"], neff(du, ku3)["ne"])
    rho2 = ix.acf1_twoway(du, ku, LAG)
    ne2 = min(ix.cap(ku, rho2), su["side"])
    used = {c for c, _ in kk}
    out = [
        "# top-share-xc-2 step A: untouched sample and power (dose only; no return value read)",
        "",
        f"Bar: 0.10 / {MECH} = {0.10 / MECH:.6f}, one-sided z {z_bar(MECH):.3f} "
        f"(0.10 / 148: z {z_bar(148):.3f}). Dose of T-{LAG}. Power at IR "
        + " / ".join(f"{r:.2f}" for r in IRS)
        + ".",
        "",
        "| Leg | Rows | Markets / outcome years (distinct) | dose acf1 / mean pair corr / M_eff "
        "| cap / years x M_eff | N_eff | Power |",
        "|---|---:|---|---|---|---:|---|",
        line("JST part: before the paper's span, fiscal share", sj, kj),
        line("JST part, strict: outcome years <= 1969 only", neff(dfis, kj69), kj69),
        line("JKP part: outside the 29 (all years) + the 29 after their span", sk, kk),
        line("JKP part, outside the 29 only", neff(dk, k_out), k_out),
        line("JKP part, the 29 outside their span only", neff(dk, k_after), k_after),
        line("JKP part, paper's span end + 3 years (a later published panel)", neff(dk, kk3), kk3),
        line("Union, direct formula", su, ku),
        "",
        f"- Union N_eff: sum of parts {sj['ne']:.0f} + {sk['ne']:.0f} = {sum_ne:.0f}; direct "
        f"{su['ne']:.0f}; **taken: the smaller, {gate_ne:.0f}**; power IR 0.15 / 0.30 / 0.50: "
        f"**{pw(gate_ne)}** (at 0.10 / 148: {pw(gate_ne, 148)}).",
        f"- Power at IR 0.30 of the union: **{power(0.30, gate_ne):.3f}**; lead's rule: card only "
        f"if >= 0.60 -> **{'RUN' if power(0.30, gate_ne) >= 0.60 else 'STOP'}**.",
        f"- With the paper's span end + 3 years on the JKP part: N_eff {ne3:.0f}, power {pw(ne3)}.",
        f"- Union cap with the two-way-demeaned dose acf {rho2:+.3f}: {ix.cap(ku, rho2):.0f}; "
        f"N_eff {ne2:.0f}, power {pw(ne2)}.",
        "",
        f"- held/interpolated dose years dropped by the filter (JKP candidates): {drop_n[0]}"
        f" (filter {'on' if REAL else 'off'}).",
        "",
        "## Earlier-dose calendars: rows kept (dose of T - 3 - k present), presence only",
        "",
        "- same filtered dose series (the card's choice): "
        + ", ".join(f"k {k}: {cal_rows(du, ku, k)}" for k in range(5, 45, 3)),
        "- the chosen series on every year (shown): "
        + ", ".join(f"k {k}: {cal_rows(du_full, ku, k)}" for k in range(5, 45, 3)),
        "",
        "## Rows per market",
        "",
        "- JST part: " + per_market(kj),
        "- JKP part: " + per_market(kk),
        "",
        "## Dose series per JKP market (chosen on presence only)",
        "",
        "- " + ", ".join(f"{c} {v}" for c, v in sorted(choice.items()) if c in used),
        f"- markets with no untouched row after the filters: {len(yrs) - len(used)}"
        f" of {len(yrs)} JKP markets",
    ]
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
