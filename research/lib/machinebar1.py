"""Lane machine-1: the own-value part of today's pass line, as a table.

Rule R1 judges a gate against the largest of 3.209, the design's own simulated value (with slow
noise when the input's lag-1 autocorrelation is 0.5 or more) and its real-null value. Simulating
100,000 draws per gate per world is too slow, so the own value is tabulated once here over length,
persistence and holding, at the same 1 - 0.10 / 150 quantile, and interpolated. "plain" is the value
the 75 recorded rows were given (c_syn: noise without a slow part); "slow" is the value the ruling
of 2026-12-15 asks of new cards.

    uv run python research/lib/machinebar1.py    # -> research/results/machine-1-own-bar.json
"""

from __future__ import annotations

import json
import math

import numpy as np
from machinesim1 import RESULTS
from scipy.signal import lfilter

MONTHS = (60, 120, 240, 480, 960, 1836)
PHI = (0.3, 0.8, 0.92, 0.98)
DRAWS = 30_000  # counted twice: the null is symmetric
Q = 1 - 0.10 / 150


def ar(rng: np.random.Generator, phi: float, s: int, n: int) -> np.ndarray:
    e = rng.standard_normal((s, n)) * math.sqrt(1 - phi * phi)
    e[:, 0] /= math.sqrt(1 - phi * phi)
    return np.asarray(lfilter([1.0], [1.0, -phi], e, axis=1))


def house_batch(x: np.ndarray, y: np.ndarray, hold: int) -> np.ndarray:
    """`machinesim1.house_t`'s t for many draws at once."""
    if hold > 1:
        c = np.concatenate([np.zeros((len(y), 1)), np.cumsum(y, axis=1)], axis=1)
        y = c[:, hold:] - c[:, :-hold]
        x = x[:, : y.shape[1]]
    a = x - x.mean(axis=1, keepdims=True)
    v = y - y.mean(axis=1, keepdims=True)
    num = (a * v).sum(axis=1)
    g = a * (v - a * (num / (a * a).sum(axis=1))[:, None])
    var = (g * g).sum(axis=1)
    lags = 12 if hold > 1 else 3
    for q in range(1, lags + 1):
        var += 2 * (1 - q / (lags + 1)) * (g[:, q:] * g[:, :-q]).sum(axis=1)
    return np.asarray(num / np.sqrt(np.maximum(var, 1e-12)))


def main() -> None:
    out: dict[str, dict[str, list[list[float]]]] = {}
    for name, w in (("plain", 0.0), ("slow", 0.2)):
        out[name] = {}
        for hold in (1, 12):
            rows = []
            for phi in PHI:
                row = []
                for n in MONTHS:
                    rng = np.random.default_rng([77, hold, int(phi * 100), n])
                    ts = []
                    for start in range(0, DRAWS, 1500):
                        s = min(1500, DRAWS - start)
                        y = math.sqrt(1 - w) * rng.standard_normal((s, n))
                        if w:
                            y += math.sqrt(w) * ar(rng, 0.5 ** (1 / 12), s, n)
                        t = house_batch(ar(rng, phi, s, n), y, hold)
                        ts.append(np.concatenate([t, -t]))
                    row.append(round(float(np.quantile(np.concatenate(ts), Q)), 3))
                rows.append(row)
                print(name, hold, phi, row, flush=True)
            out[name][str(hold)] = rows
    rec = {"months": MONTHS, "phi": PHI, "draws": DRAWS, "quantile": Q, "bar": out}
    (RESULTS / "machine-1-own-bar.json").write_text(json.dumps(rec, indent=1) + "\n")


if __name__ == "__main__":
    main()
