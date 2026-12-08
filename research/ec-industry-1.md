# ec-industry-1: the EC industry confidence indicator in W114's design

Lane `ec-industry-1`, 2026-12-08 (UTC), branch `ec-industry-1`, PR #482. This is research only: no
strategy, no pick, and no change to the runner or the live books. The card
[`cards/ec-industry-1.md`](cards/ec-industry-1.md) was pushed (85704c56) before any number. Code:
`lib/ecindustry1.py`, which reuses W114's `lib/sentimenteu1.py`. Offline tests:
`tests/test_ecindustry1.py` (6). The dry run
[`results/ec-industry-1-dry.md`](results/ec-industry-1-dry.md) was pushed (c68a2e55) before the one
real run. Tables: [`results/ec-industry-1.md`](results/ec-industry-1.md). Gate label **EI1**; the lead
assigns the W number. This is the WIDER follow-up of W114 (`sentiment-eu-1.md`).

**Verdict: EI1 passes, kill-only. In 2006-2025, high EC industry confidence was followed by lower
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

## Counting (proposal; the lead decides)

**One gate, EI1 (W number by the lead), proposed under W114's mechanism:** survey confidence as a
contrarian predictor of country returns. The reasons are the same survey programme, the same sign,
the same years and a dose correlated +0.65 with W114's. The joint cell shows that the two measure
largely one thing. The case for a new mechanism would be the business-cycle reading. But the joint
cell makes that a reason to merge the two, not to separate them: if EI1 were counted new, W114's
own mechanism would be partly the same cycle. This is a kill-only pass that needs its replication
(Follow-ups). No count section is added to `gate-null.md`; there is one design row with gate id
"W-new (lead assigns)". There are two `note` rows in `tries.md` (pick and gate). Count carried in
(`gate-null.md` on `main`, last section R111): 141 mechanisms / 112 gates / bar 0.00071, before
the summary lane recounts W112, W114 and this gate.

## Data and requests

- **No new request.** All data came from cached files: DG ECFIN Business and Consumer Surveys
  (European Commission, CC BY 4.0), `main_indicators_sa_nace2.zip` and
  `all_surveys_total_nsa_nace2.zip` (cached by inputs-wide-1 from `ec.europa.eu`), and
  `consumer_total_sa_nace2.zip`. Eurostat controls (CC BY 4.0) and Ken French's international
  country files are as W114 read them. Nothing is committed; every file holds statistics only.
- No Yahoo request, no P8 file, no private-id source, no ECB API call. CPU: one process, BLAS
  threads 2.

## Follow-ups

- **DEEPER (replication, as every kill-only pass gets):** run W114's planned replication (the EC
  countries the paper did not use, with JKP returns) with **both** doses, each judged by its own
  five conditions. It should fix the country list before any number.
- DEEPER: a shared-phase joint null for the two-dose regression (redraw both doses with common
  phases), so the joint cell's t values get a calibrated size.
- DEEPER: the as-published vintage check of W114, extended to the industry headline values in
  the Commission's press-release archive, 2006-2018.
