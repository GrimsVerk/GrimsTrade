# ruff: noqa
import json, numpy as np, pandas as pd

O = "out/diag/"
L = lambda k: np.load(O + k + ".npy", mmap_mode="r")
t = np.load("panel/t.npy")
at = lambda s: int(np.searchsorted(t, pd.Timestamp(s, tz="UTC").timestamp()))
sym = np.array(json.load(open(O + "sym.json")))
ho = at("2025-01-01")
s0 = ho - 200
T = len(t)
U = L("U")[s0:]
R = np.array(L("R")[s0:])
vol = np.array(L("vol")[s0:])
fu = np.array(L("fu")[s0:])
n = T - s0
e = 200
tt = pd.to_datetime(t[ho:], unit="s", utc=True)


def book(r):
    w = np.where(U, r, 0) / vol
    p = np.maximum(w, 0)
    m = np.maximum(-w, 0)
    return (
        0.5 * p / np.maximum(p.sum(1, keepdims=True), 1e-9)
        - 0.5 * m / np.maximum(m.sum(1, keepdims=True), 1e-9)
    ).astype("f4")


def roll(x, h):
    c = np.cumsum(x, 0, dtype="f8")
    c[h:] -= c[:-h].copy()
    return (c / h).astype("f4")


day = lambda x: x[: len(x) // 24 * 24].reshape(-1, 24, *x.shape[1:]).sum(1)
sh = lambda x: x.mean() / x.std() * 365**0.5
yr = lambda x: 100 * x.mean() * 365


def run(sig, H=24):
    W = roll(book(sig), H)
    pos = W[e - 2 : n - 2]
    tr = np.abs(np.diff(W[e - 3 : n - 2], axis=0))
    return pos, pos * R[e:], -pos * fu[e:], tr


def line(nm, g, f, c):
    g, f, c = [day(x.sum(1)) for x in (g, f, c)]
    k = c * 1e-3
    print(
        f"{nm:34s} price {yr(g):7.1f}  funding {yr(f):6.1f}  cost {-yr(k):6.1f}  net {yr(g + f - k):7.1f} %/yr | Sharpe gross {sh(g + f):5.2f} net {sh(g + f - k):5.2f} turn/day {c.mean():.2f}"
    )


def zrank(x):
    r = np.where(U, x, np.inf)
    k = U.sum(1, keepdims=True)
    r = np.argsort(np.argsort(r, 1), 1)
    return np.where(U, (r + 0.5) / np.maximum(k, 1) - 0.5, 0).astype("f4")


lowv = np.array(L("rk_LOWVOL")[s0:])
liq = np.array(L("rk_LIQ")[s0:])
cl = np.cumsum(np.log1p(np.clip(R, -0.95, 3)), 0, dtype="f8")


def ic(p, kind):
    q = []
    for k in range(e, n - 26, 24):
        m = U[k]
        if m.sum() < 30:
            continue
        lr = cl[k + 25, m] - cl[k + 1, m]
        v = vol[k, m] * 24**0.5
        y = {"logz": lr / v, "log": lr, "simple": np.expm1(lr), "simplez": np.expm1(lr) / v}[
            kind.split(":")[0]
        ]
        a = p[k, m]
        if kind.endswith(":pearson"):
            q.append(np.corrcoef(a, y)[0, 1])
        else:
            q.append(np.corrcoef(np.argsort(np.argsort(a)), np.argsort(np.argsort(y)))[0, 1])
    q = np.array(q)
    return f"{q.mean():.4f} (t {q.mean() / q.std() * len(q) ** 0.5:.1f})"


print("base: LOWVOL alone, H=24")
line("LOWVOL", *run(lowv)[1:])
print("LOWVOL rank IC", ic(lowv, "logz"), " plain-return pearson", ic(lowv, "simplez:pearson"))
for nm in ("ridge", "lgb"):
    p = np.load(f"{O}pred_{nm}.npy")
    print("\n=====", nm)
    for k in ("logz", "simple", "logz:pearson", "simplez:pearson", "simple:pearson"):
        print("  IC", k, ic(p, k))
    r = zrank(p)
    num = (r * lowv).sum(1, keepdims=True)
    den = (lowv**2).sum(1, keepdims=True)
    beta = num / np.maximum(den, 1e-9)
    print(
        "  share of prediction rank that is just low volatility: corr",
        round(float((r * lowv).sum() / np.sqrt((r**2).sum() * (lowv**2).sum())), 2),
    )
    res = np.where(U, r - beta * lowv, 0)
    print(
        "  residual after removing vol: IC logz",
        ic(res, "logz"),
        "pearson simplez",
        ic(res, "simplez:pearson"),
    )
    pos, g, f, c = run(p)
    line("as traded, H=24", g, f, c)
    line("  long side", np.where(pos > 0, g, 0), np.where(pos > 0, f, 0), c * (pos > 0))
    line("  short side", np.where(pos < 0, g, 0), np.where(pos < 0, f, 0), c * (pos < 0))
    line("ranked prediction", *run(r)[1:])
    line("vol part removed", *run(res)[1:])
    line("only its vol part", *run(beta * lowv)[1:])
    tot = g + f - c * 1e-3
    for lab, z in (("volatility", -lowv), ("volume", liq)):
        zz = z[e - 2 : n - 2]
        print("  by", lab, "fifth (low..high), %/yr:  price | funding | cost | net")
        for q in range(5):
            m = (zz >= -0.5 + q / 5) & (zz < -0.3 + q / 5 + 1e-6) & (pos != 0)
            print(
                "   ",
                q + 1,
                *(f"{100 * (x * m).sum() / len(pos) * 8760:7.1f}" for x in (g, f, -c * 1e-3, tot)),
                f" long gross {(pos * m * (pos > 0)).sum() / len(pos):.2f} short {-(pos * m * (pos < 0)).sum() / len(pos):.2f}",
            )
    s = tot.sum(0)
    o = np.argsort(s)
    print(
        "  worst coins (% of capital, whole period):",
        [(sym[i][:-4], round(100 * s[i], 1)) for i in o[:12]],
    )
    print("  best", [(sym[i][:-4], round(100 * s[i], 1)) for i in o[-8:]])
    print(
        "  total",
        round(100 * s.sum(), 1),
        "coins losing",
        int((s < 0).sum()),
        "of",
        int((s != 0).sum()),
    )
    d = day(tot.sum(1))
    ds = np.sort(d)
    print(
        "  worst 10 days sum",
        round(100 * ds[:10].sum(), 1),
        "best 10",
        round(100 * ds[-10:].sum(), 1),
    )
    print(
        "  by hour UTC gross %/yr",
        (100 * pd.Series((g + f).sum(1)).groupby(tt.hour).mean() * 8760)
        .round(0)
        .astype(int)
        .tolist(),
    )
    print(
        "  net by quarter %",
        (100 * pd.Series(tot.sum(1)).groupby([tt.year, tt.quarter]).sum()).round(1).tolist(),
    )
