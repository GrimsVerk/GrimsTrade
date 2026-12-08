# Card sentiment-eu-rep-1: R114, the mandatory replication of W114 (high consumer confidence, lower 12-month country returns) on the EC survey countries W114 and Schmeling never used

Lane `sentiment-eu-rep-1` (DEEPER, desktop lead 2, mandatory replication), 2026-12-08 UTC, branch
`sentiment-eu-rep-1` (from `main` 625ac436, with `origin/sentiment-eu-1` merged in, 4cca511b).
Written and pushed **before any dose value, return statistic or dose-outcome number of this test
was computed or read**. Gate id **R114** (a replication; no new W number). W114 is gate SE1 of
`sentiment-eu-1` (PR #461; card `cards/sentiment-eu-1.md`, record `sentiment-eu-1.md`, code
`lib/sentimenteu1.py`): kill-only pass, b -0.44 % a month per SD, DK t -4.67, rank 1 of 41,
joint-null percentile 0.4%, 11 countries, dose months 2006-01 .. 2024-12, effective N about 27
country-years.

## What was printed before this card (coverage only; no values)

- **EC consumer file** (sentiment-eu-1's cached `consumer_total_sa_nace2.zip`, DG ECFIN, CC BY
  4.0; not re-fetched): its country codes and the first..last month of Q2, Q4, Q7, Q11 per code;
  the INFO sheet's notes (text only).
- **JKP country market file** (`snaps.DW3_JKP_PIN`, data-wide-3's cache,
  `all_countries_mkt_monthly_vw_cap.zip`; Jensen, Kelly and Pedersen, JF 2023; CC BY-NC 4.0, ruled
  free and open by the CoS 2026-12-08 05:42 UTC; non-commercial, no redistribution; code reads the
  file, raw rows never printed or committed): locations, first..last month, and the minimum and
  median `n_stocks` per location over 2006-2025 (a count of stocks, not a return).
- **Eurostat controls for the candidates**, fetched this lane (`lib/sentimenteurep1_fetch.py`,
  sentiment-eu-1's keys, one request per geo; host `ec.europa.eu`, the host inputs-wide-1 and
  sentiment-eu-1 used, saved robots.txt read there: `/eurostat/api/dissemination/` not
  disallowed; CC BY 4.0): 72 requests, 61 files, 11 answered HTTP 400 (10-year yield for RS and
  TR; own 3-month rate for CY, EE, EL, LU, MT, PT, RS, SI, SK, which Eurostat does not give);
  own 3-month rate for LT and LV returned a header only. 1.6 MB under
  `<cache>/sentiment-eu-rep-1/2026-12-08/` with `manifest.jsonl` (url, bytes, sha256). Not
  committed. The euro-area 3-month rate is sentiment-eu-1's cached `irt_st_m/EA.csv`.
