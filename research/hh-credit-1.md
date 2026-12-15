# hh-credit-1: W53 `hh-credit` passes kill-only across 21 markets, then fails its replication on JST 1880-1977

Research run hh-credit-1, 2026-12-02 (WIDER lane, from about 13:11 UTC). Branch `hh-credit-1`
(from `main` f77aa4d; `main` merged in after #249 and #252 landed), PR #255 into `main`.
Research only: fake money, keyless public data, no change to the gym, the daily runner or the
live strategies. Train only: no return after 2025-10 and no vintage after 2025-11-30 is used.

Task (run lead): wide-32 (#249) gated W51 `card-credit` on one slow US series and it failed
(t -0.42, sign from 2008). Slow monthly US doses have a high false-pass rate and a post-2009
bias (#234, #248), so gate the household-credit mechanism across many countries instead, as
Mian, Sufi and Verner (2017) did: W53, the three-year change of household credit to GDP,
demeaned across countries by quarter.

**Outcome: W53 passed its gate (kill-only): t -2.71, rank 1 of 41 in both null families. Its
carded replication R53 on independent years (JST, outcome years 1880-1977) failed with the
wrong sign (t +0.73, rank 31 of 41). Dead, like W32, W36 and W45 before it.** The gate's own
shown cells already pointed that way: without 2008-2010 t -1.61, the as-known rows since 2016
have the opposite sign (t +3.16), and the shifted null leaned toward the predicted sign.

## Card, rule and design

Card [`cards/hh-credit-1.md`](cards/hh-credit-1.md), pushed before any credit value or return
(1aee9ca, 13:17 UTC). Code `lib/hhcredit1.py` (fetch, dose, gate; 4887414) and
`lib/hhcredit1_r53.py` (R53); tests `tests/test_hhcredit1.py` (15, offline). Results
[`results/hh-credit.md`](results/hh-credit.md) and
[`results/hh-credit-r53.md`](results/hh-credit-r53.md).

- **Dose.** x(i, d) = HH(i, L) - HH(i, L - 12 quarters), HH = BIS total credit to households and
  NPISHs, adjusted for breaks, % of GDP (P8 BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A), both from the vintage known at
  the end of decision quarter d. From 2016Q2 the P8 vintage of that day (L = its last
  quarter); before, the first vintage (2016-06-06) with L = d - 3. D = x minus the mean over the
  markets at d.
- **Outcome.** The market's French USD log return minus the mean of the other markets, summed over
  the twelve months after d. Controls: the same over the 12 and 36 months up to d; market
  dummies. OLS; Driscoll-Kraay by decision quarter, 6 lags.
- **Markets.** The 20 French international markets with credit rows plus the US (French US
  factors, Mkt-RF + RF). Malaysia has no row (returns end 2001-10, credit starts 2006) and is
  left out of both means.
- **Nulls (both gating).** 40 earlier-dose calendars, k = 13..52 quarters (all markets moved
  together), and 40 IAAFT surrogates per market (seed 5353). Pass: b < 0, t <= -2, -t among the
  2 highest of 41 in each.
- **Replication R53 (fixed on the card).** JST R6, annual: three-year change of 100 thh / gdp
  demeaned by year; outcome the local equity excess over bills of year s + 2 minus the other JST
  countries'; controls the relative excess of s + 1 and of s - 1 .. s + 1; country dummies; DK by
  year, 2 lags; outcome years 1880-1977 without jstgates1's disrupted country-years; 40 IAAFT
  surrogates per country (seed 5354).

### Dry run (counts only, 13:24 UTC)

3,114 market-quarters, d 1978Q1 .. 2024Q3 (outcomes 1978-04 .. 2025-09); 714 as-known (2016Q2
on), 2,400 from the lagged first vintage. Markets enter when credit plus three years plus the
lag exist: DE, GB, IT, JP and the US from 1978Q1, Ireland only from 2005Q4, Switzerland
2003Q3. SD of D 6.42 pp; pooled acf of D lag 1 +0.98, lag 4 +0.86 (surrogates gate, as carded).
Vintage lag d - L over 2016Q2 .. 2025Q3: 2 quarters in 777 market-quarters, 3 in 21 (the card's
pre-2016 lag of 3 is one quarter more than usual). Rows per shift fall from 2,932 (k 13) to
2,288 (k 52).

## What came out

### W53 (one real run, 13:24 UTC)

**b -0.260% over twelve months per pp of D (-1.67% per SD), DK t -2.71, 3,114 rows; -t rank 1
of 41 earlier-dose calendars and 1 of 41 IAAFT surrogates: PASS (kill-only).**

| Cell (% over twelve months per pp of D; DK by quarter, 6 lags, unless named) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.260** | **-2.71** | **3,114** |
| **Without rows whose outcome overlaps 2008-2010** (d 2007Q1-2010Q3) | -0.152 | -1.61 | 2,799 |
| As-known rows only (d 2016Q2-2024Q3) | **+0.277** | **+3.16** | 714 |
| Latest-vintage dose (2025-11-30), L = d - 2 | -0.253 | -2.70 | 3,128 |
| Local-currency returns | -0.240 | -2.71 | 3,114 |
| USD excess over the US bill (not relative) | -0.286 | -2.56 | 3,114 |
| No controls | -0.222 | -2.42 | 3,114 |
| No market dummies | -0.228 | -2.32 | 3,114 |
| d 1978Q1-2000Q4 | -0.513 | -2.09 | 1,148 |
| d 2001Q1-2024Q3 | -0.174 | -1.77 | 1,966 |
| Fama-MacBeth (quarterly slope, NW 4; n = 187 quarters) | -0.304 | -2.13 | - |

- **The nulls.** Earlier-dose calendars: SD 1.20, 18% past |2|, 5/50/95% -2.50 / -0.91 / +1.70,
  extremes -2.64 / +1.85. **Off-centre toward the predicted sign**: a slow wave across k, with
  k = 27..33 quarters (about 7-8 years, a credit-cycle length) all past -2 (min -2.64 at k 31),
  turning positive from k 45. The true t beat the most negative placebo by only 0.07. Centred on
  the shifted median it would be about -1.5 null SDs. IAAFT surrogates: centred, SD 1.00, 5%
  past 2, extremes -2.11 / +2.23; the true t ranks 1.
- **No single market or year carries it** (drop-one, shown for passes): dropping any one of the
  21 markets leaves t between -2.36 (SG) and -2.97 (JP); dropping any one calendar year leaves t
  between -2.43 and -3.18.
- **But 2008-2010 carries a large part**: without those outcome windows b falls by 40% and t to
  -1.61. And the **as-known period has the opposite sign**: 2016Q2-2024Q3, the only rows whose
  dose a reader really had and the only rows after Mian, Sufi and Verner's sample, give t +3.16
  (714 rows, about eight years of overlapping outcomes; noted only, a single short window).
- Revisions and the lag do not matter for the full sample: today's vintage with a two-quarter
  lag gives t -2.70.

### R53, replication on JST (run 13:25 UTC, after the pass, as carded)

**b +0.207% per pp (+0.61% per SD; SD 2.94 pp), DK t +0.73, 415 country-years, 13 countries,
signal years 1878-1975; -t rank 31 of 41 IAAFT surrogates (SD 1.02, 5% past 2, centred, median
-0.40): FAIL (wrong sign). W53 is dead.**

- The JST sample is thin: household credit with three-year changes and clean equity years
  before 1978 exists mostly for 1948-1975 (ten countries), plus Switzerland from 1901, the UK
  from 1883 and Sweden 1878-1936. The dose moved less (SD 2.9 pp against 6.4 pp), so R53 has
  less power than the gate. A wrong-signed t of +0.73 is still not what a real effect of the
  gate's size (-0.26% per pp, about -0.76% per SD here) would produce often: the gate's slope
  would have given t near -0.9 at R53's SE (post hoc arithmetic, not a test).
- Disclosure: the R53 code was written and its tests passed before its run, but its commit
  (a102a7a) came seconds after the run, because a lint error stopped the earlier commit; the
  committed code differs from what ran only by an unused import and a split line.

My guess (b negative, t between -2.5 and +0.5, pass 8%) was wrong about the gate (t -2.71) and
right about the idea's fate.

## What this says

- **Same pattern as W32, W36 and W45**: a kill-only pass carried by a few episodes (here the
  2008-2010 busts of the countries whose households had borrowed most), with a shifted null that
  leans toward the predicted sign, and a replication on other years that fails. The cross-country
  design gave many more rows, but the slope still rests on shared episodes: removing 2008-2010
  cuts t to -1.61.
- **gate-null-4's one-sided bias** (a US dose aligned with the post-2009 rally) was **not
  measured** here. The dose and outcome are relative across markets, so a common post-2009 move
  drops out by construction; whether a cross-country analogue (credit busts in the euro periphery
  lined up with its relative underperformance) inflates the shifted null is open. The off-centre
  shifted null (median -0.91) says the earlier-dose calendars were not neutral for this dose.
- Mian, Sufi and Verner's GDP result is not tested here; only the equity-return side, which they
  found weaker `[memory]`.

## Data access notes

- P8's robots.txt (crawl delay 1 s) and P8's robots.txt
  (crawl delay 2 s) read 2026-12-02 13:13 UTC; P8's graph CSV, P8's vintage CSV, `/series`
  allowed. curl's default User-Agent throughout.
- Requests: 2 P8 series pages, 22 P8's graph CSV (1.5 s apart; only dates and counts were
  printed before the card), 22 P8 vintage series pages (2.5 s apart), 84 P8's vintage CSV (21
  markets x 4 batches of up to 12 vintage dates, 2.5 s apart). All answered 200.
- **P8 vintages of the BIS household-credit series start 2016-06-06 for every country**; no
  earlier vintages. BIS publishes about two quarters after the quarter (777 of 798
  market-quarters), sometimes three.
- publisher B US household debt to GDP (P8 copy) (publisher B Financial Soundness Indicators) is a different, shorter series; not used.
- BIS statistics via P8 (attribution: Bank for International Settlements); JST R6 (CC BY-NC-SA,
  cached by data-long-4, nothing re-downloaded); Ken French Data Library. Raw files in the local
  cache under `hh-credit-1/` (2.9 MB); only statistics are committed.

## Family count

W53 is W51's mechanism on a wider design (as W41n under W41): two more gate rows (W53 and its
replication R53, counted as R45 was), no new mechanism. The card's pre-run 118 / 29 / 50 counted
only W53 (R53 was conditional then); corrected at review.
Base on `main` after #249: 118 / 29 / 49. **After W53: 118 mechanisms, 29 tested by a strategy,
none passed; 51 gates, four kill-only passes (W32, W36, W45, W53), each killed by its
replication; family bar p < 0.10 / 118 = 0.00085.** W52 is unused. Rows in `tries.md`: 1
`screen` (W53), 1 `screen` (R53), 10 `robustness` (shown cells).

## Next

1. **Do not redo** household credit as a return predictor across the French markets or JST
   (W51, W53, R53), with other windows, horizons or lags.
2. **DEEPER**: the off-centre shifted null (median -0.91, slow wave peaking at 7-8 years) is the
   third time an earlier-only family leaned toward a passing sign (W33, W39). A method lane could
   measure, for slow cyclic panel doses, how often the shifted family's centre sits a full SD
   off zero under simulated nulls with the real cross-country outcomes, and whether centring the
   rank on the shifted median keeps size without losing power (gate-null-4 did this for one US
   series only).
3. **WIDER**: the same panel design (BIS doses, French markets, both null families, a JST
   replication fixed on the card) fits other BIS credit series that are not household credit:
   e.g. non-financial corporate credit to GDP (BIS, if on P8), a different
   mechanism (corporate leverage, investment booms), checked for prior work first.
