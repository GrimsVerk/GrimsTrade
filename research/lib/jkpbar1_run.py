# ruff: noqa: E501
"""jkp-bar-1: score the 153 JKP global factors at the pick bar and the mechanism bar, once.

    uv run python -I research/lib/jkpbar1_run.py          # needs the cache and pdftotext

Card: research/cards/jkp-bar-1.md. Reads only the cache: JKP global factor data (Jensen, Kelly
and Pedersen 2023, CC BY-NC 4.0; `DW3_JKP_PIN`), its cached documentation (Table 9 through
`pdftotext -layout`), Ken French monthly factors (`FRENCH_PIN`) and the committed weekly
returns store (six-asset `tsmom12`, robustness only). Nothing after 2025-10. Writes
research/results/jkp-bar-1.md and .json (statistics only: no return row) and appends the card's
rows to research/tries.md in the same run. Refuses to log twice (JKP_NOLOG=1 rewrites the
results only).
"""

from __future__ import annotations

import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from collections.abc import Mapping
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import jkpbar1 as jb  # noqa: E402
import osapbar1 as ob  # noqa: E402
import xs_century as xc  # noqa: E402
import xs_century_run as xr  # noqa: E402
from macro import cache_root  # noqa: E402
from snaps import DW3_JKP_PIN  # noqa: E402

IDEA = "jkp-bar-1"
LAST = date(2025, 10, 1)
RESULT = REPO / "research" / "results" / "jkp-bar-1.md"
RESULT_JSON = REPO / "research" / "results" / "jkp-bar-1.json"
TRIES = REPO / "research" / "tries.md"
PICK, MECH = 4.78, 3.19  # BAR.md rows through 2026-12-08 11:03; 0.10 / 141 one-sided
THR = (1.645, MECH, PICK)
EDGE = 0.31  # BAR.md close-rule edge over tsmom12 at N_eff 656
BAR_N, BAR_RHO = 1448, 0.55
LOCS = {"US": "usa", "XUS": "world_ex_us"}
M = dict[date, float]


def _month(s: str) -> date:
    return date(int(s[:4]), int(s[5:7]), 1)


def load_factors(fname: str, loc: str) -> tuple[dict[str, M], dict[str, int]]:
    """Signed monthly returns of every factor at one location, and each factor's direction."""
    out: dict[str, M] = {}
    dirs: dict[str, int] = {}
    with zipfile.ZipFile(cache_root() / DW3_JKP_PIN / fname) as z, z.open(z.namelist()[0]) as f:
        for row in csv.DictReader(io.TextIOWrapper(f)):
            if row["location"] != loc:
                continue
            m = _month(row["date"])
            if m > LAST or row["ret"] in ("", "NA"):
                continue
            out.setdefault(row["name"], {})[m] = float(row["ret"])
            dirs[row["name"]] = int(row["direction"])
    med = float(np.median([abs(v) for s in out.values() for v in s.values()]))
    assert med < 0.2, "returns are not decimals"
    return out, dirs


def table9(names: list[str]) -> dict[str, jb.Meta]:
    pdf = cache_root() / DW3_JKP_PIN / "Documentation.pdf"
    with tempfile.TemporaryDirectory() as td:
        txt = Path(td) / "doc.txt"
        subprocess.run(["pdftotext", "-layout", str(pdf), str(txt)], check=True)
        return jb.parse_table9(txt.read_text(), names)


def stats(r: np.ndarray, t: np.ndarray) -> dict[str, float]:
    sc = ob.diff_score(r, t)
    se = sc["d"] / sc["z"] if sc["z"] else sc["se_jk"]
    sc["se"] = abs(se)
    sc["up95"] = sc["d"] + 1.645 * sc["se"]
    return sc


