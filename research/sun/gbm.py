"""Tree models. gbm.py KIND NAME key=value ...   writes out/KIND_NAME.npy (one causal forecast per row)
form=ratio: learns output / (clear-sky light x farm level), weighted so that the loss is the real miss; form=direct: learns output itself.
scope=pool: all farms in one model; scope=site: one model per farm.   feats=std (site values, area averages, past output) or all."""

import json
import sys
import time

import lightgbm as lgb
import numpy as np

from core import CLOUDY, OUT, cost, data, splits, tried

EXTRA = (
    "h_kN",
    "h_kS",
    "h_kE",
    "h_kW",
    "h_p1",
    "h_p9",
    "h_s15",
    "c_lccB",
    "c_mccB",
    "c_hccB",
    "c_rainB",
    "c_u7",
    "c_v7",
    "i_s15",
)  # ours only in feats=std


def cols(names, feats):
    if feats == "all":
        return list(range(len(names)))
    if feats == "nov":  # everything but the virtual farms
        return [i for i, n in enumerate(names) if n not in ("a_far", "a_near", "a_now")]
    return [i for i, n in enumerate(names) if n not in EXTRA and not n.startswith("a_")]


def fitpred(R, tr, te, o, seed=0):
    X = R["X"]
    c = cols(R["names"], o["feats"])
    s = R["site"]
    den = np.maximum(R["pc"], 0.02) * R["G"]
    P = dict(
        objective=o["obj"],
        alpha=o["alpha"],
        learning_rate=o["lr"],
        num_leaves=int(o["leaves"]),
        min_data_in_leaf=int(o["mind"]),
        feature_fraction=o["ff"],
        bagging_fraction=o["bf"],
        bagging_freq=1,
        lambda_l2=o["l2"],
        verbose=-1,
        num_threads=1,
        max_bin=int(o["bins"]),
        seed=seed,
    )

    def one(a, b, cat):
        XA = X[np.ix_(a, c)]
        XB = X[np.ix_(b, c)]
        if cat:
            XA = np.column_stack([XA, np.searchsorted(ids, s[a])])
            XB = np.column_stack([XB, np.searchsorted(ids, s[b])])
        if o["form"] == "ratio":
            y = R["y"][a] / den[a]
            w = den[a]
        else:
            y = R["y"][a]
            w = None
        y = np.clip(y, 0, 2.5)
        m = lgb.train(
            P,
            lgb.Dataset(
                XA,
                y,
                weight=w,
                categorical_feature=[XA.shape[1] - 1] if cat else [],
                free_raw_data=True,
            ),
            int(o["trees"]),
        )
        p = m.predict(XB)
        return p * den[b] if o["form"] == "ratio" else p

    ids = np.unique(s)
    if o["scope"] == "pool":
        return one(tr, te, True)
    p = np.full(len(te), np.nan)
    for k in np.unique(s[te]):
        a = tr[s[tr] == k]
        b = np.flatnonzero(s[te] == k)
        if len(a) > 800:
            dict(o)
            p[b] = one(a, te[b], False)
    return p


DEF = dict(
    form="ratio",
    scope="pool",
    feats="std",
    obj="l1",
    alpha=0.5,
    lr=0.05,
    leaves=63,
    mind=200,
    ff=0.5,
    bf=0.7,
    l2=1.0,
    trees=400,
    bins=127,
    seeds=1,
    folds="",
)


def run(kind, name, **kw):
    o = {**DEF, **kw}
    R = data(kind)
    p = np.full(len(R["t"]), np.nan, "f4")
    t = time.time()
    F = [int(x) for x in str(o["folds"]).split(",")] if o["folds"] else None
    for f, tr, te in splits(R):
        if F and f not in F:
            continue
        if len(tr) > int(o.get("cap", 10**9)):
            tr = np.random.default_rng(f).choice(tr, int(o["cap"]), replace=False)
        p[te] = np.clip(
            np.mean([fitpred(R, tr, te, o, seed=s) for s in range(int(o["seeds"]))], 0), 0, 1.2
        )
    np.save(f"{OUT}/{kind}_{name}.npy", p)
    c = cost(R, p)
    s = float(np.mean(list(c.values())))
    cl = float(np.mean([v for k, v in c.items() if k in CLOUDY]))
    tried(name, kind, s, json.dumps(o))
    print(
        kind,
        name,
        "cost",
        round(s, 4),
        "cloudy",
        round(cl, 4),
        round(time.time() - t),
        "s",
        flush=True,
    )
    return s


if __name__ == "__main__":
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split("=", 1)
        kw[k] = v if k in ("form", "scope", "feats", "obj", "folds") else float(v)
    run(sys.argv[1], sys.argv[2], **kw)
