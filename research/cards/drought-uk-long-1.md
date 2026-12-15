# Card drought-uk-long-1: harvest-damaging rainfall in England and Wales and the consol excess return, 1767-1961 (re-test of `drought-inflation`, W32; step 1)

Lane `drought-uk-long-1` (2026-12-15, UTC). **Written and pushed before any number of this test is
computed**, and before the rainfall file is fetched. Step 1 only: this card, the dose's own
properties and dose-only power by simulation (`research/lib/powercalib1.design_power` through the
helpers of `research/lib/shortrateuklong1.py`), synthetic outcomes only. **No consol return, no
short rate and no statistic involving the outcome is read or computed at step 1**; the Bank of
England workbook is not opened (the outcome's coverage is taken from `xtsmom-uk-long-1`'s recorded
splice table: consol yield and cash rate present in every month 1753-08 .. 2015-06). Step 2 runs
only after the lead's go.

Known before the card: `longdata-hunt-1` (#596, rank 1: analytic power 0.84 / 0.79 at pooled IR
0.30 on 195 years, z / c 3.40); W32's card (`cards/parked-gates-1.md`) and recorded result (TLT on
-PDSI, t -3.71, rank 1, kill-only pass) and R32's (`cards/parked-gates-1b.md`; 10-year yield
1962-2002, t -0.19, rank 21: W32 dead); `power-floor-1`'s R1 lower readings at pooled IR 0.30
(W32 0.6%, R32 0.5%); the HadUKP download and terms pages (read again today, quoted below). No
value of the rainfall series, of any consol yield or of any short rate has been looked at by this
lane.

**Counting.** A **re-test of `drought-inflation`** (W32) under the re-test rule (DECISIONS
2026-12-09, as amended by R1): +1 gate in N whatever it finds if step 2 runs, no new mechanism; a
pass is only a kill-only pass and needs its own replication on untouched data. **The sign is
translated (below): the dose is excess rainfall, not drought.** Whether that is still W32's
mechanism or a new claim is the lead's call (`longdata-hunt-1` flagged it); this card treats it as
W32's mechanism (weather that cuts the harvest raises food prices; long bonds fall as that
inflation arrives) with the English weather that did the cutting. No gate id is reserved; step 2
needs one from the lead. Counts on `main` at the branch point (871268db): 150 mechanisms, 30
tested, 132 gates, ten kill-only passes; bar p < 0.10 / 150 = 0.000667, one-sided z 3.209. Step 2
uses the bar on `main` on the day it runs.

## Mechanism

