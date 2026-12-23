"""Freeze: fingerprints of the code, the fitted numbers and the contest's scoring code. The paths of any later window follow from these and from prices
before it (seeds are fixed per start time), so nothing can be adjusted afterwards without the sealed test noticing.
usage: lock.py write CUT    (writes lock-CUT.json beside this file)      lock.py check CUT"""

import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = ("base", "calendar_us", "feats", "shape", "paths", "fit", "storm", "calib", "rivals", "official", "board", "bars", "report", "sealed")


def sha(p):
    with open(p, "rb") as h:
        return hashlib.sha256(h.read()).hexdigest()


def prints(cut, data):
    f = {f"code/{c}.py": sha(f"{HERE}/{c}.py") for c in CODE}
    for p in sorted(glob.glob(f"{data}/fit/*_{cut}*.pkl")):
        k = os.path.basename(p)
        if k.startswith(("model_", "calib_", "sea_", "rival_")):
            f[f"fit/{k}"] = sha(p)
    for p in ("crps_calculation.py", "competition_config.py"):
        f[f"contest/{p}"] = sha(f"{data}/ext/synth-subnet/synth/validator/{p}")
    return f


def check(cut, data):
    with open(f"{HERE}/lock-{cut}.json") as h:
        want = json.load(h)["files"]
    have = prints(cut, data)
    bad = sorted(k for k in set(want) | set(have) if want.get(k) != have.get(k))
    if bad:
        raise SystemExit(f"not the frozen forecaster, changed or missing: {bad}")
    return len(want)


if __name__ == "__main__":
    data = os.path.abspath(os.environ.get("STORM_DATA") or f"{HERE}/../../storm-data")
    if sys.argv[1] == "write":
        with open(f"{HERE}/lock-{sys.argv[2]}.json", "w") as h:
            json.dump(dict(cut=sys.argv[2], files=prints(sys.argv[2], data)), h, indent=1)
            h.write("\n")
    print("frozen files that match:", check(sys.argv[2], data))
