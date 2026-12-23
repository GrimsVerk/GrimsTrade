# Solar forecaster: handover, 23 December 2026

> **Closed the same day.** The decision point was reached and the test failed: gain about 0.1%, bar 3%. Results in
> `PROGRESS.md`. The points under "Do these first" are done, except 5 (seal check) and 6 (live use), which were only for a pass.
> The state and scores below are from before that and kept as history. Do not go on tuning.

For an agent that knows nothing of the earlier work. Read `README.md` here first (what it is, sources, licences), then this.
All paths are relative to the repository unless they start with `$SUN_HOME`.

## Goal and pass rule
- 15-minute output forecasts for solar parks with honest ranges, turned into what to sell and when to switch off.
- Pass: forecast errors cost at least **10% less** than those of a well-tuned standard model on the same weather, updated as often. Stop rule: if the gain over the strongest rival is **under 3%**, stop and write that down.
- Cost = Σ|sold - produced| / Σ produced per farm, then the plain average over farms. Range: whole weeks resampled, all farms together (`core.compare`).
- No Dutch park output or imbalance prices exist yet, so the method is tried on public US farms. Any score on data the design could be adjusted on is called "practice".
- Pretend money only. No accounts, orders or messages to anyone. TenneT, ENTSO-E and KNMI are off limits until the owner opens them: no ways around.
- The repository is public: never commit data, forecasts, private park names, personal details or machine paths. Work on branch `claude/sun` only.

## The sealed year: stays closed
- `farms.py` writes every row on or after a farm's seal date (`SEALS`, last year of each of the 16 farms) straight to `$SUN_SEALED/farm/`, without printing it. Practice rows go to `$SUN_HOME/farm/`.
- Nobody working on the models opens, lists the content of, plots or scores that folder. Not once, not to check.
- Only when the code is frozen does the coordinating session run the sealed scoring, once. `score_sealed.py` is **not written yet**.
- The weather of the sealed months is not secret and may be downloaded normally.

## State
Works: farm and weather readers, clocks and units of all 16 farms, inputs for both forecasts, tree and net models, causal mix (`stack.py`), ranges (`ranges.py`), sell and switch-off rules (`decide.py`), `tests/test_sun.py`, peeking tests, virtual farms (`virtual.py`: satellite pictures used as thousands of extra farms to learn from).

An independent critic looked for use of the future and found none in the inputs (six farms, seven moments, noise in the raw meter and every weather file; clocks checked against the pictures). After its fixes, the end-to-end test of the virtual farms with the cut on the evening before a refit was run on one place: 0 of 48,056 earlier values changed, all 1,530 later ones did.

**No intraday score exists. The virtual farms are not scored.** No gain has been shown.

## Scores so far: day-ahead, practice, all to be redone
14 farms (all but 14200 and 14201), 1 December 2018 to January 2021 (most farms end by July 2019), 194,327 scored quarter hours.
The inputs have since been rebuilt in part, so these forecasts no longer line up with the rows: treat as a guide.

| Tree model (`gbm.py da`), learning output directly | Missed per unit made |
|---|---|
| `d_slow` (350 trees, rate 0.025, 63 leaves) | 26.20% |
| `d_all` (also our extra inputs) | 26.27% |
| `d_l2` (more smoothing) | 26.33% |
| `d_l31` / `d_l15` (31 / 15 leaves) | 26.4% / 26.6% |
| `d_ff25` / `d_m1000` / `d_l31m1000` | 26.7% / 26.8% / 27.0% |
| `d_site` (one model per farm) | 27.7% |
| Mix of six of these: average / median / learned weights | 26.23% / 26.13% / 26.34% |

Tuning is flat: about 26.2% is what a tree model gets. Mixing tree models with each other gains 0% to 0.5%.
On an earlier, smaller set of rows (12 farms, 142,279 quarter hours): tree 26.41%, per farm 27.93%, net with one seed 28.39%, average of the three 25.96%, which is 1.7% better than the tree (range 0.2% to 3.1%). `t_*` and `d_*` scores are on different rows: do not compare them.

