"""Lane r99-1: fetch the inputs of R99, the Canadian replication of W99 `bank-safe-share`
(card research/cards/r99-1.md).

- Bank of Canada Valet (keyless public API; robots.txt allows all but /wp-admin/; terms: cite the
  Bank of Canada, no circumventing request limits): group C3_MONTHLY (historical chartered bank
  assets, month-end) and series V122531 (3-month Treasury bill, monthly) -> `r99-1/boc/`.
- P8 graph CSV of publisher B's Canada Treasury bill rate (`TB_PUBB`, IFS FITB_PA) -> `r99-1/<P8>/`
  (robots allow, crawl delay 1 s). Retired by p8-exit-1 (DECISIONS 2026-12-08): the URL stays
  for the record, `_curl` refuses it, and the cached copy is kept, not used (quarantined on
  disk; R99's verdict holds without it: t +0.29 without the bill).
- Kenneth French's international country portfolios (value-weight local returns) ->
  `r99-1/french/` (robots allow `/pages/faculty/ken.french/`).

Downloaded 2026-12-07/08 UTC; files already present are kept. curl's default User-Agent, no
contact e-mail. Nothing raw goes into git.

    uv run python -I research/lib/r99_fetch.py
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
from snaps import PUBB_TBILL, p8_id, p8_label, p8path  # noqa: E402

BOC = "https://www.bankofcanada.ca/valet/observations"
# publisher B's Canada Treasury bill rate, P8 copy (R99's bill fallback)
TB_PUBB = p8path(f"r99-1/<P8>/{p8_label(PUBB_TBILL, 'CA')}.csv")
FILES = {
    "r99-1/boc/C3_MONTHLY.csv": f"{BOC}/group/C3_MONTHLY/csv",
    "r99-1/boc/V122531.csv": f"{BOC}/V122531/csv",
    TB_PUBB: f"https://p8.invalid/graph.csv?id={p8_id(p8_label(PUBB_TBILL, 'CA'))}",
    "r99-1/french/F-F_International_Countries.zip": (
        "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
        "F-F_International_Countries.zip"
    ),
}


def _curl(url: str, path: Path) -> None:
    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(url)
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-sSfL", "-m", "120", "-o", str(path), url], check=True)


def main() -> None:  # pragma: no cover - network
    from p8exit import P8RetiredError

    from grimstrade.cache import cache_root

    root = cache_root()
    for rel, url in FILES.items():
        p = root / rel
        if p.exists() and p.stat().st_size > 0:
            print(f"kept {rel} ({p.stat().st_size} bytes)")
            continue
        try:
            _curl(url, p)
        except P8RetiredError as e:
            print(f"skipped {rel}: {e}")
            continue
        print(f"fetched {rel} ({p.stat().st_size} bytes)")
        time.sleep(3)


if __name__ == "__main__":  # pragma: no cover
    main()
