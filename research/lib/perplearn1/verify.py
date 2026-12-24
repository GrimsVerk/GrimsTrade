# ruff: noqa
"""Checksum a random sample of the reused zips against the publisher's CHECKSUM files."""

import json, random, hashlib, requests
import sys

W = sys.argv[1]  # folder with list.json and data/
L = json.load(open(W + "/list.json"))
K = [x[0] for v in L.values() for p in v for x in p]
random.Random(5).shuffle(K)
ok = bad = 0
s = requests.Session()
for k in K[:300]:
    want = s.get("https://data.binance.vision/" + k + ".CHECKSUM", timeout=30).text.split()[0]
    got = hashlib.sha256(open(W + "/data/" + k.split("/")[-1], "rb").read()).hexdigest()
    ok += want == got
    bad += want != got
    if want != got:
        print(k)
print("ok", ok, "bad", bad, "of", len(K))
