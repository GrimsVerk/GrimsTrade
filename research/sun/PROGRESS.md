# Solar forecaster: progress

All scores here are practice scores on public US farms. The sealed year has not been opened.
Pretend money only. Nothing is proven yet.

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

## Scores

None yet.
