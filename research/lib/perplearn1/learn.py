# ruff: noqa
"""Policies trained directly on yearly return for risk after fees, spread and funding, by differentiating through the account.
State carried between decisions: the weight held in every contract, so the policy learns when a trade is worth its cost."""

import sys, time, json, numpy as np, jax, jax.numpy as jnp, optax

sys.path.insert(0, "code")
from ev import *


class Policy:
    def __init__(
        s,
        D,
        feats,
        kind="lin",
        hid=32,
        beta0=False,
        resid=None,
        wd=1e-3,
        lr=3e-3,
        steps=1500,
        L=112,
        B=8,
        drop=0.0,
        gamma=0.0,
        seed=0,
        cost=1e-3,
        eta0=0.1,
        turnpen=0.0,
        tail=0.0,
        mkt=None,
        costs=None,
        sign=None,
        X=None,
        inert=0.0,
    ):
        s.__dict__.update({k: v for k, v in locals().items() if k not in ("s", "D")})
        s.D = D
        X = np.nan_to_num(np.stack([D.feat(k) for k in feats], 2)) if X is None else X
        if mkt is not None:
            X = np.concatenate(
                [X] + [X * m[:, None, None] for m in mkt.T], 2
            )  # state-dependent weights
        s.X = X
        s.F = X.shape[2]
        s.iv = (1 / np.maximum(D.slot(D.vol), 0.002)).astype("f4") * D.ok
        s.bt = np.where(D.ok, np.clip(D.slot(D.beta), 0, 3), 0).astype("f4")
        s.idx = np.where(D.ok, D.S, D.N)
        pad = lambda x: np.concatenate([x, np.zeros((D.G, 1), "f4")], 1).astype("f4")
        s.rr = pad(D.r)
        s.ff = pad(D.f)
        s.cc = pad(np.full_like(D.r, cost) if costs is None else costs)
        s.base = None if resid is None else pad(resid)

    def init(s, key):
        k1, k2, k3 = jax.random.split(key, 3)
        p = dict(eta=jnp.array(np.log(s.eta0 / (1 - s.eta0)), "float32"))
        if s.kind == "lin":
            p["b"] = (
                jnp.asarray(s.sign, "float32")
                if s.sign is not None
                else 0.01 * jax.random.normal(k1, (s.F,))
            )
        else:
            p.update(
                W1=jax.random.normal(k1, (s.F, s.hid)) / s.F**0.5,
                b1=jnp.zeros(s.hid),
                W2=0.1 * jax.random.normal(k2, (s.hid, 1)) / s.hid**0.5,
                b=0.01 * jax.random.normal(k3, (s.F,)),
            )
        if s.resid is not None:
            p["mix"] = jnp.array(0.0, "float32")
        return p

    def target(s, p, X, iv, bt, ok, key=None):
        sc = X @ p["b"]
        if s.kind == "mlp":
            h = jnp.tanh(X @ p["W1"] + p["b1"])
            if key is not None and s.drop > 0:
                h = h * jax.random.bernoulli(key, 1 - s.drop, h.shape) / (1 - s.drop)
            sc = sc + (h @ p["W2"])[..., 0]
        n = jnp.maximum(ok.sum(-1, keepdims=True), 1)
        sc = (sc - (sc * ok).sum(-1, keepdims=True) / n) * ok
        a = sc * iv
        if s.beta0:  # remove dollar and beta exposure with the least change in risk units
            q = 1 / jnp.maximum(iv, 1e-6) ** 2
            h = ok / jnp.maximum(q, 1e-9)
            A11 = h.sum(-1)
            A12 = (h * bt).sum(-1)
            A22 = (h * bt * bt).sum(-1)
            y1 = a.sum(-1)
            y2 = (a * bt).sum(-1)
            det = A11 * A22 - A12**2 + 1e-9
            l1 = (A22 * y1 - A12 * y2) / det
            l2 = (A11 * y2 - A12 * y1) / det
            a = a - h * (l1[..., None] + l2[..., None] * bt)
            return a / (jnp.abs(a).sum(-1, keepdims=True) + 1e-9)
        up = jnp.maximum(a, 0)
        dn = jnp.maximum(-a, 0)
        return 0.5 * up / (up.sum(-1, keepdims=True) + 1e-9) - 0.5 * dn / (
            dn.sum(-1, keepdims=True) + 1e-9
        )

    def roll(s, p, X, iv, bt, idx, r, f, c, base, w0, key=None):
        ok = (idx < s.D.N).astype("float32")
        a = s.target(p, X, iv, bt, ok, key)
        eta = jax.nn.sigmoid(p["eta"])

        def step(w, z):
            a, idx, r, f, c, bs = z
            t = jnp.zeros(s.D.N + 1).at[idx].add(a)
            held = jnp.zeros(s.D.N + 1).at[idx].set(1.0).at[s.D.N].set(0.0)
            new = (w + eta * (t - w)) * held
            up = jnp.maximum(new, 0)
            dn = jnp.maximum(-new, 0)
            g = jnp.abs(new).sum()
            m = jnp.minimum(up.sum(), dn.sum())
            new = up * m / (up.sum() + 1e-9) - dn * m / (dn.sum() + 1e-9)
            return new, new

        _, W = jax.lax.scan(step, w0, (a, idx, r, f, c, r if base is None else base))
        T = W
        if s.resid is not None:
            lam = jax.nn.sigmoid(p["mix"])
            T = (1 - lam) * base + lam * W
        prev = jnp.concatenate([(w0 if s.resid is None else base[0])[None], T[:-1]])
        rp = jnp.concatenate([jnp.zeros((1, s.D.N + 1)), r[:-1]])
        tr = jnp.abs(T - prev * (1 + rp))
        return (T * (r - f)).sum(1), (tr * c).sum(1), tr.sum(1), T, W[-1]

    def fit(s, segs, val=None, every=250, log=False):
        L, B = s.L, s.B
        key = jax.random.PRNGKey(s.seed)
        p = s.init(key)
        sch = optax.cosine_decay_schedule(s.lr, s.steps)
        opt = optax.adam(sch)
        st = opt.init(p)
        warm = 28

        def loss(p, batch, key):
            def one(*z):
                *z, k = z
                return s.roll(
                    p,
                    *z[:7],
                    z[7] if s.resid is not None else None,
                    jnp.zeros(s.D.N + 1),
                    k if s.drop > 0 else None,
                )[:3]

            g, k, tr = jax.vmap(one)(*batch, jax.random.split(key, B))
            n = (g - k)[:, warm:]
            d = n.reshape(-1, 4).sum(1)
            m, sd = d.mean(), jnp.sqrt(d.var() + 1e-10)
            sh = m / sd * 365**0.5
            if s.tail > 0:
                e = (g - k)[:, warm:].reshape(B, -1, 4).sum(2)
                sh = (
                    sh - s.tail * jax.nn.softplus(-(e.mean(1) / (sd + 1e-9)) * 365**0.5).mean()
                )  # weak periods weigh more
            reg = s.wd * (
                sum((v**2).sum() for q, v in p.items() if q not in ("eta", "mix"))
                if s.sign is None
                else ((p["b"] - jnp.asarray(s.sign)) ** 2).sum()
                + sum((v**2).sum() for q, v in p.items() if q in ("W1", "W2"))
            )
            return -sh + reg + s.turnpen * tr[:, warm:].mean(), sh

        @jax.jit
        def upd(p, st, batch, key):
            (l, sh), gr = jax.value_and_grad(loss, has_aux=True)(p, batch, key)
            u, st = opt.update(gr, st)
            return optax.apply_updates(p, u), st, sh

        rng = np.random.default_rng(s.seed)
        base = s.base if s.base is not None else s.rr[:, :1]
        best = None
        hist = []
        for i in range(s.steps):
            sg = [z for z in segs if z[1] - z[0] > L]
            wt = np.array([z[1] - z[0] - L for z in sg], float)
            o = np.array(
                [
                    rng.integers(z[0], z[1] - L)
                    for z in (sg[j] for j in rng.choice(len(sg), B, p=wt / wt.sum()))
                ]
            )[:, None] + np.arange(L)
            key, k = jax.random.split(key)
            p, st, sh = upd(
                p,
                st,
                tuple(jnp.asarray(z[o]) for z in (s.X, s.iv, s.bt, s.idx, s.rr, s.ff, s.cc, base)),
                k,
            )
            hist.append(float(sh))
            if log and (i + 1) % every == 0:
                print(
                    i + 1,
                    "train batch sharpe",
                    round(np.mean(hist[-every:]), 2),
                    "eta",
                    round(float(jax.nn.sigmoid(p["eta"])), 3),
                    {
                        k: round(v["net"], 2)
                        for k, v in ((q, score(s.D, s.weights(p), q)) for q in (val or []))
                    },
                    flush=True,
                )
        s.p = jax.tree.map(np.asarray, p)
        return s.p

    def weights(s, p=None):
        p = s.p if p is None else p
        f = jax.jit(lambda z, w0: s.roll(p, *z[:7], z[7] if s.resid is not None else None, w0)[3:])
        w = jnp.zeros(s.D.N + 1)
        out = []
        base = s.base if s.base is not None else s.rr[:, :1]
        C = 512
        for i in range(0, s.D.G, C):
            z = tuple(x[i : i + C] for x in (s.X, s.iv, s.bt, s.idx, s.rr, s.ff, s.cc, base))
            T, w = f(tuple(map(jnp.asarray, z)), w)
            out.append(np.asarray(T)[:, :-1])
        return np.concatenate(out)
