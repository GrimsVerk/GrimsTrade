# ruff: noqa
from rule import *
from practice import look

D = Data()
a = D.at("2025-01-01")
P = np.load("out/m_cv_4.npy")
F = np.load("out/m_fin_4.npy")
P[a - 120 :] = F[a - 120 :]
look(D, "goal 3 trees", "G3", book(D, z(D, P), 0.15, 1))
y = D.slot(fwd(D, 4))
ic = []
for g in range(a, D.G - 5, 4):
    k = D.ok[g]
    q = y[g][k] / D.slot(D.vol)[g][k] if False else None
Y = np.where(D.ok, y / np.maximum(D.slot(D.vol), 0.002), 0)
for nm, s, e in (
    ("fit years, left out", D.at("2020-09-01"), a),
    ("2023-24, left out", D.at("2023-01-01"), a),
    ("practice", a, D.G - 5),
):
    ic = [
        np.corrcoef(P[g][D.ok[g]], np.clip(Y[g][D.ok[g]], -25, 25))[0, 1]
        for g in range(s, e, 4)
        if D.ok[g].sum() > 30
    ]
    print(
        nm,
        "link of forecast with profit per risk",
        round(np.mean(ic), 4),
        "t",
        round(np.mean(ic) / np.std(ic) * len(ic) ** 0.5, 1),
    )
