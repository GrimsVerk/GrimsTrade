"""Lane wide-57, gate W93 `fear-quake` (card pushed before any number:
research/cards/wide-57.md).

W93: SPY log return from the first bar >= T+1 to the first bar >= T+29 on D(T) = the Hill
index (k = 25) of the positive daily log changes of the US equity implied-volatility index (P10 a)
close among the 252 US equity implied-volatility index (P10 a) bars ending
at T (the Gutenberg-Richter b-value is 1 / D); controls rv4, rv52, c4, c52 of SPY; NW 4 over
weeks. Predicted b > 0 (a heavier upper tail of fear jumps carries a jump-tail premium).
R93 (only after a pass): the same dose, outcome the mean of EFA's and EEM's returns.

The design is W88's (`wide54.py`, helpers of `wide53.py`) with the dose and timing swapped.

    DRY=1 uv run python -I research/lib/wide57.py   # counts, acf, rho_k, regime lines, screen
    uv run python -I research/lib/wide57.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import json
import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from snaps import IV_INDEX, VOLVOL_INDEX  # noqa: E402

sys.path.insert(0, str(HERE.parents[1] / "src"))

import snaps  # noqa: E402
import wide53 as w  # noqa: E402
from wide27 import null_stats  # noqa: E402
from wide28 import fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SEED93 = 5393
K, WIN = 25, 252
W93_FIRST, W93_LAST = date(1994, 2, 4), date(2025, 9, 26)
R93_FIRST = date(2004, 5, 7)
SPEC = w.SPEC  # rv4, rv52, c4, c52; NW 4
Rows = w.Rows


def hill(x: Sequence[float] | np.ndarray, k: int = K) -> float:
    """Hill index of the upper tail of the positive values of x: mean of the k largest logs
    minus the log of the (k+1)-th largest. NaN if fewer than k+1 positive values."""
    u = np.sort(np.asarray([v for v in x if v > 0], dtype=float))[::-1]
    if len(u) < k + 1:
        return math.nan
    return float(np.mean(np.log(u[:k])) - math.log(u[k]))


def skew(x: Sequence[float] | np.ndarray) -> float:
    a = np.asarray(x, dtype=float)
    s = a.std()
    return float(np.mean((a - a.mean()) ** 3) / s**3) if s > 0 else math.nan


def daily_stat(
    px: w.Px, stat: Callable[[np.ndarray], float], win: int = WIN, loss: bool = False
) -> dict[date, float]:
    """stat over the `win` daily log changes ending at each bar (bars i-win+1 .. i).
    With `loss`, the changes are negated (losses as positive values)."""
    r = np.diff(np.log(np.asarray(px.c)))
    if loss:
        r = -r
    out: dict[date, float] = {}
    for i in range(win, len(px.c)):
        out[px.days[i]] = stat(r[i - win : i])
    return out


def weekly(daily: Mapping[date, float]) -> tuple[dict[int, float], dict[int, date]]:
    """Week index -> value at the last bar of the week, and that bar's date (T)."""
    d: dict[int, float] = {}
    when: dict[int, date] = {}
    for day in sorted(daily):
        v = daily[day]
        if math.isnan(v):
            continue
        d[w.wk(day)], when[w.wk(day)] = v, day
    return d, when


def rows_from(
    pxs: Sequence[w.Px],
    when: Mapping[int, date],
    first: date,
    last: date,
    start: int = 1,
    end: int = 29,
    kind: str = "ret",
    ctrl_px: w.Px | None = None,
    extra: Callable[[date], dict[str, float] | None] | None = None,
) -> Rows:
    """As `wide53.rows_for`, with the outcome window starting at T+`start`."""
    out: Rows = {}
    cp = ctrl_px or pxs[0]
    for m, t in sorted(when.items()):
        if t < first or t > last:
            continue
        c = w.ctrl_at(cp, t)
        if c is None:
            continue
        if extra is not None:
            e = extra(t)
            if e is None:
                continue
            c = {**c, **e}
        ys = []
        for px in pxs:
            r = w.window(px, t, start, end)
            y = w.outcome(r, kind) if r is not None else None
            if y is None:
                break
            ys.append(y)
        if len(ys) == len(pxs):
            out[m] = (float(np.mean(ys)), c)
    return out


