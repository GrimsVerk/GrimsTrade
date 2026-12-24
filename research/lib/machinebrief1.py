"""Lane machine-1, step 1: the trial's four results again (fixed line against Benjamini-Hochberg on
the 75 recorded designs), then the same comparison at the SAME share of false finds.

The trial's world: every recorded gate row is one independent test, z = IR x sqrt(years) / (its own
null SD) + N(0, 1), a share `pi` of rows real, all with one IR. No replication, no overlap.

    uv run python research/lib/machinebrief1.py    # -> research/results/machine-1-brief.json
"""

from __future__ import annotations

import json
import math

import numpy as np
from machinesim1 import LINE, RESULTS
from scipy.special import ndtr

CELLS = ((0.3, 0.5), (0.1, 0.5), (0.3, 0.3), (0.1, 0.3))  # (share real, IR)
N = 20_000


def shifts() -> np.ndarray:
    a = json.loads((RESULTS / "power-floor-1.json").read_text())["rows"]
    a = {**json.loads((RESULTS / "gate-power-5.json").read_text())["rows"], **a}
    return np.array([math.sqrt(v["years"]) / v["null_sd"] for v in a.values()])


def bh(p: np.ndarray, q: float) -> np.ndarray:
    k = p.shape[1]
    o = np.sort(p, axis=1)
    ok = o <= q * np.arange(1, k + 1) / k
    last = np.where(ok.any(axis=1), k - 1 - ok[:, ::-1].argmax(axis=1), -1)
    line = np.where(last >= 0, o[np.arange(len(o)), np.maximum(last, 0)], -1.0)
    return np.asarray(p <= line[:, None])


def stats(d: np.ndarray, h: np.ndarray) -> tuple[float, float, float]:
    """(share of winners found, mean false share per world, false share of all finds pooled)."""
    f, t = d.sum(axis=1), (d & h).sum(axis=1)
    mean = float(np.where(f > 0, (f - t) / np.maximum(f, 1), 0.0).mean())
    return float(t.sum() / h.sum()), mean, float((f - t).sum() / max(f.sum(), 1))


def at_share(score: np.ndarray, h: np.ndarray, share: float) -> float:
    o = np.argsort(-score, axis=None)
    t = np.cumsum(h.ravel()[o])
    f = np.arange(1, len(o) + 1)
    ok = f - t <= share * f
    return float(t[ok].max() / h.sum()) if ok.any() else 0.0


def cell(pi: float, ir: float, seed: int) -> dict[str, float]:
    d = shifts()
    rng = np.random.default_rng([seed, int(100 * pi), int(100 * ir)])
    h = rng.random((N, len(d))) < pi
    z = rng.standard_normal((N, len(d))) + h * ir * d
    p = 1 - ndtr(z)
    out: dict[str, float] = {}
    for name, dec in (("fixed", z >= LINE), ("bh10", bh(p, 0.10))):
        out[name], out[name + "_false_mean"], out[name + "_false_pooled"] = stats(dec, h)
    # the best possible order of the same results: chance of being real, designs' lengths known
    lr = np.exp(ir * d * z - 0.5 * (ir * d) ** 2)
    share = out["fixed_false_pooled"]
    out["fixed_line_moved_to_10"] = at_share(z, h, 0.10)
    out["best_order_at_today_share"] = at_share(lr, h, share)
    out["best_order_at_10"] = at_share(lr, h, 0.10)
    # BH made stricter until its pooled false share is the fixed line's
    lo, hi = 1e-5, 0.10
    for _ in range(18):
        mid = math.sqrt(lo * hi)
        if stats(bh(p, mid), h)[2] > share:
            hi = mid
        else:
            lo = mid
    out["bh_at_today_share"] = stats(bh(p, lo), h)[0]
    out["bh_q_at_today_share"] = lo
    return out


def main() -> None:
    rec = {}
    for pi, ir in CELLS:
        r = [cell(pi, ir, s) for s in range(5)]
        m = {k: float(np.mean([x[k] for x in r])) for k in r[0]}
        m["gain_as_published"] = m["bh10"] / m["fixed"]
        g = [x["bh_at_today_share"] / x["fixed"] for x in r]
        m["gain_at_equal_share"], m["gain_at_equal_share_sd"] = float(np.mean(g)), float(np.std(g))
        m["gain_best_order_equal_share"] = m["best_order_at_today_share"] / m["fixed"]
        rec[f"{pi:.0%} real, IR {ir:.2f}"] = {k: round(v, 4) for k, v in m.items()}
        print(f"{pi:.0%} real, IR {ir}", rec[f"{pi:.0%} real, IR {ir:.2f}"], flush=True)
    (RESULTS / "machine-1-brief.json").write_text(json.dumps(rec, indent=1) + "\n")


if __name__ == "__main__":
    main()
