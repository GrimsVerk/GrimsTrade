# ruff: noqa
import numpy as np


def once(D, W, k):
    """One decision a day from bars closed by 00:00, acted on k six-hour steps later and held for a day."""
    X = np.zeros_like(W)
    hr = D.dt.hour.to_numpy()
    last = None
    for g in range(D.G):
        if g >= k and hr[g - k] == 0:
            last = W[g - k]
        if last is not None:
            X[g] = last
    return X
