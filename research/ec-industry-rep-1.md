# ec-industry-rep-1: R117, W117's industry-confidence gate on 16 EC survey countries it never used

Lane `ec-industry-rep-1` (DEEPER, mandatory replication; CARD-NEXT #1 of `ideas-triage-2`),
2026-12-08 (UTC), branch `ec-industry-rep-1`, PR #491. Research only: no strategy, no pick, no
change to the runner or live books. Card [`cards/ec-industry-rep-1.md`](cards/ec-industry-rep-1.md)
pushed (153985be) before this lane computed any number. Code `lib/ecindustryrep1.py` (W117's
`lib/ecindustry1.py` and W114's `lib/sentimenteu1.py` for construction and fit; R114's loader
helpers copied from `lib/sentimenteurep1.py` on branch `sentiment-eu-rep-1`, so this lane does not
depend on #480's merge order). Offline tests `tests/test_ecindustryrep1.py` (5). Dry run
[`results/ec-industry-rep-1-dry.md`](results/ec-industry-rep-1-dry.md) pushed (469d54a2) before
the one real run. Tables: [`results/ec-industry-rep-1.md`](results/ec-industry-rep-1.md).

**Verdict: killed. R117 fails, so W117 is dead. On R114's 16 new EC countries, high industry
confidence was again followed by lower 12-month returns (b -0.45 % a month per SD, DK t -2.02).
But the t ranks only 15 of 41 among the earlier-dose calendars, and it sits at the 15.9th
percentile of the joint cross-country null. Conditions 3 and 4 are missed. By the card's rule,
one missed condition kills W117. W114's mechanism (survey confidence as a contrarian predictor of
country returns) now has no live gate: W114 was killed by R114, W117 by R117.**

**Lead's call at review: R117 counts as a gate (+1, under W114's mechanism, no new mechanism),
although its main number was visible before the card.** Disclosure: R114's post-hoc industry
cell (the same computation: rows, b, t, rank and null percentile all equal) was seen by this lane
before its card was written, and the card says so at the top. The call rests on two points.
Every gating item is copied from W117's card or R114's card (both pushed before any of their
numbers), so nothing could be tuned to the known number. And a known number could only have
confirmed the kill that R114's post-hoc cell already showed; it could not have made a pass.
W117 reads "killed by R117"; W114's mechanism has no live gate.

## Not a blind test (stated on the card before the run)

R114's card (#480) did not pre-register the industry dose, so this lane ran R117 rather than
pointing to R114. But R114 had already run the industry dose **post hoc**, at the lead's request,
through its own machinery on the same 16 countries. While reading R114's `tries.md` rows for their
format, this lane saw that row's numbers before writing the card. The card says so. It also says
that R117's primary is, by construction, the same computation. It is: rows, b, t, calendar rank and
null percentile match R114's post-hoc row exactly (2,873 rows, b -0.45, t -2.02, rank 15/41,
15.9%). Every gating item is copied from W117's card or, where the new countries force it, from
R114's card, which was pushed before any R114 number. So no choice could follow the known number.
What R117 adds is the carded verdict and the carded shown cells (two-dose cell, unadjusted dose,
F2, bridge, common-row calendars), which were not in R114's post-hoc cell. The lead counts it
as a gate (verdict paragraph above).

## The test (the card's, unchanged)

- **Frozen to W117:** the published SA DG ECFIN industry confidence indicator, (Q2 - Q4 + Q5) / 3
  (order books, stocks of finished products inverted, production expectations). The outcome is
  the mean monthly market return over m+1 .. m+12. Controls are as known at the end of m. Every
  right-hand-side variable is z-scored within country, with country dummies, pooled OLS and a
  Driscoll-Kraay t by month with 12 lags. Dose months 2006-01 .. 2024-12. 40 earlier-dose
  calendars (s = 25..103), 1,000 shared-phase joint surrogates (#284, seed 8114, R114's), and rule
  (b) on the cross-country means. W117's five kill-only conditions, unchanged.
- **Countries: R114's rule and list.** 18 candidates (every EC consumer-file code with the four
  balances, minus the aggregates and Schmeling's 12, with a JKP country series). Every one has the
  industry indicator. RS and TR have no Eurostat 10-year yield, so the **primary has 16**.
- **R114's forced deviations:** JKP value-weighted USD market returns over the US bill (CC BY-NC
  4.0; statistics only), with a floor of 5 stocks a month. Four controls (no dividend yield). The
  own 3-month rate before euro entry, the euro area's after. Calendars on the rows where each
  shifted dose exists (CY, MT, PL and HR doses start after 1997-06).
