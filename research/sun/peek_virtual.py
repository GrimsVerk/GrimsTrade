"""Peeking test for the virtual farms, end to end: weather, pictures and farm output after CUT become noise, inputs are
rebuilt and all refits up to fold 1 are repeated.  peek_virtual.py CUT PLACE PLACE ...
Take 2019-01-31T17:00, the evening before a refit: only there does the test see a refit that learns from its own test
days. A cut in the middle of a fold (2019-03-12T17:20) cannot show that and is only a second check."""

import shutil
import sys
import warnings

import numpy as np

import feat
import virtual
from loc import LOC, SITE
from peek import scrambled

warnings.filterwarnings("ignore")
cut = np.datetime64(sys.argv[1], "m")
places = sys.argv[2:]
for k in places:  # a week past the cut is enough
    LOC[k] = (*LOC[k][:3], str(cut.astype("M8[D]") + 7))
tmp = feat.HOME + "/raw/pv/"
shutil.rmtree(tmp, ignore_errors=True)
full = virtual.real


def cols():
    o = []
    for i, k in SITE.items():
        if k in places:
            z = np.load(f"{virtual.FEAT}/{i}.npz")
            o.append((np.full(len(z["t"]), i), z["t"]))
    s, t = (np.concatenate(x) for x in zip(*o, strict=True))
    return s, t, virtual.columns(s, t)


def noisy(k, P):
    n, h, v = full(k, P)
    late = P.days[n].astype("M8[m]") + (h + virtual.H0) * 60 * feat.M + 15 * feat.M > cut
    v = v.copy()
    v[late] = np.random.default_rng(3).uniform(0, 1.5, late.sum())
    return n, h, v


R = []
W = feat.W
for name in ("true", "noise"):
    if name == "noise":
        feat.W = scrambled(cut)
        virtual.real = noisy
    virtual.XD, virtual.VD = tmp + name + "x/", tmp + name + "v/"
    for k in places:
        virtual.extract(k)
    virtual.fit(cap=60000, folds=2)
    R.append(cols())
s, t, a = R[0]
b = R[1][2]
wd = feat.wday(t)
da = wd - feat.D1 + np.timedelta64(17 * 60, "m") <= cut
now = (t - np.timedelta64(75, "m")).astype("M8[h]") + np.timedelta64(15, "m") <= cut
same = np.isclose(a, b, rtol=1e-5, atol=1e-6) | (np.isnan(a) & np.isnan(b))
for j, n, r in ((0, "far", da), (1, "near", now), (2, "eye", now)):
    v = np.isfinite(a[:, j])
    print(n, "before the cut:", int((r & v).sum()), "rows, changed", int((~same[r, j]).sum()), "| after:", int((~r & v).sum()), "changed", int((~same[~r & v, j]).sum()))  # fmt: skip
shutil.rmtree(tmp, ignore_errors=True)
shutil.rmtree(feat.W, ignore_errors=True)
