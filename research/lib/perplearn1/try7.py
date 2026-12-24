# ruff: noqa
"""Trees with all inputs (open interest and long/short ratios included). usage: try7.py H   saves out-of-fold and 2025+ forecasts and the models."""

from rule import *
import pickle

h = int(sys.argv[1])
D = Data()
t = time.time()
M = GB(D, D.names, h)
P = M.cv()
np.save(f"out/m_{h}.tmp.npy", P)
os.replace(f"out/m_{h}.tmp.npy", f"out/m_cv_{h}.npy")
print("cv done", round(time.time() - t), flush=True)
F = M.final()
np.save(f"out/m_fin_{h}.npy", F)
pickle.dump([m.model_to_string() for m in M.ms], open(f"out/m_{h}.pkl", "wb"))
imp = sum(m.feature_importance("gain") for m in M.ms)
print(sorted(zip((imp / imp.sum()).round(3).tolist(), D.names))[::-1][:16])
rows = []
for hg in (0, 1):
    for eta in (0.06, 0.1):
        q = line(D, book(D, z(D, P), eta, hg), set=f"met {h}", hedged=hg, eta=eta)
        rows.append(q)
        register(f"gbdt+met {h} hedged={hg} eta={eta} cap5%", "G3-cv", q, "train-cv")
show(rows)
print(round(time.time() - t))
