"""Download the practice farms. Rows on or after a farm's seal date go straight to sealed/sun, unseen; the rest to farm/.
Keeps only the power columns, as 5-minute means on the farm's own clock."""

import io
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from loc import HOME, SEALED

OUT = HOME + "/farm/"
SEAL = SEALED + "/farm/"
os.makedirs(OUT, exist_ok=True)
os.makedirs(SEAL, exist_ok=True)
S = "https://oedi-data-lake.s3.amazonaws.com/"
P = "pvdaq/2023-solar-data-prize/"
T0 = pd.Timestamp("2016-08-01")
SEALS = {
    9069: "2022-12-01",
    9068: "2024-05-01",
    2107: "2025-01-01",
    14200: "2021-12-01",
    14201: "2021-12-01",
    1332: "2021-01-18",
    1283: "2021-02-08",
    1199: "2019-07-26",
    1200: "2019-07-26",
    1201: "2019-07-26",
    1202: "2019-07-24",
    1203: "2019-07-26",
    1239: "2019-07-26",
    1278: "2019-07-26",
    1403: "2019-06-03",
    1367: "2019-05-24",
}
FILES = {
    9069: [P + "9069_OEDI/data/9069_meter_data.csv", P + "9069_OEDI/data/9069_electrical_ac.csv"],
    9068: [
        P + "9068_OEDI/data/9068_ac_power_data.csv",
        P + "9068_OEDI/data/9068_ac_power_data_20240101_20250430.csv",
    ],
    2107: [
        P + "2107_OEDI/data/2107_meter_15m_data.csv",
        P + "2107_OEDI/data/2107_meter_15m_data_2024.csv",
        P + "2107_OEDI/data/2107_meter_15m_data_2025.csv",
    ],
}
KEEP = re.compile(
    r"^(utc_)?measured_on$|power(?!.*factor)|poa_irradiance|irradiance_poa|irradiance_ghi|ac_output",
    re.I,
)
DROP = re.compile(r"dc_power|phase|_dc_|power_factor", re.I)
s = requests.Session()
s.mount("https://", requests.adapters.HTTPAdapter(pool_maxsize=64, max_retries=5))


def parse(b, site):
    d = pd.read_csv(io.BytesIO(b), low_memory=False)
    c = [x for x in d if KEEP.search(x) and not DROP.search(x)]
    d = d[c]
    t = pd.to_datetime(d.iloc[:, 0], errors="coerce")
    d = d.iloc[:, 1:].apply(pd.to_numeric, errors="coerce")
    d.index = t
    d = d[d.index.notna() & (d.index >= T0)]
    return (
        d.groupby(d.index.floor("5min")).mean().astype("f4")
        if site not in (2107,)
        else d.groupby(d.index).mean().astype("f4")
    )


def ls(p):
    o = []
    t = ""
    while 1:
        r = s.get(
            S, params={"list-type": 2, "prefix": p, **({"continuation-token": t} if t else {})}
        ).text
        o += re.findall("<Key>([^<]*csv)</Key>", r)
        m = re.search("<NextContinuationToken>([^<]*)", r)
        if not m:
            return o
        t = m[1]


def site(i):
    fs = FILES.get(i) or [
        f
        for f in ls(f"pvdaq/csv/pvdata/system_id={i}/")
        if int(re.search(r"year=(\d+)", f)[1]) >= 2016
    ]

    def g(f):
        r = s.get(S + f, timeout=600)
        r.raise_for_status()
        return parse(r.content, i)

    if i in FILES:
        a = [g(f) for f in fs]
    else:
        with ThreadPoolExecutor(24) as ex:
            a = list(ex.map(g, fs))
    d = a[0].join(a[1], how="outer") if i == 9069 else pd.concat(a)
    d = d[~d.index.duplicated(keep="first")].sort_index()
    c = pd.Timestamp(SEALS[i])
    d[d.index >= c].to_parquet(f"{SEAL}{i}.parquet")
    q = d[d.index < c]
    q.to_parquet(f"{OUT}{i}.parquet")
    print(
        i,
        "practice",
        q.index[0],
        q.index[-1],
        len(q),
        list(q.columns)[:8],
        "| sealed part written unseen",
        flush=True,
    )


if __name__ == "__main__":
    for i in [int(x) for x in sys.argv[1:]] or SEALS:
        if not os.path.exists(f"{OUT}{i}.parquet"):
            try:
                site(i)
            except Exception as e:
                print("FAIL", i, repr(e)[:300], flush=True)
