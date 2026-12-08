# Card ec-industry-rep-1: R117, the mandatory replication of W117 (high EC industry confidence, lower 12-month country returns) on R114's new EC survey countries

Lane `ec-industry-rep-1` (DEEPER, desktop lead 2, mandatory replication; CARD-NEXT #1 of
`ideas-triage-2`), 2026-12-08 UTC, branch `ec-industry-rep-1` (from `main` 3f94d4dd, which holds
W117, #482). Gate id **R117** (a replication; no new W number). W117 is gate EI1 of
`ec-industry-1` (card `cards/ec-industry-1.md`, record `ec-industry-1.md`, code
`lib/ecindustry1.py`): kill-only pass, b -0.65 % a month per SD, DK t -4.91, rank 1 of 41,
joint-null percentile 0.1%, 11 countries, dose months 2006-01 .. 2024-12, effective N about 27
country-years. Counted under W114's mechanism (W114 itself is dead: R114 failed, PR #480).

## Not a blind test: what this lane saw before writing the card (read this first)

- **R114 did not pre-register the industry dose on its card** (`cards/sentiment-eu-rep-1.md`,
  branch `sentiment-eu-rep-1`, PR #480, open): its card has the consumer dose only. So this lane
  does not stop; R117 is carded and run here.
- **But R114 ran the industry dose post hoc**, at the lead's request after its real run, through
  its full machinery on the same 16 countries (`sentimenteurep1.py posthoc-indu`, results file
  `results/sentiment-eu-rep-1-posthoc-indu.md`, and a `tries.md` note row on that branch). While
  reading R114's `tries.md` rows for their format, this lane **saw that note row's numbers**:
  2,873 rows, b -0.45 % a month per SD, DK t -2.02, calendar rank 15 of 41 (median -0.80),
  joint-null percentile 15.9% (95% |t| 3.95), 13 of 16 countries b < 0, and the k = 1/6/24 and
  no-controls t's. The results file itself was not opened.
- Consequence, stated before any number of this lane: **R117's primary is, by construction, the
  same computation as that post-hoc cell** (W117's dose through R114's frozen design, same
  countries, rows rule, controls, calendars, seed). R117 adds no free choice: every design item
  below is copied from W117's card or, where the new countries force it, from R114's card (pushed
  3c851cc7 before any R114 number). The only items not fixed by those two cards are listed under
  "Choices made here", and none of them is gating. The lead decides whether R117 counts as a
  pre-registered replication given that its main number was public before this card; this lane
  records it as **one gate whose number was known in advance (post hoc in that sense)**.

## What was printed before this card (coverage only)

- **EC industry indicator, published SA `<cc>.INDU`** (`main_indicators_sa_nace2.zip`, cached by
  inputs-wide-1, DG ECFIN, CC BY 4.0), first..last month and count for R114's 18 candidates, and
  months present in 2006-01 .. 2024-12 (of 228):

  | BG | CY | CZ | EE | EL | HR | HU | LT | LU |
  |---|---|---|---|---|---|---|---|---|
  | 1993-01.. (228) | 2001-05.. (228) | 1995-01.. (228) | 1992-04.. (228) | 1985-01.. (228) | **2008-05..** (200) | 1996-01.. (228) | 1993-05.. (228) | 1985-01.. (228) |

  | LV | MT | PL | PT | RO | RS | SI | SK | TR |
  |---|---|---|---|---|---|---|---|---|
  | 1993-04.. (228) | 2002-11..**2026-04** (228) | 1998-01.. (228) | 1987-01.. (228) | 1991-07.. (228) | 2013-05.. (140) | 1995-04.. (228) | 1993-08.. (228) | 2007-01.. (216) |

  All run to 2026-11 except MT (2026-04). The unadjusted file (`industry_total_nsa_nace2.xlsx`
  in `all_surveys_total_nsa_nace2.zip`) has Q2, Q4, Q5 and the confidence series over the same
  spans for every candidate.
- **INFO sheets (text only)** of the SA main-indicator, unadjusted industry and SA consumer files,
  searched for survey stops in the candidates: Romania's 2020-04 .. 2023-04 stop was the
  **consumer survey only** ("Temporary discontinuation of the consumer survey in Romania"; the
  restoration note says "consumer (CONS) survey results"). Malta's and Estonia's business-survey
  suspensions are in 2026, after the gate months; Estonia's INDU Q4 and Q5 were level-shifted
  before May 2026 (a constant shift over the gate months, absorbed by the within-country z and
  the country dummy). Other notes: back-casts (PT industry before 2003; TR industry weighting;
  PT new samples 2015-16), partner-institute changes (TR, RS 2015; EL, CY 2008). **No candidate's
  industry series has a filled stretch inside the gate months.**
- JKP returns, Eurostat controls and the consumer dose: R114's coverage table (its card), not
  re-printed. No new request.

## The claim and its sign (W117's, unchanged)

- A country's EC industry confidence indicator predicts **lower** average market returns over the
  next 12 months, pooled with country intercepts and a common slope. **Predicted sign b < 0**
  (W117's new prediction, following Schmeling 2009's contrarian reading; the business-cycle
  reading, Fama and French 1989, predicts the same sign).

## Countries (R114's rule and list, frozen)

R114's rule: every code of the EC consumer file with the four consumer balances, minus the
aggregates, minus Schmeling's 12, with a JKP country market series. **Candidates (18):** BG, CY,
CZ, EE, EL, HR, HU, LT, LU, LV, MT, PL, PT, RO, RS, SI, SK, TR; every one has the industry
indicator. **Primary (16):** RS and TR have no Eurostat 10-year yield (no gate month with all
controls) and enter the no-controls cell only. EE enters from 2020-06 (its first 10-year yield),
HR from 2008-05 (its first industry month).

## R117 design (W117's, frozen; R114's forced deviations only)

- **Dose** ind(i, m) = published SA INDU, **(Q2 - Q4 + Q5) / 3** (order books, stocks of finished
  products inverted, production expectations), z-scored within country over the fit's rows.
  **Dropped months: none** (W117's rule "months the Commission filled after a survey stop" finds
  no industry stretch in the candidates; INFO above).
- **Timing:** survey of month m published at the end of m; outcome starts in m+1.
- **Outcome** y_k(i, m) = (1/k) x sum of JKP country market `ret` x 100 over m+1 .. m+k;
  **primary k = 12**. Deviations from W117 taken from R114 (forced by the countries):
  1. **JKP value-weighted country market return, USD, over the US one-month bill** (Jensen, Kelly
     and Pedersen 2023, CC BY-NC 4.0; statistics only), not French local raw returns (French has
     no file for any candidate). A JKP month counts only with `n_stocks` >= 5.
  2. **Four controls, no dividend yield** (JKP has no price-only return): infl = HICP annual rate
     of m-1; ipg = 100 (IP(m-2) / IP(m-14) - 1); term = 10-year yield(m) - 3-month rate(m);
     str = 3-month rate(m) minus its mean over m-6 .. m-1 (R114's `controls4`).
  3. **Short rate:** own Eurostat 3-month rate before euro entry, the euro area's from the entry
     month (R114's `splice_rate`); months with neither drop.
  4. **Earlier-dose calendars on the rows where each shifted dose exists** (R114's rule), not on
     exactly the primary rows (W117's). Forced: CY, MT, PL and HR doses start after 1997-06, so the
     s = 103 calendar cannot exist on all primary rows.
- **Gate rows:** dose months 2006-01 .. 2024-12 (m + 12 <= 2025-12), every variable present.
- **Fit:** pooled OLS of y on z ind, the four z controls and country dummies; **Driscoll-Kraay t
  by month, 12 lags** (`gatepower.dk_fit` through `sentimenteu1.fit`); b in % a month per 1 SD.
- **Earlier-dose calendars:** ind(i, m - s), s = 25, 27, ..., 103 (40), controls at m.
- **Joint null (#284):** 1,000 shared-phase surrogates of the industry dose
  (`paneldksize1.shared_phase`, `demeaned=False`, gate months, zero-filled where a dose is
  missing), **seed 8114 (R114's; "same joint null as R114")**, each refitted exactly as the true
  dose (R114's `s_null`).
- **Rule (b)** (`gatenull6.regime_step_check`) on the cross-country means of the z dose and y_12
  by month, monthly, horizon 12, predicted sign -1, `sq_both` = conditions 1-4.

## Pass (all; kill-only; W117's five conditions unchanged)

1. b < 0;
2. DK t <= -2;
3. rank of t <= 2 of 41 among the earlier-dose calendars (most negative = 1);
4. #284: t below the shared-phase null's 5% quantile and |t| above its 95% |t| quantile;
5. rule (b) on the mean series does not kill.

## Verdict rule (protocol's replication rule, as R114's card)

- **R117 pass:** W117 stays alive, still kill-only: "kill-only pass, replicated once on new EC
  countries". No pick (the smallest rank p, 1/41, is far above the family bar).
- **R117 fail** (any condition missed): **W117 is dead**, as W32, W36, W45, W53, W73, W99, W111
  and W114 were killed by their replications. W114's mechanism then has no live gate. No re-run on
  another country set, return source, horizon, control set or index definition.

## Shown cells (fixed here; never gating; W117's list, adapted)

1. k = 1 (DK 2 lags), 6 (6), 24 (24) on the gate years.
2. No controls (dummies kept), all 18 candidates (RS and TR in).
3. (W117's dividend-yield-only cell: not possible, no dividend yield.)
4. **Industry and consumer together:** R114's consumer dose (pre-2019 (Q2 + Q4 - Q7 + Q11) / 4,
   RO filled months dropped) as a second regressor, four controls, dummies, DK 12 lags, rows where
   both exist: b and DK t of each, and each alone on the same rows. The dry run prints the pooled
   and per-country correlation of the two within-country z doses. Uncalibrated (no two-dose null
   here; that is `sentiment-joint-null-1`, #487).
5. (W117's filled-months cell: none to keep.)
6. **Earlier years** (shown only), rows with m + k <= 2005-12, k = 1, 6, 12, 24: (a) no controls,
   18 candidates; (b) four controls where they exist.
7. Dose rebuilt from the unadjusted balances, (Q2 - Q4 + Q5) / 3.
8. Each country alone (own NW t, 12 lags, constant), countries with >= 36 rows; count with b < 0;
   STEP and FLAG per country.
9. Without 2008-01 .. 2009-12; without 2020-01 .. 2021-12.
10. (W117's dollar-return cell: the primary is already in USD.)
11. Gate rows from 2009-01 only.
12. F2: the market's own past 12-month and 1-month JKP return added as controls.
13. (R114's) larger markets only: BG, CY, EL, HR, HU, PL, PT, RO (median `n_stocks` >= 30).
14. (R114's) no stock-count floor.
15. **Bridge (W117's 11 countries):** (a) W117's primary as published (French local, five
    controls); (b) the same rows with the four controls; (c) W117's 11 countries with JKP USD
    returns and the four controls. Shows how much of any gap is source, currency and controls
    rather than countries.
16. Calendars on common rows: the true fit and all 40 calendars restricted to the primary rows
    on which the s = 103 dose exists (W117's "exactly the primary rows", made feasible by
    dropping the early rows of the late-starting doses).

## Choices made here (not fixed by W117's or R114's cards; none gating)

The two-dose cell uses R114's consumer dose (W117's cell used W114's); cells 13-14 are R114's;
cell 15 is R114's bridge adapted to W117; cell 16 is new and shown only. Everything gating is
copied.

## Effective N and power (before this lane's numbers; the post-hoc t is known, see top)

- About 16 countries, about 2,870 country-months, 19 non-overlapping 12-month windows. R114
  measured an outcome participation ratio of 2.69 of 16 on these countries, so about **51
  effective country-years** (W117: 27). W117's industry dose co-moved across countries more than
  the consumer dose (participation 1.50 against 2.31 of 11), so the joint null is likely wider
  than R114's (95% |t| 2.42).
- **Replication haircut** (data-value-1, lead's call: replication samples plan at 0.5 x the
  claimed size; shrinkage sizes power only, never a pass line): planned size 0.5 x W117's -0.65 =
  **-0.33 % a month per SD**. With R114's standard error on these countries (about 0.17 per SD),
  expected t about -1.9; with a null 95% |t| of 2.4-3.0, **P(pass) about 15-25% at the haircut**,
  about 70-85% if W117's full size held. A fail is a weak negative on its own; by the verdict rule
  it still kills W117.

## Limits named in advance

- **Main number known before the card** (top section).
- Not independent of W117 in time: the same 2006-2024 months and the same European cycles
  (2008-09, 2011-12, 2020, 2022).
- USD excess returns mix in currency moves; no dividend-yield control; HICP for CPI; Eurostat IP
  for national production; own 3-month rates missing for several pre-euro years.
- Today's vintage: seasonal factors re-estimated; back-casts (PT, TR, EE level shift). Cell 7
  removes only the seasonal part.
- Thin markets: LU, SK, MT, LV, EE, CZ rest on 9-20 stocks (median); floor 5, cells 13-14.

## Counting

R117 is one more gate (as R32, R36, R45, R53, R73, R99, R111, R114), no new mechanism. One
`note` row in `research/tries.md` for the pick and one for the gate. Count carried in: the last
count section on `main` 3f94d4dd is R111's; W113-W118 rows follow without a count section, and
R114 (#480) is pending. Per the brief this lane adds only the R117 row to `gate-null.md` and no
count section; the summary lane recounts.
