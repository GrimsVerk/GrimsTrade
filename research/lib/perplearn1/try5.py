# ruff: noqa
import sys

sys.path.insert(0, "code")
from gb import *

D = Data()
iv = 1 / np.maximum(D.slot(D.vol), 0.002)
P = {h: np.load(f"out/gbcv_{h}.npy") for h in (4, 12, 28)}
rows = []
z = {h: p / (p.std(1, keepdims=True) + 1e-9) for h, p in P.items()}
raw = {h: p for h, p in P.items()}
sets = {"z4+z12": z[4] + z[12], "z4+z12+z28": z[4] + z[12] + z[28], "raw4": raw[4], "z4": z[4]}


def run(nm, A, eta, cost_adj=0.0):
    W = ema(D, A * iv, eta)
    r = score(D, W, "train")
    q = dict(
        set=nm,
        eta=eta,
        cv=r["net"],
        gross=r["gross"],
        turn=r["turn"],
        yr=r["yr"],
        vol=r["vol"],
        dd=r["dd"],
        a=score(D, W, "fit21-22")["net"],
        b=score(D, W, "val23-24")["net"],
    )
    rows.append(q)
    register(f"gbdt {nm} eta={eta}", "G3-cv", q, "train-cv")
    return W


for nm, A in sets.items():
    for eta in (0.06, 0.1, 0.15):
        run(nm, A, eta)
show(rows)