- Coverage (first..last month and count; `sentimenteurep1.py cover`; last column = gate months
  2006-01 .. 2024-12 in which all four controls exist):

  | Country | dose | JKP mkt (n_stocks >= 5) | HICP | IP | 10y | 3m own | 3m spliced (own, then EA from euro entry) | gate months with all four controls |
  |---|---|---|---|---|---|---|---|---:|
  | BG | 2001-05..2026-11 | 2006-11..2025-12 | 1997-12.. | 2000-01.. | 2003-01.. | 1998-09..2018-06 (16 gaps) | same | 150 |
  | CY | 2001-05.. | 1996-02.. | 1997-01.. | 2000-01.. | 2001-01.. | none | EA from 2008-01 | 198 |
  | CZ | 1995-01.. | 1995-02.. | 1997-01.. | 2000-01.. | 2000-04.. | 1993-01.. | same | 228 |
  | EE | 1993-04.. | 1997-01.. | 1997-01.. | 2000-01.. | **2020-06..** | none | EA from 2011-01 | 55 |
  | EL | 1985-01.. | 1988-09.. (2 gaps) | 1997-01.. | 2000-01.. | 1992-09.. | none | EA from 2001-01 | 227 |
  | HR | 2005-05.. | 1997-11.. | 1999-01.. | 1998-01.. | 2005-12.. | 2000-02..2019-12 | own, gap 2020-2022, EA from 2023-01 | 186 |
  | HU | 1993-02.. | 1993-08.. | 1997-01.. | 2000-01.. | 2001-01.. | 1994-01.. (28 gaps) | same | 163 |
  | LT | 2001-05.. | 1997-11.. | 1997-01.. | 1998-01.. | 2001-01.. | none | EA from 2015-01 | 114 |
  | LU | 2002-01.. | 1989-02.. | 1997-01.. | 2000-01.. | 1985-01.. | none | EA from 1999-01 | 228 |
  | LV | 1993-01.. (13 gaps) | 1997-11.. | 1997-01.. | 2000-01.. | 2001-01.. | none | EA from 2014-01 | 126 |
  | MT | 2002-11.. | 1998-06.. | 1997-01.. | 2000-01.. | 2001-01.. | none | EA from 2008-01 | 198 |
  | PL | 2001-05.. | 1993-07.. | 1997-01.. | 2000-01.. | 2001-01.. | 1995-01.. | same | 228 |
  | PT | 1986-06.. | 1988-02.. | 1997-01.. | 2000-01.. | 1986-01.. | none | EA from 1999-01 | 228 |
  | RO | 2001-05.. | 1997-11.. | 1997-01.. | 2000-01.. | 2005-04.. | 1995-08.. | same | 228 |
  | RS | 2013-05.. | 2009-09.. | 2006-12.. | 2000-01.. | none | none | none | 0 |
  | SI | 1996-03.. | 1995-09.. | 1997-01.. | 1998-01.. | 2002-03.. | none | EA from 2007-01 | 210 |
  | SK | 1999-04.. | 1995-09.. (5 gaps) | 1997-01.. | 2000-01.. | 2001-01.. | none | EA from 2009-01 | 186 |
  | TR | 2007-05.. | 1990-04.. | 1997-01.. | 1986-01.. | none | 1990-01..2008-04 (80 gaps) | same | 0 |

  Doses run to 2026-11, JKP and HICP to 2025-12, IP to 2026-09/10, yields to 2026-10.
- No Yahoo file or request, no P8 file, no private-id source, no ECB API call. No other host.

## Countries (the rule, fixed before any return was read)

**Every country code of the EC consumer file whose four balances Q2, Q4, Q7 and Q11 exist, minus
the aggregates (EA, EU), minus the 12 countries Schmeling took from DG ECFIN (which include
W114's 11), and with a JKP country market series.** The file has 35 codes; 21 remain after the
aggregates and the paper's 12; AL, ME and MK have no JKP series. **Candidates (18):** Bulgaria
(BG), Cyprus (CY), Czechia (CZ), Estonia (EE), Greece (EL), Croatia (HR), Hungary (HU), Lithuania
(LT), Luxembourg (LU), Latvia (LV), Malta (MT), Poland (PL), Portugal (PT), Romania (RO), Serbia
(RS), Slovenia (SI), Slovakia (SK), Turkey (TR).

**Primary (16):** W114's rule (a row needs every variable; W114 dropped the UK for want of a
production index) leaves out RS and TR, which have no 10-year yield in Eurostat (0 gate months
with controls); both enter the no-controls cell. EE enters only from 2020-06 (its first 10-year
yield), so it adds about 55 dose months.

## Returns (the source, and the deviations from W114)

- **JKP country market return** (`all_countries_mkt_monthly_vw_cap`, column `ret` x 100, % a
  month): value-weighted, **in US dollars, in excess of the US one-month bill** (R111's dry-run
  source check: corr 0.969 with French Mkt-RF on US rows, mean difference -0.015 % a month).
  French's international files have no file for any candidate (they cover 21 developed markets),
  so W114's local-currency raw return cannot be matched. **Deviation 1: USD excess returns, not
  local raw returns.** W114's own dollar-return cell (French dollar block) gave b -0.52 per SD,
  t -4.07, so the currency change alone did not move W114. Bridge cell 11 below runs W114's
  countries through JKP USD.
- **Stock-count floor (data quality, fixed from counts only):** a JKP month counts only if its
  `n_stocks` >= 5 (several candidate markets fall to 1-3 stocks in some months: BG, SK, LU).
  Shown cell 10 drops the floor.
