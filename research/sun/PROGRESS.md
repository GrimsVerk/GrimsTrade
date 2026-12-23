# Solar forecaster: progress

All scores here are practice scores on public US farms. The sealed year has not been opened.
Pretend money only.

**Result, 23 December 2026: failed, stopped.** The virtual farms made the forecasts about 0.1% better than the best
rival. The bar to go on was 3%, the goal 10%. By the rule fixed beforehand the work stops here and nothing is tuned further.

## The test, fixed on 23 December 2026 before any of its scores existed

- Two contests: one to two hours ahead (intraday), and a day ahead. Cost: output missed per unit made, averaged over farms.
- **Rival**: tree models with every weather input we have (hourly runs, pictures, cloud motion, area averages, spread,
  the farm's own past), tuned on the practice farms themselves, 3 seeds each, then mixed with weights learned from
  earlier forecasts. Its best single model counts as a rival too: we compare with whichever scores best.
- **Ours**: the same trees, plus the virtual farms (inputs `a_far`, `a_near`, `a_now`) in a tree and a net model with the
  same seeds, through the same mixing step. Settings of our parts are not tuned.
- Gains reported apart: mixing, the net, the virtual farms.
- **Decision periods**: from April 2019 on. The two periods before have too little history and do not count.
- Intraday rows, all models: hourly run and picture both there.
- **Pass to go on**: at least 3% better than the best rival in one of the two contests. Otherwise stop. The goal stays 10%.

### Lineup, fixed after the rival's tuning and before any score with the virtual farms (23 December)

Same three tree recipes on both sides, 3 seeds each: `1` the rival's best tuned recipe with all weather inputs, `2` the
same learning output directly (or as a ratio, whichever `1` is not), `3` the best recipe on the basic inputs.

| Mix | Members |
|---|---|
| Rival | trees `1`, `2`, `3` |
| Rival plus net (control: what the net adds) | the rival and the net without virtual farms |
| Ours | the rival's three, trees `1` and `2` with virtual farms, the net with virtual farms |

The virtual farms were fitted once, with settings chosen beforehand.
Peeking test, noise after the evening before a refit, three places: 0 of 94,851 earlier values changed, all 3,015 later
ones did. Strict test in the raw data: 0 changed on farms 1278 and 1201.

## Scores (practice)

Output missed per unit made, average farm, decision periods only. Lower is better.

| | 1 to 2 hours ahead | A day ahead |
|---|---|---|
| Tested on | 14 farms, April to July 2019, 80,000 quarter hours | 16 farms, April 2019 to January 2021, 215,000 quarter hours |
| Rival: best single tree model | 19.68% | 24.64% |
| Rival: trees mixed | **19.42%** | 24.40% |
| Rival plus net (control) | 19.57% | **24.33%** |
| Ours, with virtual farms | 19.40% | 24.38% |
| **Ours against the rival mix** (95% range) | **+0.1%** (-0.6% to +1.0%) | **+0.1%** (-0.6% to +0.8%) |
| Ours against rival plus net | +0.9% (+0.5% to +1.5%) | -0.2% (-0.7% to +0.1%) |

Both ranges against the rival mix end well below 3%, so more data of the same kind is unlikely to change the answer.

What each part adds, same periods:

| Part | 1 to 2 hours ahead | A day ahead |
|---|---|---|
| Mixing the trees | +1.3% | +1.0% |
| The net, on top of that | -0.8% | +0.3% |
| Virtual farms, in the best tree | -0.8% | -0.5% |
| Virtual farms, in the net | -0.1% | 0.0% |

Gain of ours over the rival mix, per period (the first two were ruled out beforehand: too little history):

| Period from | 1 to 2 hours ahead | A day ahead |
|---|---|---|
| Dec 2018 (does not count) | +1.1% | +2.9% |
| Feb 2019 (does not count) | +3.2% | +1.4% |
| Apr 2019 | 0.0% | +0.1% |
| Jun 2019 | +0.7% | 0.0% |
| Aug 2019 | - | +0.2% |
| Nov 2019 | - | +1.1% |
| Feb 2020 | - | -0.1% |
| May 2020 | - | -0.2% |
| Aug 2020 | - | +0.3% |
| Nov 2020 | - | +1.9% |

Periods with a handful of quarter hours are left out of this table (Aug 2019 intraday, Feb 2021 day-ahead). From August
2019 the day-ahead scores rest on 5 to 7 farms. The outage rule makes no difference: the gain is +0.1% in both contests
without the kept zero hours and with all zero hours put back.

Simple check, on all periods from December 2018, one to two hours ahead: carrying the last output forward under clear
sky misses 30.6%; the best tuned tree model 21.0%.

## Why it failed, as far as we can tell
- Not a wiring fault: the virtual-farm inputs are filled in for 94% to 100% of the daytime rows, and the one for 1 to 2 hours
  ahead follows real output more closely than the hourly weather run does, on all 14 farms.
- The likely reason is that the tree model already gets the same knowledge from the pictures, the weather runs and the
  farm's own past. The virtual farms seemed to help most in the first months, when a farm has little history. That was
  seen afterwards, in periods ruled out beforehand, so it is an idea to test on new data and not a finding.

## Not tested
- Intraday between August and March in the decision periods, Dutch parks, real prices. No claim is made about them.
- The weather for August 2019 onward, the frozen code, the sealed scoring script and the page were only for a pass: not made.
- The sealed year was not opened. It stays usable for another idea.

Every model tried and every look is in `tries.jsonl`. The mixes there are named `rival`, `rivnet` (rival plus net) and `ours`.