def score_one(s: M, yard: M, lo: date | None, h: float) -> dict[str, object] | None:
    r, t = ob.aligned(s, yard, lo, LAST)
    if len(r) < ob.MIN_MONTHS:
        return None
    out: dict[str, object] = {"n": len(r)}
    for tag, cost in (("g", 0.0), ("n", h), ("n2", 2 * h)):
        sc = stats(r - cost, t)
        out[f"d_{tag}"], out[f"z_{tag}"], out[f"sr_{tag}"] = sc["d"], sc["z"], sc["sr_r"]
        if tag == "n":
            out["up95"], out["se"], out["sr_t"] = sc["up95"], sc["se"], sc["sr_t"]
    out["za_n"] = xc.alpha(r - h, t)["z_nw"]
    out["mean_g"] = float(r.mean())
    out["mean_n"] = float((r - h).mean())
    return out


def neg_label(up95: float) -> str:
    return "strong" if up95 < 0 else ("clean" if up95 < EDGE else "short")


def verdict(z: float, halves_pos: bool) -> str:
    if z >= PICK and halves_pos:
        return "not killed"
    if z >= MECH:
        return "near"
    return "killed"


def combo_score(c: M, yard: M) -> dict[str, object]:
    r, t = ob.aligned(c, yard, None, LAST)
    sc = stats(r, t)
    ms = sorted(m for m in set(c) & set(yard) if m <= LAST)
    half = ms[len(ms) // 2]
    h1 = ob.jk_memmel(*ob.aligned({m: c[m] for m in ms if m < half}, yard, None, LAST))
    h2 = ob.jk_memmel(*ob.aligned({m: c[m] for m in ms if m >= half}, yard, None, LAST))
    return {
        "first": ms[0].isoformat(),
        "last": ms[-1].isoformat(),
        "n": len(r),
        "sr": sc["sr_r"],
        "sr_t": sc["sr_t"],
        "d": sc["d"],
        "se": sc["se"],
        "z": sc["z"],
        "up95": sc["up95"],
        "d_h1": h1["d"],
        "d_h2": h2["d"],
        "za": xc.alpha(r, t)["z_nw"],
        "rho": sc["rho"],
    }


def counts(zs: list[float]) -> list[int]:
    return ob.count_at(zs, THR)


def eff_n(series: Mapping[str, M]) -> dict[str, float]:
    """Li-Ji effective N over the months where every series exists (else the latest start
    that keeps 80% of the series, stated)."""
    names = sorted(series)
    common = sorted(set.intersection(*(set(series[k]) for k in names)))
    used = names
    if len(common) < 60:
        starts = sorted(min(series[k]) for k in names)
        cut = starts[int(0.8 * len(names)) - 1]
        used = [k for k in names if min(series[k]) <= cut]
        common = sorted(set.intersection(*(set(series[k]) for k in used)))
    x = np.array([[series[k][m] for m in common] for k in used])
    c = np.corrcoef(x)
    return {
        "k": float(len(used)),
        "months": float(len(common)),
        "first": float(common[0].year),
        "li_ji": jb.effective_n(c),
        "mean_rho": float((c.sum() - len(used)) / (len(used) * (len(used) - 1))),
    }


def total_dd(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    return float(eq[-1] - 1.0), float(1.0 - (eq / np.maximum.accumulate(eq)).min())


def month_end(m: date) -> str:
    nxt = date(m.year + m.month // 12, m.month % 12 + 1, 1)
    return date.fromordinal(nxt.toordinal() - 1).isoformat()


def row_line(now: str, variant: str, kind: str, ms: list[date], r: np.ndarray | None) -> str:
    if r is None:
        sr = tot = dd = "-"
    else:
        a, b = total_dd(r)
        sr, tot, dd = f"{ob.sharpe(r):.2f}", f"{a * 100:+.1f}%", f"{b * 100:.1f}%"
    assert "|" not in variant
    return (f"| {now} | {IDEA} | {variant} | {kind} | train | {ms[0].isoformat()} | "
            f"{month_end(ms[-1])} | {sr} | {tot} | {dd} | - |")  # fmt: skip


def main() -> None:  # pragma: no cover - needs the cache
    nolog = bool(os.environ.get("JKP_NOLOG"))
    if f"| {IDEA} |" in TRIES.read_text() and not nolog:
        raise SystemExit("jkp-bar-1 rows already logged: the card allows one run")
    data: dict[str, dict[str, M]] = {}
    dirs: dict[str, int] = {}
    data["US"], dirs = load_factors("all_countries_all_factors_monthly_vw_cap.zip", "usa")
    data["XUS"], _ = load_factors("all_regions_all_factors_monthly_vw_cap.zip", "world_ex_us")
    meta = table9(sorted(dirs))
    sign_diff = sorted(n for n, m in meta.items() if m.sign != dirs[n])
    year = {n: jb.pub_year(m) for n, m in meta.items()}
    start = {n: jb.post_start(y) for n, y in year.items()}
    hair = {n: jb.HAIRCUT[jb.cost_class(m.cluster)] for n, m in meta.items()}
    cluster = {n: m.cluster for n, m in meta.items()}

    ff = xr.french_monthly("F-F_Research_Data_Factors_CSV.zip", ["Mkt-RF", "RF"])
    yard = {m: v for m, v in xr.tsmom_market(ff["Mkt-RF"], ff["RF"]).items() if m <= LAST}
    six = xr.tsmom_six(ff["RF"])

    res: dict[str, object] = {"sign_diff_table9_vs_data": sign_diff}
    singles: dict[str, dict[str, dict[str, object]]] = {}
    for loc in LOCS:
        post: dict[str, dict[str, object]] = {}
        for n, s in sorted(data[loc].items()):
            row: dict[str, object] = {"cluster": cluster[n], "year": year[n], "signif": meta[n].signif,
                                      "cls": jb.cost_class(cluster[n])}  # fmt: skip
            p = score_one(s, yard, start[n], hair[n])
            f = score_one(s, yard, None, hair[n])
            row["post"] = p
            row["full"] = f
            post[n] = row
        singles[loc] = post

    def zs(loc: str, win: str, key: str, sig: int | None = None) -> list[float]:
        out = []
        for r in singles[loc].values():
            x = r[win]
            if x is None or (sig is not None and r["signif"] != sig):
                continue
            out.append(float(x[key]))  # type: ignore[index]
        return out

    # themes and combinations
    themes: dict[str, dict[str, object]] = {}
    combos: dict[str, dict[str, object]] = {}
    combo_series: dict[str, M] = {}
    for loc in LOCS:
        for mult, tag in ((1.0, "net"), (0.0, "gross"), (2.0, "net2x")):
            sv = {n: {m: v - mult * hair[n] for m, v in s.items()} for n, s in data[loc].items()}
            st = {n: start[n] for n in sv}
            if tag == "net":
                for cl in jb.CLUSTERS:
                    mem = {n: s for n, s in sv.items() if cluster[n] == cl}
                    th, _ = ob.combine(mem, {n: st[n] for n in mem}, LAST, min_active=2)
                    if len([m for m in th if m in yard]) >= ob.MIN_MONTHS:
                        sc = combo_score(th, yard)
                        sc["up95_label"] = neg_label(float(sc["up95"]))  # type: ignore[arg-type]
                        themes[f"{loc} {cl}"] = sc
                    else:
                        themes[f"{loc} {cl}"] = {"n": len(th), "scored": False}
            c1, act = ob.combine(sv, st, LAST, min_active=20)
            c2, _ = ob.combine(sv, st, LAST, group=cluster, min_active=20)
            c3 = jb.trend_plus(yard, c1)
            for k, c in (("C1", c1), ("C2", c2), ("C3", c3)):
                key = f"{k}-{loc}-{tag}"
                combo_series[key] = c
                sc = combo_score(c, yard)
                if k == "C1":
                    sc["active_first"] = act[min(act)]
                    sc["active_last"] = act[max(act)]
                combos[key] = sc
        for k in ("C1", "C3"):
            c = combo_series[f"{k}-{loc}-net"]
            combos[f"{k}-{loc}-net-vs-six"] = combo_score(c, six)

    # effective N of the scored single-factor families (net returns, full series)
    effn = {}
    for loc in LOCS:
        sc = {n: data[loc][n] for n, r in singles[loc].items() if r["post"] is not None}
        effn[loc] = eff_n(sc)

    n_us = len(zs("US", "post", "z_n"))
    n_xus = len(zs("XUS", "post", "z_n"))
    n_th = sum(1 for v in themes.values() if v.get("scored", True))
    added = n_us + n_xus + n_th + 6
    bar_after = {
        "added": added,
        "rho055_neff": ob.n_eff(BAR_N + added, BAR_RHO),
        "rho055_z": ob.bar_z(ob.n_eff(BAR_N + added, BAR_RHO)),
        "indep_z": ob.bar_z(BAR_N + added),
    }

    # ---------------------------------------------------------------- tries rows
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    ym = sorted(yard)

    def c3s(loc: str, win: str, key: str, sig: int | None = None) -> str:
        c = counts(zs(loc, win, key, sig))
        return f"{c[0]}/{c[1]}/{c[2]}"

    def span(loc: str) -> list[date]:
        firsts = [start[n] for n, r in singles[loc].items() if r["post"] is not None]
        lo = max(min(firsts), min(m for s in data[loc].values() for m in s))
        return [m for m in ym if m >= lo]

    th_z = [float(v["z"]) for v in themes.values() if "z" in v]  # type: ignore[arg-type]
    null_n = {loc: len(zs(loc, "post", "z_n", 0)) for loc in LOCS}
    lines = [
        row_line(
            now,
            "comparator: tsmom12 rule on the US market (French Mkt), monthly, above bills; Sharpe monthly x sqrt(12)",
            "baseline",
            ym,
            np.array([yard[m] for m in ym]),
        ),  # fmt: skip
        row_line(
            now,
            f"empirical null (control, not a strategy; card research/cards/jkp-bar-1.md): JKP Orig. Signif. 0 factors post-publication, difference form vs tsmom12 US market, counts at z 1.645/3.19/4.78 net US {c3s('US', 'post', 'z_n', 0)} of {null_n['US']}, world ex US {c3s('XUS', 'post', 'z_n', 0)} of {null_n['XUS']}; alpha form net US {c3s('US', 'post', 'za_n', 0)}, XUS {c3s('XUS', 'post', 'za_n', 0)}; full sample net US {c3s('US', 'full', 'z_n', 0)}, XUS {c3s('XUS', 'full', 'z_n', 0)}",
            "control",
            span("US"),
            None,
        ),  # fmt: skip
        row_line(
            now,
            f"post-publication search US, N = {n_us} JKP factors (counts as {n_us} tries; Li-Ji effective N {effn['US']['li_ji']:.0f}): net counts at z 1.645/3.19/4.78 {c3s('US', 'post', 'z_n')}, gross {c3s('US', 'post', 'z_g')}, 2x net {c3s('US', 'post', 'z_n2')}; max net z {max(zs('US', 'post', 'z_n')):+.2f}; vs tsmom12 US market",
            "search",
            span("US"),
            None,
        ),  # fmt: skip
        row_line(
            now,
            f"post-publication search world ex US, N = {n_xus} JKP factors (counts as {n_xus} tries; Li-Ji effective N {effn['XUS']['li_ji']:.0f}): net counts at z 1.645/3.19/4.78 {c3s('XUS', 'post', 'z_n')}, gross {c3s('XUS', 'post', 'z_g')}, 2x net {c3s('XUS', 'post', 'z_n2')}; max net z {max(zs('XUS', 'post', 'z_n')):+.2f}; vs tsmom12 US market",
            "search",
            span("XUS"),
            None,
        ),  # fmt: skip
        row_line(
            now,
            f"post-publication theme search, N = {n_th} JKP cluster returns US and world ex US, equal weight of entered factors net (counts as {n_th} tries): counts at z 1.645/3.19/4.78 {'/'.join(str(x) for x in counts(th_z))}; max z {max(th_z):+.2f}",
            "search",
            span("US"),
            None,
        ),  # fmt: skip
        row_line(
            now,
            f"full-sample screen (descriptive, in-sample inflated, not selectable): JKP factors net counts at z 1.645/3.19/4.78 US {c3s('US', 'full', 'z_n')} of {len(zs('US', 'full', 'z_n'))}, world ex US {c3s('XUS', 'full', 'z_n')} of {len(zs('XUS', 'full', 'z_n'))}",
            "screen",
            ym,
            None,
        ),  # fmt: skip
    ]
    desc = {
        "C1": "equal weight of all JKP factors from the year after publication",
        "C2": "cluster-balanced equal weight of JKP factors, post-publication entry",
        "C3": "half risk tsmom12 US market rule, half C1 (inverse 36-month vol)",
    }
    for loc in LOCS:
        for k in ("C1", "C2", "C3"):
            for tag, kind in (("net", "variant"), ("gross", "robustness"), ("net2x", "robustness")):
                key = f"{k}-{loc}-{tag}"
                c = combo_series[key]
                ms = sorted(c)
                sc = combos[key]
                lines.append(row_line(now, f"{key}: {desc[k]} ({'US' if loc == 'US' else 'world ex US'}); long-short self-financing, monthly x sqrt(12); vs tsmom12 US market d {float(sc['d']):+.2f}, z {float(sc['z']):+.2f}",  # type: ignore[arg-type]
                                      kind, ms, np.array([c[m] for m in ms])))  # fmt: skip
        for k in ("C1", "C3"):
            sc = combos[f"{k}-{loc}-net-vs-six"]
            c = combo_series[f"{k}-{loc}-net"]
            ms6 = sorted(set(c) & set(six))
            lines.append(row_line(now, f"{k}-{loc}-net vs six-asset tsmom12 (store, above French RF): d {float(sc['d']):+.2f}, z {float(sc['z']):+.2f}",  # type: ignore[arg-type]
                                  "robustness", ms6, np.array([c[m] for m in ms6])))  # fmt: skip
    for ln in lines:
        assert ln.count("|") == 12, ln
    if not nolog:
        with TRIES.open("a") as fh:
            fh.write("\n".join(lines) + "\n")

    # ---------------------------------------------------------------- results
    res.update(
        {
            "generated": now,
            "yardstick": {
                "first": ym[0].isoformat(),
                "last": ym[-1].isoformat(),
                "sr": ob.sharpe(np.array([yard[m] for m in ym])),
            },  # fmt: skip
            "singles": singles,
            "themes": themes,
            "combos": combos,
            "effective_n": effn,
            "bar_after": bar_after,
            "n_factors": {loc: len(data[loc]) for loc in LOCS},
            "series_first": {
                loc: min(min(s) for s in data[loc].values()).isoformat() for loc in LOCS
            },
        }
    )
    RESULT_JSON.write_text(json.dumps(res, indent=1, default=str, sort_keys=True) + "\n")
    RESULT.write_text(render(res, zs, now))
    print(summary(res, zs))


def _q(z: list[float]) -> str:
    q = ob.quantiles(z)
    return " / ".join(f"{q[k]:+.2f}" for k in ("p50", "p90", "p95", "max")) if q else "-"


def render(res: dict[str, object], zs, now: str) -> str:  # type: ignore[no-untyped-def]  # pragma: no cover
    L: list[str] = []
    w = L.append
    w("# jkp-bar-1 results (statistics only)")
    w("")
    w(f"Generated {now} UTC by `research/lib/jkpbar1_run.py` (card `research/cards/jkp-bar-1.md`).")
    w(
        "Source: Jensen, Kelly and Pedersen (2023, JF), global factor data (jkpfactors.com, CC BY-NC 4.0),"
    )
    w(
        "capped value-weight tercile long-short factors, USD excess returns; Ken French monthly factors."
    )
    w("Months to 2025-10. No return row is reproduced here.")
    w("")
    y = res["yardstick"]
    w(
        f"Yardstick: `tsmom12` rule on the US market above bills, {y['first'][:7]}..{y['last'][:7]}, annual Sharpe {y['sr']:.2f}."
    )  # type: ignore[index]
    w(
        f"Bars: pick z >= {PICK}, mechanism z >= {MECH}; 1.645 beside. Factors: US {res['n_factors']['US']}, world ex US {res['n_factors']['XUS']} (series from {res['series_first']['XUS'][:7]})."
    )  # type: ignore[index]
    w(
        f"Table 9 sign differs from the data's direction for: {', '.join(res['sign_diff_table9_vs_data']) or 'none'} (data used)."
    )  # type: ignore[arg-type]
    w("")
    w("## Single factors (difference form vs the yardstick; counts at z >= 1.645 / 3.19 / 4.78)")
    w("")
    w(
        "| Location, window, set, costs | Scored | z >= 1.645 | z >= 3.19 | z >= 4.78 | z p50 / p90 / p95 / max |"
    )
    w("|---|---:|---:|---:|---:|---|")
    for loc, ln in (("US", "US"), ("XUS", "world ex US")):
        for win, wn in (("post", "post-publication"), ("full", "full sample")):
            for sig, sn in ((None, "all"), (1, "Orig. Signif. 1"), (0, "Orig. Signif. 0 (null)")):
                for key, cn in (
                    ("z_g", "gross"),
                    ("z_n", "net"),
                    ("z_n2", "2x net"),
                    ("za_n", "net, ALPHA form"),
                ):
                    if win == "full" and key == "z_n2":
                        continue
                    z = zs(loc, win, key, sig)
                    c = counts(z)
                    w(f"| {ln}, {wn}, {sn}, {cn} | {len(z)} | {c[0]} | {c[1]} | {c[2]} | {_q(z)} |")
    w("")
    singles = res["singles"]
    for loc, ln in (("US", "US"), ("XUS", "world ex US")):
        rows = [(n, r) for n, r in singles[loc].items() if r["post"] is not None]  # type: ignore[attr-defined]
        not_sc = sorted(n for n, r in singles[loc].items() if r["post"] is None)  # type: ignore[attr-defined]
        rows.sort(key=lambda x: -float(x[1]["post"]["z_n"]))
        labs = [neg_label(float(r["post"]["up95"])) for _, r in rows]
        mg = [float(r["post"]["mean_g"]) for _, r in rows]
        mn = [float(r["post"]["mean_n"]) for _, r in rows]
        months = [int(r["post"]["n"]) for _, r in rows]
        w(f"### {ln}: post-publication, net")
        w("")
        w(
            f"- Scored {len(rows)}; not scored (< 60 post-publication months) {len(not_sc)}: {', '.join(not_sc)}."
        )
        w(
            f"- Median months {int(np.median(months))}; mean return a month gross {np.mean(mg) * 100:.3f}%, net {np.mean(mn) * 100:.3f}%; positive net mean {sum(1 for x in mn if x > 0)} of {len(mn)}."
        )
        w(
            f"- Upper 95% bound of d below +{EDGE} (cleaner negative): {sum(1 for x in labs if x != 'short')} of {len(labs)} (below 0, strong: {labs.count('strong')})."
        )
        w("- Top 5 by net z (factor, cluster, publication year, months, net SR, d, z, alpha z):")
        for n, r in rows[:5]:
            p = r["post"]
            w(
                f"  - {n} ({r['cluster']}, {r['year']}): {p['n']} months, SR {p['sr_n']:.2f}, d {p['d_n']:+.2f}, z {p['z_n']:+.2f}, alpha z {p['za_n']:+.2f}"
            )
        by: dict[str, list[float]] = {}
        for _, r in rows:
            by.setdefault(str(r["cls"]), []).append(float(r["post"]["z_n"]))
        w(
            "- By cost class (scored, median net z): "
            + "; ".join(f"{k} {len(v)} ({np.median(v):+.2f})" for k, v in sorted(by.items()))
        )
        w("")
    w("## Themes (13 clusters, equal weight of entered factors, net; post-publication entry)")
    w("")
    w("| Theme | Months | SR | d | SE | z | upper 95% | negative | alpha z |")
    w("|---|---:|---:|---:|---:|---:|---:|---|---:|")
    for k, v in res["themes"].items():  # type: ignore[attr-defined]
        if "z" not in v:
            w(f"| {k} | {v['n']} | not scored | | | | | | |")
            continue
        w(
            f"| {k} ({v['first'][:7]}..) | {v['n']} | {v['sr']:.2f} | {v['d']:+.2f} | {v['se']:.2f} | {v['z']:+.2f} | {v['up95']:+.2f} | {v['up95_label']} | {v['za']:+.2f} |"
        )
    w("")
    w("## Fixed combinations")
    w("")
    w(
        "| Combination | Window | Months | SR | yardstick SR | d | SE | z | d 1st half | d 2nd half | upper 95% | alpha z | verdict |"
    )
    w("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for k, v in res["combos"].items():  # type: ignore[attr-defined]
        vd = verdict(float(v["z"]), v["d_h1"] > 0 and v["d_h2"] > 0) if k.endswith("-net") else "-"
        w(
            f"| {k} | {v['first'][:7]}..{v['last'][:7]} | {v['n']} | {v['sr']:.2f} | {v['sr_t']:.2f} | {v['d']:+.2f} | {v['se']:.2f} | {v['z']:+.2f} | {v['d_h1']:+.2f} | {v['d_h2']:+.2f} | {v['up95']:+.2f} | {v['za']:+.2f} | {vd} |"
        )
    for loc in LOCS:
        v = res["combos"][f"C1-{loc}-net"]  # type: ignore[index]
        w(
            f"\nC1-{loc}: {v['active_first']} factors entered at the start, {v['active_last']} at the end."
        )
    w("")
    w("## Effective N and the bar after")
    w("")
    for loc, e in res["effective_n"].items():  # type: ignore[attr-defined]
        w(
            f"- {loc}: Li-Ji effective N {e['li_ji']:.1f} of {int(e['k'])} scored factors (correlation over {int(e['months'])} common months from {int(e['first'])}; mean pairwise rho {e['mean_rho']:+.2f})."
        )
    b = res["bar_after"]
    w(
        f"- Counting proposal adds {b['added']} tries: at rho 0.55 (A.3, simple form) N_eff {b['rho055_neff']:.0f}, z {b['rho055_z']:.2f}; at independence z {b['indep_z']:.2f}."
    )
    w("")
    return "\n".join(L)


def summary(res: dict[str, object], zs) -> str:  # type: ignore[no-untyped-def]  # pragma: no cover
    out = []
    for loc in LOCS:
        out.append(
            f"{loc}: post net counts {counts(zs(loc, 'post', 'z_n'))} of {len(zs(loc, 'post', 'z_n'))}; max {max(zs(loc, 'post', 'z_n')):+.2f}; gross {counts(zs(loc, 'post', 'z_g'))}"
        )
    for k, v in res["combos"].items():  # type: ignore[attr-defined]
        out.append(f"{k}: SR {v['sr']:.2f} d {v['d']:+.2f} z {v['z']:+.2f}")
    return "\n".join(out)


if __name__ == "__main__":
    main()
