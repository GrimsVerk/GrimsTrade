# ruff: noqa: E501
"""policy-rate-xc-1 step 1 (c): the analytic power guard, dose side only (no return is read).

DECISIONS 2026-12-09 (re-test rule for a dead mechanism): the card must show analytic power at IR
0.30 >= 0.70 and >= 2x the best earlier gate of the mechanism (`fed-hiking`'s), computed before
any outcome number. Method: triage-2/3 and trilemma-shock-xc-1's: P = Phi(IR x sqrt(N_eff) / 1.08
- z), z = Phi^-1(1 - 0.10 / 148). N_eff = years x effective markets, capped by the dose's own
independent observations sum_i T_i (1 - rho_i) / (1 + rho_i) (monthly acf1 per market). Effective
markets measured on the doses: M / (1 + (M - 1) x mean pairwise correlation), M = the mean number
of markets with a dose per month.

Dose (fed-hiking's rule, adapted to the BIS monthly end-of-period series): H(i, m) = 1 when the
policy rate at the end of m is more than 0.25 points above its level six months earlier (the card:
"more than 0.25 points above its level 182 days earlier"), else 0. Shown, dose side only: the
Jensen-Mercer-Johnson flag "last change was a cut" and a three-state form.

Markets: BIS areas with a market in the JKP country file (location list only, read from the file's
location column; no return value read). Euro members use the euro-area rate from the month they
joined, their own BIS series before (where BIS has one).

Data: BIS WS_CBPOL (cite BIS), `<cache>/policy-rate-xc-1/2026-12-09/files/`. Prints only counts,
correlations, acf values and power figures. Run: `python -I research/lib/policyratexc1_step1.py`.
"""

from __future__ import annotations

import csv
import io
import itertools
import math
import sys
import zipfile
from pathlib import Path
from statistics import NormalDist

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from policyratexc1_fetch import base  # noqa: E402
from snaps import DW3_JKP_PIN  # noqa: E402

MECHANISMS = 148
Z = NormalDist().inv_cdf(1 - 0.10 / MECHANISMS)
IRS = (0.15, 0.30, 0.50)

# BIS area -> JKP location (only areas whose market is in the JKP file)
ISO3 = {
    "AR": "arg",
    "AT": "aut",
    "AU": "aus",
    "BE": "bel",
    "BR": "bra",
    "CA": "can",
    "CH": "che",
    "CL": "chl",
    "CN": "chn",
    "CO": "col",
    "CZ": "cze",
    "DE": "deu",
    "DK": "dnk",
    "ES": "esp",
    "FR": "fra",
    "GB": "gbr",
    "GR": "grc",
    "HK": "hkg",
    "HR": "hrv",
    "HU": "hun",
    "ID": "idn",
    "IL": "isr",
    "IN": "ind",
    "IS": "isl",
    "IT": "ita",
    "JP": "jpn",
    "KR": "kor",
    "KW": "kwt",
    "MA": "mar",
    "MX": "mex",
    "MY": "mys",
    "NL": "nld",
    "NO": "nor",
    "NZ": "nzl",
    "PE": "per",
    "PH": "phl",
    "PL": "pol",
    "PT": "prt",
    "RO": "rou",
    "RS": "srb",
    "RU": "rus",
    "SA": "sau",
    "SE": "swe",
    "TH": "tha",
    "TR": "tur",
    "US": "usa",
    "ZA": "zaf",
}
# euro members -> first month on the euro-area rate (JKP locations)
EURO = {
    "aut": "1999-01",
    "bel": "1999-01",
    "deu": "1999-01",
    "esp": "1999-01",
    "fin": "1999-01",
    "fra": "1999-01",
    "irl": "1999-01",
    "ita": "1999-01",
    "lux": "1999-01",
    "nld": "1999-01",
    "prt": "1999-01",
    "grc": "2001-01",
    "svn": "2007-01",
    "cyp": "2008-01",
    "mlt": "2008-01",
    "svk": "2009-01",
    "est": "2011-01",
    "lva": "2014-01",
    "ltu": "2015-01",
    "hrv": "2023-01",
}
JKP_FILE = DW3_JKP_PIN + "/all_countries_mkt_monthly_vw_cap.zip"


def mi(s: str) -> int:
    return int(s[:4]) * 12 + int(s[5:7]) - 1


