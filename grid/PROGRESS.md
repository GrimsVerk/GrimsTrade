# Progress

Practice scores only. Nothing is frozen; the 36 held-back stations are closed.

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

**Next:** tiny again; official against ours for the wind park and the transformer; the graphics-card check,
waiting for its turn on the card; then Chronos-3 small on the 19 stations and the four rows.
