"""turnover-us-long-1 step 1: coverage, dose persistence and analytic power for a long US
turnover dose (ideas-hunt-4 rank 4). No return value is read anywhere in this file.

Inputs (all cached; nothing is fetched here):
- Historical Statistics of the United States, Colonial Times to 1970 (US Census Bureau, 1975),
  chapter X, table X 531-535 (volume of sales on the New York Stock Exchange, 1900-1970; column
  X 531 = stocks, millions of shares). The PDF is a scan without a text layer, so the column is
  read by OCR (pdftoppm + tesseract) from two crops of page 40 and mapped to years by row order.
  The OCR year tokens are compared with the row order as a check.
- World Bank turnover ratio for the United States (value traded / market capitalisation, %), from
  the turnover-xc-1 lane's cache (WDI `CM.MKT.TRNR` current release; GFDD `GFDD.EM.01` final
  release). Read only; not re-fetched.

Prints statistics only (counts, autocorrelations, power). No raw value is printed or written to
the repository; the OCR text goes to the cache under `derived/`.

    python3 research/lib/turnoverusl1_step1.py
"""

from __future__ import annotations

import json
import math
import re
import shutil
import statistics as st
import subprocess
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DAY = "2026-12-09"
LOOKBACK = 5  # trailing years for the dose's own past mean (turnover-xc-1's form)
LAG = 2  # dose of year t against the return of year t + LAG (R106's timing)
LAST_RET = 2025  # last full outcome year

# Page 40 of the chapter PDF: two halves of table X 531-535. Crops at 400 dpi (x, y, w, h);
# the left half runs 1970 down to 1936 (35 rows), the right half 1935 down to 1900 (36 rows).
CROPS = {
    "left": ((160, 2360, 680, 1760), 1970, 35),
    "right": ((1690, 2360, 600, 1760), 1935, 36),
}
NUM = re.compile(r"\d{1,2},\d{3}|\d{2,3}")


def cache_root() -> Path:
    with (ROOT / "local.toml").open("rb") as f:
        cfg = tomllib.load(f)
    try:
        return Path(cfg["cache"]["root"]).expanduser()
    except KeyError as e:
        raise SystemExit("local.toml has no [cache] root (copy it from another lane)") from e


# --- maths ---


