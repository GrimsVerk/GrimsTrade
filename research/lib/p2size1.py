"""Lane p2-size-1: #284's proposal 2 against the adopted full panel rule at matched size
(research/cards/p2-size-1.md; card pushed before this script's first run).

Reads only panel-power-1's stored per-draw summaries (cell PS, 1,000 draws per design; no new
fit, no new draw). The full rule (d) keeps its own r = 0 size s_d; proposal 2 is moved to s_d by
(main) a randomised cut on its S rank, as an exact expectation, or (secondary) a stricter t line.
Cached files are untrusted: run with `python -I`.

    uv run python -I research/lib/p2size1.py    # -> results/p2-size-1.md and .json

Pure functions are tested offline in tests/test_p2size1.py.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panelpower1 as pp  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
R_SHOW = (0.005, 0.01, 0.02)
C_STEP = 0.01


def base(z: Mapping[str, np.ndarray], sign: int = -1, c: float = 2.0) -> np.ndarray:
    """b on the predicted side, t beyond c, shifted rank <= 2: (R, n) booleans."""
    out: np.ndarray = (
        (z["b"] * sign > 0) & (z["t"] * sign >= c) & (z["rS"] <= pp.RANK_NEED)
    )  # fmt: skip
    return out


def matched_prob(
    bs: np.ndarray, rp: np.ndarray, s_d: float, i0: int = 0
) -> tuple[np.ndarray, int, float]:
    """Per (r, draw) pass probability of the randomised S-rank cut whose rate at row i0 (r = 0)
    is s_d (a fraction). bs: base booleans (R, n); rp: S ranks (R, n), 0 = not computed.
    Returns (prob, m*, q): pass if 1 <= rp < m*, with probability q if rp == m*."""
    n = bs.shape[1]
    ok = bs & (rp >= 1)
    prev = 0.0
    for m in range(0, 42):
        cur = float(np.sum(ok[i0] & (rp[i0] <= m))) / n
        if cur >= s_d - 1e-12:
            q = 1.0 if m == 0 or cur == prev else (s_d - prev) / (cur - prev)
            prob = (ok & (rp < m)).astype(float) + q * (ok & (rp == m))
            return prob, m, float(q)
        prev = cur
    raise ValueError("s_d above proposal 2's most permissive rate")


def matched_c(z: Mapping[str, np.ndarray], s_d: float, i0: int = 0) -> float:
    """Smallest t line c >= 2 on a 0.01 grid at which proposal 2 (rank cut 2) has rate_0 <= s_d."""
    pr = (z["rP"] >= 1) & (z["rP"] <= pp.RANK_NEED)
    c = 2.0
    while float(np.mean(base(z, c=c)[i0] & pr[i0])) > s_d + 1e-12:
        c = round(c + C_STEP, 2)
    return c


def compare(z: Mapping[str, np.ndarray]) -> dict[str, Any]:
    """Size and power of (d), proposal 2 at rank <= 2 (f), the randomised match (fm) and the
    t-line match (fc), with paired differences to (d), on the r grid of panel-power-1."""
    grid = list(pp.R_GRID)
    i0 = grid.index(0.0)
    rl = pp.rules(z)
    d = rl["d"].astype(float)
    s_d = float(d[i0].mean())
    fm, m_star, q = matched_prob(base(z), z["rP"], s_d, i0)
    c = matched_c(z, s_d, i0)
    fc = (base(z, c=c) & (z["rP"] >= 1) & (z["rP"] <= pp.RANK_NEED)).astype(float)
    n = d.shape[1]
    out: dict[str, Any] = {"n": n, "s_d": 100 * s_d, "m_star": m_star, "q": q, "c": c, "r": {}}
    for i, r in enumerate(grid):
        row: dict[str, float] = {}
        for k, v in (("d", d), ("f", rl["f"].astype(float)), ("fm", fm), ("fc", fc)):
            row[k] = 100 * float(v[i].mean())
        for k, v in (("fm", fm), ("fc", fc)):
            diff = 100 * (v[i] - d[i])
            row[f"D_{k}"] = float(diff.mean())
            row[f"se_{k}"] = float(diff.std(ddof=1) / math.sqrt(n))
        out["r"][str(r)] = row
    return out


def reading(res: Mapping[str, Mapping[str, Any]], key: str = "D_fm") -> str:
    """The card's reading at r = 1%."""
    main = [res[g]["r"]["0.01"][key] for g in pp.MAIN]
    allg = [res[g]["r"]["0.01"][key] for g in pp.GATES if g in res]
    if sum(x >= 5 for x in main) >= 2 and not any(x <= -5 for x in allg):
        return "recommend proposal 2"
    if sum(x <= -5 for x in main) >= 2:
        return "full rule more powerful"
    return "no material difference"


def report(res: Mapping[str, Mapping[str, Any]]) -> str:  # pragma: no cover - needs the cache
    lines = [
        "# p2-size-1: proposal 2 against the full rule at matched size (PS, panel-power-1 cache)",
        "",
        "Rates in % of the stored draws; Delta = matched proposal 2 - full rule (d), paired, points"
        " (SE). fm = randomised S-rank cut (main), fc = t line c (secondary), f = rank <= 2 as in"
        " #348.",
        "",
        "| Design | n | size (d) / f / fm / fc | m*, q | c | r | (d) | f | fm | Delta fm (SE) |"
        " fc | Delta fc (SE) |",
        "|---|---:|---|---|---:|---:|---:|---:|---:|---|---:|---|",
    ]
    for g, v in res.items():
        r0 = v["r"]["0.0"]
        for r in R_SHOW:
            x = v["r"][str(r)]
            lines.append(
                f"| {g} | {v['n']} | {r0['d']:.1f} / {r0['f']:.1f} / {r0['fm']:.1f} / "
                f"{r0['fc']:.1f} | {v['m_star']}, {v['q']:.3f} | {v['c']:.2f} | {100 * r:g}% | "
                f"{x['d']:.1f} | {x['f']:.1f} | {x['fm']:.1f} | {x['D_fm']:+.1f} ({x['se_fm']:.1f})"
                f" | {x['fc']:.1f} | {x['D_fc']:+.1f} ({x['se_fc']:.1f}) |"
            )
    lines += [
        "",
        f"Reading at r = 1% (card): main **{reading(res)}**; secondary {reading(res, 'D_fc')}.",
    ]
    return "\n".join(lines) + "\n"


def main() -> None:  # pragma: no cover - needs the cache
    res = {g: compare(pp.load_cell(g, "PS")) for g in pp.GATES}
    (RESULTS / "p2-size-1.json").write_text(json.dumps(res, indent=1))
    (RESULTS / "p2-size-1.md").write_text(report(res))
    print((RESULTS / "p2-size-1.md").read_text())


if __name__ == "__main__":  # pragma: no cover
    main()
