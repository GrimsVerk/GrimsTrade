# Power desk

A paper trader for Europe's electricity prices. **Fake money only**: nothing here can send an order.

Every morning, before the auctions for tomorrow's electricity close, a robot on GitHub:

1. downloads the newest prices, two weather forecasts and fuel prices,
2. forecasts tomorrow's price for every hour in up to 27 countries,
3. plans when a pretend battery (1 MW, 2 MWh) should charge and sell in each country,
4. writes that down, next to what simple rules and two published methods would have said,
5. pushes it to the [power-trail branch](../../../tree/power-trail). The time GitHub received the
   push is the proof that the forecast came before the auction. After 10:00 UTC nothing is locked.

The next day it scores the finished days: forecast error, and what the battery would have earned
after fees, for us and for each rival.

## What is where

- `*.py`, `RULES.md`: the desk itself, byte-for-byte copies. `SHA256SUMS` lists their fingerprints.
  **Never edit them here.** Change the desk folder, then run `scripts/sync-power.sh DESK_FOLDER`.
  `RULES.md` has the auction deadlines, fees, battery settings and their sources.
- `FROZEN.json` (arrives with the final copy): the fingerprints from the moment the models were
  frozen. Without it the robot refuses to forecast.
- `requirements.txt`: exact package versions with hashes, Python 3.13. Kept apart from the rest of
  the repo, which never imports this folder.
- The keeper of the record: `src/grimstrade/power_trail.py` (append-only check, hash chain,
  deadline, scoring) and `power_weather.py` (puts back recent weather). The schedule:
  `.github/workflows/power.yml`.

## Check the record yourself

```sh
git worktree add power-trail origin/power-trail
uv run python -m grimstrade.power_trail verify --trail power-trail
```

This recomputes the chain, checks that no commit ever changed a file, and that each forecast was
committed before its deadline. A commit's own clock can be set by hand; GitHub's list of pushes to
the branch (repository page, Activity) cannot.

## Start the record (once)

Only after the models are frozen and `all/` holds their history. In the desk's own Python:

```sh
git worktree add --orphan -b power-trail power-trail
PYTHONPATH=src DESK_PYTHON -m grimstrade.power_trail seed --trail power-trail --desk DESK_FOLDER
uv run python -m grimstrade.power_trail publish --trail power-trail --message Seed --no-push
```

`--no-push` commits only; leaving it out pushes the branch to GitHub.

## Good to know

- Prices are per country. Italy, Norway, Sweden and Denmark really have several prices each, so
  their battery results are averages nobody could trade.
- In summer time (from 28 March 2027) Switzerland and Serbia close at 09:00 UTC, before the usual
  lock. Their forecasts then prove nothing and must be left out of the score.
- Sources: day-ahead prices from Ember (CC BY 4.0); weather from NOAA GFS and ECMWF open data
  (CC BY 4.0).
