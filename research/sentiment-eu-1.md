# sentiment-eu-1: Schmeling (2009) on the years his sample never saw

Lane `sentiment-eu-1`, 2026-12-08 (UTC), branch `sentiment-eu-1`, PR #461. Research only: no
strategy, no pick, no change to the runner or live books. Card
[`cards/sentiment-eu-1.md`](cards/sentiment-eu-1.md) pushed (7b979566) before any number; code
`lib/sentimenteu1.py`, fetch `lib/sentimenteu1_fetch.py`, offline tests
`tests/test_sentimenteu1.py` (10); dry run [`results/sentiment-eu-1-dry.md`](results/sentiment-eu-1-dry.md)
pushed (74f1467e) before the one real run; tables [`results/sentiment-eu-1.md`](results/sentiment-eu-1.md).
Gate **W114** (label SE1 on the card; the lead assigned the number at review).

**Verdict: W114 (SE1) passes, kill-only. On 2006-2025, years outside Schmeling's 1985-2005 sample,
high consumer confidence was followed by lower 12-month returns in 11 European markets. The
evidence is the shared-phase joint null, which keeps the countries' co-movement and the overlap
of the 12-month outcomes: the true t sits at its 0.4th percentile (one-sided p about 0.004; the
earlier-dose calendars rank it 1 of 41). The DK t of -4.67 is not evidence on its own: under the
same null |t| >= 2 happens 28% of the time. The claim survives its out-of-sample test. That is not
a pick: p about 0.004 is far above the bar of 0.00071.**

## The test (the card's, unchanged)

- **Claim** (Schmeling, *JEF* 16(3), 2009; definitions from his working paper, Hannover DP 407,
  2008): a country's consumer confidence predicts lower average raw local-currency market returns
  over the next k months. His regression pools countries with country intercepts and common slopes,
  standardizes every right-hand-side variable and controls for CPI inflation, industrial-production
  growth, the term spread, the dividend yield and the detrended short rate. Table 4 A gives,
  per 2 SD, -0.42 / -0.31 / -0.26 / -0.20 % a month at k = 1 / 6 / 12 / 24 (sample 1985-01 to 2005-12).
- **Here:** the paper's 12 DG ECFIN countries; the UK drops out of the primary (no Eurostat
  production index, survey ends 2020), leaving 11. The dose is the pre-2019 EC confidence
  indicator rebuilt from seasonally adjusted balances, (Q2 + Q4 - Q7 + Q11) / 4. Returns are Ken
  French's value-weighted local-currency country Mkt, the paper's own source. Controls come from
  Eurostat (HICP, industrial production, 10-year yield, 3-month rate) and French (dividend yield),
  each lagged to when it was known. Primary k = 12, DK t with 12 lags, dose months 2006-01 to
  2024-12, 2,486 country-months.
- **Joint resampling of the cross-country dependence:** 1,000 shared-phase surrogates
  (`paneldksize1.shared_phase`). Every country's dose is redrawn with the same random phases, so
  each keeps its own spectrum and the doses keep their cross-correlation; each draw is refitted
  exactly as the true dose. Earlier-dose calendars s = 25..103 months. Rule (b) was applied, by the
  card's choice, to the cross-country mean dose and mean outcome (the helper takes one series).

## Result

| Condition (all needed; kill-only) | Value | Met |
|---|---|---|
| 1. b < 0 | **-0.44 % a month per SD** (-0.88 per 2 SD; paper -0.26) | yes |
| 2. DK t <= -2 | **-4.67** | yes |
| 3. rank <= 2 of 41 earlier-dose calendars | 1 of 41 (calendars: median -0.14, 5% -1.66, 95% +3.20) | yes |
| 4. #284 shared-phase joint null | t at the 0.4th percentile; null 5% quantile -3.07, 95% abs t 3.38; P(abs t >= 2) 0.283 | yes |
| 5. rule (b) on the cross-country means | in scope (acf1 0.944, 36 / 192 rows); STEP no (Delta_x -0.25, break 2013-12, +59 months); FLAG no; does not act | yes |

**Effective N.** 19 non-overlapping 12-month windows. The participation ratio of the countries'
12-month outcomes is 1.44 of 11 (dose: 2.31), so the effective N is about **27 country-years**,
fewer than the card's guess of 40-60. The DK t alone is badly oversized here: under the joint null
P(|t| >= 2) is 28%. The calibrated evidence is the null percentile (one-sided p about 0.004), not
the t.

