# ruff: noqa: E501  (long table rows)
"""cabinet-uk-short-1 step 2: gate W133, W41's re-test with design A1, exactly as carded.

Card: research/cards/cabinet-uk-short-1.md (4c0d0579) with amendment A (008c848a; the placebo
rank DECIDES). Gate id W133, assigned by the lead (2026-12-15 about 22:18 UTC) before any outcome
was read. One run; +1 gate in N once the gate's t is computed.

Order (card and amendment A):
1. The R1 guard of step 1 holds (step-1 JSON, both probes, and the rank run: every seed >= 0.70,
   guard >= twice the earlier best, crit_own_max 3.607974...). Else abort, no gate.
2. Files (rule (f)): the dose cache's MANIFEST.sha256 (pinned hash), every manifest entry
   (`sha256sum -c` equivalent), `cabinetuklong1.check_sources()`, and the workbook's pinned
   hash, all before any parse of the workbook. Any failure aborts, no gate (rule (g)).
3. Dose: `cabinetuklong1.event_months()`; P(t) = D(t-2) via
   `longdatashorthold1.cabinet_grid(dm, cabinetuklong1.LEG, 1)`.
4. Outcome: S = sheet M13 column 23 (`insure1709.m13_columns(rows, last=1975-12)['spliced']`);
   R = sheet M9 spliced column 14 with sources 4-13, `shortrateuklong1.source_of` +
   `as_known` (no usury drop). y(t) = 100 (S(t)/S(t-1) - 1) - R(t-1)/12; c1(t) = 100 ln(S(t-1)/
   S(t-2)); c12(t) = 100 ln(S(t-1)/S(t-13)). The CSV mirror is not read.
5. Kept rows (y, c1, c12, P all present) counted first: under 2,556 aborts (rule (h)), before any t.
6. t: Frisch-Waugh residuals of y and P on [1, c1, c12] (numpy lstsq), `powercalib1.dk_bt(z = P
   residual, y = outcome residual, 12)`, M = 1, no small-sample factor (rule (d), A (5)).
7. Rank (A (2), (3)): 40 earlier-dose calendars P_k(t) = D(t-2-k), k = 25, 27, ..., 103, each on
   the gate's kept rows where `dose_defined(t-2-k)`, the same t; rank = 1 + #calendars strictly
   above the true t (NaN not above).
8. c = max(z at 0.10 / mechanisms on `main` on the day, 3.607974 (step 1's crit_own_max), the
   real-null value): `aqrcentury1.stationary_indices(n, 10_000, 12, 20261215 + k)`, k = 0..9,
   (y, c1, c12) resampled jointly, P fixed, P's residual re-formed on the resampled controls, the
   same t; numpy linear quantile 1 - 0.10 / mechanisms of t* (rule (b)).
9. One of the three verdict phrases (A (1)): pass needs t >= c AND rank <= 2 of 41.

Shown, never deciding: 40 random-month surrogates (seed 2721) and their rank; t without
controls; t with 3 lags; outcome months from 1825-04; #607's strict leg; Neal's years alone (to
1811-02); no skip (P(t) = D(t-1)). Only statistics are written (no series, no levels).

    uv run python -I research/lib/p8audit.py research/lib/cabinetukshort1step2.py run
        -> research/results/cabinet-uk-short-1-step2.json and .md (one process)
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import cabinetuklong1 as cab  # noqa: E402
import longdatashorthold1 as lds  # noqa: E402
import powercalib1 as pc  # noqa: E402

RESULTS = HERE.parents[0] / "results"
OUT_JSON = RESULTS / "cabinet-uk-short-1-step2.json"
OUT_MD = RESULTS / "cabinet-uk-short-1-step2.md"
STEP1_JSON = "cabinet-uk-short-1-step1.json"
RANK_JSON = "cabinet-uk-short-1-step1-rank.json"

GATE = "W133"  # assigned by the lead 2026-12-15 about 22:18 UTC, before any outcome read
MECHANISMS = 150  # ledgerconsistency1 on main 3f91d262, the day step 2 runs (2026-12-15)
ALPHA = 0.10
MANIFEST_REL = cab.CACHE_REL + "/MANIFEST.sha256"
MANIFEST_SHA = "73106c263afd2ae6fdad94a11e0efc43c1bd17f99bef9603841d4c925d9f6119"
BOE_REL = "insure-1709-1/boe/millennium.xlsx"
BOE_SHA = "4c23dd392a498691eac92659aec283fb43f28118bd80511dc87fc595974195eb"
M13_COL = 23  # spliced monthly share price index (insure1709.M13_COLS["spliced"])
M9_SPLICED = 14
M9_SOURCES = tuple(range(4, 14))  # source columns 4-13 (shortrateuklong1.SOURCES)
LAST = cab.ym(1975, 12)
LEG = cab.LEG  # outcome months 1721-01 .. 1920-12 and 1960-01 .. 1975-12
FULL_ROWS = sum(b - a + 1 for a, b in LEG)  # 2,592
MIN_ROWS = 2_556  # rule (h)
LAGS = 12
LAGS_SHOWN = 3
CRIT_OWN_CARD = 3.607974004780206  # step 1's crit_own_max (card; amendment A (4))
SHIFTS = tuple(range(25, 104, 2))  # A (2): 40 calendars, W41's set
RANK_NEED = 2  # of 41
BOOT_BLOCK = 12
BOOT_CHUNKS = 10
BOOT_PER_CHUNK = 10_000
BOOT_SEED0 = 20261215
BOOT_SUB = 1_000  # resamples per dk_bt call inside a chunk (memory only; same t)
SURR_SEED = 2721
SURR_N = 40
MARK = 0.70
NEAL_END = cab.ym(1811, 2)

PASS = "Kill-only pass (re-test of W41; needs its own replication on untouched data)"
FAIL = "Fail: W41 stays dead"
FAIL_SIGN = "Fail, wrong sign: W41 stays dead"

Series = Mapping[int, float]
Pos = Callable[[int], float]


class Abort(RuntimeError):
    """A stop before the outcome enters a statistic: no gate is booked (rule (g))."""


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


def check_manifest(manifest: Path) -> int:
    """`sha256sum -c` on the manifest's entries (files beside it); the number checked."""
    n = 0
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        want, name = line.split(maxsplit=1)
        name = name.lstrip("*")
        check_hashes({f"manifest entry {n + 1}": (manifest.parent / name, want)})
        n += 1
    if n == 0:
        raise Abort("empty manifest")
    return n


