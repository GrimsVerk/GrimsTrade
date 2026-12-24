# ruff: noqa
"""Goal 1: a policy that maximises profit after costs minus risk, in closed form.
Every feature (or a random nonlinear mix of features) is a small market-neutral book, held fast or slow. The policy is the
combination b that maximises  mean(b) - 1/2 b'(risk + k*trading cost + l*shrinkage)b.  l and k come from leave-half-year-out tests."""

import sys

sys.path.insert(0, "code")
from ev import *

ETA = (0.25, 0.035)


class MV:
    def __init__(
        s, D, feats, nl=0, seed=0, etas=ETA, scale=1.5, cost=None, state=None, hedge=False
    ):
        s.D, s.etas, s.hedge = D, etas, hedge
        s.X = np.nan_to_num(np.stack([D.feat(k) for k in feats], 2))
        s.nl = nl
        s.M = state
        F = s.X.shape[2] + (0 if state is None else state.shape[1])
        if nl:
            r = np.random.default_rng(seed)
            s.A = (r.normal(size=(F, nl)) * scale * (r.random((F, nl)) < 6 / F) * 12**0.5).astype(
                "f4"
            )
            s.B = r.uniform(-1, 1, nl).astype("f4")
        s.k0 = s.X.shape[2] + nl
        s.P = s.k0 * len(etas)
        s.iv = (1 / np.maximum(D.slot(D.vol), 0.002)).astype("f4") * D.ok
        s.c = D.c if cost is None else cost
        s.beta = np.clip(D.slot(D.beta), 0, 3).astype("f4")

    def phi(s, g):  # slots x base features, demeaned so each column buys as much as it sells
        k = s.D.ok[g]
        i = s.D.S[g][k]
        x = s.X[g][k]
        iv = s.iv[g][k]
        if s.nl:
            z = (
                x
                if s.M is None
                else np.concatenate([x, np.broadcast_to(s.M[g], (len(x), s.M.shape[1]))], 1)
            )
            h = np.tanh(z @ s.A + s.B)
            x = np.concatenate([x, h - h.mean(0)], 1)
        if len(i) < 30:
            return i, np.zeros((len(i), s.k0), "f4")
        q = iv / iv.sum()
        if not s.hedge:
            return i, (x - q @ x) * q[:, None] * 4
        Z = np.stack([np.ones(len(i)), s.beta[g][k]], 1).astype("f4")
        h = 1 / iv**2
        h = 1 / h
        ZW = Z * h[:, None]
        y = x * iv[:, None]
        y = y - ZW @ np.linalg.solve(Z.T @ ZW + 1e-6 * np.eye(2) * h.sum(), Z.T @ y)
        return i, (y / iv.sum() * 4).astype("f4")

    def run(s, b=None, a=0, e=None, cstep=3):
        D = s.D
        e = e or D.G
        n = len(s.etas)
        st = np.zeros((n, D.N, s.k0), "f4") if b is None else np.zeros((n, D.N), "f4")
        W = np.zeros((D.G, D.N), "f4")
        RT = np.zeros((D.G, s.P), "f4")
        C = {}
        bb = None if b is None else b.reshape(n, s.k0).astype("f4")
        for g in range(a, e):
            i, f = s.phi(g)
            if b is not None:
                y = f @ bb.T
                old = st[:, i].copy()
                st[:] = 0
                for q, eta in enumerate(s.etas):
                    st[q, i] = old[q] + eta * (y[:, q] - old[q])
                W[g] = st.sum(0)
                continue
            old = st[:, i].copy() if len(i) else st[:, :0].copy()
            if g % 28 == 0:
                st[:] = 0  # drop contracts that left the list (kept out of the sums below at once)
            rho = (D.r[g, i] - D.f[g, i])[:, None]
            dl = []
            for q, eta in enumerate(s.etas):
                new = old[q] + eta * (f - old[q])
                dl.append(new - old[q])
                st[q, i] = new
                RT[g, q * s.k0 : (q + 1) * s.k0] = (new * rho).sum(0)
            if g % cstep == 0 and len(i):
                d = (
                    np.concatenate(dl, 1)
                    * (s.c[g, i] / 1e-3 / (s.iv[g][D.ok[g]] / s.iv[g].sum()))[:, None] ** 0.5
                )
                h = s.fold(g)
                if h not in C:
                    C[h] = np.zeros((s.P, s.P), "f4")
                C[h] += d.T @ d * cstep
        return W if b is not None else (RT, C)

    def fold(s, g):
        d = s.D.dt[g]
        return d.year * 2 + (d.month > 6)

    def prepare(s, end="2025-01-01", start="2020-09-01"):
        D = s.D
        a, e = D.at(start), D.at(end)
        s.RT, C = s.run(None, a - 200, e)
        s.C = C
        n = (e - a) // 4 * 4
        s.d = s.RT[a : a + n].reshape(-1, 4, s.P).sum(1)
        s.h = np.array([s.fold(g) for g in range(a, a + n, 4)])
        s.folds = sorted(set(s.h))
        s.sd = s.d.std(0) + 1e-9
        s.mom = {
            h: (
                s.d[s.h == h].sum(0, dtype="f8"),
                s.d[s.h == h].astype("f8").T @ s.d[s.h == h].astype("f8"),
                (s.h == h).sum(),
            )
            for h in s.folds
        }

    def solve(s, folds, lam, kap):
        m = sum(s.mom[h][0] for h in folds)
        S2 = sum(s.mom[h][1] for h in folds)
        n = sum(s.mom[h][2] for h in folds)
        m = m / n
        V = S2 / n - np.outer(m, m)
        C = sum(s.C[h] for h in folds) / n
        z = 1 / s.sd
        V = V * np.outer(z, z)
        C = C * np.outer(z, z)
        C = C * (1.0 / np.trace(C) * s.P)
        return z * np.linalg.solve(V + kap * C + lam * np.eye(s.P), m * z)

    def policy(s, b, a=0, e=None):
        return norm(s.run(b, a, e))


def norm(W):
    W = sides_n(W)
    return W


def sides_n(W):
    return sides(W)


def cv(P, lam, kap):
    """Leave-half-year-out: each half year traded by a policy fitted on the others."""
    D = P.D
    W = np.zeros((D.G, D.N), "f4")
    for h in P.folds:
        b = P.solve([x for x in P.folds if x != h], lam, kap)
        gs = [g for g in range(D.at("2020-09-01"), D.at("2025-01-01")) if P.fold(g) == h]
        W[gs[0] : gs[-1] + 1] = P.policy(b, max(gs[0] - 120, 0), gs[-1] + 1)[gs[0] : gs[-1] + 1]
    return W
