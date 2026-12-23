# Progress

**Result: pass.** The one look at the 36 held-back stations was taken on 23 December 2026 (last section). All
scores above that section are practice, on development stations.

## 23 December 2026, first stage: set-up and the critic's no-core fixes

**Set-up.** `grid/setup.sh` ran start to finish on the new machine. The leak tests pass. Two problems, both
solved:
- Jobs that start together all converted the model file and three of four failed. `setup.sh` now converts
  it once. The converted file was checked: identical to a fresh conversion.
- Chronos-3 tiny takes about 2.9 GB per process at its default batch of 4. Within 10 GB: three at once.

**Speed here.** Tiny takes 0.15 core-seconds per station-day, a third of the handover's number.

**The critic's findings, each checked in the code before changing anything**

| Finding | Done |
|---|---|
| 4. Old scores kept, missing stations skipped | A new run sets the old folder aside. Official and quick scores stop when a station or a scored quarter-hour is missing (`--partial` to override). Stations and rows are printed. Two new tests. |
| 5. What Chronos-3 was trained on | List read to its end (77 sources): no Liander, no other Dutch grid company, no ENTSO-E, not this benchmark. Belgian, Danish and British grid data are in it, up to 15 January 2025. `PROTOCOL.md` corrected. Model version pinned, also in the official runner. |
| 6. Missing tries | `mean_shift.py`, `blend.py` and `zscore.py` log every score. 12 missing looks added by hand; the handover gives no exact number for six of them. |
| 9. Training rows chosen with hindsight | Training uses every published outcome. On the 19 stations that adds 4,728 quarter-hours to 551,535. The leak test now covers it. |
| 06:00 quarter-hour | Load stamped exactly 06:00 is no longer used by our inputs or training. The neighbours' average in `zeroshot.py` still does; to change once the graphics-card commit is in. |
| `zscore.py` tilt scale | No tilt where a station has no history yet, as in the saved forecasts. `--each` only works with `--dev`. |

Because of 9 and the 06:00 change, `t1` and the mean-shift scores in the handover are not exactly
comparable with new runs.

## 23 December 2026, second stage: our Chronos-3 forecasts were not quite the official ones

**Critic's finding 3 was right to ask.** On one feeder (tiny, all 305 scored days) our forecasts differed from the
official code's by 0.14% of the station's range on average. The engine was not the cause: with the official
engine (ONNX Runtime) the gap stayed at 0.13%. Our inputs differed in two ways:
- the three weather rows were in another order than in the benchmark;
- the network's window is 16 quarter-hours longer than three days. The benchmark leaves those empty, we
  filled them with weather forecasts.

Both are fixed in `zeroshot.py`. On four dates every input value now equals the official one, and so does
the output (largest difference 0.00000005 of the range). A new test in `test_leak.py` guards it. The
effect on the score of that feeder was small: 0.03616 ours, 0.03612 official.

All tiny forecasts are being made again, with full precision. The scores below come from the old
forecasts and stand as tries.

**Deciding tests, 19 development stations, practice, old inputs, tilted, peak-weighted**

| Test | Score | Rival on the same days | Verdict |
|---|---|---|---|
| History 120 days instead of 60 (every third day) | 0.05019 | 0.05062 | 0.8% better; the bar was 1.5% |
| History 300 days (every twelfth day) | 0.04990 | 0.05015 | 0.5% better |
| Small network as corrector | 0.05276 | 0.05046 | worse |
| The same with Chronos-3's inner state | 0.05319 | 0.05046 | worse |
| Tree model as corrector (`trees-19`) | 0.04960 | 0.05046 | 1.7% better, unweighted 0.0489 against 0.0503 |

Tests 1 and 2 both fail their bar. By the handover's own rule 0.049 is unlikely, unless Chronos-3 small
lifts everything. The averages with extra inputs (`wide`, `neighbour`) are not scored yet.

## 23 December 2026, third stage: the real bar

**Our forecasts equal the official ones.** After the fix, tiny was compared with the official code over the
whole year: feeder Ureterp (29,277 quarter-hours) and wind park Opmeer (28,407, reports two days late).
No difference to six decimals of the range. The same holds for transformer OS Apeldoorn (29,277) and for
Chronos-3 small on feeder OS Edam (29,277).

**The four rows, 19 development stations, every day, practice**

| | peak-weighted | unweighted |
|---|---|---|
| Chronos-3 small, as published | 0.05036 | 0.04435 |
| the same, tilted | 0.04805 | 0.04783 |
| ours without tilt (trees on small) | 0.05078 | **0.04367** |
| ours tilted (trees on small) | **0.04761** | 0.04686 |

