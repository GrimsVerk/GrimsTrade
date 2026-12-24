# ruff: noqa
"""Each ranked feature as its own book, held 1 or 7 days: training years only."""

import sys

sys.path.insert(0, "code")
from ev import *

D = Data()
iv = 1 / np.maximum(D.slot(D.vol), 0.002)
a, b = D.at("2020-09-01"), D.at("2025-01-01")
rows = []
RG = {}
yrs = [
    ("21", "2020-09-01", "2022-01-01"),
    ("22", "2022-01-01", "2023-01-01"),
    ("23", "2023-01-01", "2024-01-01"),
    ("24", "2024-01-01", "2025-01-01"),
]
for k in D.names:
    B0 = D.full(sides(D.feat(k) * iv))
    r = dict(sig=k)
    for H in (4, 28):
        W = smooth(B0, H)
        g, f, c, tr = pnl(D, W, a, b)
        d = daily(g + f)
        RG[k + f"@{H}"] = np.stack([d, daily(c)])
        r[f"g{H}"] = sharpe(d)
        r[f"turn{H}"] = daily(tr).mean()
        s_ = np.sign(d.mean())
        r[f"n{H}"] = sharpe(s_ * d - daily(c))
        if H == 28:
            r["px"] = daily(g).mean() * 365
            r["fund"] = daily(f).mean() * 365
        dd = pd.to_datetime(D.tg[a : a + len(d) * 4 : 4], unit="s")
        for y, s0, s1 in yrs:
            r[f"{H}:{y}"] = sharpe(d[(dd >= s0) & (dd < s1)])
    rows.append(r)
np.savez("out/screen.npz", **RG)
show(rows)
