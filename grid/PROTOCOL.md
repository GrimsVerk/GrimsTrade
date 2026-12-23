# Protocol, written before any benchmark data was downloaded

Date: 2026-12-22. The dataset host was still blocked when this was committed.

**Task.** OpenSTEF's public Liander 2024 benchmark: 55 stations and parks, 15-minute load, forecast
for day D with what was known at 06:00 UTC on day D-1. Seven quantiles.

**Score.** The benchmark's own, unchanged code (`openstef_beam`, commit `14c1cf4`), dataset revision
pinned in that code (`dce7fe9b`). Headline: the mean over the 55 targets of
`rCRPS_sample_weighted`, the peak-weighted table of `benchmark_results.rst`. The published numbers
0.067 (ensemble) and 0.054 (Chronos-3 small) are from that table. The unweighted `rCRPS`
(published: 0.059 and 0.047) and `rMAE` are always reported beside it.

**Development and held-back stations.** Within each group, targets are sorted by the SHA-256 of
their name; the first 36% (rounded, at least 2) are development stations. Our own models are designed
and tuned on the scores of the development stations only. The score of our own models on the other
stations is computed once, for the frozen design (it said "once per frozen version"; tightened 23 December
after the critic), and every look is logged in `tries.jsonl`. Published
models are scored on all stations at any time.

**What a forecast may use.** Issue time I = D-1 06:00 UTC.
- Rows of the benchmark files with `available_at <= I`, and nothing else. No outside data.
- Trained models: outcomes available at I. Models are refitted walk-forward and never see a later row,
  including in scaling constants, calibration, blending weights and feature selection by score.
- Other stations' past loads are allowed under the same `available_at <= I` rule (a grid operator has
  them); a variant without them is reported.
- Training data starts where the benchmark's own provider starts it (2024-02-01).

**The metric is weighted by the outcome.** Weights grow with |load|, so the best forecast for this
score is not the plain quantile: it leans towards high load. Leaning is legal, but it is not skill.
So Chronos-3 with the same lean, and nothing else, is reported as its own rival, and the final model
is reported with and without the lean.

**Tries.** Every model configuration scored on real data gets one line in `grid/tries.jsonl`, dead ones
included, with the stations it was scored on.

**Extra megawatts.** Measured against each target's own limits in the dataset, on the scored days, at
an equal or lower number of quarter-hours beyond the limit than was observed. The safety margin is set
walk-forward from past days only.

**Known weakness.** The 2024 data is public, and Chronos-3 (December 2026) may have been trained on it.
Only 2025 and 2026 data that is not public can settle that.

## Added after reading the dataset card and target list, before any load data

- Licence: CC BY 4.0 (dataset), Apache 2.0 (Chronos-3 files). Sources: Liander, Open-Meteo, ENTSO-E,
  Energiedatawijzer.
- Development stations (19 of 55), as the rule above gives them: feeders Edam, Sassenheim,
  Waarderpolder, Heerenveen Pim Mulier, Ureterp; solar Oosterwolde, Leeuwarden; station installations
  Almere, Apeldoorn, Bergum, Waskemeer, Noordwolde; transformers Apeldoorn, Ede, Middenmeer, Grouw,
  Wieringerwerf; wind Alphen aan den Rijn, Opmeer. The other 36 are held back.
- The dataset's "limits" are not the stations' real limits. They are the 98th and 2nd percentile of
  the year's own load, so by construction each station passes them about 2% of the time. Megawatt
  results are therefore about how a forecast could be used, not about real capacity.
- Solar and wind parks are scaled to 0..1 and their measurements arrive two days late, so they have
  scores but no megawatts.
- Corrected 23 December, after reading the whole list (`TRAINING_DATA.md` of amazon/chronos-3-small, version
  `970fce78`, 77 sources; `python grid/fetch.py sources` fetches it). Chronos-3 saw data up to
  2025-01-15, so past the whole scored year. The list does not name Liander, any other Dutch grid
  company, ENTSO-E or this benchmark. It does name grid data from Belgium (Elia), Denmark (Energinet),
  Great Britain (Elexon, NESO) and Brazil, three British wind farms and Dutch national statistics (CBS).
  Its makers removed the series of three other benchmarks and do not mention this one. So a leak of the
  scored series looks unlikely, but 2024's storms, sunny days and holidays in neighbouring countries may
  be known to it. Only 2025 and 2026 data can settle that; say so on every page.

## The one look at the held-back stations: pass rule, set by the coordinator on 23 December, before the freeze

- **Main question, the 36 held-back stations:** ours tilted against Chronos-3 small tilted, peak-weighted.
  - *Pass:* gain of 2% or more, and the lower end of the 90% range above 0.
  - *Real but small:* lower end above 0, gain below 2%.
  - *Fail:* anything else.
- **The 30 never seen** are printed beside it. If their gain is below 1% while the 36 pass, the headline is the
  number of the 30.
- **The row without tilt, unweighted,** is reported as a second opinion. It cannot turn a fail into a pass.
- **The old goal, 0.049 on all 55,** is reported as met or not met, whatever the main question says. Beside it
  goes the guess written down before the look: 0.050.
- Every number that is published comes from the benchmark's own scorer; `fast_scores` is for checking.
- If `look` breaks off before any score of a held-back station is printed: say so in `PROGRESS.md`, repair only
  the fault and ask the coordinator for a second go. If any score was printed, that was the look.
