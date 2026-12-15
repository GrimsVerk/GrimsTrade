# corp-credit-1: W54 `corp-credit` fails across 21 markets (t -1.20, ranks 21 and 7 of 41)

Research run corp-credit-1, 2026-12-02 (WIDER lane, from about 13:37 UTC). Branch
`corp-credit-1` (from `main` c7c8168; `main` merged in after #255), PR #258 into `main`.
Research only: fake money, keyless public data, no change to the gym, the daily runner or the
live strategies. Train only: no return after 2025-10 and no vintage after 2025-11-30 is used.

Task (run lead): hh-credit-1 (#255) built a cross-country panel gate for household credit (W53:
kill-only pass, killed by R53). Use the same design for a different mechanism: credit to
**non-financial corporations** (corporate leverage, investment-boom overshoot; Greenwood and
Hanson 2013, Baron and Xiong 2017), with a replication fixed on the card before the gate.

**Outcome: W54 fails its gate. b -0.048% over twelve months per pp of D (-0.59% per SD of D;
SD 12.5 pp), DK t -1.20, 3,077 market-quarters; -t rank 21 of 41 earlier-dose calendars and 7 of
41 IAAFT surrogates. Dead; R54 not run.** With W53's household dose in the same regression the
corporate slope is zero (t +0.10) and the household slope is unchanged (t -2.33): what little
the corporate dose shows comes through the household channel W53 already tested (and R53 killed).

## Card, rule and design

Card [`cards/corp-credit-1.md`](cards/corp-credit-1.md), pushed before any corporate-credit
value or return was read (a75c365, 13:41 UTC). Code `lib/corpcredit1.py` (gate) and
`lib/corpcredit1_r54.py` (R54, not run), both reusing `hhcredit1` / `hhcredit1_r53` by import
(not edited); pushed before the first run (13:43 UTC; card pushed 13:41:33, the git push time is what counts). Tests `tests/test_corpcredit1.py` (4,
offline). Results [`results/corp-credit.md`](results/corp-credit.md).

- **Dose.** x(i, d) = C(i, L) - C(i, L - 12 quarters), C = BIS total credit to non-financial
  corporations, adjusted for breaks, % of GDP (P8 BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A: bank loans, bonds
  and cross-border credit). From 2016Q2 the P8 vintage of the quarter's last day (L = its
  last quarter); before, the first vintage (2016-06-06) with L = d - 3 (not as-known). D = x
  minus the cross-market mean at d.
- **Outcome, controls, statistic, nulls**: W53's exactly (French USD relative returns over the
  twelve months after d; own 12/36-month relative returns; market dummies; DK by quarter 6 lags;
  40 earlier-dose calendars k = 13..52 quarters and 40 IAAFT surrogates per market, seed 5454;
  pass needs b < 0, t <= -2 and -t among the 2 highest of 41 in both).
- **Replication R54 (fixed on the card, not run)**: JST R6 `tbus` (bank loans to business) /
  GDP, three-year change demeaned by year, R53's design, seed 5455. JST has a business-credit
  series with the same coverage as `thh` before 1978 (CHE from 1878, GBR from 1883, eleven
  others from about 1950; NLD, NOR, PRT, SWE none).

### Dry run (counts only, 13:48 UTC)

