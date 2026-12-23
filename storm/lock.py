"""Freeze: fingerprints of the code, the test's terms, the fitted numbers, the earlier prices, the contest's scoring code and the library versions. The paths of
any later window follow from these and from prices before it (seeds are fixed per start time), so nothing can be adjusted afterwards without being noticed.
usage: lock.py write    (writes lock.json beside this file)      lock.py check"""

import hashlib
import importlib.metadata as im
import json
import os
import sys
import numpy as np
import terms
from base import CRYPTO

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = ("base", "calendar_us", "feats", "shape", "paths", "fit", "storm", "states", "rivals", "official", "board", "bars", "report", "sealed", "terms")
LIBS = ("numpy", "scipy", "pandas", "numba", "properscoring")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(p):
    if not os.path.exists(p):
        raise SystemExit(f"cannot freeze, missing: {p}")
    with open(p, "rb") as h:
        return h.read()


def prints(cut, data):
    f = {f"code/{c}.py": sha(read(f"{HERE}/{c}.py")) for c in CODE}
    fits = [f"model_{x}_{cut}" for x in ("1h", "24h")] + [f"model_24h_{cut}_eq"]
    for a in terms.MAIN + terms.SIDE:
        fits += [f"sea_{cut}_{a}"] + [f"rival_{k}_{a}_{x}_{cut}" for k in terms.RIVALS[1:] for x in (("1h", "24h") if a in CRYPTO else ("24h",))]
    f.update({f"fit/{k}": sha(read(f"{data}/fit/{k}.pkl")) for k in fits})
    for p in ("validator/crps_calculation.py", "validator/competition_config.py", "miner/simulations.py"):
        f[f"contest/{p}"] = sha(read(f"{data}/ext/synth-subnet/synth/{p}"))
    for a in terms.MAIN + terms.SIDE + ("BVOL_BTC", "BVOL_ETH"):
        d = np.load(f"{data}/px/{a}.npz")
        f[f"earlier prices/{a}"] = sha(str(int(d["t0"])).encode() + np.nan_to_num(d["X"], nan=-1.0).tobytes())
    f.update({f"library/{k}": im.version(k) for k in LIBS})
    return f


def check(cut, data):
    want = json.loads(read(f"{HERE}/lock.json"))["items"]
    have = prints(cut, data)
    bad = sorted(k for k in set(want) | set(have) if want.get(k) != have.get(k))
    if bad:
        raise SystemExit(f"not the frozen forecaster, changed or missing: {bad}")
    return len(want)


if __name__ == "__main__":
    data = os.path.abspath(os.environ.get("STORM_DATA") or f"{HERE}/../../storm-data")
    if sys.argv[1] == "write":
        x = prints(terms.CUT, data)
        with open(f"{HERE}/lock.json", "w") as h:
            json.dump(dict(first=terms.FIRST, last=terms.LAST, items=x), h, indent=1)
            h.write("\n")
    print("frozen items that match:", check(terms.CUT, data))
