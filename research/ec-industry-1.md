# ec-industry-1: the EC industry confidence indicator in W114's design

Lane `ec-industry-1`, 2026-12-08 (UTC), branch `ec-industry-1`, PR #482. This is research only: no
strategy, no pick, and no change to the runner or the live books. The card
[`cards/ec-industry-1.md`](cards/ec-industry-1.md) was pushed (85704c56) before any number. Code:
`lib/ecindustry1.py`, which reuses W114's `lib/sentimenteu1.py`. Offline tests:
`tests/test_ecindustry1.py` (6). The dry run
[`results/ec-industry-1-dry.md`](results/ec-industry-1-dry.md) was pushed (c68a2e55) before the one
real run. Tables: [`results/ec-industry-1.md`](results/ec-industry-1.md). Gate **W117** (label EI1 on
the card; the lead assigned the number at review). This is the WIDER follow-up of W114
(`sentiment-eu-1.md`).

**Verdict: W117 (EI1) passes, kill-only. In 2006-2025, high EC industry confidence was followed by lower
12-month returns in 11 European markets. The true t sits at the 0.1st percentile of the
shared-phase joint null (one-sided p about 0.001-0.002) and ranks 1 of 41 among the earlier-dose
calendars. This is not independent of W114: the two doses correlate +0.65 and cover the same years.
With both in one regression, the industry slope keeps most of its size and the consumer slope falls
to a third of its size. In 1985-2005 the industry sign is weak or reversed. No pick: p about 0.001
is above the bar of 0.00071.**

## The test (the card's, unchanged)

- **Dose:** the published, seasonally adjusted DG ECFIN industry confidence indicator,
  **(Q2 - Q4 + Q5) / 3**: order books, stocks of finished products (sign inverted) and production
  expectations. The definition is the official one, and it is also the pre-2019 one. The 2019
  revision changed only the consumer indicator. The INFO sheets list no change to the industry
  indicator's composition. Ireland's restored months 2023-02..2024-07 are dropped. Spain's survey
  stops did not cover industry.
- **Everything else is W114's design.** The same 11 countries (the paper's DG ECFIN 12 without the
  UK). The outcome is French local value-weighted Mkt over m+1..m+12. There are five controls
  (HICP, industrial-production growth, term spread, dividend yield, detrended 3-month rate),
  country dummies, a DK t with 12 lags, and dose months 2006-01..2024-12. The joint null uses
  1,000 shared-phase surrogates with seed 8112. The earlier-dose calendars run s = 25..103 on
  exactly the primary rows. Rule (b) is applied to the cross-country means. Kill-only.
- **Predicted sign b < 0.** No paper read here tests this indicator against later returns. The sign
  follows W114's contrarian reading and is a new prediction. A business-cycle reading predicts the
  same sign (expected returns are high near troughs; Fama and French 1989).

## Result

| Condition (all needed; kill-only) | Value | Met |
|---|---|---|
| 1. b < 0 | **-0.65 % a month per SD** (-1.31 per 2 SD) | yes |
| 2. DK t <= -2 | **-4.91** | yes |
| 3. rank <= 2 of 41 earlier-dose calendars | 1 of 41 (calendars: median +0.05, 5% -3.73, 95% +2.78) | yes |
| 4. #284 shared-phase joint null | t at the 0.1st percentile; null 5% quantile -3.15, 95% abs t 3.50, SD 1.96, P(abs t >= 2) 0.369 | yes |
| 5. rule (b) on the cross-country means | in scope (acf1 0.958); STEP no (Delta_x -0.50 SD, break 2015-03); FLAG yes (Delta_y +1.12 SD, favours b < 0); does not act | yes |

- **Effective N.** 2,489 country-months and 19 non-overlapping 12-month windows. The participation
  ratio is 1.44 for the outcome and 1.50 for the dose (out of 11): the industry dose moves together
  across countries even more than W114's consumer dose (2.31). The effective N is about **27
  country-years**. The DK t is badly oversized: under the joint null, |t| >= 2 happens 37% of the
  time. The evidence is the null percentile, not the t.
- **Definition check (dry run).** On the unadjusted file, (Q2 - Q4 + Q5) / 3 matches the published
  unadjusted indicator to within 0.07 (rounding) in all 12 countries over the gate months. The
  unadjusted and adjusted indicators correlate 0.96-0.99 by country.

## Industry and consumer confidence together (carded, not gating)

The pooled correlation of the within-country z doses is **+0.65** (by country, +0.42 for SE up to
+0.77 for ES), on the 2,486 rows where both exist.

