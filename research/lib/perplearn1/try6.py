# ruff: noqa
from rule import *

D = Data()
P = {h: z(D, np.load(f"out/gbcv_{h}.npy")) for h in (4, 12, 28)}
rows = []
for nm, F in (("4", P[4]), ("4+12", P[4] + P[12]), ("4+12+28", P[4] + P[12] + P[28])):
    for hg in (0, 1):
        for eta in (0.06, 0.1):
            q = line(D, book(D, F, eta, hg), set=nm, hedged=hg, eta=eta)
            rows.append(q)
            register(f"gbdt {nm} hedged={hg} eta={eta} cap5%", "G3-cv", q, "train-cv")
show(rows)
