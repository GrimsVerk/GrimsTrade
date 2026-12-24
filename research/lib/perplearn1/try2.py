# ruff: noqa
import sys

sys.path.insert(0, "code")
from mv import *

D = Data()
t = time.time()
P = MV(D, D.names)
P.prepare()
print("prepared", round(time.time() - t), P.P, flush=True)
rows = []
for lam in (0.1, 0.3, 1, 3, 10, 100):
    for kap in (0, 1, 5):
        t = time.time()
        W = cv(P, lam, kap)
        s_ = dict(lam=lam, kap=kap)
        r = score(D, W, "train")
        s_.update(
            cv=r["net"],
            gross=r["gross"],
            turn=r["turn"],
            a=score(D, W, "fit21-22")["net"],
            b=score(D, W, "val23-24")["net"],
        )
        rows.append(s_)
        register(f"lin l={lam} k={kap}", "G1-cv", s_, "train-cv")
    print(lam, time.time() - t, flush=True)
show(rows)
