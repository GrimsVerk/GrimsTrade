# ruff: noqa
"""Everything the page and the record quote, from the saved positions. No new policy is scored."""

from practice import *
from robust_once import once

D = Data()
M = mix(D)
W = {
    "mix": M,
    "goal1": np.load("out/W_goal_1_linear.npy"),
    "goal2": np.load("out/W_goal_2_trading_rule.npy"),
    "goal3": np.load("out/W_goal_3_trees.npy"),
}
a, b = D.at("2025-01-01"), min(D.at("2026-12-01"), D.G)
o = {}
rows = []
for k, w in W.items():
    g, f, c, t = pnl(D, w, a, b)
    base = dict(price=daily(g), fund=daily(f), turn=daily(t))
    g2, f2, c2, _ = pnl(D, w, a, b, D.creal)
    r = dict(
        name=k,
        **{
            f"c{x}": sharpe(base["price"] + base["fund"] - base["turn"] * x / 1e4)
            for x in (0, 3, 5, 10, 20)
        },
        measured=sharpe(daily(g2 + f2 - c2)),
    )
    n = daily(g + f - c)
    r.update(se=se(n), **({} if k == "mix" else {f"vs_{q}": v for q, v in paired(D, w, M).items()}))
    rows.append(r)
    o[k] = dict(
        price=[round(1e4 * float(x), 2) for x in base["price"]],
        fund=[round(1e4 * float(x), 2) for x in base["fund"]],
        turn=[round(float(x), 3) for x in base["turn"]],
    )
show(rows)
o["start"] = str(D.dt[a].date())
o["fade"] = json.load(open("out/fade.json"))
json.dump(o, open("site/data.json", "w"), separators=(",", ":"))
json.dump(rows, open("out/summary.json", "w"), default=float)
print(os.path.getsize("site/data.json"))
i = b - 1
w = once(D, M, 2)[i]
