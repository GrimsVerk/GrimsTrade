"""Fetch the Lisbon stock-exchange files of the CMVM into the git-ignored cache (lane x1-fetch-1).

Source: CMVM (Comissao do Mercado de Valores Mobiliarios, the Portuguese securities regulator),
"Indice da Bolsa de Lisboa desde 1900": data from the book "The Lisbon Stock Exchange in the
Twentieth Century" by Jose Rodrigues da Costa, Maria Eugenia Mata and David Justino, given to the
CMVM by the authors. The file list is the one linked from the NOVA SBE library page
`https://library.novasbe.pt/databases/lisbon-stock-exchange-in-the-twentieth-century/` (nine
files). The CMVM site notice reads: information on the site is free and may be used freely if the
source is named; commercial use is forbidden. Our use: non-commercial research, files never
committed or republished, source cited in `research/x1-fetch-1.md`.

cmvm.pt robots.txt (read 2026-12-08) disallows only one css file for `*`; this script keeps 6 s
between requests (above the 5 s crawl delay the file sets for some named bots). Generic
User-Agent, no contact address. Files land in `<cache_root>/x1-fetch-1/2026-12-08/files/` with one
`manifest.jsonl` line per file (url, bytes, sha256, UTC time). Files already in the manifest are
skipped. Nothing here reads the data. Never run by tests.
Run: `python -I research/lib/x1fetch1.py`.
"""

from __future__ import annotations

import hashlib
import json
import time
import tomllib
import urllib.request
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USER_AGENT = "Mozilla/5.0 (compatible; research-fetch/1.0)"
DELAY = 6.0
SNAP = "2026-12-08"
BASE_URL = "https://www.cmvm.pt/CKEditorReactive/FileDownload?GUID="

# (file name in the cache, GUID); names are ASCII forms of the link texts on the library page.
FILES: list[tuple[str, str]] = [
    ("serie-final-1900-2013.xls", "4bfc85df-94ce-484c-a57c-98b3e52c8546"),
    ("calculo-da-serie.xls", "2e621512-6fe0-40a3-9fc9-5b6105a908a5"),
    ("fundacional-nota-metodologica.pdf", "e49f5a71-437a-47b7-8ca3-9bcf098cd596"),
    ("fundacional-informacao-estatistica.zip", "e0f0e70f-b253-4281-a5bb-808d850ac6a0"),
    ("semanal-nota-metodologica.pdf", "b3491bf3-1652-4a41-85e3-9f2bb80242f7"),
    ("semanal-informacao-estatistica.zip", "3b767938-24b1-4b56-bd8b-afc242177cc3"),
    ("impacto-das-nacionalizacoes.pdf", "ae097acc-8372-486e-a51f-a2674e008575"),
    ("calculo-das-indemnizacoes-corrigido.xls", "5fbee16d-2a5e-4b85-bccd-98315ae56cfc"),
    ("comparacao-capitalizacoes-1974-1978.xls", "38631958-3a20-47e0-8101-dc96a54f8503"),
]


def cache_root() -> Path:
    cfg = tomllib.loads((ROOT / "local.toml").read_text())
    return Path(cfg["cache"]["root"]).expanduser()


def fetch() -> None:
    base = cache_root() / "x1-fetch-1" / SNAP
    manifest = base / "manifest.jsonl"
    done = set()
    if manifest.exists():
        done = {json.loads(line)["url"] for line in manifest.read_text().splitlines() if line}
    first = True
    for fname, guid in FILES:
        url = BASE_URL + guid
        if url in done:
            continue
        if not first:
            time.sleep(DELAY)
        first = False
        out = base / "files" / fname
        out.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
            ctype = r.headers.get("Content-Type", "")
            disp = r.headers.get("Content-Disposition", "")
        if ctype.startswith("text/html"):
            # A block or error page, not a file: keep it for inspection, never as data.
            out = out.with_name(out.name + ".html-answer")
        tmp = out.with_name(out.name + ".part")
        tmp.write_bytes(body)
        tmp.rename(out)
        row = {
            "path": str(out.relative_to(base)),
            "url": url,
            "bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "content_type": ctype,
            "content_disposition": disp,
            "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
        }
        with manifest.open("a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(row["path"], row["bytes"], ctype)


if __name__ == "__main__":
    fetch()
