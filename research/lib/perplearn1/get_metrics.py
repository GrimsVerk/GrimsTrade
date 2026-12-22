# ruff: noqa
"""Daily 5-minute metrics files -> hourly last values per symbol, raw files not kept. Stops at 2026-11-30.
usage: get_metrics.py UNI.json OUTDIR"""

import io, json, os, sys, time, zipfile, numpy as np
from concurrent.futures import ThreadPoolExecutor
from net import ls, get, WEB

U = json.load(open(sys.argv[1]))
O = sys.argv[2]
os.makedirs(O, exist_ok=True)
LAST = "2026-11-30"
t0 = np.datetime64("2019-12-01T00:00:00")
T = 61368


def one(k):
    b = get(WEB + k)
    if b is None:
        return None
    z = zipfile.ZipFile(io.BytesIO(b))
    L = z.read(z.namelist()[0]).decode().strip().split("\n")
    if L[0][:1] == "c":
        L = L[1:]
    d = {}
    for r in L:  # keep the last stamp of each hour; a stamp of exactly h:00 belongs to the bar that closed then
        x = r.split(",")
        if len(x) >= 8:
            d[x[0]] = x[2:8]
    out = {}
    for s in sorted(d):
        i = int((np.datetime64(s.replace(" ", "T")) - t0) / np.timedelta64(1, "s"))
        out[(i - 1) // 3600] = d[s]
    return out


F = lambda s: float(s) if s not in ("", '""', "null") else np.nan


def sym(s, ex):
    f = f"{O}/{s}.npy"
    if os.path.exists(f):
        return 0
    p = f"data/futures/um/daily/metrics/{s}/"
    K = [k for k in ls(p) if k.endswith(".zip") and k[-14:-4] <= LAST]
    A = np.full((6, T), np.nan, "f4")
    for o in ex.map(one, K):
        for i, v in (o or {}).items():
            if 0 <= i < T:
                A[:, i] = [F(x.strip('"')) for x in v]
    np.save(f + ".tmp.npy", A)
    os.replace(f + ".tmp.npy", f)
    return len(K)


t = time.time()
n = 0
with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 24) as ex:
    for j, s in enumerate(U):
        n += sym(s, ex)
        if j % 20 == 0:
            print(j, len(U), "files", n, round(time.time() - t), flush=True)
print("done", n, time.time() - t)
