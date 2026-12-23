# Independent check of the grid forecaster, 23 December 2026

Read: code at commit 6add60dd, then the changes up to f87b8756 (the project kept committing while I worked; line numbers are f87b8756, folder `grid/`). My scripts and output: `a.py`/`a.log`, `b.py`/`bc.log`, `c.sh`, `look1.py`. No new variant was scored. The one score I computed is Chronos-3 tiny as published on the 19 development stations, which the project had already scored.

Verdict: **I found no leak that could produce a better score.** The weak points are what the scores are compared with, and checks that have not been run.

## Findings, worst first

### 1. So far all of the gain is tilt; on the benchmark's other table the model loses to plain Chronos-3 tiny
- Where: `PROTOCOL.md` lines 27-31, `train.py:140` (`--lean 1` is the default), `HANDOVER.md` score table (weighted score only).
- Show it, 19 development stations, lower is better:

| | peak-weighted | unweighted |
|---|---|---|
| Chronos-3 tiny, as published | 0.0528 | **0.0465** |
| same, tilted | 0.0505 | 0.0503 |
| tilted + first correction (`t1`) | 0.0496 | 0.0488 |

- The correction does add something to the tilted forecast on both scores (1.7% and 3%). But the final forecast is 5% worse than the untouched rival when every hour counts equally. The version without tilt, which the protocol promises, has never been run, so nobody knows whether the correction has skill of its own.
- Matters: a lot, for what may be claimed. "Better than anyone published" would be true on one of two headline tables only.
- Sure: very. Numbers from `tries.jsonl`, the exp1 log and `a.log`.
- Fix: run the correction once with `--lean 0` on development stations before the big runs. Always show both scores and four rows: rival, rival tilted, ours without tilt, ours tilted. The claim of skill rests on ours tilted against rival tilted, and ours without tilt against the rival on the unweighted score.

### 2. Development scores have no bar next to them; the real bar is about 0.045 to 0.046, not 0.049
- Where: `HANDOVER.md` ("never compare a score below with a published one", but no replacement given), `jobs/3-decide.txt`.
- Show it: tiny scores 0.0528 on the 19 and 0.057 on all 55. Scaling the same way (small/tiny from the published group tables = 0.954), Chronos-3 small should score about 0.050 on the 19, and about 0.048 when tilted. Ten percent better than small is then about 0.045.
- So today's best, 0.0496, is about level with untouched Chronos-3 small and probably behind small with the same tilt. It does use tiny as its ingredient, so a step to small should help it too.
- Matters: decides whether the 13 core-hours are worth spending, and how "deciding tests" are read.
- Sure: high on the direction; the 0.050 and 0.048 are estimates (give or take 0.001).
- Fix: run Chronos-3 small on the 19 development stations first (about 4.5 core-hours at the measured 2.8 s) and express every result as a ratio to small and to small tilted on the same station-days.

### 3. The project's own way of making Chronos forecasts has never been compared with the benchmark's way
- Where: `zeroshot.py` (own input building, OpenVINO, half precision by default at line 236), `jobs/2-check.txt` (`check-official`, `check-6h`: written, never run), `trials/half_precision.py`.
- The scorer check that passed only shows that our scorer is right. It says nothing about the forecasts. "Exact" is measured against `ov32`, itself never compared with the published engine (ONNX Runtime) on real data. The precision test covers four stations and six days each. The queued check is one feeder with no delay and no gaps.
- By reading, the inputs do match the official ones: 60 days of context, a 304-step window, the same three weather columns, the target's future blanked, the same seven quantiles taken from the native ones. So I expect agreement.
- Matters: if they differ, both the rival's rerun and our ingredient are wrong, and 13 core-hours are lost. A graphics-card version adds a third engine.
- Sure: that it is unchecked, certain. That it would fail, unlikely.
- Fix, before list 5: run `official.py chronos-3-tiny` on one feeder, one wind park (two-day delay), and one transformer. Then `official.py chronos-3-small` on one station, or a cut of days. Compare forecast by forecast, not only the score. The graphics-card path must be compared with ONNX Runtime, not with `ov32`.

### 4. Official scoring silently keeps old scores, and silently leaves out stations
- Where: `official.py:179-183` (new since 6add60dd), `:128`, `:150`; the benchmark skips any station that already has an evaluation; `stack.py:155` (`save_run`) overwrites forecasts but leaves the evaluation and any stations from an earlier run.
- Show it (`c.sh`, made-up data): scored two stations, replaced their forecasts by far worse ones under the same name, scored again: same score, 0.0371. With 13 of 15 stations missing it prints "ALL 2" and ends without an error.
- Same weakness in the quick scorer: `stack.py:147-151` drops quarter-hours without a forecast and prints neither the count nor a warning, and takes the station's range from whatever is left. `has_zeroshot` calls a station ready when only every sixth day exists. So `train.py` on a half-finished `c3s-base` would train and score on part of the year and look normal.
- Matters: a wrong final number could be published with nothing looking odd. No present score is affected: all 19 development stations had every row.
- Sure: certain, reproduced.
- Fix: `save_run` deletes the run's folder first. `official.py score` and `score_frame` stop unless every wanted station has exactly the scored number of rows; partial runs need an explicit flag. Print stations and rows beside each score.