`tries.jsonl` lists every model tried, 14 runs plus one look by the critic. The two mix comparisons in this section (three mixes each) come on top. New runs add to `$SUN_HOME/out/tries.jsonl`: copy them here so the count stays whole.

## Do these first (critic's findings), before any training
1. **One mask for all intraday models.** Train and score only rows where `i_k3` and `s_b1` are finite (hourly run and picture both there). Without it 28% of intraday rows have neither. `gbm.py`, `nn.py`, `stack.py` and `core.compare` must share it. State the rows and months left: with pictures to July 2019 that is December 2018 to July 2019.
2. **A fair rival.** `feats=std` denies the rival area averages, spread and 700 mb wind. Use the better of `std` and `nov` (everything but the virtual farms), tune it for intraday too (all tuning so far was day-ahead), and give it as many seeds and the same mixing step as ours. Add "last output carried forward under clear sky" as a simple check. Report the gain of averaging, of inputs and of virtual farms separately.
3. **Gain per fold.** The first folds have only months of history, which flatters the virtual farms. Do not decide on folds 0 and 1.
4. **Outage rule** (`clean.series`): an hour or more of zero in high sun is dropped, which also removes some snow and storm hours (0.4% of rows). Day-ahead it does not favour us; check intraday. Keep part-days when snow was forecast or a nearby farm also dropped, and report both scores.
5. **Before the freeze:** enforce `core.SEALS` (mask on seal date, in the farm's own clock), because `feat.py SITE sealed` returns practice and sealed rows together; store farm and time beside every forecast and check them in `stack.py` and `ranges.py`; in `nn.py` choose the "missing" flags from the first training block only.
6. For live use: hourly runs land only about 15 minutes before they are needed. Add a fallback to the run before, and test once with inputs five minutes older.

Done already: fast percentile in `feat.py` (rebuilt farm 1200: every number the same), two-day gap in the first block of `virtual.py`, right cut for `peek_virtual.py`, the critic's own test as `peek_raw.py`.

## Commands, in order
Needs Python 3.13, about 8 GB memory and 8 GB disk, and access to `oedi-data-lake`, `noaa-hrrr-bdp-pds`, `hrrrzarr`, `noaa-gefs-pds`, `noaa-goes16`, `noaa-goes19` (all `.s3.amazonaws.com`). Set `OMP_NUM_THREADS=1` and run one job per core. Times are for one core, partly estimated.

```sh
export SUN_HOME=<folder outside the repository> SUN_SEALED=<another folder outside it> OMP_NUM_THREADS=1
mkdir -p $SUN_HOME/out $SUN_HOME/raw $SUN_HOME/wx/da $SUN_HOME/wx/cl $SUN_HOME/wx/ge $SUN_HOME/wx/id $SUN_HOME/wx/sa; S=$PWD/research/sun
python3.13 -m venv $SUN_HOME/venv && $SUN_HOME/venv/bin/pip install -r $S/requirements.txt
P=$SUN_HOME/venv/bin/python

# 1. Farms, 15 min
$P $S/farms.py

# 2. Weather for the first intraday score. da, cl, ge = day-ahead; id = hourly runs; sa = pictures. Files that exist are skipped.
$P $S/multi.py da,2018-07-13,2018-12-31 cl,2018-07-13,2018-12-31 ge,2018-07-13,2018-12-31   # 2.5 s a day; repeat in parts to 2021-01-31, 40 min in all
$P $S/multi.py id,2018-07-13,2018-10-31 sa,2018-07-13,2018-10-31                              # 7 s a day; repeat in parts to 2019-07-31, 45 min in all

# 3. Inputs per farm, 1 to 2 min each. 14200 and 14201 start in June 2020 and need day-ahead weather from then on.
for i in 1199 1200 1201 1202 1203 1239 1278 1367 1403 2107 9068 9069 1283 1332 14200 14201; do $P $S/feat.py $i; done

# 4. FIRST SCORES: intraday, after point 1 above. A few minutes each.
$P $S/gbm.py id i_std feats=std form=direct trees=350 lr=0.025
$P $S/gbm.py id i_nov feats=nov form=direct trees=350 lr=0.025      # then tune the better one

# 5. Virtual farms: inputs (13 places, 2 min each), peeking test, fit (about 20 min), one look
for k in GA KER GOL CA NC HV BWI NJ DE ME FL LV HN; do $P $S/virtual.py x $k; done
$P $S/peek_virtual.py 2019-01-31T17:00 NJ ME CA                       # must say 0 changed before the cut
$P $S/peek_raw.py 1278 2018-11-06T17:00                               # must say "changed before: {}"
$P $S/virtual.py fit
$P $S/gbm.py id i_all feats=all form=direct trees=350 lr=0.025
$P $S/gbm.py da v_nov feats=nov form=direct trees=350 lr=0.025
$P $S/gbm.py da v_all feats=all form=direct trees=350 lr=0.025

# 6. Net and mix
$P $S/nn.py id n1 seeds=3 lvl=1                                       # 5 min a seed on the short rows; try full=1 as well
$P $S/stack.py id mix i_all i_nov n1
$P $S/ranges.py id mix n1
```

**Decision point.** If neither intraday nor day-ahead beats the strongest rival by 3%, stop and write that down. Only otherwise:

7. Pictures and hourly runs August 2019 to July 2020 (45 min; the sealed year of the nine farms that end in 2020, and four more farms to practise on), then day-ahead weather February 2021 to December 2025 (75 min).
8. Full run, slices for fast cloud, fog and snow, the same without the ten costliest days, ranges, asymmetric costs through `decide.py` with prices marked as made up.
9. Freeze: commit, write `score_sealed.py` (inputs with `sealed`, same refits through `SUN_FEAT` and `SUN_OUT`, sealed rows only, progress saved), dry-run it on practice data with a pretend seal date, give the coordinator the exact command.
10. A private page where the owner can try a practice day: forecast, range, what to sell, when to switch off.

## Traps
- **Pretend score by row changes.** `data()` stacks whatever is in `$SUN_HOME/feat`. Rebuild any farm and every older `out/*.npz` is void; `core.load` refuses it.
- **`$SUN_HOME/virt` switches inputs on.** When it exists, `core.data` adds the virtual-farm columns; the rival drops them through `feats=std` or `nov`.
- **Archive switch on 4 August 2018.** Several farms change from kW (or 100 W) to W and from fixed to local clocks that day. Handled in `clean.py`; the day is dropped.
- **Farm oddities.** 1403: one of two inverters failed, the other stands for both. 9069: sum of 40 inverters, its meters cover parts of the time. 9068: from 2024 inverters only. 1239 (Maine) lies under snow for months. 1367 has few usable hours. 1283 and 1332 keep one fixed clock all year.
- **Weather gaps.** Some HRRR days in 2018 and GEFS 13 to 27 July 2018 are missing at the source. `hrrrzarr` has no sunlight fields before late 2024, so sunlight comes from the GRIB files. GEFS changes version on 23 September 2020, HRRR on 3 December 2020. GOES-19 replaces GOES-16 on 7 April 2025. ECMWF open data has sunlight only since late 2024: too short to use here.
- **Farms far from the satellite** (California, Nevada) have stretched pictures; cloud motion is weaker there.
- **Direct or ratio:** on the final rows, learning the ratio to clear sky was slightly better for trees (0.5% day-ahead, 2.6% intraday). An earlier note here said the opposite. The net still learns the ratio; `lvl=1` makes the farm level an input.
- `peek_virtual.py` with a cut inside a fold cannot see a refit that learns from its own test days. Use the evening before a refit.

## What needs the owner
- Output of one or more Dutch parks, TenneT and ENTSO-E access, KNMI access.
- Access to huggingface.co: the public Liander 2024 benchmark of OpenSTEF lists solar parks, which could give real Dutch output. Its licence must be read first.
