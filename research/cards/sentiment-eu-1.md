# Card sentiment-eu-1: does high consumer confidence predict lower country stock returns in the years Schmeling (2009) never saw?

Lane `sentiment-eu-1`, 2026-12-08 UTC, branch `sentiment-eu-1` (from `main` e1ba0e5a). Written
and pushed **before any dose value, return statistic or dose-outcome number of this test was
computed or read**. Gate label **SE1** (gate id: the lead assigns the W number; the last used on
`main` is W111). Source of the idea: `research/inputs-wide-1.md`, find 3 and ranking 1.

## The claim, from the paper (exact definitions)

Maik Schmeling, "Investor sentiment and stock returns: Some international evidence", *Journal of
Empirical Finance* 16(3), 2009, 394-408. Definitions below are quoted from the working-paper
version, Hannover Economic Papers DP 407 (November 2008), fetched from the faculty's open
discussion-paper host (`diskussionspapiere.wiwi.uni-hannover.de`, robots.txt `Disallow:` empty;
http, as its https certificate chain does not verify; 310,387 bytes, sha256 a1ff57d0...896385,
kept in the lead's scratch dir, not committed). The journal text was not read (paywalled); where
it differs from DP 407 this card follows DP 407.

- **Sample:** "We include the time from January 1985 to December 2005 wherever possible" (sec.
  3.2); Table 1: "all series end in December 2005". 18 countries; "For all 14 European countries
  the data comes from the 'Directorate Generale for Economic and Financial Affairs' (DG ECFIN)"
  (in Table 1 the DG ECFIN ones are 12: Austria, Belgium, Denmark, Finland, France, Germany,
  Ireland, Italy, Netherlands, Spain, Sweden, UK; Norway and Switzerland came from EcoWin and
  Datastream).
- **Returns:** "Stock market data come from Professor Kenneth French's web site"; footnote 7:
  "Stock market returns are from value-weighted portfolios in local currency"; footnote 11: "we
  use raw returns since reliable data on risk-free rates is hard to obtain outside the U.S."
- **Regression (eq. 3):** (1/k) sum_{kappa=1..k} r^i_{t+kappa} = delta0^i + delta1 sent^i_t +
  Psi^i_t gamma + error: country intercepts, common slopes ("slope coefficients are restricted to
  be equal across countries"). "we employ known up-to-week t information to forecast mean excess
  returns beginning in month t+1".
- **Controls Psi:** "annual CPI inflation, the annual percentage change in industrial production,
  the term spread, the dividend yield, and the detrended (6 months) short rate".
- **Scaling:** "we standardize all right-hand side variables"; Table 4's coefficients "show the
  impact of a two standard deviation shock".
- **Horizons:** k = 1, 6, 12, 24 months. **Inference:** moving block bootstrap (block 10, 10,000
  draws, bias-adjusted coefficients; Appendix 3).
- **Result (Table 4, Panel A, aggregate market):** Sent -0.42 (p 0.01), -0.31 (0.04), -0.26
  (0.05), -0.20 (0.06) for k = 1, 6, 12, 24; obs 3,702 / 3,612 / 3,504 / 3,288. Units: % a month
  per 2 SD of sentiment, so k = 12 is **-0.13 % a month per 1 SD**.
- The sentiment index: DG ECFIN's consumer confidence indicator as published in 2006-2008. Its
  definition then (until the Commission revised it in January 2019; INFO sheet of the cached
  file: "The composition of the consumer confidence indicator is revised") was the average of the
  balances of Q2 (household's financial situation, next 12 months), Q4 (general economic
  situation, next 12 months), Q7 (unemployment expectations, sign inverted) and Q11 (savings,
  next 12 months), seasonally adjusted `[memory: the pre-2019 definition; the paper does not
  print it]`.

## Data (all open; fixed here; coverage printed before this card, no values)

- **Dose source:** DG ECFIN Business and Consumer Surveys (European Commission, CC BY 4.0;
  inputs-wide-1's host `ec.europa.eu`, robots read there). New file this lane:
  `consumer_total_sa_nace2.zip` (seasonally adjusted question balances, 1,149,062 bytes) from the
  same folder as inputs-wide-1's two files; published CONS from inputs-wide-1's
  `main_indicators_sa_nace2.zip`. Fetch script `research/lib/sentimenteu1_fetch.py`; cache
  `<cache>/sentiment-eu-1/2026-12-08/` with `manifest.jsonl` (url, bytes, sha256).
- **Controls source:** Eurostat (CC BY 4.0, same host, path `/eurostat/api/dissemination/` not
  disallowed): HICP annual rate of change (`prc_hicp_manr`, all items), industrial production
  index B-D calendar and seasonally adjusted (`sts_inpr_m`, 2021 = 100), 10-year convergence bond
  yield (`irt_lt_mcby_m`), 3-month money-market rate (`irt_st_m`; Eurostat gives it for DK, SE,
  UK and the euro area, not for each euro member). 35 requests to `ec.europa.eu` in all (the EC
  file, 30 Eurostat data requests, 4 two-month probes of the key format), 12 answered HTTP 400
  (two multi-country keys, the per-member 3-month rates and the euro-area production index, which
  do not exist there); the UK production request returned a header only.
- **Returns:** Ken French's international country files (`snaps.DATA_LONG4_FRENCH_PIN`, cached
  2026-11-24 by data-long-4): `F-F_International_Countries.zip` and `..._Wout_Div.zip`, block
  "Value-Weight Local Returns, All 4 Data Items Not Reqd", column `Mkt` (the paper's local
  currency, value-weighted, raw return).
- Coverage (first..last month and count; printed by `sentimenteu1.py cover`):

  | Country | Q2, Q4, Q7, Q11 (SA) | French local Mkt | HICP | IP | 10y | 3m |
  |---|---|---|---|---|---|---|
  | AT | 1995-10..2026-11 | 1987-01..2025-12 | 1997-01..2025-12 | 1996-01..2026-09 | 1985-01..2026-10 | EA 1990-01..2026-11 |
  | BE | 1985-01..2026-11 | 1975-01..2025-12 | 1997-01.. | 2000-01..2026-08 | 1980-01.. | EA |
  | DK | 1985-01..2026-11 | 1989-01..2025-12 | 1997-01.. | 2000-01..2026-09 | 1983-06.. | own 1970-01..2026-01 |
  | FI | 1987-11 (Q11 1995-10)..2026-11 | 1988-01..2025-12 | 1997-01.. | 1995-01.. | 1987-11.. | EA |
  | FR | 1985-01..2026-11 | 1975-01..2025-12 | 1997-01.. | 1990-01.. | 1980-01.. | EA |
  | DE | 1985-01..2026-11 | 1975-01..2025-12 | 1997-01.. | 1991-01.. | 1980-01.. | EA |
  | IE | 1985-01..2026-11 | 1991-01..2025-12 | 1997-01.. | 1980-01.. | 1988-08.. | EA |
  | IT | 1985-01..2026-11 (one month missing) | 1975-01..2025-12 | 1997-01.. | 1990-01.. | 1980-01.. | EA |
  | NL | 1985-01..2026-11 | 1975-01..2025-12 | 1997-01.. | 2000-01.. | 1986-04.. | EA |
  | ES | 1986-06..2026-11 | 1975-01..2025-12 | 1997-01.. | 1992-01.. | 1980-01.. | EA |
  | SE | 1995-10..2026-11 | 1975-01..2025-12 | 1997-01.. | 2000-01.. | 1987-01.. | own 1987-01..2026-01 |
  | UK | 1985-01..2020-12 | 1975-01..2025-12 | 1997-01..2020-11 | none | 1984-01..2025-04 | own 1970-01..2024-03 |

  All Eurostat series except the UK's run to at least 2025-12.
- No Yahoo file or request, no P8 file, no private-id source, no ECB API call.

## SE1 design (Schmeling's, out of sample)

- **Countries:** the paper's 12 DG ECFIN countries (above). **The UK has no industrial-production
  series in Eurostat and its survey ends 2020-12, so it is absent from the primary (controls
  needed); it enters shown cells without controls.** Primary: 11 countries.
- **Dose** sent(i, m) = (Q2 + Q4 - Q7 + Q11) / 4, seasonally adjusted balances of country i in
  month m (the pre-2019 indicator, the one the paper used). Months the Commission says it filled
  by regression after a survey stop are dropped: **IE 2023-02 .. 2024-07, ES 2024-10 .. 2025-04**
  (INFO sheet); kept in shown cell 5.
- **Timing:** the survey of month m is published at the end of month m; the row's outcome starts
  in m+1 (the paper's timing).
- **Outcome** y_k(i, m) = (1/k) x sum of French local `Mkt` (%) over m+1 .. m+k. **Primary
  k = 12**; k = 1, 6, 24 shown.
- **Controls (the paper's Psi), as known at the end of m:**
  - infl = HICP annual rate of month m-1 (flash and national releases arrive in m or m+1);
  - ipg = 100 x (IP(m-2) / IP(m-14) - 1) (production indices arrive about six weeks late);
  - term = 10-year yield(m) - 3-month rate(m);
  - dp = sum of (with-dividend Mkt - without-dividend Mkt) over m-11 .. m (the market's trailing
    12-month dividend yield, % a year, from French's two files);
  - str = 3-month rate(m) minus its mean over m-6 .. m-1 ("detrended (6 months)").
  - 3-month rate: own for DK, SE; the euro area's for the nine euro members (all members by 1999;
    rows before 1999-01 have no rate for them).
- **Standardization:** every right-hand-side variable z-scored within country over that country's
  rows of the fit (the paper's "standardize all right-hand side variables", per country so each
  country's slope is per own SD). b is in % a month per 1 SD; the paper's units (x 2) printed too.
- **Gate rows:** dose month m from **2006-01** (dose and returns both after the paper's sample)
  to m + k <= 2025-12 (k = 12: m <= 2024-12), every variable present.
- **Fit:** pooled OLS of y on sent, the five controls and country dummies; **Driscoll-Kraay t by
  month, k lags** (k = 12: 12 lags; k = 1: 2 lags), `gatepower.dk_fit`.
- **Joint resampling of the cross-country dependence (#284, `paneldksize1.shared_phase`):** 1,000
  shared-phase S surrogate doses (one random phase per frequency common to all 11 countries, so
  each dose keeps its spectrum and the doses keep their cross-correlation; rank-remapped to each
  country's own values; `demeaned=False`, since the fit has no time effects), built on the gate
  months 2006-01 .. 2024-12 (zero-filled where a country's dose is missing), seed **8112**; each
  draw refitted exactly as the true dose.
- **Earlier-dose calendars:** sent(i, m - s) for s = 25, 27, ..., 103 (40), controls at m, on the
  same rows (all exist: doses start by 1995-10).
- **Rule (b) (DECISIONS.md 2026-12-08), kill-only:** the helper `gatenull6.regime_step_check`
  takes one outcome series and refuses a panel, so it is applied, by this card's choice, to the
  **cross-country means** on the gate months: x(m) = mean over countries of the standardized dose,
  y(m) = mean of y_12; monthly, horizon 12, predicted sign -1, `sq_both` = conditions 1-4 below.
  STEP, FLAG, break date and verdict printed in the dry run and the record. Per-country STEP/FLAG
  counts shown, not gating.

## Pass (all; kill-only)

1. b < 0 (predicted sign);
2. DK t <= -2;
3. rank of t <= 2 of 41 among the earlier-dose calendars (most negative = 1);
4. #284: t below the S null's 5% quantile and |t| above the S null's 95% |t| quantile;
5. rule (b) on the mean series does not kill.

**SE1 pass:** "kill-only pass: the claim survives its years out of sample"; no pick follows (the
smallest attainable rank p, 1/41, is far above the family bar 0.10 / 141 = 0.00071).
**SE1 fail (any condition missed):** the claim is dead in this repo; no re-run on another
horizon, country set, index definition, source or control set.

## Shown cells (fixed here; never gating)

1. k = 1 (DK 2 lags), 6 (6), 24 (24) on the gating years.
2. No controls (dummies kept), UK included (12 countries).
3. Dividend yield the only control, UK included.
4. The published CONS (the post-2019 definition, back-cast by the Commission) as the dose.
5. Filled months kept (IE, ES).
6. **The paper's own years 1985-01 .. 2005-12** (rows with m + k <= 2005-12), k = 1, 6, 12, 24:
   (a) no controls, 12 countries, from 1985; (b) all controls, rows where they exist (about
   1999-2005). Does the rebuilt construction show the paper's sign where the paper found it?
7. Dose checks against the paper's Table 1 on 1985-2005 (mean, SD, acf1 of the rebuilt dose per
   country; Table 1 lists e.g. France -18.60 / 8.49 / 0.94) and French local Mkt mean and SD per
   country (Table 1: France 1.23 / 5.89). Printed in the dry run, before any fit.
8. Each country alone (its own NW t, k lags, constant), and the count with b < 0.
9. Without 2008-01 .. 2009-12; without 2020-01 .. 2021-12.
10. Dollar returns (French's dollar block) as the outcome.
11. Gate rows from 2009-01 only.

## Effective N and power (before any number)

- About 11 countries x 228 months = 2,500 country-months (k = 12). Overlapping 12-month outcomes
  leave 19 non-overlapping years; European markets and their confidence indices co-move (the
  paper reports confidence correlations up to 0.88), so the effective number of independent
  countries is about 2-3 (inputs-wide-1's N_eff). **Effective N about 19 x 2.5, i.e. 40-60 country-
  years.** The dry run prints: rows, the participation ratio of the cross-country correlation of
  y_12 and of the dose on gate months, and `gatepower.n_eff` of the mean dose.
- At the paper's k = 12 size (-0.13 % a month per SD) and a 12-month average return SD near
  1.5 % a month, the correlation is about -0.09, so over 40-60 effective units the expected t is
  about -0.6 to -0.7. **The gate has little power: a fail is a weak negative, and a pass is
  unlikely even if the paper's effect is real.** In-sample estimates of persistent predictors are
  biased away from zero (Stambaugh), which lowers the true size further.
- Guess: dose acf1 about 0.95 per country; t between -2 and +1.5; P(pass) about 5-10%.

## Limits named in advance

- The EC series are today's vintage: seasonal factors are re-estimated, and level shifts (DE and
  FI 2019, SE 2020, ES 2025, IE 2025) were back-cast over earlier years. The dose is not as known
  at the time; that is a look-ahead in the dose's level, which the per-country standardization
  only partly removes.
- The paper's return block was local currency as French published it then; French's files have
  been rebuilt since; Table 1 comparisons in the dry run show how close they are.
- HICP stands in for national CPI (HICP from 1997), Eurostat's IP B-D for national industrial
  production, the euro-area 3-month rate for euro members' short rates.
- Countries share the euro since 1999: in the gating years the euro members' short rate and
  term-spread components are nearly common, so the controls mostly absorb common time variation.
- UK absent from the primary (no IP series); the paper's 6 non-DG-ECFIN countries (US, Japan,
  Australia, New Zealand, Norway, Switzerland) are out: their confidence indices are not open
  here (the US one is a private-id source).

## Counting

One gate (SE1, W number by the lead). Mechanism: proposed **new** (investor sentiment as a
contrarian return predictor across countries); the nearest earlier test is the strategy `gap`
(stocks near highs plus low US consumer sentiment, yt-1, dead), which the lead may judge the same
mechanism. One `note` row in `research/tries.md` for this pick and one for the gate. Count carried
in (`gate-null.md` on `main` e1ba0e5a): **141 mechanisms, 30 tested by a strategy, none passed;
112 gates; seven kill-only passes, all seven killed by their replications; bar 0.10 / 141 =
0.00071.** After SE1: 141 or 142 mechanisms / 113 gates (lead's call).
