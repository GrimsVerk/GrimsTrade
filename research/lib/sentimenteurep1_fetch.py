"""Lane sentiment-eu-rep-1 (R114): fetch the Eurostat controls for the EC survey countries W114
did not use (stdlib only).

Host: `ec.europa.eu` only (inputs-wide-1's and sentiment-eu-1's host; saved robots.txt copy in
`<cache>/inputs-wide-1/2026-12-08/robots/ec.europa.eu.txt`: `/eurostat/api/dissemination/` is not
disallowed). Eurostat content is CC BY 4.0. Polite: inputswide1's fetcher (skip existing files,
>= 2.5 s between requests, generic User-Agent, manifest with sha256). The DG ECFIN consumer file
is NOT re-fetched: sentiment-eu-1's cached copy is read.

Series (sentiment-eu-1's keys, one request per geo, since a multi-geo key fails when one code is
absent): HICP annual rate, industrial production B-D (calendar and seasonally adjusted, 2021 =
100), 10-year convergence bond yield, 3-month money-market rate.

    python3 -I research/lib/sentimenteurep1_fetch.py [OUT_DIR]
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputswide1_fetch import Fetcher  # noqa: E402

# Eurostat geo codes of the R114 candidate countries (card: research/cards/sentiment-eu-rep-1.md)
GEOS = ("BG", "CY", "CZ", "EE", "EL", "HR", "HU", "LT", "LU", "LV", "MT", "PL", "PT", "RO",
        "RS", "SI", "SK", "TR")  # fmt: skip
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/"
KEYS = (
    ("prc_hicp_manr", "M.RCH_A.CP00"),
    ("sts_inpr_m", "M.PRD.B-D.SCA.I21"),
    ("irt_lt_mcby_m", "M.MCBY"),
    ("irt_st_m", "M.IRT_M3"),
)
FILES: tuple[tuple[str, str], ...] = tuple(
    (EUROSTAT + f"{ds}/{key}.{g}?format=SDMX-CSV", f"eurostat/{ds}/{g}.csv")
    for ds, key in KEYS
    for g in GEOS
)


def main(argv: list[str]) -> None:  # pragma: no cover - network
    out = (
        Path(argv[1])
        if len(argv) > 1
        else Path.home() / "data/grimstrade/sentiment-eu-rep-1/2026-12-08"
    )
    f = Fetcher(out)
    for url, rel in FILES:
        f.fetch(url, rel)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
