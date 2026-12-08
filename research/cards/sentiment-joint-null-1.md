# Card sentiment-joint-null-1: a calibrated null for the two-dose regression of W114 and W117

Lane `sentiment-joint-null-1`, 2026-12-08 UTC, branch `sentiment-joint-null-1` (from `main`
7733302c, with `origin/ec-industry-1` merged in because #482 is not on `main` yet). Written and
pushed **before any number of this lane was computed**. No gate: this is a calibration note on
two gates already run (W114 `sentiment-eu-1`, EC consumer confidence; W117 `ec-industry-1`, EC
industry confidence), both kill-only passes. Source: W117's DEEPER follow-up ("a shared-phase
joint null for the two-dose regression ... so the joint cell's t values get a calibrated size").

## What is known before this card (from the two records, not recomputed here)

- The two within-country z doses correlate **+0.65** (pooled, 2,486 rows where both exist).
- Same 2,486 rows, W114's five controls, country dummies, DK t 12 lags: industry alone t -4.94,
  consumer alone t -4.67; **both in one regression: industry b -0.55 per SD, t -2.93; consumer
  b -0.17, t -1.31.**
- Under W117's single-dose shared-phase null, |t| >= 2 happened 37% of the time and the 95% |t|
  quantile was 3.50. So t -2.93 is not known to be unusual. Neither two-dose t is calibrated.
  This lane supplies the calibration.

## The regression (fixed; the record's cell 4 of W117, unchanged)

- Rows: W117's `both` rows (`ecindustry1.rows_of(inp, ctrls=inp.ctrl_cci)`): 11 countries
  (AT BE DK FI FR DE IE IT NL ES SE), dose months 2006-01..2024-12, outcome = mean French local
  value-weighted `Mkt` over m+1..m+12, every control and both doses present. IE 2023-02..2024-07
  dropped (both doses); ES 2024-10..2024-12 dropped (consumer, W114's filled months).
- Fit: pooled OLS of y on z industry, z consumer (each z-scored within country over the rows),
  the five z controls (HICP, IP growth, term spread, dividend yield, detrended 3-month rate) and
  country dummies; Driscoll-Kraay t by month, 12 lags (`gatepower.dk_fit`'s statistic). Outputs:
  (b_I, t_I) for industry and (b_C, t_C) for consumer. The real fit is re-run once and must
  reproduce W117's cell (t -2.93 / -1.31, 2,486 rows); if it does not, the record says so and
  uses the re-run.

## Null 1: the joint (both-zero) null, 10,000 draws

- **Construction:** one grid of **22 columns** (11 industry, 11 consumer) on months
  m0..m1 of the rows, zero where a dose is missing; `paneldksize1.shared_phase(rng, grid, mask,
  10000, demeaned=False)`: each column demeaned on its defined months, **one random phase per
  frequency common to all 22 columns** (Prichard-Theiler), back-transformed, rank-remapped to the
  column's own values. This keeps each dose's spectrum (its autocorrelation), the
  cross-correlation between countries, **and the cross-correlation between the two doses at
  every lag**, as W114's joint null did for one dose. Outcomes, controls, rows and dummies stay
  fixed. Each draw: both dose columns replaced (z within country), refitted exactly as the real
  data. Seed **8118**. Drawn in chunks of 500 (memory), worker processes up to 8, each chunk's
  t values checkpointed to the cache; the chunk seeds are `SeedSequence(8118).spawn(20)`.
- **Reported:** for each coefficient, the percentile of the real t in its null distribution
  (one-sided, predicted sign b < 0: P(t* <= t)), the null 5% quantile, the 95% |t| quantile, the
  SD, P(|t*| >= 2); the same for the real t of each dose alone (single-dose fits on the same
  draws, as a check against W114/W117's 1,000-draw nulls); and the joint (two-sided) share of
  draws with **both** t*_I <= t_I and t*_C <= t_C. Monte Carlo SE of a 5% tail with 10,000
  draws is about 0.2 points.
- What null 1 calibrates: "is the two-dose t of each dose unusual if neither dose predicts". It
  does not answer "does industry add beyond consumer", because under null 1 the consumer slope
  is zero too.

## Null 2: "adds beyond" (conditional) nulls, 10,000 draws each

- **Industry beyond consumer (H0_I: b_I = 0 given the real consumer dose):** per country,
  on the months where both doses exist, OLS of the industry dose on a constant and the consumer
  dose: ind = a_i + c_i cons + u. The residual u (11 columns) gets the shared-phase treatment
  (one phase per frequency common to the 11 columns, rank-remapped to each u column's own
  values, `demeaned=False`); the surrogate industry dose is a_i + c_i cons + u*. The **real**
  consumer dose, outcomes and controls stay fixed. So each draw keeps the real consumer-outcome
  link, the contemporaneous industry-consumer link, the residual's autocorrelation and its
  cross-country correlation, and breaks any link between industry's own part and the outcome.
  Statistic: t_I in the two-dose fit. **p_I = P(t*_I <= t_I)** (one-sided, b < 0). Seed **8119**.
- **Consumer beyond industry (H0_C):** the same with the roles swapped (cons = a_i + c_i ind + u;
  real industry fixed). **p_C = P(t*_C <= t_C)**. Seed **8120**.
- Limit, stated now: the projection is contemporaneous only. Lead-lag links between the two
  doses that the projection misses are broken in the surrogates. With both doses near acf1 0.95
  this should matter little; the record prints the per-country c_i and residual acf1.
- A **reading threshold** fixed here: a dose "adds beyond the other" if its p <= 0.05;
  "does not add" if p > 0.10; 0.05 < p <= 0.10 is "unclear". No other threshold is used.

## What each outcome means (kill-only: this can weaken, never strengthen, either gate)

Counting, before and after: W114 and W117 are **one mechanism** (survey confidence as a
contrarian predictor of country returns), two gates, both kill-only passes, not independent
(the lead's call on W117). **This lane adds no gate row, no gate, no mechanism, and changes no
gate verdict.** Whatever the numbers, the count stays the same; only the wording for
`SUMMARY.md` (the summary lane writes it) can change, and only toward weaker.

| Outcome | Reading | Mechanism count | SUMMARY wording (proposed to the summary lane) |
|---|---|---|---|
| A. p_I <= 0.05 and p_C > 0.10 | industry carries the shared signal; consumer adds nothing calibrated beyond it | unchanged (one) | W114 is described as **not a separate consumer-sentiment result**: "the consumer pass runs through what it shares with industry confidence (calibrated); the signal is a business-cycle survey signal, not consumer sentiment as such". W117's wording unchanged. |
| B. p_C <= 0.05 and p_I > 0.10 | the reverse: consumer carries it | unchanged | W117 is described as **not separate from W114**; W117's record line "the industry series carries more of it" is withdrawn in the summary. |
| C. both p > 0.10 | the two cannot be separated in this sample | unchanged | "one shared survey-confidence signal; **neither indicator is separable from the other**"; any claim that one carries more of it (W117's point estimates) is withdrawn as uncalibrated. Both passes are cited as one result. |
| D. both p <= 0.05 | each adds beyond the other | unchanged | **no change** (kill-only: no upgrade to two independent results, no second mechanism; still cited as one mechanism). |
| E. any p in 0.05..0.10 | unclear for that dose | unchanged | as C for that dose ("not shown to add beyond the other"). |

Null 1 is read the same way: a two-dose t inside its null's 90% central band is "not unusual
when both doses are noise"; if **neither** two-dose t is below its null 5% quantile, the summary
says the two-dose cell shows no calibrated separate effect for either dose (a weakening of the
point-estimate reading in W117's record). A t below the 5% quantile changes no wording by itself
(kill-only). If null 1 and null 2 disagree for a dose, the record reports both and the weaker
reading is the one proposed.

## Power and guesses (before any number)

- Effective N about 27 country-years (W117's dry run; the dose participation ratios are
  1.4-2.3 of 11). With the doses correlated +0.65 the variance inflation is 1/(1 - 0.65^2) =
  1.73, so each two-dose slope's SE is about 1.3 times its single-dose SE. **A fail to separate
  is a weak negative**: the sample may simply be too short to split two correlated survey series.
- Guesses: null 1 percentile of t_I about 3-10%, of t_C about 15-30%; p_I about 0.05-0.15,
  p_C about 0.3-0.6; most likely outcome E or C for industry and "does not add" for consumer.

## Outputs

- Code: `research/lib/sentimentjoint1.py` (reuses `sentimenteu1.py`, `ecindustry1.py`,
  `paneldksize1.shared_phase`); offline tests `tests/test_sentimentjoint1.py`.
- Results: `research/results/sentiment-joint-null-1.md` (statistics only); record
  `research/sentiment-joint-null-1.md` with a plain verdict line; one `note` row in
  `research/tries.md` (eleven cells); no gate row, no edit of `gate-null.md`, `SUMMARY.md` or
  `register/BAR.md`.
- Data: only cached files W114 and W117 read (DG ECFIN, CC BY 4.0; Eurostat, CC BY 4.0; Ken
  French's country files). No fetch. No Yahoo, no P8, no private-id source.
