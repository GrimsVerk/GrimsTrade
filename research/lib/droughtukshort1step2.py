# ruff: noqa: E501  (long table rows)
"""drought-uk-short-1 step 2: gate W132, W32's re-test with design B1, exactly as carded.

Card: research/cards/drought-uk-short-1.md (dd1ef194) with amendment A (750c5f6f). Gate id W132,
assigned by the lead before any outcome was read. One run; +1 gate in N once the t is computed.

Order (card and amendment A):
1. The R1 guard of step 1 holds (both step-1 JSONs: every seed >= 0.70, guard >= twice the
   earlier best). Then sha256 of the two files (A (f)); a mismatch aborts, no gate (A (g)).
2. Dose: HadEWP one-month totals, D1 standardised by calendar month over dose months
   1767-01 .. 1961-10 (`longdatashorthold1.rain_month`); position P(t) = D1(t-2)
   (`longdatashorthold1.b_position("B1", ...)`).
3. Outcome: workbook sheet M10 column 10 (spliced consol yield, Goschen-corrected) and sheet M9
   columns 2 (Bank Rate) and 14 (spliced prime paper) only, read by `insure1709.xlsx_sheet` +
   `xtsmomuklong1.sheet_columns`; cash = `xtsmomuklong1.cash_rate`; r_B =
   `xtsmomuklong1.consol_returns`; y_out(t) = r_B(t) / s_B(t-2), s_B = `vol_and_z12`'s s. The
   CSV mirror is not read (`load_all` is not called). 1914-08 .. 1914-12 kept (A (a)); rows
   dropped only where the outcome or the position is missing (A (e)).
4. Kept rows counted first: under 2,300 aborts (A (h)), before any t.
5. t = `powercalib1.dk_bt` on the demeaned y_out and P (M = 1: Newey-West, Bartlett, 12 lags,
   no small-sample factor) (A (d)); predicted b < 0.
6. c = max(z at 0.10 / mechanisms on `main` on the day, 3.311 (step 1's crit_own_max), the
   real-null value): `aqrcentury1.stationary_indices(n, 10_000, 12, 20261215 + k)`, k = 0..9,
   y* = y_out[idx], P fixed, the same dk_bt t, quantile 1 - 0.10 / mechanisms of -t* (A (b)).
7. One of the card's three verdict phrases.

Shown, never deciding: the 3-lag t; outcome months to 1846-06 and after; the whole span
1767-05 .. 2015-06. Only statistics are written (BoE terms: no series, no levels).

    uv run python -I research/lib/p8audit.py research/lib/droughtukshort1step2.py run
        -> research/results/drought-uk-short-1-step2.json and .md (one process)
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
from statistics import NormalDist  # noqa: E402

import droughtuklong1 as dr  # noqa: E402
import longdatashorthold1 as lds  # noqa: E402
import powercalib1 as pc  # noqa: E402

RESULTS = HERE.parents[0] / "results"
OUT_JSON = RESULTS / "drought-uk-short-1-step2.json"
OUT_MD = RESULTS / "drought-uk-short-1-step2.md"
STEP1_JSONS = ("drought-uk-short-1-step1.json", "drought-uk-short-1-step1-probe.json")

GATE = "W132"  # assigned by the lead 2026-12-15, before any outcome read
MECHANISMS = 150  # ledgerconsistency1 on main 2252de69, the day step 2 runs (2026-12-15)
ALPHA = 0.10
HADEWP_REL = dr.FILE_REL
HADEWP_SHA = "b2dbd4449d5907cb9ae376c0e78e879734e3df0e3f0cee41029153763bb2f158"
BOE_REL = "insure-1709-1/boe/millennium.xlsx"
BOE_SHA = "4c23dd392a498691eac92659aec283fb43f28118bd80511dc87fc595974195eb"
M10_SHEET = "M10. Mthly long-term rates"
M9_SHEET = "M9. Mthly short-term rates"
M10_COL = 10  # spliced consol yield, corrected for the 1888 Goschen conversion
M9_BANK, M9_PRIME = 2, 14  # Bank Rate; spliced prime-paper discount rate
LO, HI = dr.LO, dr.HI  # outcome months 1767-05 .. 1961-12
FULL_ROWS = HI - LO + 1  # 2,336
MIN_ROWS = 2_300  # A (h)
LAGS = 12
LAGS_SHOWN = 3  # W32's own lags (shown)
CORN = dr.CORN  # 1846-06
ALL_HI = dr.ALL_HI  # 2015-06 (shown)
CRIT_OWN_CARD = 3.311158786775505  # step 1's crit_own_max (card, amendment A (c))
BOOT_BLOCK = 12
BOOT_CHUNKS = 10
BOOT_PER_CHUNK = 10_000
BOOT_SEED0 = 20261215
MARK = 0.70

PASS = "Kill-only pass (re-test of W32; needs its own replication on untouched data)"
FAIL = "Fail: W32 stays dead"
FAIL_SIGN = "Fail, wrong sign: W32 stays dead"


class Abort(RuntimeError):
    """A stop before the outcome enters a statistic: no gate is booked (A (g))."""


# ------------------------------------------------------------------ pure parts (tested offline)


def z_bar(mechanisms: int = MECHANISMS) -> float:
    return NormalDist().inv_cdf(1 - ALPHA / mechanisms)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def check_hashes(files: Mapping[str, tuple[Path, str]]) -> dict[str, str]:
    """{label: 'ok'} or Abort naming the label (missing file or mismatch)."""
    out = {}
    for lab, (p, want) in files.items():
        if not p.is_file():
            raise Abort(f"missing file: {lab}")
        if sha256(p) != want:
            raise Abort(f"sha256 mismatch: {lab}")
        out[lab] = "ok"
    return out


def guard_holds(step1: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The R1 bar as carded: every seed >= 0.70 in BOTH step-1 runs, and the binding guard (the
    probe run's lowest) >= twice the earlier best; the own crit is step 1's crit_own_max."""
    vs = [o["verdict"] for o in step1]
    every = all(all(x["power"] >= MARK for x in v["per_seed"].values()) for v in vs)
    twice = max(v["twice_best"] for v in vs)
    guard = vs[-1]["guard"]
    crit = max(v["crit_own_max"] for v in vs)
    ok = bool(every and guard >= twice and all(v["go"] for v in vs))
    return {"every_seed_ok": every, "guard_binding": guard, "twice_best": twice,
            "crit_own_max": crit, "ok": ok}  # fmt: skip


