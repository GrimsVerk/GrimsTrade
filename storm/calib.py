"""Width and tails of every interval the contest scores (1 minute to a day), set on a stretch the size model had not seen.
usage: calib.py FMT MODEL_CUT CAL_FROM CAL_TO SAVE_AS_CUT ASSETS   (needs CAL_TO <= SAVE_AS_CUT and MODEL_CUT <= CAL_FROM)"""

import sys, zlib
import numpy as np
from scipy.optimize import minimize
from storm import *
import shape


def states(assets, seas, end, i_from):
    """filter states of all assets, seasons given, bars before `end` only"""
    S = {}
    P = {}
    for a in dict.fromkeys(["BTC", "ETH"] + list(assets)):
        px = Px(a, end=end)
        sec = sec_load(a, px.t0, px.n)
        sec = sec if np.isfinite(sec[-1000:, 0]).any() else None
        S[a] = State(px, seas(a), sec, max(0, px.cols(i_from)))
        P[a] = px
    return P, S


def calibrate(fmt, mcut, a0, a1, cut, assets, every=None, tag=""):
    assert minute(a1) <= minute(cut) and minute(mcut) <= minute(a0)
    m = Storm(fmt, mcut, tag)
    F = FMT[fmt]
    P, S = states(assets, m.season, minute(a1), minute(a0) - 75 * 1440)
    C = dict(b={}, g={}, mix=dict(p=0.45, pg=0.0, b=0.45, half=60.0))
    every = every or (30 if fmt == "1h" else 60)
    for a in assets:
        px = P[a]
        g = prompts(px, fmt, minute(a0), minute(a1), every, zlib.crc32(a.encode()) % 997)
        bv = {b: bvol_state(b, px.t0, px.n) for b in ("BTC", "ETH")}
        R = m.prepare(a, g, S, bv, px)
        s, tau, i = R["s"], R["tau"], R["a"]
        k = (g - px.t0)[:, None] + F["inc"] * np.arange(F["steps"] + 1)[None]
        y = np.diff(np.log(px.c[k]), axis=1)
        v2 = s * s
        cs = np.c_[np.zeros(len(g)), np.cumsum(v2, 1)]
        t2 = np.c_[np.zeros(len(g)), np.cumsum(v2 * tau, 1)]
        cy = np.c_[np.zeros(len(g)), np.cumsum(y, 1)]
        w = 1 / np.sqrt(s.mean(1))[:, None]
        for kind, ks in (("b", LV[fmt]), ("g", GAPS[fmt])):
            for q in ks:
                e = np.arange(F["steps"] // q + 1) * q if kind == "b" else np.array([0, q])
                Y = np.abs(np.diff(cy[:, e], axis=1))
                ss = np.sqrt(np.diff(cs[:, e], axis=1))
                tt = np.diff(t2[:, e], axis=1) / np.diff(cs[:, e], axis=1)
                x = np.log1p((e[:-1] + q / 2) / 12.0)[None]
                if Y.size > 4e5:
                    j = np.random.default_rng(0).choice(Y.shape[1], max(4, int(4e5 / len(Y))), replace=False)
                    Y, ss, tt, x = Y[:, j], ss[:, j], tt[:, j], x[:, j]
                sl = 1.0 if kind == "b" and q < F["steps"] // 2 else 0.0

                def f(p):
                    return (
                        (w * shape.crps(Y, ss * np.exp(p[0] + sl * p[1] * x), np.clip(tt * p[2] + p[3], 0, 1.25))).mean() * 1e5
                        + 3 * (p[2] - 1) ** 2 * 0.02
                        + 0.02 * p[3] ** 2
                    )

                r = minimize(f, [0.0, 0.0, 0.9, 0.0], method="Powell", options=dict(xtol=1e-3, ftol=1e-7))
                base = f([0, 0, 1, 0])
                C[kind][(i, q)] = r.x * np.array([1, sl, 1, 1])
                print(a, fmt, kind, q, np.round(r.x, 3), f"gain {100 * (1 - r.fun / base):.3f}%", flush=True)
    with open(f"{W}/calib_{fmt}_{cut}{tag}.pkl", "wb") as h:
        pickle.dump(C, h)


if __name__ == "__main__":
    calibrate(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6].split(","), tag=sys.argv[7] if len(sys.argv) > 7 else "")
