"""Lane tp-country-1: calibration of W78's seen single-country cells (card pushed before any
number: research/cards/tp-country-1.md). Descriptive, no gate, no count change.

W78's per-country cell: local publisher A 10-year excess over the 3-month rate summed over
m+3 .. m+14 on the country's own real-time ACM TP10 level, c12 + c36 on local excess, constant,
NW 18 (`inflmemxc1.fit` on one country). Nulls that keep outcome, controls and rows and replace the
dose: (a) own IAAFT, (b) shifted calendars with clean offsets (linear, circular), (c) a joint
shared-phase null of the four doses for the max over four countries.

    uv run python -I research/lib/tpcountry1.py   # the one run -> results/tp-country-1.md
    POSTHOC=1 uv run python -I research/lib/tpcountry1.py   # post hoc cells (not carded)
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import inflmemxc1 as ix  # noqa: E402

RESULTS = HERE.parent / "results"
PANEL = ("CA", "CH", "GB", "US")
SEEN = {"CA": 0.60, "CH": 4.13, "GB": 1.25, "US": 3.40}
N_A = 1000
SEED_A = 8181  # + country index
N_C = 2000
SEED_C = 8190
LIN = tuple(range(25, 200, 2))
MIN_SHIFT_ROWS = 150
CIRC_EDGE = 24
RHO_MAX = 0.20
MIN_CLEAN = 10
T_MAX = 4.13
T_SECOND = 3.40

Series = dict[int, float]


# ------------------------------------------------------------------ pure


def rotate(s: Mapping[int, float], k: int) -> Series:
    """The series rotated by k within its own (sorted) months: value at position i becomes the
    value at position i - k (mod n)."""
    ms = sorted(s)
    n = len(ms)
    return {m: s[ms[(i - k) % n]] for i, m in enumerate(ms)}


def shift_rho(
    months: Sequence[int], a: Mapping[int, float], b: Mapping[int, float], k: int = 0
) -> tuple[float, int]:
    """Correlation of a(m) with b(m - k) over the months where both are defined, and their count."""
    pa = [a[m] for m in months if m in a and m - k in b]
    pb = [b[m - k] for m in months if m in a and m - k in b]
    if len(pa) < 3 or np.std(pa) == 0 or np.std(pb) == 0:
        return math.nan, len(pa)
    return float(np.corrcoef(pa, pb)[0, 1]), len(pa)


def is_clean(rho: float, n: int, min_rows: int = 0, rho_max: float = RHO_MAX) -> bool:
    return not math.isnan(rho) and abs(rho) <= rho_max and n >= min_rows


def share_ge(null: Sequence[float], x: float) -> float:
    """Share of finite null values at or above x."""
    a = np.array([v for v in null if not math.isnan(v)])
    return float(np.mean(a >= x)) if len(a) else math.nan


def max_shares(t: np.ndarray, top: float = T_MAX, second: float = T_SECOND) -> tuple[float, float]:
    """For a (draws, countries) array of t: share of draws with max t >= top, and with max >= top
    and second largest >= second (NaN counts as -inf)."""
    a = np.where(np.isnan(t), -np.inf, t)
    srt = np.sort(a, axis=1)
    m1, m2 = srt[:, -1], srt[:, -2]
    return float(np.mean(m1 >= top)), float(np.mean((m1 >= top) & (m2 >= second)))


# ------------------------------------------------------------------ cache-bound


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1
    import tprtgate1 as tg
    import wide39

    _, ex, _, _ = ix.load()
    tp = tg.load_tp()
    rt = {c: tp[c]["rt"] for c in PANEL}
    a, z = ix.ROWS
    rows = {c: ix.rows_for({c: ex[c]}, {c: rt[c]}, a, z) for c in PANEL}
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    def tfit(c: str, d: Mapping[int, float], k: int = 0, spec: ix.FitSpec | None = None) -> float:
        return ix.fit(rows[c], {c: d}, k, spec)[1]

    # (e) the seen cells reproduced
    t0 = {c: tfit(c, rt[c]) for c in PANEL}
    say("## (e) Design check: the seen cells")
    say()
    for c in PANEL:
        r = rows[c]
        say(f"- {c}: t {t0[c]:+.2f} (W78 printed {SEEN[c]:+.2f}), {len(r)} rows")
    bad = [c for c in PANEL if round(t0[c], 2) != SEEN[c]]
    if bad:
        say(f"MISMATCH in {bad}: run stopped (card).")
        _write(lines)
        return
    say("All four equal W78's printed t: ok.")

    # (a) own IAAFT
    ta: dict[str, np.ndarray] = {}
    say()
    say(f"## (a) Own IAAFT ({N_A} surrogates per country, seed {SEED_A} + index)")
    say()
    say("| Country | t obs | P(t >= t obs) | percentile | null median | 95% t | 95% abs t |")
    say("|---|---:|---:|---:|---:|---:|---:|")
    for i, c in enumerate(PANEL):
        sur = hhcredit1.surrogates({c: rt[c]}, N_A, SEED_A + i)
        ta[c] = np.array([tfit(c, s[c]) for s in sur])
        v = ta[c][~np.isnan(ta[c])]
        say(
            f"| {c} | {t0[c]:+.2f} | {share_ge(v, t0[c]):.1%} | "
            f"{wide39.percentile(t0[c], list(v)):.1f} | {np.median(v):+.2f} | "
            f"{np.quantile(v, 0.95):+.2f} | {np.quantile(np.abs(v), 0.95):.2f} |"
        )

    # (b) shifted calendars, clean offsets
    say()
    say(
        f"## (b) Shifted calendars (clean: abs rho_k <= {RHO_MAX}; family needs >= {MIN_CLEAN} "
        "clean offsets)"
    )
    say()
    say(
        "| Country | family | offsets tried | clean | rho_k range (all tried) | "
        "share clean t >= t obs | clean 95% t | clean median t |"
    )
    say("|---|---|---:|---:|---|---:|---:|---:|")
    b95: dict[str, list[float]] = {c: [] for c in PANEL}
    bshare: dict[str, list[float]] = {c: [] for c in PANEL}
    for c in PANEL:
        months = [int(r[1]) for r in rows[c]]
        fams: list[tuple[str, list[tuple[int, float, bool]]]] = []
        lin = []
        for k in LIN:
            rho, n = shift_rho(months, rt[c], rt[c], k)
            if n >= MIN_SHIFT_ROWS:
                lin.append((k, rho, is_clean(rho, n)))
        fams.append(("linear k 25..199", lin))
        circ = []
        n_all = len(rt[c])
        rot: dict[int, Series] = {}
        for k in range(CIRC_EDGE, n_all - CIRC_EDGE + 1, 2):
            rot[k] = rotate(rt[c], k)
            rho, n = shift_rho(months, rt[c], rot[k])
            circ.append((k, rho, is_clean(rho, n)))
        fams.append((f"circular k 24..{n_all - CIRC_EDGE}", circ))
        for name, fam in fams:
            rhos = [r for _, r, _ in fam if not math.isnan(r)]
            clean = [k for k, _, ok in fam if ok]
            rng_s = f"{min(rhos):+.2f} .. {max(rhos):+.2f}" if rhos else "-"
            if len(clean) < MIN_CLEAN:
                say(
                    f"| {c} | {name} | {len(fam)} | {len(clean)} | {rng_s} | "
                    "not available | - | - |"
                )
                continue
            if name.startswith("linear"):
                ts = [tfit(c, rt[c], k) for k in clean]
            else:
                ts = [tfit(c, rot[k]) for k in clean]
            v = np.array([t for t in ts if not math.isnan(t)])
            q = float(np.quantile(v, 0.95))
            b95[c].append(q)
            bshare[c].append(share_ge(v, t0[c]))
            say(
                f"| {c} | {name} | {len(fam)} | {len(clean)} | {rng_s} | "
                f"{share_ge(v, t0[c]):.1%} | {q:+.2f} | {np.median(v):+.2f} |"
            )

    # (c) joint shared-phase null, max over four
    say()
    say(f"## (c) Max over four countries (joint shared-phase null, {N_C} draws, seed {SEED_C})")
    say()
    g, mask, cs, m0 = wide39.to_grid(rt)
    sp = wide39.shared_phase_raw(np.random.default_rng(SEED_C), g, mask, N_C)
    tc = np.full((N_C, len(cs)), np.nan)
    for k in range(N_C):
        dk = wide39.grid_dose(sp, mask, cs, m0, k)
        for j, c in enumerate(cs):
            tc[k, j] = tfit(c, dk[c])
    pj1, pj2 = max_shares(tc)
    tind = np.column_stack([ta[c] for c in cs])
    pi1, pi2 = max_shares(tind)
    mx = np.where(np.isnan(tc), -np.inf, tc).max(axis=1)
    say(f"- **Joint: P(max_i t_i >= {T_MAX}) {pj1:.1%}**; with second >= {T_SECOND}: {pj2:.1%}.")
    say(f"- Joint null's max_i t_i: median {np.median(mx):+.2f}, 95% {np.quantile(mx, 0.95):+.2f}.")
    say(
        "- Joint null per country: P(t >= t obs) "
        + ", ".join(f"{c} {share_ge(list(tc[:, j]), t0[c]):.1%}" for j, c in enumerate(cs))
        + "; 95% t "
        + ", ".join(f"{c} {np.nanquantile(tc[:, j], 0.95):+.2f}" for j, c in enumerate(cs))
        + "."
    )
    say(
        f"- Independent (draw j of (a) per country, {N_A} draws): P(max >= {T_MAX}) {pi1:.1%}; "
        f"with second >= {T_SECOND}: {pi2:.1%}."
    )
    say(
        "- Correlation of the four null t across joint draws (CA, CH, GB, US): "
        + ", ".join(
            f"{cs[i]}-{cs[j]} {np.corrcoef(tc[:, i], tc[:, j])[0, 1]:+.2f}"
            for i in range(4)
            for j in range(i + 1, 4)
        )
        + "."
    )

    # (d) trend control
    say()
    say("## (d) Shown: + linear time trend (per decade) as a control")
    say()
    say("| Country | t (W78 cell) | t with trend | b with trend | rows |")
    say("|---|---:|---:|---:|---:|")
    for c in PANEL:
        tr = {c: {int(r[1]): (int(r[1]) - a) / 120.0 for r in rows[c]}}
        b, t, n = ix.fit(rows[c], {c: rt[c]}, 0, ix.FitSpec(extra=(tr,)))
        say(f"| {c} | {t0[c]:+.2f} | {t:+.2f} | {b:+.3f} | {n} |")

    # reading rule
    say()
    say("## Labels (card's reading rule)")
    say()
    for c in PANEL:
        pa = share_ge(list(ta[c]), t0[c])
        ok = pa <= 0.05 and all(t0[c] >= q for q in b95[c])
        fams_n = len(b95[c])
        say(
            f"- {c}: (a) P {pa:.1%}; shifted families available {fams_n}, t obs >= their 95% t: "
            f"{all(t0[c] >= q for q in b95[c]) if fams_n else 'n/a'}: "
            f"**{'unusual' if ok else 'ordinary'}**."
        )
    say(
        f"- Panel: joint P(max_i t_i >= {T_MAX}) {pj1:.1%}: "
        f"**{'unusual' if pj1 <= 0.05 else 'ordinary'}**."
    )
    _write(lines)


def posthoc() -> None:  # pragma: no cover - needs the cache
    """Post hoc (after the card's run, not carded): what the per-country cells are made of."""
    import hhcredit1
    import tprtgate1 as tg

    _, ex, ly, sr = ix.load()
    tp = tg.load_tp()
    rt = {c: tp[c]["rt"] for c in PANEL}
    fs = {c: tp[c]["fs"] for c in PANEL}
    a, z = ix.ROWS
    rows = {c: ix.rows_for({c: ex[c]}, {c: rt[c]}, a, z) for c in PANEL}
    spread = {
        c: {m: ly[c][m + 1] - sr[c][m + 1] for m in ly[c] if m + 1 in ly[c] and m + 1 in sr[c]}
        for c in PANEL
    }
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    say("Post hoc, after the card's run (not carded, not part of the reading rule).")
    say()
    say(
        "| Country | W78 cell | + own term spread (10y - 3m, m+1) | term spread as the dose | "
        "rows < 2008 | rows >= 2008 | no controls | full-span TP10 dose | corr(RT TP, spread) |"
    )
    say("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for c in PANEL:
        d = {c: rt[c]}
        r = rows[c]
        t0 = ix.fit(r, d)[1]
        sp = ix.FitSpec(extra=({c: spread[c]},))
        t1 = ix.fit(r, d, 0, sp)[1]
        rs = ix.rows_for({c: ex[c]}, {c: spread[c]}, a, z)
        rs = [x for x in rs if int(x[1]) in rt[c]]
        t2 = ix.fit(rs, {c: spread[c]})[1]
        t3 = ix.fit([x for x in r if int(x[1]) < ix.HALF], d)[1]
        t4 = ix.fit([x for x in r if int(x[1]) >= ix.HALF], d)[1]
        t5 = ix.fit(r, d, 0, ix.FitSpec(controls=False))[1]
        rf = ix.rows_for({c: ex[c]}, {c: fs[c]}, a, z)
        t6, n6 = ix.fit(rf, {c: fs[c]})[1:]
        ms = [int(x[1]) for x in r if int(x[1]) in spread[c]]
        rho = float(np.corrcoef([rt[c][m] for m in ms], [spread[c][m] for m in ms])[0, 1])
        say(
            f"| {c} | {t0:+.2f} | {t1:+.2f} | {t2:+.2f} | {t3:+.2f} | {t4:+.2f} | {t5:+.2f} | "
            f"{t6:+.2f} ({n6}) | {rho:+.2f} |"
        )
    say()
    say(f"Own IAAFT null of the cell with the term spread as control ({N_A} draws, same seeds):")
    say()
    for i, c in enumerate(PANEL):
        sp = ix.FitSpec(extra=({c: spread[c]},))
        t1 = ix.fit(rows[c], {c: rt[c]}, 0, sp)[1]
        sur = hhcredit1.surrogates({c: rt[c]}, N_A, SEED_A + i)
        v = np.array([ix.fit(rows[c], s, 0, sp)[1] for s in sur])
        v = v[~np.isnan(v)]
        q = float(np.quantile(v, 0.95))
        say(f"- {c}: t {t1:+.2f}, P(t >= it) {share_ge(list(v), t1):.1%}, 95% t {q:+.2f}")
    _write(lines, "tp-country-1-posthoc.md")


def _write(lines: Sequence[str], name: str = "tp-country-1.md") -> None:  # pragma: no cover
    out = RESULTS / name
    out.write_text(
        f"# tp-country-1: {'post hoc output' if 'posthoc' in name else 'run output'}\n\n"
        "Lane tp-country-1, card `research/cards/tp-country-1.md`; produced by "
        f"`research/lib/tpcountry1.py` ({'POSTHOC=1' if 'posthoc' in name else 'the one run'}). "
        "Statistics only.\n\n" + "\n".join(lines) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    posthoc() if os.environ.get("POSTHOC") else main()