- Ours tilted beats small tilted by 0.9% (peak-weighted). Ours without tilt beats plain small by 1.5%
  (unweighted). Ranges (`gain.py`, 90%, weeks and stations redrawn together, 19 stations, practice):
  tilted, peak-weighted +0.3% to +1.5%, better on 18 of 19; without tilt, unweighted +1.0% to +2.2%, better
  on 17 of 19. So the gain is real on these stations, and even the top of the first range is below 2%.
- On the other score of each pair: tilted, unweighted +2.0% (+1.4% to +2.7%); without tilt, peak-weighted
  -0.8% (-1.7% to 0.0%).
- **Go or stop: the bar was 2%, so lists 4 and 5 do not start.** At most five more tries.
- The critic's guesses for the bar (0.050 plain, 0.048 tilted) were right.

**The five tries, written down before any of them is scored**
1. Average of small with other inputs or a longer history (extra weather and calendar, 120 days, neighbours'
   load) with plain small. Scored on every third day first; every single part is logged too.
2. Trees on the best average of try 1.
3. Chronos-3 small trained further on the stations' own past, walk-forward (new weights only from outcomes
   already published). This is the different learner with the best odds, and it needs the graphics card.
4. Try 3 averaged with try 1, with trees on top.
5. Kept free, for what 1 to 4 teach us.

The measure for each: ours tilted against small tilted on the same station-days, with the unweighted score
without tilt beside it. If none reaches 2%, the project stops there and says so.

**Order of the tries, after the coordinator's answer of 03:50 UTC:** try 3 goes first on the graphics card. Its
settings were fixed before any score: 28 days between refits, 400 steps at the first and 200 at each later
one, learning rate 1e-5, 8 station-days a step, 19 stations together (`finetune.py` as committed). It starts
only if the untrained model gives the same forecasts there as on the processor.

**Private-name check (asked 04:05 UTC):** `claude/crypto` fc3687df: 22 passed, 1 failed, 0 skipped.
`claude/twins` 8ccd7dc4: 22 passed, 1 failed, 0 skipped. Details went to the owner, not here.

**The graphics card works (05:08 to 05:14 UTC).** `same_forecast.py` ends in PASS for tiny and for small (four
development stations, six days each). Small on all 19 stations, every day, took 4 minutes; against the
processor's forecasts the average difference is 0.002% to 0.004% of the range, the largest 0.18%. Two stations
forecast again right after gave exactly the same numbers. These forecasts are `c3s-gpu`; the scores in the
tables come from the processor's.

**Try 3, before its first run:** the untrained model in `finetune.py` equals the processor's forecasts (two
stations, whole year, largest difference 2 in a million). The first training test ran out of graphics memory
at 8 station-days a step. It now computes each step in parts of two; the gradient is the same (checked), so
the settings above stand. No score has been looked at.

**Try 3 failed: training made Chronos-3 small worse** (06:06 UTC run, 12 minutes on the card, settings as written
above; 19 development stations, every day, practice)

| | peak-weighted | unweighted |
|---|---|---|
| Chronos-3 small, plain | 0.05036 | 0.04435 |
| trained further, plain | 0.05614 | 0.04729 |
| Chronos-3 small, tilted | 0.04805 | 0.04783 |
| trained further, tilted | 0.05201 | 0.04877 |

- Tilted against tilted, peak-weighted: -8.2% (90% range -10.6% to -6.0%), better on 0 of 19. Plain against
  plain, unweighted: -6.6% (-8.5% to -5.1%), better on 0 of 19.
- Not a fault in the script, as far as checked: days before the first refit are unchanged, and the untrained
  model has the same loss in training mode as in forecasting mode.
- What happened: it memorised. The loss on its own training days fell from about 3.3 (untrained, 19 early
  samples) to 1.9 in the first refit, while the error on new days rose in each of the ten four-week periods
  after a refit. Its 5% to 95% range held 68% of the outcomes in the first period and 76% to 83% later;
  untrained 85% to 89%.
- A gentler version (lower learning rate, fewer steps) is a new try, not a repair of this one. It can only
  be try 5, written down first.

**Try 1, every third day** (1,919 station-days that all four runs have, 19 development stations, practice; gains
over plain Chronos-3 small on the same days, 90% range in brackets)

