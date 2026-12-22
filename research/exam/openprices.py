"""Real market series that may be shared: the raw material of the exam.

Source: Federal Reserve Board releases H.10 (noon exchange rates) and H.15 (Treasury yields only).
The Board's site policy: "Unless otherwise indicated, information on Board's website is in the
public domain and may be copied and distributed without permission. Please cite to the Board as the
source of the information." The third-party series inside H.15 (commercial paper, CDs, eurodollars,
swaps, corporate yields) are left out. The files are read from a folder outside the repository.
"""

from __future__ import annotations

import io
import re
import zipfile
from pathlib import Path

import numpy as np

FX = {
    # series: (short name, quoted as USD per unit?, first usable day: floating, not pegged)
    "RXI$US_N.B.AL": ("AUD", True, "1984-01-01"),
    "RXI$US_N.B.EU": ("EUR", True, "1999-01-04"),
    "RXI$US_N.B.NZ": ("NZD", True, "1985-04-01"),
    "RXI$US_N.B.UK": ("GBP", True, "1973-04-01"),
    "RXI_N.B.SF": ("ZAR", False, "1984-01-01"),
    "RXI_N.B.BZ": ("BRL", False, "1999-03-01"),
    "RXI_N.B.CA": ("CAD", False, "1973-04-01"),
    "RXI_N.B.DN": ("DKK", False, "1973-04-01"),
    "RXI_N.B.IN": ("INR", False, "1993-06-01"),
    "RXI_N.B.JA": ("JPY", False, "1973-04-01"),
    "RXI_N.B.MX": ("MXN", False, "1995-06-01"),
    "RXI_N.B.NO": ("NOK", False, "1973-04-01"),
    "RXI_N.B.SI": ("SGD", False, "1988-01-01"),
    "RXI_N.B.KO": ("KRW", False, "1998-06-01"),
    "RXI_N.B.SD": ("SEK", False, "1973-04-01"),
    "RXI_N.B.SZ": ("CHF", False, "1973-04-01"),
    "RXI_N.B.TA": ("TWD", False, "1989-06-01"),
    "RXI_N.B.TH": ("THB", False, "1998-06-01"),
}
CMT = {
    "RIFLGFCY01_N.B": ("T01", 1),
    "RIFLGFCY02_N.B": ("T02", 2),
    "RIFLGFCY03_N.B": ("T03", 3),
    "RIFLGFCY05_N.B": ("T05", 5),
    "RIFLGFCY07_N.B": ("T07", 7),
    "RIFLGFCY10_N.B": ("T10", 10),
    "RIFLGFCY20_N.B": ("T20", 20),
    "RIFLGFCY30_N.B": ("T30", 30),
}
START = "1973-04-02"


def read_release(path: Path, names: set[str]) -> dict[str, dict[str, float]]:
    z = zipfile.ZipFile(io.BytesIO(path.read_bytes()))
    body = z.read(next(n for n in z.namelist() if n.endswith("_data.xml"))).decode(
        "utf8", "replace"
    )
    out: dict[str, dict[str, float]] = {}
    for m in re.finditer(r"<kf:Series ([^>]*)>(.*?)</kf:Series>", body, re.S):
        a = dict(re.findall(r'([\w$]+)="([^"]*)"', m[1]))
        if a.get("SERIES_NAME") not in names:
            continue
        d = {}
        for o in re.findall(r"<frb:Obs ([^>]*)/>", m[2]):
            q = dict(re.findall(r'(\w+)="([^"]*)"', o))
            if q.get("OBS_STATUS") == "A":
                d[q["TIME_PERIOD"]] = float(q["OBS_VALUE"])
        out[a["SERIES_NAME"]] = d
    return out


def bond_return(y: np.ndarray, years: int) -> np.ndarray:
    """Daily price return of a par bond at yield y (percent): duration and convexity."""
    y0 = np.maximum(y[:-1], 0.05) / 100
    dy = np.diff(y) / 100
    dur = (1 - (1 + y0 / 2) ** (-2 * years)) / y0
    conv = years * (years + 1) * 0.6
    return -dur * dy + 0.5 * conv * dy**2


def load_returns(raw: Path) -> tuple[list[str], np.ndarray, np.ndarray]:
    """(names, days, log returns [series x day], NaN where the market is not usable)."""
    fx = read_release(raw / "h10/h10.zip", set(FX))
    cm = read_release(raw / "h15/h15.zip", set(CMT))
    days = sorted(d for d in fx["RXI$US_N.B.UK"] if d >= START and d in fx["RXI_N.B.JA"])
    idx = {d: i for i, d in enumerate(days)}
    names, rows = [], []
    for s, (nm, direct, first) in FX.items():
        p = np.full(len(days), np.nan)
        for d, v in fx[s].items():
            if d in idx and d >= first:
                p[idx[d]] = v if direct else 1 / v
        names.append(nm)
        rows.append(_ret(np.log(p)))
    for s, (nm, yrs) in CMT.items():
        y = np.full(len(days), np.nan)
        for d, v in cm[s].items():
            if d in idx:
                y[idx[d]] = v
        y = _fill(y)
        r = np.full(len(days), np.nan)
        r[1:] = bond_return(y, yrs)
        names.append(nm)
        rows.append(r)
    return names, np.array(days), np.array(rows)


def _fill(x: np.ndarray, limit: int = 8) -> np.ndarray:
    x = x.copy()
    last, gap = np.nan, 0
    for i, v in enumerate(x):
        if np.isfinite(v):
            last, gap = v, 0
        else:
            gap += 1
            x[i] = last if gap <= limit else np.nan
    return x


def _ret(lp: np.ndarray) -> np.ndarray:
    lp = _fill(lp)
    r = np.full(len(lp), np.nan)
    r[1:] = np.diff(lp)
    return r
