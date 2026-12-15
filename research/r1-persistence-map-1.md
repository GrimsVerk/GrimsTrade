# r1-persistence-map-1 (methods; no count change): in the slow20 noise cell at 200 years, R1's direct-Sharpe reading falls through 0.70 at AR(1) dose acf1 0.45; the mean-t, annual-sum and HAC-Sharpe readings stay at 76-84% up to acf1 0.7. With a 50,000-draw probe the three stopped guards read 41.1-41.5% (#586), 40.0-40.2% (#604) and 43.4% (#607)

Methods lane `r1-persistence-map-1`, 2026-12-15 (UTC), lead 4 (DEEPER), PR #614. Card
`research/cards/r1-persistence-map-1.md`, pushed (fd91a186) before any number. Simulation only:
synthetic outcomes, no outcome series read, no book record, no gate, no verdict, nothing
re-scored, **no count change**, no download. Code `research/lib/r1persist1.py` (offline tests
`tests/test_r1persist1.py`); results `research/results/r1-persistence-map-1.md` (all tables) and
the JSON files beside it. This record lays out a table for the CoS's open question Q3 (is R1's
reading (ii) annualisation the right one?). It **does not recommend** a reading.

## In short

- **(c) The crossing.** One market, monthly, 200 years, AR(1) dose, slow20 noise (a fifth of the
  noise variance in an AR(1) with annual autocorrelation 0.5): reading (ii) (direct Sharpe x
  sqrt(12)) gives 84.6% at acf1 0, 75.6% at 0.3, 68.2% at 0.5, and **falls through 0.70 at acf1
  0.451** (linear interpolation; stale cell 0.413). Reading (i) (mean-t) gives 82.0% at 0.5,
  76.0% at 0.7 and 69.6% at 0.8. In the independent-noise cells (Gaussian, t(4)) both readings
  agree within 2.5 pp at every acf1 (79.6-86.1%).
- **Why the readings differ.** At small effects the implied portfolio is p = d~ e; its lag-l
  autocorrelation is acf_dose(l) x acf_noise(l). Reading (ii) multiplies the monthly Sharpe by
  sqrt(12), which assumes p is serially uncorrelated, so its yardstick does not move with
  persistence (its plant ratio is 0.99 at every acf1 in every cell). The gate's DK t, and with it
  readings (i), (iii) and (iv), sees the long-run variance of p, larger than its variance by a
  factor F (sqrt(F) 1.27 at acf1 0.7 and 1.63 at 0.97 with 12 Bartlett lags in slow20). So a plant
  sized to direct Sharpe 0.30 carries about 1 / sqrt(F) of the t that reading (i) plants. With
  independent noise acf_noise(l) = 0 for l >= 1 and F = 1 whatever the dose: the readings agree.
- **(a) Seed-stable probe.** With the main run held at the recorded seed, a 50,000-draw probe
  (3 probe seeds) gives guard figures **#586 41.1-41.5%, #604 40.0-40.2%, #607 43.4%** (recorded
  40.4%, 38.5%, 46.8%; the recorded probe seed reproduces them exactly). Across 5 probe seeds at
  500 draws they range 40.4-43.9%, 38.5-42.4% and 41.4-46.8%. #607's slow20 mean-t figure: 66.5-69.8%
  at 500 draws, 68.7-69.0% at 50,000. Every guard stays below 70% under every setting.
- **False-positive checks (size at nominal one-sided 5%).** Independent noise: every test
  4.8-5.7%. slow20 at 200 years, acf1 0.97: the gate's DK t 13.0%, the iid Sharpe t that reading
  (ii) presumes 23.8%, the annual-sum t 12.8%, the 12-lag HAC-Sharpe t 12.5%. The gate's own
  DK t over-rejects under slow noise with a persistent dose: a validity question for past and
  future gates, not only for R1's guard (section 4, last paragraph). The map's power is measured
  against each cell's own simulated bar value (c_bar 3.25 at acf1 0, 4.80 at 0.97 in slow20),
  which is part of why reading (i) also falls below 0.70 past acf1 0.8.
