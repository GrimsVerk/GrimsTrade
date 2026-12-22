# ruff: noqa
"""Monthly hourly premium index -> per-symbol close and mean of open/high/low/close. usage: get_premium.py UNI.json OUTDIR"""

import io, json, os, sys, time, zipfile, numpy as np
from concurrent.futures import ThreadPoolExecutor
from net import ls, get, WEB

U = json.load(open(sys.argv[1]))
O = sys.argv[2]
os.makedirs(O, exist_ok=True)
T = 61368
t0 = 1575158400


def one(k):
    b = get(WEB + k)
    if b is None:
        return []
    z = zipfile.ZipFile(io.BytesIO(b))
    L = z.read(z.namelist()[0]).decode().strip().split("\n")
    return [[float(y) for y in r.split(",")[:5]] for r in L if r[:1].isdigit()]


def sym(s):
    f = f"{O}/{s}.npy"
    if os.path.exists(f):
        return 0
    p = f"data/futures/um/monthly/premiumIndexKlines/{s}/1h/"
    K = [k for k in ls(p) if k.endswith(".zip") and k[-11:-4] <= "2026-11"]
    A = np.full((2, T), np.nan, "f4")
    for k in K:
        for r in one(k):
            i = int((r[0] / (1e6 if r[0] > 1e14 else 1e3) - t0) // 3600)
            if 0 <= i < T:
                A[0, i] = r[4]
                A[1, i] = sum(r[1:]) / 4
    np.save(f, A)
    return len(K)


t = time.time()
n = 0
with ThreadPoolExecutor(12) as ex:
    for j, m in enumerate(ex.map(sym, U)):
        n += m
        if j % 100 == 0:
            print(j, len(U), "files", n, round(time.time() - t), flush=True)
print("done", n, time.time() - t)
