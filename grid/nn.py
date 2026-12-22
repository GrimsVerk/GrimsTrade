"""A second, different learner: a small mixing net over the day, same inputs, same rules.

    python grid/nn.py --zs c3s-base --name nn1 [--dev]

One sample is one station-day (96 quarter-hours). The net corrects the zero-shot quantiles, starts at
"no correction", is trained on the metric itself, and is continued every `--every` days on outcomes
known by then. Standardising constants come from the same past rows.
"""

from __future__ import annotations

import argparse
import time

import jax
import jax.numpy as jnp
import numpy as np
import optax
import pandas as pd

from gridlib import DATA, QS, QW, dev_keys, log_try, provider
from stack import lean as lean_quantiles
from stack import load_tables, save_run, score_frame
from train import WIDE, features, ns

TAU, QWJ = jnp.array(QS), jnp.array(QW)


def init(key, f, st, width):
    ks = iter(jax.random.split(key, 40))

    def dense(a, b, scale=1.0):
        return {"w": jax.random.normal(next(ks), (a, b)) * scale / np.sqrt(a), "b": jnp.zeros(b)}

    p = {"in": dense(4 * f + 8, width), "emb": 0.1 * jax.random.normal(next(ks), (st, 8))}
    p["blocks"] = [
        {
            "t1": dense(24, 48),
            "t2": dense(48, 24, 0.1),
            "c1": dense(width, 2 * width),
            "c2": dense(2 * width, width, 0.1),
        }
        for _ in range(3)
    ]
    p["out"] = dense(width, 4 * len(QS), 0.0)
    return p


def dn(p, x):
    return x @ p["w"] + p["b"]


def norm(x):
    return (x - x.mean(-1, keepdims=True)) / jnp.sqrt(x.var(-1, keepdims=True) + 1e-5)


def net(p, x, s, key, drop):
    """24 hourly tokens of four quarter-hours each; layers mix hours, then channels."""
    n = x.shape[0]
    e = jnp.broadcast_to(p["emb"][s][:, None, :], (n, 24, 8))
    h = dn(p["in"], jnp.concatenate([x.reshape(n, 24, -1), e], -1))

    def keep(u, key):
        if key is None:
            return u, None
        key, k = jax.random.split(key)
        return u * jax.random.bernoulli(k, 1 - drop, (n, 1, u.shape[-1])) / (1 - drop), key

    for b in p["blocks"]:
        u = dn(b["t2"], jax.nn.gelu(dn(b["t1"], norm(h).swapaxes(1, 2)))).swapaxes(1, 2)
        u, key = keep(u, key)
        h = h + u
        u, key = keep(dn(b["c2"], jax.nn.gelu(dn(b["c1"], norm(h)))), key)
        h = h + u
    return dn(p["out"], norm(h)).reshape(n, 96, len(QS))


