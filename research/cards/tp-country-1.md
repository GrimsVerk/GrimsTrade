# tp-country-1 card: how ordinary are W78's single-country cells (CH t +4.13, US t +3.40)?

Lane `tp-country-1` (DEEPER), written 2026-12-03 (about 08:20 UTC), **before any number of this
lane was computed** (no null draw, no dry run). Follow-up of tp-rt-gate-1 (W78, #329): "a
single-series S null for W78's per-country cells (CH +4.13, US +3.40, uncalibrated)".
Descriptive calibration study: **no gate, no gate id, no count change**.

## The cells were seen

W78's record printed four per-country cells (local publisher A 10-year excess over the 3-month rate,
summed over m+3 .. m+14, on the country's own real-time ACM TP10 level, c12 + c36 on local
excess, constant, NW 18 lags, rows 1991-01 .. 2024-07 where defined): CA +0.60, CH +4.13,
GB +1.25, US +3.40. **These numbers are seen, and CH and US were picked from four because they
were the largest.** Nothing this lane finds can make them a lead or a gate pass: the reading rule
below only labels them `ordinary` or `unusual` for the follow-up queue. An `unusual` label would
at most justify a fresh carded gate on data not used here (e.g. zc-widen-1's JP curves or the US
long history), never a verdict on these cells.

## Question

How often does a single-country t of this size arise when the dose has the real dose's own
persistence (spectrum) but no link to the outcome? W78's record names a likely cause: both
series drift with the long fall in yields, and a slow level dose on an overlapping 12-month
outcome gives wide t. Three nulls, each keeping the outcome, controls and rows fixed and
replacing only the dose:

- **(a) Own IAAFT.** Per country, 1,000 IAAFT surrogates of its own RT TP10 over its whole
  defined span (`hhcredit1.surrogates` on the one-country dose, seed 8181 + country index in
  CA, CH, GB, US order); the cell refitted on each. Per-country one-sided
  P(t >= t_obs), percentile, 95% t and 95% |t|.
- **(b) Shifted calendars with clean offsets.** Per country, the dose read k months earlier.
  (b1) linear: D(m - k), k = 25, 27, .., 199 (rows without a shifted dose dropped; a shift is
  used only if at least 150 rows remain); (b2) circular: the dose rotated by k within its own
  defined span (all rows kept), k = 24, 26, .., n - 24. **Clean offset**: |rho_k| <= 0.20, where
  rho_k is the correlation of the dose with its shifted version over the rows the shifted fit
  uses (dose only, no outcome). A family with fewer than 10 clean offsets is reported as "not
  available" for that country (expected for a trending level dose). For each available family:
  number of clean offsets, the share of their t at or above t_obs, their 95% t.
- **(c) The max over four.** A joint null that keeps each dose's spectrum and the doses'
  cross-correlation: `wide39.shared_phase_raw` (one random phase per frequency shared by the four
  countries, each rank-remapped to its own values, not demeaned across countries) on the four
  own-level RT TP10 series, 2,000 draws, seed 8190; in each draw the four per-country cells are
  refitted. **Headline: P(max_i t_i >= 4.13)**. Shown beside: P(max_i t_i >= 4.13 and the
  second largest >= 3.40); the same two shares under independent draws (draw j of (a) for each
  country, combined; 1,000 draws); the joint null's 95% quantile of max_i t_i.

Shown (descriptive, not part of the reading rule): (d) each per-country cell with a linear time
trend added as a control (W78's "both drift" explanation predicts it shrinks CH and US);
(e) the four seen t reproduced exactly (design check: must equal W78's printed CA +0.60,
CH +4.13, GB +1.25, US +3.40, else the run stops and the mismatch is reported).

## Reading rule (fixed before any number)

- **Per country** (all four reported, CH and US are the ones asked about): `unusual` if
  P(t >= t_obs) <= 5% under (a) **and** t_obs >= the 95% t of every shifted family that is
  available for it; otherwise `ordinary`.
- **Panel** (the selection-aware answer): `unusual` if the joint null (c) gives
  P(max_i t_i >= 4.13) <= 5%; otherwise `ordinary`. This label decides the follow-up line: if
  `ordinary`, close the per-country cells ("as large as a slow dose's own wander, picked from
  four"); if `unusual`, add a follow-up for a fresh carded per-country gate on unseen data (no
  lead, no count).
- Seen cells, so these labels never enter `gate-null.md`'s count.

## Guesses (before any number)

- (a) CH percentile under own IAAFT 85-97 (P(t >= 4.13) 3-15%); US 80-95. Per-country `unusual`:
  CH 30%, US 20%.
- (b) Clean linear offsets: fewer than 10 for CH and US (60%); circular family available for
  all four (70%).
- (c) P(max_i t_i >= 4.13) under the joint null 10-30%; panel label `ordinary` 75%.
- (d) Adding a trend shrinks CH and US t by more than half (55%).

## Data and code

No download. W78's cached inputs (`inflmemxc1.load()` for publisher A outcome; the real-time TP10
series from `tprtgate1.load_tp()`, the scratch file keyed to the code + cache sha256, recomputed if
missing). Code `research/lib/tpcountry1.py`, output `research/results/tp-country-1.md`, record
`research/tp-country-1.md`. numpy single-threaded, one process.