### 5. What Chronos-3 was trained on is not settled, and the protocol says more than was checked
- Where: `PROTOCOL.md:56-57` against `HANDOVER.md:153`.
- The protocol says the published training list "names Belgian and Danish grid data but not Liander". The handover admits the list was not read to its end. No copy or link of that list is in the project's files, so I could not check either statement.
- Known from the files: the list is said to end 15 January 2025, which is after the whole scored year. The Liander measurements are open data. OpenSTEF's results page says Chronos-3 "is not trained on this data". That is a statement by the benchmark's makers, not proof.
- Not known: whether Liander's own open data, this benchmark or neighbouring Dutch series were in it; whether benchmark results were used to pick the released model. Even without Liander, Belgian and Danish load for 2024 shares the holidays, storms and sunny days.
- Matters: comparison with Chronos-3 stays fair, since ours is built on it and both would gain. It is not settled for the comparison with OpenSTEF's 0.067, which only sees the past, or for "this will work next year".
- Sure: high on what is missing.
- Fix: read the list to its end, save a copy with the date, and correct the protocol line now. Say on every page that only 2025 and 2026 data can settle it. That needs no core time.

### 6. Tries are undercounted, and the best one shown is among the missing
- Where: `trials/mean_shift.py:97-100`: each setup is scored at half and full strength, but only full strength is logged. Half strength was better all six times. The handover's 0.04980 is therefore not in `tries.jsonl`. The history-length comparisons (14, 28, 60 days and their average) are not logged either (the handover says so).
- `tries.jsonl` line 1 says stations "all" for a run on 8.
- Matters: small for the score, large for honesty: at least 10 looks are missing next to 8 logged.
- Sure: certain.
- Fix: log inside the loop, make `zscore.py` and `blend.py` log, add the missing lines by hand, and store the station count.

### 7. The held-back stations test "another station", not "another time"
- Where: `gridlib.py:43-51`, `PROTOCOL.md:14-18`.
- Every choice is tuned on the full year of 19 stations, and the other 36 are scored on that same year and weather. They also resemble each other: 24 of the 36 have a development station whose load correlates above 0.8 with theirs, 5 above 0.9, 2 above 0.95 (Drachten with Bergum, Gorredijk with Noordwolde). Week-on-week changes are less alike: 4 above 0.8.
- The headline mean over 55 also contains the 19 tuned stations.
- "Once per frozen version" allows any number of versions, hence any number of looks. The handover now says once; the protocol should too.
- Matters: moderate. It could hide a gain that is specific to 2024.
- Sure: high.
- Fix: publish three numbers: all 55, the 36, the 30 never seen. Allow one look. Give a range for the difference with tilted Chronos-3, by resampling whole weeks and stations together. Call the result "2024, tuned on part of the same year".

### 8. The six stations seen by accident: small effect
- Two different things happened. Chronos-3 tiny (a published model) was looked at on six; our own trial `t0` on four of them.
- The tilt was in the protocol before any data, and the later trials used the 19 only. If those six were flattered by a full 2%, the mean of the 36 would move by about 0.3%, or 0.00015.
- Fix: as planned, report the 30 separately. In addition, `t1` was trained on 25 stations including these six; that is allowed (past outcomes only), but say so.
- Trap ahead: `zscore.py` without `--dev`, and `official.py score zs-c3s-base`, print or save scores per held-back station. Print only the 55-station and group means until the freeze.