def guard_holds(step1: Mapping[str, Any], rank: Mapping[str, Any]) -> dict[str, Any]:
    """The R1 bar as carded, re-read: every seed's lower reading >= 0.70 in run (A), run (B) and
    the rank run (both probes), every run GO, and the guard >= twice the earlier best."""
    vs = [step1["run_500"]["verdict"], step1["run_probe"]["verdict"]]
    rv = rank["verdict"]
    figs = [x["power"] for v in vs for x in v["per_seed"].values()]
    figs += [x["power"] for x in rv["per_seed_run"].values()]
    every = all(f >= MARK for f in figs)
    guard = min(figs)
    twice = max(rv["twice_best"], *(v["twice_best"] for v in vs))
    crits = {v["crit_own_max"] for v in vs} | {rv["crit_own_max"]}
    ok = bool(every and guard >= twice and all(v["go"] for v in vs) and rv["go"]
              and step1["binding"]["go"] and len(crits) == 1)  # fmt: skip
    return {"every_seed_ok": every, "figures": len(figs), "lowest": guard, "twice_best": twice,
            "crit_own_max": max(crits), "ok": ok}  # fmt: skip


def outcome_and_controls(
    S: Series, R: Series
) -> tuple[dict[int, float], dict[int, float], dict[int, float]]:
    """y(t) = 100 (S(t)/S(t-1) - 1) - R(t-1)/12; c1(t) = 100 ln(S(t-1)/S(t-2));
    c12(t) = 100 ln(S(t-1)/S(t-13)); each only where its inputs are present (no fill)."""
    y, c1, c12 = {}, {}, {}
    for t in S:
        if (t - 1) in S and (t - 1) in R:
            y[t] = 100.0 * (S[t] / S[t - 1] - 1.0) - R[t - 1] / 12.0
    for t in {m + 1 for m in S}:
        if (t - 1) in S and (t - 2) in S:
            c1[t] = 100.0 * float(np.log(S[t - 1] / S[t - 2]))
        if (t - 1) in S and (t - 13) in S:
            c12[t] = 100.0 * float(np.log(S[t - 1] / S[t - 13]))
    return y, c1, c12


