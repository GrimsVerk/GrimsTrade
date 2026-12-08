"""Lane wide-54, gate W88 `dealer-cushion` (card pushed before any number:
research/cards/wide-54.md).

W88: SPY log return from the first bar >= T+7 to the first bar >= T+35 on D(T) = dealers'
(long - short) / open interest in E-mini S&P 500 futures (CFTC TFF 13874A, report date T);
controls rv4, rv52, c4, c52; NW 4 over weeks. Predicted b > 0 (dealers holding more of the
customers' net selling are paid a higher return later). R88 (only after a pass): the same on
CME Bitcoin futures (133741) and BTC-USD.

The design is W86's (`wide53.py`) with the dose swapped; its helpers are imported.

    DRY=1 uv run python -I research/lib/wide54.py   # counts, acf, rho_k, regime lines, screens
    uv run python -I research/lib/wide54.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import json
import math
import os
import sys
import zipfile
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import replace
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import wide53 as w  # noqa: E402
from snaps import IV_INDEX, p10_index  # noqa: E402
from wide11_events import dropped  # noqa: E402
from wide27 import null_stats  # noqa: E402
from wide28 import fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
ES, ES_CONS, NQ, BTC = "13874A", "13874+", "209742", "133741"
CORE = w.CORE  # 2y, 5y, 10y, bond futures
SEED88 = 5388
W88_FIRST, W88_LAST = date(2008, 6, 17), date(2025, 9, 23)
R88_FIRST = date(2020, 4, 14)
SPEC = w.SPEC
COLS = {
    **w.TFF_COLS,
    "am_l": "Asset_Mgr_Positions_Long_All",
    "am_s": "Asset_Mgr_Positions_Short_All",
}


def parse_tff(
    rows: Iterable[Mapping[str, str]], codes: Sequence[str], last: date = w.LAST_DAY
) -> dict[str, dict[date, w.Pos]]:
    """As `wide53.parse_tff`, with asset managers' columns too."""
    out: dict[str, dict[date, w.Pos]] = {c: {} for c in codes}
    for raw in rows:
        row = {k.strip(): v for k, v in raw.items() if k}
        code = row.get("CFTC_Contract_Market_Code", "").strip()
        if code not in out:
            continue
        d = w.tff_date(row["Report_Date_as_YYYY-MM-DD"])
        if d > last or dropped(d):
            continue
        out[code][d] = {k: w._f(row, col) for k, col in COLS.items()}
    return out


def load_tff(root: Path, codes: Sequence[str]) -> dict[str, dict[date, w.Pos]]:  # pragma: no cover
    out: dict[str, dict[date, w.Pos]] = {c: {} for c in codes}
    for zp in sorted((root / w.TFF_DIR).glob("*.zip")):
        with zipfile.ZipFile(zp) as z:
            for name in z.namelist():
                rd = csv.DictReader(io.TextIOWrapper(z.open(name), "latin-1"))
                for c, v in parse_tff(rd, codes).items():
                    out[c].update(v)
    return out