- **No industry month dropped.** The INFO sheets show that Romania's 2020-04 .. 2023-04 stop
  covered the consumer survey only. Malta's and Estonia's business-survey suspensions came in
  2026, after the gate months.

## Result

| Condition (all needed; kill-only) | Value | Met |
|---|---|---|
| 1. b < 0 | **-0.450 % a month per SD** (-0.90 per 2 SD; W117 -0.654 per SD) | yes |
| 2. DK t <= -2 | **-2.02** | yes (barely) |
| 3. rank <= 2 of 41 earlier-dose calendars | **15 of 41** (calendars: median -0.80, 5% -4.62, 95% +2.49) | **no** |
| 4. #284 shared-phase joint null | t at the **15.9th percentile**; null 5% quantile -3.27, 95% abs t 3.95, SD 2.01, P(abs t >= 2) 0.309 | **no** |
| 5. rule (b) on the cross-country means | in scope (acf1 0.924); **STEP yes** (Delta_x -1.13 SD, break 2008-12, one month before the cut); **FLAG yes** (Delta_y +0.52 SD, favours b < 0); does not act, because conditions 1-4 do not all hold | yes |

**Rule (b) would have killed it too.** Had conditions 1-4 held, rule (b) would have killed the
gate: the mean dose steps down by 1.13 SD at the 2009 cut, and the mean outcome is higher after
it. On these countries, part of the pooled slope is a contrast between before and after 2009.
Only 36 of the 228 gate months fall before the cut.

**Effective N.** 2,873 country-months, 16 countries, 19 non-overlapping 12-month windows. The
participation ratio is 2.68 of 16 for the outcome and 2.74 for the dose, so the effective N is
about **51 country-years** (W117: 27). The industry dose co-moves less across these countries
than across W117's (2.74 against 1.50). The joint null is still wide (95% |t| 3.95 against
W117's 3.50), and the DK t is oversized: under the null, |t| >= 2 happens 31% of the time.