- **Deviation 2: no dividend-yield control.** W114's dp came from French's with- minus
  without-dividend returns; JKP has no price-only market return and no open source here gives
  these markets' dividend yields. **Controls: W114's other four** (infl, ipg, term, str), built
  exactly as W114's `controls_at`. Bridge cell 11b shows W114 itself with the same four.
- **Deviation 3 (rule carried over):** W114 used the euro area's 3-month rate for euro members
  (from 1999-01) and the own rate for DK and SE. Here: the country's own Eurostat 3-month rate
  in months before it entered the euro, the euro area's from its entry month (SI 2007-01, CY and
  MT 2008-01, SK 2009-01, EE 2011-01, LV 2014-01, LT 2015-01, HR 2023-01; PT, LU 1999-01; EL
  2001-01); months with neither are missing (no fill), so those rows drop.

## R114 design (W114's, frozen; differences only as listed above)

- **Dose** sent(i, m) = (Q2 + Q4 - Q7 + Q11) / 4, seasonally adjusted balances (`s1.old_cci`).
  Months the Commission says it filled by econometric techniques after a survey stop are dropped:
  **RO 2020-04 .. 2023-04** (INFO sheet: survey discontinued April 2020; series restored with new
  data from May 2023). No other candidate has a filled stretch inside the gate months (EE's 2026
  suspension is after them). Kept in shown cell 4.
- **Timing:** survey of month m published at the end of m; outcome starts in m+1.
- **Outcome** y_k(i, m) = (1/k) x sum of JKP USD excess `ret` (%) over m+1 .. m+k. **Primary
  k = 12**; k = 1, 6, 24 shown.
- **Controls** as known at the end of m: infl = HICP annual rate of m-1; ipg = 100 x (IP(m-2) /
  IP(m-14) - 1); term = 10-year yield(m) - 3-month rate(m); str = 3-month rate(m) minus its mean
  over m-6 .. m-1.