- **The three stopped designs sit at about acf1 0.75 on the AR(1) axis** (POST HOC, section 5):
  their doses are persistent at lag 1 (0.83-0.94) but lose it within 6-12 months, so their slow20
  long-run factors equal an AR(1) dose with acf1 0.75-0.77. There the 200-year map reads (i)
  about 73% and (ii) about 41%, close to the recorded 66.5-77.2% and 38.5-46.8%.

## 1. Question and set-up

Three long-data designs stopped at step 1 on R1's guard: #586 short-rate-uk-long-1 (40.4% on the
full span), #604 drought-uk-long-1 (38.5%), #607 cabinet-uk-long-1 (46.8%), each on the slow20
cell's direct-Sharpe reading (ii), while the mean-t reading (i) stayed at 66.5-77.2%. R1's dated
note (DECISIONS 2026-12-09) defines the pooled IR as the per-year Sharpe of the implied portfolio,
simulates both readings and takes the lower. The CoS asked whether reading (ii) is the right
annualisation. This lane maps both readings (and two alternatives) over dose persistence and
sample length, in four noise cells, with each reading's own false-positive check.

Map engine (card, part b): one market, monthly, every month a row, market effects, the house
DK / Newey-West t with 12 Bartlett lags, no small-sample factor (`powercalib1.dk_bt`; offline test:
identical t on identical arrays). Dose: Gaussian AR(1), drawn fresh per draw. Noise cells:
Gaussian; t(4); slow20 (`powercalib1.SLOW[0]`); stale (`shortrateuklong1.POSTHOC_CELL`: 60% of
the variance an AR(1) with 0.5 a month). Per point 100,000 null draws (c_bar at 1 - 0.10/150,
c_05 at 0.95, the four sizes) and 20,000 separate draws for the readings and power; the DK t is
exactly linear in the plant on a given draw, so one draw set serves every plant (offline test).
Grid: acf1 {0, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.97} x years {100, 155, 200, 300, 400}, all
run (no cut).

Readings of "pooled per-year IR 0.30" (each turned into a per-market plant by its ratio at
per-market IR 0.30, as `guard_power` does):

| reading | yardstick | its own false-positive check (one-sided 5%) |
|---|---|---|
| (i) mean-t (R1 today) | mean t shift / sqrt(years) | T1: the gate's DK t (12 lags) >= 1.645 |
| (ii) direct Sharpe (R1 today) | mean / SD of monthly p, x sqrt(12) | T2: the iid Sharpe t, mean / SD x sqrt(months) >= 1.645 |
| (iii) annual-sum Sharpe | mean / SD of p summed over each calendar year | T3: the annual t >= Student-t(years - 1) 95% |
| (iv) HAC Sharpe | monthly mean x 12 / sqrt(12 x 12-lag Bartlett long-run variance of p) | T4: the HAC-Sharpe t (12 lags) >= 1.645 |

