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

**Next:** tiny on the 19 stations, our forecasts against the official ones one by one, the deciding
tests, then Chronos-3 small on the 19.
