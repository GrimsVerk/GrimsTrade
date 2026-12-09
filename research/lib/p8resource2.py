"""Lane p8-resource-2: open copies of the BIS series behind W53, W54 and W55, and the P8
reproduction flag for their old vintage loaders (research/p8-resource-2.md).

The three gates' doses were built from P8's dated vintages of three BIS series (household and
non-financial-corporate credit to GDP, real residential property prices). The BIS publishes the
same series in its data portal's bulk files (terms: "The use of the statistics is unrestricted,
provided that ... the BIS must be cited"; read 2026-12-09): total credit `WS_TC` (held by
data-wide-3, `snaps.DW3_BIS_PIN`) and selected property prices `WS_SPP` (fetched here,
`snaps.P8R2_BIS_PIN`). A bulk file is one current vintage, so the as-known (vintage) design of
the gates cannot be built from it; the record shows what can be compared.

Source: BIS (Bank for International Settlements), total credit statistics and selected
residential property prices, BIS Data Portal bulk downloads.

    uv run python -I research/lib/p8resource2.py fetch   # WS_SPP bulk zip -> cache (one file)
    GRIMSTRADE_P8_REPRODUCE=W50,W53,W54,W55,W56 uv run python -I research/lib/p8resource2.py
        # the reproduction check (p8resource2_check) -> research/results/p8-resource-2.md

Open-copy readers for later work: `hhcredit1.load_open`, `gatenull5.load_w54_open`,
`panelepisodes1.load_w55_open`. The old P8 vintage readers stay as they are, for reproduction
only (CoS ruling 2026-12-09 08:55; the read gate is p8-slip-2's `snaps.p8_guard`).
"""

from __future__ import annotations

import csv
import io
import os
import sys
import zipfile
from collections.abc import Iterable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import snaps  # noqa: E402

TC_FILE = f"{snaps.DW3_BIS_PIN}/WS_TC_csv_flat.zip"
SPP_FILE = f"{snaps.P8R2_BIS_PIN}/WS_SPP_csv_flat.zip"
SPP_URL = "https://data.bis.org/static/bulk/WS_SPP_csv_flat.zip"

Series = dict[int, float]  # quarter index (y * 4 + q - 1) -> value


# --- BIS bulk files ---


def _code(cell: str) -> str:
    """'Q: Quarterly' -> 'Q' (the SDMX code before the label)."""
    return cell.split(":", 1)[0].strip()


def _quarter(period: str) -> int | None:
    """'2025-Q3' -> quarter index; other periods (monthly, annual) -> None."""
    if len(period) == 7 and period[4:6] == "-Q" and period[:4].isdigit() and period[6] in "1234":
        return int(period[:4]) * 4 + int(period[6]) - 1
    return None


def parse_flat(lines: Iterable[str], keys: Iterable[str]) -> dict[str, Series]:
    """{series key: {quarter: value}} for the wanted keys from a BIS bulk `_csv_flat` table.

    The key is the dimension codes between ACTION and TIME_PERIOD joined by dots, e.g.
    'Q.US.H.A.M.770.A' (total credit) or 'Q.US.R.628' (property prices). Empty and NaN values
    are missing; non-quarterly periods are skipped."""
    want = set(keys)
    rd = csv.reader(lines)
    head = [h.split(":", 1)[0].strip() for h in next(rd)]
    a, t, v = head.index("ACTION"), head.index("TIME_PERIOD"), head.index("OBS_VALUE")
    out: dict[str, Series] = {k: {} for k in want}
    for r in rd:
        if len(r) <= v:
            continue
        key = ".".join(_code(c) for c in r[a + 1 : t])
        if key not in want:
            continue
        q = _quarter(r[t].strip())
        val = r[v].strip()
        if q is None or val in ("", "NaN", "NA"):
            continue
        out[key][q] = float(val)
    return out


def tc_key(c: str, sector: str) -> str:
    """BIS total credit to `sector` ('H' households, 'N' non-financial corporations) from all
    lenders, market value, percent of GDP, adjusted for breaks."""
    return f"Q.{c}.{sector}.A.M.770.A"


def spp_key(c: str) -> str:
    """BIS real residential property prices, index 2010 = 100."""
    return f"Q.{c}.R.628"


KINDS = {
    "hh": (TC_FILE, lambda c: tc_key(c, "H")),
    "corp": (TC_FILE, lambda c: tc_key(c, "N")),
    "hp": (SPP_FILE, spp_key),
}


def cache() -> Path:
    return Path(os.environ.get("GRIMSTRADE_CACHE", "~/data/grimstrade")).expanduser()


def load_open(kind: str, markets: Iterable[str]) -> dict[str, Series]:  # pragma: no cover
    """{market: {quarter: value}} of one series kind ('hh', 'corp', 'hp') from the BIS file.

    One current vintage: any dose built from it is a latest-vintage dose, not the as-known
    (vintage) dose of W53-W55; work that uses it says so."""
    rel, keyf = KINDS[kind]
    ms = list(markets)
    with zipfile.ZipFile(cache() / rel) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        with z.open(name) as f:
            got = parse_flat(io.TextIOWrapper(f, encoding="utf-8-sig"), [keyf(c) for c in ms])
    return {c: got[keyf(c)] for c in ms}


def fetch() -> None:  # pragma: no cover - network
    """The one bulk file this lane needs (robots.txt of data.bis.org allows /static/bulk/)."""
    import hashlib
    import json
    import urllib.request
    from datetime import UTC, datetime

    folder = cache() / snaps.P8R2_BIS_PIN
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / Path(SPP_FILE).name
    if dest.exists():
        return
    req = urllib.request.Request(SPP_URL, headers={"User-Agent": "grimstrade-research/0.1"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = resp.read()
    dest.write_bytes(data)
    rec = {
        "file": dest.name,
        "url": SPP_URL,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    with (folder / "manifest.jsonl").open("a") as m:
        m.write(json.dumps(rec) + "\n")
    print(rec["file"], rec["bytes"], rec["sha256"])


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:] == ["fetch"]:
        fetch()
    else:
        import p8resource2_check

        p8resource2_check.main()
