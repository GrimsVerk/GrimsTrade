# ruff: noqa
"""One day of the mix's paper record. Prints how many contracts it holds and the hash line, never a price or a score.
usage: paper_day.py PANEL RECORD_DIR [--now ISO]   (--now only for rehearsals on old data)
PANEL must end with the bar that closes at 00:00 UTC today; the decision is written before 12:00 UTC and fills at the close of the 12:00-13:00 bar."""

import json, sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
import numpy as np

sys.path[:0] = ["code", "../wt-crypto/research/lib"]
from perpmix1 import NEED, Bars, commit, targets
from tradfi import is_tradfi

P, R = sys.argv[1], Path(sys.argv[2])
now = (
    datetime.fromisoformat(sys.argv[sys.argv.index("--now") + 1])
    if "--now" in sys.argv
    else datetime.now(UTC)
)
if "--now" in sys.argv and "rehears" not in str(R):
    sys.exit("refused: --now only writes to a rehearsal folder")
t = np.load(P + "/t.npy")
end = datetime.fromtimestamp(int(t[-1]) + 3600, UTC)
today = now.replace(hour=0, minute=0, second=0, microsecond=0)
if end != today:
    sys.exit(
        f"refused: bars end at {end:%Y-%m-%d %H:%M}, want {today:%Y-%m-%d} 00:00 UTC (files not out yet, or a day is missing)"
    )
if now >= today + timedelta(hours=12):
    sys.exit(
        "refused: past 12:00 UTC, the fill bar has opened; this day is skipped, not backfilled"
    )
allsym = json.load(open(P + "/sym.json"))
sym = json.load(open(P + "/uni200.json"))
k = [allsym.index(s) for s in sym]
L = lambda n: np.load(f"{P}/{n}.npy", mmap_mode="r")
s = slice(len(t) - NEED, len(t))
f = lambda n: np.asarray(L(n)[k, s]).T.astype("f8")
wk = (t // 86400 + 3) % 7 >= 5
V = np.asarray(L("v")[k])
lv = V > 0
b = Bars(
    f("c"),
    f("v"),
    f("tb"),
    f("fu"),
    lv.sum(1).astype("f8"),
    (V * wk).sum(1) / np.maximum((lv & wk).sum(1), 1),
    (V * ~wk).sum(1) / np.maximum((lv & ~wk).sum(1), 1),
    np.array([is_tradfi(x) for x in sym]),
)
w = targets(b)
print("contracts held", int((np.abs(w) > 5e-7).sum()), "size", round(float(np.abs(w).sum()), 2))
print(commit(R, end, now, today + timedelta(hours=13), sym, w))
