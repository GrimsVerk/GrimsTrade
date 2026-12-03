"""Lane tp-realtime-1 (descriptive, methods): full-span against real-time (expanding-window) ACM
10-year term premia per country (CA, CH, GB, US) on the cached zero curves, with the model of
affine-tp-1 (#309), imported from `affinetp1` (not copied). Card: research/cards/tp-realtime-1.md.

    DRY=1 uv run python -I research/lib/tprealtime1.py   # reproduction + identity checks, counts
    uv run python -I research/lib/tprealtime1.py         # the one real run -> results/

Series: FS (whole run), RT_n (expanding from the run's first month, first value at its n-th month;
n = 60, 120 main, 180), ROLL120 (last 120 months). Gap g = RT_120 - FS split month by month into
B (re-estimated PC basis) + the three-group Shapley values V (P-VAR and s2), L (prices of risk),
S (short-rate loadings) of the fixed-basis real-time fit against FS. Month index: `wide27.mi`.
No gate, no dose, no outcome.
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from itertools import permutations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import affinetp1 as at  # noqa: E402
from wide27 import mi, ym  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

MAIN = 120
STARTS = (60, 120, 180)
ROLL = 120
DECADES = (
    ("1990-1999", mi(1990, 1), mi(1999, 12)),
    ("2000-2009", mi(2000, 1), mi(2009, 12)),
    ("2010-2019", mi(2010, 1), mi(2019, 12)),
    ("2020-2025", mi(2020, 1), mi(2025, 12)),
)
MIN_CELL = 24
# Q3 groups, in the risk-neutral parameterization (run 2; run 1's lambda parameterization made
# hybrids with explosive Q dynamics): P = (mu, Phi, Sigma, s2), Q = (mu - lambda_0,
# Phi - lambda_1), S = (delta_0, delta_1). Read: the two-group split VL (= P and Q together,
# the same hybrid in either parameterization) against S; P / Q / S shown.
GROUPS = ("P", "Q", "S")
GROUPS2 = ("VL", "S")
EXPAND = {"VL": ("P", "Q"), "P": ("P",), "Q": ("Q",), "S": ("S",)}
SHOWN3 = ("P", "Q", "S3")  # result keys of the three-group split (S3: its S value)
TP_MAX = 5.0  # shown robustness: months with abs TP10 above this (pp) left out
# R1-R3 bars (card)
R1_DIFF_CORR, R1_DIFF_GAP = 0.80, 0.50
R1_CLOSE_CORR, R1_CLOSE_GAP, R1_CLOSE_CH = 0.90, 0.25, 0.90
R2_SHARE = 0.60
R3_GAP, R3_CORR = 0.25, 0.10
# #309's whole-span TP10 mean / SD and H2 (reproduction check, card)
REPRO = {"CA": (1.69, 1.28), "CH": (1.11, 1.06), "GB": (1.24, 1.24), "US": (2.02, 1.55)}
REPRO_H2 = (0.972, 0.72)
IDENTITY_TOL = 1e-8

Series = dict[int, float]


# ------------------------------------------------------------------ pure: estimator on given X


def fit_on_x(
    x: np.ndarray, rx: np.ndarray, r: np.ndarray, mean: np.ndarray, w: np.ndarray
) -> at.Acm:
    """ACM steps 2-3 (VAR, excess-return regression, prices of risk, short-rate loadings) on
    given factors x (T x k), as `affinetp1.fit_acm` does after its PC step. rx: (T-1) x N, r: T
    (monthly decimal). `mean`, `w` are stored (the basis the factors came from)."""
    t, k = x.shape
    z = np.column_stack([np.ones(t - 1), x[:-1]])
    coef = np.linalg.lstsq(z, x[1:], rcond=None)[0]
    mu, phi = coef[0], coef[1:].T
    v = x[1:] - z @ coef
    sigma = v.T @ v / (t - 1)
    zr = np.column_stack([np.ones(t - 1), v, x[:-1]])
    cr = np.linalg.lstsq(zr, rx, rcond=None)[0]
    a, beta, c = cr[0], cr[1 : k + 1], cr[k + 1 :].T
    e = rx - zr @ cr
    s2 = float((e * e).sum() / e.size)
    bstar = np.array([np.outer(beta[:, j], beta[:, j]).ravel() for j in range(beta.shape[1])])
    bb = np.linalg.inv(beta @ beta.T) @ beta
    lam0 = bb @ (a + 0.5 * (bstar @ sigma.ravel() + s2))
    lam1 = bb @ c
    zs = np.column_stack([np.ones(t), x])
    ds = np.linalg.lstsq(zs, r, rcond=None)[0]
    res = r - zs @ ds
    r2 = 1.0 - float(res @ res) / float(((r - r.mean()) ** 2).sum())
    return at.Acm(mu, phi, sigma, s2, lam0, lam1, float(ds[0]), ds[1:], mean, w, r2)


def hybrid(base: at.Acm, other: at.Acm, groups: Sequence[str]) -> at.Acm:
    """`base` with the parameters of `groups` taken from `other`: P (mu, Phi, Sigma, s2),
    Q (risk-neutral mu - lambda_0, Phi - lambda_1), S (delta_0, delta_1), VL (= P and Q).
    The prices of risk of the hybrid are its P minus its Q dynamics."""
    gs = {e for g in groups for e in EXPAND[g]}
    p = other if "P" in gs else base
    q = other if "Q" in gs else base
    sr = other if "S" in gs else base
    mu_q, phi_q = q.mu - q.lam0, q.phi - q.lam1
    return replace(
        base,
        mu=p.mu,
        phi=p.phi,
        sigma=p.sigma,
        s2=p.s2,
        lam0=p.mu - mu_q,
        lam1=p.phi - phi_q,
        d0=sr.d0,
        d1=sr.d1,
    )


def shapley(value: Callable[[frozenset[str]], float], groups: Sequence[str] = GROUPS) -> dict:
    """Shapley values of `groups` for the set function `value` (value(empty) is the base)."""
    out = dict.fromkeys(groups, 0.0)
    orders = list(permutations(groups))
    cache: dict[frozenset[str], float] = {}

    def v(s: frozenset[str]) -> float:
        if s not in cache:
            cache[s] = value(s)
        return cache[s]

    for order in orders:
        s: frozenset[str] = frozenset()
        for g in order:
            s2 = s | {g}
            out[g] += (v(s2) - v(s)) / len(orders)
            s = s2
    return out


def tp10_one(m: at.Acm, x: np.ndarray) -> float:
    return float(at.term_premium(m, x[None, :], 120)[0])


def split_gap(
    fs: at.Acm, rtfb: at.Acm, x: np.ndarray, groups: Sequence[str] = GROUPS
) -> dict[str, float]:
    """Shapley split of TP10(rtfb, x) - TP10(fs, x) over `groups` at state x."""
    return shapley(lambda s: tp10_one(hybrid(fs, rtfb, sorted(s)), x), groups)


def max_eig_q(m: at.Acm) -> float:
    return at.max_eig(m.phi - m.lam1)


def trim(s: Mapping[int, float], cap: float = TP_MAX) -> Series:
    return {k: v for k, v in s.items() if abs(v) <= cap}


# ------------------------------------------------------------------ pure: statistics


def changes(s: Mapping[int, float], h: int = 12) -> Series:
    return {t: v - s[t - h] for t, v in s.items() if t - h in s}


def compare(a: Mapping[int, float], b: Mapping[int, float], lo: int, hi: int) -> dict[str, float]:
    """Gap a - b on common months in lo..hi: n, mean, mae, sd, corr (levels); n12, corr12
    (12-month changes within each series, change month in lo..hi)."""
    ks = [k for k in sorted(set(a) & set(b)) if lo <= k <= hi]
    out: dict[str, float] = {"n": len(ks)}
    if len(ks) >= 3:
        x = np.array([a[k] for k in ks])
        y = np.array([b[k] for k in ks])
        g = x - y
        out |= {
            "mean": float(g.mean()),
            "mae": float(np.abs(g).mean()),
            "sd": float(g.std(ddof=1)),
            "corr": float(np.corrcoef(x, y)[0, 1]),
        }
    else:
        out |= dict.fromkeys(("mean", "mae", "sd", "corr"), math.nan)
    ca, cb = changes(a), changes(b)
    k12 = [k for k in sorted(set(ca) & set(cb)) if lo <= k <= hi]
    out["n12"] = len(k12)
    out["corr12"] = (
        float(np.corrcoef([ca[k] for k in k12], [cb[k] for k in k12])[0, 1])
        if len(k12) >= 3
        else math.nan
    )
    return out


def shares(g: np.ndarray, comps: Mapping[str, np.ndarray]) -> dict[str, float]:
    """Each component's share of the gap's mean square, E[c g] / E[g^2] (sum to 1 when the
    components sum to g)."""
    d = float(np.mean(g * g))
    return {k: float(np.mean(c * g)) / d for k, c in comps.items()}


def r1_label(cells: Sequence[Mapping[str, float]], whole_corr12: float) -> str:
    """Card R1 on the read decade cells (n >= MIN_CELL)."""
    read = [c for c in cells if c["n"] >= MIN_CELL]
    if any(c["corr"] < R1_DIFF_CORR or abs(c["mean"]) > R1_DIFF_GAP for c in read):
        return "different series"
    if (
        read
        and all(c["corr"] >= R1_CLOSE_CORR and abs(c["mean"]) <= R1_CLOSE_GAP for c in read)
        and whole_corr12 >= R1_CLOSE_CH
    ):
        return "close"
    return "similar, with drift"


def r2_label(sh: Mapping[str, float]) -> str:
    """Card R2 on the shares B, VL (= V + L), S."""
    if sh["VL"] >= R2_SHARE:
        return "VAR / price-of-risk drift"
    if sh["S"] >= R2_SHARE:
        return "short-rate fit"
    if sh["B"] >= R2_SHARE:
        return "PC basis"
    top = sorted(sh, key=lambda k: -sh[k])[:2]
    return "mixed (" + ", ".join(f"{k} {sh[k]:+.2f}" for k in top) + ")"


def r3_label(main: Mapping[str, float], others: Sequence[Mapping[str, float]]) -> str:
    for o in others:
        if abs(o["mean"] - main["mean"]) > R3_GAP or abs(o["corr"] - main["corr"]) > R3_CORR:
            return "start-sensitive"
    return "start-robust"


# ------------------------------------------------------------------ data (needs the cache)


def country_fits(c: str) -> dict:  # pragma: no cover - needs the cache
    """FS model and TP10, RT (expanding, from the run's 60th month) TP10 and max eig, ROLL120,
    fixed-basis real-time fits and the gap split, for one country."""
    yd, short, _ = at.country_data(c)
    run = at.longest_run([m for m in yd if m in short])
    fs, out, _ = at.run_acm(run, yd, short)
    seq = [yd[m] for m in run]
    ypc = np.array([[d[n] for n in at.PC_MATS] for d in seq])
    r = np.array([short[m] / 1200.0 for m in run])
    rx = at.excess_returns(seq, r)
    x = (ypc - fs.mean) @ fs.w
    full_fb = fit_on_x(x, rx, r, fs.mean, fs.w)
    ident = float(np.max(np.abs(at.term_premium(full_fb, x, 120) - at.term_premium(fs, x, 120))))
    rt: Series = {}
    eig: Series = {}
    eigq: Series = {}
    roll: Series = {}
    roll_eigq: Series = {}
    fb: Series = {}
    comp: dict[str, Series] = {k: {} for k in ("B", *SHOWN3, *GROUPS2)}
    first = min(STARTS) - 1
    if not DRY:
        for i in range(first, len(run)):
            m = run[i]
            mod, o, _ = at.run_acm(run[: i + 1], yd, short)
            rt[m], eig[m], eigq[m] = o["tp10"][m], at.max_eig(mod.phi), max_eig_q(mod)
            if i >= ROLL - 1:
                rmod, ro, _ = at.run_acm(run[i - ROLL + 1 : i + 1], yd, short)
                roll[m], roll_eigq[m] = ro["tp10"][m], max_eig_q(rmod)
            if i >= MAIN - 1:
                f = fit_on_x(x[: i + 1], rx[:i], r[: i + 1], fs.mean, fs.w)
                fb[m] = tp10_one(f, x[i])
                comp["B"][m] = rt[m] - fb[m]
                for g, v in split_gap(fs, f, x[i], GROUPS).items():
                    comp[g if g != "S" else "S3"][m] = v
                for g, v in split_gap(fs, f, x[i], GROUPS2).items():
                    comp[g][m] = v
    return {
        "run": run,
        "fs": fs,
        "fs_tp": out["tp10"],
        "ident": ident,
        "rt": rt,
        "eig": eig,
        "eigq": eigq,
        "roll": roll,
        "roll_eigq": roll_eigq,
        "fb": fb,
        "comp": comp,
    }


def main() -> None:  # pragma: no cover - needs the cache
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    def f2(v: float, sign: bool = True) -> str:
        return "-" if math.isnan(v) else (f"{v:+.2f}" if sign else f"{v:.2f}")

    def f3(v: float) -> str:
        return "-" if math.isnan(v) else f"{v:.3f}"

    fits = {c: country_fits(c) for c in at.PANEL}
    acm = at.acm_published()
    say("## Reproduction and identity checks (card)")
    say()
    say(
        "| Country | run | FS TP10 mean / SD (pp) | #309 | fixed-basis identity max abs (pp) | "
        "FS max abs eig Phi / Phi^Q |"
    )
    say("|---|---|---|---|---:|---|")
    ok = True
    for c in at.PANEL:
        d = fits[c]
        tp = np.array(list(d["fs_tp"].values()))
        mu, sd = float(tp.mean()), float(tp.std(ddof=1))
        e = REPRO[c]
        ok &= abs(round(mu, 2) - e[0]) <= 0.01 and abs(round(sd, 2) - e[1]) <= 0.01
        ok &= d["ident"] <= IDENTITY_TOL
        say(
            f"| {c} | {ym(d['run'][0])} .. {ym(d['run'][-1])} ({len(d['run'])}) | "
            f"{mu:+.2f} / {sd:.2f} | {e[0]:+.2f} / {e[1]:.2f} | {d['ident']:.1e} | "
            f"{at.max_eig(d['fs'].phi):.4f} / {max_eig_q(d['fs']):.4f} |"
        )
    whole = compare(fits["US"]["fs_tp"], acm, -(10**9), 10**9)
    ok &= abs(round(whole["corr"], 3) - REPRO_H2[0]) <= 0.001
    ok &= abs(round(whole["mean"], 2) - REPRO_H2[1]) <= 0.01
    say()
    say(
        f"US FS vs published ACMTP10: corr {whole['corr']:.3f}, mean difference "
        f"{whole['mean']:+.2f} pp, {whole['n']} months (#309: {REPRO_H2[0]}, +{REPRO_H2[1]})."
    )
    say(f"**All checks hold: {ok}.**")
    say()
    say(
        "Real-time months per start n (first month): "
        + "; ".join(
            f"{c} "
            + ", ".join(
                f"n {n}: {len(fits[c]['run']) - n + 1} ({ym(fits[c]['run'][n - 1])})"
                for n in STARTS
            )
            for c in at.PANEL
        )
        + "."
    )
    if not ok:
        say()
        say("**A check failed: no comparison is run (card).**")
        _write(lines, dry=DRY)
        return
    if DRY:
        _write(lines, dry=True)
        return

    lo_all, hi_all = -(10**9), 10**9

    def rt_n(c: str, n: int) -> Series:
        first = fits[c]["run"][n - 1]
        return {m: v for m, v in fits[c]["rt"].items() if m >= first}

    # ---- Q1: RT_120 vs FS
    say()
    say("## Q1: real-time (expanding, n = 120) against full-span TP10, per country")
    say()
    say(
        "Gap = RT - FS (pp). Change correlation: 12-month changes within each series. "
        f"Decade cells with fewer than {MIN_CELL} months are shown, not read (in brackets)."
    )
    say()
    say(
        "| Country | cell | months | mean gap | mean abs gap | SD gap | corr levels | "
        "corr 12m changes (n) |"
    )
    say("|---|---|---:|---:|---:|---:|---:|---:|")
    r1: dict[str, str] = {}
    q1: dict[str, dict[str, dict[str, float]]] = {}
    for c in at.PANEL:
        a, b = rt_n(c, MAIN), fits[c]["fs_tp"]
        cells = {"whole": compare(a, b, lo_all, hi_all)}
        for lab, lo, hi in DECADES:
            cells[lab] = compare(a, b, lo, hi)
        q1[c] = cells
        for lab, s in cells.items():
            br = lab != "whole" and s["n"] < MIN_CELL
            lab2 = f"({lab})" if br else lab
            say(
                f"| {c} | {lab2} | {s['n']:.0f} | {f2(s['mean'])} | {f2(s['mae'], False)} | "
                f"{f2(s['sd'], False)} | {f3(s['corr'])} | {f3(s['corr12'])} ({s['n12']:.0f}) |"
            )
        r1[c] = r1_label([cells[lab] for lab, _, _ in DECADES], cells["whole"]["corr12"])
    say()
    say("R1 (card): " + "; ".join(f"{c} **{v}**" for c, v in r1.items()) + ".")
    panel = (
        "real-time TP is a different series"
        if "different series" in r1.values()
        else "not a different series in any country"
    )
    say(f"Panel: **{panel}**.")
    say()
    say(
        f"Shown (not read): RT_120 and FS with months where abs RT_120 > {TP_MAX:.0f} pp left out "
        "(explosive real-time fits)."
    )
    say()
    say("| Country | months left out | cell | months | mean gap | corr levels | corr 12m |")
    say("|---|---:|---|---:|---:|---:|---:|")
    for c in at.PANEL:
        a = rt_n(c, MAIN)
        ta = trim(a)
        out_n = len(a) - len(ta)
        for lab, lo, hi in (("whole", lo_all, hi_all), *DECADES):
            s = compare(ta, fits[c]["fs_tp"], lo, hi)
            say(
                f"| {c} | {out_n} | {lab} | {s['n']:.0f} | {f2(s['mean'])} | {f3(s['corr'])} | "
                f"{f3(s['corr12'])} |"
            )

    # ---- Q2: start window and rolling
    say()
    say("## Q2: start window (RT_60 / RT_120 / RT_180) and rolling 120 months, whole span")
    say()
    say(
        "| Country | series | months | first | mean gap | mean abs gap | corr levels | "
        "corr 12m | fits max abs eig Phi >= 1 | max eig Phi | fits max abs eig Phi^Q >= 1 | "
        "months abs TP > 5 pp | trimmed: mean gap / corr / corr 12m |"
    )
    say("|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    r3: dict[str, str] = {}
    for c in at.PANEL:
        st = {}
        for n in STARTS:
            a = rt_n(c, n)
            s = compare(a, fits[c]["fs_tp"], lo_all, hi_all)
            st[n] = s
            eg = np.array([fits[c]["eig"][m] for m in a])
            eq = np.array([fits[c]["eigq"][m] for m in a])
            tv = np.array(list(a.values()))
            ts = compare(trim(a), fits[c]["fs_tp"], lo_all, hi_all)
            say(
                f"| {c} | RT_{n} | {s['n']:.0f} | {ym(min(a))} | {f2(s['mean'])} | "
                f"{f2(s['mae'], False)} | {f3(s['corr'])} | {f3(s['corr12'])} | "
                f"{np.mean(eg >= 1):.1%} | {eg.max():.4f} | {np.mean(eq >= 1):.1%} | "
                f"{np.mean(np.abs(tv) > TP_MAX):.1%} | "
                f"{f2(ts['mean'])} / {f3(ts['corr'])} / {f3(ts['corr12'])} |"
            )
        a = fits[c]["roll"]
        s = compare(a, fits[c]["fs_tp"], lo_all, hi_all)
        tv = np.array(list(a.values()))
        eq = np.array(list(fits[c]["roll_eigq"].values()))
        ts = compare(trim(a), fits[c]["fs_tp"], lo_all, hi_all)
        say(
            f"| {c} | ROLL{ROLL} (shown) | {s['n']:.0f} | {ym(min(a))} | {f2(s['mean'])} | "
            f"{f2(s['mae'], False)} | {f3(s['corr'])} | {f3(s['corr12'])} | - | - | "
            f"{np.mean(eq >= 1):.1%} | {np.mean(np.abs(tv) > TP_MAX):.1%} | "
            f"{f2(ts['mean'])} / {f3(ts['corr'])} / {f3(ts['corr12'])} |"
        )
        r3[c] = r3_label(st[MAIN], [st[n] for n in STARTS if n != MAIN])
    say()
    say("R3 (card): " + "; ".join(f"{c} **{v}**" for c, v in r3.items()) + ".")
    say()
    say(f"ROLL120 by decade (shown; months with abs ROLL120 > {TP_MAX:.0f} pp left out):")
    say()
    say("| Country | cell | months | mean gap | corr levels | corr 12m |")
    say("|---|---|---:|---:|---:|---:|")
    for c in at.PANEL:
        for lab, lo, hi in DECADES:
            s = compare(trim(fits[c]["roll"]), fits[c]["fs_tp"], lo, hi)
            if s["n"]:
                say(
                    f"| {c} | {lab} | {s['n']:.0f} | {f2(s['mean'])} | {f3(s['corr'])} | "
                    f"{f3(s['corr12'])} |"
                )

    # ---- Q3: split
    say()
    say("## Q3: where the gap comes from (RT_120 - FS = B + VL + S)")
    say()
    say(
        "B: re-estimated PC basis (RT_120 - fixed-basis RT). VL: the VAR (mu, Phi, Sigma, s2) "
        "and the prices of risk together; S: the short-rate loadings (two-group Shapley of "
        "fixed-basis RT - FS at the FS state). Shown: VL split into P (P dynamics mu, Phi, "
        "Sigma, s2) and Q (risk-neutral dynamics mu - lambda_0, Phi - lambda_1), three-group "
        "Shapley P / Q / S (run 2; run 1's lambda parameterization exploded). Means in pp (sum "
        "to the mean gap); shares of the gap's mean square E[c g] / E[g^2] (sum to 1)."
    )
    r2: dict[str, str] = {}
    for title, keys in (("Read (card R2)", ("B", *GROUPS2)), ("Shown", ("B", *SHOWN3))):
        say()
        say(f"{title}:")
        say()
        say(
            "| Country | cell | months | mean gap | "
            + " | ".join(keys)
            + " | "
            + " | ".join(f"share {k}" for k in keys)
            + " | max abs residual |"
        )
        say("|---|---|---:|---:|" + "---:|" * (2 * len(keys) + 1))
        for c in at.PANEL:
            d = fits[c]
            ms_all = sorted(d["fb"])
            for lab, lo, hi in (("whole", lo_all, hi_all), *DECADES):
                ms = [m for m in ms_all if lo <= m <= hi]
                if not ms:
                    continue
                g = np.array([d["rt"][m] - d["fs_tp"][m] for m in ms])
                cp = {k: np.array([d["comp"][k][m] for m in ms]) for k in keys}
                resid = float(np.max(np.abs(g - sum(cp.values()))))
                sh = shares(g, cp)
                if lab == "whole" and "VL" in keys:
                    r2[c] = r2_label(sh)
                br = lab != "whole" and len(ms) < MIN_CELL
                say(
                    f"| {c} | {f'({lab})' if br else lab} | {len(ms)} | {g.mean():+.2f} | "
                    + " | ".join(f"{cp[k].mean():+.2f}" for k in keys)
                    + " | "
                    + " | ".join(f"{sh[k]:+.2f}" for k in keys)
                    + f" | {resid:.1e} |"
                )
    say()
    say("R2 (card, whole span): " + "; ".join(f"{c} **{v}**" for c, v in r2.items()) + ".")

    # ---- Q4: US vs published ACM
    say()
    say("## Q4: US series against the published ACMTP10 (shown)")
    say()
    say("| Series | cell | months | mean (ours - ACM) | corr levels | corr 12m |")
    say("|---|---|---:|---:|---:|---:|")
    us = fits["US"]
    for name, s0 in (("FS", us["fs_tp"]), ("RT_120", rt_n("US", MAIN)), ("ROLL120", us["roll"])):
        for lab, lo, hi in (("whole", lo_all, hi_all), *DECADES):
            s = compare(s0, acm, lo, hi)
            if s["n"]:
                say(
                    f"| {name} | {lab} | {s['n']:.0f} | {f2(s['mean'])} | {f3(s['corr'])} | "
                    f"{f3(s['corr12'])} |"
                )
    fsc = compare(us["fs_tp"], acm, min(rt_n("US", MAIN)), hi_all)
    rtc = compare(rt_n("US", MAIN), acm, lo_all, hi_all)
    say()
    say(
        f"On RT_120's months: FS vs ACM corr {fsc['corr']:.3f}, RT_120 vs ACM corr "
        f"{rtc['corr']:.3f} (difference {fsc['corr'] - rtc['corr']:+.3f})."
    )

    # ---- R4
    say()
    if "different series" in r1.values():
        r4 = "real-time parameters as the gate cell, full-span shown"
    elif all(v == "close" for v in r1.values()):
        r4 = "full-span parameters may be the gate cell, real-time shown"
    else:
        r4 = "real-time parameters as the gate cell"
    say(f"R4 (card, recommendation only): **{r4}**.")
    _write(lines)


def _write(lines: Sequence[str], dry: bool = False) -> None:  # pragma: no cover - output
    name = "tp-realtime-1-dry.md" if dry else "tp-realtime-1.md"
    out = RESULTS / name
    out.write_text(
        "# tp-realtime-1: full-span against real-time ACM term premia, run output\n\n"
        "Lane tp-realtime-1, card `research/cards/tp-realtime-1.md`; produced by "
        f"`research/lib/tprealtime1.py` ({'dry run' if dry else 'the one real run'}). "
        "Statistics only (no published ACM values).\n\n" + "\n".join(lines) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
