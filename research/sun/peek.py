"""Peeking test: replace everything from after a chosen moment with noise, rebuild the inputs, and check that no forecast issued before it changed.
peek.py SITE CUT(UTC, e.g. 2018-09-12T17:20)   Output data end at CUT; weather files are scrambled from the first run that lands after CUT."""

import glob
import os
import sys
import tempfile

import numpy as np
import pandas as pd

import feat


def scrambled(cut, kinds=("da", "cl", "ge", "id", "sa")):
    o = tempfile.mkdtemp(prefix="peek_", dir=feat.HOME + "/raw") + "/"
    r = np.random.default_rng(1)
    day = cut.astype("M8[D]")
    for m in kinds:
        os.makedirs(o + m)
        for f in glob.glob(f"{feat.W}{m}/*.npz"):
            b = os.path.basename(f)
            d = np.datetime64(f"{b[:4]}-{b[4:6]}-{b[6:8]}")
            n = (d - day).astype(int)
            if m in ("da", "cl", "ge"):
                bad = d - np.timedelta64(1, "D") + np.timedelta64(17, "h") > cut
                hs = None  # a day's file serves the forecast issued 17:00 the day before
            else:
                bad = n > 1
                hs = (
                    (cut - d.astype("M8[m]")).astype("m8[m]").astype(int)
                )  # hourly files: hours issued after the cut
            if m in ("id", "sa") and not bad and n >= -1:
                z = dict(np.load(f))
                late = z["hs"] * 60 + 15 > hs
                for k in ("a", "f", "c"):
                    if k in z and late.any():
                        v = z[k].astype("f4")
                        q = v[:, late]
                        v[:, late] = (
                            r.uniform(0, 250, q.shape) if m == "sa" else r.uniform(0, 900, q.shape)
                        )
                        z[k] = v.astype(z[k].dtype)
                np.savez(o + m + "/" + b, **z)
            elif bad:
                z = dict(np.load(f))
                z["a"] = r.uniform(0, 250, z["a"].shape).astype(z["a"].dtype)
                np.savez(o + m + "/" + b, **z)
            else:
                os.symlink(os.path.abspath(f), o + m + "/" + b)
    return o


def check(i, cut, leak=False):
    cut = np.datetime64(cut, "m")
    A = feat.build(i)
    W0 = feat.W
    feat.W = scrambled(cut)
    p0 = feat.power

    def noisy(i_, s_):
        y, l, fl = (x.copy() for x in p0(i_, s_))
        k = y.index.values + np.timedelta64(15, "m") > cut
        r = np.random.default_rng(2)
        if leak:
            k = k & (y.index.values > cut + np.timedelta64(3, "h"))  # not used in the real test
        y = y.astype("f8")
        l = l.astype("f8")
        y[k] = r.uniform(0, 1, k.sum())
        l[k] = r.uniform(0, 1, k.sum())
        return y, l, fl

    feat.power = noisy
    try:
        C = feat.build(i)
    finally:
        feat.power = p0
        feat.W = W0
    j = pd.Index(A["t"]).intersection(pd.Index(C["t"]))
    a = pd.Index(A["t"]).get_indexer(j)
    c = pd.Index(C["t"]).get_indexer(j)
    t = j.values
    wd = feat.wday(t)
    di = wd - np.timedelta64(1, "D") + np.timedelta64(17 * 60, "m") <= cut
    ii = (t - np.timedelta64(75, "m")).astype("M8[h]") + np.timedelta64(15, "m") <= cut

    def same(x, y):
        return np.isclose(x, y, rtol=1e-4, atol=1e-5) | (np.isnan(x) & np.isnan(y))

    r = {}
    for nm, row, X, Y, n in (
        ("day-ahead", di, A["X"][a], C["X"][c], A["names"]),
        ("day-ahead shapes", di, A["XD"][a], C["XD"][c], np.arange(24)),
        ("intraday", ii, A["XJ"][a], C["XJ"][c], A["nj"]),
        ("intraday, day-ahead part", ii, A["X"][a], C["X"][c], A["names"]),
    ):
        s = same(X, Y)
        r[nm] = dict(
            before=int(row.sum()),
            changed_before=[str(n[q]) for q in np.flatnonzero(~s[row].all(0))],
            changed_after=int((~s[~row].all(1)).sum()),
            after=int((~row).sum()),
        )
    return r


if __name__ == "__main__":
    import warnings

    warnings.filterwarnings("ignore")
    for k, v in check(int(sys.argv[1]), sys.argv[2]).items():
        print(k, v)
