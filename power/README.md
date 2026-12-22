# Power desk

A paper trader for Europe's electricity prices. **Fake money only**: nothing here can send an order.

Every night a robot on GitHub:

1. downloads the newest prices, which came out the afternoon before,
2. waits for two weather forecasts, the last one out at about 07:34 UTC,
3. forecasts tomorrow's price for every hour in up to 43 price zones (Norway has five, Italy seven),
4. plans when a pretend battery (1 MW, 2 MWh) should charge and sell in each zone,
5. writes that down, next to what two published methods would have said,
6. pushes it to the [power-trail branch](../../../tree/power-trail) at about 08:00 UTC. The time
   GitHub received the push is the proof that the forecast came before the auction. From 10:00 UTC
   on (09:50 in summer time) nothing is locked.

GitHub starts scheduled jobs 3 to 23 hours late, so the workflow is started every hour. The first
start between 03:00 and 10:00 UTC does the work; the others stop within seconds.

The next day it scores the finished days: forecast error, and what the battery would have earned
after fees, for us and for each rival.

## What is where

- `*.py`, `RULES.md`: the desk itself, byte-for-byte copies. `SHA256SUMS` lists their fingerprints.
  **Never edit them here.** Change the desk folder, then run `scripts/sync-power.sh DESK_FOLDER`.
  `RULES.md` has the auction deadlines, fees, battery settings and their sources.
- `FROZEN.json`: the fingerprints from the moment the models were frozen. `SEALED.json`: the result
  of the one test on the sealed year. Without both the robot refuses to forecast. Neither exists
  yet: the models still have to be trained on ENTSO-E's prices.
- `zones.py`, `masks.json`: the price zones, and which weather cells speak for each. `entsoe.py`: the
  price loader. `retrain.py`: one command from an API key to frozen models.
- `requirements.txt`: exact package versions with hashes, Python 3.13. Kept apart from the rest of
  the repo, which never imports this folder.
- The keeper of the record: `src/grimstrade/power_trail.py` (append-only check, hash chain,
  deadline, scoring) and `power_weather.py` (recent weather, and the wait for
  last night's). The schedule:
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

Only after the sealed test, when `all/` holds their history. In the desk's own Python:

```sh
git worktree add --orphan -b power-trail power-trail
PYTHONPATH=src DESK_PYTHON -m grimstrade.power_trail seed --trail power-trail --desk DESK_FOLDER
uv run python -m grimstrade.power_trail publish --trail power-trail --message Seed --no-push
```

`--no-push` commits only; leaving it out pushes the branch to GitHub.

## Good to know

- The robot needs one GitHub secret, `ENTSOE_TOKEN` (Settings, Secrets and variables, Actions).
- Prices belong to the power exchanges. The robot uses them and throws them away: they are never in
  this repo, the record, a cache or an artifact.
- Each zone has its own last moment, ten minutes before its own auction closes. Switzerland and
  Serbia close an hour before the rest, Montenegro and North Macedonia earlier still. A zone that
  was too late is named in the record and not scored.
- Sources: prices from the ENTSO-E Transparency Platform; weather from NOAA GFS and ECMWF open data
  (CC BY 4.0); zone shapes from entsoe-py (MIT) and Natural Earth.
