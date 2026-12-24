# ruff: noqa
"""Goal 1 with all inputs, chosen by leave-half-year-out."""

from mv import *

D = Data()
rows = []
for tag, kw in (
    ("lin hedged+met", dict(hedge=True)),
    ("lin hedged+met 3sp", dict(hedge=True, etas=(0.5, 0.1, 0.02))),
):
    P = MV(D, D.names, **kw)
    P.prepare()
    for lam in (0.1, 0.3, 1):
        for kap in (2, 5):
            W = cv(P, lam, kap)
            r = score(D, W, "train")
            q = dict(
                tag=tag,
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
show(rows)