Power is always that of the gate's test (DK t) against the cell's own simulated bar value c_bar
(R1's basis); the "size held at 5%" table uses c_05 instead. The readings differ only in how
large a plant "pooled IR 0.30" means.

## 2. The map at 200 years (power at pooled IR 0.30, %, against c_bar)

| dose acf1 | Gaussian (i) / (ii) | t(4) (i) / (ii) | slow20 (i) / (ii) / (iii) / (iv) | stale (i) / (ii) / (iii) / (iv) |
|---|---|---|---|---|
| 0 | 84.0 / 85.3 | 83.3 / 84.4 | 83.4 / 84.6 / 84.3 / 84.1 | 83.6 / 84.9 / 84.5 / 84.4 |
| 0.3 | 84.6 / 85.9 | 83.5 / 84.8 | 81.5 / 75.6 / 82.5 / 82.4 | 84.6 / 76.3 / 85.2 / 85.1 |
| 0.5 | 82.9 / 84.1 | 83.0 / 84.2 | 82.0 / 68.2 / 83.1 / 83.0 | 81.8 / 65.1 / 83.3 / 83.2 |
| 0.6 | 83.7 / 85.4 | 81.3 / 83.1 | 78.8 / 58.9 / 80.7 / 80.7 | 81.8 / 60.9 / 83.3 / 83.3 |
| 0.7 | 83.4 / 85.0 | 82.6 / 84.4 | 76.0 / 48.0 / 77.9 / 78.2 | 80.0 / 53.7 / 81.5 / 81.5 |
| 0.8 | 81.5 / 83.5 | 84.6 / 86.1 | 69.6 / 35.0 / 72.3 / 73.0 | 78.0 / 46.7 / 81.2 / 81.3 |
| 0.9 | 82.9 / 85.3 | 82.1 / 83.9 | 56.9 / 20.1 / 60.9 / 62.3 | 76.1 / 40.8 / 80.5 / 80.7 |
| 0.95 | 79.6 / 82.0 | 82.4 / 84.5 | 39.8 / 10.3 / 44.4 / 46.2 | 76.6 / 38.2 / 81.3 / 81.7 |
| 0.97 | 82.1 / 84.6 | 81.2 / 83.6 | 35.5 / 8.3 / 39.6 / 41.5 | 72.3 / 33.1 / 78.1 / 78.7 |

Gaussian and t(4): (iii) and (iv) lie within 0-7.6 pp of (i) (above it at high acf1). Monte
Carlo: power SE <= 0.35 pp; c_bar comes from about 67 exceedances of 100,000, so it carries its
own noise (Gaussian 200 years: 3.21-3.37 over acf1 values that should all give about the same
value), which moves neighbouring entries by up to about 3 pp. The years 100, 155, 300 and 400
tables are in the results file.

The slow20 cell over sample length (power at pooled IR 0.30, %, (i) / (ii); Gaussian and t(4)
rise from 32-43% at 100 years to 99.5-99.8% at 400, the two readings within 4.0 pp):

| dose acf1 | 100 y | 155 y | 200 y | 300 y | 400 y |
|---|---|---|---|---|---|
| 0 | 38.9 / 41.4 | 69.5 / 71.9 | 83.4 / 84.6 | 97.3 / 97.7 | 99.8 / 99.8 |
| 0.3 | 37.2 / 33.1 | 66.3 / 60.6 | 81.5 / 75.6 | 96.9 / 94.7 | 99.8 / 99.3 |
| 0.5 | 35.4 / 26.4 | 63.8 / 49.3 | 82.0 / 68.2 | 96.5 / 89.7 | 99.6 / 97.6 |
| 0.6 | 34.0 / 22.3 | 62.4 / 44.1 | 78.8 / 58.9 | 96.6 / 85.8 | 99.5 / 95.4 |
| 0.7 | 32.4 / 17.5 | 59.3 / 34.7 | 76.0 / 48.0 | 95.3 / 77.4 | 99.2 / 90.5 |
| 0.8 | 28.0 / 11.9 | 50.9 / 22.0 | 69.6 / 35.0 | 92.0 / 60.9 | 98.2 / 78.8 |
| 0.9 | 16.7 / 5.2 | 40.7 / 13.4 | 56.9 / 20.1 | 83.6 / 36.9 | 94.7 / 53.7 |
| 0.95 | 12.7 / 3.6 | 27.3 / 6.9 | 39.8 / 10.3 | 70.9 / 22.8 | 86.6 / 33.9 |
| 0.97 | 9.6 / 2.6 | 22.3 / 5.4 | 35.5 / 8.3 | 61.4 / 15.8 | 82.0 / 27.4 |

## 3. Where reading (ii) falls through 0.70

The dose acf1 (AR(1)) at which power at pooled IR 0.30 falls through 0.70, linear interpolation
between grid points ("all below": under 0.70 already at acf1 0; "none": above 0.70 at every acf1
up to 0.97):

| cell, reading | 100 y | 155 y | 200 y | 300 y | 400 y |
|---|---|---|---|---|---|
| slow20, (ii) direct Sharpe | all below | 0.05 | **0.451** | 0.745 | 0.835 |
| slow20, (i) mean-t | all below | all below | 0.794 | 0.952 | none |
| slow20, (iii) annual-sum | all below | 0.12 | 0.820 | 0.960 | none |
| slow20, (iv) HAC Sharpe | all below | 0.09 | 0.828 | 0.965 | none |
| stale, (ii) direct Sharpe | all below | 0.00 | 0.413 | 0.847 | none |
| stale, (i) mean-t | all below | all below | none | none | none |
| Gaussian, t(4), both readings | all below | 63-71% at every acf1 (noise around 0.70) | none | none | none |

At 155 years every cell sits near 0.70 at acf1 0 (66-72%), as R1's note expected (about 155
years for 0.70 before the small-sample correction), so crossings there are mostly Monte Carlo
noise. At 200 years the slow20 crossing by reading (ii), 0.451, is the one the CoS asked for;
reading (i)'s own crossing is 0.794.

