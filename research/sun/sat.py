"""GOES-East pictures around each farm, read in small pieces from noaa-goes16/19 (public, NOAA).
For an issue at HH:15: frame A = newest picture whose file was finished by HH:12, frame B = about 15 minutes older.
sa/DAY.npz: a[place, issue hour, layer, 4096] uint8 (255 = missing); layers = blue, 1.6 um, infrared of frame A, 64x64 blocks of ~4 km; f[place, issue hour, blue/infrared, 4] = cloud shift from B to A (rows, columns of 2 km pixels), minutes between, match quality; c[...,3,9] centre 3x3 pixels of 2 km."""

import datetime as T
import os
import re
import struct
import sys
import time
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from urllib3.util.retry import Retry

from loc import HOME, LOC, sun

O = HOME + "/wx/sa/"
s = requests.Session()
s.trust_env = True
s.mount(
    "https://",
    requests.adapters.HTTPAdapter(
        pool_maxsize=128,
        max_retries=Retry(
            total=6,
            backoff_factor=0.3,
            status_forcelist=[429, 500, 502, 503, 504],
            raise_on_status=False,
        ),
    ),
)


def bucket(t):
    return (
        "https://noaa-goes19.s3.amazonaws.com/"
        if t >= T.datetime(2025, 4, 7, 15)
        else "https://noaa-goes16.s3.amazonaws.com/"
    )


def xy(lat, lon):  # geodetic -> scan angles, GOES fixed grid, satellite at 75W
    a, b, H = 6378137.0, 6356752.31414, 42164160.0
    e2 = 0.00669438002290
    la = np.deg2rad(lat)
    lo = np.deg2rad(lon)
    l0 = np.deg2rad(-75.0)
    pc = np.arctan(b * b / a / a * np.tan(la))
    rc = b / np.sqrt(1 - e2 * np.cos(pc) ** 2)
    sx = H - rc * np.cos(pc) * np.cos(lo - l0)
    sy = -rc * np.cos(pc) * np.sin(lo - l0)
    sz = rc * np.sin(pc)
    return np.arcsin(-sy / np.sqrt(sx**2 + sy**2 + sz**2)), np.arctan(sz / sx)


G = {
    "C01": (2.8e-05, -0.101346, 0.128226, (3000, 5000)),
    "C05": (2.8e-05, -0.101346, 0.128226, (3000, 5000)),
    "C13": (5.6e-05, -0.101332, 0.128212, (1500, 2500)),
}


def pix(k, c):
    x, y = xy(*LOC[k][:2])
    d, x0, y0, _ = G[c]
    return int(round((y0 - y) / d)), int(round((x - x0) / d))


PX = {(k, c): pix(k, c) for k in LOC for c in G}


def get(u, a, b):
    r = s.get(u, headers={"Range": f"bytes={a}-{b}"}, timeout=60)
    r.raise_for_status()
    return r.content


def tree(b):  # HDF5 v1 chunk index node -> level, [(row,col,size,addr)]
    assert b[:4] == b"TREE", b[:8]
    lv, n = b[5], struct.unpack("<H", b[6:8])[0]
    o = []
    for i in range(n):
        q = 24 + 40 * i
        sz, _, r, c, _ = struct.unpack("<IIQQQ", b[q : q + 32])
        o.append((r, c, sz, struct.unpack("<Q", b[q + 32 : q + 40])[0]))
    return lv, o


