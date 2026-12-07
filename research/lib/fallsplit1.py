"""fall-split-1: does #276's re-entry phase gap depend on the size of the asset's fall before
the rule's exit (f1) or on the asset's prior skew (f2), and does either explain the flip on
COM8 / CCY4? Descriptive only. Card: research/cards/fall-split-1.md. Series, episodes and the
g form: commod-flip-1 (`commodflip1`) unchanged.

    GRIMSTRADE_DATA=<cache root> uv run --with xlrd python -I research/lib/fallsplit1.py run

Writes research/results/fall-split-1.{md,json}. `dry` loads and checks, prints no statistic.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commodflip1 as cf  # noqa: E402
import reentrylean1 as rl  # noqa: E402

IDEA = "fall-split-1"
GROUPS = ("COM8", "CCY4", "REST21")
FX4 = ("FX-JPY", "FX-GBP", "FX-CHF", "FX-SEK")
MARKS = ("F", "K")
PEAK_DAYS, PEAK_M = 730, 24
SD_DAYS, SD_M = 1095, 36
SD_MIN_D, SD_MIN_M = 252, 12
SKEW_M, SKEW_MIN_M, DAY_MIN = 120, 60, 15


# --------------------------------------------------------------------------- marks


def skew_g1(v: np.ndarray) -> float:
    """Adjusted sample skewness G1 = sqrt(n(n-1)) / (n-2) x m3 / m2^1.5."""
    n = len(v)
    if n < 3:
        return math.nan
    d = v - v.mean()
    m2, m3 = float((d**2).mean()), float((d**3).mean())
    if m2 <= 0:
        return math.nan
    return math.sqrt(n * (n - 1)) / (n - 2) * m3 / m2**1.5


def month_id(o: int) -> int:
    d = date.fromordinal(int(o))
    return d.year * 12 + d.month - 1


def monthly_logret(e: cf.Ep, idx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(month ids, monthly log returns) of one segment's steps; daily months need >= 15 steps."""
    mid = np.array([month_id(v) for v in e.o[idx]], dtype=np.int64)
    lr = np.log1p(e.bh[idx])
    if e.monthly:
        return mid, lr
    u, inv, cnt = np.unique(mid, return_inverse=True, return_counts=True)
    s = np.bincount(inv, weights=lr)
    ok = cnt >= DAY_MIN
    return u[ok], s[ok]


def marks(e: cf.Ep) -> dict[str, np.ndarray]:
    """Per re-entry: exit step, F (pre-exit fall / trailing sd), F_raw, T (total fall / sd),
    K (prior 120-month skew). nan where the card says missing."""
    lv = cf.levels_before(e)
    n = len(e.starts)
    out = {k: np.full(n, np.nan) for k in ("exit", "F", "F_raw", "T", "K", "sd")}
    seg_cache: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    for i, t in enumerate(e.starts):
        sidx = np.flatnonzero(e.seg == e.seg[t])
        a, b = int(sidx[0]), int(sidx[-1]) + 1
        fh = t + int(np.argmax(e.held[t:b]))
        prev = np.flatnonzero(e.held[a:fh])
        if len(prev) == 0:
            continue
        x = a + int(prev[-1]) + 1  # exit step: first flat step of the flat run
        out["exit"][i] = x
        if e.monthly:
            lo = max(a, x - PEAK_M)
            sd_idx = np.arange(max(a, x - SD_M), x)
            need = SD_MIN_M
        else:
            lo = int(sidx[np.searchsorted(e.o[sidx], e.o[x] - PEAK_DAYS)])
            sel = e.o[a:x] >= e.o[x] - SD_DAYS
            sd_idx = np.arange(a, x)[sel]
            need = SD_MIN_D
        L_x = lv[x]
        L_p = float(lv[lo : x + 1].max())
        L_min = float(lv[x : t + 1].min())
        fr = math.log(L_p / L_x)
        out["F_raw"][i] = fr
        if len(sd_idx) >= need:
            sd = float(e.bh[sd_idx].std(ddof=1) * math.sqrt(e.ann))
            out["sd"][i] = sd
            out["F"][i] = fr / sd
            out["T"][i] = math.log(L_p / L_min) / sd
        k = int(e.seg[t])
        if k not in seg_cache:
            seg_cache[k] = monthly_logret(e, sidx)
        mid, lr = seg_cache[k]
        mx = month_id(int(e.o[x]))
        w = (mid >= mx - SKEW_M) & (mid < mx)
        if w.sum() >= SKEW_MIN_M:
            out["K"][i] = skew_g1(lr[w])
    return out