3,077 market-quarters, d 1978Q1 .. 2024Q3 (outcomes 1978-04 .. 2025-09); 714 as-known, 2,363
from the lagged first vintage. DE, IT, JP and the US enter in 1978Q1; Ireland 2005Q4, New Zealand
2002Q1 (its corporate series starts 1998Q2, eight years after its household series). The first
vintage of the US corporate series starts 1952Q1 (today's P8 series 1947Q4). SD of D 12.47 pp
(about twice W53's 6.42: financial-centre bookings and bond credit move it); pooled acf of D
lag 1 +0.935, lag 4 +0.718 (less persistent than the household dose, 0.98 / 0.86). Vintage lag
d - L over 2016Q2 .. 2025Q3: 2 quarters in 777 market-quarters, 3 in 21 (as household).

## What came out (one real run, 13:48 UTC)

| Cell (% over twelve months per pp of D; DK by quarter, 6 lags, unless named) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.048** | **-1.20** | **3,077** |
| With W53's household dose as a control: corporate D | +0.004 | +0.10 | 3,077 |
| same regression: household D | -0.245 | -2.33 | 3,077 |
| Without rows whose outcome overlaps 2008-2010 (d 2007Q1-2010Q3) | -0.014 | -0.34 | 2,762 |
| As-known rows only (d 2016Q2-2024Q3) | -0.027 | -0.60 | 714 |
| Latest-vintage dose (2025-11-30), L = d - 2 | -0.071 | -1.67 | 3,092 |
| Local-currency returns | -0.078 | -1.98 | 3,077 |
| USD excess over the US bill (not relative) | -0.061 | -1.37 | 3,077 |
| No controls | -0.031 | -0.81 | 3,077 |
| No market dummies | -0.038 | -0.99 | 3,077 |
| d 1978Q1-2000Q4 | -0.220 | -1.83 | 1,115 |
| d 2001Q1-2024Q3 | -0.005 | -0.13 | 1,962 |
| Fama-MacBeth (quarterly slope, NW 4; n = 184 quarters) | -0.126 | -1.41 | - |

- **The nulls.** Earlier-dose calendars: SD 1.34, 35% past |2|, 5/50/95% -3.44 / -1.21 /
  +0.49, extremes -3.51 / +0.58. **Far off-centre toward the predicted sign**, more than W53's
  (median -0.91): a slow wave across k, t -0.31 at k 13, past -2 from k 24 to 37 (6 to 9 years
  earlier; minimum -3.51 at k 33), back to zero at k 44 and slightly positive at k 45-51. The
  true t sits exactly on the shifted median (0.00 null SDs). IAAFT surrogates: centred (median
  +0.09), SD 1.06, 2% past 2, extremes -2.52 / +1.83; the true t is -1.22 surrogate SDs, rank 7.
- **Nothing in the shown cells reaches the bar.** Every cell except the household-control one has the predicted sign and none has
  t <= -2. The first half (1978-2000) carries the slope (-0.22% per pp, t -1.83); 2001-2024 is
  zero (t -0.13), as are the as-known rows. Local-currency returns come closest (t -1.98).
- **The household dose explains it away.** With both doses in one regression, the household
  slope keeps its W53 size (-0.245 against W53's -0.260) and the corporate slope goes to +0.004.
  The two doses co-move in the big booms (Spain, Ireland, the Nordics around 1990).

My guess (b slightly negative, t between -2 and +1, middle ranks; pass 5%) was right.

## What this says

- **Corporate credit growth does not predict a country's relative equity return** over the next
  year in this panel, beyond what household credit already did. That matches Mian, Sufi and
  Verner (2017) and Jorda, Kornejew, Schularick and Taylor (2022), who find corporate debt booms
  less harmful than household ones for growth `[memory]`. Baron and Xiong's (2017) return result
  is for total bank credit to the private sector (both sectors), which this lane does not test.
- **The shifted null is the second in a row to sit well off-centre toward the predicted sign
  for a slow BIS credit dose** (W53 median -0.91, here -1.21, with the trough at 6-9 years in
  both). A dose from 6-9 years before d "predicts" relative returns better than the current dose
  (t down to -3.5). This is post hoc and not a finding: a credit-cycle lead of that length is
  plausible (booms of 6-9 years earlier turn into busts now), but earlier-only families have
  sat off-centre before (W33, W39, W53). Had the true t been -2.5, it would have ranked
  11 of 41 here. The rule's two-family design did its job.
- **R54 was not run** (the gate failed). JST does have a business-credit series (`tbus`), so a
  replication exists if anyone ever needs one; its years are the same as R53's.

## Data access notes

- P8's robots.txt (crawl delay 1 s) and P8's robots.txt
  (crawl delay 2 s) read 2026-12-02 13:37 UTC; `/series`, P8's graph CSV, P8's vintage CSV
  allowed. curl's default User-Agent throughout.
- Requests: 1 P8 series page, 22 P8's graph CSV (1.5 s apart; only dates and counts printed
  before the card), 22 P8 vintage series pages (2.5 s apart), 84 P8's vintage CSV (21 markets x 4
  batches of up to 12 vintage dates, 2.5 s apart). All answered 200.
- **P8 vintages of the BIS corporate-credit series run 2016-06-06 .. 2026-09-14 for every
  country**, as for the household series; nothing earlier. Pre-2016Q2 doses are from the first
  vintage with a three-quarter lag (labelled not as-known on the card and here).
- All 22 P8 ids BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A (P8 copy) exist (first quarter: US 1947Q4 .. MY 2006Q1), no gaps.
- BIS statistics via P8 (attribution: Bank for International Settlements); Ken French Data
  Library; household vintages reused from hh-credit-1's cache (not re-downloaded); JST R6 (CC
  BY-NC-SA, data-long-4's cache; header and availability counts only). Raw files in the local
  cache under `corp-credit-1/` (2.8 MB); only statistics are committed.

## Family count

A new mechanism (corporate leverage / investment boom, not W51/W53's household channel; the
card says why). Base on `main` after #255: 118 / 29 / 51 (W53 and R53 both counted as gate
rows). **After W54: 119 mechanisms, 29 tested by a strategy, none passed; 52 gates, four
kill-only passes (W32, W36, W45, W53), each killed by its replication; family bar p < 0.10 /
119 = 0.00084.** (The card, written before #255 merged, gave 119 / 29 / 50 on a base of 49.)
Rows in `tries.md`: 1 `screen` (W54), 11 `robustness` (shown cells).

## Next

1. **Do not redo**: BIS credit to non-financial corporations as a cross-country return predictor
   (W54), with other windows, horizons or lags; with W51/W53 the private-credit-to-GDP doses on
   French markets are covered (household and corporate; their sum would be a mix of a dead and
   an empty dose).
2. **DEEPER (method, more urgent after this lane)**: two BIS credit doses in a row gave an
   earlier-only shifted null centred near -1 with a trough at 6-9 years. Measure, under
   simulated nulls with the real cross-country outcomes and the real dose spectra, how often
   the shifted family's median sits a full SD off zero, and whether a rank against the shifted
   median (or a shift range that skips the dose's own cycle length) keeps size and power.
3. **WIDER**: the panel design on a non-credit BIS/publisher B series with a different mechanism and
   vintages, e.g. BIS residential property prices (house-price overvaluation against rent or
   income; P8 vintages to check), with a JST replication (`hpnom`, `housing_rent_yd`); no
   house-price row in `tries.md` or `ideas.md` as of this run.