def report(
    g: w.Gate, res: dict, cells: list[tuple[str, float, float, int]], rep: str
) -> str:  # pragma: no cover
    text = w.report(g, res, cells, "log return", rep)
    return text.replace("research/cards/wide-53.md", "research/cards/wide-54.md").replace(
        "research/lib/wide53.py", "research/lib/wide54.py (helpers of wide53.py)"
    )


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    pos = load_tff(root, (ES, ES_CONS, NQ, BTC, *CORE))
    spy = w.yahoo(root, "SPY")

    d88, when88 = w.net_share(pos, (ES,), group="dea")
    rows88 = w.rows_for([spy], when88, W88_FIRST, W88_LAST)
    long_share = np.mean([d88[m] > 0 for m in rows88])
    es = pos[ES]
    head = [
        f"TFF E-mini S&P 500 reports {len(es)} ({min(es)} .. {max(es)}); SPY bars "
        f"{len(spy.days)} ({spy.days[0]} .. {spy.days[-1]})",
        f"share of gate rows with dealers net long {long_share:.2f}",
        w.screen_line(
            "E-mini dealers' net / OI, weekly, first differences", [d88[m] for m in sorted(d88)]
        ),
    ]
    g = w.Gate("W88", "dealer-cushion", rows88, d88, SEED88, head)
    g.head += w.dose_head(g, (date(2017, 1, 1), date(2009, 1, 1)))
    text = "\n".join(["## W88", *g.head])
    print(text)
    if DRY:
        RESULTS.mkdir(exist_ok=True)
        (RESULTS / "wide-54-dry.md").write_text(
            "# wide-54 dry run (W88): no outcome statistic\n\n" + text + "\n"
        )
        return

    res = w.run_gate(g)
    cells: list[tuple[str, float, float, int]] = []
    iv_px = w.parse_p10((root / p10_index(IV_INDEX)).read_text())

    def lniv(t: date) -> dict[str, float] | None:
        i = iv_px.idx_le(t)
        return None if i is None else {"lniv": math.log(iv_px.c[i])}

    def cell(
        label: str,
        sp: w.Spec = SPEC,
        d: Mapping[int, float] = d88,
        when: Mapping[int, date] = when88,
        end: int = 35,
        kind: str = "ret",
        first: date = W88_FIRST,
        last: date = W88_LAST,
        drop: Callable[[date], bool] | None = None,
        pxs: Sequence[w.Px] = (spy,),
        extra: Callable[[date], dict[str, float] | None] | None = None,
    ) -> None:
        rr = w.rows_for(pxs, when, first, last, end, kind, ctrl_px=pxs[0], extra=extra)
        if drop:
            rr = {m: x for m, x in rr.items() if not drop(when[m])}
        cells.append((label, *fit(rr, d, sp)))

    nq, when_nq = w.net_share(pos, (NQ,), group="dea")
    cons, _ = w.net_share(pos, (ES_CONS,), group="dea")
    am, _ = w.net_share(pos, (ES,), group="am")
    tsy, when_t = w.net_share(pos, CORE, group="dea")
    cell("1. Horizon 1 week (bars T+7 .. T+14; NW 0)", replace(SPEC, lags=0), end=14)
    cell("2. Horizon 13 weeks (NW 12)", replace(SPEC, lags=12), end=98, last=date(2025, 7, 22))
    cell("3. No rv52", replace(SPEC, ctrl=("rv4", "c4", "c52")))
    cell("4. No controls", replace(SPEC, ctrl=()))
    cell("5. Nasdaq-100 mini dealers -> QQQ", d=nq, when=when_nq, pxs=(w.yahoo(root, "QQQ"),))
    cell("6a. Rows 2008-06 .. 2017-01", last=date(2017, 1, 31))
    cell("6b. Rows 2017-02 .. 2025-09", first=date(2017, 2, 1))
    cell(
        "7. Without rows 2008-09 .. 2009-06",
        drop=lambda t: date(2008, 9, 1) <= t <= date(2009, 6, 30),
    )
    cell("8. S&P 500 consolidated (13874+) dealers as the dose", d=cons)
    cell("9. Asset managers' net / OI as the dose (predicted b < 0)", d=am)
    cell(
        "10. Bond twin: Treasury dealers' net -> TLT (inventory reading b < 0)",
        d=tsy,
        when=when_t,
        pxs=(w.yahoo(root, "TLT"),),
    )
    cell(
        "11. ln US equity implied-volatility index (P10 a) added as a control",
        replace(SPEC, ctrl=(*w.CTRL, "lniv")),
        extra=lniv,
    )
    cell("12. Variance cell: ln RV of SPY (no predicted sign; ln-variance units)", kind="lnrv")

    rep = "not run (the gate failed)"
    if res["pass"]:
        btc = w.yahoo(root, "BTC-USD")
        db, when_b = w.net_share(pos, (BTC,), group="dea")
        rb = w.rows_for([btc], when_b, R88_FIRST, W88_LAST)
        rep = "R88 (CME Bitcoin dealers -> BTC-USD) " + w.replicate(rb, db, SEED88)
    out = report(g, res, cells, rep)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "dealer-cushion.md").write_text(out)
    print(out)
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("ts_")}, default=str))
    print("null", null_stats(res["ts_shift"]))


if __name__ == "__main__":  # pragma: no cover
    main()
