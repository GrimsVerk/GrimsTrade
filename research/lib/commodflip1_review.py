"""commod-flip-1, review checks of #297 (post hoc, uncarded): COM8's book contrasts without
PPI-natgas, and how re-entries cluster in time within the commodity groups.

    GRIMSTRADE_DATA=<cache root> uv run --with xlrd python -I research/lib/commodflip1_review.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import commodflip1 as cf  # noqa: E402

RES = Path(__file__).resolve().parents[1] / "results"


def main() -> None:
    per = json.loads((RES / "commod-flip-1.json").read_text())["per"]
    rest = [n for n, r in per.items() if r["group"] == "REST21"]
    com = [n for n, r in per.items() if r["group"] == "COM8"]

    def w(a: list[str], k: str) -> tuple[float, float, float]:
        x = np.array([per[n][k] for n in a])
        y = np.array([per[n][k] for n in rest])
        d = float(x.mean() - y.mean())
        se = math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
        return float(x.mean()), d, d / se

    c7 = [n for n in com if n != "PPI-natgas"]
    for k in ("d66", "exposure", "G_RND", "Q_RND", "G_RE"):
        m, d, t = w(c7, k)
        print(f"COM8 without natgas {k}: {m:+.3f}, diff vs REST21 {d:+.3f}, t {t:+.2f}")
    eps = {e.name: e for e in cf.load_eps()}

    def reo(n: str) -> np.ndarray:
        e = eps[n]
        return e.o[np.array(e.starts)]

    def near(grp: list[str]) -> float:
        hits = tot = 0
        for n in grp:
            others = np.concatenate([reo(m) for m in grp if m != n])
            for v in reo(n):
                tot += 1
                hits += bool((np.abs(others - v) <= 45).any())
        return hits / tot

    rng = np.random.default_rng(0)
    r4 = np.mean([near(list(rng.choice(rest, 4, replace=False))) for _ in range(50)])
    r8 = np.mean([near(list(rng.choice(rest, 8, replace=False))) for _ in range(50)])
    print(f"re-entries within 45 days of another member's: COM8 {near(com):.2f}, CCY4 "
          f"{near(list(cf.CCY4)):.2f}, random 4 of REST21 {r4:.2f}, random 8 {r8:.2f}")  # fmt: skip
    ccy = list(cf.CCY4)
    W = {}
    for n in ccy:
        e = eps[n]
        d: dict[int, bool] = {}
        for kk, v in zip((e.o - 1) // 7, e.window, strict=True):
            d[int(kk)] = d.get(int(kk), False) or bool(v)
        W[n] = d
    for i in range(4):
        for j in range(i + 1, 4):
            a, b = W[ccy[i]], W[ccy[j]]
            ks = sorted(set(a) & set(b))
            c = np.corrcoef([a[k] for k in ks], [b[k] for k in ks])[0, 1]
            print(f"phase-mask corr {ccy[i]} / {ccy[j]}: {c:.2f}")


if __name__ == "__main__":
    main()