A bad English harvest raised grain prices and the price level; in the gold-standard and
war-finance eras it also turned the trade balance, drained bullion from the Bank of England and
raised short rates (the 1847 crisis is the textbook case: Dornbusch and Frenkel, "The Gold
Standard and the Bank of England in the Crisis of 1847", NBER WP 1039, 1984 `[search]`). Both
push consol prices down relative to bills. If the market did not price the harvest news fully
when the weather was seen, consols earn less over bills in the months after harvest-damaging
weather. This is W32's channel (crop weather -> food inflation -> long bonds fall), moved from US
drought and TLT to English weather and consols.

## The sign (F1): wet, not dry, hurt the English harvest

- Martinez-Gonzalez, "Did Climate Change Influence English Agricultural Development?
  (1645-1740)", EHES Working Paper 75, 2015, p. 3 (pdf): "The first and second generations of
  agrarian historians identified excess water in summer and frost in spring, not drought, as the
  main threats to crops" (citing Jones 1965 and Bowden 1967). His own wheat-output regressions
  (p. 13): "more volcanic aerosols and summer rainfall generate worse crops".
- Solomou and Wu, "Weather effects on European agricultural output, 1850-1913", European Review
  of Economic History 3(3), 1999 (Cambridge DAE WP 9915, p. 6 (pdf), Britain, annual temperature
  and rainfall): "The worst combination of weather effects on production was high rainfall and
  low temperatures."
- Brunt ("Nature or Nurture?", JEH 2004; "Weather shocks and English wheat yields, 1690-1871",
  EEH 2015): weather explains a large share of English wheat yields; the seasonal signs were not
  read (full texts refused automated reading).
- The `longdata-hunt-1` review said the same: in England wet, cool summers cut wheat yields more
  than droughts.

**So the dose is signed WET: D > 0 means more rain than normal; the predicted slope of the
consol excess return on D is NEGATIVE** (one-sided). W32's literal sign (drought hurts) is the
opposite here; testing the dry sign would contradict the English evidence. This is decided now,
before any number, and is not changed after.

**A long shot**, and said so: W32 died at R32; by about 1800 English prices had become far less
harvest-sensitive (Campbell and O Grada, JEH 2011 `[search]`) and grain imports grew, freely after
1846; consol yields in 1767-1961 were moved mostly by war finance, conversions and the monetary
regime; an annual harvest shock gives at most one or two informative months a year; the early
rainfall series rests on few gauges. My prior that a real effect of pooled IR 0.30 exists here:
low (under 10%).

## Data

- **Dose: Met Office HadUKP, England and Wales precipitation (HadEWP), monthly totals (mm), from
  1766-01.** Route: `https://www.metoffice.gov.uk/hadobs/hadukp/data/monthly/HadEWP_monthly_totals.txt`
  (the download page's own link), one small named file, fetched once after this card, saved under
  `<cache_root>/drought-uk-long-1/hadukp/` with a sha256 manifest. **Never committed.**
  - robots.txt of `www.metoffice.gov.uk` (read 2026-12-15, saved with sha256 in the lane scratch):
    `User-agent: *` disallows `/public/data/`, `/lib/` and other paths, not `/hadobs/`; no AI
    agent is named (`proximic` alone is barred from all). The older `hadleyserver` host's data
    paths are disallowed and are not used.
  - Terms (`/hadobs/hadukp/terms_and_conditions.html`, read 2026-12-15, page "Last updated:
    11/1/2022"): "HadUKP data are freely available for use under Open Government License.
    However, please acknowledge the source if the data are used in any report or product."
    Citation asked: Alexander, L.V. and Jones, P.D. (2001) Updated precipitation series for the
    U.K. and discussion of recent extremes. Atmospheric Science Letters
    doi:10.1006/asle.2001.0025; source www.metoffice.gov.uk/hadobs. Open; cited in the record.
  - The download page: "EWP monthly values start in 1766"; "the last 6 months' values are subject
    to change as a result of quality control" (irrelevant before 1962).
  - As known: the monthly totals were compiled later from gauge records kept at the time; the
    weather itself was seen by everyone as it happened. Month m's rain is treated as known at the
    end of month m + 1 (W32's skip of the release month).
- **Outcome (step 2 only): consols and the short rate from the Bank of England's "A millennium of
  macroeconomic data" v3.1** (`<cache_root>/insure-1709-1/boe/millennium.xlsx`; free to download;
  the Bank's website terms allow personal or internal non-commercial use; reuse or republication
  needs permission; open in our sense, CoS ruling 2026-12-09; no series republished). The consol
  yield (M10 spliced, corrected for Goschen) and the prime short-term paper rate (M9 spliced; Bank
  Rate where missing), built exactly as `cards/xtsmom-uk-long-1.md` does.

## Construction (all as known)

- R6(m) = the sum of HadEWP monthly totals over months m-5 .. m.
- **Dose D(m) = (R6(m) - mu_c) / sd_c**, where c is m's calendar month and mu_c, sd_c are the
  mean and SD of R6 over all dose months of calendar month c in 1767-01 .. 1961-10 (a fixed
  climatology over the untouched leg; rainfall does not answer prices, and W32's PDSI is likewise
  standardised on a fixed calibration span). Positive = wetter.
  Why six months: PDSI is a moisture balance with months of memory; a 6-month rainfall
  standardisation is its nearest rainfall-only analogue and spans one growing or harvest season.
  The 3- and 12-month versions are shown, never selectable.
- **Horizon (W32's): the next quarter after the skip month, months m+2 .. m+4.** Written in its
  non-overlapping monthly form (the tradable portfolio R1's IR is about): for outcome month t,
  **Dq(t) = mean of D(t-4), D(t-3), D(t-2)**, the position held in month t from the three dose
  months whose windows contain t.
- **Outcome (step 2):** y(t) = r_B(t) / s_B(t-2), the consol monthly excess log return
  r_B(t) = ln(y(t-1) / y(t) + y(t-1) / 1200) - ln(1 + c(t-1) / 1200) (perpetuity priced from its
  yield; c the cash rate, % a year), in units of its as-known volatility s_B(t-2) = SD of r_B over
  months t-37 .. t-2 (at least 24 present).
- **Rows (untouched leg): outcome months 1767-05 .. 1961-12** (dose months 1767-01 .. 1961-10;
  every dose and outcome month inside 1767-1961). 2,336 rows if nothing is missing.

## The untouched leg

1767-1961. W32 used 2002-2025 (US) and R32 1962-2002 (US); by the lead's ruling (2026-12-15,
years our own gates have seen are seen whatever the market or sign), those years are cut even
though no own gate used UK data. Checked again for this card (2026-12-15): no gate in
`research/gate-null.md` used English rainfall or UK consols with any weather dose (weather-1 and
weather-2 used US degree days and forecasts on UNG; W29 global temperature on SPY; W19 ENSO on
DBC); searches found harvest-weather studies on English yields and prices (Brunt 2004, 2015;
Solomou and Wu 1999; Martinez-Gonzalez 2015) and the 1847 harvest-crisis narrative, but no study
that lines rainfall up with consol returns or yields in any span `[search]`.

## Statistic (step 2) and its null

- OLS y(t) = a + b Dq(t) + e over the rows; **t of b by Newey-West (Bartlett, 12 lags)**, as the
  sibling long monthly cards (persistent dose). Predicted **b < 0**, one-sided. No controls: F2
  passes outright (rainfall does not follow prices), as on W32's card.
- Judged against the **largest** of: z at the bar on the day; the design's own simulated null
  critical value (at least 100,000 draws, the larger over the three noise cells below); the
  real-null critical value at gate time (100,000 stationary block-bootstrap resamples of the
  outcome months, mean block 12, dose fixed).
- Shown at step 2 (descriptive, never deciding): W32's literal overlapping form (3-month return on
  D(m), Newey-West 3 lags); the 3- and 12-month doses; outcome months to 1846-06 (before the Corn
  Law repeal) and after; the whole span 1767-2015 (includes years W32 / R32 saw).

## Power (step 1, dose only)

- R1: pooled per-year IR of the tradable portfolio the statistic implies (here one series: the
  position Dq(t) at unit SD times the outcome). Two readings, both simulated with
  `shortrateuklong1.guard_power`: (i) mean t shift / sqrt(years); (ii) the direct annualised
  Sharpe of the implied position. The plant is scaled so each reading equals 0.15 / 0.30 / 0.50.
- Noise cells (as `cards/short-rate-uk-long-1.md`): Gaussian; Student-t(4); slow20 (a fifth of
  the noise variance in a slow AR(1) with annual autocorrelation 0.5). Power = share of 2,000
  draws with t at or above the design's own simulated null critical value (100,000 null draws per
  cell; never below z). Seeds fixed; at most 3 processes.
- **Guard figure = the LOWEST power at pooled IR 0.30 over the three cells and both readings, on
  the untouched leg (outcome months 1767-05 .. 1961-12).** Shown beside it (never deciding): IR
  0.15 and 0.50; the analytic figure; the 3- and 12-month doses; the whole span 1767-2015.
- **Earlier best** on the same yardstick: `power-floor-1`'s R1 lower readings at pooled IR 0.30,
  W32 0.6% and R32 0.5%; twice the best is 1.2%.

## Step-1 stop rule

**STOP at step 1 if the guard figure is below 0.70** (or below twice the earlier best, 1.2%). No
outcome is read either way at step 1. If the guard figure is at least 0.70, the record says GO
for step 2 and the lane stops there: the lead decides whether step 2 runs and reserves the gate id.

## Risks (fixed before numbers)

- The sign could be wrong for a monthly dose: wet weather in winter may help (soil moisture) while
  wet summers hurt; the 6-month window mixes them. Not tuned after any number.
- Early HadEWP (before 1873) rests on few gauges (Gregory, Jones and Wigley 1991): a noisier dose,
  so lower true power than a clean dose would have.
- Consol callability and conversions (1888 Goschen), the averaged consol sources and the
  1914-08 .. 1914-12 closure, as in `xtsmom-uk-long-1`.
- Harvest sensitivity of prices fell after about 1800 and imports grew after 1846: an effect, if
  any, may sit in the first decades only.
- My guess before any number: the guard figure lands near the sibling designs' (persistent dose,
  about 195 years): mean-t reading 0.75-0.85 on independent noise, the slow20 direct-Sharpe
  reading well below 0.70, so a STOP is likelier than a GO.
