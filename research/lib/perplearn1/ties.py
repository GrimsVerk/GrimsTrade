# ruff: noqa
from ev import *
from scipy.stats import rankdata

D = Data()
fu = np.load("panel/fu.npy", mmap_mode="r")
al = json.load(open("panel/sym.json"))
k = [al.index(s) for s in D.sym]
g = np.load("feat2/g.npy")
c = np.cumsum(np.asarray(fu[k], "f8"), 1)
f7 = np.round((c[:, g] - np.where(g >= 168, c[:, np.maximum(g - 168, 0)], 0)).T, 9)
x = np.where(D.ok, f7[D.row, D.idx], np.nan)
r = np.zeros_like(x)
for i in range(D.G):
    o = D.ok[i]
    if o.sum() >= 20:
        r[i, o] = (rankdata(x[i, o]) - 0.5) / o.sum() - 0.5
iv = 1 / np.maximum(D.slot(D.vol), 0.002)
B = mix(D, True)
B["fu7"] = smooth(D.full(sides(-r * iv)), 4)
W = sum(B.values()) / 3
np.save("out/W_mix_ties.npy", W)
M = mix(D)
for p in ("train", "practice", "p-10m", "p-13m"):
    print(
        p,
        "as built",
        round(score(D, M, p)["net"], 3),
        "ties shared",
        round(score(D, W, p)["net"], 3),
    )