| Same 2,486 rows, five controls, DK 12 lags | b per SD | DK t |
|---|---:|---:|
| Industry alone | -0.66 | -4.94 |
| Consumer (W114's dose) alone | -0.44 | -4.67 |
| **Both:** industry | **-0.55** | **-2.93** |
| **Both:** consumer | **-0.17** | **-1.31** |

Read as the card fixed in advance: **the industry slope keeps its sign and most of its size with
the consumer dose in, while the consumer slope shrinks toward zero.** So EI1 is not W114 seen
through a correlated series. If anything, W114's consumer result runs mostly through what it shares
with industry confidence, which is the business cycle. Neither t in the joint regression is
calibrated: no joint null was run for this cell, and under EI1's null |t| >= 2 happens 37% of the
time. The comparison is about relative size, not significance.

## Shown cells (not gating)

| Cell | b per 2 SD | DK t |
|---|---:|---:|
| k = 1 / 6 / 24 | -0.83 / -1.16 / -0.89 | -1.41 / -3.46 / -3.57 |
| No controls, 12 countries (UK in) | -1.39 | -5.80 |
| Dividend yield only, 12 countries | -1.55 | -5.89 |
| Filled IE months kept | -1.31 | -4.94 |
| 1985-2005, no controls, k = 1 / 6 / 12 / 24 | -0.43 / -0.36 / -0.47 / -0.49 | -0.96 / -0.86 / -1.10 / -1.42 |
| 1985-2005, all controls (rows from about 1999), k = 1 / 6 / 12 / 24 | -0.74 / -0.31 / **+0.29** / -0.14 | -0.67 / -0.60 / **+1.01** / -1.04 |
| Dose rebuilt from unadjusted balances | -1.23 | -4.89 |
| Without 2008-09 / without 2020-21 | -1.13 / -1.02 | -5.56 / -3.11 |
| Dollar returns | -1.60 | -4.83 |
| Rows from 2009-01 | -1.06 | -5.87 |
| Past 12-month and 1-month return added (F2) | -1.35 | -4.19 |
| Each country alone | 11 of 11 with b < 0; t from -6.72 (DE) to -0.81 (ES) | |

## Reading

- **The sign holds across 2006-2025.** It holds in every country, without 2008-09, without 2020-21,
  from 2009 on, in dollars, with or without controls, with no seasonal factors, and with the
  market's own past returns as controls (F2). The slope is larger than W114's consumer slope
  (-1.31 against -0.88 per 2 SD).
- **It does not hold before 2006.** In 1985-2005 the slope is negative but small without controls
  (t -1.10 at k = 12). With controls on the 1999-2005 rows it is positive (t +1.01, 646 rows).
  W114's consumer dose was clearly negative in those years (t -2.67 / -3.80). So the industry
  result is a result about 2006-2025, a sample dominated by a few shared cycles: 2008-09, 2011-12,
  2020 and 2022. In each of them, manufacturing confidence fell across Europe and markets later
  recovered. The joint null keeps that co-movement, and the true t still sits at its 0.1st
  percentile. But the earlier years show that the pattern was not always there. Rule (b)'s FLAG
  points the same way: from 2009 on, the mean dose is 0.50 SD lower and the mean outcome 1.12 SD
  higher than before. That contrast between the two periods favours b < 0 on its own. Rule (b) does
  not act, because the dose's step is not at the cut (break 2015-03).
- **The effect is slow.** k = 1 is weak (t -1.41); k = 6 and k = 24 are strong. This is the same
  trough-and-recovery shape as W114's, and the reason the DK t is oversized.
- **What the joint cell adds.** The two survey indicators carry one signal, and the industry series
  carries more of it. Together with the 1985-2005 cells, the plainest reading is that European
  markets paid off after manufacturing troughs in these 20 years. That is a business-cycle pattern
  seen in a short sample, more than consumer sentiment as such.
- **Vintage.** As in W114, the doses are today's vintage: seasonal factors are re-estimated, and
  country corrections are back-cast (Danish 2014 re-basing, French weights back to 1990, Italian
  2021-2023, Swedish 2020-2021, German revisions). The unadjusted rebuild (t -4.89) removes the
  seasonal part; the back-cast corrections remain.

## Counting (lead's call at review)

**W117 is one gate, counted under W114's mechanism** (survey confidence as a contrarian predictor
of country returns): the same survey programme, the same sign, the same years and a dose that
correlates +0.65 with W114's. That is +1 gate and no new mechanism. The kill-only passes in this
mechanism are W114 and W117, and they count as one mechanism, not two independent results. The
card proposed this; the lead confirmed it. No count section is added to `gate-null.md`; there is
one design row (W117). There are two `note` rows in `tries.md` (pick and gate), plus one `note`
row for the review checks below. Count carried in (`gate-null.md` on `main`, last section R111):
141 mechanisms / 112 gates / bar 0.00071, before the summary lane recounts the gates after
R111, W117 among them. The card keeps its pre-registered wording ("the lead assigns the W number").

