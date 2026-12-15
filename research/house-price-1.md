# house-price-1: W55 `house-price` fails across 21 markets (t -1.37, ranks 5 and 5 of 41)

Research run house-price-1, 2026-12-02 (WIDER lane, from about 14:00 UTC). Branch
`house-price-1` (from `main` eae698c; `main` merged in after #259), PR #261 into `main`.
Research only: fake money, keyless public data, no change to the gym, the daily runner or the
live strategies. Train only: no return after 2025-10 and no vintage after 2025-11-30 is used.

Task (run lead): hh-credit-1 (#255) and corp-credit-1 (#258) built a cross-country panel gate
for BIS credit doses. Use the same design for a different mechanism, house-price overvaluation:
the three-year change of BIS real residential property prices, demeaned by quarter, b < 0, with
a JST replication fixed on the card before the gate.

**Outcome: W55 fails its gate. b -0.060% over twelve months per pp of D (-0.77% per SD of D;
SD 12.7 pp), DK t -1.37, 2,500 market-quarters; -t rank 5 of 41 earlier-dose calendars and 5
of 41 IAAFT surrogates. Dead; R55 not run.** The sign is the predicted one in 10 of the 11 shown
house-price slopes, but only two reach t -2 (the 2001-2024 half, t -2.01, and the non-relative USD excess,
t -2.32), the as-known rows say nothing (t -0.23), and the household-credit dose does not
explain it away (t -1.34 with W53's dose in the regression).

## Card, rule and design

Card [`cards/house-price-1.md`](cards/house-price-1.md), pushed before any house-price value or
return was read (ca948cd, 14:12 UTC). Code `lib/houseprice1.py` (fetch, dose, gate, R55),
reusing `hhcredit1`, `hhcredit1_r53` and `corpcredit1` by import (none edited); pushed before
the first run (14:14 UTC). Tests `tests/test_houseprice1.py` (4, offline). Results
[`results/house-price.md`](results/house-price.md).

- **Dose.** x(i, d) = 100 [ln P(i, L) - ln P(i, L - 12 quarters)], P = BIS residential property
  prices, real (CPI-deflated), Index 2010=100 (P8 BIS real residential property prices, BIS key Q.<cc>.R.628), both quarters from
  the vintage known at the end of decision quarter d. From 2014Q2 the P8 vintage of that day
  (L = its last quarter); before, the first vintage (2014-06-08) with L = d - 3 (not as-known).
  D = x minus the cross-market mean at d. Log growth, because index levels with a 2010 base are
  not comparable across countries.
- **Outcome, controls, statistic, nulls**: W53's exactly (French USD relative log returns over the
  twelve months after d; own 12/36-month relative returns; market dummies; DK by quarter, 6
  lags; 40 earlier-dose calendars k = 13..52 quarters and 40 IAAFT surrogates per market, seed
  5555; pass needs b < 0, t <= -2 and -t among the 2 highest of 41 in both).
- **Markets**: W53's 20 French markets plus the US; Malaysia left out as in W53/W54.
- **Replication R55 (fixed on the card, not run)**: JST R6 real house prices `hpnom / cpi`,
  three-year log change demeaned by year, R53's design, seed 5556, outcome years 1880-1977
  (about 840 country-years, twice R53's; DNK, SWE, AUS, NOR, BEL, FRA from the 1870s-1880s).
  Shown with it: the change of `housing_rent_yd` (price-to-rent).
- **New shown column**: rho_k = corr(D(i, d), D(i, d - k)) on the rows kept for shift k
  (gate-null-5's echo diagnostic), beside each shifted placebo.

### Dry run (counts only, 14:19 UTC)

2,500 market-quarters, d 1978Q1 .. 2024Q3 (outcomes 1978-04 .. 2025-09); 882 as-known, 1,618
from the lagged first vintage. **The first P8 vintage holds much shorter histories than
today's P8 series**: today every market but HK, AT, SG (and MY) starts by 1971, but the
2014-06-08 vintage starts AU 2003Q3, DE 2003Q1, BE, FI and IE 2005Q1, FR 1996Q1, ES and NL 1995,
IT 1990, NO 1992, HK 1993, DK 1971 (rows only from 1991Q4: its early French returns), NZ 1979;
only CA, CH, GB, JP and the US have rows before 1989. So before 2001 the gate has 660 rows
from fourteen markets, most of which enter only in the 1990s. SD of D 12.70 pp; pooled acf of D lag 1 +0.963, lag 4 +0.757.
Vintage lag d - L over 2014Q2 .. 2025Q3: 1 quarter in 242 market-quarters, 2 in 690, 3 in 28,
4 in 1, 0 in 5 (the card's three-quarter lag before 2014 is conservative).

## What came out (one real run, 14:19 UTC)

| Cell (% over twelve months per pp of D; DK by quarter, 6 lags, unless named) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.060** | **-1.37** | **2,500** |
| With W53's household dose as a control: house-price D | -0.060 | -1.34 | 2,356 |
| same regression: household D | -0.107 | -1.31 | 2,356 |
| Without rows whose outcome overlaps 2008-2010 (d 2007Q1-2010Q3) | -0.082 | -1.77 | 2,207 |
| As-known rows only (d 2014Q2-2024Q3) | -0.017 | -0.23 | 882 |
| Latest-vintage dose (2025-11-30, full histories), L = d - 2 | -0.052 | -1.81 | 3,537 |
| Local-currency returns | -0.080 | -1.88 | 2,500 |
| USD excess over the US bill (not relative) | -0.094 | -2.32 | 2,500 |
| No controls | -0.057 | -1.32 | 2,500 |
| No market dummies | -0.037 | -0.93 | 2,500 |
| d 1978Q1-2000Q4 | -0.034 | -0.29 | 660 |
| d 2001Q1-2024Q3 | -0.078 | -2.01 | 1,840 |
| Fama-MacBeth (quarterly slope, NW 4; n = 180 quarters) | +0.031 | +0.46 | - |

- **The nulls.** Earlier-dose calendars: **narrow** (SD 0.55, none past |2|), 5/50/95% -1.41 /
  -0.74 / +0.49, extremes -1.58 / +0.55; leaning toward the predicted sign, with troughs at
  k 31-33 (about 8 years) and k 48-50 (12 years). The true t is -1.12 shifted SDs from the
  shifted median, rank 5. IAAFT surrogates: SD 1.18, 8% past 2, median +0.32, extremes -1.87 /
  +2.78; the true t is -1.43 surrogate SDs from their median, rank 5.
- **Echo diagnostic (new, not gating).** rho_k falls from +0.19 (k 13) through 0 (k 18) to
  -0.14 (k 24-30) and back toward -0.06 (k 41-52). t_k moves *with* rho_k (corr +0.62; post hoc reading, not carded): the
  positively correlated short shifts give positive t, the weakly anti-correlated longer ones
  negative t. An echo of the true (negative) t would give the opposite pattern (t_k about rho_k
  t_0, a negative correlation). So the lean is not an echo, as gate-null-5 found for W53 and
  W54; a dose from 6-12 years earlier that is mildly anti-correlated with today's dose (a boom
  then, a bust now) lines up with low relative returns about as well as today's dose.
- **Household credit does not carry it.** With both doses, the house-price slope is unchanged
  (-0.060, t -1.34). On these 2,356 rows (mostly after 2000, where both doses exist) W53's
  household slope is -0.107, t -1.31, against -0.260, t -2.71 on W53's own rows.
- **Where it is**: entirely after 2000 (2001-2024 t -2.01; 1978-2000 t -0.29 on 660 rows),
  not in the as-known rows 2014-2024 (t -0.23), and not in 2008-2010 (dropping those windows
  makes it slightly stronger, t -1.77). The Fama-MacBeth slope has the wrong sign (+0.031,
  t +0.46): equal-weighted quarterly cross-sections show nothing; the pooled slope may lean on a
  few large-dose market-quarters (conjecture, not checked).
- **Today's vintage** with full histories (3,537 rows) gives t -1.81; it is not as-known and not
  the gate, and below -2 anyway.

My guess (b negative, t between -2.5 and +0.5, middle-to-high ranks; pass 10%) was right on
sign and t; ranks were higher than "middle". "If it passes, the household-control cell halves
it" was moot: it does not move it.

## What this says

- **Real house-price growth does not predict a country's relative equity return** over the next
  year in this panel at the gate's bar. The sign is the predicted one almost everywhere (10 of
  11 shown slopes; Fama-MacBeth is the exception), so the mechanism is not refuted in the strong sense; the effect, if any, is small
  (-0.8% per SD over a year) and cannot be told from placebo calendars (rank 5 in both
  families). It is also not absorbed by the household-credit effect W53 picked up (t -1.34 with it).
- **The data cut the pre-2001 sample.** The 2014 vintage gives rows for only five markets before 1989;
  the cell with today's full histories is stronger (t -1.81) but carries 2014-2025 revisions and
  back-filled histories that a reader in the 1980s did not have. The card's rule was the
  as-known one; this is not a reason to re-gate.
- **The non-relative USD excess cell reaches t -2.32** (not a gate), the relative gate does not: part of
  the slope is the dollar and global market (a common move the relative design removes).
- **R55 was not run** (the gate failed). JST holds about 840 country-years for it, more than
  R53 had, so a replication exists if the mechanism is ever re-opened on new years.

## Data access notes

- P8's robots.txt (crawl delay 1 s) and P8's robots.txt
  (crawl delay 2 s) read 2026-12-02 14:08 UTC; `/series`, P8's graph CSV, P8's vintage CSV
  allowed. curl's default User-Agent throughout.
- Requests: 1 P8 series page, 22 P8's graph CSV (1.5 s apart; only dates and counts printed
  before the card), 22 P8 vintage series pages (2.5 s apart), 84 P8's vintage CSV (21 markets x 4
  batches of up to 12 vintage dates, 2.5 s apart). All answered 200.
- **P8 vintages of the BIS real residential property price series run 2014-06-08 ..
  2026-10-29 (BE, HK, IE: 2026-11-26) for every country**; nothing earlier. P8 ids
  BIS real residential property prices, BIS key Q.<cc>.R.628 (P8 copy) exist for all 22 markets (first quarter IT 1947Q1 .. SG 1998Q1; last 2026Q2,
  JP 2025Q4), no gaps. The nominal series is BIS nominal residential property prices, BIS key Q.<cc>.N.628 (P8 copy) (not used).
- BIS statistics via P8 (attribution: Bank for International Settlements); Ken French Data
  Library; household vintages reused from hh-credit-1's cache (not re-downloaded); JST R6 (CC
  BY-NC-SA, data-long-4's cache; header and availability counts only). Raw files in the local
  cache under `house-price-1/` (3.6 MB); only statistics are committed.

## Family count

A new mechanism (house-price overvaluation: an asset price, not a credit quantity; its own
literature; the household-control cell shows it is not W53's channel). Base on `main` after
#258 and #259: 119 / 29 / 52. **After W55: 120 mechanisms, 29 tested by a strategy, none
passed; 53 gates, four kill-only passes (W32, W36, W45, W53), each killed by its replication;
family bar p < 0.10 / 120 = 0.00083.** Rows in `tries.md`: 1 `screen` (W55), 11 `robustness`
(shown cells).

## Next

1. **Do not redo**: BIS real residential property-price growth as a cross-country return
   predictor (W55), with other windows, horizons, lags or today's vintage.
2. **WIDER**: a housing *valuation level* (price-to-rent or price-to-income gaps, as Borio and
   Lowe) rather than growth. Keyless quarterly sources are the obstacle: publisher A's API serves
   scripts a Cloudflare challenge (next-steps 9a), and JST's `housing_rent_yd` is annual. A lane
   should first check whether P8 carries any publisher A or BIS price-to-rent series with
   vintages.
3. **DEEPER**: gate-null-5 asked whether the shifted lean is an echo; W55 adds a third slow BIS
   panel dose whose lean is not an echo (corr(t_k, rho_k) +0.62, the anti-echo sign). Pooling
   W53, W54 and W55, a method lane could test whether the 6-12-year "boom then, bust now"
   alignment in the 21-market outcome panel is one shared set of episodes (2008-2012 euro
   periphery, 1990s Nordics and Japan) by dropping those market-years from all three shifted
   families; descriptive only, no verdict can change.

Review note (2026-12-02): the size bound is the firmer reason the lean is not an echo: with
|rho_k| <= 0.19 pooled, an echo of the true slope is at most about 0.2 t-units and of the wrong
sign for the leaning shifts; within-market rho_k at the leaning k is -0.11 to -0.24 (pooled
-0.06 to -0.14), still small. The corr(t_k, rho_k) reading and "boom then, bust now" are post hoc.
