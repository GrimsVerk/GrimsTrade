"""Places, projection and which farm uses which place."""

import os

import numpy as np

# working folder with the downloads (never in git), and the folder of the sealed year
HOME = os.environ.get("SUN_HOME", ".")
SEALED = os.environ.get("SUN_SEALED", os.path.join(HOME, "..", "..", "sealed", "sun"))
# place: lat, lon, first day, last day with weather needed
LOC = {
    "GA": (33.6762, -83.676, "2018-07-13", "2023-11-29"),
    "KER": (40.3864, -104.5512, "2018-07-13", "2025-04-30"),
    "GOL": (39.7398, -105.1722, "2018-07-13", "2022-02-08"),
    "CA": (38.9963, -122.1341, "2018-07-13", "2025-12-31"),
    "NC": (35.8128, -78.7492, "2020-06-01", "2022-12-01"),
    "HV": (39.4856, -76.6636, "2018-07-13", "2020-07-26"),
    "BWI": (39.1958, -76.6808, "2018-07-13", "2020-07-26"),
    "NJ": (39.9287, -75.0477, "2018-07-13", "2020-07-26"),
    "DE": (39.7325, -75.5511, "2018-07-13", "2020-07-26"),
    "ME": (46.6704, -68.0178, "2018-07-13", "2020-07-26"),
    "FL": (28.405, -80.7709, "2018-07-13", "2020-06-03"),
    "LV": (36.1952, -115.1582, "2018-07-13", "2020-07-26"),
    "HN": (36.033, -114.9516, "2018-07-13", "2020-05-24"),
}
SITE = {
    9069: "GA",
    9068: "KER",
    2107: "CA",
    14200: "NC",
    14201: "NC",
    1332: "GOL",
    1283: "GOL",
    1199: "HV",
    1200: "BWI",
    1201: "NJ",
    1202: "NJ",
    1203: "DE",
    1239: "ME",
    1278: "LV",
    1403: "FL",
    1367: "HN",
}
R = 6371229.0
L0 = np.deg2rad(-97.5)
P0 = np.deg2rad(38.5)
n = np.sin(P0)
F = np.cos(P0) * np.tan(np.pi / 4 + P0 / 2) ** n / n


def lcc(lat, lon):
    r = R * F / np.tan(np.pi / 4 + np.deg2rad(lat) / 2) ** n
    t = n * (np.deg2rad(lon) - L0)
    r0 = R * F / np.tan(np.pi / 4 + P0 / 2) ** n
    return r * np.sin(t), r0 - r * np.cos(t)


X0, Y0 = lcc(21.138123, 237.280472 - 360)


def ij(lat, lon):  # fractional row, column on the HRRR 3 km grid (1059 x 1799)
    x, y = lcc(lat, lon)
    return (y - Y0) / 3000, (x - X0) / 3000


def sun(
    t, lat, lon
):  # t: numpy datetime64 UTC -> cos zenith, azimuth (rad), declination-based (Spencer)
    t = np.asarray(t, "M8[s]")
    d = (t - t.astype("M8[Y]")).astype("f8") / 86400
    g = 2 * np.pi * d / 365.25
    dec = (
        0.006918
        - 0.399912 * np.cos(g)
        + 0.070257 * np.sin(g)
        - 0.006758 * np.cos(2 * g)
        + 0.000907 * np.sin(2 * g)
        - 0.002697 * np.cos(3 * g)
        + 0.00148 * np.sin(3 * g)
    )
    eq = 229.18 * (
        0.000075
        + 0.001868 * np.cos(g)
        - 0.032077 * np.sin(g)
        - 0.014615 * np.cos(2 * g)
        - 0.040849 * np.sin(2 * g)
    )
    h = np.deg2rad(((d % 1) * 1440 + eq) / 4 + lon - 180)
    la = np.deg2rad(lat)
    cz = np.sin(la) * np.sin(dec) + np.cos(la) * np.cos(dec) * np.cos(h)
    az = np.arctan2(np.sin(h), np.cos(h) * np.sin(la) - np.tan(dec) * np.cos(la)) + np.pi
    return cz, az % (2 * np.pi)
