# Wide 38: W65 `fincycle-sync` (Kuramoto synchronisation of national credit-to-GDP cycles) fails, t +1.13

Research run wide-38, 2026-12-02 (WIDER lane, from about 20:16 UTC). Branch `wide-38` (from
`main` fd06794), PR #286 into `main`. Research only: fake money, cached keyless data, no change to
the gym, the daily runner or the live strategies. Train only: JST R6 ends in 2020.

Task (run lead): wide-36's follow-up 1 (`research/wide-36.md`, #278). W62 found nothing in the
synchronisation of national **business** cycles; does the synchronisation of **financial** cycles
(credit to GDP, Borio's medium-term cycle) predict the world premium of equities over government
bonds?

## Step 1. Prior work and score

No gate in `ideas.md`, `tries.md`, `gate-null.md`, `SUMMARY.md` or `next-steps.md` measured the
synchronisation of credit or house-price cycles. How W65 differs from the dead credit and house
gates: **W53-W56** put each country's own credit or house-price change, **demeaned across markets
by quarter**, against its return relative to its peers; that demeaning removes exactly the world
common component. W65 is one **world** series measuring how **aligned** the countries' credit
cycles are, whatever their level, against the **world** equity-minus-bond return, with the world
credit-cycle level (W53/W54's analogue on the aggregate) as a control. **W62** used the same
order-parameter machinery on output (2-10-year cycles) and world equity over bills; W65 uses the
medium-term credit cycle and equity minus government bonds (the crisis hedge). Table on the card.

Score 4 (cause 1, dose 2, post 1, power 0, unseen 1, not killed 0, F2 cost -1), below the usual
pick line: the alignment-as-premium mechanism died on output (W62) and credit levels died on the
panel (W53-W56). Gated because the lead asked. Power is the main risk: a medium-term dose over 66
annual rows holds few independent swings, so the gate is kill-only. Only the premium reading
(b > 0) is gated; the crash-warning reading (synchronised booms foretell a global crisis, b < 0)
fails F1 by wide-36's precedent and is shown only.

## Step 2. Card, code, data

Card [`cards/wide-38.md`](cards/wide-38.md) pushed before any value was read (513acd5, 20:22
UTC); code `research/lib/wide38.py` (reuses `wide36.py`'s phase, order parameter, outcome and fit
functions unchanged) and five offline tests `tests/test_wide38.py` pushed before the first run
(31a6d17). Before the card only presence counts of the JST columns were printed; they fixed the
country sets. One dry run (counts, screen, acf, regime line), then one real run.

- **Data:** JST R6 (cached by data-long-4; no new download, no new host): `tloans`, `gdp`,
  `hpnom`, `cpi`, `rgdpmad`, `eq_tr`, `bond_tr`, `bill_rate`, `eq_dp`, `crisisJST`. New downloads
  this run: 0 bytes.
- **Dose:** for 12 countries with credit to GDP from 1880 or earlier (AUS, CAN, CHE, DEU, DNK,
  FIN, GBR, ITA, JPN, NOR, SWE, USA; gaps of at most 6 years bridged linearly), L = ln(tloans /
  gdp); d = L(t) - L(t-5) (passes 8-20-year periods, zero at 5 years); x = d minus its mean over
  the past ten years; phase theta = atan2(-v / sv, x / sx) with v = x(t) - x(t-1) and SDs over
  t-14..t (`wide36.phase`, causal); D(t) = |mean of exp(i theta)| over the 12. Credit and GDP of
  year t are used from mid t+1, so the outcome is year **t+2**. Bridged years (AUS 1946-47, DEU
  1921-23 and 1941-45, JPN 1945, NOR 1940-45) are interpolated towards the next observed year (at
  latest 1948). They enter D only for dose years 1952-1977 and were all known by mid-1949, so the
  gate and every placebo row are as-known. R65 (not run) would have used DEU's 1924 value in dose
  years 1921-1923 (look-ahead). The card's gap list missed JPN 1945 (GDP; noted here, card
  unchanged).
- **Outcome:** equal-weight mean over the 16 JST markets of ln(1 + eq_tr) - ln(1 + bond_tr)
  (local equity minus local government bonds), jst-gates-1's drop list, at least 8 markets.
- **Controls:** last year's outcome, world real GDP growth of t, the world credit-cycle level
  cbar(t) (mean x), the mean dividend yield. NW 2 lags. Dose years 1952-2017 (66 rows; 1952 so
  the k = 42 placebo exists; JPN credit ends 2017).
- **Nulls (both gating):** 40 earlier-dose calendars k = 3..42 years; 40 IAAFT surrogates of D
  1910-2017 (seed 3865); 40 phase surrogates shown.

**Smoothing screen** (`smoothscreen1` on annual credit-to-GDP levels, gaps bridged, four
periods): **8 of 12 countries `smoothed` in 1950-2017** (CAN, DEU, DNK, FIN, GBR, ITA, SWE, USA;
mostly 1985-2017, acf1 of the log change +0.40 to +0.76). Credit to GDP is a stock over a flow and
the post-1985 credit booms were long, so much of that persistence is real; either way, a smoothed
series' phase lags. Table in [`results/fincycle-sync.md`](results/fincycle-sync.md).

**Dry run:** D defined 1910-2017 (contiguous); 66 gate rows; 15-16 markets per outcome year; 22
replication outcome years; D mean 0.49 (random-phase floor for 12 countries 0.26), SD 0.19, lag-1
acf 0.65 (less persistent than feared); |end - start| / SD 0.43. **Regime line
(`gatenull6.dry_run_line`): n/a** (55 rows before 2009, 11 from it; needs 24 a side).

## Step 3. Result: fails

**b +0.117 log points per unit of D (+2.2% a year per SD of 0.19), NW t +1.13 (predicted b > 0);
rank of t 5 of 41 earlier-dose calendars and 7 of 41 IAAFT surrogates (both gating; phase 9 of
41). Fails t >= 2 and both ranks. Dead; R65 not run.** Regime line n/a.

| Cell (log points per unit of D) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+0.117** | **+1.13** | **66** |
| No controls | +0.000 | +0.00 | 66 |
| Without the world credit-level control | +0.092 | +0.91 | 66 |
| Outcome: world equity excess over bills | +0.131 | +1.16 | 66 |
| Outcome year t+1 (half a year of look-ahead) | +0.089 | +0.91 | 66 |
| House-price synchronisation (10 countries) | -0.146 | -1.55 | 66 |
| 8 countries without credit gaps | +0.011 | +0.11 | 66 |
| Crash-reading dose: Re of the order parameter (alignment at the peak) | -0.178 | -1.66 | 66 |
| Two-sided 8-20-year band-pass Hilbert phases (look-ahead, NOT as-known) | +0.060 | +0.51 | 66 |
| Dose years 1952-1984 | -0.009 | -0.07 | 33 |
| Dose years 1985-2017 | +0.055 | +0.24 | 33 |
| Without outcome years 2008-2010 | +0.121 | +1.24 | 63 |
| Without the 8 screen-smoothed countries (4 left) | +0.145 | +1.41 | 66 |

Nulls (t): shifted SD 1.05, 2% past |2|, median -0.35, 5/95% -1.60/+1.43, extremes -1.94/+2.67
(k 16; k 6 +1.74); IAAFT SD 1.17, 15% past |2|, median -0.07, 5/95% -2.07/+2.05; phase SD 1.13,
5%. Feedback: D(t) on the world outcome of t, t +1.22, and of t-1, t +1.83 (synchronisation runs
a little higher after years when equities beat bonds). corr(D, world growth) -0.01, corr(D, world
credit level) +0.11. Channel check (dose years 1910-2015): corr of D(t) with the number of the 12
countries with a JST systemic crisis starting in t+1..t+3 is **+0.03**; for the peak-alignment
Re it is +0.30.

**Reading (no rule).** Nothing to keep. The sign is the predicted one, but the t of +1.13 sits at
rank 5 and 7 of 41, where four earlier-dose calendars (highest k 16, t +2.67) and six IAAFT
draws go past it; without controls b is exactly zero, so what t there is comes from the
controls, and the review's post hoc split says which one: the dividend-yield control alone gives
t +0.95, all controls except it t -0.01, and corr(D, dp) is -0.36, so the t comes from the
dividend-yield control. The halves are both near zero (-0.07, +0.24); the 8 countries without
credit gaps give t +0.11 (a different country set, not a look-ahead test: the gate itself is
as-known), and the 40 rows with no bridged input (dose years 1978-2017) give t +0.10 (post hoc,
review); the
look-ahead band-pass phase, which a real-time reader could not have, is not better (t +0.51).
House-price synchronisation leans the other way (t -1.55). The channel check is the clearest
result: phase-agnostic alignment of credit cycles does not foretell clusters of banking crises
(corr +0.03), while alignment at the boom phase does (+0.30); that is the Schularick-Taylor
level effect (many credit booms at once), not synchronisation, and the level reading's shown
cell (t -1.66, the crash sign) is the F1-failing forecast this card did not gate. With W62, the
synchronisation of national cycles (output or credit, phase-agnostic) as a world premium is
closed at the power 66-69 annual rows give.

**Count after this run** (lead's call: W65 is counted under W62's mechanism, a second dose of
synchronisation as a world premium, as W63 under W60): on `main` after W64 (#282), **126
mechanisms, 29 tested by a strategy, none passed; 63 gates, four kill-only passes (W32, W36, W45,
W53), each killed by its replication; family bar p < 0.10 / 126 = 0.0008.**

Do not redo: synchronisation (order parameter, phase-agnostic) of JST credit-to-GDP or real
house-price cycles as a world equity-over-bond or equity-over-bill premium dose at one- or
two-year horizons, with other windows, filters or country sets.

## Follow-ups (not run)

- WIDER: the **world credit-boom breadth** as its own crash-warning card, if F1 is ever settled
  for it: share of JST countries whose credit-to-GDP gap is in the top tercile of its own history
  (Schularick-Taylor's level effect, many booms at once), against world bank-equity or
  equity-minus-bond returns over 1-3 years, gated on 1880-1938 with 1950-2017 as replication.
  This run's channel check (corr +0.30 with crisis clusters, Re cell t -1.66) is a post hoc
  pointer, so the card must be written before any new number; `credit-boom-leverage`
  (survey-8, parked) is the closest record and its F1 dispute must be resolved first.
- DEEPER: why the screen flags 8 of 12 credit-to-GDP series as smoothed after 1985: compare the
  JST `tloans` / `gdp` annual series with BIS quarterly credit to GDP (cached by hh-credit-1 and
  corp-credit-1) country by country, to see whether the persistence is real (long booms) or from
  annual interpolation in the JST credit sources; it matters for any later JST credit gate and
  for R53's interpretation.