def loss_fn(p, x, s, r, w, key, drop):
    """r: (outcome - base quantile) / range, per quantile; w: the metric's sample weight."""
    e = r - net(p, x, s, key, drop)
    pin = jnp.maximum(TAU * e, (TAU - 1) * e) @ QWJ
    return (pin * w).sum() / (w.sum() + 1e-6)


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--zs", nargs="+", required=True)
    a.add_argument("--name", required=True)
    a.add_argument("--dev", action="store_true")
    a.add_argument("--lean", type=int, default=1)
    a.add_argument("--every", type=int, default=14)
    a.add_argument("--width", type=int, default=96)
    a.add_argument("--drop", type=float, default=0.2)
    a.add_argument("--lr", type=float, default=1e-3)
    a.add_argument("--wd", type=float, default=0.05)
    a.add_argument("--first", type=int, default=1500, help="steps at the first fit")
    a.add_argument("--steps", type=int, default=600, help="steps at each later fit")
    a.add_argument("--seed", type=int, default=0)
    a.add_argument("--note", default="")
    a = a.parse_args()
    dk = dev_keys(provider().get_targets())
    df = load_tables()
    df = df[df["issue"] >= df.loc[df["served"], "issue"].min()].reset_index(drop=True)
    X, z, rng = features(df, a.zs)
    base = lean_quantiles(z, WIDE, df["s_abs"].to_numpy()) if a.lean else z[:, [2, 3, 5, 7, 9, 11, 12]]
    bad = ~np.isfinite(df["s_abs"].to_numpy())
    base[bad] = z[bad][:, [2, 3, 5, 7, 9, 11, 12]]

    # to (station-days, 96, features)
    st = df["key"].cat.codes.to_numpy()
    n = len(df) // 96
    assert (st.reshape(n, 96) == st.reshape(n, 96)[:, :1]).all()
    tod = 2 * np.pi * (df["t"].dt.hour * 4 + df["t"].dt.minute // 15).to_numpy() / 96
    A = X.to_numpy("f4")
    A = np.concatenate([A, np.sin(tod)[:, None], np.cos(tod)[:, None]], 1).astype("f4")
    y = df["y"].to_numpy()
    good = df["scored"].to_numpy() & np.isfinite(y) & np.isfinite(base).all(1) & (rng > 0)
    w = np.clip(np.abs(y) / df["s_abs"].to_numpy(), 0.1, 1) if a.lean else np.ones(len(y))
    w = np.where(good & np.isfinite(w), w, 0).astype("f4").reshape(n, 96)
    R = np.nan_to_num((y[:, None] - base) / rng[:, None]).astype("f4").reshape(n, 96, 7)
    issue = ns(df["issue"]).reshape(n, 96)[:, 0]
    ready = ns(df["avail"].ffill()).reshape(n, 96).max(axis=1)
    s = st.reshape(n, 96)[:, 0]
    has = w.sum(1) > 0
    A = A.reshape(n, 96, -1)
    out = base.reshape(n, 96, 7).copy()

    params = init(jax.random.key(a.seed), A.shape[-1], int(st.max()) + 1, a.width)
    npr = np.random.default_rng(a.seed)
    day = 86_400_000_000_000
    start = issue[has].min() + 21 * day
    ema = None
    apply = jax.jit(lambda p, x, s: net(p, x, s, None, 0.0))
    fits = 0
    while start <= issue.max():
        t0 = time.time()
        tr = np.flatnonzero(has & (ready <= start))
        te = np.flatnonzero((issue >= start) & (issue < start + a.every * day))
        flat = A[tr].reshape(-1, A.shape[-1])
        mu, sd = np.nanmean(flat, 0), np.nanstd(flat, 0) + 1e-3

        def std(v, mu=mu, sd=sd):
            return np.nan_to_num(np.clip((v - mu) / sd, -5, 5)).astype("f4")

        T = std(A[tr])
        steps = a.first if fits == 0 else a.steps
        lr = a.lr if fits == 0 else a.lr * 0.6
        opt = optax.chain(
            optax.clip_by_global_norm(1.0),
            optax.adamw(optax.cosine_decay_schedule(lr, steps, 0.02), weight_decay=a.wd),
        )
        os_ = opt.init(params)

        @jax.jit
        def step(p, os_, e, x, s, r, w, k, opt=opt):
            v, g = jax.value_and_grad(loss_fn)(p, x, s, r, w, k, a.drop)
            up, os_ = opt.update(g, os_, p)
            p = optax.apply_updates(p, up)
            return p, os_, jax.tree.map(lambda m, q: 0.995 * m + 0.005 * q, e, p), v

        ema = params
        Rt, wt, stt = R[tr], w[tr], s[tr]
        age = (start - issue[tr]) / day
        pr = 0.5 ** (age / 120) + 0.2  # recent days a little more often
        pr /= pr.sum()
        for i in range(steps):
            b = npr.choice(len(tr), 128, p=pr)
            params, os_, ema, v = step(
                params, os_, ema, T[b], stt[b], Rt[b], wt[b], jax.random.key(i + 10_000 * fits)
            )
        if len(te):
            c = np.asarray(apply(ema, std(A[te]), s[te]))
            out[te] += c * rng.reshape(n, 96)[te][:, :, None]
        print(
            f"{pd.Timestamp(start).date()} days {len(tr)} loss {float(v):.4f} {time.time() - t0:.0f}s",
            flush=True,
        )
        start += a.every * day
        fits += 1
    q = np.sort(out.reshape(-1, 7), 1)
    np.save(DATA / "cache" / f"walk-{a.name}.npy", q)
    save_run(a.name, df, q)
    who = "dev" if a.dev else "all"
    sc = score_frame(df, q)
    sc = sc[sc["key"].isin(dk)] if a.dev else sc
    m = sc[["w", "u", "mae"]].mean()
    print(a.name, who, m.round(5).to_dict())
    log_try(a.name, who, m.to_dict(), f"nn zs={a.zs} {a.note}")


if __name__ == "__main__":
    main()
