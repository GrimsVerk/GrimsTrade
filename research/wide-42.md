# Wide 42: W69 `debt-breadth` (share of countries with public debt high against their own past as a world bond-minus-bill dose)

Research run wide-42, 2026-12-02 (WIDER lane, from about 22:30 UTC). Branch `wide-42` (from
`main` 001b934 plus `wide-41` for `research/lib/wide41.py`), PR #300 into `main`. Research only:
fake money, cached keyless data (JST R6, new downloads 0 bytes), no change to the gym, the daily
runner or the live strategies.

Card [`cards/wide-42.md`](cards/wide-42.md) pushed before any value of the dose or the outcome
(9c0abd6); code `research/lib/wide42.py` and ten offline tests `tests/test_wide42.py` pushed
before the first run (0e0169d).

Prior work the card's table left out (added after the run, from review; the card is unchanged):
`auction-concession`, W4 `coupon-dose` (wide-4) and W9 `dealer-backlog` (wide-5) tested US
Treasury-supply **flows** (auction concessions, net coupon and principal payments, dealer
take-up) on TLT over days. W69's dose is the **debt stock** against its own past, across 16
countries, over years; those records do not cover it, and the count (new mechanism) stands.

## Step 1. Dry run (2026-12-02 22:35 UTC; counts, screen, acf, echoes, regime lines; no b or t)

Disclosed: the dry run (counts only, no b or t) ran about a minute before the code push
(0e0169d, committed 22:36:11 UTC); the committed code reproduces it. The one real run came after the push.

- 46 gate rows: dose years 1880-1909 (30) and 1919-1934 (16). 9-16 countries with a flag per
  gate year. Bridged years used: 0.
- B on 1880-1934: mean 0.516, SD 0.180, **lag-1 acf 0.89 (>= 0.8): by the acf rule the IAAFT
  family gates together with the outcome-forward shifted calendars.** |end - start| / SD 1.08;
  mean on pre-war rows 0.503, interwar 0.673. Shifted placebos keep 35-44 rows (the true fit 46).
- Echo rho_k = corr(B(t), B(t+k)): +0.69 to +0.77 for k 3-10, falling to about 0 at k 15-17 and
  -0.5 to -0.68 for k 24-42. The small-k placebos partly repeat the real pairing (a persistent
  dose); that makes a high rank harder, not easier (kill-only: conservative). Written down before
  the real run.
- Smoothing screen (unbridged `debtgdp`): `smoothed` before 1950 in ESP (1871-1913), GBR, JPN,
  NOR, USA (1914-1949); shown cell 9 drops these five. Many post-1950 series are smoothed or
  stale (DEU `stale` in three periods: annual debt ratios with repeated values). Table in
  [`results/debt-breadth.md`](results/debt-breadth.md).
- Regime line (`gatenull6.dry_run_line`, cut 2009): **n/a** (no gate row after 1938).
- **Warning (descriptive, cut 1914, 12 rows a side): FLAG (easy side).** B is 1.11 SD higher
  after 1914 and the outcome 1.27 SD higher, so the pre-war / interwar level shift alone favours
  the predicted sign b > 0 (the card expected the step). Written down before the real run: a
  positive gate t must be read against shown cells 5 (rolling 30-year past), 7a and 7b (each era
  alone), and the IAAFT family (which gates here) is the null for a slow wave lining up with a
  slow outcome.

## Step 2. Result (one real run, 2026-12-02 22:37 UTC): fails on the IAAFT rank. Dead; R69 not run.

**b +0.101 log points a year per unit of B (+1.82% a year per SD of 0.180), NW t +5.87, 46 rows
(predicted b > 0); rank of t 1 of 41 outcome-forward earlier-dose calendars and 3 of 41 IAAFT
surrogates (both gating by the acf rule, acf1 0.89). Fails the IAAFT rank (<= 2 needed).**
Shown: rank 5 of 41 phase surrogates. Kill-only, so the fail closes the idea. R69 not run (W69
did not pass): no dose year after 1934 was fitted; the forward placebos' outcomes reach 1980 and
rho_k read B to 1976 (carded).

| Cell (log points a year per unit of B) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+0.101** | **+5.87** | **46** |
| 1. With the mean term spread (ltrate - stir) of t+1 | +0.087 | +3.75 | 46 |
| 2. No controls | +0.063 | +3.58 | 48 |
| 3. One-year outcome Y(t+2) (NW 2) | +0.128 | +4.89 | 48 |
| 4. Dose: breadth of the 5-year change of debtgdp | +0.043 | +2.58 | 41 |
| 5. Dose: flag against the past 30 observed years only | +0.087 | +5.35 | 46 |
| 6. Dose: the 9 countries with debtgdp from 1870 only | +0.068 | +6.05 | 46 |
| 7a. Pre-war dose years 1880-1909 | +0.074 | +3.39 | 30 |
| 7b. Interwar dose years 1919-1934 | +0.006 | +0.30 | 16 |
| 8. With world inflation of t+1 | +0.107 | +6.30 | 46 |
| 9. Without the five pre-1950 screen-smoothed countries | +0.045 | +1.97 | 45 |

