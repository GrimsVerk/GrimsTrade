# calm-drag-2, post hoc (uncarded, review-requested): forward vol against the forecasts

Written by `lib/calmdrag2_posthoc.py`. Part A's populations (sleeve invested at D, scored window, D + 183 inside it). Each cell: the mean over markets of the per-market median (`invested`: mean share of the past 364 days with the sleeve invested). `idx s52` = the index's own 52-week sigma; `s52`, `ewma10` = the sleeve's forecasts; `v30`, `v91` = the sleeve's realised vol over D + 2 .. D + 31 and D + 2 .. D + 92 (annualised).

| Set | Population | Group | idx s52 | invested | s52 | ewma10 | v30/s52 | v91/s52 | v30/ewma10 | v91/ewma10 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| nonus23 | calm | spike | 16.2% | 0.45 | 7.8% | 15.4% | 1.73 | 1.80 | 0.87 | 0.90 |
| nonus23 | calm | non-spike | 14.1% | 0.85 | 12.7% | 11.8% | 0.97 | 1.02 | 1.03 | 1.10 |
| nonus23 | all | spike | 16.6% | 0.52 | 8.9% | 17.2% | 1.68 | 1.70 | 0.85 | 0.86 |
| nonus23 | all | non-spike | 14.8% | 0.86 | 13.4% | 12.5% | 0.97 | 1.01 | 1.03 | 1.08 |
| us10 | calm | spike | 15.0% | 0.49 | 7.8% | 14.9% | 1.60 | 1.65 | 0.84 | 0.86 |
| us10 | calm | non-spike | 13.5% | 0.89 | 12.5% | 11.0% | 0.89 | 0.94 | 1.01 | 1.07 |
| us10 | all | spike | 16.3% | 0.54 | 9.0% | 17.2% | 1.59 | 1.58 | 0.82 | 0.83 |
| us10 | all | non-spike | 13.9% | 0.89 | 13.1% | 11.5% | 0.89 | 0.93 | 1.01 | 1.06 |
