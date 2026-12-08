# Card ec-industry-1: does high EC industry confidence predict lower country stock returns, 2006-2025?

Lane `ec-industry-1`, 2026-12-08 UTC, branch `ec-industry-1` (from `main` 9397fe7b, which holds
W114, #461). Written and pushed **before any statistic of this test was computed or read**: no
industry-confidence value, no dose-outcome number, no correlation with the consumer dose. Only
the cached files' series names, their first and last months and the files' own text (INFO and
Index sheets) were read. Gate label **EI1** (gate id: the lead assigns the W number). Source of
the idea: the WIDER follow-up of W114 (`research/sentiment-eu-1.md`, Follow-ups: "the same design
with the EC industry confidence indicator, counted as its own gate"). This card is written after
W114's result (a kill-only pass, t -4.67, joint-null percentile 0.4%) was known; the prior below
is informed by it.

## The claim and its sign

- **Claim:** a country's EC industry confidence indicator predicts **lower** average raw
  local-currency market returns over the next 12 months, pooled with country intercepts and a
  common slope, as Schmeling (2009, *JEF* 16(3); Hannover DP 407) found for consumer confidence.
- **Predicted sign: b < 0.** Source: **no paper read here tests the EC industry indicator against
  later country returns.** A search found papers that use the OECD's business confidence or
  leading indicators as return predictors in Europe (equity-premium predictability in eleven
  euro-area markets, *Spanish Review of Financial Economics*, 2015; Zhu and Zhu, *Finance
  Research Letters* 11(4), 2014); neither was read for its sign, so neither is the source. **The
  sign follows W114's contrarian reading and is a new prediction.** A second reason for the same
  sign, stated as the economic channel (F1 is waived for information-class lanes; F2 is not, see
  shown cell 12): industry confidence is a business-cycle indicator, and expected returns are high
  near cycle troughs and low near peaks (Fama and French 1989, *JFE* 25). Both readings predict
  b < 0; the test cannot tell them apart.

## The indicator (official definition, exact)

- **EC industry confidence indicator (INDU)**, DG ECFIN Joint Harmonised Business and Consumer
  Surveys, manufacturing industry, monthly: **(Q2 - Q4 + Q5) / 3**, the arithmetic mean of the
  seasonally adjusted balances (% positive minus % negative answers) of **Q2 assessment of
  order-book levels**, **Q4 assessment of stocks of finished products (sign inverted)** and **Q5
  production expectations for the months ahead**. Wording from the cached file's Index sheet:
  "Confidence Indicator (Q2 - Q4 + Q5) / 3"; the question labels are the file's own.
- **Pre-2019 = official.** The January 2019 revision changed only the **consumer** indicator's
  composition (INFO sheet: "The composition of the consumer confidence indicator is revised").
  The INFO sheets of both cached files list no change to the industry indicator's composition,
  only data corrections (e.g. Danish order-book and stock questions re-based in July 2014 and
  back-cast; French secondary weights revised back to 1990; Italian industry 2021-2023 corrected;
  Swedish industry 2020-05..2021-03 corrected). So the indicator as published today has the same
  definition as the one published in 2006-2018; what differs is the data vintage (Limits).
- **Dose used:** the published seasonally adjusted INDU of each country (`<cc>.INDU`, sheet
  MONTHLY of `main_indicators_sa_nace2.zip`, cached by inputs-wide-1). The dry run checks the
  definition on the cached **unadjusted** file (`industry_total_nsa_nace2.xlsx` inside
  `all_surveys_total_nsa_nace2.zip`): (Q2 - Q4 + Q5) / 3 of the unadjusted balances against the
  published unadjusted confidence series `INDU.<cc>.TOT.COF.B.M` (max absolute difference per
  country; rounding is to one decimal), and the correlation of the unadjusted and adjusted
  indicators per country. If the rebuild misses by more than 0.1 in any primary country on the
  gate months, the record says so; the dose stays the published SA series.

## Data (all cached; no new request)

- DG ECFIN Business and Consumer Surveys (European Commission, CC BY 4.0): inputs-wide-1's two
  cached files (`main_indicators_sa_nace2.zip`, `all_surveys_total_nsa_nace2.zip`, host
  `ec.europa.eu`) and sentiment-eu-1's `consumer_total_sa_nace2.zip` (for the W114 dose in shown
  cell 4). Eurostat controls and Ken French's country files exactly as W114 read them (cache
  `<cache>/sentiment-eu-1/2026-12-08/`, `<cache>/data-long-4/french/2026-11-24/`). **No fetch is
  planned.** If a file turns out to be missing, it is re-fetched only from `ec.europa.eu` with
  sentiment-eu-1's fetcher, and the record lists the request.
