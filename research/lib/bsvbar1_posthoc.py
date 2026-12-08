"""bsv-bar-1 POST HOC checks (written after the carded run was seen; describe, never decide).

    uv run python -I research/lib/bsvbar1_posthoc.py --log

Why: the one candidate that cleared the mechanism bar, `trend-plus-styles-ew` (z +3.80 at 1x,
+5.50 gross, +1.86 at 2x), contains Seasonal, the premium BSV's own one-month-lag check removes
(survey-4), and its edge falls steeply with the cost priors. So: (1) the two equal-weight
combinations without the Seasonal premia; (2) the cost multiplier at which the candidate's z
falls to the pick bar (4.72) and to the mechanism bar (3.18). Each check is a `robustness` row.
"""

from __future__ import annotations

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bsvbar1 as b  # noqa: E402

OUT = b.REPO / "research" / "results" / "bsv-bar-1-posthoc.json"


def main(log: bool) -> None:  # pragma: no cover - needs the cache
    months, s, _ = b.load()
    drags = {(f, c): b.class_drag(f, c, s[(f, c)], months) for f in b.FACTORS for c in b.CLASSES}
    trends = [("Trend", c) for c in b.CLASSES]
    no_seas = [(f, c) for f in b.STYLES if f != "Seasonal" for c in b.CLASSES]
    tg, td = b.combine([s[k] for k in trends], [drags[k] for k in trends], "ew")
    out: dict[str, object] = {}
    rows: list[str] = []
    stamp = datetime.now(UTC).strftime("%Y-%m-%d %H:%M")
    for name, keys in (
        ("combo-ew-no-seasonal", no_seas),
        ("trend-plus-styles-ew-no-seasonal", no_seas + trends),
    ):
        g, d = b.combine([s[k] for k in keys], [drags[k] for k in keys], "ew")
        res = {}
        for label, mult in (("gross", 0.0), ("x1", 1.0), ("x2", 2.0)):
            a, c = g - mult * d, tg - mult * td
            ok = np.isfinite(a) & np.isfinite(c)
            idx = b.stationary_indices(int(ok.sum()), b.BOOT_DRAWS, b.BOOT_BLOCK, b.SEED)
            res[label] = b.compare(a, c, months, idx)
        out[name] = res
        r1 = res["x1"]
        rows.append(
            f"| {stamp} | {b.IDEA} | POST HOC {name} vs trend-ew (1x costs): d {r1['d']:+.2f} "
            f"SE {r1['se']:.3f} z {r1['z']:+.2f} (gross {res['gross']['z']:+.2f}, 2x "
            f"{res['x2']['z']:+.2f}); d new sample {r1['d_new']:+.2f}, replication "
            f"{r1['d_repl']:+.2f} | robustness | train | {b._date_first(r1['first'])} | "
            f"{b._date_last(r1['last'])} | {r1['sr_cand']:.2f} | - | "
            f"{100 * r1['maxdd_cand']:.1f}% | - |"
        )
    # break-even cost multipliers of the carded candidate
    keys = [(f, c) for f in b.STYLES for c in b.CLASSES] + trends
    g, d = b.combine([s[k] for k in keys], [drags[k] for k in keys], "ew")
    ok = np.isfinite(g) & np.isfinite(tg)
    idx = b.stationary_indices(int(ok.sum()), b.BOOT_DRAWS, b.BOOT_BLOCK, b.SEED)

    def z_at(mult: float) -> float:
        return float(b.compare(g - mult * d, tg - mult * td, months, idx)["z"])

    def cross(target: float) -> float:
        lo, hi = 0.0, 4.0
        if z_at(lo) < target:
            return 0.0
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if z_at(mid) >= target else (lo, mid)
        return (lo + hi) / 2

    be = {"pick": cross(b.PICK_Z), "mech": cross(b.MECH_Z)}
    out["breakeven_multiplier"] = be
    rows.append(
        f"| {stamp} | {b.IDEA} | POST HOC trend-plus-styles-ew vs trend-ew: cost multiplier at "
        f"which z falls to the pick bar 4.72: {be['pick']:.2f}x; to the mechanism bar 3.18: "
        f"{be['mech']:.2f}x (bisection over the card's cost priors) | robustness | train | "
        f"1880-03-01 | 2016-12-31 | - | - | - | - |"
    )
    for row in rows:
        assert row.count("|") == 12, row
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    if log:
        text = b.TRIES.read_text()
        b.TRIES.write_text(text + "\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":  # pragma: no cover
    main(log="--log" in sys.argv[1:])
