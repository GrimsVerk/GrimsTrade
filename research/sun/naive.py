"""Simple check for the intraday forecast: the last quarter hour, carried forward under a clear sky. No learning.
naive.py   writes out/id_naive.npz.  Where the meter showed nothing yet (early morning): the day-ahead weather run instead."""

import numpy as np

from core import cost, data, save, tried


def forecast(R):
    n = list(R["names"])

    def c(k):
        return R["X"][:, n.index(k)]

    last = np.where(np.isfinite(c("o0")), c("o0"), c("oh"))  # output per unit of clear-sky light
    p = np.where(np.isfinite(last), last * R["G"] * R["pc"], c("ph") * R["G"])
    return np.clip(p, 0, 1.2).astype("f4")


if __name__ == "__main__":
    R = data("id")
    p = forecast(R)
    save(R, "id", "naive", p)
    s = float(np.mean(list(cost(R, p, R["ok"] & (R["fold"] >= 0)).values())))
    tried("naive", "id", s, "last quarter hour carried forward under a clear sky")
    print("id naive cost", round(s, 4))
