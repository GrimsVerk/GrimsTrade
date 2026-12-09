"""Lane wide-60, post hoc (after the real run; not carded, not a gate, verdict unchanged): W99
`bank-safe-share`'s fit and earlier-dose rank on the rows before and after the 2009 regime cut
(the dry run's regime line flagged the easy side at 2009).

    uv run python -I research/lib/wide60_posthoc.py
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import wide60 as w  # noqa: E402
from snaps import p8_guard, p8path  # noqa: E402
from wide27 import mi, parse_factors  # noqa: E402
from wide28 import Spec, build, fit, parse_daily  # noqa: E402
from wide58 import keep, monthly, parse_p8_csv  # noqa: E402


def main() -> None:  # pragma: no cover - needs the cache
    from grimstrade.cache import cache_root

    root = cache_root()
    parts = {
        s: monthly(
            parse_p8_csv(p8_guard(root / p8path(f"{w.P8}/{s}.csv"), reader="wide60").read_text()),
            10**9,
        )
        for s in ("H.8 B1002NCBAM", "H.8 B1003NCBAM", "H.8 B1020NCBAM")
    }
    d = w.gap_dose(w.combine(parts, w.safe_share))
    with zipfile.ZipFile(root / w.FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / w.DAILY) as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    sp = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=w.ROWS99[0], last=w.ROWS99[1])
    rows = build(mkt, daily, sp)
    for lo, hi, lab in ((0, mi(2008, 12), "1965-08 .. 2008-12"), (mi(2009, 1), 10**9,
                        "2009-01 .. 2025-08")):  # fmt: skip
        sub = keep(rows, lo, hi)
        b, t, n = fit(sub, d, sp)
        ts = [fit(sub, d, sp, k)[1] for k in w.SHIFTS]
        rank = 1 + sum(1 for u in ts if u > t)
        print(
            f"{lab}: b {b:+.3f}, t {t:+.2f}, n {n}; earlier-dose rank {rank}/41, max {max(ts):+.2f}"
        )


if __name__ == "__main__":
    main()
