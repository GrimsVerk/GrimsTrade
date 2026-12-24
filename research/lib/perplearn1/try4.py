# ruff: noqa
import sys

sys.path.insert(0, "code")
from mv import *

D = Data()
rows = []


def go(tag, P, grid):
    t = time.time()
    P.prepare()
    for lam, kap in grid:
        W = cv(P, lam, kap)
        r = score(D, W, "train")
        q = dict(
            tag=tag,
            P=P.P,
            lam=lam,
            kap=kap,
            cv=r["net"],
            gross=r["gross"],
            turn=r["turn"],
            a=score(D, W, "fit21-22")["net"],
            b=score(D, W, "val23-24")["net"],
        )
        rows.append(q)
        register(f"{tag} l={lam} k={kap}", "G1-cv", q, "train-cv")
    print(tag, round(time.time() - t), flush=True)
    show(rows[-len(grid) :])


g = [(l, k) for l in (0.3, 3) for k in (2, 5, 15)]
go("lin", MV(D, D.names), g)
go("lin 3 speeds", MV(D, D.names, etas=(0.5, 0.1, 0.02)), g)
go("lin hedged", MV(D, D.names, hedge=True), g)
go("nonlin 200", MV(D, D.names, nl=200), [(l, k) for l in (1, 10, 100) for k in (2, 5, 15)])
