# grid-1: day-ahead load forecasts for 55 Dutch grid stations

2026-12-23, branch `claude/grid`. Research on open data: no money, no market, no strategy, no gate, no change
to the runner. Full log: `grid/PROGRESS.md`; rules set beforehand: `grid/PROTOCOL.md`; every score looked at:
`grid/tries.jsonl`.

**Question.** Can the public Liander 2024 benchmark (OpenSTEF, 55 stations, forecast at 06:00 UTC for the next
day) be forecast better than anyone has published, by more than the metric's own quirk gives away?

**Verdict: pass, once, on stations kept closed until the design was frozen.** Ours beats the strongest rival by
3.7% on the 36 held-back stations (90% range +2.6 to +4.9; the bar was 2%) and on 36 of 36. The older goal, 0.049
or lower on all 55, was **not met**: 0.0498.

| Benchmark's own scorer, lower is better: peak-weighted / unweighted | 36 held back | 30 never seen | all 55 |
|---|---|---|---|
| Chronos-3 small, as published (0.054) | 0.0561 / 0.0491 | 0.0537 / 0.0479 | 0.0541 / 0.0474 |
| the same, tilted to peaks (strongest rival) | 0.0535 / 0.0536 | 0.0507 / 0.0519 | 0.0516 / 0.0516 |
| ours, without tilt | 0.0550 / **0.0471** | 0.0527 / **0.0464** | 0.0533 / **0.0456** |
| ours, tilted | **0.0515** / 0.0512 | **0.0493** / 0.0501 | **0.0498** / 0.0493 |

OpenSTEF's own best model is published at 0.067; that was reproduced here on the ten solar and wind parks only.

Scores for each of the 55 stations: `grid/results/final-stations.csv`.

**Design.** The equal average of four forecasts by Chronos-3 small (as published; with extra weather and calendar;
with 120 days of history; with neighbours' load), then tree models that learn the correction walk-forward from
what was already published. The tilt weighs each forecast the way the metric weighs the hours.

**Extra megawatts: about 10% more, not proven.** If a new flexible customer is told each morning how much it may
draw, with 0.1% of the time as the allowed miss rate (42 stations, 26 April to December, one run):

| `even`, load going up, summed | ours | rival | gain (90% range) |
|---|---|---|---|
| tilted against tilted | 202.9 MW | 183.1 MW | +10.7% (-0.5 to +30.2) |
| without tilt against as published | 200.9 MW | 182.1 MW | +10.1% (-0.7 to +23.4) |

**The limits in this dataset are made from the year's own load and are not real limits**, so no megawatt here is
real spare capacity. `even` sets the miss rate with hindsight, the same for every forecast. In more than 15% of the
hours every station has nothing to offer, with any of the forecasts.

**Limits.** One year, one grid company. The 2024 data are public and Chronos-3 was trained on data up to January
2025; its source list names no Dutch grid data, but does name Belgian, Danish and British grid data. Six of the 36
stations were seen once before, with a smaller model. Ours takes four forecasts instead of one. More than half of the
gain over the published 0.054 is the tilt, which makes the unweighted score worse. Further training of Chronos-3,
small neural networks and neighbours' load did not help on the development stations.

**Repeat.** `bash grid/setup.sh DATA_FOLDER`, then for each of the four versions `python grid/zeroshot.py --size small
--out NAME`: `c3s-gpu`; `c3s-wide` with `--cov wx+cal`; `c3s-c120` with `--context 11520`; `c3s-nb` with `--cov nb` (the last
three with `--batch 8`, and `--days-part 0/3`, `1/3`, `2/3`). `--engine cuda` takes about an hour, a processor much longer.
Then `python grid/final.py forecast` (30 minutes) and `python grid/official.py score final-lean`.
Megawatts: `python grid/headroom.py final-lean zs-c3s-gpu-lean final-flat zs-c3s-gpu`.

Sources: Liander, Open-Meteo, ENTSO-E and Energiedatawijzer through OpenSTEF's Liander 2024 dataset (CC BY 4.0);
Chronos-3 (Amazon, Apache 2.0).