def load_bis() -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {}
    with zipfile.ZipFile(base() / "files" / "WS_CBPOL_csv_flat.zip") as z:
        f = io.TextIOWrapper(z.open("WS_CBPOL_csv_flat.csv"), encoding="utf-8-sig")
        r = csv.reader(f)
        next(r)
        for row in r:
            if row[3].startswith("M") and row[6] != "":
                v = float(row[6])
                if math.isfinite(v):  # 53 cells are the string "NaN" (AR 2001, HR 2017-2022)
                    out.setdefault(row[4][:2], {})[mi(row[5])] = v
    return out


def jkp_locations() -> set[str]:
    root = base().parents[1]
    with zipfile.ZipFile(root / JKP_FILE) as z:
        f = io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf-8")
        r = csv.reader(f)
        next(r)
        return {row[0] for row in r}


def rates_by_market(
    bis: dict[str, dict[int, float]], locs: set[str]
) -> dict[str, dict[int, float]]:
    own = {ISO3[a]: s for a, s in bis.items() if a in ISO3}
    out: dict[str, dict[int, float]] = {}
    for loc in sorted(locs):
        s = dict(own.get(loc, {}))
        if loc in EURO:
            j = mi(EURO[loc])
            s = {m: v for m, v in s.items() if m < j}
            s.update({m: v for m, v in bis["XM"].items() if m >= j})
        if s:
            out[loc] = s
    return out


def hike(r: dict[int, float]) -> dict[int, float]:
    return {m: float(r[m] - r[m - 6] > 0.25) for m in r if m - 6 in r}


def three_state(r: dict[int, float]) -> dict[int, float]:
    out = {}
    for m in r:
        if m - 6 in r:
            d = r[m] - r[m - 6]
            out[m] = 1.0 if d > 0.25 else (-1.0 if d < -0.25 else 0.0)
    return out


def last_cut(r: dict[int, float]) -> dict[int, float]:
    out, state = {}, None
    for m in sorted(r):
        if m - 1 in r and r[m] != r[m - 1]:
            state = 1.0 if r[m] < r[m - 1] else 0.0
        if state is not None:
            out[m] = state
    return out


def stats(panel: dict[str, dict[int, float]], lo: int, hi: int, min_months: int = 120) -> dict:
    months = range(lo, hi + 1)
    p = {k: {m: v for m, v in s.items() if lo <= m <= hi} for k, s in panel.items()}
    p = {k: s for k, s in p.items() if len(s) >= min_months and np.std(list(s.values())) > 0}
    cs = []
    for a, b in itertools.combinations(p, 2):
        ms = [m for m in months if m in p[a] and m in p[b]]
        if len(ms) < 60:
            continue
        x, z = np.array([p[a][m] for m in ms]), np.array([p[b][m] for m in ms])
        if x.std() > 0 and z.std() > 0:
            cs.append(float(np.corrcoef(x, z)[0, 1]))
    cap, acfs = 0.0, []
    for s in p.values():
        ms = [m for m in s if m - 1 in s]
        x, z = np.array([s[m - 1] for m in ms]), np.array([s[m] for m in ms])
        rho = float(np.corrcoef(x, z)[0, 1]) if x.std() > 0 and z.std() > 0 else 1.0
        acfs.append(rho)
        cap += len(s) * (1 - rho) / (1 + rho)
    cm = sum(len(s) for s in p.values())
    mbar = cm / len(months)
    rb = float(np.mean(cs)) if cs else 1.0
    meff = mbar / (1 + (mbar - 1) * rb)
    years = len(months) / 12
    neff = min(years * meff, cap)
    return {
        "markets": len(p),
        "country_months": cm,
        "mbar": mbar,
        "pairs": len(cs),
        "rbar": rb,
        "meff": meff,
        "acf1": float(np.median(acfs)),
        "years": years,
        "cap": cap,
        "neff": neff,
        "power": {ir: power(ir, neff) for ir in IRS},
    }


def participation(panel: dict[str, dict[int, float]], lo: int, hi: int) -> float:
    """(sum lambda)^2 / sum lambda^2 of the pairwise-complete dose correlation matrix."""
    p = {k: {m: v for m, v in s.items() if lo <= m <= hi} for k, s in panel.items()}
    p = {k: s for k, s in p.items() if len(s) >= 120 and np.std(list(s.values())) > 0}
    ks = sorted(p)
    c = np.eye(len(ks))
    for i, j in itertools.combinations(range(len(ks)), 2):
        ms = [m for m in p[ks[i]] if m in p[ks[j]]]
        if len(ms) >= 60:
            x = np.array([p[ks[i]][m] for m in ms])
            z = np.array([p[ks[j]][m] for m in ms])
            if x.std() > 0 and z.std() > 0:
                c[i, j] = c[j, i] = float(np.corrcoef(x, z)[0, 1])
    lam = np.clip(np.linalg.eigvalsh(c), 0, None)
    return float(lam.sum() ** 2 / (lam**2).sum())


