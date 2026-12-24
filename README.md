# Power desk record

Written by the workflow `power.yml` on `main`. Paper only: fake money, no orders.
Append-only: no file here changes once committed, except that `ledger/chain.txt` grows.
Errors are rounded to 0.1 euro per MWh and profits to whole euros on purpose: exact ones would give
the real prices away, which are not ours to publish.
What each folder holds: `src/grimstrade/power_trail.py` on `main`. To check the whole record:

    git clone https://github.com/GrimsVerk/GrimsTrade && cd GrimsTrade
    git worktree add power-trail origin/power-trail
    uv run python -m grimstrade.power_trail verify --trail power-trail

Sources: day-ahead prices from the ENTSO-E Transparency Platform, used to forecast and to score and
not published here (they belong to the power exchanges); weather from NOAA GFS (public domain) and
ECMWF open data (CC BY 4.0), averaged per price zone by us.