def outcome(rB: Mapping[int, float], s: Mapping[int, float]) -> dict[int, float]:
    """y_out(t) = r_B(t) / s_B(t-2), where both exist."""
    return {t: r / s[t - 2] for t, r in rB.items() if (t - 2) in s}


def rows(
    d1: Mapping[int, float], yout: Mapping[int, float], lo: int, hi: int
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(months, P, y) over outcome months lo..hi where both the position and the outcome exist."""
    ms, P, y = [], [], []
    for t in range(lo, hi + 1):
        p = lds.b_position("B1", d1, {}, t)
        v = yout.get(t, float("nan"))
        if np.isfinite(p) and np.isfinite(v):
            ms.append(t)
            P.append(p)
            y.append(v)
    return np.array(ms, dtype=np.int64), np.array(P), np.array(y)


def gate_t(P: np.ndarray, y: np.ndarray, lags: int = LAGS) -> tuple[float, float]:
    """(b, t): powercalib1.dk_bt on the demeaned y and P, one series (M = 1)."""
    z = (P - P.mean())[:, None, None]
    yy = (y - y.mean())[:, None, None]
    b, t = pc.dk_bt(z, yy, lags)
    return float(b[0]), float(t[0])


def boot_t(P: np.ndarray, y: np.ndarray, chunks: int = BOOT_CHUNKS,
           per: int = BOOT_PER_CHUNK, lags: int = LAGS) -> np.ndarray:  # fmt: skip
    """t* of every resample: y* = y[idx] (stationary, circular, mean block 12, seeds
    20261215 + k), P fixed, the same dk_bt t on demeaned inputs."""
    import aqrcentury1 as aq

    n = len(y)
    z = (P - P.mean())[:, None, None]
    out = []
    for k in range(chunks):
        idx = aq.stationary_indices(n, per, BOOT_BLOCK, BOOT_SEED0 + k)
        ys = y[idx].T  # (n, per)
        ys = ys - ys.mean(axis=0, keepdims=True)
        _b, t = pc.dk_bt(z, ys[:, None, :], lags)
        out.append(t)
        del idx, ys
    return np.concatenate(out)


def boot_crit(tstar: np.ndarray, mechanisms: int = MECHANISMS) -> float:
    return float(np.quantile(-tstar, 1 - ALPHA / mechanisms))


def critical(z: float, own: float, boot: float) -> dict[str, Any]:
    terms = {"z": z, "own": own, "boot": boot}
    c = max(terms.values())
    return {"c": c, "binding": max(terms, key=lambda k: terms[k]), **terms}


def verdict(t: float, c: float) -> str:
    if t <= -c:
        return PASS
    if t < 0:
        return FAIL
    return FAIL_SIGN


def lost_months(ms: np.ndarray, lo: int = LO, hi: int = HI) -> list[str]:
    have = set(int(m) for m in ms)
    return [dr.ym_str(m) for m in range(lo, hi + 1) if m not in have]


# ------------------------------------------------------------------ the run (needs the cache)


def _load_step1() -> list[dict[str, Any]]:
    return [json.loads((RESULTS / f).read_text()) for f in STEP1_JSONS]


def run() -> dict[str, Any]:  # pragma: no cover - needs the cache; the one gate run
    import aqrcentury1  # noqa: F401  (boot_t's helper, imported before any statistic)
    from insure1709 import xlsx_sheet
    from xtsmomuklong1 import cash_rate, consol_returns, sheet_columns, vol_and_z12

    from grimstrade.cache import cache_root

    o: dict[str, Any] = {"gate": GATE, "mechanisms": MECHANISMS, "z": z_bar(), "status": "abort"}
    g = guard_holds(_load_step1())
    o["guard"] = g
    if not g["ok"] or abs(g["crit_own_max"] - CRIT_OWN_CARD) > 1e-12:
        o["abort"] = "step-1 guard or own critical value differs from the card"
        return o
    root = cache_root()
    try:
        o["hashes"] = check_hashes({"HadEWP": (root / HADEWP_REL, HADEWP_SHA),
                                    "BoE workbook": (root / BOE_REL, BOE_SHA)})  # fmt: skip
        rain = dr.parse_hadewp((root / HADEWP_REL).read_text())
        d1 = lds.rain_month(rain)
        wb = root / BOE_REL
        m10 = sheet_columns(xlsx_sheet(wb, M10_SHEET), [M10_COL])
        m9 = sheet_columns(xlsx_sheet(wb, M9_SHEET), [M9_BANK, M9_PRIME])
        c = cash_rate(m9[M9_PRIME], m9[M9_BANK])
        rB = consol_returns(m10[M10_COL], c)
        s, _z12, _z1 = vol_and_z12(rB)
        yout = outcome(rB, s)
    except Abort as e:
        o["abort"] = str(e)
        return o
    except Exception as e:  # a loader error before any statistic: abort (A (g))
        o["abort"] = f"loader error: {type(e).__name__}"
        return o
    ms, P, y = rows(d1, yout, LO, HI)
    o["rows"] = {"kept": int(len(ms)), "full": FULL_ROWS, "lost": lost_months(ms),
                 "first": dr.ym_str(int(ms[0])) if len(ms) else None,
                 "last": dr.ym_str(int(ms[-1])) if len(ms) else None}  # fmt: skip
    if len(ms) < MIN_ROWS:
        o["abort"] = f"kept rows {len(ms)} < {MIN_ROWS} (A (h))"
        return o
    # --- the gate: from here the gate counts +1 whatever it finds
    b, t = gate_t(P, y, LAGS)
    o["status"] = "gate"
    o["b"], o["t"] = b, t
    tstar = boot_t(P, y)
    bc = boot_crit(tstar)
    o["boot"] = {"draws": int(len(tstar)), "finite": int(np.isfinite(tstar).sum()), "crit": bc,
                 "t_star_median": float(np.median(tstar)), "t_star_sd": float(np.std(tstar)),
                 "t_star_q05": float(np.quantile(tstar, 0.05)), "t_star_q95": float(np.quantile(tstar, 0.95))}  # fmt: skip
    o["crit"] = critical(o["z"], g["crit_own_max"], bc)
    o["verdict"] = verdict(t, o["crit"]["c"])
    # --- shown, never deciding
    sh: dict[str, Any] = {"t_lag3": gate_t(P, y, LAGS_SHOWN)[1]}
    for lab, lo, hi in (("to 1846-06", LO, CORN), ("1846-07 on", CORN + 1, HI),
                        ("whole span 1767-05 .. 2015-06", LO, ALL_HI)):  # fmt: skip
        m2, P2, y2 = rows(d1, yout, lo, hi)
        b2, t2 = gate_t(P2, y2, LAGS)
        sh[lab] = {"rows": int(len(m2)), "b": b2, "t": t2}
    o["shown"] = sh
    return o


def report_md(o: Mapping[str, Any]) -> str:
    L = [f"# drought-uk-short-1 step 2: gate {GATE} (W32 re-test, design B1)", "",
         "Card `research/cards/drought-uk-short-1.md` (dd1ef194) with amendment A (750c5f6f). Code "
         "`research/lib/droughtukshort1step2.py`, run once under `p8audit.py`. Statistics only (no series "
         "or levels of the Bank of England workbook are published).", ""]  # fmt: skip
    g = o["guard"]
    L += [f"- R1 guard from step 1: binding {100 * g['guard_binding']:.1f}%, every seed >= 70% in both runs: "
          f"{'yes' if g['every_seed_ok'] else 'no'}; twice the earlier best {100 * g['twice_best']:.1f}%: "
          f"{'held' if g['guard_binding'] >= g['twice_best'] else 'NOT held'}."]  # fmt: skip
    if "hashes" in o:
        L.append("- sha256: " + ", ".join(f"{k} {v}" for k, v in o["hashes"].items()) + ".")
    if "rows" in o:
        r = o["rows"]
        L.append(f"- Kept rows: **{r['kept']}** of {r['full']} (outcome months {r['first']} .. {r['last']}); "
                 f"lost: {', '.join(r['lost']) if r['lost'] else 'none'}.")  # fmt: skip
    if o["status"] != "gate":
        L += ["", f"**ABORT** ({o.get('abort')}): no gate booked."]
        return "\n".join(L) + "\n"
    c, bt = o["crit"], o["boot"]
    L += ["", "## The gate", "",
          f"- OLS y_out(t) = a + b P(t): b {o['b']:+.4f} (y_out units per SD of one month's rain), "
          f"**t {o['t']:+.3f}** (dk_bt, Newey-West Bartlett 12 lags, no small-sample factor); predicted b < 0.",
          f"- Critical value c = max(z {c['z']:.3f} at 0.10 / {o['mechanisms']}, own simulated {c['own']:.3f}, "
          f"real-null bootstrap {c['boot']:.3f}) = **{c['c']:.3f}** (binding: {c['binding']}).",
          f"- Real-null bootstrap: {bt['draws']:,} resamples ({bt['finite']:,} finite t), t* median {bt['t_star_median']:+.3f}, "
          f"SD {bt['t_star_sd']:.3f}, 5% / 95% {bt['t_star_q05']:+.3f} / {bt['t_star_q95']:+.3f}.",
          "", f"**Verdict: {o['verdict']}.** Gate {GATE} counts +1 in N.", "",
          "## Shown, never deciding", "",
          f"- t with Newey-West 3 lags (W32's lags): {o['shown']['t_lag3']:+.3f}.",
          "", "| Span | Rows | b | t (12 lags) |", "|---|---:|---:|---:|"]  # fmt: skip
    for k, v in o["shown"].items():
        if isinstance(v, dict):
            L.append(f"| {k} | {v['rows']} | {v['b']:+.4f} | {v['t']:+.3f} |")
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    if argv[:1] != ["run"]:
        raise SystemExit("usage: droughtukshort1step2.py run")
    if OUT_JSON.exists():
        raise SystemExit("step 2 already ran (results JSON exists): one run only")
    o = run()
    OUT_JSON.write_text(json.dumps(o, indent=1) + "\n")
    OUT_MD.write_text(report_md(o))
    print(o["status"], o.get("abort", o.get("verdict")))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
