# ruff: noqa
"""How each policy did half year by half year. Fit years: scores from models that never saw that half year. Also the correction for the number of tries."""

from rule import *
import mv
from scipy.stats import norm as N01

D = Data()
a = D.at("2025-01-01")
M = mix(D)
G3 = book(D, z(D, np.load("out/m_cv_4.npy")), 0.15, 1)
G3[a:] = np.load("out/W_goal_3_trees.npy")[a:]
f1 = "out/W1cv.npy"
if not os.path.exists(f1):
    P = mv.MV(D, json.load(open("feat/names.json")), hedge=True)
    P.prepare()
    np.save(f1, mv.cv(P, 0.3, 2))
G1 = np.load(f1)
G1[a:] = np.load("out/W_goal_1_linear.npy")[a:]
W = {"mix": M, "goal1": G1, "goal3": G3}
P4 = np.load("out/m_cv_4.npy")
P4[a - 120 :] = np.where(
    np.arange(a - 120, D.G)[:, None] >= a, np.load("out/m_fin_4.npy")[a - 120 :], P4[a - 120 :]
)
Y = np.where(D.ok, D.slot(fwd(D, 4)) / np.maximum(D.slot(D.vol), 0.002), 0)
ed = pd.date_range("2021-01-01", "2026-12-01", freq="6MS")
rows = []
for s, e in zip(ed, list(ed[1:]) + [pd.Timestamp("2026-12-01")]):
    if s >= e:
        continue
    i, j = D.at(s), min(D.at(e), D.G - 5)
    r = dict(half=f"{s.year}-{1 if s.month < 7 else 2}")
    ic = [
        np.corrcoef(P4[g][D.ok[g]], np.clip(Y[g][D.ok[g]], -25, 25))[0, 1] for g in range(i, j, 4)
    ]
    r["link"] = np.nanmean(ic)
    for k, w in W.items():
        g, f, c, t = pnl(D, w, i, j)
        r[k] = sharpe(daily(g + f - c))
        r[k + "_ret"] = float(daily(g + f - c).sum())
    rows.append(r)
show(rows)
json.dump(rows, open("out/fade.json", "w"), default=float)
T = [json.loads(l) for l in open("out/tries.jsonl")]
print("rows", len(T), pd.Series([t["kind"] + " " + t["goal"] for t in T]).value_counts().to_dict())
n = 3
m = N01.ppf(1 - 1 / n) * (1 - 0.5772) + 0.5772 * N01.ppf(1 - 1 / (n * np.e))
print("allowance for the best of 3 looks, in standard errors", round(m, 2))