**Construction check (dry run, before the fit).** On the paper's months, French local Mkt matches
Table 1 to 0.01 % in 10 of 12 countries (Finland and Sweden differ: French rebuilt those files).
The rebuilt confidence matches Table 1's mean, SD and acf1 for AT, BE, DK, FR, IT and UK. DE, ES,
IE, NL, FI and SE differ, mostly in level (the Commission's later back-cast level corrections;
acf1 within 0.03 everywhere), with NL's SD also lower (9.97 against 11.68) and DE's (8.30 against
8.79). A level shift is absorbed by the country intercept and the within-country z-score.

## Shown cells (not gating)

| Cell | b per 2 SD | DK t |
|---|---:|---:|
| k = 1 / 6 / 24 | -0.67 / -0.64 / -0.71 | -1.39 / -1.82 / -4.69 |
| No controls, 12 countries (UK in) | -1.12 | -5.42 |
| Dividend yield only, 12 countries | -1.18 | -5.22 |
| Published CONS (post-2019 definition) | -0.81 | -3.64 |
| Commission-filled months kept | -0.84 | -4.22 |
| Paper years 1985-2005, no controls, k = 1 / 6 / 12 / 24 | -1.06 / -0.93 / -0.94 / -0.83 | -2.36 / -2.51 / -2.67 / -1.88 |
| Paper years, all controls (rows from about 1999), k = 1 / 6 / 12 / 24 | -1.99 / -1.79 / -1.39 / -1.02 | -3.07 / -3.08 / -3.80 / -3.97 |
| Without 2008-09 / without 2020-21 | -0.96 / -0.60 | -5.85 / -3.90 |
| Dollar returns | -1.05 | -4.07 |
| Rows from 2009-01 | -0.92 | -4.83 |
| Each country alone | 10 of 11 with b < 0; t from -5.64 (SE) to +0.37 (IT) | |

## Reading

- **The sign holds in the paper's years, as rebuilt, and in the 20 years after them.** It holds
  in 10 of 11 countries, without 2008-09, without 2020-21, from 2009 on, in dollars, with or
  without controls, and on the current EC indicator.
- **The size is larger than the paper's** (-0.88 against -0.26 per 2 SD at k = 12; my rebuild of
  his own years without controls also gives -0.94). This does not look like decay after
  publication. Part of the gap is the paper's bias adjustment (he subtracts the bootstrap mean)
  and today's revised survey data; I did not try to separate them.
- **Short horizons are weak.** k = 1 (t -1.39) and k = 6 (-1.82) would not pass on their own. The
  effect is slow: confidence low at a trough, recovery over the next one to two years. That is
  also what makes the DK t oversized, and why the joint null, not the t, is the evidence.
- **What a pass is worth here.** About 27 effective country-years and one cycle-dominated
  sample, in which European confidence fell together in 2008-09, 2011-12, 2020 and 2022 and
  markets recovered afterwards. The joint null keeps that co-movement, and the true t still sits
  at its 0.4th percentile. The doses are the Commission's current vintage (re-estimated seasonal
  factors, back-cast level shifts), not values as published at the time. The level shifts are
  constant within each country before their date, so the intercepts and z-scores absorb most of
  them; seasonal re-estimation is a small look-ahead that was not removed.

## Counting (lead's call at review)

**W114 is one gate and a new mechanism: consumer sentiment as a contrarian predictor of country
returns** (Schmeling 2009; Baker-Wurgler). It is not counted under the dead strategy `gap`
(`cards/yt-1.md` section 7): `gap` marks single stocks hostile when US consumer sentiment is low
*while the stock is near its high*, a divergence warning in which low sentiment is bearish; W114's
claim is the opposite reading, low confidence before higher market returns, at the country level.
The nearest other relative is W112 (cfo-survey-1, survey return expectations before reversal,
counted new by the lead); the summary lane may weigh the two together. W114 is a kill-only pass,
open, and needs its replication (Follow-ups). No count section is added to `gate-null.md`; the
summary lane recounts after the merges. Two `note` rows in `tries.md` (pick and gate), plus one
`note` row for the review checks below.

## Data and requests