def demean(panel: dict[str, dict[int, float]]) -> dict[str, dict[int, float]]:
    by: dict[int, list[float]] = {}
    for s in panel.values():
        for m, v in s.items():
            by.setdefault(m, []).append(v)
    mu = {m: sum(v) / len(v) for m, v in by.items() if len(v) >= 5}
    return {k: {m: v - mu[m] for m, v in s.items() if m in mu} for k, s in panel.items()}


def power(ir: float, neff: float) -> float:
    return NormalDist().cdf(ir * math.sqrt(neff) / 1.08 - Z)


def show(label: str, st: dict) -> None:
    pw = " / ".join(f"{st['power'][ir]:.3f}" for ir in IRS)
    print(
        f"{label}: markets {st['markets']}, country-months {st['country_months']}, mean per month "
        f"{st['mbar']:.1f}, pairs {st['pairs']}, mean pairwise corr {st['rbar']:.3f}, effective "
        f"markets {st['meff']:.2f}, median acf1 {st['acf1']:.3f}, years {st['years']:.1f}, cap "
        f"{st['cap']:.0f}, N_eff {st['neff']:.0f}, power at IR 0.15/0.30/0.50 {pw}"
    )


def single(label: str, r: dict[int, float], lo: str, hi: str) -> None:
    st = stats({"usa": hike(r)}, mi(lo), mi(hi), min_months=60)
    show(label, st)


def main() -> None:
    print(f"z = {Z:.3f} (0.10 / {MECHANISMS})")
    bis = load_bis()
    locs = jkp_locations()
    rates = rates_by_market(bis, locs)
    print(f"JKP locations {len(locs)}; with a BIS policy rate (own or euro) {len(rates)}")
    doses = {
        "hike flag (primary)": {k: hike(r) for k, r in rates.items()},
        "three-state (shown)": {k: three_state(r) for k, r in rates.items()},
        "last change a cut (shown)": {k: last_cut(r) for k, r in rates.items()},
    }
    for lo, hi, tag in (
        (
            "1996-01",
            "2025-09",
            "dose months 1996-01..2025-09 (after the papers; train ends 2025-11-09)",
        ),
        ("1986-01", "2025-09", "dose months 1986-01..2025-09 (shown)"),
    ):
        print(f"--- {tag}")
        for name, d in doses.items():
            show(name, stats(d, mi(lo), mi(hi)))
        h = doses["hike flag (primary)"]
        dm = demean(h)
        show("hike flag, month-demeaned (design with month effects)", stats(dm, mi(lo), mi(hi)))
        one_euro = {k: v for k, v in h.items() if k not in EURO or k == "deu"}
        show(
            "hike flag, month-demeaned, euro members other than deu dropped",
            stats(demean(one_euro), mi(lo), mi(hi)),
        )
        st = stats(dm, mi(lo), mi(hi))
        for lab, pan in (("raw", h), ("month-demeaned", dm)):
            pr = participation(pan, mi(lo), mi(hi))
            ne = min(st["years"] * pr, stats(pan, mi(lo), mi(hi))["cap"])
            pw = " / ".join(f"{power(ir, ne):.3f}" for ir in IRS)
            print(f"participation ratio, {lab} hike flag: {pr:.2f}; N_eff {ne:.0f}; power {pw}")
    print(
        "--- earlier tests of fed-hiking's mechanism (US Fed dose; BIS US monthly as proxy of "
        "H.15 daily)"
    )
    us = bis["US"]
    for label, lo, hi in (
        ("fed-hiking hike-and / hike-alone, train 1994-02..2025-10", "1994-02", "2025-10"),
        ("hike-and@GSPC 1962-01..1993-01", "1962-01", "1993-01"),
        ("deep-1 hike-and@idx 1962-01..2025-10", "1962-01", "2025-10"),
        ("hike-and@N225 1966-01..2025-10", "1966-01", "2025-10"),
        ("hike-and@FTSE 1985-01..2025-10", "1985-01", "2025-10"),
        ("hike-and@GDAXI 1988-12..2025-10", "1988-12", "2025-10"),
        ("hike-and@etf 2001-05..2025-10", "2001-05", "2025-10"),
        ("hike-and@coin 2017-08..2025-10", "2017-08", "2025-10"),
    ):
        single(label, us, lo, hi)


if __name__ == "__main__":
    main()