- **Standardization:** every right-hand-side variable z-scored within country over its fit rows
  (W114's `design`); b in % a month per 1 SD (x 2 printed).
- **Gate rows:** dose month m from **2006-01** to m + 12 <= 2025-12 (m <= 2024-12), every
  variable present.
- **Fit:** pooled OLS of y on sent, the four controls and country dummies; **Driscoll-Kraay t by
  month, 12 lags** (k = 1: 2 lags), `gatepower.dk_fit` through `sentimenteu1.fit`.
- **Earlier-dose calendars:** sent(i, m - s), s = 25, 27, ..., 103 (40), controls at m, each on
  the rows where its shifted dose exists (several candidates' doses start 2001-05, so long shifts
  lose 2006-2009 rows for them; W114's doses all existed). Rows per calendar printed in the dry run.
- **Joint null (#284):** 1,000 shared-phase surrogates (`paneldksize1.shared_phase`,
  `demeaned=False`) on the gate months 2006-01 .. 2024-12 (zero-filled where a dose is missing),
  **seed 8114**, each refitted exactly as the true dose.
- **Rule (b)** (`gatenull6.regime_step_check`) on the cross-country means of the z dose and of
  y_12 by month, monthly, horizon 12, predicted sign -1, `sq_both` = conditions 1-4.

## Pass (all; kill-only; W114's five conditions unchanged)

1. b < 0;
2. DK t <= -2;
3. rank of t <= 2 of 41 among the earlier-dose calendars (most negative = 1);
4. #284: t below the S null's 5% quantile and |t| above its 95% |t| quantile;
5. rule (b) on the mean series does not kill.

## Verdict rule (fixed)

- **R114 pass:** W114 stays alive, still kill-only: "kill-only pass, replicated once on new EC
  countries". No pick follows (the smallest rank p, 1/41, is far above the family bar).
- **R114 fail** (any condition missed): **W114 is dead**, as W32, W36, W45, W53, W73, W99 and
  W111 were killed by their replications. No re-run on another country set, return source,
  horizon, control set or index definition.

## Shown cells (fixed here; never gating)

1. k = 1 (DK 2 lags), 6 (6), 24 (24) on the gate years.
2. No controls (dummies kept), all 18 candidates (RS and TR in).
3. The published CONS (post-2019 definition, back-cast by the Commission) as the dose.
4. Filled months kept (RO).
5. **Earlier years** (shown only): rows with m + k <= 2005-12, k = 1, 6, 12, 24: (a) no controls,
   18 candidates; (b) all four controls where they exist (from about 2001).
6. Each country alone (own NW t, k = 12 lags, constant), countries with >= 36 rows; the count
   with b < 0; STEP and FLAG per country.
7. Without 2008-01 .. 2009-12; without 2020-01 .. 2021-12.
8. Gate rows from 2009-01 only.
9. Larger markets only: candidates with a median `n_stocks` >= 30 over 2006-2025 (BG, CY, EL, HR,
   HU, PL, PT, RO; TR has no controls).
10. No stock-count floor.
11. **Bridge (W114's own countries, gate rows as W114):** (a) W114's primary as published (five
    controls, French local); (b) the same rows with the four controls (no dp); (c) W114's 11
    countries with JKP USD returns and the four controls. Shows how much of any gap between W114
    and R114 is the source, currency and control change rather than the countries.

## Effective N and power (before any number)

- Rows: about 16 countries, gate months from 55 (EE) to 228; expected about 2,900 country-months.
  19 non-overlapping 12-month windows. Central and eastern European markets co-move less with
  each other than W114's (whose outcome participation ratio was 1.44 of 11); a guess of 2-4
  effective countries gives **about 40-75 effective country-years**, against W114's 27. The dry
  run prints the participation ratios of y_12 and of the dose, the mean dose's `n_eff`, rows per
  calendar and the SD of y_12; the record states the effective N from them.
- **Replication haircut** (data-value-1, lead's call: post-publication / replication samples plan
  at 0.5 x the claimed size; shrinkage sizes power only, never a pass line): planned size 0.5 x
  W114's -0.44 = **-0.22 % a month per SD**. W114's t of -4.67 scales by the size ratio 0.5, by
  the noise ratio (USD returns of smaller markets: SD of y_12 perhaps 1.3-1.7 x W114's) and by
  sqrt(effective N ratio) (1.2-1.7): **expected t about -1.6 to -2.7**. Condition 4 needs |t|
  above the S null's 95% |t| (W114's: 3.38), so **P(pass) about 10-20% at the haircut**, about
  50-70% if W114's full size held, and about 2-5% at Schmeling's own size (-0.13 per SD). A fail
  is therefore a weak negative on its own; by the verdict rule it still kills W114 (as R36's low
  power did not save W36).
- Guess: dose acf1 about 0.9 per country; t between -3.5 and +1; P(pass) about 15%.

## Limits named in advance

- **Not independent of W114 in time.** Same 2006-2024 months; European confidence and markets
  share the 2008-09, 2011-12, 2020 and 2022 cycles, and a common European cycle would show in both
  samples. The joint null keeps the cross-country dependence within R114's panel only.
- USD excess returns mix in currency moves (HU, PL, RO, CZ, and pre-euro moves elsewhere); the
  paper's local currency is not available from an open source here.
- No dividend-yield control; HICP for CPI; Eurostat IP B-D for national production; own 3-month
  rates missing for several pre-euro years (rows drop, no fill).
- EC series are today's vintage (seasonal re-estimation; level shifts back-cast, e.g. PL 2018,
  HR 2026, SI 2016 for Q11, PT 1997 and 2015); within-country z-scores and intercepts absorb level
  shifts that are constant before their date, not the seasonal re-estimation. Q7 is not
  seasonally adjusted in the file (INFO sheet), as in W114.
- Thin markets: JKP market returns of LU, SK, MT, LV, EE, CZ rest on 9-20 stocks (median); the
  floor of 5 and cell 9 address it.
- Survey-mode changes in 2020 (CATI/CAWI switches in HR, LV, SK, HU, PL, BG, LT) inside the window.

## Counting

R114 is one more gate (as R32, R36, R45, R53, R73, R99, R111), no new mechanism. One `note` row
in `research/tries.md` for the gate (and the pick note). Counts carried in: the last count row
on `main` 625ac436 (R106b, #451) reads **142 mechanisms, 30 tested by a strategy, 114 gates**;
W114 (#461) is pending and the lead counts it. R114 adds one gate and no mechanism; per the brief
this lane adds only the R114 row to `gate-null.md` and no count section.