**Against the card's power plan.** The card planned at the replication haircut (0.5 x W117, -0.33
per SD). It expected t about -1.9 and P(pass) of 15-25%. The estimate came out at -0.45 per SD
(69% of W117's size) with t -2.02, close to the plan. The null was wider than the card's guess
(3.95 against 2.4-3.0). The calendars were also wide: industry confidence two to eight years
earlier "predicts" about as well (5% quantile -4.62). With this noise, even W117's full size would
have missed condition 4 (t about -2.9 at the same standard error, against 3.95).

## Shown cells (carded, not gating)

| Cell | b per 2 SD | DK t |
|---|---:|---:|
| k = 1 / 6 / 24 | -0.84 / -1.03 / -0.58 | -1.47 / -1.96 / -2.00 |
| No controls, all 18 (RS, TR in) | -1.15 | -2.35 |
| Earlier years (m + k <= 2005-12), no controls, k = 1 / 6 / 12 / 24 | +0.39 / +0.26 / +0.29 / +0.33 | +0.72 / +0.47 / +0.55 / +1.01 |
| Earlier years, four controls (from about 2001), k = 1 / 6 / 12 / 24 | -0.38 / -0.64 / -0.50 / -0.16 | -0.43 / -1.26 / -1.24 / -2.00 |
| Dose rebuilt from unadjusted balances | -0.86 | -2.06 |
| Without 2008-09 / without 2020-21 | -0.52 / -0.75 | -1.68 / -1.34 |
| Rows from 2009-01 | -0.51 | -1.95 |
| Past 12-month and 1-month JKP return added (F2) | -0.78 | -1.88 |
| Larger markets only (BG, CY, EL, HR, HU, PL, PT, RO) | -1.17 | -2.03 |
| No minimum stock count | -0.86 | -1.92 |
| Common rows (s = 103 dose exists, 2,711 rows) | -0.93 | -2.04 (calendar rank 15 of 41) |
| Each country alone | 13 of 16 with b < 0; t from -6.53 (EE, 55 rows) to +0.47 (EL) | |

**Industry and consumer together** (same 2,836 rows; uncalibrated, no two-dose null here). The
within-country z doses correlate +0.62 (W117: +0.65).

| Same 2,836 rows, four controls, DK 12 lags | b per SD | DK t |
|---|---:|---:|
| Industry alone | -0.45 | -1.97 |
| Consumer (R114's dose) alone | -0.36 | -2.13 |
| Both: industry | -0.35 | -1.48 |
| Both: consumer | -0.17 | -1.21 |

As on W114's countries, the industry slope keeps more of its size than the consumer slope. Here,
though, neither is distinguishable from the joint null even alone.

**Bridge (W117's 11 countries).**

| Bridge cell | b per 2 SD | DK t | rows |
|---|---:|---:|---:|
| (a) W117's primary as published (French local, five controls) | -1.31 | -4.91 | 2,489 |
| (b) same rows, four controls (no dividend yield) | -1.12 | -4.67 | 2,489 |
| (c) W117's countries, JKP USD, four controls | -1.58 | -4.87 | 2,489 |

The return source, the currency and the dropped control do not explain the gap: on W117's
countries, R117's machinery gives t -4.87. **The gap is the countries.** On 16 other European
markets over the same years, the slope is about two-thirds the size and its standard error about 1.7 times W117's.

## Reading

- **The sign holds in direction, but not beyond chance.** b < 0 in 13 of 16 countries and in
  every cell from 2006 on. But the true t is ordinary against both placebo families: 15 of 41
  calendars do as well or better, and 16% of the shared-phase surrogates do too. A slow,
  cycle-shaped dose and an overlapping 12-month outcome produce t's of this size by chance.
- **Before 2006 the sign is reversed** without controls (k = 12: t +0.55, 1,559 rows). This matches
  W117's own earlier years (weak or reversed). The pattern belongs to the 2006-2025 cycles, not
  to industry confidence in general.
- **What the family now shows.** W114 (consumer) and W117 (industry) both passed on the 11 large
  EC markets in 2006-2025, and both failed on 16 other EC markets in the same years. The
  reversal in the earlier years and rule (b)'s STEP and FLAG point the same way: the 2006-2025
  slope in the large markets is mostly one shared European cycle (the 2008-09 trough and the
  recovery after it), not a repeatable contrarian signal.

## Counting (the lead's call at review)

**R117 is one gate, no new mechanism** (as R32, R36, R45, R53, R73, R99, R111 and R114). W117 is
dead. W114's mechanism has no live gate. One R117 row was added to `gate-null.md`, and no count
section (per the brief). Two `note` rows in `tries.md` (pick and gate). Count carried in: the last
count section on `main` 3f94d4dd is R111's (141 mechanisms / 112 gates / bar 0.10/141 = 0.00071).
Gates since then (W113-W118, R114) are recounted by the summary lane. The lead's call at review:
R117 counts as a gate although its main number was known before its card (reasons in the verdict
paragraph).

## Data and requests

- **No new request.** Everything came from cached files: DG ECFIN Business and Consumer Surveys
  (European Commission, CC BY 4.0): `main_indicators_sa_nace2.zip` and
  `all_surveys_total_nsa_nace2.zip` (inputs-wide-1), and `consumer_total_sa_nace2.zip`
  (sentiment-eu-1). Eurostat controls (CC BY 4.0) were cached by sentiment-eu-rep-1, and the
  euro-area 3-month rate by sentiment-eu-1. JKP country market returns (Jensen, Kelly and
  Pedersen 2023, CC BY-NC 4.0; non-commercial, no redistribution; raw rows never printed or
  committed) were cached by data-wide-3. Nothing downloaded is committed; every committed file
  holds statistics only.
- No Yahoo request, no P8 file, no private-id source, no ECB API call. CPU: one process, BLAS
  threads 2.

## Tests

`tests/test_ecindustryrep1.py` (5, offline): the frozen design constants (R114's 18 countries and
16 primary, seed 8114, W117's sign and calendars, no industry month dropped, RO consumer drop
kept); the JKP parser's stock floor and percent units; the euro-entry splice of the short rate;
the timing of the four controls; the common-row rule of cell 16. `tests/test_ecindustry1.py` and
`tests/test_no_downloaded_data.py` pass; ruff and mypy are clean.

## Follow-ups

- None required for W117 (dead; no re-run on another country set, source or horizon, by the rule).
- If the family is ever reopened, it needs a business cycle that does not move with Europe's:
  `ideas-triage-2` rank 3 (TANKAN, Japan 1975-2025, as first published). It would be a new gate
  under W114's mechanism, with no live gate behind it, so it would need its own replication.
