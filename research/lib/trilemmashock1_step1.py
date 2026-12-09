"""trilemma-shock-xc-1 step 1: dose-side checks only (no return column is read).

1. How JST R6's `JSTtrilemmaIV` is built: compared with peg(t) * peg(t-1) * the change in the
   base country's `stir`, and the ratio on the rows that differ (a 1/8 grid = a de jure
   capital-openness weight).
2. Effective number of independent markets of the dose, M / (1 + (M - 1) * mean pairwise
   correlation), and median lag-1 acf, for the trilemma instrument and for R106's dose (broad
   money growth minus its prior ten-year mean, the US left out), for the analytic power guard.

Prints counts, shares and correlations only, never a raw value (licensed-data rule).
Usage: uv run python research/lib/trilemmashock1_step1.py
"""

from __future__ import annotations

import itertools
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import long_macro_build as lmb  # noqa: E402
import long_x as lx  # noqa: E402

COLS = ("year", "iso", "peg", "peg_type", "peg_base", "JSTtrilemmaIV", "stir", "money", "cpi")
WAR = set(range(1914, 1919)) | set(range(1939, 1947))
Row = dict[str, str]


def _f(x: str) -> float | None:
    try:
        return float(x)
    except ValueError:
        return None


def load() -> dict[tuple[str, int], Row]:
    rows = lx.xlsx_rows(lmb.root() / "jst" / "JSTdatasetR6.xlsx", "Sheet1")
    head = rows[0]
    ix = {c: head.index(c) for c in COLS}
    out: dict[tuple[str, int], Row] = {}
    for r in rows[1:]:
        if not r or not r[ix["year"]]:
            continue
        rec = {c: (r[j].strip() if j < len(r) else "") for c, j in ix.items()}
        out[(rec["iso"], int(float(rec["year"])))] = rec
    return out


def construction(d: dict[tuple[str, int], Row]) -> None:
    iv = {k: v for k, r in d.items() if (v := _f(r["JSTtrilemmaIV"])) is not None}
    years = [k[1] for k in iv]
    nc = len({k[0] for k in iv})
    print(f"IV cells {len(iv)}, years {min(years)}-{max(years)}, countries {nc}")
    nz = sum(v != 0 for v in iv.values())
    print(f"IV zero {len(iv) - nz}, non-zero {nz}")
    for t in ("PEG", "FLOAT", "BASE"):
        s = [v for k, v in iv.items() if d[k]["peg_type"] == t]
        print(f"peg_type {t}: IV cells {len(s)}, non-zero {sum(x != 0 for x in s)}")

    def stir(i: str, y: int) -> float | None:
        r = d.get((i, y))
        return _f(r["stir"]) if r else None

    def dbase(i: str, y: int) -> float | None:
        b = d[(i, y)]["peg_base"]
        if b not in ("GBR", "USA", "DEU"):
            return None
        a, p = stir(b, y), stir(b, y - 1)
        return None if a is None or p is None else a - p

    def peg(i: str, y: int) -> float | None:
        r = d.get((i, y))
        return _f(r["peg"]) if r else None

    n = exact = 0
    ratios: list[float] = []
    for (i, y), v in iv.items():
        db, p0, p1 = dbase(i, y), peg(i, y), peg(i, y - 1)
        if db is None or p0 is None or p1 is None:
            continue
        n += 1
        c = p0 * p1 * db
        if abs(c - v) < 1e-6:
            exact += 1
        elif db != 0:
            ratios.append(v / db)
    on8 = [r for r in ratios if abs(r * 8 - round(r * 8)) < 1e-3]
    print(f"peg(t)*peg(t-1)*d(base stir): comparable {n}, exact {exact} ({exact / n:.3f})")
    print(
        f"rows that differ: {n - exact}; with a base change {len(ratios)}, ratio on a 1/8 grid "
        f"{len(on8)}; grid counts {dict(sorted(Counter(round(r * 8) / 8 for r in on8).items()))}"
    )
    bases = ("GBR", "USA", "DEU")
    other = sum(1 for k, v in iv.items() if v != 0 and d[k]["peg_base"] not in bases)
    print(f"non-zero IV cells with a hybrid or missing base (not compared): {other}")


def eff_markets(panel: dict[str, dict[int, float]], years: range, label: str) -> None:
    isos = [i for i in panel if sum(1 for y in years if y in panel[i]) >= 30]
    cs: list[float] = []
    for a, b in itertools.combinations(isos, 2):
        ys = [y for y in years if y in panel[a] and y in panel[b]]
        if len(ys) < 20:
            continue
        x = np.array([panel[a][y] for y in ys])
        z = np.array([panel[b][y] for y in ys])
        if x.std() > 0 and z.std() > 0:
            cs.append(float(np.corrcoef(x, z)[0, 1]))
    acfs: list[float] = []
    for i in isos:
        ys = [y for y in years if y in panel[i] and y - 1 in panel[i]]
        x = np.array([panel[i][y - 1] for y in ys])
        z = np.array([panel[i][y] for y in ys])
        if len(ys) > 20 and x.std() > 0 and z.std() > 0:
            acfs.append(float(np.corrcoef(x, z)[0, 1]))
    m, rb = len(isos), float(np.mean(cs))
    print(
        f"{label}: countries {m}, pairs {len(cs)}, mean pairwise corr {rb:.3f}, effective "
        f"markets {m / (1 + (m - 1) * rb):.2f}, median acf1 {float(np.median(acfs)):.2f}"
    )


def series(d: dict[tuple[str, int], Row], col: str) -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {}
    for (i, y), r in d.items():
        v = _f(r[col])
        if v is not None:
            out.setdefault(i, {})[y] = v
    return out


def main() -> None:
    d = load()
    construction(d)
    raw = series(d, "JSTtrilemmaIV")
    iv = {i: {y: v for y, v in s.items() if y not in WAR} for i, s in raw.items()}
    eff_markets(iv, range(1871, 2020), "trilemma IV, dose years 1871-2019 without war years")
    money, cpi = series(d, "money"), series(d, "cpi")
    r106: dict[str, dict[int, float]] = {}
    for i, s in money.items():
        if i == "USA":
            continue
        c = cpi.get(i, {})
        hyp = {y for y in c if y - 1 in c and c[y] / c[y - 1] > 1.5}
        g = {
            y: 100 * math.log(s[y] / s[y - 1])
            for y in s
            if y - 1 in s and s[y] > 0 and s[y - 1] > 0 and y not in hyp and y - 1 not in hyp
        }
        dd: dict[int, float] = {}
        for y in g:
            w = [g[k] for k in range(y - 10, y) if k in g]
            if len(w) >= 8:
                dd[y] = g[y] - sum(w) / len(w)
        r106[i] = dd
    eff_markets(r106, range(1923, 2019), "R106-style money dose, dose years 1923-2018")


if __name__ == "__main__":
    main()