# --------------------------------------------------------------------------- per series


def per_series(e: cf.Ep, mk: dict[str, np.ndarray]) -> dict[str, Any]:
    n = len(e.starts)
    row: dict[str, Any] = {"g_raw": cf.g_of(e, np.ones(n, dtype=bool)), "n_re": n}
    row["a"] = cf.t1(e)["a"]
    row["n_noexit"] = int(np.isnan(mk["exit"]).sum())
    for m in ("F", "K", "T", "F_raw"):
        v = mk[m]
        ok = np.isfinite(v)
        row[f"n_{m}"] = int(ok.sum())
        row[f"{m}bar"] = float(v[ok].mean()) if ok.any() else math.nan
        if m == "F_raw":
            continue
        if ok.sum() >= 2:
            med = float(np.median(v[ok]))
            hi = ok & (v > med)
            lo = ok & ~(v > med)
            gh = cf.g_of(e, hi) if hi.any() else math.nan
            gl = cf.g_of(e, lo) if lo.any() else math.nan
        else:
            gh = gl = math.nan
        row[f"{m}_g_hi"], row[f"{m}_g_lo"] = gh, gl
        row[f"{m}_hi_minus_lo"] = gh - gl
    return row


def bin_of(v: np.ndarray, c: Sequence[float]) -> np.ndarray:
    b = np.full(len(v), -1, dtype=np.int64)
    ok = np.isfinite(v)
    b[ok] = np.where(v[ok] <= c[0], 0, np.where(v[ok] <= c[1], 1, 2))
    return b


# --------------------------------------------------------------------------- statistics