- Coverage of the published SA INDU (first..last month, count; read before this card):

  | AT | BE | DK | FI | FR | DE | IE | IT | NL | ES | SE | UK |
  |---|---|---|---|---|---|---|---|---|---|---|---|
  | 1985-01..2026-11 | 1985-01.. | 1985-01.. | 1993-01.. | 1985-02.. | 1985-01.. | 1985-01.. | 1985-01.. (one gap) | 1985-01.. | 1987-04.. | 1996-01.. | 1985-01..2020-12 |

  Every primary country covers 1997-06 .. 2024-12, so the earlier-dose calendars (s up to 103
  months before 2006-01) exist on every gate row. Controls and returns: W114's card table.
- No Yahoo file or request, no P8 file, no private-id source, no ECB API call.

## EI1 design (W114's, with the industry dose)

- **Countries:** W114's rule: the 12 DG ECFIN countries of Schmeling's Table 1; the UK has no
  Eurostat production index and its survey ends 2020-12, so the **primary has 11** (AT BE DK FI FR
  DE IE IT NL ES SE); the UK enters the no-controls cells.
- **Dose** ind(i, m) = published SA INDU of country i, month m, z-scored within country over the
  fit's rows. **Dropped months:** IE 2023-02 .. 2024-07 (the Commission restored Ireland's
  business and consumer balances for the stop by regression; INFO sheet; W114's window). Spain's
  survey stops (consumers 2024-10..2025-04; services and retail 2024-10..2026-04) did not cover
  industry, so no Spanish industry month is dropped. Filled IE months kept in shown cell 5.
- **Timing:** the survey of month m is released at the end of month m (the Commission's ESI
  release, about the 28th-30th); the outcome starts at m+1.
- **Outcome** y_k(i, m) = (1/k) x sum of French local value-weighted `Mkt` (%) over m+1 .. m+k;
  **primary k = 12**.