## 4. False-positive checks (size at nominal one-sided 5%, %, 200 years)

| dose acf1 | Gaussian T1 / T2 / T3 / T4 | t(4) | slow20 | stale |
|---|---|---|---|---|
| 0 | 5.1 / 5.0 / 4.9 / 5.1 | 5.2 / 5.1 / 5.1 / 5.2 | 5.0 / 4.9 / 4.9 / 5.0 | 5.0 / 4.9 / 4.9 / 5.0 |
| 0.5 | 5.1 / 5.0 / 5.0 / 5.1 | 5.0 / 4.9 / 4.9 / 5.0 | 5.3 / 7.7 / 5.2 / 5.2 | 5.3 / 8.1 / 5.2 / 5.3 |
| 0.7 | 5.2 / 5.0 / 5.0 / 5.1 | 5.3 / 5.1 / 5.1 / 5.2 | 6.2 / 10.8 / 5.9 / 6.0 | 5.5 / 9.7 / 5.3 / 5.4 |
| 0.8 | 5.2 / 5.0 / 5.0 / 5.1 | 5.1 / 4.9 / 4.9 / 5.0 | 7.0 / 13.5 / 6.7 / 6.7 | 5.5 / 10.8 / 5.3 / 5.4 |
| 0.9 | 5.4 / 5.1 / 5.1 / 5.2 | 5.2 / 5.0 / 5.0 / 5.1 | 9.1 / 17.8 / 8.8 / 8.7 | 5.8 / 12.0 / 5.5 / 5.6 |
| 0.97 | 5.4 / 5.1 / 5.1 / 5.1 | 5.2 / 4.9 / 4.9 / 4.9 | 13.0 / 23.8 / 12.8 / 12.5 | 6.1 / 12.9 / 5.8 / 5.8 |