def ols(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ beta
    dof = len(y) - X.shape[1]
    s2 = float(res @ res) / dof
    cov = s2 * np.linalg.inv(X.T @ X)
    return beta, np.sqrt(np.diag(cov))


def regress(per: dict[str, Any], core: list[str], y_key: str, m: str) -> dict[str, float]:
    names = [nm for nm in core if math.isfinite(per[nm][f"{m}bar"])]
    y = np.array([per[nm][y_key] for nm in names])
    d1 = np.array([per[nm]["group"] == "COM8" for nm in names], dtype=float)
    d2 = np.array([per[nm]["group"] == "CCY4" for nm in names], dtype=float)
    mb = np.array([per[nm][f"{m}bar"] for nm in names])
    one = np.ones(len(names))
    b0, _ = ols(y, np.column_stack([one, d1, d2]))
    b1, se1 = ols(y, np.column_stack([one, d1, d2, mb]))
    return {"n": float(len(names)), "d_COM8_without": float(b0[1]), "d_CCY4_without": float(b0[2]),
            "d_COM8_with": float(b1[1]), "d_CCY4_with": float(b1[2]), "beta": float(b1[3]),
            "t_beta": float(b1[3] / se1[3])}  # fmt: skip


def run() -> dict[str, Any]:
    eps = cf.load_eps()
    a276 = json.loads((rl.RESEARCH / "results" / "reentry-lean-1.json").read_text())["per"]
    pl = json.loads((rl.RESEARCH / "results" / "reentry-placebo-1.json").read_text())["per"]
    per: dict[str, dict[str, Any]] = {}
    ep_marks: dict[str, dict[str, np.ndarray]] = {}
    for e in eps:
        mk = marks(e)
        row = per_series(e, mk)
        if abs(row["g_raw"] - a276[e.name]["g_raw"]) >= 1e-9:  # reproduction guard
            raise RuntimeError(f"{e.name}: g_raw does not reproduce #276")
        row["group"] = cf.group_of(e.name, e.group)
        row["monthly"] = e.monthly
        row["d66"], row["Q_RND"] = pl[e.name]["d66"], pl[e.name]["Q_RND"]
        mk["u"] = cf.episode_marks(e)["u"]
        per[e.name] = row
        ep_marks[e.name] = mk
    core = [nm for nm, r in per.items() if r["group"] in GROUPS]
    by = {e.name: e for e in eps}
    S: dict[str, Any] = {}
    for m in ("F", "K", "T"):
        pooled = np.concatenate([ep_marks[nm][m] for nm in core])
        c = [float(v) for v in np.nanquantile(pooled, [1 / 3, 2 / 3])]
        gb: dict[str, list[float]] = {}
        nb: dict[str, list[int]] = {}
        for nm in core:
            b = bin_of(ep_marks[nm][m], c)
            gb[nm] = [cf.g_of(by[nm], b == k) if (b == k).any() else math.nan for k in range(3)]
            nb[nm] = [int((b == k).sum()) for k in range(3)]
            per[nm][f"{m}_gb"] = gb[nm]
            per[nm][f"{m}_nb"] = nb[nm]
        S[m] = summarise_mark(per, core, m, c)
    S["corr33"] = {f"{mb}bar~{y}": cf.corr([per[n][f"{mb}bar"] for n in core],
                                           [per[n][y] for n in core])
                   for mb in ("F", "K") for y in ("a", "d66", "Q_RND")}  # fmt: skip
    fu = np.concatenate([ep_marks[nm]["F"] for nm in core])
    uu = np.concatenate([ep_marks[nm]["u"] for nm in core])
    ok = np.isfinite(fu) & np.isfinite(uu)
    S["spearman_F_u"] = cf._spearman(fu[ok], uu[ok])
    S["corr_F_K_series"] = cf.corr([per[n]["Fbar"] for n in core], [per[n]["Kbar"] for n in core])
    S["missing"] = {g: {k: float(np.mean([1 - per[n][f"n_{k}"] / per[n]["n_re"]
                                          for n in core if per[n]["group"] == g]))
                        for k in ("F", "K")} for g in GROUPS}  # fmt: skip
    S["labels"] = {m: labels(S[m]) for m in MARKS}
    return {"per": per, "summary": S}


def members(per: dict[str, Any], g: str) -> list[str]:
    return [n for n, r in per.items() if r["group"] == g]


def summarise_mark(per: dict[str, Any], core: list[str], m: str, c: list[float]) -> dict[str, Any]:
    rest = members(per, "REST21")
    rest_m = [n for n in rest if per[n]["monthly"]]
    out: dict[str, Any] = {"cuts": c}
    out["A"] = cf.one_sample([per[n][f"{m}_hi_minus_lo"] for n in core])
    for nm in ("COM8", "CCY4", "REST21"):
        mem = members(per, nm)
        G = [float(np.nanmean([per[n][f"{m}_gb"][k] for n in mem])) for k in range(3)]
        cnt = np.array([sum(per[n][f"{m}_nb"][k] for n in mem) for k in range(3)], dtype=float)
        out[f"Gb_{nm}"] = G
        out[f"wb_{nm}"] = (cnt / cnt.sum()).tolist()
    wR = out["wb_REST21"]
    O_R = float(np.dot(wR, out["Gb_REST21"]))
    out["O_REST21"] = O_R
    reg_g = regress(per, core, "g_raw", m)
    reg_a = regress(per, core, "a", m)
    out["reg_g_raw"], out["reg_a"] = reg_g, reg_a
    for g in ("COM8", "CCY4"):
        mem = members(per, g)
        ref_f = rest_m if g == "COM8" else list(FX4)
        s: dict[str, Any] = {}
        s["Bi"] = cf.welch([per[n][f"{m}bar"] for n in mem], [per[n][f"{m}bar"] for n in rest])
        s["Bi_freq"] = cf.welch([per[n][f"{m}bar"] for n in mem],
                                [per[n][f"{m}bar"] for n in ref_f])  # fmt: skip
        Gb, wG = out[f"Gb_{g}"], out[f"wb_{g}"]
        O_G = float(np.dot(wG, Gb))
        noov = any((not math.isfinite(Gb[k])) and wR[k] > 0 for k in range(3))
        Z_G = math.nan if noov else float(np.dot(wR, Gb))
        s["O_G"], s["Z_G"] = O_G, Z_G
        s["halfway"] = bool(math.isfinite(Z_G) and cf.halfway(Z_G, O_G, O_R))
        dw, dwo = reg_g[f"d_{g}_with"], reg_g[f"d_{g}_without"]
        s["reg_shrinks"] = bool(abs(dw) <= abs(dwo) / 2 and abs(reg_g["t_beta"]) >= 2)
        for k, nmk in ((0, "bottom"), (1, "middle"), (2, "top")):
            s[f"C_{nmk}"] = cf.welch([per[n][f"{m}_gb"][k] for n in mem],
                                     [per[n][f"{m}_gb"][k] for n in rest])  # fmt: skip
            s[f"C_{nmk}_freq"] = cf.welch([per[n][f"{m}_gb"][k] for n in mem],
                                          [per[n][f"{m}_gb"][k] for n in ref_f])  # fmt: skip
        out[g] = s
    out["n_monthly_rest"] = len(rest_m)
    return out


def _loc(bot: dict[str, float], top: dict[str, float]) -> str:
    if top["t"] <= -2 and bot["diff"] > top["diff"] / 2:
        return "flip located at high M"
    if bot["t"] <= -2 and top["diff"] > bot["diff"] / 2:
        return "flip located at low M"
    return "not located"


def labels(Sm: dict[str, Any]) -> dict[str, dict[str, str]]:
    L: dict[str, dict[str, str]] = {}
    for g in ("COM8", "CCY4"):
        s = Sm[g]
        comp = abs(s["Bi"]["t"]) >= 2 and (s["halfway"] or s["reg_shrinks"])
        comp_f = abs(s["Bi_freq"]["t"]) >= 2 and (s["halfway"] or s["reg_shrinks"])
        loc = _loc(s["C_bottom"], s["C_top"])
        loc_f = _loc(s["C_bottom_freq"], s["C_top_freq"])
        overall = "effect" if (comp or loc != "not located") else "neither"
        L[g] = {
            "M-A": ("high M pays more" if Sm["A"]["t"] >= 2 else
                    "high M pays less" if Sm["A"]["t"] <= -2 else "no dependence shown"),
            "M-B composition": ("yes" if comp else "no")
            + f" (within frequency: {'yes' if comp_f else 'no'})",
            "M-C location": f"{loc} (within frequency: {loc_f})",
            "overall": overall,
        }  # fmt: skip
    return L


# --------------------------------------------------------------------------- report


def f(v: float, p: int = 3) -> str:
    return "nan" if not math.isfinite(v) else f"{v:+.{p}f}"


def wc(w: dict[str, float]) -> str:
    return f"{f(w['g'])} vs {f(w['rest'])} ({f(w['diff'])}, t {f(w['t'], 2)}, n {w['n']:.0f})"


NAMES = {"F": "pre-exit fall F (sd units)", "K": "prior 120-month skew K",
         "T": "total fall T (shown, no label)"}  # fmt: skip


def write(res: dict[str, Any]) -> str:
    S, per = res["summary"], res["per"]
    L = [
        "# fall-split-1 results (generated by `research/lib/fallsplit1.py run`; do not edit)",
        "",
        "All cells carded (research/cards/fall-split-1.md). g = commod-flip-1's g form. Series as",
        "units; Welch SE for group minus REST21; shared calendars ignored (t optimistic).",
        "Reproduction: g_raw equals #276's on all 38 series to 1e-9.",
        "",
        "## Labels (card's rules; M = F for f1, K for f2)",
        "",
        "| Mark | Group | M-A (33 series) | M-B composition | M-C location | overall |",
        "|---|---|---|---|---|---|",
    ]
    for m in MARKS:
        for g in ("COM8", "CCY4"):
            lab = S["labels"][m][g]
            L.append(f"| {m} | {g} | {lab['M-A']} | {lab['M-B composition']} | "
                     f"{lab['M-C location']} | {lab['overall']} |")  # fmt: skip
    for m in ("F", "K", "T"):
        Sm = S[m]
        A = Sm["A"]
        L += ["", f"## {NAMES[m]}", "",
              f"- Pooled tercile cut points over the 33 series' re-entries: {Sm['cuts'][0]:.3f}, "
              f"{Sm['cuts'][1]:.3f}",
              f"- M-A g_hi - g_lo (within-series median split): mean {f(A['mean'])} (SE "
              f"{A['se']:.3f}, t {f(A['t'], 2)}, n {A['n']:.0f})",
              "- Bin means G_b (bottom / middle / top) and re-entry shares w_b:"]  # fmt: skip
        for g in GROUPS:
            G, w = Sm[f"Gb_{g}"], Sm[f"wb_{g}"]
            L.append(f"  - {g}: G_b {' / '.join(f(v) for v in G)}; w_b "
                     f"{' / '.join(f'{v:.2f}' for v in w)}")  # fmt: skip
        L.append(f"- REST21 own-weighted gap O_R {f(Sm['O_REST21'])}")
        for key in ("reg_g_raw", "reg_a"):
            r = Sm[key]
            L.append(f"- OLS {key[4:]} ~ dummies (+ {m}bar), n {r['n']:.0f}: d_COM8 "
                     f"{f(r['d_COM8_without'])} -> {f(r['d_COM8_with'])}, d_CCY4 "
                     f"{f(r['d_CCY4_without'])} -> {f(r['d_CCY4_with'])}, beta {f(r['beta'])} "
                     f"(t {f(r['t_beta'], 2)})")  # fmt: skip
        L += ["", "| Marker | COM8 | CCY4 |", "|---|---|---|"]
        rows = [("B(i) series mean of M vs REST21", "Bi"),
                ("B(i) within frequency", "Bi_freq"),
                ("C bottom bin g vs REST21", "C_bottom"), ("C middle bin", "C_middle"),
                ("C top bin", "C_top"), ("C bottom within frequency", "C_bottom_freq"),
                ("C top within frequency", "C_top_freq")]  # fmt: skip
        for lab, k in rows:
            L.append(f"| {lab} | {wc(Sm['COM8'][k])} | {wc(Sm['CCY4'][k])} |")
        L.append(
            f"| B(ii) own-weighted O_G / standardised Z_G (halfway?) | "
            f"{f(Sm['COM8']['O_G'])} / {f(Sm['COM8']['Z_G'])} ({Sm['COM8']['halfway']}) | "
            f"{f(Sm['CCY4']['O_G'])} / {f(Sm['CCY4']['Z_G'])} ({Sm['CCY4']['halfway']}) |"
        )
        L.append(
            f"| B(iii) dummy halves with |t beta| >= 2? | {Sm['COM8']['reg_shrinks']} | "
            f"{Sm['CCY4']['reg_shrinks']} |"
        )
    L += ["", "## Shown", "",
          "- Correlations over the 33 series: "
          + ", ".join(f"{k} {f(v, 2)}" for k, v in S["corr33"].items()),
          f"- Spearman of F with commod-flip-1's run-up u over the 33 series' re-entries: "
          f"{f(S['spearman_F_u'], 2)}; corr of Fbar with Kbar over series "
          f"{f(S['corr_F_K_series'], 2)}",
          "- Share of re-entries with a missing mark (series mean): "
          + "; ".join(f"{g} F {v['F']:.2f}, K {v['K']:.2f}" for g, v in S["missing"].items()),
          "", "## Series", "",
          "| Series | Grp | n re | no exit | g_raw | a | Fbar | F_raw bar | Kbar | Tbar "
          "| F hi / lo | K hi / lo | F bins g | F bins n | K bins g | K bins n |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|---|---|---|"]  # fmt: skip
    for nm, r in per.items():
        fb = " / ".join(f(v, 2) for v in r.get("F_gb", []))
        kb = " / ".join(f(v, 2) for v in r.get("K_gb", []))
        fn = "/".join(str(v) for v in r.get("F_nb", []))
        kn = "/".join(str(v) for v in r.get("K_nb", []))
        L.append(
            f"| {nm} | {r['group']} | {r['n_re']} | {r['n_noexit']} | {f(r['g_raw'], 2)} | "
            f"{f(r['a'], 2)} | {r['Fbar']:.2f} | {r['F_rawbar']:.3f} | {f(r['Kbar'], 2)} | "
            f"{r['Tbar']:.2f} | {f(r['F_g_hi'], 2)} / {f(r['F_g_lo'], 2)} | "
            f"{f(r['K_g_hi'], 2)} / {f(r['K_g_lo'], 2)} | {fb} | {fn} | {kb} | {kn} |"
        )
    text = "\n".join(L) + "\n"
    (rl.RESEARCH / "results" / f"{IDEA}.md").write_text(text)
    (rl.RESEARCH / "results" / f"{IDEA}.json").write_text(json.dumps(res, indent=1) + "\n")
    return text


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "dry":  # plumbing: marks computed, no statistic
        es = cf.load_eps()
        tot = sum(len(e.starts) for e in es)
        print(len(es), "series,", tot, "re-entries; marks computed:",
              sum(len(marks(e)["F"]) for e in es))  # fmt: skip
    elif len(sys.argv) > 1 and sys.argv[1] == "run":
        print(write(run()))
