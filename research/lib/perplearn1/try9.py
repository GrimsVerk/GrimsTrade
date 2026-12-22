# ruff: noqa
from rule import *

D = Data()
P = {h: z(D, np.load(f"out/m_cv_{h}.npy")) for h in (4, 12)}
rows = []
for eta in (0.06, 0.1, 0.15):
    q = line(D, book(D, P[4] + P[12], eta, 1), set="met 4+12", hedged=1, eta=eta)
    rows.append(q)
    register(f"gbdt+met 4+12 hedged=1 eta={eta} cap5%", "G3-cv", q, "train-cv")
q = line(D, book(D, P[4], 0.15, 1), set="met 4", hedged=1, eta=0.15)
rows.append(q)
register("gbdt+met 4 hedged=1 eta=.15 cap5%", "G3-cv", q, "train-cv")
show(rows)
