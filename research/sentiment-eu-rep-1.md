# sentiment-eu-rep-1: R114, W114's consumer-confidence gate on 16 EC survey countries it never used

Lane `sentiment-eu-rep-1` (DEEPER, mandatory replication), 2026-12-08 (UTC), branch
`sentiment-eu-rep-1` with `origin/sentiment-eu-1` merged in (4cca511b), PR #480. Research only:
no strategy, no pick, no change to the runner or live books. Card
[`cards/sentiment-eu-rep-1.md`](cards/sentiment-eu-rep-1.md) pushed (3c851cc7) before any number;
code `lib/sentimenteurep1.py` (reuses W114's `lib/sentimenteu1.py` for construction and fit), fetch
`lib/sentimenteurep1_fetch.py`, offline tests `tests/test_sentimenteurep1.py` (6); dry run
[`results/sentiment-eu-rep-1-dry.md`](results/sentiment-eu-rep-1-dry.md) pushed (7cb16c48) before
the one real run; tables [`results/sentiment-eu-rep-1.md`](results/sentiment-eu-rep-1.md).

**Verdict: killed. R114 fails, so W114 is dead. On 16 EC survey countries W114 never used, high
consumer confidence was again followed by lower 12-month returns (b -0.36 % a month per SD, DK t
-2.10, rank 1 of 41 earlier-dose calendars). But under the joint cross-country null this t sits
at the 5.8th percentile, which misses the kill-only condition 4 (it needed t below -2.15 and |t|
above 2.42). By the card's rule, one missed condition kills W114.**

**W114: killed by R114.** Counting: +1 gate (R114) under W114's mechanism, no new mechanism. W117
(ec-industry-1, the industry-confidence gate counted under the same mechanism) is **not** killed by
R114: it is a separate gate with its own frozen design and stands or falls by its own replication,
R117 (lane ec-industry-rep-1, not merged when this line was written). Until R117 is merged, the
mechanism keeps one kill-only pass on `main` (W117).

## The test (the card's, unchanged)

- **Frozen to W114:** the pre-2019 EC consumer confidence indicator rebuilt from seasonally
  adjusted balances, (Q2 + Q4 - Q7 + Q11) / 4. Outcome: the mean monthly market return over
  m+1 .. m+12. Controls as known at the end of m, every right-hand-side variable z-scored within
  country, country dummies, pooled OLS, Driscoll-Kraay t by month with 12 lags. Dose months
  2006-01 .. 2024-12. 40 earlier-dose calendars (s = 25..103), 1,000 shared-phase joint
  surrogates (#284, seed 8114), and rule (b) on the cross-country means. W114's five kill-only
  conditions, unchanged.
- **Countries, by a rule fixed before any return was read:** every code in the EC consumer file
  with the four balances, minus the aggregates, minus the paper's 12, keeping those with a JKP
  country market series. That leaves 18 candidates: BG, CY, CZ, EE, EL, HR, HU, LT, LU, LV, MT,
  PL, PT, RO, RS, SI, SK, TR. W114's rule (every variable present) drops RS and TR, which have no
  10-year yield, so the **primary has 16**.
- **Deviations named on the card:**
  1. Returns are JKP value-weighted country market returns in USD over the US bill (CC BY-NC 4.0;
     statistics only). French has no file for any of these markets.
  2. No dividend-yield control, since JKP has no price-only return. The other four controls
     (infl, ipg, term, str) come from Eurostat.
  3. The short rate is the country's own until it joined the euro, then the euro area's.
  4. A month enters only if JKP counts at least 5 stocks in it.
  5. Romania's months filled by the Commission (2020-04 .. 2023-04) are dropped.

## Result

| Condition (all needed; kill-only) | Value | Met |
|---|---|---|
| 1. b < 0 | **-0.357 % a month per SD** (-0.71 per 2 SD; W114 -0.44 per SD) | yes |
| 2. DK t <= -2 | **-2.10** | yes |
| 3. rank <= 2 of 41 earlier-dose calendars | 1 of 41 (calendars: median -0.43, 5% -1.67, 95% +1.47) | yes |
| 4. #284 shared-phase joint null | t at the **5.8th percentile**; null 5% quantile -2.15, 95% abs t 2.42; P(abs t >= 2) 0.139 | **no** |
| 5. rule (b) on the cross-country means | in scope (acf1 0.948); STEP no (Delta_x -0.58 SD, break 2014-05); FLAG yes; does not act | yes |

**Effective N.** 2,864 country-months, 16 countries; gate months per country run from 55 (EE,
whose first 10-year yield is 2020-06) to 228. There are 19 non-overlapping 12-month windows. The
participation ratio of the countries' 12-month outcomes is 2.69 of 16 (dose: 2.55), so the
effective N is about **51 country-years**, against W114's 27 and inside the card's guess of 40-75.
The joint null is narrower than W114's (95% |t| 2.42 against 3.38), as expected when the
countries move together less. The calibrated one-sided p is about 0.06.

**Against the card's power plan.** The card planned at the replication haircut (0.5 x W114,
-0.22 per SD), expecting t of -1.6 to -2.7 and P(pass) of 10-20%. The estimate came out larger,
at -0.36 per SD (81% of W114's size), with t -2.10. The SD of y_12 here is 2.36 % a month. The
point estimate fits a real effect of W114's order. The evidence does not reach the 5% line of
the joint null, and the pass line was fixed before the run. The pass lines are the protocol's: -2.15 and 2.42
are the 5% quantile and 95% |t| quantile of R114's own shared-phase null (#284, protocol.md, panel
gates), as on W114's card; the 0.5 x haircut sized the power plan only and never a pass line
(data-value-1, lead's call).

## Shown cells (not gating)

| Cell | b per 2 SD | DK t |
|---|---:|---:|
| k = 1 / 6 / 24 | -0.76 / -0.83 / -0.27 | -1.31 / -1.92 / -1.14 |
| No controls, all 18 (RS, TR in) | -0.65 | -1.86 |
| Published CONS (post-2019 definition) | -0.54 | -1.43 |
| Filled months kept (RO) | -0.72 | -2.07 |
| Earlier years (m + k <= 2005-12), no controls, k = 1 / 6 / 12 / 24 | +0.03 / +0.21 / +0.41 / +0.22 | +0.05 / +0.42 / +0.92 / +0.61 |
| Earlier years, all four controls (251 rows at k = 12, about 2001-2004) | -1.66 / -1.71 / -1.48 / -0.58 | -1.97 / -3.04 / -4.71 / -6.31 |
| Without 2008-09 / without 2020-21 | -0.46 / -0.59 | -1.46 / -1.52 |
| Rows from 2009-01 | -0.53 | -1.71 |
| Larger markets only (BG, CY, EL, HR, HU, PL, PT, RO) | -0.73 | -1.64 |
| No stock-count floor | -0.69 | -2.04 |
| Bridge (a): W114's primary as published | -0.88 | -4.67 |
| Bridge (b): W114's rows, four controls (no dividend yield) | -0.82 | -4.22 |
| Bridge (c): W114's 11 countries, JKP USD, four controls | -1.15 | -4.24 |
| Each country alone | 13 of 16 with b < 0; t from -5.93 (EE, 55 rows) to +0.62 (BG) | |

## Reading

- **The sign travels; the strength does not.** The slope is negative in 13 of 16 new countries
  and in every cut of the gate years. Its size is close to W114's. But t is -2.1, not -4.7, and
  the shorter horizons, the post-2009 rows and the years without 2008-09 or 2020-21 are all
  weaker (t -1.1 to -1.9).
- **The deviations do not explain the gap.** Run through the same changes (JKP USD returns, four
  controls), W114's own 11 countries still give t -4.24 (bridge c), and dropping the dividend
  yield alone moves W114 from -4.67 to -4.22 (bridge b). What differs is the countries.
- **No earlier-years support.** Before 2006, without controls (1,243 rows), the
  slope is **positive** (k = 12: t +0.92). With controls, only about 2001-2004 is left (251
  rows), and the large negative t's there rest on 3-4 overlapping years: they are not evidence.
  W114's rebuild of the paper's years without controls was negative (t -2.67). Here the same
  cell has the opposite sign.
- **What the kill means.** By the rule fixed on both cards, W114 is dead: no re-run on another
  country set, return source, horizon or control set. A plain reading is that consumer confidence
  works as a weak contrarian signal across Europe in 2006-2024, with most of W114's t-strength
  coming from one tightly co-moving block of western European markets and cycles. The new block,
  with about twice the effective N, gives a one-sided joint-null p of about 0.06, short of the
  bar. Both samples share the same 2008-09, 2011-12, 2020 and 2022 cycles, so even a pass would
  not have been an independent era.

## POST HOC: the EC industry confidence indicator as the dose (not carded, not gating)

The lead asked for this after the run: the sibling gate W117 (ec-industry-1, published SA
industry confidence (Q2 - Q4 + Q5) / 3, same design) passed kill-only on W114's 11 countries.
R114's card was already pushed, so the card is unchanged. The industry dose went through R114's
full machinery on the same 16 countries, as a **labelled post-hoc shown cell that decides
nothing** (`sentimenteurep1.py posthoc-indu`,
[`results/sentiment-eu-rep-1-posthoc-indu.md`](results/sentiment-eu-rep-1-posthoc-indu.md)).

- 2,873 rows: b -0.45 % a month per SD, DK t -2.02, **rank 15 of 41** (calendar median -0.80),
  joint-null percentile **15.9%** (5% quantile -3.27, 95% |t| 3.95). Rule (b): STEP yes (dose
  break 2008-12) and FLAG yes, but it does not act since conditions 3 and 4 already fail. Read
  against W114's rule, it would miss conditions 3 and 4.
- k = 1 / 6 / 24: t -1.47 / -1.96 / -2.00. No controls, all 18 countries: t -2.35. 13 of 16
  countries have b < 0.
- Reading: on the new countries the industry dose looks like the consumer dose, with a negative
  slope and a weak t, and it is worse calibrated: the earlier-dose calendars are negative too
  (median -0.80), so the true t does not stand out from them. This is not W117's replication. If
  W117 needs one, it gets its own card before any number, and this cell, already seen, is a
  reason to fix that card's country set and pass lines with care.

## Counting (the lead decides)

R114 is one more gate under W114's mechanism (consumer sentiment as a contrarian predictor of
country returns, counted new by the lead at W114's review), with no new mechanism, as R32, R36,
R45, R53, R73, R99 and R111 were: **+1 gate, +0 mechanisms**. W114 is killed by its replication,
so every kill-only pass that has been replicated so far has failed its replication. **W117
(ec-industry-1), under the same mechanism, is not killed by R114**: a replication kills only the
gate it replicates. W117 stays a kill-only pass, unreplicated, until R117 (its own card, W117's
frozen design on these 16 countries) reports; the post-hoc industry cell below decides nothing for it. Per the brief and the lead's current practice, `gate-null.md`
gets only the R114 row and no count section; the summary lane recounts. Two `note` rows in
`tries.md` (pick and gate).

## Data and requests

- Eurostat (CC BY 4.0) via `ec.europa.eu` only, the host inputs-wide-1 and sentiment-eu-1 used.
  Its saved robots.txt allows `/eurostat/api/dissemination/`. 72 requests at least 2.5 s apart
  with a generic User-Agent: 61 files, 11 HTTP 400 (series Eurostat does not have), 2 header-only
  files. 1.6 MB under `<cache>/sentiment-eu-rep-1/2026-12-08/` with `manifest.jsonl`. Not
  committed.
- Reused from the cache, no new request: sentiment-eu-1's EC consumer file and euro-area
  3-month rate, inputs-wide-1's EC main indicators, data-wide-3's JKP country market file
  (Jensen, Kelly and Pedersen, *JF* 2023; CC BY-NC 4.0, non-commercial research, no
  redistribution). For the bridge cells: W114's Eurostat files and data-long-4's French country
  files.
- No Yahoo request, no P8 file, no private-id source, no ECB API call. Statistics only in every
  file.

## Follow-ups

- None on W114 (dead). If the idea comes back, it is as a new mechanism test with a new card,
  not as a re-run of SE1.
- The EC industry confidence indicator (sentiment-eu-1's WIDER follow-up) is now W117
  (ec-industry-1, kill-only pass); its replication R117 runs in its own lane on these 16
  countries; R117's card (ec-industry-rep-1) says it was written with the post-hoc industry cell
  below already public.
