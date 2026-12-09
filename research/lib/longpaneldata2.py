# ruff: noqa: E501  (long table rows)
"""Lane longpanel-data-2: structure, coverage and pooled-IR power of three long open panels.

Step 1 only (no card): counts, coverage and dose-only properties. NO return, price change or other
outcome statistic is computed or printed, and no price value is printed. Sources (ruled OPEN by the
CoS on 2026-12-09; files never committed):

- sovereign: Meyer, Reinhart and Trebesch (2022), "Sovereign Bonds since Waterloo", QJE 137(3);
  replication deposit Harvard Dataverse doi:10.7910/DVN/RTCS2B v1.1 (CC0 1.0), archival zip.
- fourcentury: Harvey, Kellard, Madsen and Wohar (2010), "The Prebisch-Singer Hypothesis: Four
  Centuries of Evidence", REStat 92(2); Harvard Dataverse doi:10.7910/DVN/R3PF2F v3.0 (CC0 1.0).
- jacks: Jacks (2019), "From Boom to Bust: A Typology of Real Commodity Prices in the Long Run",
  Cliometrica 13(2); author's file Real-commodity-prices-1850-2025.xlsx ("freely provided to all
  comers", citation asked).

The downloads stay where the CoS put them (read only). Archives are unpacked by `zipfile` (member
names checked, no path outside the target) into NEW empty folders under
`<cache root>/longpanel-data-2/<date>/`; the deposits' .do and .gp programs are never run.

    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py unpack <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py manifest <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py readme <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py structure <date>
    uv run python -I research/lib/p8audit.py research/lib/longpaneldata2.py power <date>
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
import tomllib
import zipfile
from collections.abc import Sequence
from pathlib import Path
from statistics import NormalDist
from typing import Any
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "research" / "results"
LANE = "longpanel-data-2"
ND = NormalDist()
MECHANISMS = 150  # research/gate-null.md on main 159bdf9b (count checked by the lane)
Z = ND.inv_cdf(1 - 0.10 / MECHANISMS)  # 3.209

# inputs, relative to the cache root (where the CoS's browser downloads landed)
INPUTS = {
    "sovereign": "manual-2026-12-09/p20/dataverse_files-RTCS2B-v1.1-archival.zip",
    "fourcentury": "manual-2026-12-09/p22/dataverse_files-R3PF2F-v3.0.zip",
    "jacks": "manual-2026-12-09/p21/Real-commodity-prices-1850-2025.xlsx",
}
ARCHIVES = ("sovereign", "fourcentury")
PROGRAMS = (".do", ".gp")  # never run; unpacked only because the zip holds them


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def lane_dir(date: str) -> Path:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError(f"date must be YYYY-MM-DD, got {date!r}")
    return cache_root() / LANE / date


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ unpack, manifest


def safe_members(z: zipfile.ZipFile) -> list[zipfile.ZipInfo]:
    """Plain file members only; refuse absolute names, '..', links and folders."""
    out = []
    for info in z.infolist():
        name = info.filename
        if info.is_dir():
            continue
        if name.startswith(("/", "\\")) or ".." in Path(name).parts or "/" in name or "\\" in name:
            raise ValueError(f"unsafe member name {name!r}")
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ValueError(f"symlink member {name!r}")
        out.append(info)
    return out


def unpack(date: str) -> None:
    root = cache_root()
    for name in ARCHIVES:
        target = lane_dir(date) / name
        if target.exists() and any(target.iterdir()):
            raise FileExistsError(f"{target} is not empty: unpack only into a new folder")
        target.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(root / INPUTS[name]) as z:
            for info in safe_members(z):
                dest = target / info.filename
                with z.open(info) as src, dest.open("xb") as out:
                    out.write(src.read())
        print(f"{name}: unpacked into {target.relative_to(root)}")


def manifest(date: str) -> None:
    root = cache_root()
    lines = []
    for name, rel in INPUTS.items():
        p = root / rel
        lines.append(f"{sha256(p)}  {rel}  ({p.stat().st_size} bytes; input, read only, {name})")
    d = lane_dir(date)
    for p in sorted(x for x in d.rglob("*") if x.is_file() and x.name != "MANIFEST.sha256"):
        lines.append(f"{sha256(p)}  {p.relative_to(root)}  ({p.stat().st_size} bytes)")
    (d / "MANIFEST.sha256").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


# ------------------------------------------------------------------ readmes


def docx_text(path: Path) -> str:
    """Paragraph text of a .docx (stdlib zip + XML; no macro or embedded object is touched)."""
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    paras = []
    for p in root.iter(f"{w}p"):
        t = "".join(x.text or "" for x in p.iter(f"{w}t"))
        if t.strip():
            paras.append(t)
    return "\n".join(paras)


def readme(date: str) -> None:
    d = lane_dir(date)
    print("=== sovereign _Readme.docx ===")
    print(docx_text(d / "sovereign" / "_Readme.docx"))
    print("=== fourcentury readme_4.txt ===")
    print((d / "fourcentury" / "readme_4.txt").read_text(errors="replace"))


if __name__ == "__main__":  # pragma: no cover - CLI
    cmd, date = sys.argv[1], sys.argv[2]
    {"unpack": unpack, "manifest": manifest, "readme": readme}[cmd](date)
