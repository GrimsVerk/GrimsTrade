import subprocess, sys, os, numpy as np, pandas as pd
from gridlib import *
from stack import zeroshot_on

W = os.path.dirname(__import__("gridlib").__file__)
size = sys.argv[1]
E = sys.argv[2:]
for e in E:
    subprocess.run(
        [
            sys.executable,
            W + "/zeroshot.py",
            "--size",
            size,
            "--engine",
            e,
            "--limit",
            "6",
            "--only",
            "OS Edam",
            "OS Bergum",
            "Opmeer",
            "Oosterwolde",
            "--out",
            f"bench-{size}-{e}",
        ],
        stdout=2,
    )
for k in (
    "mv_feeder/OS Edam",
    "station_installation/OS Bergum",
    "wind_park/Within 15 kilometers of Opmeer_normalized",
    "solar_park/Within 15 kilometers of Oosterwolde_normalized",
):
    d = pd.read_parquet(CACHE / "table" / f"{k}.parquet")
    r = [zeroshot_on(d.index, f"bench-{size}-{e}", k) for e in E]
    m = np.isfinite(r[0]).all(1) & d.scored.to_numpy()
    y = d.y.to_numpy()[m]
    R = (d.s_hi - d.s_lo).to_numpy()[m]
    c = [(wcrps_rows(y, q[m]) / R).mean() for q in r]
    print(
        size,
        k,
        "crps " + " ".join("%s %.5f" % x for x in zip(E, c)),
        "diff/range %.5f %.5f" % tuple((np.abs(r[0][m] - x[m]).mean(1) / R).mean() for x in r[1:3]),
        flush=True,
    )
