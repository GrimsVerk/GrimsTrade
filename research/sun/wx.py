"""Weather runs around each farm. wx.py MODE START END  (valid days, UTC-based).
da: HRRR 12Z run of the day before, sunlight at each hour (GRIB, noaa-hrrr-bdp-pds)
cl: same run, clouds, temperature, snow, visibility, rain, wind aloft (hrrrzarr)
id: every hour the run started one hour before, 15-minute mean sunlight 2h15 to 3h15 ahead (GRIB sub-hourly)
ge: GEFS 06Z run of the day before, ensemble mean and spread of sunlight and cloud in 6-hour blocks.
Issue times: day-ahead 17:00 UTC the day before (12Z run lands 13:30-14:10 UTC, GEFS 06Z ~11 UTC); intraday at HH:15 for HH+1:15..HH+2:15 (run HH-1 lands ~HH:00).
Each day file: arr[place][hour] centre patch 15x15 (3 km) and 27x27 blocks of 9 km."""

import datetime as T
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import eccodes as ec
import numcodecs
import numpy as np
import requests
from urllib3.util.retry import Retry

from loc import HOME, LOC, ij, sun

O = HOME + "/wx/"
HR = "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/"
HZ = "https://hrrrzarr.s3.amazonaws.com/"
GE = "https://noaa-gefs-pds.s3.amazonaws.com/"
s = requests.Session()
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


def get(u, a=None, b=None):
    r = s.get(
        u,
        headers={"Range": f"bytes={a}-{'' if b is None else b}"} if a is not None else {},
        timeout=90,
    )
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.content


IJ = {k: tuple(int(round(float(x))) for x in ij(*v[:2])) for k, v in LOC.items()}


def active(d):
    return [k for k, v in LOC.items() if v[2] <= str(d) <= v[3]]


def hours(d, ks):  # valid hours 9..27 UTC with the sun up somewhere
    b = np.datetime64(d, "h")
    return [
        h
        for h in range(9, 28)
        if any(
            max(
                float(sun(b + np.timedelta64(h, "h"), *LOC[k][:2])[0]),
                float(sun(b + np.timedelta64(h, "h") - np.timedelta64(45, "m"), *LOC[k][:2])[0]),
            )
            > -0.02
            for k in ks
        )
    ]


def patch(v, k):
    i, j = IJ[k]
    c = v[i - 7 : i + 8, j - 7 : j + 8]
    w = v[i - 40 : i + 41, j - 40 : j + 41].reshape(27, 3, 27, 3).mean((1, 3))
    return np.concatenate([c.ravel(), w.ravel()]).astype("f2")  # 225 + 729


def dec(g, shape=(1059, 1799)):
    m = ec.codes_new_from_message(g)
    v = ec.codes_get_values(m).reshape(shape)
    ec.codes_release(m)
    return v


def idx(u):
    r = get(u + ".idx")
    if r is None:
        return None
    L = [l.split(":") for l in r.decode().splitlines()]
    st = [int(l[1]) for l in L]
    return [
        (l[3], l[4], l[5], int(l[1]), min([x for x in st if x > int(l[1])], default=0) - 1)
        for l in L
    ]


def rng(u, q):
    return get(u, q[3], q[4] if q[4] > 0 else None)


def da(d, ex):
    ks = active(d)
    hs = hours(d, ks)
    r = d - T.timedelta(1)
    mx = 36 if str(r) < "2020-12-03" else 48

    def g(h):
        f = 12 + h
        if f > mx:
            return None
        u = f"{HR}hrrr.{r:%Y%m%d}/conus/hrrr.t12z.wrfsfcf{f:02d}.grib2"
        L = idx(u)
        q = [x for x in L or [] if x[0] == "DSWRF" and x[1] == "surface"]
        return rng(u, q[0]) if q else None

    a = np.full((len(ks), len(hs), 954), np.nan, "f2")
    for n, x in enumerate(ex.map(g, hs)):
        if x is not None:
            v = dec(x)
            for i, k in enumerate(ks):
                a[i, n] = patch(v, k)
    if np.isnan(a).all():
        return None
    return dict(a=a, ks=np.array(ks), hs=np.array(hs))


