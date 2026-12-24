# ruff: noqa
from g2 import *
from practice import look
import pickle

kind = sys.argv[1]
D = Data()
a = D.at("2025-01-01")
Z = []
for h in (4, 12):
    P = np.load(f"out/m_cv_{h}.npy")
    F = np.load(f"out/m_fin_{h}.npy")
    P[a - 120 :] = F[a - 120 :]
    Z.append(z(D, P))
X = np.stack(
    Z + [-3 * D.feat("fu7"), 3 * D.feat("tb1"), 3 * D.feat("m30"), D.feat("liq"), D.feat("vol7")], 2
)
st = np.array([1, 1, 0.2, 0.2, 0.2, 0, 0], "f4")
w = 0
P = Policy(
    D,
    D.names,
    X=X,
    seed=0,
    kind=kind,
    sign=st,
    wd=1.0,
    eta0=0.1,
    steps=400,
    lr=0.01,
    beta0=True,
    hid=8,
)
P.fit([(D.at("2020-09-01"), a - 8)])
pickle.dump(P.p, open("out/g2.pkl", "wb"))
print("rate", 1 / (1 + np.exp(-P.p["eta"])))
look(D, "goal 2 trading rule", "G2", P.weights())
