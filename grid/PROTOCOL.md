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
stations is computed once per frozen version, and every look is logged in `tries.jsonl`. Published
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