| | tilted, peak-weighted | gain | plain, unweighted | gain |
|---|---|---|---|---|
| Chronos-3 small | 0.04839 | | 0.04458 | |
| extra weather and calendar | 0.04788 | +1.1% (-0.6 to +2.8) | 0.04434 | +0.5% |
| 120 days of history | 0.04773 | +1.4% (+0.4 to +2.5) | 0.04415 | +1.0% |
| neighbours' load | 0.04820 | +0.4% (-0.1 to +0.9) | 0.04446 | +0.3% |
| average of small and extra weather | 0.04755 | +1.7% (+0.7 to +2.9) | 0.04397 | +1.4% |
| average of small and 120 days | 0.04784 | +1.1% (+0.5 to +1.8) | 0.04417 | +0.9% |
| average of small and neighbours | 0.04819 | +0.4% (+0.2 to +0.7) | 0.04442 | +0.4% |
| **average of all four** | **0.04738** | **+2.1% (+1.4 to +2.8)** | **0.04381** | **+1.7% (+1.1 to +2.4)** |

**Fixed now, before the other days are forecast:** the three variants get every day of the year. Try 1 is the
equal average of all four, nothing else, judged on every day of the 19 stations against tilted small on every
day (0.04805). Try 2 is the tree model on that same average, with the settings of `s-trees-lean` and
`s-trees-flat`. The average of four was the best of seven looked at here, so expect the full year a little lower.

## 23 December 2026, fourth stage: tries 1 and 2 pass the bar

**19 development stations, every day (5,745 station-days), practice.** "Average" = equal average of Chronos-3
small and the same with extra weather and calendar, with 120 days of history, and with neighbours' load.

| | peak-weighted | unweighted |
|---|---|---|
| Chronos-3 small, as published | 0.05036 | 0.04435 |
| the same, tilted | 0.04805 | 0.04783 |
| try 1, average, without tilt | 0.04949 | 0.04354 |
| try 1, average, tilted | 0.04708 | 0.04695 |
| try 2, trees on the average, without tilt | 0.04990 | **0.04285** |
| try 2, trees on the average, tilted | **0.04666** | 0.04601 |

| Gain (90% range) | tilted against tilted, peak-weighted | without tilt against plain, unweighted |
|---|---|---|
| try 1 | +2.0% (+1.4 to +2.8), 19 of 19 better | +1.8% (+1.3 to +2.5), 19 of 19 |
| try 2 | **+2.9% (+1.7 to +4.1), 19 of 19** | **+3.4% (+2.3 to +4.5), 19 of 19** |

The bar was 2%, so lists 4 and 5 may start. Tries 4 and 5 are not used: the rule is to freeze once the bar is
passed, and try 4 would add the model that failed. One caution: the average of four was chosen on a third of
these same days, after seven combinations. The 36 closed stations are the honest test.

**Checked before freezing**
- The benchmark's own scorer gives the same numbers for try 1 (tilted) and try 2 (both rows), to five decimals.
- Leak test on a copy of the real data: every value published after the issue time was changed, for three issue
  dates; the inputs of all four versions stayed identical for five development stations (one of each type).
- Without neighbours' load (the protocol asks for this variant): trees on the average of the other three score
  0.04666 / 0.04593 tilted and 0.04999 / 0.04287 without tilt. So neighbours' load adds nothing. It stays in
  the design, because the design was fixed before this was seen.

**The design to be frozen, `final.py`:** the average of four, then the trees, with and without tilt, as in try 2.
One difference, set in the handover before any of this: the trees learn from the published past of all 55
stations, not only the 19. The table for the 19 is made once more with that (`rehearse`), to catch faults. If
ours tilted no longer beats small tilted by 2% there, nothing is frozen and the coordinator decides.

**Expect about 0.050 on all 55, not 0.049.** Small scores 0.0504 on the 19 and 0.054 on all 55 (published). If
ours keeps the same distance, 0.0467 on the 19 becomes 0.050 on the 55.

**List 4: OpenSTEF's own model ("ensemble") reproduced on the ten parks.** Unweighted rCRPS, the five values of
each group sorted, against the values read by eye from OpenSTEF's published box plot:

| | ours | published plot |
|---|---|---|
| solar | 0.043, 0.044, 0.045, 0.046, 0.055 | 0.043, 0.044, 0.045, 0.048, 0.055 |
| wind | 0.069, 0.076, 0.079, 0.085, 0.092 | 0.069, 0.075, 0.079, 0.086, 0.093 |

The group means agree to 0.001 (solar 0.0465 against 0.047, wind 0.0802 against 0.080). On wind park Opmeer
the model gave no forecast for 168 of 28,407 quarter-hours, so `official.py` refused the score; the 0.092 is on
the other 28,239. The other 45 stations were not run, so the published 0.067 itself is not reproduced.