CL = [
    ("low_cloud_layer", "LCDC"),
    ("middle_cloud_layer", "MCDC"),
    ("high_cloud_layer", "HCDC"),
    ("entire_atmosphere", "TCDC"),
    ("2m_above_ground", "TMP"),
    ("2m_above_ground", "DPT"),
    ("surface", "SNOD"),
    ("surface", "SNOWC"),
    ("surface", "VIS"),
    ("surface", "PRATE"),
    ("700mb", "UGRD"),
    ("700mb", "VGRD"),
]


def cl(d, ex):
    ks = active(d)
    hs = hours(d, ks)
    r = d - T.timedelta(1)
    H = 13
    need = sorted(
        {
            (i // 150, j // 150)
            for k in ks
            for i in (IJ[k][0] - H, IJ[k][0] + H)
            for j in (IJ[k][1] - H, IJ[k][1] + H)
        }
    )

    def g(x):
        (l, p), (ci, cj) = x
        z = get(f"{HZ}sfc/{r:%Y%m%d}/{r:%Y%m%d}_12z_fcst.zarr/{l}/{p}/{l}/{p}/0.{ci}.{cj}")
        if z is None:
            return None
        z = numcodecs.blosc.decompress(z)
        n = len(z) // (150 * 150)
        w = 2 if n in (72, 96) else 4
        v = np.frombuffer(z, f"<f{w}").reshape(-1, 150, 150)
        v = np.where(v < -9000, np.nan, v)
        return v[[h + 11 for h in hs if h + 11 < len(v)]].astype("f4")

    J = [(v, c) for v in CL for c in need]
    R = dict(zip(J, ex.map(g, J), strict=False))
    a = np.full((len(CL), len(ks), len(hs), 81), np.nan, "f4")
    for m, v in enumerate(CL):
        for i, k in enumerate(ks):
            y, x = IJ[k]
            P = np.full((len(hs), 2 * H + 1, 2 * H + 1), np.nan, "f4")
            for ci, cj in {(p // 150, q // 150) for p in (y - H, y + H) for q in (x - H, x + H)}:
                z = R[(v, (ci, cj))]
                if z is None:
                    continue
                y0, y1 = max(y - H, ci * 150), min(y + H + 1, ci * 150 + 150)
                x0, x1 = max(x - H, cj * 150), min(x + H + 1, cj * 150 + 150)
                P[: len(z), y0 - y + H : y1 - y + H, x0 - x + H : x1 - x + H] = z[
                    :, y0 - ci * 150 : y1 - ci * 150, x0 - cj * 150 : x1 - cj * 150
                ]
            a[m, i] = P.reshape(-1, 9, 3, 9, 3).mean((2, 4)).reshape(len(hs), 81)
    if np.isnan(a).all():
        return None
    a[8] = np.clip(a[8], 0, 30000)
    return dict(a=a.astype("f2"), ks=np.array(ks), hs=np.array(hs))


def id_(d, ex):  # issue HH:15 for HH+1:15.. -> run HH-1, minutes 135..195 ; hs = issue hours
    ks = active(d)
    b = np.datetime64(d, "h")
    hs = [
        h
        for h in range(7, 28)
        if any(
            max(float(sun(b + np.timedelta64(h * 60 + m, "m"), *LOC[k][:2])[0]) for m in (75, 135))
            > 0
            for k in ks
        )
    ]

    def g(h):
        r = T.datetime(d.year, d.month, d.day) + T.timedelta(hours=h - 1)
        o = []
        for f, ms in (
            (3, (135,)),
            (4, (180,)),
        ):  # first and last quarter only, the middle two are interpolated
            u = f"{HR}hrrr.{r:%Y%m%d}/conus/hrrr.t{r:%H}z.wrfsubhf{f:02d}.grib2"
            L = idx(u) or []
            for m in ms:
                q = [
                    x
                    for x in L
                    if x[0] == "DSWRF"
                    and x[1] == "surface"
                    and x[2].startswith(f"{m}-{m + 15} min")
                ]
                o.append(rng(u, q[0]) if q else None)
        return o

    a = np.full((len(ks), len(hs), 2, 954), np.nan, "f2")
    for n, x in enumerate(ex.map(g, hs)):
        for m, z in enumerate(x):
            if z is not None:
                v = dec(z)
                for i, k in enumerate(ks):
                    a[i, n, m] = patch(v, k)
    if np.isnan(a).all():
        return None
    return dict(a=a, ks=np.array(ks), hs=np.array(hs))


def ge(d, ex):
    ks = active(d)
    r = d - T.timedelta(1)
    old = str(r) < "2020-09-23"
    out = np.full(
        (2, 2, 4, len(ks)), np.nan, "f4"
    )  # var(DSWRF,TCDC), stat(mean,sd), block(6-12..24-30), place

    def bil(v, k):
        res = 180 / (v.shape[0] - 1)
        la, lo = LOC[k][:2]
        y = (90 - la) / res
        x = (lo % 360) / res
        i, j = int(y), int(x)
        f, g = y - i, x - j
        return (
            v[i, j] * (1 - f) * (1 - g)
            + v[i + 1, j] * f * (1 - g)
            + v[i, j + 1] * (1 - f) * g
            + v[i + 1, j + 1] * f * g
        )

    if old:
        M = ["gec00"] + [f"gep{m:02d}" for m in range(1, 21)]
        J = [(m, f) for f in (30, 36, 42, 48) for m in M]

        def g(x):
            m, f = x
            u = f"{GE}gefs.{r:%Y%m%d}/06/pgrb2a/{m}.t06z.pgrb2af{f}"
            L = idx(u)
            if not L:
                return None
            q = [
                y
                for y in L
                if y[1] in ("surface", "entire atmosphere")
                and y[0] in ("DSWRF", "TCDC")
                and f"{f - 6}-{f} hour ave" in y[2]
            ]
            if len(q) < 2:
                return None
            a0 = min(y[3] for y in q)
            b0 = max(y[4] for y in q) if min(y[4] for y in q) > 0 else None
            z = get(u, a0, b0)
            return {y[0]: z[y[3] - a0 : (y[4] - a0 + 1 if y[4] > 0 else None)] for y in q}

        R = dict(zip(J, ex.map(g, J), strict=False))
        for n, f in enumerate((30, 36, 42, 48)):
            for vi, v in enumerate(("DSWRF", "TCDC")):
                z = [
                    [bil(w, k) for k in ks]
                    for m in M
                    if R[(m, f)]
                    for w in [dec(R[(m, f)][v], (181, 360))]
                ]
                if len(z) > 5:
                    out[vi, 0, n] = np.mean(z, 0)
                    out[vi, 1, n] = np.std(z, 0)
    else:
        J = [(st, f) for st in ("geavg", "gespr") for f in (30, 36, 42, 48)]

        def g(x):
            st, f = x
            u = f"{GE}gefs.{r:%Y%m%d}/06/atmos/pgrb2ap5/{st}.t06z.pgrb2a.0p50.f{f:03d}"
            L = idx(u)
            if not L:
                return None
            return {
                y[0]: rng(u, y)
                for y in L
                if y[0] in ("DSWRF", "TCDC") and f"{f - 6}-{f} hour ave" in y[2]
            }

        for (st, f), z in zip(J, ex.map(g, J), strict=False):
            for v, w in (z or {}).items():
                w = dec(w, (361, 720))
                out[("DSWRF", "TCDC").index(v), ("geavg", "gespr").index(st), (f - 30) // 6] = [
                    bil(w, k) for k in ks
                ]
    if np.isnan(out[0, 0]).all():
        return None
    return dict(a=out, ks=np.array(ks))


def main(mode, a, b):
    fn = {"da": da, "cl": cl, "id": id_, "ge": ge}[mode]
    ds = [a + T.timedelta(i) for i in range((b - a).days + 1)]
    t = time.time()
    with ThreadPoolExecutor(int(os.environ.get("TH", 24))) as ex, ThreadPoolExecutor(3) as dy:

        def one(d):
            f = f"{O}{mode}/{d:%Y%m%d}.npz"
            if os.path.exists(f):
                return
            try:
                r = fn(d, ex)
                if r is None:
                    return print(mode, "missing", d, flush=True)
                np.savez_compressed(f[:-4] + f".{os.getpid()}.tmp.npz", **r)
                os.replace(f[:-4] + f".{os.getpid()}.tmp.npz", f)
            except Exception as e:
                print(mode, "fail", d, repr(e)[:200], flush=True)

        for n, _ in enumerate(dy.map(one, ds)):
            if n % 50 == 49:
                print(mode, ds[n], round(time.time() - t), "s", flush=True)
    print("done", mode, a, b, round(time.time() - t))


if __name__ == "__main__":
    main(sys.argv[1], *[T.date.fromisoformat(x) for x in sys.argv[2:4]])