def parse_volvol(text: str, last: date = w.LAST_DAY) -> w.Px:
    days, c = [], []
    for row in csv.DictReader(io.StringIO(text)):
        d = datetime.strptime(row["DATE"], "%m/%d/%Y").date()
        v = row.get(snaps.p10_name(VOLVOL_INDEX), "")
        if d <= last and v not in ("", ".") and (not days or d > days[-1]):
            days.append(d)
            c.append(float(v))
    return w.Px(days, c)


def level_at(px: w.Px, name: str) -> Callable[[date], dict[str, float] | None]:
    def f(t: date) -> dict[str, float] | None:
        i = px.idx_le(t)
        if i is None or t - px.days[i] > timedelta(days=7):
            return None
        return {name: math.log(px.c[i])}

    return f


def corr_level(
    d: Mapping[int, float], rows: Rows, when: Mapping[int, date], px: w.Px
) -> tuple[float, int]:
    f = level_at(px, "x")
    pairs = []
    for m in rows:
        v = f(when[m])
        if v is not None and m in d:
            pairs.append((d[m], v["x"]))
    a = np.array(pairs)
    return float(np.corrcoef(a[:, 0], a[:, 1])[0, 1]), len(a)


def report(
    g: w.Gate, res: dict, cells: list[tuple[str, float, float, int]], rep: str
) -> str:  # pragma: no cover
    text = w.report(g, res, cells, "log return", rep)
    text = text.replace("research/cards/wide-53.md", "research/cards/wide-57.md").replace(
        "research/lib/wide53.py", "research/lib/wide57.py (helpers of wide53.py)"
    )
    old = "CFTC TFF zips; Yahoo daily files cached 2026-11-12, read as cached, no new"
    new = (
        "US equity implied-volatility index (P10 a) and implied-volatility-of-volatility index "
        "(P10 b) histories cached 2026-11-12; Yahoo daily files cached"
    )
    text = text.replace(old, new)
    old2 = (
        "Yahoo request; US equity implied-volatility index (P10 a) history cached 2026-11-12), read"
    )
    return text.replace(old2, "2026-11-12, read as cached, no new Yahoo request), read")


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    iv = w.parse_p10((root / snaps.p10_index(IV_INDEX)).read_text())
    volvol = parse_volvol((root / snaps.p10_index(VOLVOL_INDEX)).read_text())
    spy = w.yahoo(root, "SPY")

    d93, when93 = weekly(daily_stat(iv, hill))
    rows93 = rows_from([spy], when93, W93_FIRST, W93_LAST)
    cv, nv = corr_level(d93, rows93, when93, iv)
    cvv, nvv = corr_level(d93, rows93, when93, volvol)
    head = [
        f"US equity implied-volatility index (P10 a) bars {len(iv.days)} ({iv.days[0]} .. "
        f"{iv.days[-1]}); implied-volatility-of-volatility index (P10 b) bars {len(volvol.days)} "
        f"({volvol.days[0]} .. {volvol.days[-1]}); SPY bars {len(spy.days)} "
        f"({spy.days[0]} .. {spy.days[-1]})",
        f"corr(D, ln US equity implied-volatility index (P10 a) at T) {cv:+.3f} ({nv} rows); "
        f"corr(D, ln implied-volatility-of-volatility index (P10 b) at T) {cvv:+.3f} "
        f"({nvv} rows)",
        w.screen_line(
            "weekly Hill index of US equity implied-volatility index (P10 a) rises, first "
            "differences",
            [d93[m] for m in sorted(d93)],
        ),
    ]
    g = w.Gate("W93", "fear-quake", rows93, d93, SEED93, head)
    g.head += w.dose_head(g, (date(2009, 1, 1), date(2017, 1, 1)))
    text = "\n".join(["## W93", *g.head])
    print(text)
    if DRY:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "wide-57-dry.md").write_text(
            "# wide-57 dry run (W93): no outcome statistic\n\n" + text + "\n"
        )
        return

    res = w.run_gate(g)
    cells: list[tuple[str, float, float, int]] = []

    def cell(
        label: str,
        sp: w.Spec = SPEC,
        d: Mapping[int, float] = d93,
        end: int = 29,
        kind: str = "ret",
        first: date = W93_FIRST,
        last: date = W93_LAST,
        drop: Callable[[date], bool] | None = None,
        extra: Callable[[date], dict[str, float] | None] | None = None,
    ) -> None:
        rr = rows_from([spy], when93, first, last, 1, end, kind, extra=extra)
        if drop:
            rr = {m: x for m, x in rr.items() if not drop(when93[m])}
        cells.append((label, *fit(rr, d, sp)))

    d13, _ = weekly(daily_stat(iv, lambda x: hill(x, 13)))
    d50, _ = weekly(daily_stat(iv, lambda x: hill(x, 50)))
    dsk, _ = weekly(daily_stat(iv, skew))
    dspy, _ = weekly(daily_stat(spy, hill, loss=True))  # keyed by the same week index
    cell("1. Horizon 1 week (bars T+1 .. T+8; NW 0)", replace(SPEC, lags=0), end=8)
    cell("2. Horizon 13 weeks (T+1 .. T+92; NW 12)", replace(SPEC, lags=12), end=92)
    cell("3. No rv52", replace(SPEC, ctrl=("rv4", "c4", "c52")))
    cell("4. No controls", replace(SPEC, ctrl=()))
    cell(
        "5. ln US equity implied-volatility index (P10 a) at T added as a control",
        replace(SPEC, ctrl=(*w.CTRL, "lniv")),
        extra=level_at(iv, "lniv"),
    )
    cell(
        "6. ln implied-volatility-of-volatility index (P10 b) at T added as a control (rows from "
        "2007-03)",
        replace(SPEC, ctrl=(*w.CTRL, "lnvolvol")),
        first=date(2007, 3, 2),
        extra=level_at(volvol, "lnvolvol"),
    )
    cell("7. k = 13", d=d13)
    cell("8. k = 50", d=d50)
    cell(
        "9. A10: skewness of 252 daily US equity implied-volatility index (P10 a) log changes as "
        "the dose",
        d=dsk,
    )
    cell("10. Price-tail twin: Hill (k 25) of 252 daily SPY log losses as the dose", d=dspy)
    cell("11a. Rows 1994-02 .. 2009-12", last=date(2009, 12, 31))
    cell("11b. Rows 2010-01 .. 2025-09", first=date(2010, 1, 1))
    cell(
        "12. Without rows 2008-09 .. 2009-06",
        drop=lambda t: date(2008, 9, 1) <= t <= date(2009, 6, 30),
    )
    cell(
        "13. Without rows 2020-02 .. 2020-06",
        drop=lambda t: date(2020, 2, 1) <= t <= date(2020, 6, 30),
    )
    cell("14. Variance cell: ln RV of SPY (no predicted sign; ln-variance units)", kind="lnrv")

    rep = "not run (the gate failed)"
    if res["pass"]:
        efa, eem = w.yahoo(root, "EFA"), w.yahoo(root, "EEM")
        rr = rows_from([efa, eem], when93, R93_FIRST, W93_LAST, ctrl_px=efa)
        rep = "R93 (same dose -> mean of EFA and EEM) " + w.replicate(rr, d93, SEED93)
    out = report(g, res, cells, rep)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "fear-quake.md").write_text(out)
    print(out)
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("ts_")}, default=str))
    print("null", null_stats(res["ts_shift"]))


if __name__ == "__main__":  # pragma: no cover
    main()