**The coordinator's four points before the freeze**
1. and 2. `final.py look` now stops unless `grid/*.py` equals the frozen commit with nothing uncommitted, and the
   forecasts on disk have the SHA-256 written on the FROZEN line below.
3. Leak test of the whole chain (`trials/chain_leak.py`): in a copy of the real data all 6.4 million values
   published after 12 July 06:00 were changed; tables, price forecast and both tree models made again. On the
   19-station version none of the 244,416 forecasts issued up to that moment moved, and all 311,904 later ones
   did, for each model: PASS. It will be repeated with the trees trained on all 55. The first run of this test
   failed through a fault in the test: it stored the copy in another number format, and rounding in the fifth
   decimal moved the trees of the price forecast. In the original format nothing moves.
4. The two thirds of days not seen when the average was chosen (19 development stations, practice):

| Gain (90% range) | tilted, peak-weighted | without tilt, unweighted |
|---|---|---|
| try 1 | +2.0% (+1.3 to +2.9) | +1.9% (+1.3 to +2.6) |
| try 2 | +3.1% (+1.8 to +4.5) | +3.5% (+2.3 to +4.9) |

So choosing the average on the other third did not flatter it. The pass rule for the one look is in
`PROTOCOL.md`.

## 23 December 2026, fifth stage: rehearsal and freeze

FROZEN 95261165 SHA-256 a6f547e626fcdec5bd167d5d97bf5bb7637fa82526a36f33c8e21942baae7a6c

At the freeze: no score of a held-back station was made, printed or looked at.

**Rehearsal: 19 development stations, every day, practice, trees trained on all 55**

| | peak-weighted | unweighted |
|---|---|---|
| Chronos-3 small, as published | 0.05036 | 0.04435 |
| the same, tilted | 0.04805 | 0.04783 |
| ours, without tilt | 0.05004 | **0.04275** |
| ours, tilted | **0.04654** | 0.04576 |

| Gain (90% range) | peak-weighted | unweighted |
|---|---|---|
| ours tilted against small tilted | **+3.2% (+1.9 to +4.5), 19 of 19 better** | +4.3% (+3.0 to +5.6), 19 of 19 |
| ours without tilt against small as published | +0.6% (-1.1 to +2.3), 12 of 19 | **+3.6% (+2.5 to +4.8), 19 of 19** |

The bar of 2% is passed. Trained on the 19 only it was +2.9% and +3.4%.

- **Forecasts:** all four versions for all 55 stations were made on the graphics card, which was checked before
  against the processor. Complete: 55 stations, 1,590,996 scored quarter-hours, none missing in any row.
- **Leak test of the whole chain, 55 stations** (`trials/chain_leak.py 2024-07-12 final-lean final-flat`): PASS.
  For each model none of the 707,520 forecasts issued up to 12 July 06:00 moved, and all 902,880 later ones did.
- **One change to the code since the review:** the first run on all 55 stopped at its own memory limit of 10 GB,
  before any score, in the tilt (`lean` in `stack.py`). It now works in blocks of 50,000 rows. Old and new give
  identical numbers on all 611,040 quarter-hours of the 19 stations.
- The guess for all 55 stays as written before: 0.050.

## 23 December 2026, sixth stage: the one look. Pass

Taken once, at 14:32 UTC, after the go for 95261165. Output as printed: `final-look.txt`. The table is from the
benchmark's own scorer; `fast_scores` gives the same numbers to five decimals for every row and group.

| Peak-weighted / unweighted, lower is better | 36 held back | 30 never seen | all 55 |
|---|---|---|---|
| Chronos-3 small, as published | 0.05611 / 0.04905 | 0.05372 / 0.04794 | 0.05412 / 0.04743 |
| the same, tilted (strongest rival) | 0.05347 / 0.05356 | 0.05073 / 0.05185 | 0.05160 / 0.05158 |
| ours, without tilt | 0.05500 / **0.04712** | 0.05274 / **0.04641** | 0.05329 / **0.04561** |
| ours, tilted | **0.05150** / 0.05121 | **0.04926** / 0.05005 | **0.04978** / 0.04933 |

| Gain (90% range) | 36 held back | 30 never seen | all 55 |
|---|---|---|---|
| tilted against tilted, peak-weighted | **+3.7% (+2.6 to +4.9), 36 of 36 better** | +2.9% (+2.0 to +3.9), 30 of 30 | +3.5% (+2.6 to +4.6), 55 of 55 |
| without tilt against as published, unweighted | +3.9% (+2.9 to +5.1), 35 of 36 | +3.2% (+2.3 to +4.2), 29 of 30 | +3.8% (+2.9 to +4.8), 54 of 55 |

