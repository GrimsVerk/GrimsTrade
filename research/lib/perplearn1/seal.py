# ruff: noqa
"""Fetch everything dated 2026-12-01 or later straight into the sealed folder. Prints counts of files only, never a price.
Safe to run again later: it only adds files that are missing. usage: seal.py SEALED_DIR"""

import os, sys
from concurrent.futures import ThreadPoolExecutor
from net import ls, get, WEB

O = sys.argv[1]
FROM = "2026-12-01"
os.makedirs(O, exist_ok=True)
syms = [p.split("/")[-2] for p in ls("data/futures/um/daily/klines/")]
syms = [s for s in syms if s.endswith("USDT")]


def keys(s):
    out = []
    for kind, mid, tag in (
        ("klines", "/1h", "1h"),
        ("premiumIndexKlines", "/1h", "1h"),
        ("metrics", "", "metrics"),
    ):
        p = f"data/futures/um/daily/{kind}/{s}{mid}/"
        out += [k for k in ls(p, f"{p}{s}-{tag}-2026-11-30.zip") if k[-14:-4] >= FROM]
    p = f"data/futures/um/monthly/fundingRate/{s}/"
    return out + [k for k in ls(p, f"{p}{s}-fundingRate-2026-11.zip") if k[-11:-4] >= FROM[:7]]


def fetch(k):
    f = O + "/" + k.split("/")[4] + "__" + k.split("/")[-1]
    if os.path.exists(f):
        return 0
    b = get(WEB + k)
    if b is None:
        return 0
    open(f + ".part", "wb").write(b)
    os.rename(f + ".part", f)
    return 1


with ThreadPoolExecutor(24) as ex:
    K = [k for ks in ex.map(keys, syms) for k in ks]
    n = sum(ex.map(fetch, K))
print("listed", len(K), "new", n, "from", FROM)