(Every acf1 and the years 100, 155, 300, 400 in the results file; the sizes barely move with the
sample length.) Read with the readings: T2, the test reading (ii)'s sqrt(12) presumes, is the
most oversized wherever the noise has a slow part (23.8% in slow20 at acf1 0.97); T1, T3 and T4
are oversized too in slow20 at high acf1 (12.5-13.0%) because 12 lags, or one-year sums, do not
reach the slow part's annual memory. Holding the size at 5% by each cell's own simulated value
(c_05, the 5% analogue of R1's floor) puts power at pooled IR 0.30, 200 years, at 88.7-99.6%
for readings (i), (iii) and (iv) in every cell and at every acf1; reading (ii) falls to 58.3%
(slow20, acf1 0.97) and 89.9% (stale, acf1 0.97); table in the results file.

**The gate's own size (review of #614).** Under slow noise with a persistent dose the gate's own
DK t (12 lags) over-rejects: 13.0% at nominal 5% in slow20 at acf1 0.97 (7.0% at 0.8). (a) This
is a validity question for past and future gates with persistent doses, not only for R1's guard.
R1 corrects it only where the critical value a gate is judged against comes from a null that
keeps the slow part (slow20 is an assumption) or from a real null that keeps the outcome's own
persistence; a gate judged before R1, or against an independent-noise synthetic value, is not
covered. At the bar the gap is larger than at 5%: a normal-approximation estimate (the
reviewer's, from the recorded null t SD: 1.47 at acf1 0.97, 1.11 at 0.8, 200 years) puts the
share of slow20 null draws past the independent-noise bar value 3.26 at about 1.3% at acf1 0.97
and 0.17% at 0.8, against 0.067% nominal: about 20 times and 2.5 times nominal. (b) This lane did
not check which past gates could be affected (kept gates' dose persistence against the noise
they were judged under); follow-up `gate-size-persist-1` in next-steps. No count change.
(c) Under every option in section 7 the gate's test and its false-positive rate are the same (T1
at the gate's critical value); T2, T3 and T4 test only each reading's own annualisation, not a
gate's size. Choosing (iii) or (iv) would change the plant a guard uses, not a gate's size.

## 5. The three stopped designs on this axis (POST HOC)

Not on the card: added after the map showed that AR(1) doses with the designs' lag-1
autocorrelation (0.83-0.94) give far lower figures than the designs' recorded ones. Each guard
dose's own sample autocorrelations (dose only, `r1persist1.design_factors`, under the P8 audit
hook) and its long-run factor in slow20 / stale:

| design | dose acf at lag 1 / 3 / 6 / 12 / 24 | slow20 sqrt(F) full / 12 lags | AR(1) acf1 with the same F (slow20 / stale) |
|---|---|---|---|
| #586 | 0.844 / 0.535 / 0.191 / -0.017 / -0.022 | 1.407 / 1.349 | 0.752 / 0.822 |
| #604 | 0.937 / 0.599 / 0.099 / -0.015 / 0.019 | 1.416 / 1.367 | 0.758 / 0.873 |
| #607 | 0.834 / 0.530 / 0.073 / 0.059 / -0.025 | 1.436 / 1.343 | 0.770 / 0.814 |

The three doses are moving sums or short flags: persistent at lag 1, gone by lag 12. In slow20
they behave like an AR(1) dose with acf1 about 0.75, where the 200-year map reads (i) 69.6-76.0%
and (ii) 35.0-48.0% (acf1 0.7-0.8): the recorded figures (i) 66.5-77.2%, (ii) 38.5-46.8% are
near it (#607's 66.5% mean-t lies below the band; 68.7-69.0% with the stable probe). So the axis that orders these designs is F (how much of the dose's persistence
overlaps the noise's), not acf1 alone. review-604's 64 / 58 / 40 / 29% at acf1 0.69 / 0.85 /
0.94 / 0.97 were for moving sums of 1, 3, 6 and 12 months, whose F grows with the window.

## 6. (a) The ratio probe

`shortrateuklong1.guard_power` gains `probe_draws` (default 500) and `probe_seed` (default the
run's seed); with the defaults it is unchanged (offline test; the recorded probe seed reproduces
all ten recorded guard cells exactly). The probe's two ratios are now one function,
`shortrateuklong1.probe_ratios`. Study: each design's guard cells with the recorded main seed,
draws and 100,000 null draws (so the critical value and the power draws are the recorded run's);
probe at 500 draws with 5 probe seeds and at 50,000 draws with 3. Power at pooled IR 0.30, %:

| design | cell | crit | recorded (i) / (ii) | 500 draws: (i) range / (ii) range | 50,000 draws: (i) range / (ii) range |
|---|---|---|---|---|---|
| #586 | Gaussian | 3.299 | 80.7 / 84.4 | 80.2-80.8 / 83.5-86.8 | 80.6-80.8 / 84.2-84.4 |
| #586 | t(4) | 3.317 | 80.5 / 84.2 | 79.5-80.6 / 82.7-84.2 | 79.5-80.0 / 82.5-83.2 |
| #586 | slow20 | 3.501 | 74.5 / 40.4 | 73.5-74.5 / 40.4-43.9 | 73.8-73.9 / 41.1-41.5 |
| #604 | Gaussian | 3.318 | 80.2 / 80.6 | 80.2-80.5 / 80.6-83.9 | 80.3-80.3 / 81.8-82.0 |
| #604 | t(4) | 3.316 | 79.8 / 83.7 | 79.5-80.5 / 79.8-83.7 | 79.4-80.3 / 81.7-82.2 |
| #604 | slow20 | 3.398 | 77.2 / 38.5 | 77.1-77.8 / 38.5-42.4 | 77.0-77.6 / 40.0-40.2 |
| #607 | Gaussian | 3.465 | 78.7 / 88.3 | 78.6-79.6 / 87.1-88.3 | 79.2-79.6 / 87.3-87.5 |
| #607 | t(4) | 3.446 | 79.7 / 87.5 | 79.5-80.7 / 86.5-87.5 | 79.7-80.2 / 87.0-87.1 |
| #607 | slow20 | 3.744 | 66.5 / 46.8 | 66.5-69.8 / 41.4-46.8 | 68.7-69.0 / 43.4-43.4 |
| #607 | stale | 3.491 | 77.1 / 60.9 | 76.0-77.4 / 60.9-62.4 | 76.8-77.1 / 61.6-62.1 |

Guard figure (lowest over cells and readings): #586 40.4 / 41.1 / 42.5 / 40.9 / 43.9 at 500
draws, 41.1 / 41.5 / 41.5 at 50,000; #604 38.5 / 41.7 / 42.4 / 41.7 / 39.1 and 40.0 / 40.0 /
40.2; #607 46.8 / 41.4 / 44.0 / 41.5 / 44.4 and 43.4 / 43.4 / 43.4. The 500-draw probe moves the
guard by up to 5.4 pp between seeds; the 50,000-draw probe by at most 0.4 pp. The remaining spread
is the main run's own Monte Carlo error (2,000 draws, SE about 1 pp; c_bar from 100,000 null
draws), which this lane did not vary. review-607's 74.3% (#607 slow20, mean-t) used another main
seed and 20,000 null draws; with the recorded main run the stable figure is 68.7-69.0%.

## 7. The amendment space (no recommendation)

Each row is a reading an R1 amendment could take, with what it does on this map and its own
false-positive check. Numbers: slow20, 200 years.

| option | what "pooled IR 0.30" means | power at acf1 0 / 0.5 / 0.7 / 0.9 | own check, size at acf1 0 / 0.7 / 0.97 |
|---|---|---|---|
| keep R1 (lower of (i) and (ii)) | (ii) binds whenever the noise has a slow part and the dose is persistent | 83.4 / 68.2 / 48.0 / 20.1 | T2 4.9 / 10.8 / 23.8 |
| (i) alone | the t the gate's own test gains per sqrt(year) | 83.4 / 82.0 / 76.0 / 56.9 | T1 5.0 / 6.2 / 13.0 |
| (iii) replaces (ii) | Sharpe of yearly sums of the implied portfolio | 84.3 / 83.1 / 77.9 / 60.9 | T3 4.9 / 5.9 / 12.8 |
| (iv) replaces (ii) | Sharpe with a 12-lag long-run variance (Lo 2002) | 84.1 / 83.0 / 78.2 / 62.3 | T4 5.0 / 6.0 / 12.5 |

Not shown as options but bearing on all of them: (1) the slow20 and stale cells are assumptions
about the outcome noise, not measurements; whether a real outcome has such a slow part is what
makes the readings differ. (2) The checks T1, T3, T4 over-reject in slow20 at high acf1 because
the noise memory exceeds 12 lags / one year (see the last paragraph of section 4: the gate's own
size is the same under every option here). (3) The map's dose is AR(1); the three
stopped designs' doses lose persistence by lag 12 (section 5).

## 8. Housekeeping

- Runs: map `uv run python -I research/lib/r1persist1.py map 2 <years>` (180 points, 2 workers
  per run, at most 4 processes, one BLAS thread each); probe study and factors under the P8 audit
  hook (`research/lib/p8audit.py`), exit 0, no refusal; the doses of #586 (long-run macro
  workbook, own statistics only), #604 (rainfall series) and #607 (event dates) were rebuilt by
  their own modules; no outcome series was opened.
- No recorded number is edited. `guard_power`'s defaults are unchanged.
- tries.md: one "methods note" row (precedent #591 power-floor-1, #601 killswitch-card-1).
- Counts unchanged.
