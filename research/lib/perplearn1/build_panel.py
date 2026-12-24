# ruff: noqa
"""Raw zips -> memmapped hourly panel (float32, T x N). Never accepts a bar on or after END.
usage: build_panel.py RAWDIR OUTDIR"""

import collections, io, json, os, re, sys, time, zipfile
import numpy as np, pandas as pd

D, O = sys.argv[1], sys.argv[2]
START, END = pd.Timestamp("2019-12-01", tz="UTC"), pd.Timestamp("2026-12-01", tz="UTC")
t0 = int(START.timestamp())
T = int((END - START).total_seconds()) // 3600
G = collections.defaultdict(lambda: ([], []))
for f in sorted(os.listdir(D)):
    m = re.match(r"(.+?)-1h-(\d{4}-\d\d)", f)
    if m:
        G[m.group(1)][0].append(f)
        continue
    m = re.match(r"(.+?)-fundingRate-(\d{4}-\d\d)", f)
    if m:
        G[m.group(1)][1].append(f)
sym = sorted(s for s, (a, b) in G.items() if a)
N = len(sym)
os.makedirs(O, exist_ok=True)
json.dump(sym, open(O + "/sym.json", "w"))
fields = dict(o=1, h=2, l=3, c=4, v=7, n=8, tb=10)
M = {
    k: np.lib.format.open_memmap(f"{O}/{k}.npy", "w+", "f4", (N, T)) for k in list(fields) + ["fu"]
}
fi = np.lib.format.open_memmap(
    f"{O}/fi.npy", "w+", "i1", (N, T)
)  # funding interval hours, at the paid bar


def rd(f, names):
    z = zipfile.ZipFile(D + "/" + f)
    b = z.read(z.namelist()[0])
    h = 0 if b[:1].isalpha() else None
    return pd.read_csv(io.BytesIO(b), header=h, usecols=names).to_numpy(float)


def ix(t, shift=0):
    return ((np.where(t > 1e14, t / 1e6, t / 1e3) + shift - t0) // 3600).astype(int)


bad = []
dup = 0
tt = time.time()
for j, s in enumerate(sym):
    A = {k: np.full(T, np.nan, "f4") for k in "ohlc"} | {
        k: np.zeros(T, "f4") for k in ("v", "n", "tb", "fu")
    }
    for f in G[s][0]:
        try:
            x = rd(f, [0, 1, 2, 3, 4, 7, 8, 10])
        except Exception as e:
            bad.append((f, str(e)))
            continue
        i = ix(x[:, 0])
        ok = (i >= 0) & (i < T) & (x[:, 5] > 0)
        dup += len(i) - len(np.unique(i))
        for c, k in enumerate(["o", "h", "l", "c", "v", "n", "tb"], 1):
            A[k][i[ok]] = x[ok, c]
    for f in G[s][1]:
        try:
            x = rd(f, [0, 1, 2])
        except Exception as e:
            bad.append((f, str(e)))
            continue
        i = ix(x[:, 0], 60) - 1
        ok = (i >= 0) & (i < T)  # paid at the end of bar i
        np.add.at(A["fu"], i[ok], x[ok, 2])
        fi[j, i[ok]] = x[ok, 1]
    for k in A:
        M[k][j] = A[k]
    if j % 100 == 0:
        print(j, N, round(time.time() - tt), flush=True)
np.save(O + "/t.npy", t0 + 3600 * np.arange(T))
print("symbols", N, "bad files", len(bad), bad[:5], "duplicate bars", dup, "secs", time.time() - tt)
