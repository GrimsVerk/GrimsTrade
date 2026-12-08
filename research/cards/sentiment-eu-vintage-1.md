# Card sentiment-eu-vintage-1: does W114 hold on consumer confidence as the Commission published it at the time?

Lane `sentiment-eu-vintage-1`, 2026-12-08 UTC, branch `sentiment-eu-vintage-1` (from `main`
be966ba0 with `origin/sentiment-eu-1`, PR #461, merged in). Written and pushed **before any dose
value of this test was computed and before any dose-outcome number**. What was read before the card:
the two index pages (which releases exist), the table layout of five sample releases with every
number masked, and a few table lines of three samples that `grep` printed while finding the table
headings (no dose series built, nothing fitted). Label **W114-AP** (as published). No new gate
number: this is W114 (sentiment-eu-1) re-run on other data, kill-only robustness, like R106-AK
(money-asknown-1).

## Why

W114 passed (kill-only) with a dose rebuilt from **today's** DG ECFIN file: seasonal factors
estimated on the full sample, and level corrections the Commission back-cast later (6 of 12
countries' levels differ from the paper's Table 1). The review's unadjusted-balances check removed
the seasonal look-ahead but not the revisions. Here the dose of month m is the value the Commission
**printed in its press release of month m**: real-time seasonal adjustment, real-time sample and
weights, no later correction.

## The vintage archive (exists, open)

- **Source:** DG ECFIN's monthly Business and Consumer Survey press releases (European
  Commission, Directorate-General for Economic and Financial Affairs; re-use authorised with
  acknowledgement, Commission legal notice / CC BY 4.0). Every release has a table "Monthly survey
  of consumers (s.a.)" with each member state's seasonally adjusted balances of the consumer
  questions (Q1-Q12 in the releases from 2019; until 2018 also the confidence indicator and its four
  components) for the last 12 months, **as published that day**. The release month is the last
  column.
- **Where:** 2002-2015 from the archive index on `ec.europa.eu`
  (`/economy_finance/db_indicators/surveys/archive_publications/index_en.htm`; files
  `documents/<year>/bcsMMYY_en.pdf`, `bcs_YYYY_MM_en.pdf`, `esi_YYYY_MM_en.pdf`); 2016-01..09 in the
  same folder (`esi_2016_MM_en.pdf`, linked from neither index); 2016-10 onward from the press-release
  page on `economy-finance.ec.europa.eu` (`esi_`, `full_bcs_`, then `bcs_..._statistical_annex_`).
  Robots.txt of both hosts read 2026-12-08 (real files, no agent named, the paths used not
  disallowed). `economy-finance.ec.europa.eu` answered HTTP 429 at 2.5 s spacing, so it is fetched at
  >= 20 s with a back-off. Fetch: `research/lib/sentimentvint1_fetch.py`; cache
  `<cache>/sentiment-eu-vintage-1/2026-12-08/` with `manifest.jsonl`. Not committed.
- **Also exists, not used:** the Commission keeps whole-file vintages (`series/nace2_ecfin_YYMM/`)
  only from about 2023-07 (folders 2304 and older redirect); they add nothing for 2006-2022.
- **Months with no release in either index (dose months 2006-01 .. 2024-12):** 2017-01 (only a
  corrigendum and the flash estimate are listed) and 2021-09 .. 2022-02 (6 months): **7 of 228**.
  Any further month whose file fails to download or whose table cannot be read is listed in the
  record.

## The as-published dose (W114's definition, W114's timing)

- **dose_AP(i, m) = (Q2 + Q4 - Q7 + Q11) / 4** from the seasonally adjusted balances of country i
  in the column for month m of **the release of month m** (Q2 financial situation next 12 months,
  Q4 general economic situation next 12 months, Q7 unemployment expectations, Q11 savings next 12
  months): the pre-2019 indicator, W114's definition, in every month (the releases print the four
  questions throughout; from 2019 the printed headline indicator is the new definition, not used).
- The release of month m is published in the last days of month m, so W114's timing (dose at the
  end of m, outcome from m+1) holds unchanged.
- The parser takes the column whose header month is m. A country with ":" or no row in that
  column, or any of the four balances missing, has no dose that month.
- **Months with no vintage (primary): the row is dropped** (as W114 drops the Commission-filled
  months); no fill from today's file. W114's filled-month drops (IE 2023-02 .. 2024-07, ES
  2024-10 .. 2025-04) apply too, so the row set can only shrink against W114's.
- In the shared-phase null the missing dose months are zero-filled on the grid exactly as in W114's
  code (`s_null`), and only the rows with a true dose are fitted.

## The design (W114's, unchanged)

11 countries (AT BE DK FI FR DE IE IT NL ES SE), French local value-weighted Mkt averaged over
m+1..m+12, the five controls as known at m, country dummies, every regressor z-scored within
country, pooled OLS, Driscoll-Kraay t with 12 lags, dose months from 2006-01 with m + 12 <=
2025-12; the code is `sentimenteu1.py` with only the dose swapped. Shared-phase S null
(`paneldksize1.shared_phase`, 1,000 draws, seed 8112, `demeaned=False`), built from the
as-published dose on the gate months. Rule (b) on the cross-country means, as W114.

## Decision rule (kill-only; fixed here)

The protocol has no separate threshold for a vintage re-run; the card takes W114's own conditions
and the protocol's #284 joint-null rule (5% one-sided, kill-only). **W114-AP kills W114 if any of:**

1. b >= 0;
2. DK t > -2;
3. **#284 joint null:** the true t is not below the S null's 5% quantile (percentile of t in the
   null above 5%), or |t| is not above the null's 95% |t| quantile;
4. rule (b) on the cross-country means kills.

Otherwise: "W114 survives the as-published dose". Nothing here can pass anything; no pick (the
bar 0.10 / 141 = 0.00071 is out of reach of a 1,000-draw null anyway).

The earlier-dose calendars (W114's condition 3) are **shown, not gating**: shifts of 25-103 months
need doses from 1997, before the first release in the archive set (2005-12), so they would have to
mix vintages. Shown on a spliced dose: as published from 2006-01, today's file before.

## Shown cells (fixed here, never gating)

1. **W114's today's-vintage dose on exactly W114-AP's rows** (b, t, S-null percentile): separates
   the vintage effect from the dropped months.
2. Agreement: per-country correlation and mean gap of dose_AP with W114's dose on common months;
   mean absolute revision.
3. Pre-2019: the confidence indicator as printed in the release (headline) against the rebuilt
   dose_AP (agreement only, rounding expected).
4. Missing months filled with the second print (the column for m in the release of m+1).
5. Dose months 2006-01 .. 2018-12 only (the years when the four-question indicator was the
   headline people saw).
6. Earlier-dose calendars (above): rank of t of 41, median, 5% quantile.
7. Each country alone (W114's cell 8), count with b < 0.

## Effective N and expectations

The same rows as W114 less at most about 7-10 months x 11 countries; effective N about 27
country-years (W114's participation ratio). If the Commission's revisions are mostly level shifts
and small seasonal changes (W114's review: adjusted and unadjusted doses correlate 0.97-1.00), the
as-published dose should correlate above 0.9 with today's within country, and the guess is that
W114 survives (P about 0.8). A kill would mean W114's pass rested on revised data.

## Counting

No gate row, no new mechanism, no change to the bar (a robustness re-run of W114, as R106-AK was of
R106; protocol has no rule asking for a gate row). One `note` row in `research/tries.md` for the
result. Counts carried in unchanged.