- DG ECFIN Business and Consumer Surveys and Eurostat (European Commission, CC BY 4.0). Host
  `ec.europa.eu` only: inputs-wide-1's host, its saved robots.txt read. 35 requests (the
  seasonally adjusted consumer file, 1.15 MB; 30 Eurostat requests; 4 two-month probes of the key
  format), 12 answered HTTP 400, 2.4 MB cached under `<cache>/sentiment-eu-1/2026-12-08/` with
  `manifest.jsonl`. Not committed.
- Ken French international country files (cached by data-long-4); inputs-wide-1's cached
  `main_indicators_sa_nace2.zip`.
- The paper: DP 407 from `diskussionspapiere.wiwi.uni-hannover.de` (robots.txt read: nothing
  disallowed; fetched over http because the https certificate chain does not verify; 310 KB, in
  the lead's scratch dir). Also tried: a CORE copy (`core.ac.uk`; robots.txt read, PDF answered
  403) and a conference host whose robots.txt request returned a verification page (nothing
  fetched there).
- No Yahoo request, no P8 file, no private-id source, no ECB API call. Statistics only in every
  file.

## Review checks (post hoc, after the result; not gating, they do not change the verdict)

The fresh review re-ran the gate offline from the cache: identical output (b -0.440, t -4.67,
rank 1/41, null percentile 0.4%, 95% |t| 3.38). Then four checks of the timing and the null,
each on the primary design (k = 12, 11 countries, five controls, seed 8112):

| Check | b per SD | DK t | Null percentile | Calendar rank |
|---|---:|---:|---:|---:|
| Dose from the Commission's unadjusted balances (no seasonal factors, so none estimated on later years) | -0.43 | -4.77 | 0.3% | 1/41 |
| Past 12-month and 1-month local return added as controls (F2: confidence follows prices) | -0.44 | -5.30 | 0.5% | 1/41 |
| Earlier-dose calendars on exactly the primary rows | -0.44 | -4.67 | - | 1/41 (median -0.16, 5% -1.72) |

- **Seasonal adjustment.** The adjusted dose correlates 0.97-1.00 with the unadjusted one by
  country on the gate months, and the result is the same without any seasonal factor. The
  re-estimated seasonal factors are not what drives the pass. The back-cast level shifts (DE and
  FI 2019, SE 2020, ES 2025) are in both files; they are constants before their dates and not
  tied to returns.
- **Timing.** The dose of month m is the Commission's release at the end of month m; the outcome
  starts at m+1. HICP is m-1, production m-2, rates and the dividend yield end at m. The joint null
  keeps y and the controls fixed and redraws only the dose, so the overlap of the 12-month
  outcomes and the DK 12 lags are the same in every draw.
- **F2 (wide-11; not waived, per inputs-wide-1).** The card did not address it, though consumer
  confidence partly follows the market. With the market's own past 12-month and 1-month returns as
  controls, the slope is unchanged, so the pass is not a disguised past-return reversal. This is a
  post-hoc check, not a carded control.
- **Calendars as run** had 2,507-2,508 rows, against the primary's 2,486: the Commission-filled
  IE and ES months were dropped from the dose, so shifted doses brought those rows back. On the
  same rows the rank is unchanged.
- **Stambaugh bias.** Monthly dose changes and same-month returns correlate +0.164 (2006-2025), so
  small-sample bias pushes b toward the predicted negative sign, and the shared-phase null (dose
  independent of returns) does not contain it. A simulated panel with no predictability, this
  link, dose acf1 0.93 and a strong common factor gives a median t of -0.25. The earlier-dose
  calendars, which keep the link, have median -0.14 to -0.16. A shift of that size leaves the
  result where it was.

## Follow-ups

- **DEEPER (replication, as every kill-only pass gets):** run SE1's design unchanged on the EC
  countries the paper did not use (Portugal and Greece from 1985-87; the central European and
  Baltic members from the 1990s-2000s), with JKP country returns since French has no files for
  them. The card should fix the country list and the dollar-return deviation before any number.
- DEEPER: an as-published check of the dose. If the Commission's monthly press-release archive
  has the old indicator's headline values, compare them with today's vintage over 2006-2018.
- WIDER: the same design with the EC industry confidence indicator (find 3's business survey),
  counted as its own gate.
