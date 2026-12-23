"""Stricter peeking test, written by an independent critic. Noise goes into the RAW meter series (before cleaning) and into every array of every weather file.
Day-ahead rows: meter known to 16:45, weather to 17:00. Intraday rows: meter known to HH:15 sharp.   peek_raw.py SITE CUT(UTC, 17:00) ..."""

import sys
import warnings

import numpy as np
import pandas as pd

import clean
import feat

warnings.filterwarnings("ignore")
D1 = np.timedelta64(1, "D")
M = np.timedelta64(1, "m")
L0, W0 = clean.load, feat.load_day


def loader(cut):
    def ld(mode, d, k):
        z = W0(mode, d, k)
        if z is None:
            return None
        z, q = z
        r = np.random.default_rng(abs(hash((mode, str(d)))) % 2**32)
        d = np.datetime64(d, "D")
        o = {x: z[x] for x in z.files}
        if mode in ("da", "cl", "ge"):
            if (d - D1).astype("M8[m]") + 17 * 60 * M <= cut:
                return z, q
            for x in o:
                if x not in ("ks", "hs"):
                    o[x] = r.uniform(0, 250, o[x].shape).astype(o[x].dtype)
        else:
            late = d.astype("M8[m]") + (o["hs"].astype(int) * 60 + 15) * M > cut
            if not late.any():
                return z, q
            for x in o:
                if x not in ("ks", "hs"):
                    v = o[x].astype("f4").copy()
                    n = v[:, late].shape
                    v[:, late] = r.uniform(0, 250, n) if x != "f" else r.uniform(-9, 9, n)
                    o[x] = v.astype(o[x].dtype)
        return o, q

    return ld


def meter(cut):
    def f(i, s=False):
        x = L0(i, False).copy()
        c = clean.CLOCK[i]
        u = pd.Series(pd.NaT, x.index)
        a = x.index < clean.SW
        for m, k in ((a, c[0]), (~a, c[1])):
            u[m] = clean.utc(x.index[m], k)
        k = (u.values + np.timedelta64(5, "m") > cut) | u.isna().values & (
            x.index.values > cut + D1
        )  # 5-minute (or 15-minute) sample that ends after the cut
        x[k] = np.random.default_rng(5).uniform(0, clean.CAP[i], k.sum()).astype("f4")
        return x

    return f


def same(x, y):
    return np.isclose(x, y, rtol=1e-4, atol=1e-5) | (np.isnan(x) & np.isnan(y))


if __name__ == "__main__":
    i = int(sys.argv[1])
    K = clean.SITE[i]
    P0 = feat.LOC[K]
    for cs in sys.argv[2:]:  # small sample: 45 days before the cut to 6 days after it
        cut = np.datetime64(cs, "m")
        feat.LOC[K] = (*P0[:2], str(cut.astype("M8[D]") - 45), str(cut.astype("M8[D]") + 6))
        A = feat.build(i)
        for nm, mc in (("day-ahead", cut - 15 * M), ("intraday", cut + 15 * M)):
            wc = cut if nm == "day-ahead" else cut + 15 * M
            clean.load = meter(mc)
            feat.load_day = loader(wc)
            C = feat.build(i)
            clean.load = L0
            feat.load_day = W0
            j = pd.Index(A["t"]).intersection(pd.Index(C["t"]))
            a = pd.Index(A["t"]).get_indexer(j)
            c = pd.Index(C["t"]).get_indexer(j)
            t = j.values
            iss = (
                (feat.wday(t) - D1).astype("M8[m]") + 17 * 60 * M
                if nm == "day-ahead"
                else (t - 75 * M).astype("M8[h]").astype("M8[m]") + 15 * M
            )
            row = iss <= wc
            lastrow = iss == iss[row].max()
            XA = np.concatenate(
                [A["X"], A["XD"], A["G"][:, None], A["pc"][:, None]]
                + ([A["XJ"]] if nm == "intraday" else []),
                1,
            )[a]
            XC = np.concatenate(
                [C["X"], C["XD"], C["G"][:, None], C["pc"][:, None]]
                + ([C["XJ"]] if nm == "intraday" else []),
                1,
            )[c]
            N = [
                *A["names"],
                *[f"d{x}" for x in range(24)],
                "G",
                "pc",
                *(A["nj"] if nm == "intraday" else []),
            ]
            s = same(XA, XC)
            al = pd.Index(A["t"])
            early = (
                ((feat.wday(A["t"]) - D1).astype("M8[m]") + 17 * 60 * M <= wc).sum()
                if nm == "day-ahead"
                else ((A["t"] - 75 * M).astype("M8[h]").astype("M8[m]") + 15 * M <= wc).sum()
            )
            print(
                i,
                nm,
                cut,
                "rows before",
                int(row.sum()),
                "of",
                int(early),
                "| newest issue",
                iss[row].max(),
                int(lastrow.sum()),
                "| changed before:",
                {N[q]: int((~s[row][:, q]).sum()) for q in np.flatnonzero(~s[row].all(0))},
                "| after: inputs that never react",
                [N[q] for q in np.flatnonzero(s[~row].all(0))],
                flush=True,
            )