Nulls (t): shifted SD 2.60, 48% past |2|, median -1.51, 5/95% -6.58/+0.87, extremes -7.61
(k 22) / +1.31 (k 4); IAAFT SD 3.95, 62% past |2|, median -0.52, 5/95% -5.95/+5.79, extremes
-9.58/+7.93; phase SD 4.64, 68%, extremes -9.21/+11.06. Channel check (dose years 1880-1934):
corr of B(t) with the mean term spread of t+1 **+0.62**.

**Reading (no rule).** The sign is the predicted one and every shown cell is positive, but the
Newey-West t means little here: for a dose with lag-1 acf 0.89 on 46 overlapping annual rows,
IAAFT surrogates (same spectrum, random timing) pass |t| = 2 in 62% of draws and two of 40 beat
+5.87. What the gate measured is that one slow wave of debt breadth lined up with one slow wave
of bond-over-bill returns; by the surrogates that alignment happens by chance in about 3 of 41
draws (p about 0.07, resolved only to 1/41, standard error near 0.04), short of the card's 2 of 41 and far from the family bar (0.0008). The
shifted null's strong negative lean (median -1.51, t -4.3 to -7.6 for k 12-23) is the same
wave seen through the echo: rho_k is -0.30 to -0.68 at k 21-35 and +0.7 at k 3-10, so forward
placebos mirror or repeat the real pairing; the true t's rank 1 there says little. The dry run's
1914 regime flag (B and the outcome both higher after 1914) favoured b > 0; the pre-war rows
alone still give +3.39 (30 rows, a slow wave of their own), the interwar rows +0.30. Dropping the
five countries the screen flags as smoothed before 1950 halves the slope (t +1.97).
corr(B, term spread of t+1) is +0.62 and the slope with the spread is t +3.75; both pair two
persistent series on the same rows, so on this null they show neither the channel nor
information beyond the price. None of this
changes the verdict: a carded kill-only gate that misses a gating rank is dead.

**Count after this run** (W69 a new mechanism: the supply of government duration and sovereign
risk as a premium on bonds over bills; no earlier fiscal gate): on `main` after W66 (#291) plus
W68 (#295), **127 mechanisms, 29 tested by a strategy, none passed; 66 gates, four kill-only
passes (W32, W36, W45, W53), each killed by its replication; family bar p < 0.10 / 127 =
0.00079.** W67 is unused.

Do not redo: the share of JST countries whose public debt to GDP (level, 5-year change, expanding
or 30-year past) is in the top tercile of its own past, as a world government-bond-minus-bill
dose at one- to three-year horizons on 1880-1938, with other thresholds, controls or country
sets. R69 is closed: on a failed kill-only gate it would be a post hoc look at the same idea.
Any post-war test is a new idea with its own card, scored after this result (Unseen 0, Not
killed 0), counted under W69's mechanism, and it must disclose W69's numbers and that outcome
years 1952-1980 already entered W69's forward placebos.

## Limits

- JST `debtgdp` is today's reconstruction (central-government debt over reconstructed GDP), not
  a vintage; "as-known" means a past-only percentile and a one-year publication lag.
- 46 overlapping annual rows and a dose with acf1 0.89: perhaps four or five independent swings.
  The gate could only kill, and its decisive number is a surrogate rank, not the NW t.
- The outcome-forward calendars use outcome years to 1980 (across WWII); with a persistent dose
  they echo or mirror the real pairing (rho_k up to +0.77 and down to -0.68), so that family was
  weak here; the IAAFT family (gating by the acf rule) decided.
- Card slip: `cards/wide-42.md` (line 175) says no number on 1950-2020 is computed if W69
  fails; its own shifted family reaches outcome year 1980 (and rho_k reads B to 1976), as the
  card's placebo section says. No dose year after 1934 was fitted.
- The outcome market set grows: 12-13 markets in outcome years 1882-1899, 16 in 1900-1913
  (AUS, CHE, ESP join), 13-16 in 1921-1938; an equal-weight world mean over a changing set.
- Equal-weight world bond-minus-bill returns mix countries with very different debt histories;
  no duration adjustment (JST bond maturities differ by country and era).
- Several debt series are flagged smoothed or stale by the screen (GBR, JPN, NOR, USA 1914-1949;
  ESP 1871-1913; DEU stale in three periods); without the pre-1950 smoothed five the slope halves.

## Follow-ups (not run)

- DEEPER (methods): size of NW t and of the IAAFT and outcome-forward ranks for very persistent
  annual doses (acf1 0.85-0.95, 40-50 overlapping rows, one era step) on JST-like nulls: does
  "both families" keep its size, and what power does a W69-like effect have? W69's IAAFT null
  (SD 3.95) says the NW t alone is useless there.
- WIDER: country-level fiscal premium: each country's government bond minus bill return on its
  own debt-to-GDP percentile, demeaned by year (a panel: the relative, not the world, form, so
  outside this record's Do-not-redo line, which covers the world breadth dose). Same mechanism,
  counted under W69, carded after seeing W69 (Unseen 0, Not killed 0) with W69's result
  disclosed; no outcome of it changes W69's verdict.
