"""Lane shift-wave-2: shift-wave-1's paired study (own-norm step against level) on the panel DK
designs of W39, W55 and W56 (research/cards/shift-wave-2.md; card pushed before this script's
first run).

Each gate's real rows, outcome, controls, DK lags and shifts; only the dose is replaced:

- N / L arms from the same raw draw (independent across markets): the gate's own step (W39
  minus the trailing 10-year mean, W55 the 12-quarter difference, W56 minus the mean of the last
  40 quarters) or the raw level, then the gate's after-step (W39 z per country, W55 / W56
  demeaned across markets by quarter), read on the real dose mask;
- S arm: #284's shared-phase surrogates of the real dose on the earlier lanes' seed streams.

Per draw: b and DK t, the 40 shifted t, wave statistics, the nested per-market IAAFT rank (for
abs t >= 2) and the nested S-null 95% abs t (400 draws, for draws passing t and both ranks on
either side). Methods study only: no strategy, no gate. Cached files are untrusted: run with
`python -I`.

    uv run python -I research/lib/shiftwave2.py check          # code check -> results file
    uv run python -I research/lib/shiftwave2.py run W56        # all cell-arms of one gate
    uv run python -I research/lib/shiftwave2.py report         # -> results/shift-wave-2.md

Pure functions are tested offline in tests/test_shiftwave2.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import paneldksize1 as pdk  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 8102
GATES = ("W39", "W55", "W56")
GENS = ("WN", "A96", "A99", "RW")
ARMS = ("N", "L")
N_DRAWS = 2000
BATCH = 25
N_SURR = 40
IAAFT_ROUNDS = 30
N_NEST_S = 400
WINDOW = {"W39": 10, "W55": 12, "W56": 40}  # extension of the raw grid (periods)
PER_YEAR = {"W39": 1, "W55": 4, "W56": 4}
RANK_NEED = 2
NOMINAL = 100 * 2 / 41
R_LINE = 7.3
RULE_LINE = 5.9
TOL = 1e-6


def phi(gen: str, per_year: int) -> float:
    """Per-period AR coefficient matching shift-wave-1's monthly memory in calendar time (RW 1,
    WN 0)."""
    monthly = {"WN": 0.0, "A96": 0.96, "A99": 0.99, "RW": 1.0}[gen]
    if monthly in (0.0, 1.0):
        return monthly
    return float(monthly ** (12 // per_year))


def raw_paths(rng: np.random.Generator, n: int, m: int, s: int, ph: float) -> np.ndarray:
    """(n, m, s) Gaussian raw series: white noise (ph 0), AR(1) with a stationary start
    (0 < ph < 1, unit innovations) or a random walk started at 0 (ph 1)."""
    e = rng.standard_normal((n, m, s))
    if ph == 0.0:
        return e
    x = np.empty_like(e)
    x[0] = 0.0 if ph == 1.0 else e[0] / math.sqrt(1 - ph * ph)
    for i in range(1, n):
        x[i] = ph * x[i - 1] + e[i]
    return x


def own_step(name: str, r: np.ndarray) -> np.ndarray:
    """The gate's own step on raw r (W + G, M, s) -> (G, M, s) aligned with the dose grid."""
    w = WINDOW[name]
    g = r.shape[0] - w
    cur = r[w:]
    if name == "W39":  # minus the mean of t-10 .. t-1
        cs = np.cumsum(np.concatenate([np.zeros_like(r[:1]), r]), axis=0)
        past = (cs[w : w + g] - cs[0:g]) / w
        return cur - past
    if name == "W55":  # 12-quarter log change
        diff: np.ndarray = cur - r[w - 12 : w - 12 + g]
        return diff
    if name == "W56":  # minus the mean of q-39 .. q (40 values, current included)
        cs = np.cumsum(np.concatenate([np.zeros_like(r[:1]), r]), axis=0)
        mean40 = (cs[w + 1 : w + 1 + g] - cs[w + 1 - 40 : w + 1 - 40 + g]) / 40
        return cur - mean40
    raise KeyError(name)


