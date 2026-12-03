"""Lane sapower-1: size-adjusted power of W73's rule variants on W73's design
(research/cards/sapower-1.md; card pushed before this script's first run).

Reads w73-power-1's cached per-draw statistics (PS / PI, 1,000 draws, tau 0-4); no fit is
rerun. One margin delta per rule shifts every t-based threshold (t >= 2 + delta and, for rules
with the S kill, t > S 95% + delta); b > 0 and the rank parts stay as they are. delta_5 is set
on the tau = 0 draws so at most 5% of draws pass (SA); SO uses max(0, delta_5).

Methods study only: no strategy, no gate, no verdict change. Cached files are untrusted: run
with `python -I`.

    uv run python -I research/lib/sapower1.py report   # -> results/sapower-1.md
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commondosesize1 as cds  # noqa: E402
import w73power1 as wp  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SIZE = 0.05
N_BOOT = 1000
BOOT_SEED = 7900
# name: (uses shifted rank, uses IAAFT rank, uses S kill)
RULES: dict[str, tuple[bool, bool, bool]] = {
    "(a) t alone": (False, False, False),
    "(b) t + IAAFT": (False, True, False),
    "(c) t + IAAFT + S": (False, True, True),
    "(h) t + S": (False, False, True),
    "(d) t + both ranks": (True, True, False),
    "(e) full rule": (True, True, True),
}
COSTS: dict[str, tuple[str, str]] = {
    "IAAFT cost (a) - (b)": ("(a) t alone", "(b) t + IAAFT"),
    "IAAFT cost on S (h) - (c)": ("(h) t + S", "(c) t + IAAFT + S"),
    "S cost (a) - (h)": ("(a) t alone", "(h) t + S"),
    "S cost (b) - (c)": ("(b) t + IAAFT", "(c) t + IAAFT + S"),
    "S cost (d) - (e)": ("(d) t + both ranks", "(e) full rule"),
    "shifted cost (c) - (e)": ("(c) t + IAAFT + S", "(e) full rule"),
    "sized variant vs full (h) - (e)": ("(h) t + S", "(e) full rule"),
    "sized variant vs full (b) - (e)": ("(b) t + IAAFT", "(e) full rule"),
}


def parts(
    d: Mapping[str, np.ndarray], acf1: np.ndarray, rule: str
) -> tuple[np.ndarray, np.ndarray]:
    """(eligible, score) per draw: the rule passes at margin delta iff eligible & score >= delta.

    eligible = b > 0 and the rule's rank parts; score = t - 2, or min(t - 2, t - S 95%) with S.
    """
    use_s, use_i, use_k = RULES[rule]
    t = d["t"]
    ok = d["b"] > 0
    if use_s:
        ok = ok & (cds.ranks(t, d["shift"], 1) <= 2)
    if use_i:
        ok = ok & ((cds.ranks(t, d["iaaft"], 1) <= 2) | (acf1 < 0.8))
    score = t - 2.0
    if use_k:
        score = np.minimum(score, t - d["s95"])
    return ok, score


def threshold(ok: np.ndarray, score: np.ndarray, size: float = SIZE) -> float:
    """Smallest delta with at most floor(size x n) draws passing (pass: ok & score > delta).

    -inf if even every eligible draw passing stays within the size (the rule cannot reach it).
    """
    cap = int(math.floor(size * len(ok) + 1e-9))
    s = np.sort(score[ok])[::-1]
    if len(s) <= cap:
        return -math.inf
    return float(s[cap])


def passes(ok: np.ndarray, score: np.ndarray, delta: float) -> np.ndarray:
    """Pass at margin delta; delta = 0 is the raw rule (t >= 2, t > S 95%)."""
    if delta == 0.0:
        return ok & (score >= 0.0)
    return ok & (score > delta)


def oversize_only(delta5: float) -> float:
    return max(0.0, delta5)


def load(cell: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    return dict(np.load(wp.cache_dir() / f"{cell}_nin{cds.N_IN}.npz"))


def tau_parts(
    z: Mapping[str, np.ndarray],
) -> list[dict[str, tuple[np.ndarray, np.ndarray]]]:
    """Per tau, per rule: (eligible, score) arrays over the draws."""
    out = []
    for ti in range(len(wp.TAUS)):
        d = {k: z[k][ti] for k in wp.KEYS}
        out.append({r: parts(d, z["acf1"], r) for r in RULES})
    return out


def rates_at(
    tp: list[dict[str, tuple[np.ndarray, np.ndarray]]],
    idx: np.ndarray,
    cal: np.ndarray,
    mode: str,
) -> dict[str, np.ndarray]:
    """Pass indicators (tau, len(idx)) per rule, thresholds set on the tau-0 draws `cal`."""
    out = {}
    for r in RULES:
        ok0, sc0 = tp[0][r]
        d5 = threshold(ok0[cal], sc0[cal])
        delta = {"raw": 0.0, "SA": d5, "SO": oversize_only(d5)}[mode]
        out[r] = np.stack([passes(tp[ti][r][0][idx], tp[ti][r][1][idx], delta)
                           for ti in range(len(tp))])  # fmt: skip
    return out


def report() -> str:  # pragma: no cover - needs the cache
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# sapower-1: size-adjusted power of W73's rule variants ({now} UTC)", "",
             "From w73-power-1's cached draws (no fit rerun). Rates in % (MC SE); costs in points "
             "(paired SE with thresholds fixed / bootstrap SE with thresholds re-set, "
             f"{N_BOOT} resamples, seed {BOOT_SEED}). SA: each rule's margin set so at most 5% of "
             "tau = 0 draws pass; SO: max(0, SA margin); raw: t >= 2, S 95%.", ""]  # fmt: skip
    taus = wp.TAUS
    for cell in wp.CELL_OF:
        z = load(cell)
        n = len(z["acf1"])
        tp = tau_parts(z)
        allx = np.arange(n)
        # reproduction of w73-power-1's raw rates
        raw = rates_at(tp, allx, allx, "raw")
        for ti in range(len(taus)):
            d = {k: z[k][ti] for k in wp.KEYS}
            old = wp.rules(d, z["acf1"])
            for r, o in (("(a) t alone", "(a) t >= 2 alone"), ("(b) t + IAAFT", "(b) t + IAAFT"),
                         ("(c) t + IAAFT + S", "(c) t + IAAFT + S"),
                         ("(d) t + both ranks", "(d) t + both ranks"),
                         ("(e) full rule", "(e) full rule")):  # fmt: skip
                if not np.array_equal(raw[r][ti], old[o]):
                    raise ValueError(f"raw {r} differs from w73-power-1 at tau index {ti}")
        lines += [f"## {cell} ({n} draws; raw rules reproduce w73-power-1's draw by draw)", "",
                  "| Rule | SA margin | t line 2 + delta | SA size | raw size | SO margin |",
                  "|---|---:|---:|---:|---:|---:|"]  # fmt: skip
        for r in RULES:
            ok0, sc0 = tp[0][r]
            d5 = threshold(ok0, sc0)
            sz = 100 * passes(ok0, sc0, d5).mean()
            lines.append(f"| {r} | {d5:+.3f} | {2 + d5:.3f} | {sz:.1f} | "
                         f"{100 * raw[r][0].mean():.1f} | {oversize_only(d5):+.3f} |")  # fmt: skip
        lines.append("")
        modes = {m: rates_at(tp, allx, allx, m) for m in ("raw", "SA", "SO")}
        for m in ("SA", "SO", "raw"):
            lines += [f"### {m} power", "",
                      "| Rule | " + " | ".join(f"tau {x:g}" for x in taus) + " |",
                      "|---|" + "---:|" * len(taus)]  # fmt: skip
            for r in RULES:
                cells = [f"{cds.rate(modes[m][r][ti])[0]:.1f} ({cds.rate(modes[m][r][ti])[1]:.1f})"
                         for ti in range(len(taus))]  # fmt: skip
                lines.append(f"| {r} | " + " | ".join(cells) + " |")
            lines.append("")
        # bootstrap costs
        rng = np.random.default_rng(BOOT_SEED + (0 if cell == "PS" else 1))
        boot: dict[str, list[np.ndarray]] = {c: [] for c in COSTS}
        bpow: dict[str, list[np.ndarray]] = {r: [] for r in RULES}
        for _ in range(N_BOOT):
            idx = rng.integers(0, n, n)
            pr = rates_at(tp, idx, idx, "SA")
            for c, (x, y) in COSTS.items():
                boot[c].append(100 * (pr[x].mean(axis=1) - pr[y].mean(axis=1)))
            for r in RULES:
                bpow[r].append(100 * pr[r].mean(axis=1))
        # holdout: thresholds on one half, read on the other, averaged
        h1, h2 = allx[: n // 2], allx[n // 2 :]
        ho = [rates_at(tp, b, a, "SA") for a, b in ((h1, h2), (h2, h1))]
        for m in ("SA", "SO", "raw"):
            lines += [f"### {m} costs (points; paired SE"
                      + (" / bootstrap SE; holdout SA cost in brackets)" if m == "SA" else ")"),
                      "", "| Cost | " + " | ".join(f"tau {x:g}" for x in taus) + " |",
                      "|---|" + "---:|" * len(taus)]  # fmt: skip
            for c, (x, y) in COSTS.items():
                cells = []
                for ti in range(len(taus)):
                    mu, se = wp.paired(modes[m][x][ti], modes[m][y][ti])
                    if m == "SA":
                        bse = float(np.std(np.array(boot[c])[:, ti], ddof=1))
                        hc = float(np.mean([100 * (h[x][ti].mean() - h[y][ti].mean())
                                            for h in ho]))  # fmt: skip
                        cells.append(f"{mu:+.1f} ({se:.1f} / {bse:.1f}) [{hc:+.1f}]")
                    else:
                        cells.append(f"{mu:+.1f} ({se:.1f})")
                lines.append(f"| {c} | " + " | ".join(cells) + " |")
            lines.append("")
        lines += ["### SA power bootstrap SE (points, thresholds re-set)", "",
                  "| Rule | " + " | ".join(f"tau {x:g}" for x in taus) + " |",
                  "|---|" + "---:|" * len(taus)]  # fmt: skip
        for r in RULES:
            se = np.std(np.array(bpow[r]), axis=0, ddof=1)
            lines.append(f"| {r} | " + " | ".join(f"{v:.1f}" for v in se) + " |")
        lines.append("")
        # size share of the raw cost at each tau
        lines += ["### Size share of the raw cost (raw cost - SA cost, points)", "",
                  "| Cost | " + " | ".join(f"tau {x:g}" for x in taus[1:]) + " |",
                  "|---|" + "---:|" * (len(taus) - 1)]  # fmt: skip
        for c, (x, y) in COSTS.items():
            v = []
            for ti in range(1, len(taus)):
                rc = wp.paired(modes["raw"][x][ti], modes["raw"][y][ti])[0]
                sc = wp.paired(modes["SA"][x][ti], modes["SA"][y][ti])[0]
                v.append(f"{rc - sc:+.1f}")
            lines.append(f"| {c} | " + " | ".join(v) + " |")
        lines.append("")
    text = "\n".join(lines)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "sapower-1.md").write_text(text + "\n")
    return text


def main(argv: list[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "report":
        print(report())


if __name__ == "__main__":
    main(sys.argv[1:])
