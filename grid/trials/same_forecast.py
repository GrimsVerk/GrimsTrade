"""Do two ways of running Chronos-3 give the same forecasts?

    python grid/trials/same_forecast.py small asis ort cuda [--batch 16] [--threads 16]

Runs six days on each of four development stations, once per engine, and compares each engine with the
first one: average and largest difference as a share of the station's range, and the error of each. The
last word is PASS or FAIL. Extra options go to zeroshot.py for every engine but the first.
"""

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from gridlib import CACHE, DATA, wcrps_rows
from stack import hidden_on, zeroshot_on

HERE = Path(__file__).resolve().parents[1]
KEYS = (
    "mv_feeder/OS Edam",
    "station_installation/OS Bergum",
    "wind_park/Within 15 kilometers of Opmeer_normalized",
    "solar_park/Within 15 kilometers of Oosterwolde_normalized",
)
cut = next((i for i, a in enumerate(sys.argv) if a.startswith("--")), len(sys.argv))
size, engines, extra = sys.argv[1], sys.argv[2:cut], sys.argv[cut:]
for i, e in enumerate(engines):
    for k in KEYS:  # always computed afresh
        (DATA / "zeroshot" / f"same-{size}-{e}" / f"{k}.npz").unlink(missing_ok=True)
    cmd = [sys.executable, str(HERE / "zeroshot.py"), "--size", size, "--engine", e, "--limit", "6"]
    cmd += ["--only", *KEYS, "--out", f"same-{size}-{e}", *(extra if i else [])]
    subprocess.run(cmd, check=True)
ok = True
for k in KEYS:
    d = pd.read_parquet(CACHE / "table" / f"{k}.parquet")
    q = [zeroshot_on(d.index, f"same-{size}-{e}", k) for e in engines]
    m = np.isfinite(q[0]).all(axis=1) & d["scored"].to_numpy()
    y, r = d["y"].to_numpy()[m], (d["s_hi"] - d["s_lo"]).to_numpy()[m]
    err = [float((wcrps_rows(y, v[m]) / r).mean()) for v in q]
    days = np.unique(d.index[m].floor("D").as_unit("ns").asi8)
    h = []
    for e in engines:
        try:
            h.append(hidden_on(days, f"same-{size}-{e}", k).astype("f4"))
        except ValueError:  # the published file does not return it
            h.append(None)
    base = next((x for x in h if x is not None), None)
    for e, v, c, u in zip(engines[1:], q[1:], err[1:], h[1:], strict=True):
        diff = np.abs(v[m] - q[0][m]) / r[:, None]
        inner = float(np.abs(u - base).mean() / np.abs(base).mean()) if u is not None else np.nan
        good = diff.mean() < 1.5e-3 and abs(c - err[0]) < 1.5e-4
        ok &= bool(good)
        print(
            f"{k}: {e} against {engines[0]}: average difference {diff.mean():.6f}, largest {diff.max():.6f}, "
            f"error {c:.5f} against {err[0]:.5f}, inner state {inner:.6f}, {'ok' if good else 'NOT OK'}"
        )
print("PASS" if ok else "FAIL")