def read(u, c, ks, ex):  # one picture -> {place: patch}
    m = 1 if c == "C13" else 2
    h = 64 * m
    need = {}  # 128x128 px of 2 km
    for k in ks:
        i, j = PX[(k, c)]
        need[k] = [
            (r, q)
            for r in range((i - h) // 250 * 250, i + h, 250)
            for q in range((j - h) // 250 * 250, j + h, 250)
            if 0 <= r < G[c][3][0] and 0 <= q < G[c][3][1]
        ]
    hd = get(u, 0, 12287)
    p = 8783
    assert hd[p : p + 4] == b"TREE"
    lv, o = tree(hd[p : p + 2616])
    al = sorted({x for v in need.values() for x in v})
    if lv:
        o2 = []
        for n, (r, q, _, ad) in enumerate(o):
            nx = o[n + 1][:2] if n + 1 < len(o) else (9e9, 0)
            if any((r, q) <= x < nx for x in al):
                o2 += tree(get(u, ad, ad + 2615))[1]
        o = o2
    ad = {x[:2]: x[2:] for x in o}

    def ch(x):
        if x not in ad or ad[x][0] == 0:
            return x, None
        b = zlib.decompress(get(u, ad[x][1], ad[x][1] + ad[x][0] - 1))
        v = np.frombuffer(b, "<i2")
        w = np.frombuffer(b, "u1").reshape(2, -1).T.copy().ravel().view("<i2")

        def f(z):
            return np.abs(np.diff(z.astype("i4"))).mean()

        return x, (v if f(v) <= f(w) else w).reshape(250, 250)

    C = dict(map(ch, al)) if ex is None else dict(ex.map(ch, al))
    R = {}
    for k in ks:
        i, j = PX[(k, c)]
        P = np.full((2 * h, 2 * h), -1, "i2")
        for r, q in need[k]:
            v = C.get((r, q))
            if v is None:
                continue
            y0, y1 = max(i - h, r), min(i + h, r + 250)
            x0, x1 = max(j - h, q), min(j + h, q + 250)
            P[y0 - i + h : y1 - i + h, x0 - j + h : x1 - j + h] = v[
                y0 - r : y1 - r, x0 - q : x1 - q
            ]
        P = np.where(P < 0, np.nan, P.astype("f4"))
        P = P * 0.06145332 + 89.62 if c == "C13" else P * 0.00031746
        R[k] = P.reshape(128, 2, 128, 2).mean((1, 3)) if m == 2 else P
    return R


def q8(z, c):
    z = (z - 190) * 2 if c == "C13" else z * 200
    return np.where(np.isfinite(z), np.clip(np.nan_to_num(z), 0, 254), 255).astype("u1")


def flow(
    a, b, mx=20
):  # shift that best maps picture b (older) onto a: normalised correlation by FFT, +-mx pixels
    if a.shape != (128, 128) or np.isnan(a).mean() > 0.2 or np.isnan(b).mean() > 0.2:
        return np.nan, np.nan, np.nan
    a = np.nan_to_num(a - np.nanmean(a))
    b = np.nan_to_num(b - np.nanmean(b))
    w = np.hanning(128)[:, None] * np.hanning(128)[None]
    a = a * w
    b = b * w
    d = np.sqrt((a * a).sum() * (b * b).sum())
    if d < 1e-9:
        return np.nan, np.nan, np.nan
    r = np.fft.irfft2(np.fft.rfft2(a) * np.conj(np.fft.rfft2(b)), (128, 128)) / d
    r = np.roll(r, (mx, mx), (0, 1))[: 2 * mx + 1, : 2 * mx + 1]
    i, j = np.unravel_index(r.argmax(), r.shape)
    y, x = float(i), float(j)
    if 0 < i < 2 * mx and 0 < j < 2 * mx:
        p, q, s_ = r[i - 1, j], r[i, j], r[i + 1, j]
        y += 0.5 * (p - s_) / min(p - 2 * q + s_, -1e-9)
        p, s_ = r[i, j - 1], r[i, j + 1]
        x += 0.5 * (p - s_) / min(p - 2 * q + s_, -1e-9)
    return y - mx, x - mx, r[i, j]


LS = {}
BAD = []


def ls(t):
    k = t.strftime("%Y/%j/%H")
    if k not in LS:
        r = s.get(bucket(t), params={"list-type": 2, "prefix": f"ABI-L2-CMIPC/{k}/"}, timeout=60)
        r.raise_for_status()
        o = []
        for f in re.findall("<Key>([^<]*)</Key>", r.text):
            q = re.search(r"(C\d\d)_G\d\d_s(\d{13})\d_e(\d{13})\d_c(\d{13})", f)
            if q and q[1] in G:
                o.append(
                    (
                        q[1],
                        T.datetime.strptime(q[2], "%Y%j%H%M%S"),
                        T.datetime.strptime(q[4], "%Y%j%H%M%S"),
                        bucket(t) + f,
                    )
                )
        LS[k] = o
        if len(LS) > 200:
            [LS.pop(x, None) for x in list(LS)[:100]]
    return LS[k]


def day(d, ex, ex2):
    f = f"{O}{d:%Y%m%d}.npz"
    if os.path.exists(f):
        return
    ks = [k for k, v in LOC.items() if v[2] <= str(d) <= v[3]]
    b = np.datetime64(d, "h")

    def el(h, k, m):
        return float(sun(b + np.timedelta64(h * 60 + m, "m"), *LOC[k][:2])[0])

    hs = [h for h in range(7, 28) if any(max(el(h, k, 75), el(h, k, 135)) > 0 for k in ks)]
    a = np.full((len(ks), len(hs), 3, 4096), 255, "u1")
    F = np.full((len(ks), len(hs), 2, 4), np.nan, "f4")
    CC = np.full((len(ks), len(hs), 3, 9), 255, "u1")

    def one(n):
        h = hs[n]
        t = T.datetime(d.year, d.month, d.day) + T.timedelta(hours=h)
        L = ls(t) + ls(t - T.timedelta(hours=1))
        act = [k for k in ks if max(el(h, k, 75), el(h, k, 135)) > 0]
        o = []
        for c in G:
            q = sorted(
                [x for x in L if x[0] == c and x[2] <= t + T.timedelta(minutes=12)],
                key=lambda x: x[1],
            )
            if not q or q[-1][1] < t - T.timedelta(minutes=25):
                continue
            A = q[-1]
            o.append((c, 0, A))
            r = [x for x in q if 600 <= (A[1] - x[1]).total_seconds() <= 1500]
            if r and c != "C05":
                o.append((c, 1, min(r, key=lambda x: abs((A[1] - x[1]).total_seconds() - 900))))
        keep = {}
        for c, w, x in o:
            kk = [k for k in act if c == "C13" or el(h, k, 0) > 0]
            if not kk:
                continue
            try:
                R = read(x[3], c, kk, ex2)
            except Exception as e:
                BAD.append((x[3][-60:], repr(e)[:80]))
                continue
            for k, z in R.items():
                i, l = ks.index(k), ("C01", "C05", "C13").index(c)
                if w == 0:
                    a[i, n, l] = q8(z.reshape(64, 2, 64, 2).mean((1, 3)), c).ravel()
                    CC[i, n, l] = q8(z[63:66, 63:66], c).ravel()
                    keep[(k, c)] = (z, x[1])
                elif (k, c) in keep:
                    A, ta = keep[(k, c)]
                    F[i, n, l // 2] = (
                        *(lambda v: (v[0], v[1], (ta - x[1]).total_seconds() / 60, v[2]))(
                            flow(A, z)
                        ),
                    )

    list(ex.map(one, range(len(hs))))
    if (a == 255).all():
        return print("sat missing", d, flush=True)
    np.savez_compressed(f + ".tmp.npz", a=a, f=F, c=CC, ks=np.array(ks), hs=np.array(hs))
    os.replace(f + ".tmp.npz", f)


def main(a, b):
    t = time.time()
    with ThreadPoolExecutor(16) as ex, ThreadPoolExecutor(48) as ex2:
        for n in range((b - a).days + 1):
            d = a + T.timedelta(n)
            try:
                day(d, ex, ex2)
            except Exception as e:
                print("sat fail", d, repr(e)[:200], flush=True)
            if n % 20 == 19:
                print("sat", d, round(time.time() - t), "bad", len(BAD), BAD[-1:], flush=True)
    print("done sat", a, b)


if __name__ == "__main__":
    main(*[T.date.fromisoformat(x) for x in sys.argv[1:3]])
