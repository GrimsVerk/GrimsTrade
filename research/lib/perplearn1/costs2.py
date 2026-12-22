# ruff: noqa
"""Cost per unit traded from true quotes (May 2023 to March 2024), and how to carry it to other years with the volume-only fit."""

from ev import *

x = pd.read_parquet("out/quotes.parquet")
x["taker"] = 5 + x.hs
x["restc"] = np.where(x.filled == 1, 2, 5) + x.rest
x["rk"] = pd.cut(x["rank"], [0, 25, 75, 150], labels=["5-25", "26-75", "76-150"])
x["all"] = "all"
x["cd"] = x.sym + x.day
w = lambda s: s.clip(s.quantile(0.002), s.quantile(0.998)).mean()


def se(q, c):
    m = q.groupby("cd")[c].mean()
    return m.std() / len(m) ** 0.5


for k in ("rk", "all"):
    g = x.groupby(k, observed=True)
    print(
        pd.DataFrame(
            dict(
                days=g.cd.nunique(),
                adv=g.adv.median() / 1e6,
                hs_mean=g.hs.mean(),
                hs_med=g.hs.median(),
                hs_trades=g.hs_trades.mean(),
                tick_half=g.tick.median() / 2,
                taker=g.taker.mean(),
                taker_se=g.apply(lambda q: se(q, "taker")),
                filled=g.filled.mean(),
                minutes=g.minute.median(),
                rest_px=g.rest.apply(w),
                rest=g.restc.apply(w),
                rest_se=g.apply(lambda q: se(q, "restc")),
            )
        )
        .round(2)
        .to_string()
    )
z = x.groupby("cd").agg(hs=("hs", "mean"), adv=("adv", "first"), ht=("hs_trades", "first"))
A = np.stack([np.ones(len(z)), np.log(z.adv)], 1)
y = np.log(z.hs)
b, *_ = np.linalg.lstsq(A, y, rcond=None)
r = y - A @ b
print(
    "log half-spread = %.2f %+.3f log(volume)" % tuple(b),
    "sd",
    round(r.std(), 2),
    "| trades-only estimate vs true: corr",
    round(np.corrcoef(z.hs, z.ht)[0, 1], 3),
    "ratio",
    round((z.ht / z.hs).median(), 3),
)
D = Data()
hs = np.exp(b[0] + b[1] * np.log(np.maximum(D.adv, 1e5)) + r.var() / 2)
c = (5 + np.clip(hs, 0.05, 30)) * 1e-4
np.save("feat2/cost.npy", c.astype("f4"))
s = D.slot(c)
print(
    "taker cost over the list, bp",
    (1e4 * s.sum(1) / np.maximum(D.ok.sum(1), 1))[
        [
            D.at(q)
            for q in (
                "2021-01-01",
                "2023-01-01",
                "2024-01-01",
                "2025-01-01",
                "2026-01-01",
                "2026-11-01",
            )
        ]
    ].round(2),
)
M = mix(D)
for p in ("train", "practice"):
    print(
        "mix",
        p,
        "at 10 bp",
        round(score(D, M, p)["net"], 3),
        "at measured taker cost",
        round(score(D, M, p, c)["net"], 3),
    )
