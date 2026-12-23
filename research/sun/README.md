# Solar park forecaster (practice stage, stopped)

**Stopped 23 December 2026:** no real gain over the strongest rival (about 0.1%, bar 3%). See `PROGRESS.md`.

Output of a solar park for every quarter hour, with a range, from public weather runs. Built for Dutch
parks; so far tested only on public US practice farms, because no Dutch park output or imbalance
prices are available yet. Separate from the daily trading robot: nothing here runs in it.

Two forecasts per quarter hour, each made only from what was public at that moment:

| Forecast | Made | For |
|---|---|---|
| Day-ahead | 17:00 UTC the day before (noon on the US East coast) | what to sell in the day-ahead auction |
| Intraday | every hour at quarter past | the four quarters that start 1 to 2 hours later |

Order to run (set `SUN_HOME` to a folder outside git, `SUN_SEALED` to the locked folder):

1. `farms.py` downloads the farms; rows of the locked last year go straight to `SUN_SEALED`, unseen.
2. `wx.py`, `sat.py` (or several at once with `multi.py`): weather runs and satellite pictures.
3. `feat.py SITE`: everything known at the moment of each forecast.
4. `gbm.py`, `nn.py`: the standard rival and our models, refitted as time moves on.
5. `core.py`: the score. One euro rate for every MWh sold but not made, or made but not sold.
6. `peek.py SITE MOMENT`: replaces everything after a moment with noise and checks that no earlier
   forecast input changes.
7. `naive.py`, `stack.py`, `report.py`: the simple check, the mixes and the comparison per period.

Sources, checked before the first download (December 2026):

- Farm output: `oedi-data-lake/pvdaq` on Amazon, US Department of Energy, CC BY 3.0 US
  (DOI 10.25984/1846021).
- HRRR, GEFS and GOES pictures: NOAA open data on Amazon, free to use with attribution.
- `hrrrzarr`: the University of Utah's copy of HRRR, same registry entry as NOAA's.
- These buckets have no robots.txt; all are in the AWS open-data registry for use by programs.
