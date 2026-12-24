# ruff: noqa
"""Old panel + daily files from a folder -> a longer panel in OUT (same layout as build_panel.py). Prints no price.
usage: extend.py PANEL FOLDER OUT FROM   (FROM: first day taken from the folder; every older bar comes from PANEL)
Funding comes from the monthly file when it is there; otherwise it is rebuilt from the premium index with the exchange's published
formula and the contract's last known interval, and the count of such contracts is printed."""

import io, json, os, re, sys, zipfile, collections, numpy as np, pandas as pd

P, F, O, FROM = sys.argv[1:5]
t0 = 1575158400
sym0 = json.load(open(P + "/sym.json"))
s0 = (int(pd.Timestamp(FROM, tz="UTC").timestamp()) - t0) // 3600
K = collections.defaultdict(lambda: collections.defaultdict(list))
last = FROM
for f in sorted(os.listdir(F)):
    m = re.match(
        r"(klines|premiumIndexKlines|metrics|fundingRate)__(.+?)-(?:1h|metrics|fundingRate)-(\d{4}-\d\d(?:-\d\d)?)\.zip$",
        f,
    )
    if m:
        K[m[2]][m[1]].append(f)
        last = max(last, m[3]) if m[1] == "klines" else last
T = (int(pd.Timestamp(last, tz="UTC").timestamp()) - t0) // 3600 + 24
sym = sym0 + sorted(s for s in K if s not in set(sym0) and K[s]["klines"])
N = len(sym)
os.makedirs(O + "/prem", exist_ok=True)
os.makedirs(O + "/met", exist_ok=True)


def rd(f):
    z = zipfile.ZipFile(F + "/" + f)
    b = z.read(z.namelist()[0])
    return pd.read_csv(io.BytesIO(b), header=0 if b[:1].isalpha() else None)


ix = lambda t, sh=0: ((np.where(t > 1e14, t / 1e6, t / 1e3) + sh - t0) // 3600).astype(int)
M = {}
for k, dt, fill in (
    [(k, "f4", np.nan) for k in "ohlc"]
    + [(k, "f4", 0) for k in ("v", "n", "tb", "fu")]
    + [("fi", "i1", 0)]
):
    M[k] = np.lib.format.open_memmap(f"{O}/{k}.npy", "w+", dt, (N, T))
    M[k][:] = fill
    M[k][: len(sym0), :s0] = np.load(f"{P}/{k}.npy", mmap_mode="r")[:, :s0]
rebuilt = 0
for j, s in enumerate(sym):
    for f in K[s]["klines"]:
        x = rd(f).iloc[:, [0, 1, 2, 3, 4, 7, 8, 10]].to_numpy(float)
        i = ix(x[:, 0])
        ok = (i >= s0) & (i < T) & (x[:, 5] > 0)
        for c, k in enumerate(["o", "h", "l", "c", "v", "n", "tb"], 1):
            M[k][j, i[ok]] = x[ok, c]
    pr = np.full((2, T), np.nan, "f4")
    q = f"{P}/prem/{s}.npy"
    if os.path.exists(q):
        pr[:, :s0] = np.load(q, mmap_mode="r")[:, :s0]
    for f in K[s]["premiumIndexKlines"]:
        x = rd(f).iloc[:, :5].to_numpy(float)
        i = ix(x[:, 0])
        ok = (i >= s0) & (i < T)
        pr[0, i[ok]] = x[ok, 4]
        pr[1, i[ok]] = x[ok, 1:].mean(1)
    np.save(f"{O}/prem/{s}.npy", pr)
    me = np.full((6, T), np.nan, "f4")
    q = f"{P}/met/{s}.npy"
    if os.path.exists(q):
        me[:, :s0] = np.load(q, mmap_mode="r")[:, :s0]
    for f in K[s]["metrics"]:
        x = rd(f).sort_values("create_time")
        t = (pd.to_datetime(x["create_time"]) - pd.Timestamp("1970-01-01")) // pd.Timedelta("1s")
        i = ((t.to_numpy() - t0 - 1) // 3600).astype(int)
        a = x.iloc[:, 2:8].apply(pd.to_numeric, errors="coerce").to_numpy("f4")
        for r in range(len(i)):
            if s0 <= i[r] < T:
                me[:, i[r]] = a[r]
    np.save(f"{O}/met/{s}.npy", me)
    done = s0
    for f in K[s]["fundingRate"]:
        x = rd(f).iloc[:, :3].to_numpy(float)
        i = ix(x[:, 0], 60) - 1
        ok = (i >= s0) & (i < T)
        np.add.at(M["fu"][j], i[ok], x[ok, 2])
        M["fi"][j, i[ok]] = x[ok, 1]
        if len(i):
            done = max(
                done,
                (
                    int((pd.Timestamp(f[-11:-4], tz="UTC") + pd.offsets.MonthBegin(1)).timestamp())
                    - t0
                )
                // 3600,
            )
    live = np.flatnonzero(M["v"][j, s0:] > 0)
    if done < T and len(live):
        h = M["fi"][j, :s0]
        h = h[h > 0]
        h = int(h[-1]) if len(h) else 4
        rebuilt += 1
        for e in range(done, T):
            if (e + 1) % h == 0 and M["v"][j, e] > 0:
                p = (pr[0, e - h + 1 : e + 1] + pr[0, e - h : e]) / 2
                w = np.arange(1, h + 1) * np.isfinite(p)
                if w.sum():
                    p = float((np.nan_to_num(p) * w).sum() / w.sum())
                    M["fu"][j, e] = (p + np.clip(1e-4 - p, -5e-4, 5e-4)) * h / 8
                    M["fi"][j, e] = h
np.save(O + "/t.npy", t0 + 3600 * np.arange(T))
json.dump(sym, open(O + "/sym.json", "w"))
D = np.asarray(M["v"])[:, : T // 24 * 24].reshape(N, -1, 24).sum(2)
c = np.cumsum(D, 1, dtype="f8")
r = c.copy()
r[:, 30:] -= c[:, :-30]
x = np.where((np.cumsum(D > 0, 1) >= 30) & (D > 0), r, 0)
ev = (((-x).argsort(0).argsort(0) < 200) & (x > 0)).any(1)
old = json.load(open(P + "/uni200.json"))
new = old + [s for s, e in zip(sym, ev) if e and s not in set(old)]
json.dump(new, open(O + "/uni200.json", "w"))
open(O + "/met/done", "w").write("1")
print(
    "days",
    FROM,
    "to",
    last,
    "| contracts",
    N,
    "| funding rebuilt for",
    rebuilt,
    "contracts (0 = all from the real file)",
)
