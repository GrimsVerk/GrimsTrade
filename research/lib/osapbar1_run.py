# ruff: noqa: E501
"""osap-bar-1: score OSAP's 212 predictors and 114 placebos at the pick bar, once.

    uv run --with pyarrow --with pandas python -I research/lib/osapbar1_run.py

Card: research/cards/osap-bar-1.md. Reads only the cache: OSAP release 2026.10 (`DW3_OSAP_PIN`,
Chen and Zimmermann, CC BY 4.0), Ken French monthly factors (`FRENCH_PIN`) and the committed
weekly returns store (six-asset `tsmom12`, robustness only). Nothing after 2025-10. Writes
research/results/osap-bar-1.md (statistics only: no return row) and appends the card's rows to
research/tries.md in the same run. Refuses to run twice (rows of the idea already logged).
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "src"))
import osapbar1 as ob  # noqa: E402
import xs_century as xc  # noqa: E402
import xs_century_run as xr  # noqa: E402
from macro import cache_root  # noqa: E402
from snaps import DW3_OSAP_PIN  # noqa: E402

IDEA = "osap-bar-1"
LAST = date(2025, 10, 1)
RESULT = REPO / "research" / "results" / "osap-bar-1.md"
TRIES = REPO / "research" / "tries.md"
BAR_N, BAR_NEFF, BAR_RHO = 1189, 539, 0.55  # BAR.md on main, rows through 2026-12-08 00:30
M = dict[date, float]


def load() -> tuple[dict[str, M], dict[str, M], list[dict[str, object]]]:
    import pandas as pd

    root = cache_root() / DW3_OSAP_PIN
    doc = pd.read_csv(root / "SignalDoc.csv")
    out = []
    for f in ("PredictorPortsFull.parquet", "PlaceboPortsFull.parquet"):
        df = pd.read_parquet(
            root / f, columns=["signalname", "port", "date", "ret"], filters=[("port", "==", "LS")]
        )
        df["m"] = pd.to_datetime(df["date"]).dt.to_period("M").dt.to_timestamp()
        s: dict[str, M] = {}
        for name, g in df.groupby("signalname"):
            s[str(name)] = {
                ts.date(): float(v) / 100.0
                for ts, v in zip(g["m"], g["ret"], strict=True)
                if v == v and ts.date() <= LAST
            }
        out.append(s)
    meta = doc.to_dict("records")
    return out[0], out[1], meta


def score_set(
    series: Mapping[str, M], meta: Mapping[str, dict[str, object]], yard: M, window: str
) -> list[dict[str, object]]:
    """One row per signal: window, cost class, d / z (difference form) gross, net, 2x net, and
    the alpha-form z (net)."""
    rows = []
    for name, s in sorted(series.items()):
        info = meta.get(name)
        if info is None:
            continue
        year = int(info["Year"])  # type: ignore[call-overload]
        lo = ob.post_pub_start(year) if window == "post" else None
        pp = info.get("Portfolio Period")
        cls = ob.cost_class(float(pp) if pp is not None else None, str(info.get("Cat.Data")))
        h = ob.HAIRCUT[cls]
        r, t = ob.aligned(s, yard, lo, LAST)
        row: dict[str, object] = {"name": name, "cls": cls, "year": year, "n": len(r),
                                  "pred": str(info.get("Predictability in OP"))}  # fmt: skip
        if len(r) < ob.MIN_MONTHS:
            row["scored"] = False
            rows.append(row)
            continue
        row["scored"] = True
        for tag, cost in (("g", 0.0), ("n", h), ("n2", 2 * h)):
            sc = ob.diff_score(r - cost, t)
            row[f"d_{tag}"], row[f"z_{tag}"], row[f"sr_{tag}"] = sc["d"], sc["z"], sc["sr_r"]
            row[f"seb_{tag}"] = sc["se_boot"]
        row["sr_t"] = ob.sharpe(t)
        row["za_n"] = xc.alpha(r - h, t)["z_nw"]
        row["mean_n"] = float((r - h).mean())
        row["mean_g"] = float(r.mean())
        rows.append(row)
    return rows


def zs(rows: list[dict[str, object]], key: str) -> list[float]:
    return [float(r[key]) for r in rows if r.get("scored")]  # type: ignore[arg-type]


def calib_line(label: str, rows: list[dict[str, object]], key: str) -> str:
    z = zs(rows, key)
    c = ob.count_at(z)
    q = ob.quantiles(z)
    n = len(z)
    cells = " | ".join(f"{k} ({k / n:.1%})" if n else "-" for k in c)
    qs = " / ".join(f"{q[k]:+.2f}" for k in ("p50", "p90", "p95", "p99", "max")) if q else "-"
    return f"| {label} | {n} | {cells} | {qs} |"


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
    return (f"| {now} | {IDEA} | {variant} | {kind} | train | {ms[0].isoformat()} | "
            f"{month_end(ms[-1])} | {sr} | {tot} | {dd} | - |")  # fmt: skip


def combo_score(c: M, yard: M, lo: date | None = None) -> dict[str, float]:
    r, t = ob.aligned(c, yard, lo, LAST)
    out = ob.diff_score(r, t)
    out["za"] = xc.alpha(r, t)["z_nw"]
    out["mix_gain"] = xc.best_mix(r, t)["gain"]
    out["mean"] = float(r.mean())
    return out


def main() -> None:
    nolog = bool(os.environ.get("OSAP_NOLOG"))  # rewrite the result only, after a logged run
    if f"| {IDEA} |" in TRIES.read_text() and not nolog:
        raise SystemExit("osap-bar-1 rows already logged: the card allows one run")
    preds, placs, meta_rows = load()
    meta = {str(m["Acronym"]): m for m in meta_rows}
    for m in meta.values():
        for k in ("Portfolio Period",):
            v = m.get(k)
            m[k] = None if v is None or (isinstance(v, float) and math.isnan(v)) else v
    pred_names = {k for k, m in meta.items() if m["Cat.Signal"] == "Predictor"}
    plac_names = {k for k, m in meta.items() if m["Cat.Signal"] == "Placebo"}
    preds = {k: v for k, v in preds.items() if k in pred_names}
    placs = {k: v for k, v in placs.items() if k in plac_names}

    ff = xr.french_monthly("F-F_Research_Data_Factors_CSV.zip", ["Mkt-RF", "RF"])
    yard = xr.tsmom_market(ff["Mkt-RF"], ff["RF"])
    ym = sorted(yard)

    res = {
        ("pred", "post"): score_set(preds, meta, yard, "post"),
        ("pred", "full"): score_set(preds, meta, yard, "full"),
        ("plac", "post"): score_set(placs, meta, yard, "post"),
        ("plac", "full"): score_set(placs, meta, yard, "full"),
    }
    pp = [r for r in res[("plac", "post")] if r.get("scored")]
    pr = [r for r in res[("pred", "post")] if r.get("scored")]

    # combinations (post-publication entry), net of each predictor's own haircut
    starts = {k: ob.post_pub_start(int(meta[k]["Year"])) for k in preds}  # type: ignore[call-overload]
    hair = {
        k: ob.HAIRCUT[
            ob.cost_class(
                float(meta[k]["Portfolio Period"])
                if meta[k]["Portfolio Period"] is not None
                else None,  # type: ignore[arg-type]
                str(meta[k]["Cat.Data"]),
            )
        ]
        for k in preds
    }
    group = {k: str(meta[k]["Cat.Data"]) for k in preds}

    def scaled(mult: float) -> dict[str, M]:
        return {k: {m: v - mult * hair[k] for m, v in s.items()} for k, s in preds.items()}

    combos: dict[str, tuple[M, dict[date, int]]] = {}
    for mult, tag in ((1.0, "net"), (0.0, "gross"), (2.0, "net2x")):
        sv = scaled(mult)
        combos[f"C1-{tag}"] = ob.combine(sv, starts, LAST)
        combos[f"C2-{tag}"] = ob.combine(sv, starts, LAST, group=group)
    c1, act = combos["C1-net"]
    c1m = sorted(c1)
    half = c1m[len(c1m) // 2]
    cs = {k: combo_score(v[0], yard) for k, v in combos.items()}
    halves: dict[str, tuple[dict[str, float], dict[str, float]]] = {}
    for k in ("C1-net", "C2-net"):
        c = combos[k][0]
        first = {m: v for m, v in c.items() if m < half}
        halves[k] = (combo_score(first, yard), combo_score(c, yard, half))
    six = xr.tsmom_six(ff["RF"])
    cs_six = combo_score(c1, six)

    # ---------------------------------------------------------------- tries rows
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")

    def counts(rows: list[dict[str, object]], key: str) -> str:
        c = ob.count_at(zs(rows, key))
        return f"{c[0]}/{c[1]}/{c[2]}"

    first_pp = min(ob.post_pub_start(int(r["year"])) for r in pr + pp)  # type: ignore[call-overload]
    span_pp = [m for m in ym if m >= first_pp]
    yr = np.array([yard[m] for m in ym])
    lines = [
        row_line(
            now,
            "comparator: tsmom12 rule on the US market (French Mkt), monthly, above bills; Sharpe monthly x sqrt(12)",
            "baseline",
            ym,
            yr,
        ),
        row_line(
            now,
            f"placebo calibration (control, not a strategy; card research/cards/osap-bar-1.md): {len(pp)} OSAP placebos post-publication, difference form vs tsmom12 US market, counts at z 1.645/3.27/4.72 gross {counts(pp, 'z_g')}, net {counts(pp, 'z_n')}, 2x net {counts(pp, 'z_n2')}; full sample net {counts(res[('plac', 'full')], 'z_n')}; results/osap-bar-1.md",
            "control",
            span_pp,
            None,
        ),
        row_line(
            now,
            f"post-publication search, N = {len(pr)} published OSAP predictors (counts as {len(pr)} tries, proposal): net counts at z 1.645/3.27/4.72 {counts(pr, 'z_n')}, gross {counts(pr, 'z_g')}, 2x net {counts(pr, 'z_n2')}; max net z {max(zs(pr, 'z_n')):+.2f}; bar 4.72 cleared by {ob.count_at(zs(pr, 'z_n'))[2]}",
            "search",
            span_pp,
            None,
        ),
        row_line(
            now,
            f"full-sample screen (descriptive, in-sample inflated, not selectable): {len(zs(res[('pred', 'full')], 'z_n'))} predictors, net counts at z 1.645/3.27/4.72 {counts(res[('pred', 'full')], 'z_n')}",
            "screen",
            ym,
            None,
        ),
    ]
    for k, kind in (("C1-net", "variant"), ("C2-net", "variant"), ("C1-gross", "robustness"),
                    ("C1-net2x", "robustness"), ("C2-gross", "robustness"), ("C2-net2x", "robustness")):  # fmt: skip
        c = combos[k][0]
        ms = sorted(c)
        sc = cs[k]
        desc = {
            "C1": "equal weight of all predictors from the year after publication",
            "C2": "Cat.Data-balanced equal weight, post-publication entry",
        }[k[:2]]
        lines.append(
            row_line(
                now,
                f"{k}: {desc}; long-short self-financing, monthly x sqrt(12); vs tsmom12 US market d {sc['d']:+.2f}, z {sc['z']:+.2f}",
                kind,
                ms,
                np.array([c[m] for m in ms]),
            )
        )
    ms6 = sorted(set(c1) & set(six))
    lines.append(
        row_line(
            now,
            f"C1-net vs six-asset tsmom12 (store, above French RF): d {cs_six['d']:+.2f}, z {cs_six['z']:+.2f}",
            "robustness",
            ms6,
            np.array([c1[m] for m in ms6]),
        )
    )
    for ln in lines:
        assert ln.count("|") == 12, ln
    if not nolog:
        with TRIES.open("a") as fh:
            fh.write("\n".join(lines) + "\n")
    # ---------------------------------------------------------------- write the result
    L: list[str] = []
    w = L.append
    w("# osap-bar-1 results (statistics only)")
    w("")
    w(
        f"Generated {now} UTC by `research/lib/osapbar1_run.py` (card `research/cards/osap-bar-1.md`)."
    )
    w("Source: Open Source Asset Pricing, Chen and Zimmermann (2022, Critical Finance Review),")
    w("release 2026.10 (Hugging Face `OpenSourceAP/CrossSection`, CC BY 4.0); Ken French monthly")
    w(
        "factors. Long-short portfolios `port == LS` (original-paper construction), months to 2025-10."
    )
    w("No return row is reproduced here.")
    w("")
    w(f"Yardstick: `tsmom12` on the US market above bills, {ym[0]:%Y-%m}..{ym[-1]:%Y-%m}, "
      f"annual Sharpe {ob.sharpe(np.array([yard[m] for m in ym])):.2f}.")  # fmt: skip
    w("")
    w("## Calibration table (difference form, z = d / SE; counts at z >= 1.645 / 3.27 / 4.72)")
    w("")
    w(
        "| Set, window, costs | Scored | z >= 1.645 | z >= 3.27 | z >= 4.72 | z quantiles p50 / p90 / p95 / p99 / max |"
    )
    w("|---|---:|---:|---:|---:|---|")
    for (s, win), rows in res.items():
        lab = (
            {"pred": "Predictors", "plac": "Placebos"}[s]
            + ", "
            + {"post": "post-publication", "full": "full sample"}[win]
        )
        for key, cl in (
            ("z_g", "gross"),
            ("z_n", "net"),
            ("z_n2", "2x net"),
            ("za_n", "net, ALPHA form"),
        ):
            w(calib_line(f"{lab}, {cl}", rows, key))
    w("")
    for (s, win), rows in res.items():
        ns = [r for r in rows if not r.get("scored")]
        w(f"- {s} {win}: {len(rows)} signals with a series, {len(ns)} not scored (< {ob.MIN_MONTHS} months); "
          f"median months {int(np.median([r['n'] for r in rows if r.get('scored')]))}.")  # type: ignore[misc]  # fmt: skip
    w(f"- Signals in SignalDoc: {len(pred_names)} predictors, {len(plac_names)} placebos; with an LS series: "
      f"{len(preds)} and {len(placs)}.")  # fmt: skip
    w("")
    p95 = ob.quantiles(zs(pp, "z_n")).get("p95", float("nan"))
    w(f"Predictors whose post-publication net z exceeds the placebos' post-publication net 95th percentile "
      f"({p95:+.2f}): {sum(1 for r in pr if float(r['z_n']) > p95)} of {len(pr)} (one-sided 5% each, not deflated).")  # type: ignore[arg-type]  # fmt: skip
    w("")
    w("## Post-publication predictors: means and decay")
    w("")
    full = {str(r["name"]): r for r in res[("pred", "full")] if r.get("scored")}
    mg_post = np.mean([float(r["mean_g"]) for r in pr])  # type: ignore[arg-type]
    mg_full = np.mean([float(full[str(r["name"])]["mean_g"]) for r in pr if str(r["name"]) in full])  # type: ignore[arg-type]
    mn_post = np.mean([float(r["mean_n"]) for r in pr])  # type: ignore[arg-type]
    w(f"- Mean monthly gross return, post-publication {mg_post * 100:.3f}% vs full sample {mg_full * 100:.3f}% "
      f"(ratio {mg_post / mg_full:.2f}); net post-publication {mn_post * 100:.3f}%.")  # fmt: skip
    w(f"- Median annual Sharpe post-publication: gross {np.median(zs(pr, 'sr_g')):.2f}, net {np.median(zs(pr, 'sr_n')):.2f}; "
      f"median yardstick Sharpe over the same months {np.median(zs(pr, 'sr_t')):.2f}; median d net {np.median(zs(pr, 'd_n')):+.2f}.")  # fmt: skip
    w(f"- Positive net mean: {sum(1 for r in pr if float(r['mean_n']) > 0)} of {len(pr)}.")  # type: ignore[arg-type]
    w("")
    w("| Split (post-publication, net) | Scored | z >= 1.645 | z >= 3.27 | z >= 4.72 | median z |")
    w("|---|---:|---:|---:|---:|---:|")
    splits = {
        "cost class low": lambda r: r["cls"] == "low",
        "cost class mid": lambda r: r["cls"] == "mid",
        "cost class high": lambda r: r["cls"] == "high",
        "published <= 2005": lambda r: int(r["year"]) <= 2005,
        "published > 2005": lambda r: int(r["year"]) > 2005,
        "OSAP 1_clear": lambda r: r["pred"] == "1_clear",
        "OSAP 2_likely": lambda r: r["pred"] == "2_likely",
    }
    for lab, f in splits.items():
        sub = [r for r in pr if f(r)]
        z = zs(sub, "z_n")
        c = ob.count_at(z)
        med = f"{np.median(z):+.2f}" if z else "-"
        w(f"| {lab} | {len(z)} | {c[0]} | {c[1]} | {c[2]} | {med} |")
    w("")
    w(
        "Top 10 predictors by post-publication net z (difference form decides; bootstrap SE used when JK z >= 3):"
    )
    w("")
    w("| Signal | Class | Published | Months | SR net | d net | z net | z gross | z alpha (net) |")
    w("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for r in sorted(pr, key=lambda r: -float(r["z_n"]))[:10]:  # type: ignore[arg-type]
        w(f"| {r['name']} | {r['cls']} | {r['year']} | {r['n']} | {float(r['sr_n']):.2f} | "  # type: ignore[arg-type]
          f"{float(r['d_n']):+.2f} | {float(r['z_n']):+.2f} | {float(r['z_g']):+.2f} | {float(r['za_n']):+.2f} |")  # type: ignore[arg-type]  # fmt: skip
    w("")
    w("Top 5 placebos by post-publication net z:")
    w("")
    w("| Placebo | Class | Published | Months | SR net | d net | z net | z alpha (net) |")
    w("|---|---|---:|---:|---:|---:|---:|---:|")
    for r in sorted(pp, key=lambda r: -float(r["z_n"]))[:5]:  # type: ignore[arg-type]
        w(f"| {r['name']} | {r['cls']} | {r['year']} | {r['n']} | {float(r['sr_n']):.2f} | "  # type: ignore[arg-type]
          f"{float(r['d_n']):+.2f} | {float(r['z_n']):+.2f} | {float(r['za_n']):+.2f} |")  # type: ignore[arg-type]  # fmt: skip
    w("")
    w("## Fixed combinations (post-publication entry)")
    w("")
    w(f"C1 starts {c1m[0]:%Y-%m} with {act[c1m[0]]} active predictors; {act[c1m[-1]]} active in {c1m[-1]:%Y-%m}; "
      f"{len(c1m)} months; halves split at {half:%Y-%m}.")  # fmt: skip
    w("")
    w(
        "| Combination | Months | SR | Yardstick SR | d | SE (JK / boot) | z (decides) | z alpha | mix gain |"
    )
    w("|---|---:|---:|---:|---:|---|---:|---:|---:|")
    for k, sc in cs.items():
        seb = "-" if math.isnan(sc["se_boot"]) else f"{sc['se_boot']:.3f}"
        w(f"| {k} | {int(sc['n'])} | {sc['sr_r']:.2f} | {sc['sr_t']:.2f} | {sc['d']:+.2f} | {sc['se_jk']:.3f} / {seb} | "
          f"{sc['z']:+.2f} | {sc['za']:+.2f} | {sc['mix_gain']:+.2f} |")  # fmt: skip
    seb6 = "-" if math.isnan(cs_six["se_boot"]) else f"{cs_six['se_boot']:.3f}"
    w(f"| C1-net vs six-asset `tsmom12` | {int(cs_six['n'])} | {cs_six['sr_r']:.2f} | {cs_six['sr_t']:.2f} | "
      f"{cs_six['d']:+.2f} | {cs_six['se_jk']:.3f} / {seb6} | {cs_six['z']:+.2f} | {cs_six['za']:+.2f} | {cs_six['mix_gain']:+.2f} |")  # fmt: skip
    w("")
    for k in ("C1-net", "C2-net"):
        a, b = halves[k]
        w(
            f"- {k} halves: first d {a['d']:+.2f} (z {a['z']:+.2f}), second d {b['d']:+.2f} (z {b['z']:+.2f})."
        )
    w("")
    n_new = len(pr) + 2
    for lab, nn in (
        ("measured rho 0.55 (A.3)", ob.n_eff(BAR_N + n_new, BAR_RHO)),
        ("independent", BAR_N + n_new),
    ):
        w(
            f"- Bar after adding N = {n_new} ({len(pr)} predictors + 2 combinations), {lab}: N {nn:.0f}, z >= {ob.bar_z(nn):.2f}."
        )
    RESULT.write_text("\n".join(L) + "\n")

    print(f"wrote {RESULT.relative_to(REPO)} and {len(lines)} rows")


if __name__ == "__main__":
    main()
