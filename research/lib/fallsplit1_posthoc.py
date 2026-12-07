"""fall-split-1 post hoc (uncarded): the lean effect (#279's d66, Q_RND) and g_raw against the
series' mean prior skew Kbar and mean pre-exit fall Fbar, within REST21 and with group dummies.
Reads results/fall-split-1.json; prints only.

    uv run python -I research/lib/fallsplit1_posthoc.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fallsplit1 as fs  # noqa: E402

RES = Path(__file__).resolve().parents[1] / "results" / "fall-split-1.json"


def main() -> None:
    per = json.loads(RES.read_text())["per"]
    core = [n for n, r in per.items() if r["group"] in fs.GROUPS]
    rest = [n for n in core if per[n]["group"] == "REST21"]
    for y in ("d66", "Q_RND", "g_raw"):
        for m in ("Kbar", "Fbar"):
            x = np.array([per[n][m] for n in rest])
            v = np.array([per[n][y] for n in rest])
            ok = np.isfinite(x)
            print(f"{y} ~ {m} corr within REST21: {np.corrcoef(x[ok], v[ok])[0, 1]:+.2f}")
    for y in ("d66", "Q_RND"):
        for m in ("K", "F"):
            r = fs.regress(per, core, y, m)
            print(f"{y} ~ COM8 + CCY4 + {m}bar:", {k: round(v, 3) for k, v in r.items()})


if __name__ == "__main__":
    main()