**Verdict by the pass rule in `PROTOCOL.md`**
- Main question, the 36: gain of 2% or more and the lower end of the range above 0. **Pass.**
- The 30 never seen gain 2.9%, above 1%, so the headline stays the number of the 36.
- Second opinion, without tilt, unweighted: points the same way.
- **Old goal, 0.049 or lower on all 55: not met.** It is 0.0498. The guess written before the look was 0.050.

**Against the published scores on all 55:** Chronos-3 small 0.054 (reproduced here: 0.0541), OpenSTEF's ensemble
0.067 (not reproduced on all 55, only on the ten parks). Ours at 0.0498 is 8.0% below 0.0541. More than half of
that is the tilt alone (0.0516, 4.7%), which serves this metric: it makes the unweighted score worse. The rest
(3.5%) comes from the average of four and the trees.

**Say this with the result**
- The 2024 data are public, and Chronos-3 was trained on data up to January 2025. Its list of sources names no Dutch
  grid data, but Belgian, Danish and British grid data are in it.
- Six of the 36 were seen once before, with Chronos-3 tiny only. The 30 leave them out.
- Ours takes four forecasts and a set of tree models instead of one forecast.
- One year, one grid company. Neighbours' load added nothing on the development stations.
- The trees learn from the published past of all 55 stations, also the held-back ones, as they would in use.

The design does not change after this, and no changed one is scored on the 36.

## 23 December 2026, seventh stage: the coordinator's last four jobs

**1. Scores per station:** made, 55 rows, from the benchmark's own scorer. The table is not in the repository yet.

**2. Extra megawatts** (`headroom.py`), one run on the four rows, nothing tuned afterwards. The limits in this dataset
are made from the year's own load and are not real limits, so no megawatt below is real spare capacity. Before the run
the script got the miss rate behind `even` and a 90% range (weeks and stations redrawn together, the miss rate set
anew in every draw). `test_headroom.py` checks on made-up data: the same hours and the same miss rate for every
forecast, the same start for all, no look ahead, and that a constant tilt alone gives no megawatts.

| Main number: `even`, load going up, 42 stations | ours | rival | gain (90% range) | more on |
|---|---|---|---|---|
| tilted against tilted | 202.9 MW | 183.1 MW | +10.7% (-0.5 to +30.2) | 30 of 42 |
| without tilt against as published | 200.9 MW | 182.1 MW | +10.1% (-0.7 to +23.4) | 26 of 42 |

So about 10% more, but both ranges just include zero: **not proven**. The allowed misses are few and come together:
in the run looked at (ours, tilted) they fall on 34 to 41 days per station type, and one station causes a third to
a half of them.

| Beside it, MW summed | up: `mean` | up: `r85` | up: miss, `even` / offer | down: `even` | down: `mean` | down: `r85` | down: miss, `even` / offer |
|---|---|---|---|---|---|---|---|
| ours, tilted | 203.2 | 0.0 | 0.090% / 0.095% | 184.3 | 177.4 | 3.6 | 0.097% / 0.096% |
| small, tilted | 188.3 | 0.0 | 0.094% / 0.107% | 169.5 | 153.2 | 1.5 | 0.099% / 0.101% |
| ours, without tilt | 198.9 | 0.0 | 0.091% / 0.095% | 182.4 | 169.4 | 2.8 | 0.099% / 0.093% |
| small, as published | 192.4 | 0.0 | 0.093% / 0.105% | 181.9 | 156.5 | 0.2 | 0.098% / 0.100% |

- Feed-in (44 stations): +8.8% (+1.8 to +92.5) tilted, +0.3% (-5.7 to +57.5) without tilt. The ranges are too wide to use.
- `r85` is zero for load going up, for every forecast and station: with 9 hours of misses a year allowed, each station has
  nothing to offer in at least a quarter of the hours (ours, tilted). A promise for 85% of the time needs another budget.
- All four rows cover the same 1,079,694 quarter-hours going up and 1,131,528 going down, from 26 April: the first weeks
  only set the margin.

**3. Record:** `research/grid-1.md` and its row in `research/INDEX.md`.

**4. Checks:** the full test suite on a clean copy, in parts: 3,486 passed, 7 expected failures, 3 skipped (two of them
grid tests that need OpenSTEF; in the project's own environment all 14 pass). The private-name check with the
registry: 23 passed, no private name found. One guard test failed at first: it asks that every data-like file is either not
in the repository or listed as our own result. `tries.jsonl` and `results/tiny-dev.json` hold
only our own scores and are now on that list in `tests/test_no_downloaded_data.py`, by exact path. The rule itself is unchanged.
