# ruff: noqa
"""Scramble every bar after a date, rebuild inputs and positions, and compare everything up to that date. usage: peek.py FEAT SCRAMBLED BAR [policy.pkl]"""

import sys

sys.path.insert(0, "code")
from ev import *

A, B, k = Data(sys.argv[1]), Data(sys.argv[2]), int(sys.argv[3])
g = np.load(sys.argv[1] + "/g.npy")
n = int((g <= k).sum())
bad = {}
print(
    "grid rows compared",
    n,
    "of",
    A.G,
    "| list same",
    bool((A.S[:n] == B.S[:n]).all()),
    "| later rows changed",
    bool((A.S[n + 8 :] != B.S[n + 8 :]).any()),
)
for q in A.names:
    d = float(np.abs(A.feat(q)[:n] - B.feat(q)[:n]).max())
    bad[q] = d
    ch = float(np.abs(A.feat(q)[n + 8 :] - B.feat(q)[n + 8 :]).mean())
    assert ch > 0, q
print("largest change before the date", max(bad.values()), [q for q, v in bad.items() if v > 1e-3])
W1, W2 = mix(A), mix(B)
print("mix positions: largest change", float(np.abs(W1[:n] - W2[:n]).max()))
if len(sys.argv) > 4:
    from frozen import positions

    W1, W2 = positions(A, sys.argv[4]), positions(B, sys.argv[4])
    print(
        "policy positions: largest change",
        float(np.abs(W1[:n] - W2[:n]).max()),
        "after",
        float(np.abs(W1[n + 8 :] - W2[n + 8 :]).max()),
    )