def zscore_masked(x: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Per market and draw: (x - mean) / SD (ddof 0) over the defined periods; NaN elsewhere
    (jstgates1.zscore)."""
    out = np.full(x.shape, np.nan)
    for m in range(mask.shape[1]):
        mk = mask[:, m]
        if not mk.any():
            continue
        v = x[mk, m, :]
        out[mk, m, :] = (v - v.mean(axis=0)) / v.std(axis=0)
    return out


def after_step(name: str, x: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """The gate's after-step on the real mask: W39 z per country, W55 / W56 demeaned by period."""
    if name == "W39":
        return zscore_masked(x, mask)
    return pdk.demean(np.where(mask[:, :, None], x, np.nan), mask)


def arms(name: str, raw: np.ndarray, mask: np.ndarray) -> dict[str, np.ndarray]:
    """N and L null doses (G, M, s) from the same raw draw (W + G, M, s)."""
    w = WINDOW[name]
    return {
        "N": after_step(name, own_step(name, raw), mask),
        "L": after_step(name, raw[w:], mask),
    }


def wave_stats(ts: np.ndarray) -> dict[str, np.ndarray]:
    """shift-wave-1's wave statistics of each row of ts (draws x K, in order of k): A = SD
    (ddof 1), R1 = lag-1 autocorrelation along k about the mean, LF = share of the sum of
    squares in the two lowest Fourier harmonics, WA = A x sqrt(LF)."""
    t2 = np.atleast_2d(ts).astype(float)
    k = t2.shape[1]
    d = t2 - t2.mean(axis=1, keepdims=True)
    ss = (d * d).sum(axis=1)
    safe = np.where(ss > 0, ss, 1.0)
    a = np.sqrt(ss / (k - 1))
    r1 = (d[:, 1:] * d[:, :-1]).sum(axis=1) / safe
    p = np.abs(np.fft.rfft(d, axis=1)) ** 2
    wt = np.full(p.shape[1], 2.0)
    wt[0] = 0.0
    if k % 2 == 0:
        wt[-1] = 1.0
    tot = (p * wt).sum(axis=1)
    lf = (p[:, 1:3] * wt[1:3]).sum(axis=1) / np.where(tot > 0, tot, 1.0)
    return {"A": a, "R1": r1, "LF": lf, "WA": a * np.sqrt(lf)}


def rank_side(t: np.ndarray, plac: np.ndarray, sign: int) -> np.ndarray:
    """1 + placebos strictly beyond t on side `sign` (-1: below); NaN ignored."""
    return pdk.rank_pred(t, plac, sign)


def rules(z: Mapping[str, np.ndarray], sign: int) -> dict[str, np.ndarray]:
    """Boolean per draw on side `sign` for R, T, TR, TB, FULL (card's definitions). z holds b, t,
    shift_t, rI (IAAFT rank on this side; 0 where not computed), skq (nested S 95% abs t; NaN
    where not computed)."""
    b, t = z["b"], z["t"]
    r = rank_side(t, z["shift_t"], sign) <= RANK_NEED
    tt = (b * sign > 0) & (t * sign >= 2.0)
    ri = z["rI"]
    tb = tt & r & (ri >= 1) & (ri <= RANK_NEED)
    sk = np.where(np.isnan(z["skq"]), np.inf, z["skq"])
    return {"R": r, "T": tt, "TR": tt & r, "TB": tb, "FULL": tb & (np.abs(t) > sk)}


def rate(x: np.ndarray) -> tuple[float, float]:
    """(rate %, MC SE points)."""
    p = float(np.mean(x))
    return 100 * p, 100 * math.sqrt(max(p * (1 - p), 0.0) / len(x))


def paired(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """(mean of a - b in points, its SE) for paired boolean / float arrays."""
    d = 100 * (a.astype(float) - b.astype(float))
    return float(d.mean()), float(d.std(ddof=1) / math.sqrt(len(d)))


def percentile(v: float, xs: np.ndarray) -> float:
    """Share (%) of xs strictly below v, ties half."""
    xs = xs[~np.isnan(xs)]
    return 100 * (float((xs < v).sum()) + 0.5 * float((xs == v).sum())) / len(xs)


def rule3(full: Mapping[str, tuple[float, float]]) -> list[str]:
    """Card rule 3: the cell-arms whose FULL rate is over 5.9% with rate - 2 SE above nominal
    (keys 'gate gen arm'; only N, S and the A96 / A99 L arms count)."""
    out = []
    for key, (r, se) in full.items():
        _, gen, arm = key.split()
        counts = arm in ("N", "S") or (arm == "L" and gen in ("A96", "A99"))
        if counts and r > RULE_LINE and r - 2 * se > NOMINAL:
            out.append(key)
    return out


def rule4(ratio: Mapping[str, float], share: Mapping[str, float], close: bool) -> str:
    """Card rule 4 over the six gate-generators (A99, RW): ratio of median WA N / L, paired share
    P(WA_N > WA_L) (0-1), and whether some WN / A96 level arm is within 20% of the N arms."""
    if all(ratio[k] >= 1.25 and share[k] >= 0.65 for k in ratio) and not close:
        return "yes"
    if all(ratio[k] <= 1.10 for k in ratio):
        return "no"
    return "partly"


# ------------------------------------------------------------------ the designs (need the cache)


@dataclass
class Design:
    name: str
    gi: int
    p: g5.Panel
    grid: np.ndarray  # (G, M) real dose
    demeaned: bool
    shifts: tuple[int, ...]
    s_seed: list[int]
    s_file: Path
    real_t: float = math.nan
    real_shift_t: np.ndarray | None = None


def load(name: str) -> Design:  # pragma: no cover - needs the cache
    import hhcredit1 as hc
    import panelsnull2 as ps2

    gi = GATES.index(name)
    if name == "W39":
        import dksmallt1 as dks

        dd = dks.load_design("W39")
        g = ps2.load_gate("W39")
        d = Design(name, gi, dd.p, dd.grid, False, tuple(g.shifts), [ps2.SEED, 1, 1],
                   ps2.cache_dir() / "W39-S.npz")  # fmt: skip
    else:
        gp = pdk.load_gate(name)
        d = Design(name, gi, gp.p, gp.grid, True, tuple(hc.SHIFTS),
                   [pdk.SEED, pdk.GATES.index(name), 1],
                   hc.cache() / "panel-dk-size-1" / f"{name}-S.npz")  # fmt: skip
    x = d.grid[:, :, None]
    d.real_t = float(g5.dk_t(d.p, 0, g5.row_values(d.p, x, 0))[1][0])
    d.real_shift_t = np.array([g5.dk_t(d.p, k, g5.row_values(d.p, x, k))[1][0] for k in d.shifts])
    return d


def own_fits(name: str) -> tuple[float, list[float]]:  # pragma: no cover - needs the cache
    """The gate's own fit at k = 0 and at every shift (not the vectorised copy)."""
    import hhcredit1 as hc
    import panelsnull2 as ps2

    if name == "W39":
        g = ps2.load_gate("W39")
        return g.fit(g.rows, g.dose, 0)[1], [g.fit(g.rows, g.dose, k)[1] for k in g.shifts]
    import panelcycle1 as pc

    gg = {x.name: x for x in pc.load_gates(pc.panels())}[name]
    sp = hc.Spec()
    return hc.fit(gg.rows, gg.dose, sp)[1], [hc.fit(gg.rows, gg.dose, sp, k)[1] for k in hc.SHIFTS]


def s_batches(d: Design, n: int) -> list[np.ndarray]:  # pragma: no cover - needs the cache
    rng = np.random.default_rng(d.s_seed)
    return [
        pdk.shared_phase(rng, d.grid, d.p.mask, min(BATCH, n - a), demeaned=d.demeaned)
        for a in range(0, n, BATCH)
    ]


def core(d: Design, dz: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    p = d.p
    b, t = g5.dk_t(p, 0, g5.row_values(p, dz, 0))
    sh = np.column_stack([g5.dk_t(p, k, g5.row_values(p, dz, k))[1] for k in d.shifts])
    return b, t, sh


def iaaft_t(d: Design, dz: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """(s, N_SURR) DK t of per-market IAAFT surrogates of each null dose column."""
    p = d.p
    s = dz.shape[2]
    sur = pdk.surrogate_rows(rng, p, dz, N_SURR, IAAFT_ROUNDS)
    keep = g5.sub(p, 0).keep
    _, st = g5.dk_t(p, 0, sur[keep].reshape(len(keep), s * N_SURR))
    return st.reshape(s, N_SURR)


def s_q95(d: Design, dzj: np.ndarray, rng: np.random.Generator) -> float:
    """95% abs t of N_NEST_S shared-phase surrogates of one null dose (G, M)."""
    gj = np.where(d.p.mask, dzj, np.nan)
    ns = pdk.shared_phase(rng, gj, d.p.mask, N_NEST_S, demeaned=d.demeaned)
    _, tn = g5.dk_t(d.p, 0, g5.row_values(d.p, ns, 0))
    return float(np.quantile(np.abs(tn), 0.95))


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "shift-wave-2"
    c.mkdir(parents=True, exist_ok=True)
    return c


def finish(d: Design, key: str, dzs: list[np.ndarray], gen_i: int, arm_i: int) -> dict[str, Any]:
    """All per-draw statistics of one cell-arm from its dose batches."""
    rng_i = np.random.default_rng([SEED, d.gi, gen_i, arm_i, 1])
    out: dict[str, list[np.ndarray]] = {k: [] for k in ("b", "t", "shift_t", "rIp", "rIm", "acf1")}
    for dz in dzs:
        b, t, sh = core(d, dz)
        s = dz.shape[2]
        rip = np.zeros(s, dtype=int)
        rim = np.zeros(s, dtype=int)
        big = np.flatnonzero(np.abs(t) >= 2.0)
        if len(big):
            st = iaaft_t(d, dz[:, :, big], rng_i)
            rip[big] = rank_side(t[big], st, -1)
            rim[big] = rank_side(t[big], st, +1)
        for k, v in (("b", b), ("t", t), ("shift_t", sh), ("rIp", rip), ("rIm", rim),
                     ("acf1", pdk.pooled_acf(dz, d.p.mask, 1))):  # fmt: skip
            out[k].append(v)
    z = {k: (np.vstack(v) if k == "shift_t" else np.concatenate(v)) for k, v in out.items()}
    n = len(z["t"])
    skq = np.full(n, np.nan)
    zp = {"b": z["b"], "t": z["t"], "shift_t": z["shift_t"], "rI": z["rIp"], "skq": skq}
    zm = {**zp, "rI": z["rIm"]}
    need = np.flatnonzero(rules(zp, -1)["TB"] | rules(zm, +1)["TB"])
    allz = np.concatenate(dzs, axis=2)
    for j in need:
        rng_s = np.random.default_rng([SEED, d.gi, gen_i, arm_i, 2, int(j)])
        skq[j] = s_q95(d, allz[:, :, j], rng_s)
    z["skq"] = skq
    return z


def run(name: str) -> None:  # pragma: no cover - needs the cache
    d = load(name)
    out = cache_dir()
    t0 = time.time()
    # S arm first (checks the earlier lanes' stream)
    f = out / f"{name}-S.npz"
    if not f.exists():
        dzs = s_batches(d, N_DRAWS)
        z = finish(d, f"{name} S", dzs, 4, 2)
        np.savez(f, **z)
        print(f"{name} S {time.time() - t0:.0f}s", flush=True)
    for gi_, gen in enumerate(GENS):
        fs = {a: out / f"{name}-{gen}-{a}.npz" for a in ARMS}
        if all(x.exists() for x in fs.values()):
            continue
        rng = np.random.default_rng([SEED, d.gi, gi_])
        ph = phi(gen, PER_YEAR[name])
        g, m = d.grid.shape
        bat: dict[str, list[np.ndarray]] = {a: [] for a in ARMS}
        for a0 in range(0, N_DRAWS, BATCH):
            s = min(BATCH, N_DRAWS - a0)
            raw = raw_paths(rng, g + WINDOW[name], m, s, ph)
            for a, x in arms(name, raw, d.p.mask).items():
                bat[a].append(x)
        for ai, a in enumerate(ARMS):
            z = finish(d, f"{name} {gen} {a}", bat[a], gi_, ai)
            np.savez(fs[a], **z)
            print(f"{name} {gen} {a} {time.time() - t0:.0f}s", flush=True)


def check() -> str:  # pragma: no cover - needs the cache
    lines = [
        f"# shift-wave-2: code check (before any draw), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "| Gate | own fit t | vectorised t | max abs diff over k = 0 and 40 shifts | rows | "
        "shifted rank, predicted side | first 1,000 S t = stored (max abs diff) | passes |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    ok_all = True
    for name in GATES:
        d = load(name)
        t0, ts = own_fits(name)
        assert d.real_shift_t is not None
        pairs = zip(ts, d.real_shift_t, strict=True)
        diff = max(abs(t0 - d.real_t), *(abs(a - b) for a, b in pairs))
        rank = int(rank_side(np.array([d.real_t]), d.real_shift_t[None, :], -1)[0])
        dz = np.concatenate(s_batches(d, 1000), axis=2)
        _, st = g5.dk_t(d.p, 0, g5.row_values(d.p, dz, 0))
        sd = float(np.max(np.abs(st - np.load(p8_guard(d.s_file))["t"][:1000])))
        ok = diff < TOL and sd < 1e-8
        ok_all &= ok
        lines.append(
            f"| {name} | {t0:+.6f} | {d.real_t:+.6f} | {diff:.1e} | "
            f"{len(g5.sub(d.p, 0).keep):,} | {rank} of 41 | {sd:.1e} | "
            f"**{'yes' if ok else 'NO'}** |"
        )
    lines += ["", f"All pass: **{'yes' if ok_all else 'NO'}**."]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ report


def load_cell(name: str, cell: str) -> dict[str, np.ndarray]:  # pragma: no cover
    z = np.load(p8_guard(cache_dir() / f"{name}-{cell}.npz"))
    return {k: z[k] for k in z.files}


def side(z: Mapping[str, np.ndarray], sign: int) -> dict[str, np.ndarray]:
    return rules(
        {"b": z["b"], "t": z["t"], "shift_t": z["shift_t"],
         "rI": z["rIp"] if sign < 0 else z["rIm"], "skq": z["skq"]},
        sign,
    )  # fmt: skip


def f1(x: float) -> str:
    return f"{x:.1f}"


def report() -> str:  # pragma: no cover - needs the run's files
    cells = ["S"] + [f"{g}-{a}" for g in GENS for a in ARMS]
    doc: dict[str, Any] = {}
    lines = [
        f"# shift-wave-2: results ({datetime.now(UTC):%Y-%m-%d %H:%M} UTC)",
        "",
        "Card `research/cards/shift-wave-2.md`; code `research/lib/shiftwave2.py`. Rates in % of "
        f"{N_DRAWS:,} draws per cell-arm, predicted side b < 0 (mirror in brackets); nominal of "
        f"the shifted rank {NOMINAL:.2f}%. R shifted rank alone; T t <= -2 (DK); TR T and the "
        "shifted rank; TB T and both ranks; FULL TB and abs t above the nested S 95% (400).",
        "",
    ]
    full: dict[str, tuple[float, float]] = {}
    real: dict[str, Any] = {}
    for name in GATES:
        d = load(name)
        assert d.real_shift_t is not None
        wr = {k: float(v[0]) for k, v in wave_stats(d.real_shift_t[None, :]).items()}
        real[name] = {"t": d.real_t, **wr}
        lines += [
            f"## {name}",
            "",
            "| Cell-arm | phi | dose acf1 | P(abs t >= 2) | 95% abs t | R | T | TR | TB | FULL | "
            "median WA / A / LF / R1 |",
            "|---|---:|---:|---:|---:|---|---|---|---|---|---|",
        ]
        zs = {c: load_cell(name, c) for c in cells}
        wv = {c: wave_stats(zs[c]["shift_t"]) for c in cells}
        for c in cells:
            z = zs[c]
            sp, sm = side(z, -1), side(z, +1)
            gen = c.split("-")[0] if c != "S" else "S"
            arm = c.split("-")[1] if c != "S" else "S"
            row = {}
            for k in ("R", "T", "TR", "TB", "FULL"):
                rp, se = rate(sp[k])
                rm, _ = rate(sm[k])
                row[k] = (rp, se, rm)
            full[f"{name} {gen} {arm}"] = row["FULL"][:2]
            p2 = rate(np.abs(z["t"]) >= 2)[0]
            q95 = float(np.quantile(np.abs(z["t"]), 0.95))
            w = wv[c]
            ph = "-" if c == "S" else f"{phi(gen, PER_YEAR[name]):.3f}"
            lines.append(
                f"| {c} | {ph} | {np.nanmean(z['acf1']):.2f} | {f1(p2)} | {q95:.2f} | "
                + " | ".join(
                    f"{f1(row[k][0])} ({f1(row[k][2])})" for k in ("R", "T", "TR", "TB", "FULL")
                )
                + f" | {np.median(w['WA']):.2f} / {np.median(w['A']):.2f} / "
                f"{np.median(w['LF']):.2f} / {np.median(w['R1']):.2f} |"
            )
            doc[f"{name} {c}"] = {
                "p2": p2, "q95": q95, "acf1": float(np.nanmean(z["acf1"])),
                **{k: list(row[k]) for k in row},
                **{f"med_{k}": float(np.median(v)) for k, v in w.items()},
                "nested_s_computed": int((~np.isnan(z["skq"])).sum()),
                "nested_s_median": float(np.nanmedian(z["skq"])) if (~np.isnan(z["skq"])).any()
                else math.nan,
            }  # fmt: skip
        # paired N - L
        lines += [
            "",
            "Paired N minus L (points, paired SE): R; T; median WA ratio N / L; "
            "P(WA_N > WA_L); R in the low-WA / high-WA half of the N arm (post hoc).",
            "",
            "| Generator | R: N - L | T: N - L | WA ratio | P(WA_N > WA_L) | "
            "R low-WA / high-WA half (N, post hoc) |",
            "|---|---|---|---:|---:|---|",
        ]
        for gen in GENS:
            zn, zl = zs[f"{gen}-N"], zs[f"{gen}-L"]
            rn, rl = side(zn, -1), side(zl, -1)
            dr, ser = paired(rn["R"], rl["R"])
            dt, set_ = paired(rn["T"], rl["T"])
            wn, wl = wv[f"{gen}-N"]["WA"], wv[f"{gen}-L"]["WA"]
            ratio = float(np.median(wn) / np.median(wl))
            share = float(np.mean(wn > wl))
            lo = wn <= np.median(wn)
            rlo, rhi = rate(rn["R"][lo])[0], rate(rn["R"][~lo])[0]
            doc[f"{name} {gen} pair"] = {"dR": [dr, ser], "dT": [dt, set_], "ratio": ratio,
                                          "share": share, "R_lo": rlo, "R_hi": rhi}  # fmt: skip
            lines.append(
                f"| {gen} | {dr:+.1f} ({ser:.1f}) | {dt:+.1f} ({set_:.1f}) | {ratio:.2f} | "
                f"{100 * share:.0f}% | {f1(rlo)} / {f1(rhi)} |"
            )
        # real family
        lines += [
            "",
            f"Real family of {name} (true t {d.real_t:+.2f}): WA {wr['WA']:.2f}, A {wr['A']:.2f}, "
            f"LF {wr['LF']:.2f}, R1 {wr['R1']:.2f}, median {np.median(d.real_shift_t):+.2f}; "
            "percentiles (WA / A / LF / R1):",
            "",
        ]
        for c in ("S", "A99-N", "RW-N", "A99-L", "RW-L"):
            pc = {k: percentile(wr[k], wv[c][k]) for k in ("WA", "A", "LF", "R1")}
            real[name][c] = pc
            lines.append(f"- {c}: " + " / ".join(f"{pc[k]:.1f}" for k in ("WA", "A", "LF", "R1")))
        lines.append("")
    hits = rule3(full)
    ratios = {f"{n} {g}": doc[f"{n} {g} pair"]["ratio"] for n in GATES for g in ("A99", "RW")}
    shares = {f"{n} {g}": doc[f"{n} {g} pair"]["share"] for n in GATES for g in ("A99", "RW")}
    close = False
    for n in GATES:
        nmed = [doc[f"{n} {g}-N"]["med_WA"] for g in ("A99", "RW")]
        for g in ("WN", "A96"):
            lv = doc[f"{n} {g}-L"]["med_WA"]
            if any(abs(lv - x) <= 0.2 * x for x in nmed):
                close = True
    r4 = rule4(ratios, shares, close)
    lines += [
        "## Card rules",
        "",
        f"- Rule 3 (proposal trigger): cell-arms with FULL over {RULE_LINE}% and FULL - 2 SE above "
        f"{NOMINAL:.2f}%: **{', '.join(hits) if hits else 'none'}**.",
        f"- Rule 4 (does the own-norm step make the wave): **{r4}** (a WN / A96 level arm within "
        f"20% of an A99 / RW N arm: {'yes' if close else 'no'}).",
    ]
    doc["rule3"] = hits
    doc["rule4"] = r4
    doc["real"] = real
    (RESULTS / "shift-wave-2.json").write_text(json.dumps(doc, indent=1, default=float))
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        (RESULTS / "shift-wave-2-check.md").write_text(check())
        print((RESULTS / "shift-wave-2-check.md").read_text())
    elif cmd == "run":
        run(argv[1])
    elif cmd == "report":
        (RESULTS / "shift-wave-2.md").write_text(report())
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
