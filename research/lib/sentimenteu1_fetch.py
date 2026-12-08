"""Lane sentiment-eu-1: fetch the inputs not already cached (stdlib only).

Host: `ec.europa.eu` only (the host inputs-wide-1 used; its robots.txt copy is in
`<cache>/inputs-wide-1/2026-12-08/robots/ec.europa.eu.txt`: neither
`/economy_finance/db_indicators/` nor `/eurostat/api/dissemination/` is disallowed). Content is
CC BY 4.0 (Commission legal notice; Eurostat re-use policy). Polite: inputswide1's fetcher
(skip existing files, >= 2.5 s between requests, generic User-Agent, manifest with sha256).

1. DG ECFIN consumer survey, seasonally adjusted question balances (same folder as the two
   files inputs-wide-1 cached): Q2, Q4, Q7, Q11 for the pre-2019 confidence indicator.
2. Eurostat SDMX-CSV for the paper's macro controls, 12 countries: HICP annual rate, industrial
   production index (B-D, calendar and seasonally adjusted), 10-year convergence bond yield,
   3-month money-market rate (the euro area's for euro members).

    python3 -I research/lib/sentimenteu1_fetch.py [OUT_DIR]
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputswide1_fetch import ECFIN, Fetcher  # noqa: E402

GEOS = ("AT", "BE", "DK", "FI", "FR", "DE", "IE", "IT", "NL", "ES", "SE", "UK", "EA")
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/"
_G = "+".join(GEOS)
FILES: tuple[tuple[str, str], ...] = (
    (ECFIN + "consumer_total_sa_nace2.zip", "ecfin/consumer_total_sa_nace2.zip"),
    (EUROSTAT + f"prc_hicp_manr/M.RCH_A.CP00.{_G}?format=SDMX-CSV", "eurostat/prc_hicp_manr.csv"),
    (EUROSTAT + f"irt_lt_mcby_m/M.MCBY.{_G}?format=SDMX-CSV", "eurostat/irt_lt_mcby_m.csv"),
)
# a list of geos in one key fails (HTTP 400) when one code is absent: one request per geo
PER_GEO: tuple[tuple[str, str], ...] = tuple(
    (EUROSTAT + f"{ds}/{key}.{g}?format=SDMX-CSV", f"eurostat/{ds}/{g}.csv")
    for ds, key in (("sts_inpr_m", "M.PRD.B-D.SCA.I21"), ("irt_st_m", "M.IRT_M3"))
    for g in GEOS
)


def main(argv: list[str]) -> None:  # pragma: no cover - network
    out = (
        Path(argv[1])
        if len(argv) > 1
        else Path.home() / "data/grimstrade/sentiment-eu-1/2026-12-08"
    )
    f = Fetcher(out)
    for url, rel in FILES + PER_GEO:
        f.fetch(url, rel)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
