# ruff: noqa
"""One scored look at January 2025 to November 2026 per chosen policy. Every call adds a row to the count."""

from ev import *


def paired(D, W, M, per="practice", c=None):
    a, b = D.at(PER[per][0]), min(D.at(PER[per][1]), D.G)
    f = lambda X: (lambda g, u, k, t: daily(g + u - k))(*pnl(D, X, a, b, c))
    x, y = f(W), f(M)
    rng = np.random.default_rng(0)
    n = len(x)
    L = 20
    d = []
    for _ in range(4000):
        i = (rng.integers(0, n, n // L + 1)[:, None] + np.arange(L)).ravel()[:n] % n
        d.append(sharpe(x[i]) - sharpe(y[i]))
    return dict(
        diff=sharpe(x) - sharpe(y),
        se=float(np.std(d)),
        p=float((np.array(d) <= 0).mean()),
        corr=float(np.corrcoef(x, y)[0, 1]),
    )


def look(D, name, goal, W, count=True):
    M = mix(D)
    rows = [dict(sig=name, per=p, **score(D, W, p)) for p in ("practice", "p-10m", "p-13m")]
    q = paired(D, W, M)
    if count:
        register(name, goal, rows[0] | {"vs_mix": q}, "practice")
    show(rows)
    print("against the mix", {k: round(v, 3) for k, v in q.items()})
    np.save(f"out/W_{name.replace(' ', '_')}.npy", W)
    return W