### 9. One input to training is decided with hindsight; tiny
- Where: `table.py:187` (`scored`) used to pick training rows in `train.py:88` and `nn.py:145`. The benchmark's rule for dropping dead-flat periods uses the whole year's spread and a window that looks 12 hours ahead. Scoring with it is right (it is the benchmark's rule, same for all). Choosing training rows with it is not something one could have done at the time.
- Show it: I rebuilt the rule at each four-weekly refit from rows known then. It differs on 2,485 of 10.8 million rows, or 0.02%. With everything after 15 August spoiled, the training rows before that date changed.
- `test_leak.py:61` leaves `scored` out of the comparison, and line 76 sets it to always true, so the test cannot see this.
- Matters: far below 0.1% of the score. Sure: certain that it exists, high that it is harmless.
- Fix: train on all published outcomes, or apply the rule to known rows at each refit.

### 10. Smaller points
- **06:00 quarter-hour.** `table.py:139` and `stack.py:134` accept the load stamped exactly 06:00, which in practice may cover 06:00 to 06:15. Changing only that value moves `h_last` and, for parks, five more inputs. The benchmark's own filter also says "at or before", so this is within its rules; Chronos itself does not see it. Use "before" to be beyond doubt. Effect about nil.
- **Weather at night.** In this dataset a forecast counts as available exactly 24, 48, ... hours before the hour it is for. For 00:00 to 06:00 of the forecast day that is newer than a real weather service would have delivered by 06:00; for the other 18 hours it is older than what one would really have. It is the benchmark's choice and equal for all.
- **Model files are not pinned.** `fetch.py:51` takes the newest Chronos-3 files; the dataset is pinned. A new machine could get another model. Pin the version and note file hashes before moving.
- **`zscore.py:62`** uses the whole year's forecasts as the tilt scale where a station has no history yet: at most 1,824 quarter-hours over all 55 stations (0.1%). The saved forecasts do not do this.
- **Ensemble schedule.** With forecasts at 06:00 only, OpenSTEF's model also retrains at 06:00 instead of 00:00. That slightly helps the rival. Nobody planned to check it; one station with `--every-6h` would do.
- **Test 1 cannot compare 120 with 300 days directly.** They run on different days (every third from day 0, every twelfth from day 4), with no day in common. Each can only be compared with the 60-day run.
- **Megawatts.** Use forecasts without tilt in `headroom.py`: tilted ones are no longer honest 5% and 95% lines. The limits come from the same year's load; this is disclosed.

## Answers to the five questions
1. **Known at 06:00?** Yes for load, weather, prices, constants and station features. Exceptions: finding 9, harmless, and the 06:00 quarter-hour, within the rules. `test_leak.py` misses: which rows are trained on; `market.py`; the full `features()`; all days but one; the saved inner states; the real data's layout, where one day mixes two ages of weather forecast. I checked the first four on real data.
2. **Same stations, hours, quantiles, metric?** Yes in the scoring code. It is not enforced (finding 4). Tilt uses only the station's past 99th percentile and never the scored period's peak. Nothing in the benchmark's published rules forbids it. But the peak-weighted score rewards forecasts that are not honest probabilities, so it must be named, and the rival must get it too.
3. **Split honest?** By time yes: every refit uses only outcomes already published. By station yes, with the limits in 7 and 8.
4. **Seen in training?** Not settled, finding 5.
5. **Fair with part of the reruns?** Yes, if worded with care. At the least:
   - **Chronos-3 small: all 55 stations, every day**, scored by the official code, plain and tilted. Every sixth day is an estimate and not a base for a claim. These forecasts are our ingredient anyway, so it costs nothing extra. Must land in 0.0535 to 0.0545.
   - **Official code with the published engine** on the few stations in finding 3.
   - **OpenSTEF ensemble: the ten parks.** The results page prints the peak-weighted group means, solar 0.078 and wind 0.109, so compare with those. The box plot read by eye shows the unweighted score only. If both match, quote 0.067 as "published, parks reproduced by us". "Better on the same hours" or a range for the difference needs all 55 (9 core-hours more). The page says its baseline rows were not rerun for the latest update, so a small mismatch may come from older code.
   - The gap to 0.067 is wide. The claim that matters is against tilted Chronos-3 small.

## Checked and found right
- **Real data, everything after 15 August 06:00 spoiled** (`b.py`): none of the 92 table columns, the market inputs or the 108 model inputs moved on any earlier day, for one station and one wind park.
- Weather comes only from the versioned files; the undated weather folders are not even downloaded. Newest version at issue time is chosen as the benchmark does.
- Prices: day D's price is never used; it is published around 11:00 to 12:00 UTC the day before. The price forecast is refitted weekly on published prices.
- Normalisation and tilt scale use past, published load only. The two-day delay of parks is respected in lags, recent errors and training rows.
- Walk-forward in `train.py`, `nn.py`, `market.py`: rows are used only once published; scaling constants in `nn.py` come from the training rows.
- Chronos inputs: the target's future is blanked, other stations' loads are cut at issue time, calendar only for the future.
- Our quick scorer equals the benchmark's metric to rounding, on made-up numbers.
- Published 0.054 is indeed the best score on that page (Chronos-3 base has 0.055), and the page's group means add up to it.
- Ensemble settings in `official.py` match the example script. Scored days run 2 March to 31 December for all; load gaps all end before 1 March, so no rival loses days to them.
- Not checked: the graphics-card path, `nn.py` on real data, the inner states, the full `headroom.py` result.
