"""ownvol-invested-1, post hoc (uncarded, written after the verdict): the `tsmom12` sleeve's own
return per unit of risk in the re-entry phase (182 days after the first invested week that
follows >= 4 flat weeks) against its other invested days, on US-A, US-B, the six and pooled-41.
Description only, no test, no selection.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/ownvolinv1_posthoc.py

Writes research/results/ownvol-invested-1-posthoc.md. Uses `ownvolinv1.py` unchanged.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fastcap1 as fc  # noqa: E402
import kfair1 as kf  # noqa: E402
import ownvolinv1 as ov  # noqa: E402


def split(
    o: np.ndarray, x: np.ndarray, held: np.ndarray, start: int, sl: slice, ann: float
) -> dict[str, float]:
    sg = ov.week_sigmas(o, x, held, start)
    ph = ov.phase_mask(o, sg)[sl]
    xs, inv = x[sl], held[sl] > 0
    out: dict[str, float] = {}
    for tag, m in (("phase", inv & ph), ("other", inv & ~ph)):
        v = xs[m]
        mu, sd = float(v.mean() * ann), float(v.std(ddof=1) * math.sqrt(ann))
        out[f"{tag} mean"], out[f"{tag} vol"] = mu, sd
        out[f"{tag} sharpe"] = mu / sd if sd > 0 else math.nan
        out[f"{tag} days"] = float(m.sum())
    return out


def main() -> None:
    res: dict[str, dict[str, float]] = {}
    fr, _ = fc.us()
    start = next(i for i, d in enumerate(fr.days) if fr.gross[i] > 0 and d.weekday() < 5)
    o = kf.ords_of(fr.days)
    for key, win in (("US-A", ov.US_A), ("US-B", ov.US_B)):
        res[key] = split(o, fr.ex, fr.gross, start, fr.sl(*win), 365.0)
    f6, info = fc.six()
    held = np.concatenate([[0.0], f6.gross[:-1]])
    res["six"] = split(kf.ords_of(f6.days), f6.ex, held, int(info["first_invested"]),
                       f6.sl(*ov.SIX), 365.0)  # fmt: skip
    import pooled1 as p1
    import pooled1_core as pc
    import volreset1 as vr

    per = []
    for name, grp, days, px in p1.load_all():
        d = np.array([x.toordinal() for x in days], dtype=np.int64)
        mk = pc.run_market(name, grp, d, px)
        x, g, st = mk.daily["tsmom12"], mk.pos["tsmom12"], mk.start
        s0 = int(np.flatnonzero(np.isfinite(vr.session_sigma52(d, x, st)))[0]) + fc.LAG
        per.append(split(d, x, g, st, slice(s0, len(d)), 252.0))
    keys = list(per[0])
    res["pooled-41 (mean of markets)"] = {k: float(np.nanmean([p[k] for p in per])) for k in keys}
    res["pooled-41 (mean of markets)"]["markets phase sharpe > other"] = float(
        sum(1 for p in per if p["phase sharpe"] > p["other sharpe"])
    )
    out = [
        "# ownvol-invested-1, post hoc: the sleeve's return per risk after re-entries",
        "",
        "Uncarded, written after the verdict (`lib/ownvolinv1_posthoc.py`). The `tsmom12` "
        "sleeve's own daily excess on invested days in each scored window, split into the "
        "re-entry phase (182 days from the Monday of the first invested week after >= 4 flat "
        "weeks) and other invested days. Annualised mean, vol and their ratio. Description only.",
        "",
        "| Set | Phase: mean | vol | mean / vol | days | Other: mean | vol | mean / vol | days |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for k, r in res.items():
        out.append(
            f"| {k} | {r['phase mean']:.2%} | {r['phase vol']:.2%} | {r['phase sharpe']:.2f} | "
            f"{r['phase days']:.0f} | {r['other mean']:.2%} | {r['other vol']:.2%} | "
            f"{r['other sharpe']:.2f} | {r['other days']:.0f} |"
        )
    pm = res["pooled-41 (mean of markets)"]
    out += ["", f"Pooled-41: phase mean / vol above other days in "
            f"{pm['markets phase sharpe > other']:.0f} of {len(per)} markets."]  # fmt: skip
    text = "\n".join(out) + "\n"
    (ov.RESEARCH / "results" / f"{ov.IDEA}-posthoc.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