## Data and requests

- **No new request.** All data came from cached files: DG ECFIN Business and Consumer Surveys
  (European Commission, CC BY 4.0), `main_indicators_sa_nace2.zip` and
  `all_surveys_total_nsa_nace2.zip` (cached by inputs-wide-1 from `ec.europa.eu`), and
  `consumer_total_sa_nace2.zip`. Eurostat controls (CC BY 4.0) and Ken French's international
  country files are as W114 read them. Nothing is committed; every file holds statistics only.
- No Yahoo request, no P8 file, no private-id source, no ECB API call. CPU: one process, BLAS
  threads 2.

## Review checks (post hoc, after the result; not gating, they do not change the verdict)

The fresh review re-ran the dry run and the gate offline from the cache: identical files (b
-0.654, t -4.91, 2,489 rows, rank 1/41, null percentile 0.1%, 5% -3.15, 95% |t| 3.50). The card
(85704c56) was pushed before the code and results commits and has not changed since. The window is
W114's (dose months 2006-01..2024-12, outcomes to 2025-12); "2006-2025" in both records means the
outcome years, so no year was added. Then three checks on the primary design (k = 12, 11
countries, five controls, seed 8112), each with its own shared-phase null and earlier-dose
calendars on its own rows:

| Check | b per SD | DK t | Null percentile | Calendar rank |
|---|---:|---:|---:|---:|
| Dose from the Commission's unadjusted balances (no seasonal factors, so none estimated on later years) | -0.61 | -4.89 | 0.1% | 1/41 |
| Past 12-month and 1-month local return added as controls (F2, carded cell 12) | -0.67 | -4.19 | 0.5% | **3/41** |
| Dose of month m-1 used at m (release one month later than assumed) | -0.65 | -4.40 | 0.3% | 2/41 |

- **Seasonal adjustment.** Without any seasonal factor the result is the same (t -4.89, 0.1%,
  1/41). The re-estimated factors do not drive the pass. The back-cast country corrections remain
  in both files (Limits).
- **Release dating.** The survey of month m is published with the Commission's ESI at the end of
  month m, and the outcome starts at m+1 (`sentimenteu1.fwd_mean`); HICP is m-1, production m-2,
  rates and the dividend yield end at m. With a further month of delay the pass holds (rank 2/41).
- **F2 is the weakest cell.** With the market's own past returns as controls, b and the null
  percentile hold, but the true t ranks **3 of 41** among the earlier-dose calendars (5% -4.13).
  Had F2 been the primary, condition 3 would have failed. The calendars are wide in every version
  (5% -3.6 to -4.1, against -1.7 for W114): industry confidence of two to eight years earlier also
  "predicts" in this sample, which is what a few long shared cycles produce. The joint null is
  the stronger evidence, and it holds in all three checks.
- **Rule (b), FLAG yes.** Under DECISIONS 2026-12-08, FLAG yes means the 2009 regime line alone
  favours the predicted sign (mean dose 0.50 SD lower and mean outcome 1.12 SD higher from 2009 on),
  so part of the pooled slope could be a between-period contrast. The rule kills only when STEP is
  also yes (a dose break within 24 months of 2009-01); the break is 2015-03, so STEP is no and (b)
  does not act. The record says this. The rows from 2009-01 alone give t -5.87 (cell 11), so the
  slope is not only the contrast across the cut.
- **Stambaugh bias.** Monthly dose changes and same-month local returns correlate +0.111 (pooled,
  2006-2025), smaller than W114's +0.164; the bias points toward b < 0. The earlier-dose
  calendars keep this link and centre near zero (median +0.05), so it does not explain the pass.
- **The two-dose cell** is uncalibrated, as the record says: industry t -2.93 sits inside the
  joint null's 95% |t| band (3.50). The card's fixed reading (industry keeps its size, consumer
  shrinks) is met on point estimates only; it does not establish that the two signals separate.

## Follow-ups

- **DEEPER (replication, as every kill-only pass gets):** run W114's planned replication (the EC
  countries the paper did not use, with JKP returns) with **both** doses, each judged by its own
  five conditions. It should fix the country list before any number.
- DEEPER: a shared-phase joint null for the two-dose regression (redraw both doses with common
  phases), so the joint cell's t values get a calibrated size.
- DEEPER: the as-published vintage check of W114, extended to the industry headline values in
  the Commission's press-release archive, 2006-2018.
