"""Neural net: all farms in one network with a small vector per farm; learns 19 quantiles of (output / clear-sky light x farm level).
Refit at each fold: starts from the previous fold's weights, so later refits are short.  nn.py KIND NAME key=value"""

import json
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
import optax

from core import CLOUDY, OUT, cost, data, splits, tried

TAU = jnp.arange(0.05, 0.96, 0.05)
DEF = dict(
    w=192,
    depth=3,
    drop=0.15,
    lr=2e-3,
    wd=1e-2,
    ep=10,
    ep2=4,
    bs=1024,
    emb=6,
    seeds=3,
    noise=0.05,
    q=0,
    feats="all",
    lvl=0,  # 1: the farm level is an input instead of a divisor
    full=6,  # every how many refits the net is trained from its start again
)


def init(k, d, ns, o):
    w = int(o["w"])
    ks = jax.random.split(k, 20)

    def W(k, a, b, s=1.0):
        return jax.random.normal(k, (a, b)) * s / np.sqrt(a)

    return dict(
        e=jax.random.normal(ks[0], (ns, int(o["emb"]))) * 0.1,
        i=W(ks[1], d + int(o["emb"]), w),
        ib=jnp.zeros(w),
        h=[
            (W(ks[2 + 2 * j], w, w, 1.4), jnp.zeros(w), W(ks[3 + 2 * j], w, w, 0.3))
            for j in range(int(o["depth"]))
        ],
        o=W(ks[18], w, 19, 0.1),
        ob=jnp.concatenate([jnp.array([0.2]), jnp.full(18, -3.0)]),
        lin=jnp.zeros((d, 1)),
    )


def ln(x):
    return (x - x.mean(-1, keepdims=True)) / (x.std(-1, keepdims=True) + 1e-3)


def net(p, x, s, k, drop):
    h = jnp.concatenate([x, p["e"][s]], 1) @ p["i"] + p["ib"]
    for j, (a, b, c) in enumerate(p["h"]):
        z = jax.nn.gelu(ln(h) @ a + b)
        if k is not None:
            z = z * jax.random.bernoulli(jax.random.fold_in(k, j), 1 - drop, z.shape) / (1 - drop)
        h = h + z @ c
    o = ln(h) @ p["o"] + p["ob"]
    return (
        o[:, :1]
        + x @ p["lin"]
        + jnp.concatenate([jnp.zeros((len(x), 1)), jnp.cumsum(jax.nn.softplus(o[:, 1:]), 1)], 1)
    )


def loss(p, x, s, y, w, k, drop):
    q = net(p, x, s, k, drop)
    e = y[:, None] - q
    l = jnp.maximum(TAU * e, (TAU - 1) * e)
    l = jnp.where(jnp.abs(e) < 0.01, l * 0 + e * e * 25 + 0.0, l)
    return (w[:, None] * l * (1 + 6 * (jnp.arange(19) == 9))).mean()


def fit(p, X, s, y, w, o, ep, lr, seed):
    n = len(y)
    bs = int(o["bs"])
    st = max(int(ep * n / bs), 1)
    sch = optax.cosine_onecycle_schedule(st, lr, 0.1, 10, 100) if st > 50 else lr
    tx = optax.chain(optax.clip_by_global_norm(1.0), optax.adamw(sch, weight_decay=o["wd"]))
    u = tx.init(p)

    @jax.jit
    def step(p, u, x, s, y, w, k):
        k1, k2 = jax.random.split(k)
        x = x + o["noise"] * jax.random.normal(k1, x.shape)
        l, g = jax.value_and_grad(loss)(p, x, s, y, w, k2, o["drop"])
        d, u = tx.update(g, u, p)
        return optax.apply_updates(p, d), u, l

    r = np.random.default_rng(seed)
    ix = np.concatenate([r.permutation(n) for _ in range(int(ep) + 1)])
    K = jax.random.PRNGKey(seed)
    for j in range(st):
        b = ix[j * bs : (j + 1) * bs]
        p, u, l = step(p, u, X[b], s[b], y[b], w[b], jax.random.fold_in(K, j))
    return p


def prep(R, o):
    X = (
        R["X"]
        if o["feats"] == "all"
        else R["X"][:, [i for i, n in enumerate(R["names"]) if not n.startswith("a_")]]
    )
    return X


def run(kind, name, **kw):
    o = {**DEF, **kw}
    R = data(kind)
    X0 = prep(R, o)
    t = time.time()
    den = np.maximum(R["pc"], 0.02) * (0.8 if o["lvl"] else R["G"])
    ids = np.unique(R["site"])
    s = np.searchsorted(ids, R["site"])
    y = np.clip(R["y"] / den, 0, 2.5).astype("f4")
    Q = np.full((len(y), 19), np.nan, "f4")
    P = [None] * int(o["seeds"])
    mu = None
    f0 = jax.jit(lambda p, x, s: net(p, x, s, None, 0.0))
    for f, tr, te in splits(R):
        if mu is None:  # fixed from the first training block, so weights can carry over
            a = X0[tr]
            mu = np.nanmedian(a, 0)
            sd = np.nanstd(a, 0) + 1e-3
            mu, sd = np.nan_to_num(mu), np.nan_to_num(sd, nan=1.0)
            mn = np.flatnonzero(np.isnan(X0).mean(0) > 0.003)

            def Z(i):
                return np.concatenate(
                    [
                        np.clip(np.nan_to_num((X0[i] - mu) / sd), -5, 5),
                        np.isnan(X0[i][:, mn]).astype("f4"),
                    ],
                    1,
                ).astype("f4")

        A = Z(tr)
        w = (den[tr] / den[tr].mean()).astype("f4")
        B = Z(te)
        q = 0
        for e in range(len(P)):
            new = P[e] is None or f % int(o["full"]) == 0
            p = init(jax.random.PRNGKey(e), A.shape[1], len(ids), o) if new else P[e]
            P[e] = p = fit(
                p,
                A,
                s[tr],
                y[tr],
                w,
                o,
                o["ep"] if new or f % int(o["full"]) == 0 else o["ep2"],
                o["lr"] if new or f % int(o["full"]) == 0 else o["lr"] * 0.4,
                e * 100 + f,
            )
            q = q + np.concatenate(
                [
                    np.asarray(f0(p, B[i : i + 20000], s[te][i : i + 20000]))
                    for i in range(0, len(te), 20000)
                ]
            )
        Q[te] = np.clip(q / len(P) * den[te, None], 0, 1.2)
        print(name, f, len(tr), round(time.time() - t), flush=True)
    np.save(f"{OUT}/{kind}_{name}.npy", Q[:, 9])
    np.save(f"{OUT}/{kind}_{name}_q.npy", Q.astype("f2"))
    c = cost(R, Q[:, 9])
    sc = float(np.mean(list(c.values())))
    tried(name, kind, sc, json.dumps(o))
    print(
        kind,
        name,
        "cost",
        round(sc, 4),
        "cloudy",
        round(float(np.mean([v for k, v in c.items() if k in CLOUDY])), 4),
        round(time.time() - t),
        "s",
        flush=True,
    )


if __name__ == "__main__":
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split("=", 1)
        kw[k] = v if k == "feats" else float(v)
    run(sys.argv[1], sys.argv[2], **kw)