def rows(
    pos: Pos, y: Series, c1: Series, c12: Series, spans: Sequence[tuple[int, int]]
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(months, P, y, C) over the spans' outcome months where P, y, c1 and c12 are all present
    and finite (rules (a), (e))."""
    ms, P, Y, C = [], [], [], []
    for a, b in spans:
        for t in range(a, b + 1):
            v = (pos(t), y.get(t, np.nan), c1.get(t, np.nan), c12.get(t, np.nan))
            if all(np.isfinite(v)):
                ms.append(t)
                P.append(v[0])
                Y.append(v[1])
                C.append(v[2:])
    return (np.array(ms, dtype=np.int64), np.array(P, dtype=float), np.array(Y, dtype=float),
            np.array(C, dtype=float).reshape(len(ms), 2))  # fmt: skip


def fw_resid(X: np.ndarray, *cols: np.ndarray) -> list[np.ndarray]:
    """Each column minus its least-squares fit on X (numpy lstsq)."""
    Y = np.column_stack(cols)
    coef = np.linalg.lstsq(X, Y, rcond=None)[0]
    R = Y - X @ coef
    return [R[:, j] for j in range(R.shape[1])]


def design(C: np.ndarray) -> np.ndarray:
    return np.column_stack([np.ones(len(C)), C])


def gate_t(P: np.ndarray, y: np.ndarray, C: np.ndarray, lags: int = LAGS) -> tuple[float, float]:
    """(b, t): Frisch-Waugh on [1, C], then powercalib1.dk_bt(z = P residual, y = outcome
    residual, lags), M = 1. t is NaN when P's residual is zero (no event on the rows)."""
    yr, zr = fw_resid(design(C), y, P)
    if float(zr @ zr) <= 1e-12 * max(1.0, float(P @ P)):
        return float("nan"), float("nan")
    with np.errstate(invalid="ignore", divide="ignore"):
        b, t = pc.dk_bt(zr[:, None, None], yr[:, None, None], lags)
    return float(b[0]), float(t[0])


def cal_pos(dm: Mapping[int, int], k: int, skip: int = 2) -> Pos:
    """Calendar k: P_k(t) = D(t - skip - k), binary; NaN where that dose month is undefined."""

    def f(t: int) -> float:
        m = t - skip - k
        if not cab.dose_defined(m):
            return float("nan")
        return 1.0 if dm.get(m, 0) > 0 else 0.0

    return f


def calendars_t(
    dm: Mapping[int, int],
    ms: np.ndarray,
    y: np.ndarray,
    C: np.ndarray,
    shifts: Sequence[int] = SHIFTS,
) -> list[dict[str, Any]]:
    """Each calendar's t on the gate's kept rows where its shifted dose is defined (A (2))."""
    out = []
    for k in shifts:
        f = cal_pos(dm, k)
        Pk = np.array([f(int(t)) for t in ms])
        keep = np.isfinite(Pk)
        b, t = gate_t(Pk[keep], y[keep], C[keep])
        out.append({"k": k, "rows": int(keep.sum()), "events": int(Pk[keep].sum()), "b": b, "t": t})
    return out


def rank_of(t: float, others: Sequence[float]) -> int:
    """1 + the number of others strictly above t; NaN others are not above (A (3))."""
    o = np.asarray(others, dtype=float)
    return int(pc.rank_pred(np.asarray(t, dtype=float), o))


def boot_t(P: np.ndarray, y: np.ndarray, C: np.ndarray, chunks: int = BOOT_CHUNKS,
           per: int = BOOT_PER_CHUNK, lags: int = LAGS, sub: int = BOOT_SUB) -> np.ndarray:  # fmt: skip
    """t* of every resample (rule (b), A (5)): (y, c1, c12) resampled jointly by
    `stationary_indices(n, per, 12, 20261215 + k)`, P fixed; y* and P re-residualised on
    [1, c1*, c12*] (lstsq), the same dk_bt t."""
    import aqrcentury1 as aq

    n = len(y)
    out = []
    for k in range(chunks):
        idx = aq.stationary_indices(n, per, BOOT_BLOCK, BOOT_SEED0 + k)
        for s0 in range(0, per, sub):
            blk = idx[s0 : s0 + sub]
            zs = np.empty((n, len(blk)))
            ys = np.empty((n, len(blk)))
            for j, ix in enumerate(blk):
                ys[:, j], zs[:, j] = fw_resid(design(C[ix]), y[ix], P)
            _b, t = pc.dk_bt(zs[:, None, :], ys[:, None, :], lags)
            out.append(t)
        del idx
    return np.concatenate(out)


def boot_crit(tstar: np.ndarray, mechanisms: int = MECHANISMS) -> float:
    return float(np.quantile(tstar, 1 - ALPHA / mechanisms))


def critical(z: float, own: float, boot: float) -> dict[str, Any]:
    terms = {"z": z, "own": own, "boot": boot}
    c = max(terms.values())
    return {"c": c, "binding": max(terms, key=lambda k: terms[k]), **terms}


def verdict(t: float, c: float, rank: int) -> str:
    if t <= 0:
        return FAIL_SIGN
    if t >= c and rank <= RANK_NEED:
        return PASS
    return FAIL


def surrogate_sets(dm: Mapping[int, int], n: int = SURR_N, seed: int = SURR_SEED) -> list[set[int]]:
    """Shown only (#607): the event months moved to dose months drawn uniformly without
    replacement from the defined dose months, one draw per surrogate from one generator."""
    pool = np.array(
        [m for m in range(cab.DOSE_EARLY[0], cab.DOSE_LATE[1] + 1) if cab.dose_defined(m)]
    )
    k = sum(1 for m, v in dm.items() if v > 0 and cab.dose_defined(m))
    rng = np.random.default_rng(seed)
    return [set(int(x) for x in rng.choice(pool, size=k, replace=False)) for _ in range(n)]


def set_pos(ev: set[int], skip: int = 2) -> Pos:
    def f(t: int) -> float:
        m = t - skip
        if not cab.dose_defined(m):
            return float("nan")
        return 1.0 if m in ev else 0.0

    return f


def lost_months(ms: np.ndarray, spans: Sequence[tuple[int, int]] = LEG) -> list[str]:
    have = set(int(m) for m in ms)
    return [cab.ym_str(m) for a, b in spans for m in range(a, b + 1) if m not in have]


# ------------------------------------------------------------------ the run (needs the cache)


def _load_step1() -> tuple[dict[str, Any], dict[str, Any]]:
    return (
        json.loads((RESULTS / STEP1_JSON).read_text()),
        json.loads((RESULTS / RANK_JSON).read_text()),
    )


def run() -> dict[str, Any]:  # pragma: no cover - needs the cache; the one gate run
    import aqrcentury1  # noqa: F401  (boot_t's helper, imported before any statistic)
    import insure1709 as i17
    import shortrateuklong1 as sr

    from grimstrade.cache import cache_root

    o: dict[str, Any] = {"gate": GATE, "mechanisms": MECHANISMS, "z": z_bar(), "status": "abort"}
    g = guard_holds(*_load_step1())
    o["guard"] = g
    if not g["ok"] or abs(g["crit_own_max"] - CRIT_OWN_CARD) > 1e-12:
        o["abort"] = "step-1 guard or own critical value differs from the card"
        return o
    root = cache_root()
    try:
        if (
            i17.M13_COLS["spliced"] != M13_COL
            or sr.SPLICED != M9_SPLICED
            or tuple(sorted(sr.SOURCES)) != M9_SOURCES
        ):
            raise Abort("pinned column constants differ from the card")
        man = root / MANIFEST_REL
        o["hashes"] = check_hashes({"dose manifest": (man, MANIFEST_SHA)})
        o["hashes"]["manifest entries"] = f"{check_manifest(man)} ok"
        o["sources"] = cab.check_sources()
        o["hashes"].update(check_hashes({"BoE workbook": (root / BOE_REL, BOE_SHA)}))
        wb = root / BOE_REL
        S = i17.m13_columns(i17.xlsx_sheet(wb, i17.M13), last=LAST)["spliced"]
        m9 = sr.m9_columns(i17.xlsx_sheet(wb, sr.M9), [M9_SPLICED, *M9_SOURCES])
        src = sr.source_of(m9[M9_SPLICED], {c: m9[c] for c in M9_SOURCES})
        R, _seg = sr.as_known(m9[M9_SPLICED], src)
        y_d, c1_d, c12_d = outcome_and_controls(S, R)
        dm, _ = cab.event_months()
        grid = lds.cabinet_grid(dm, LEG, 1)
        lo = cab.GRID[0]

        def pos(t: int) -> float:
            return float(grid[t - lo, 0]) if 0 <= t - lo < len(grid) else float("nan")

    except Abort as e:
        o["abort"] = str(e)
        return o
    except Exception as e:  # a loader error before any statistic: abort (rule (g))
        o["abort"] = f"loader error: {type(e).__name__}"
        return o
    ms, P, y, C = rows(pos, y_d, c1_d, c12_d, LEG)
    o["rows"] = {"kept": int(len(ms)), "full": FULL_ROWS, "lost": lost_months(ms),
                 "held_rows": int((P > 0).sum()) if len(P) else 0}  # fmt: skip
    if len(ms) < MIN_ROWS:
        o["abort"] = f"kept rows {len(ms)} < {MIN_ROWS} (rule (h))"
        return o
    # --- the gate: from here the gate counts +1 whatever it finds
    b, t = gate_t(P, y, C, LAGS)
    o["status"] = "gate"
    o["b"], o["t"] = b, t
    cals = calendars_t(dm, ms, y, C)
    ct = [c["t"] for c in cals]
    o["calendars"] = {"rank": rank_of(t, ct), "of": 1 + len(cals), "above": int(sum(1 for x in ct if np.isfinite(x) and x > t)),
                      "finite": int(np.isfinite(ct).sum()), "median": float(np.nanmedian(ct)),
                      "min": float(np.nanmin(ct)), "max": float(np.nanmax(ct)),
                      "rows_min": min(c["rows"] for c in cals), "rows_max": max(c["rows"] for c in cals),
                      "per_k": cals}  # fmt: skip
    tstar = boot_t(P, y, C)
    bc = boot_crit(tstar)
    o["boot"] = {"draws": int(len(tstar)), "finite": int(np.isfinite(tstar).sum()), "crit": bc,
                 "t_star_median": float(np.median(tstar)), "t_star_sd": float(np.std(tstar)),
                 "t_star_q05": float(np.quantile(tstar, 0.05)), "t_star_q95": float(np.quantile(tstar, 0.95))}  # fmt: skip
    o["crit"] = critical(o["z"], g["crit_own_max"], bc)
    o["verdict"] = verdict(t, o["crit"]["c"], o["calendars"]["rank"])
    o["conditions"] = {
        "t_ge_c": bool(t >= o["crit"]["c"]),
        "rank_le_2": bool(o["calendars"]["rank"] <= RANK_NEED),
    }
    # --- shown, never deciding
    sh: dict[str, Any] = {}
    st = []
    for ev in surrogate_sets(dm):
        f = set_pos(ev)
        Ps = np.array([f(int(m)) for m in ms])
        keep = np.isfinite(Ps)
        st.append(gate_t(Ps[keep], y[keep], C[keep])[1])
    sh["surrogates"] = {"rank": rank_of(t, st), "of": 1 + len(st), "median": float(np.nanmedian(st)),
                        "min": float(np.nanmin(st)), "max": float(np.nanmax(st))}  # fmt: skip
    sh["no controls"] = dict(zip(("b", "t"), gate_t(P, y, C[:, :0], LAGS), strict=True))
    sh["3 lags"] = dict(zip(("b", "t"), gate_t(P, y, C, LAGS_SHOWN), strict=True))
    for lab, spans, pf in (("from 1825-04 (stale years out)", cab.FROM_1825, pos),
                           ("strict leg (to 1917-12; 1960-01 .. 1975-01)", cab.STRICT, pos),
                           ("Neal's years alone (to 1811-02)", ((LEG[0][0], NEAL_END),), pos),
                           ("no skip (P(t) = D(t-1))", LEG, cal_pos(dm, 0, skip=1))):  # fmt: skip
        m2, P2, y2, C2 = rows(pf, y_d, c1_d, c12_d, spans)
        b2, t2 = gate_t(P2, y2, C2, LAGS)
        sh[lab] = {"rows": int(len(m2)), "held_rows": int((P2 > 0).sum()), "b": b2, "t": t2}
    o["shown"] = sh
    return o


def report_md(o: Mapping[str, Any]) -> str:
    L = [f"# cabinet-uk-short-1 step 2: gate {GATE} (W41 re-test, design A1)", "",
         "Card `research/cards/cabinet-uk-short-1.md` (4c0d0579) with amendment A (008c848a; the placebo rank decides). "
         "Code `research/lib/cabinetukshort1step2.py`, run once under `p8audit.py`. Statistics only (no series or levels "
         "of the Bank of England workbook are published).", ""]  # fmt: skip
    g = o["guard"]
    L += [f"- R1 guard from step 1 (both probes and the rank run, {g['figures']} figures): lowest {100 * g['lowest']:.1f}%, "
          f"every seed >= 70%: {'yes' if g['every_seed_ok'] else 'no'}; twice the earlier best {100 * g['twice_best']:.1f}%: "
          f"{'held' if g['lowest'] >= g['twice_best'] else 'NOT held'}; own critical value {g['crit_own_max']:.3f}."]  # fmt: skip
    if "hashes" in o:
        L.append("- sha256: " + ", ".join(f"{k} {v}" for k, v in o["hashes"].items()) + ".")
    if "sources" in o:
        s = o["sources"]
        L.append(
            f"- check_sources(): {s['pages']} pages, {s['appointments']} appointments, {s['elections']} elections: ok."
        )
    if "rows" in o:
        r = o["rows"]
        L.append(f"- Kept rows: **{r['kept']}** of {r['full']}; held (P = 1) rows {r['held_rows']}; "
                 f"lost: {', '.join(r['lost']) if r['lost'] else 'none'}.")  # fmt: skip
    if o["status"] != "gate":
        L += ["", f"**ABORT** ({o.get('abort')}): no gate booked."]
        return "\n".join(L) + "\n"
    c, bt, ca = o["crit"], o["boot"], o["calendars"]
    L += ["", "## The gate", "",
          f"- OLS y(t) = a + b P(t) + g1 c1(t) + g12 c12(t): b {o['b']:+.3f} (% a month in a held month), "
          f"**t {o['t']:+.3f}** (Frisch-Waugh, dk_bt, Newey-West Bartlett 12 lags, no small-sample factor); predicted b > 0.",
          f"- Critical value c = max(z {c['z']:.3f} at 0.10 / {o['mechanisms']}, own simulated {c['own']:.3f}, "
          f"real-null bootstrap {c['boot']:.3f}) = **{c['c']:.3f}** (binding: {c['binding']}).",
          f"- Placebo rank (deciding): **{ca['rank']} of {ca['of']}** among the 40 earlier-dose calendars D(t-2-k), "
          f"k = 25, 27, ..., 103 ({ca['above']} above the true t; calendar t median {ca['median']:+.3f}, min {ca['min']:+.3f}, "
          f"max {ca['max']:+.3f}; {ca['finite']} finite; rows {ca['rows_min']} .. {ca['rows_max']}).",
          f"- Real-null bootstrap: {bt['draws']:,} resamples ({bt['finite']:,} finite t), t* median {bt['t_star_median']:+.3f}, "
          f"SD {bt['t_star_sd']:.3f}, 5% / 95% {bt['t_star_q05']:+.3f} / {bt['t_star_q95']:+.3f}.",
          f"- Conditions: t >= c {'yes' if o['conditions']['t_ge_c'] else 'no'}; rank <= 2 of 41 {'yes' if o['conditions']['rank_le_2'] else 'no'}.",
          "", f"**Verdict: {o['verdict']}.** Gate {GATE} counts +1 in N.", "",
          "## Shown, never deciding", "",
          f"- 40 random-month surrogates (seed 2721): rank {o['shown']['surrogates']['rank']} of {o['shown']['surrogates']['of']} "
          f"(surrogate t median {o['shown']['surrogates']['median']:+.3f}, min {o['shown']['surrogates']['min']:+.3f}, max {o['shown']['surrogates']['max']:+.3f}).",
          f"- t without controls: {o['shown']['no controls']['t']:+.3f}; t with Newey-West 3 lags: {o['shown']['3 lags']['t']:+.3f}.",
          "", "| Rows shown | Rows | Held rows | b | t (12 lags) |", "|---|---:|---:|---:|---:|"]  # fmt: skip
    for k, v in o["shown"].items():
        if isinstance(v, dict) and "rows" in v:
            L.append(f"| {k} | {v['rows']} | {v['held_rows']} | {v['b']:+.3f} | {v['t']:+.3f} |")
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    if argv[:1] != ["run"]:
        raise SystemExit("usage: cabinetukshort1step2.py run")
    if OUT_JSON.exists():
        raise SystemExit("step 2 already ran (results JSON exists): one run only")
    o = run()
    OUT_JSON.write_text(json.dumps(o, indent=1) + "\n")
    OUT_MD.write_text(report_md(o))
    print(o["status"], o.get("abort", o.get("verdict")))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
