# per-market-ir-1: without cross-market breadth the failed equity panels rule out a common per-market annual IR of about 0.09 (0.082 eleven, 0.090 without W41, 0.079 / 0.087 with additions); breadth B is 3-9 for most gates, and per gate the per-market IR sits 1.2-1.8 times above r_A's one-market sqrt(s), which, read post hoc, would account for most of the gap to tally-9's 0.47% (an interpretation, not a test)

**Verdict (post hoc throughout; the comparison with tally-9 was read after tally-9's numbers were known): on one per-market, per-year scale the two yardsticks roughly agree once each gate's own
scale ratio is counted. (1) Taking breadth out divides the pooled IR by sqrt(B_g); B_g (the
effective number of independent markets) is 3-9 for most gates, against 8-21 markets: cross-market
dependence takes away about half to three quarters of the breadth. (2) The per-market IR95 is 0.082
(eleven), 0.090 (without W41, tally-9's headline set), 0.079 / 0.087 with additions; 0.175 under
E-S2. Sensitivities move these by at most 0.012. (3) As an r-equivalent (IR = sqrt(s)) the ten
give 0.80%, above tally-9's horizon-matched 0.47%. The gap is mostly per-gate: at r 1% each
gate's per-market IR is k = 1.1-1.8 times (most gates) the one-market sqrt(s_A) (W41 6.6, R117 3.3, R111
2.4), so the IR yardstick credits a market-year with more information than one independent
yearly forecast. Interpretation, not a test: 0.069 (= sqrt of 0.47%) times a k of about 1.3 is about 0.09 (the gates' k are mostly 1.15-1.8, median over the 21 gates 1.46; k was not decomposed).**

DEEPER meta lane `per-market-ir-1`, 2026-12-09 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `per-market-ir-1` (from `main`, tally-9 (#519) merged in, then `main`
after #519 merged), PR #527. tally-9's DEEPER follow-up. Research only: no strategy, no new gate,
**nothing re-scored, no verdict or count change, no mechanism resurrected, nothing adopted**. No
download (0 bytes, no network); cached designs and tally-9's cached draws only.

- Card [`cards/per-market-ir-1.md`](cards/per-market-ir-1.md), pushed before any number (77c3dc8f).
- Code `research/lib/permarketir1.py`, offline tests `tests/test_permarketir1.py` (6), pushed
  before the first run (4e9cb1e8).
- Tables: [`results/per-market-ir-1.md`](results/per-market-ir-1.md), every number in
  `results/per-market-ir-1.json`; per-gate pieces in the local cache (`per-market-ir-1/`).
- Compute: one process, 3 BLAS threads; the per-gate pieces (21 designs, 50 PS surrogates each)
  took a few minutes, the readings 3 s.

## In plain words

tally-4's IR is the yearly Sharpe ratio of the position a gate implies, summed over all its
markets. With 16 markets that are not too alike, the sum looks better than any one market: that
is breadth. tally-9's r_A is a forecast in one market. To compare them, this lane works out how
many independent markets each gate really has (B) and divides the IR by sqrt(B). The run of fails
then rules out a per-market IR of about 0.09 or more. Turned into the R^2 of a yearly forecast
in one market, that is 0.8%, not 0.47%. Most of the difference is that the IR, even per market,
gives each year a little more weight than one clean yearly forecast would (overlapping outcomes,
persistence the gates' DK lags do not fully see, differences between markets).

## Check P (before any per-market number was read)

Readings with B = 1 for every gate reproduce tally-9's IR95 / IR90 (largest gap 0); this lane's
pooled A / sqrt(V) times the fitted beta reproduces each gate's real DK t (largest relative gap
2e-16); Y_g equals the years tally-9's IR map used (gap 0). **Passes.**

## Per gate (at r 1%; full table in results)

| Gate | periods a year | markets | B | B / N | IR pooled | IR per market | r_A | k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| W53 / W54 / W55 | 4 | 21 | 6.7 / 7.4 / 5.7 | 0.27-0.35 | 0.40-0.43 | 0.15-0.17 | 1% | 1.5-1.7 |
| W56 / W59 | 4 | 18 | 14.7 / 8.0 | 0.82 / 0.44 | 0.51 | 0.13 / 0.18 | 1% | 1.31 / 1.79 |
| W38 / W39 / W57 | 1 | 14 / 16 / 21 (20) | 5.8 / 5.1 / 7.2 | 0.32-0.41 | 0.26-0.34 | 0.12-0.14 | 1% | 1.15-1.40 |
| **W41** | 12 | 18 | 9.1 | 0.51 | 1.397 | **0.463** | 0.50% | **6.56** |
| W41n / W50 | 1 | 13 (11) / 20 | 6.1 / **20.7** | 0.55 / 1.04 | 0.36 / 0.50 | 0.15 / 0.11 | 1% | 1.46 / 1.09 |
| R53 / W64 / R64 | 1 | 13 / 16 / 8 | 3.0 / 5.3 / 6.5 | 0.23-0.81 | 0.25-0.34 | 0.10-0.15 | 1% | 0.98-1.46 |
| W115 | 4 | 2 | 1.71 | 0.86 | 0.255 | 0.195 | 1.48% | 1.59 |
| R106b / R106 | 1 | 15 | 6.6 / 4.2 | 0.44 / 0.28 | 0.31 / 0.24 | 0.12 | 1% | 1.18 / 1.19 |
| R111 | 12 | 19 | 4.5 | 0.24 | 0.755 | 0.356 | 2.13% | 2.41 |
| **R117** | 12 | 16 (14) | **1.47** | **0.10** | 0.400 | 0.330 | 1% | 3.28 |
| W121 | 12 | 18 | 9.1 | 0.51 | 0.555 | 0.184 | 1% | 1.83 |
| W125 | 1 | 16 | 7.5 | 0.47 | 0.348 | 0.127 | 1% | 1.26 |

B / N is mostly 0.25-0.55. Outliers: R117 0.10 (its sentiment dose moves together across the EC
countries, 14 of 16 markets with 10 years or more; review check: the per-market period sums of
the score correlate 0.14 on average across market pairs, and the per-market scales differ, both
pulling B down), W50 1.04 (B above N: equal-length independent markets give B at most N whatever
their scales, so B above N needs negative cross-market dependence; review check: the per-market
period sums of the score correlate -0.02 on average across its 380 market pairs, which with 20
markets is enough to lower the pooled variance and lift B to about N; 28 years per market, so
noisy), W56
0.82, R64 0.81, W115 0.86 (two markets). k: the annual one-year gates give 1.1-1.5, the
quarterly five on overlapping 12-month outcomes 1.3-1.8, the monthly gates on 12-month outcomes
1.8 (W121) and 3.3 (R117), R111 2.4 after its horizon map, W41 6.6 (sparse events with no
persistence on a 6-month outcome: tally-4's "W41 counts almost every row" reappears per market).

## Readings (95% / 90%)

| Reading | pooled IR (tally-9) | **per-market IR** | r-equivalent of IR95 | all markets | Y-weighted | surrogate doses |
|---|---:|---:|---:|---:|---:|---:|
| equity main (eleven) | 0.224 / 0.188 | **0.082** / 0.069 | 0.67% | 0.082 | 0.081 | 0.083 |
| equity without W41 (ten) | 0.244 / 0.208 | **0.090** / 0.078 | 0.80% | 0.090 | 0.088 | 0.092 |
| equity with additions | 0.213 / 0.178 | **0.079** / 0.066 | 0.62% | 0.079 | 0.078 | 0.079 |
| with additions, without W41 | 0.232 / 0.196 | **0.087** / 0.074 | 0.75% | 0.087 | 0.085 | 0.087 |
| with additions, E-S2 | 0.474 / 0.408 | **0.175** / 0.154 | 2.97% | 0.175 | 0.177 | 0.163 |

For comparison, tally-9's horizon-matched common r: without W41 0.47% (r90 0.35%; 0.33% with the
cross-calendar links ignored), as carded with W41 0.10%.

## Reading (post hoc throughout)

1. **Breadth is a factor of about 2.5-3 in IR.** The pooled IR95 values (0.21-0.24) become
   0.08-0.09 per market. A single market's position earning a gross annual Sharpe of 0.09 or more,
   common to every mechanism, is what the run of fails rules out (under the PS plant and tally-9's
   dependence rules).
2. **The two yardsticks roughly agree once each gate's k is counted.** For the same gate set
   (without W41), the per-market IR95 0.090 against tally-9's sqrt(s_A95) = 0.069 is a ratio of
   1.31, inside the range of the gates' own k at r 1% (mostly 1.15-1.8; median over the 21 gates
   1.46). Our interpretation (not tested here, see 3): the r-equivalent 0.80% need not contradict
   0.47%; it may be the same evidence read with the IR's per-gate credit for information per
   market-year.
3. **Why k is above 1 is not decomposed here.** Candidates: overlapping outcomes on quarterly and
   monthly rows (the five, W121, R117), dose persistence and outcome autocorrelation that the
   gates' finite DK lags do not fully see (tally-4's caveat, still open), and differences
   between markets (the root mean square across markets weights the high-scale markets). Even the
   annual non-overlapping gates give 1.1-1.5, so overlap is not the whole story.
4. **W41 still stands apart (k 6.6)**, as it did on the r yardstick; it does not carry the IR
   readings (eleven 0.082 against ten 0.090).
5. **Proposed for SUMMARY (the lead decides):** beside the pooled IR (about 0.22 / 0.21), "about
   0.08-0.09 per market (no cross-market breadth)", and the note that, read per market, the IR and
   the horizon-matched common r agree within the gates' own scale ratio (about 1.3).

## Guess against result

B JST annual 4-10 (**right** for W38, W39, W57, W41n, R106, R106b, W125, W64; **wrong** for W50
20.7 and R53 3.0); quarterly five 3-8 (**right** but W56 14.7); W115 1.3-2 (**right**, 1.71);
monthly 4-12 (**right** for R111, W121, W41; **wrong** for R117 1.47). B / N mostly 0.3-0.7
(**about right**, mostly 0.25-0.55). k 0.6-1.4 for most gates (**wrong**: most are 1.15-1.8);
W41 above 1 (**right**, 6.56). Per-market IR95 eleven 0.06-0.12 (**right**, 0.082), without W41
0.07-0.13 (**right**, 0.090); r-equivalent 0.5-1.7% (**right**, 0.80%), at or above 0.47%
(**right**), but for the stated reason (fewer independent years per market) **wrong**: the IR
credits more, not fewer.

## Limits

- Post hoc (known fails, a yardstick chosen after the earlier tallies).
- B_g uses the real dose (the card's headline); the PS surrogates give the same readings within
  0.012 (W50's B 13.9 against 20.7, W64 9.1 against 5.3, the rest closer), so the planted dose
  path matters little for the readings.
- The per-market long-run variance uses the gate's own lags on 8-125 years per market; with few
  years per market (R64, R117) it is noisy.
- The root mean square across markets is one choice; Y-weighting and dropping the 10-year floor
  move every reading by at most 0.002.
- Inherits tally-4 to tally-9's limits (rule (d) as a uniform yardstick, PS error model, lag-0
  plant, the Frechet chain as a bound, grid top 4%). Bond not covered.

## Do not redo

The per-gate B_g, c_g and k of the 21 equity gates (cache `per-market-ir-1/scales.json`).

## Follow-ups (not run)

- **DEEPER:** decompose k (lags 0 against own lags, one-market homogeneous plant against the real
  markets) to see which part of the IR's extra credit is overlap, persistence or market
  heterogeneity; it bears on tally-4's open DK-lag caveat.
- **WIDER:** the same per-market reading for the bond six (J2 joint draws).

## Rows in `tries.md`

One `note` row (the per-market IR yardstick and readings), not a try of a strategy or gate. No
gate row; counts unchanged (main: 148 mechanisms, 130 gates after W126).
