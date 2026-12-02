"""calm-drag-2, post hoc and uncarded (asked for by the PR #269 review): forward vol relative to
the forecasts on the day, on Part A's day populations. Not a test, nothing selectable.

    GRIMSTRADE_DATA=<cache root> uv run python -I research/lib/calmdrag2_posthoc.py

Per market and group (spike / non-spike, calm / all days): medians of the sleeve's sigma52 and
ewma10, the index's own sigma52, the mean share of the past 364 days with the sleeve invested,
and the medians of 1- and 3-month forward vol divided by sigma52 and by ewma10 on the day. Printed
as the mean over markets of the per-market medians (the reviewer's statistic). Writes
research/results/calm-drag-2-posthoc.md.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import calmdrag2 as cd  # noqa: E402
import fastcap1 as fc  # noqa: E402
import fastcap_stocks1 as fs  # noqa: E402

COLS = ("idx s52", "invested", "s52", "ewma10", "v30/s52", "v91/s52", "v30/ewma10", "v91/ewma10")


def market_rows(days: list, px: np.ndarray, name: str) -> dict[tuple[str, str], list[float]]:  # type: ignore[type-arg]
    got = fs.market_frame(name, days, px)
    assert got is not None
    fr, level, start = got
    win = fs.scored_window(start, fr.days[-1])
    assert win is not None
    wins = fs.counted(fc.fast_falls(fr.days, level), win)
    calm = fc.calm_mask(fr, win, wins)
    ew, s52 = fr.fast["ewma10"], fr.sig52
    is52 = cd.index_sigma52(days, px, fr.days)
    fl = cd.flags(ew, s52, cd.trend_m(level, is52))
    inv = np.convolve((fr.gross > 0).astype(float), np.ones(364), "full")[: len(fr.days)] / 364
    sl = fr.sl(*win)
    i = np.arange(len(fr.days))
    base = (i >= sl.start) & (i + max(cd.HORIZONS) + 1 < sl.stop) & (fr.gross > 0) & fl.valid
    v30, v91 = cd.forward_vol(fr.ex, 30), cd.forward_vol(fr.ex, 91)
    out = {}
    for pop, mk in (("calm", base & calm), ("all", base)):
        for g, gm in (("spike", fl.spike), ("non-spike", ~fl.spike)):
            m = mk & gm
            out[(pop, g)] = [
                float(np.median(is52[m])),
                float(np.mean(inv[m])),
                float(np.median(s52[m])),
                float(np.median(ew[m])),
                float(np.median(v30[m] / s52[m])),
                float(np.median(v91[m] / s52[m])),
                float(np.median(v30[m] / ew[m])),
                float(np.median(v91[m] / ew[m])),
            ]
    return out


def main() -> None:
    import pooled1 as p1

    sets = {"nonus23": p1.load_indices(), "us10": p1.load_us10()}
    lines = [
        "# calm-drag-2, post hoc (uncarded, review-requested): forward vol against the forecasts",
        "",
        "Written by `lib/calmdrag2_posthoc.py`. Part A's populations (sleeve invested at D, scored "
        "window, D + 183 inside it). Each cell: the mean over markets of the per-market median "
        "(`invested`: mean share of the past 364 days with the sleeve invested). `idx s52` = the "
        "index's own 52-week sigma; `s52`, `ewma10` = the sleeve's forecasts; `v30`, `v91` = the "
        "sleeve's realised vol over D + 2 .. D + 31 and D + 2 .. D + 92 (annualised).",
        "",
        "| Set | Population | Group | " + " | ".join(COLS) + " |",
        "|---|---|---|" + "---:|" * len(COLS),
    ]
    for st, rows in sets.items():
        acc: dict[tuple[str, str], list[list[float]]] = {}
        for name, _grp, days, px in rows:
            for key, v in market_rows(days, px, name).items():
                acc.setdefault(key, []).append(v)
        for (pop, g), vals in acc.items():
            mean = np.array(vals).mean(axis=0)
            cells = [f"{x:.1%}" if j < 4 else f"{x:.2f}" for j, x in enumerate(mean)]
            cells[1] = f"{mean[1]:.2f}"
            lines.append(f"| {st} | {pop} | {g} | " + " | ".join(cells) + " |")
    txt = "\n".join(lines) + "\n"
    (cd.RESEARCH / "results" / "calm-drag-2-posthoc.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
