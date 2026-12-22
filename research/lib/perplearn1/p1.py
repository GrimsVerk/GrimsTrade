# ruff: noqa
from mv import *
from practice import look
import pickle

D = Data()
F = json.load(open("feat/names.json"))
P = MV(D, F, hedge=True)
P.prepare()
b = P.solve(P.folds, 0.3, 2)
pickle.dump(dict(goal=1, feats=F, b=b), open("out/g1.pkl", "wb"))
W = P.policy(b, D.at("2020-09-01") - 200)
print("fit years, in sample", score(D, W, "train")["net"])
look(D, "goal 1 linear", "G1", W)
k = len(F)
print(
    sorted(
        zip((b * P.sd).round(3).tolist(), [f + s for s in ("@1d", "@7d") for f in F]),
        key=lambda x: -abs(x[0]),
    )[:14]
)
