# ruff: noqa
"""The coordinator's one sealed test of the frozen mix (0.10% per unit traded, act 12 hours late, once a day).
usage: sealed_test.py SEALED_DIR [--score] [--rebuilt-funding]
Without --score it only says how many days are there and what they could show. With --score it scores once and leaves a mark; a second run is refused."""

import subprocess, sys

sys.path[:0] = ["code", "../wt-crypto/src"]
import hashlib, os
from ev import *

F = sys.argv[1]
go = "--score" in sys.argv
mark = "out/SEALED_SPENT.json"
O = "tmp/sealed_panel"
fz = json.load(open("frozen.json"))
for f, h in fz["files"].items():
    if hashlib.sha256(open(f, "rb").read()).hexdigest() != h:
        sys.exit(f"refused: {f} changed since the freeze")
FROM = sys.argv[sys.argv.index("--from") + 1] if "--from" in sys.argv else "2026-12-01"
if FROM == "2026-12-01" and os.path.exists(mark) and go:
    sys.exit("refused: already scored, " + open(mark).read())
d = sorted({f[-14:-4] for f in os.listdir(F) if f.startswith("klines__")})
m = {f[-11:-4] for f in os.listdir(F) if f.startswith("fundingRate__")}
need = {x[:7] for x in d}
n = len(d)
print(
    f"{n} days, {d[0]} to {d[-1]}; standard error of a yearly score {(365 / n) ** 0.5:.2f}; a true 1.0 would show as {(n / 365) ** 0.5:.2f} standard errors"
)
print("real funding files for", sorted(m), "| months in the data", sorted(need))
if not go:
    sys.exit()
if need - m and "--rebuilt-funding" not in sys.argv:
    sys.exit("refused: real funding is missing for " + str(sorted(need - m)))
for c in (
    [sys.executable, "code/extend.py", "panel", F, O, FROM],
    [sys.executable, "code/features.py", O, O + "/feat"],
):
    subprocess.run(c, check=True, stdout=subprocess.DEVNULL if "features" in c[1] else None)
from robust_once import once
from simcheck import run
import simcheck

D = Data(O + "/feat")
W = once(D, mix(D), 2)
r, x, s = run(D, W, FROM, "2100-01-01", cash=1e5, panel=O + "/")
out = {k: round(float(v), 4) for k, v in s.items()} | dict(days=len(x), se=round(se(x), 3))
print(json.dumps(out))
FROM == "2026-12-01" and json.dump(out, open(mark, "w"))