def phi(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def z_bar(m: int) -> float:
    """One-sided z of p = 0.10 / m (bisection on the normal tail)."""
    p = 0.10 / m
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - phi(mid) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def power(ir: float, n_eff: float, z: float) -> float:
    """triage-2/3 analytic power: Phi(IR sqrt(N_eff) / 1.08 - z)."""
    return phi(ir * math.sqrt(max(n_eff, 0.0)) / 1.08 - z)


def n_needed(ir: float, z: float, target: float = 0.70) -> float:
    lo, hi = 1.0, 1e6
    for _ in range(200):
        mid = (lo + hi) / 2
        if power(ir, mid, z) < target:
            lo = mid
        else:
            hi = mid
    return hi


def acf1(s: dict[int, float]) -> float:
    ys = sorted(s)
    mu = st.fmean(s.values())
    den = sum((s[y] - mu) ** 2 for y in ys)
    num = sum((s[y] - mu) * (s[y + 1] - mu) for y in ys if y + 1 in s)
    return num / den if den else float("nan")


def cap(rows: int, rho: float) -> float:
    return rows * (1 - rho) / (1 + rho) if rho > 0 else float(rows)


# --- dose forms (past values only) ---


def logs(s: dict[int, float]) -> dict[int, float]:
    return {y: math.log(v) for y, v in s.items() if v > 0}


def dlog(s: dict[int, float]) -> dict[int, float]:
    ls = logs(s)
    return {y: ls[y] - ls[y - 1] for y in ls if y - 1 in ls}


def trail(s: dict[int, float]) -> dict[int, float]:
    """log x_t minus the mean of log x over t-5..t-1 (all five needed)."""
    ls = logs(s)
    out = {}
    for y in ls:
        past = [ls.get(y - k) for k in range(1, LOOKBACK + 1)]
        if all(p is not None for p in past):
            out[y] = ls[y] - st.fmean(past)  # type: ignore[arg-type]
    return out


def winsor(s: dict[int, float], c: float) -> dict[int, float]:
    return {y: max(-c, min(c, v)) for y, v in s.items()}


# --- inputs ---


def ocr_x531(root: Path) -> tuple[dict[int, float], dict[str, int]]:
    """NYSE share volume 1900-1970 (millions of shares) by OCR of the scanned table."""
    day = root / "turnover-us-long-1" / DAY
    pdf = day / "raw" / "hsus1975-chX.pdf"
    out_dir = day / "derived"
    out_dir.mkdir(exist_ok=True)
    if not (shutil.which("pdftoppm") and shutil.which("tesseract")):
        raise SystemExit("needs pdftoppm and tesseract")
    vals: dict[int, float] = {}
    check = {"rows": 0, "parsed": 0, "ocr_year_agrees": 0}
    for name, ((x, y, w, h), first, n) in CROPS.items():
        stem = out_dir / f"x531-{name}"
        txt = stem.with_suffix(".txt")
        if not txt.exists():
            subprocess.run(
                [
                    "pdftoppm",
                    "-r",
                    "400",
                    "-gray",
                    "-png",
                    "-f",
                    "40",
                    "-l",
                    "40",
                    "-singlefile",
                    "-x",
                    str(x),
                    "-y",
                    str(y),
                    "-W",
                    str(w),
                    "-H",
                    str(h),
                    str(pdf),
                    str(stem),
                ],
                check=True,
            )
            subprocess.run(
                [
                    "tesseract",
                    str(stem) + ".png",
                    str(stem),
                    "--psm",
                    "6",
                    "-c",
                    "tessedit_char_whitelist=0123456789,. ",
                ],
                check=True,
                capture_output=True,
            )
        lines = [ln.split() for ln in txt.read_text().splitlines() if ln.strip()][:n]
        for i, toks in enumerate(lines):
            year = first - i
            check["rows"] += 1
            tok0 = re.sub(r"\D", "", toks[0])[:4]
            check["ocr_year_agrees"] += tok0 == str(year)
            for t in toks[1:]:
                t2 = t.replace(".", ",")
                if NUM.fullmatch(t2):
                    vals[year] = float(t2.replace(",", ""))
                    check["parsed"] += 1
                    break
    return vals, check


def wb_us(root: Path, name: str) -> dict[int, float]:
    p = root / "turnover-xc-1" / DAY / "api" / name
    if not p.exists():
        return {}
    j = json.loads(p.read_text())
    return {
        int(r["date"]): float(r["value"])
        for r in j[1] or []
        if r.get("countryiso3code") == "USA" and r["value"] is not None
    }


# --- report ---


def spikes(s: dict[int, float], c: float = 0.7) -> int:
    """Single-year up-and-down reversals larger than c in log: OCR suspects."""
    d = dlog(s)
    return sum(
        1 for y in d if y + 1 in d and abs(d[y]) > c and abs(d[y + 1]) > c and d[y] * d[y + 1] < 0
    )


def describe(label: str, s: dict[int, float]) -> dict[str, float]:
    ys = sorted(s)
    out: dict[str, float] = {"n": len(s)}
    line = f"{label}: {len(s)} years {ys[0]}-{ys[-1]}" if ys else f"{label}: none"
    for fname, f in (("level", logs), ("dlog", dlog), ("trail5", trail)):
        d = f(s)
        if len(d) > 5:
            out[fname] = acf1(d)
            line += f"; acf1 {fname} {out[fname]:+.2f} (n {len(d)})"
    print(line)
    return out


def main() -> None:  # pragma: no cover - needs the cache
    root = cache_root()
    vol, chk = ocr_x531(root)
    print(
        f"== HSUS X 531 OCR: rows {chk['rows']}, values parsed {chk['parsed']}, "
        f"OCR year token equals row-order year {chk['ocr_year_agrees']}"
    )
    print(f"   single-year reversal spikes > 0.7 log (OCR suspects): {spikes(vol)}")
    gfdd = wb_us(root, "gfdd_current.json")
    wdi = wb_us(root, "wdi_current.json")
    print(
        "== dose persistence (lag-1 acf; level = log; dlog = one-year change; "
        "trail5 = log minus trailing 5-year mean)"
    )
    a = describe("NYSE share volume 1900-1970 (HSUS X 531; no denominator)", vol)
    dw = winsor(dlog(vol), 0.7)
    print(f"   dlog winsorised at +-0.7: acf1 {acf1(dw):+.2f}")
    tw = trail(vol)
    describe("World Bank GFDD US turnover ratio", gfdd)
    b = describe("World Bank WDI US turnover ratio", wdi)
    both = dict(gfdd)
    both.update(wdi)
    describe("WB US spliced (GFDD, then WDI where present)", both)
    # trailing form over 1900-1970 is the planned dose; report it winsorised too
    print(f"   HSUS trail5 winsorised at +-1: acf1 {acf1(winsor(tw, 1.0)):+.2f}")

    print("== rows (dose of t against the return of t + 2; trailing form needs t-5..t)")
    designs = {
        "A long (one 1900-2024 series, Jones-type)": (1905 + LAG, LAST_RET),
        "B open today, early leg (HSUS 1900-1970)": (1905 + LAG, 1970 + LAG),
        "B open today, late leg (WB 1975-2024)": (1980 + LAG, LAST_RET),
        "C unseen only (dose 2001-2023)": (2001 + LAG, LAST_RET),
        "D seen only (Jones's 1900-2000)": (1905 + LAG, 2000 + LAG),
    }
    rho_lo = min(a.get("trail5", 0.0), b.get("trail5", 0.0))
    rho_hi = max(a.get("trail5", 0.0), b.get("trail5", 0.0))
    rho_d_lo = min(a.get("dlog", 0.0), b.get("dlog", 0.0))
    rho_lev = min(a.get("level", 0.0), b.get("level", 0.0))  # the log level (Jones's dose)
    print(
        f"   trail5 acf range over the two legs: {rho_lo:+.2f} to {rho_hi:+.2f}; "
        f"dlog acf low {rho_d_lo:+.2f}"
    )
    for m in (148, 149):
        z = z_bar(m)
        print(
            f"== power, bar 0.10/{m} (z {z:.3f}); N_eff = rows x (1-rho)/(1+rho), one market;"
            " rho cells: log level (lower leg), trail5 high, trail5 low, 0 (= dlog, acf <= 0)"
        )
        for label, (y0, y1) in designs.items():
            rows = y1 - y0 + 1
            cells = []
            for rho in (rho_lev, rho_hi, rho_lo, 0.0):
                ne = cap(rows, rho)
                cells.append(
                    f"rho {rho:+.2f}: N_eff {ne:5.1f} -> "
                    + " / ".join(f"{power(ir, ne, z):.3f}" for ir in (0.15, 0.30, 0.50))
                )
            print(f"  {label}: rows {rows} ({y0}-{y1})")
            for c in cells:
                print(f"     {c}")
        print(
            f"  N_eff needed for 0.70: IR 0.30 -> {n_needed(0.30, z):.0f}; "
            f"IR 0.50 -> {n_needed(0.50, z):.0f}"
        )


if __name__ == "__main__":
    main()