- **Controls (W114's, unchanged):** HICP annual rate of m-1; industrial-production growth
  100 (IP(m-2) / IP(m-14) - 1); term spread 10-year minus 3-month rate at m; trailing 12-month
  dividend yield from French's with- and without-dividend files; 3-month rate at m minus its mean
  over m-6..m-1 (euro area's for the nine euro members from 1999-01; own for DK, SE).
- **Gate rows:** dose months **2006-01 .. 2024-12** (m + 12 <= 2025-12), every variable present.
- **Fit:** pooled OLS of y on z ind, the five z controls and country dummies; **Driscoll-Kraay t
  by month, 12 lags** (`gatepower.dk_fit`); b in % a month per 1 SD (x 2 printed for the paper's
  units). Code: W114's functions (`research/lib/sentimenteu1.py`) reused, the dose swapped.
- **Joint null (#284):** 1,000 shared-phase surrogates of the industry dose
  (`paneldksize1.shared_phase`, one random phase per frequency common to all 11 countries,
  rank-remapped to each country's values, `demeaned=False`), built on the gate months, seed
  **8112** (W114's); each draw refitted exactly as the true dose.
- **Earlier-dose calendars:** ind(i, m - s), s = 25, 27, ..., 103 (40), controls at m, **on
  exactly the primary rows** (the (country, month) set of the primary fit; W114's review fix).
- **Rule (b) (DECISIONS.md 2026-12-08), kill-only,** on the cross-country means as W114 did:
  x(m) = mean over countries of the within-country z dose, y(m) = mean y_12, monthly, horizon 12,
  predicted sign -1, `sq_both` = conditions 1-4.

## Pass (all; kill-only)

1. b < 0;
2. DK t <= -2;
3. rank of t <= 2 of 41 among the earlier-dose calendars (most negative = 1);
4. #284: t below the shared-phase null's 5% quantile and |t| above its 95% |t| quantile;
5. rule (b) on the mean series does not kill.

**EI1 pass:** "kill-only pass: high industry confidence was followed by lower 12-month returns in
these 11 markets, 2006-2025"; no pick (the smallest attainable calendar p, 1/41, is far above the
bar 0.10 / 141 = 0.00071). **EI1 fail (any condition missed):** the industry indicator does not
carry W114's result in this design; no re-run on another horizon, country set, definition,
source or control set.

## Industry and consumer confidence together (required; never gating)

The two indicators come from the same survey programme and both follow the cycle, so a pass could
be W114's dose seen through a correlated series. The dry run (before any fit) prints, on the
primary rows: the pooled correlation of the within-country z industry dose with the
within-country z W114 dose (the pre-2019 consumer indicator, (Q2 + Q4 - Q7 + Q11) / 4 of the SA
consumer balances, W114's filled months dropped), and the same correlation per country. The run
prints **shown cell 4: both doses in one regression** (five controls, dummies, DK 12 lags, rows
where both exist): b and DK t of each dose. Reading fixed now: if the industry slope keeps its
sign and size with the consumer dose in, it carries information of its own; if it shrinks
toward zero while the consumer slope holds, EI1 is W114 again. Either way the gate verdict is
the five conditions above.

## Shown cells (fixed here; never gating)

1. k = 1 (DK 2 lags), 6 (6), 24 (24) on the gating years.
2. No controls (dummies kept), UK included (12 countries).
3. Dividend yield the only control, UK included.
4. Industry and W114's consumer dose in one regression (above).
5. Filled IE months kept.
6. The years before the gate, 1985-01 .. 2005-12 (rows with m + k <= 2005-12), k = 1, 6, 12, 24:
   (a) no controls, 12 countries; (b) all controls, rows where they exist (about 1999-2005).
7. Dose rebuilt from the unadjusted balances, (Q2 - Q4 + Q5) / 3 (no seasonal factors, so none
   estimated on later years).
8. Each country alone (NW t, 12 lags, constant), the count with b < 0, per-country STEP / FLAG.
9. Without 2008-01 .. 2009-12; without 2020-01 .. 2021-12.
10. Dollar returns (French's dollar block).
11. Gate rows from 2009-01 only.
12. F2: the market's own past 12-month and 1-month local return added as controls (industry
    confidence partly follows the market; W114's review check, carded here).

## Effective N and power (before any number)

- About 11 x 228 = 2,500 country-months; 19 non-overlapping 12-month windows. W114's outcome
  participation ratio was 1.44 of 11, so the effective N is again about **27 country-years**. The
  industry dose likely co-moves across countries more than the consumer dose (one European
  manufacturing cycle), so its participation ratio may be below W114's 2.31; the dry run prints it
  and `gatepower.n_eff` of the mean dose.
- The DK t is oversized in this design (W114: P(|t| >= 2) 0.28 under the joint null); the
  evidence is the joint-null percentile.
- Guess, informed by W114's result: industry and consumer confidence correlate about 0.5-0.8
  within country; the industry dose leads the cycle less than the consumer one at troughs. P(pass)
  about 30-40%; t between -5 and -1.

## Limits named in advance

- Today's vintage: seasonal factors re-estimated and country corrections back-cast (Danish 2014
  re-basing, French weights to 1990, Italian 2021-2023, Swedish 2020-2021, German 1991-2010 and
  from 2011). Not the values as published at the time. Shown cell 7 removes the seasonal part
  only.
- The same 19 years and the same cycle episodes as W114 (2008-09, 2011-12, 2020, 2022): EI1 is not
  independent evidence from W114; shown cell 4 measures the overlap.
- HICP, Eurostat IP and the euro-area 3-month rate stand in for the paper's national series, as
  in W114. The UK is absent from the primary.

## Counting

One gate (EI1, W number by the lead). **Mechanism: proposed under W114's** (survey sentiment as a
contrarian predictor of country returns): the same survey programme, the same contrarian reading,
a correlated dose and the same years. The business-cycle reading (expected returns high at
troughs) could argue for a separate mechanism; this card proposes W114's, and the lead decides.
One `note` row in `research/tries.md` for this pick and one for the gate. Count carried in
(`gate-null.md` on `main` 9397fe7b, last count section R111): **141 mechanisms, 30 tested by a
strategy, none passed; 112 gates; bar 0.10 / 141 = 0.00071**, before the summary lane recounts
W112 and W114. No count section is added to `gate-null.md`; one design row only, gate id
"W-new (lead assigns)".
