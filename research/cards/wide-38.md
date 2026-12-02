# wide-38 card: W65 `fincycle-sync`, phase synchronisation of national financial cycles (Kuramoto order parameter of credit-to-GDP cycles) as a world equity-over-bond premium dose

Lane `wide-38` (WIDER, cross-field), written 2026-12-02 (UTC) **before any value of the tested
data was read** (card pushed first; the commit time is in git). From wide-36's follow-up 1
(`research/wide-36.md`, #278): the synchronisation of **financial** cycles, not business cycles
(W62 `cycle-sync`, GDP phases, is dead).

Gate id **W65**, replication **R65**. `main`'s `gate-null.md` ends at W62; open PRs #281
(`infl-memory-xc-1`) and #282 (`wide-37`) use W63 and W64; no origin branch uses W65 (searched
2026-12-02 20:20 UTC). If another lane lands a W65 first, the merging lead may renumber; the card
keeps this id.

## What was seen before this card (disclosed)

- JST R6 (`JSTdatasetR6.xlsx`, cached by data-long-4; CC BY-NC-SA 4.0; Jorda, Schularick and
  Taylor 2017). Earlier lanes read from it: equity, bill and bond returns (insure-1870-1,
  jst-autocorr-1/2, jst-gates-1, whose W39 showed a bond outcome; insure-jstbonds-1), `thh`/`gdp`
  (hh-credit-1's R53: the level of household credit, panel), `rgdpmad` (wide-36). `hpnom` was
  named on house-price-1's card (R55 not run). **No run computed a cycle phase or a
  synchronisation measure of `tloans`/`gdp` or `hpnom`/`cpi`.** Total loans `tloans` against
  equity minus bonds on the world aggregate: never read.
- For this card: **presence counts only** (first and last year, gap years; no value printed) of
  `tloans`, `gdp`, `hpnom`, `bond_tr`, `eq_tr`, `cpi` (scratch script, counts only). They fix the
  country sets and the sample below:
  - `tloans` / `gdp` from 1880 or earlier to 2017 or later, gaps of at most 6 years: AUS (gap
    1946-47), CAN, CHE, DEU (1921-23, 1941-45), DNK, FIN, GBR (from 1880), ITA, JPN (1874/1875 to
    **2017**), NOR (GDP gap 1940-45), SWE, USA (from 1880): **12 countries**. Left out: BEL
    (from 1885, gap 1941-49), ESP, FRA, NLD (from 1900), PRT (gap 1904-19), IRL (from 1932).
    Without any gap: CAN, CHE, DNK, FIN, GBR, ITA, SWE, USA (8).
  - `hpnom` from 1905 or earlier, gaps of at most 6 years: AUS, BEL (gap 1914-18), CHE, DNK, FIN
    (from 1905), FRA, NLD, NOR, SWE, USA (10). ESP, ITA, PRT start 1970-1988; DEU misses
    1939-61; GBR 1939-45 (7 years); CAN and JPN have gaps.
  - `bond_tr` and `eq_tr`: the same 16 markets (no CAN, no IRL), most from 1870-1900.
- PR #278 (wide-36): W62 failed (t -0.21); its order-parameter code `research/lib/wide36.py` is
  reused unchanged (`phase`, `order_parameter`, `analytic_phase`, `world_mean`, `fit`).

## Prior work, and how this differs

Searched `ideas.md`, `tries.md`, `gate-null.md`, `SUMMARY.md`, `next-steps.md` on 2026-12-02 for
financial cycle, Borio, synchron*, Kuramoto, credit-to-GDP, tloans, hpnom, bond_tr:

| Record | What it measured | Status | How W65 differs |
|---|---|---|---|
| W62 `cycle-sync` (wide-36) | order parameter of **GDP growth-cycle** phases (2-10-year cycles), world equity over bills | dead (t -0.21) | state variable: credit to GDP, the medium-term (8-20-year) financial cycle (Borio 2014), not output; risk: joint banking crises, not joint recessions; outcome: equity **minus government bonds** (bonds are the crisis hedge) |
| W53 `hh-credit`, W54 `corp-credit` (BIS credit/GDP, 21 markets) | each country's **own** three-year credit change, **demeaned across markets by quarter**, against its return relative to peers | dead (W53 killed by R53, W54 t -1.20) | those doses remove exactly the world common component and ask whether a country's own boom hurts its own relative return. W65 is one **world** series that measures how **aligned** the countries' credit cycles are, whatever their level; the world mean credit-cycle level (the W53/W54 analogue on the world aggregate) is a **control** |
| W55 `house-price`, W56 `house-value` | own real house-price growth or price-to-income gap, demeaned across markets | dead | as above; house-price synchronisation is a shown cell only |
| `credit-boom-leverage` (survey-8, parked) | the level of a credit boom (Davis-Taylor, Baron-Xiong) | parked, F1 contested | level and sign of the boom, not alignment |
| `absorption-ratio`, breadth records | co-movement of asset **prices** | dead / F2 | not a price |

## Score (ideas.md convention: wide-10 columns, wide-11 F-filters; before any number)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 1 | 2 | 1 | 0 | 1 | 0 | -1 | **4** | 1% |

- **F1** pass (b): a risk premium (compensation for correlated crisis risk), earned on public
  data. The crash-warning reading (synchronised credit **booms** foretell a global crisis, so
  bonds beat equities next year, b < 0 here) is a forecast of a fall from public data; by
  wide-36's precedent it fails F1 and is **not gated**; its natural dose (alignment at the
  boom phase, Re of the order parameter) is shown only.
- **F2** with controls: credit to GDP moves with the business cycle (the GDP denominator) and
  with asset prices (collateral); controls: last year's outcome, world GDP growth, the world
  credit-cycle level, the mean dividend yield.
- **Cause 1**: one signed channel (below). **Dose 2**: continuous, known at a fixed date.
  **Post-sample 1**: no source tested financial-cycle synchronisation against returns (Jorda,
  Schularick, Taylor and Ward 2019 describe rising synchronisation; they do not predict returns
  with it). **Power 0**: 66 annual rows; a medium-term cycle gives perhaps 4-7 independent
  swings of the dose in the gate sample: **power from few cycles is the main risk, and the gate
  is kill-only**. **Unseen 1**: no run computed credit-cycle phases. **Not killed 0**: the
  alignment-as-diversification-premium mechanism died on output (W62), and credit and house
  levels died on the panel (W53-W56); only the combination is new.
- Score 4, below the usual pick line; gated because the run lead asked for it (as wide-11 gated
  C3 at 3).

## Hypothesis and sign (fixed before any number)

**Mechanism (premium reading).** Financial cycles (credit and property prices, 8-20 years; Borio
2014; Drehmann, Borio and Tsatsaronis 2012) end in banking crises; when countries' credit cycles
move in phase, those crises come together (Schularick and Taylor 2012; Jorda, Schularick and
Taylor 2011, global credit and crisis risk; Bordo and Landon-Lane 2010 on global crises), so the
crisis risk a world equity holder bears cannot be diversified across countries. Government bonds
are the crisis hedge. A world investor therefore demands a higher premium of equities over
government bonds after years of high financial-cycle synchronisation. Sources `[memory]`:
Schularick and Taylor (AER 2012); Jorda, Schularick and Taylor (IMF ER 2011; "Macrofinancial
history", NBER Macro Annual 2017); Jorda, Schularick, Taylor and Ward (IMF ER 2019, "Global
financial cycles and risk premiums"); Borio (JBF 2014); Pollet and Wilson (JFE 2010) for the
correlation-premium link.

**Predicted sign: b > 0** (higher order parameter in year t, higher world equity-minus-bond log
return in year t+2; equivalently, lower world bond-minus-equity return). Ranks are taken on t
(the most positive t ranks 1).

## Data

- JST R6 (cached; no new download, no new host): `tloans`, `gdp`, `hpnom`, `cpi`, `rgdpmad`,
  `eq_tr`, `bond_tr`, `bill_rate`, `eq_dp`, `crisisJST`.
- **Smoothing screen** (`research/lib/smoothscreen1.py`, annual, kind `price`) on each of the 12
  countries' ln(`tloans`/`gdp`) levels in four periods: 1881-1913, 1914-1949, 1950-1984,
  1985-2017; classes and flags reported before the gate's number. Credit to GDP is a ratio of a
  stock to a flow and is persistent by nature, so `smoothed` flags are expected and partly real.
  Treatment fixed now: the gate uses all 12; a shown cell drops the countries the screen classes
  `smoothed` in 1950-1984 or 1985-2017.

## Rule (frozen)

- **Countries (dose):** the 12 above. Fixed set, so the noise floor does not move with N (random
  phases: E[r] about sqrt(pi / (4 x 12)) = 0.256).
- **Level:** L(i, t) = ln(tloans(i, t) / gdp(i, t)); gap years (at most 6) filled by linear
  interpolation of L between the last year before and the first year after (stated limitation:
  the phase around the two wars is rough).
- **Medium-term change:** d(i, t) = L(i, t) - L(i, t-5). (Gain 2 |sin(5 pi / P)|: about 1.4-2.0
  for periods P of 8-20 years, zero at 5 and 2.5 years, 1.0 at 30 years.)
- **Cycle (one-sided):** x(i, t) = d(i, t) - mean of d(i, t-10 .. t-1) (removes secular credit
  deepening).
- **Phase (causal phase plane, `wide36.phase`, window 15):** v(i, t) = x(i, t) - x(i, t-1);
  sx, sv = sample SDs (ddof 1) over t-14 .. t; theta(i, t) = atan2(-v / sv, x / sx).
- **Dose:** D(t) = r(t) = | mean over the 12 countries of exp(i theta(i, t)) |. Each dose year
  needs L from t-30, so D is defined for t = 1910 .. 2017 (JPN credit ends 2017).
- **As known:** credit and GDP of year t are used from mid t+1 (JST values are later revisions;
  no vintages exist, a stated limitation). The first full calendar year after that is **t+2**.
- **Outcome:** e(i, s) = ln(1 + eq_tr(i, s)) - ln(1 + bond_tr(i, s)) (local-currency equity
  minus local government bonds); Y(s) = equal-weight mean of e(i, s) over the markets with both
  values that `jstgates1.dropped` does not drop (war, closure, hyperinflation, interpolated
  years); Y(s) missing with fewer than 8 markets. Row for dose year t: y = Y(t+2).
- **Controls** (all known at the start of t+2): c1 = Y(t+1); gbar(t) = mean over the 12 of the
  log growth of `rgdpmad` at t; cbar(t) = mean over the 12 of x(i, t) (the world credit-cycle
  level, so the dose must be alignment, not the boom itself); dp = mean `eq_dp` at t+1 over the
  markets with a value. Constant.
- **Rows (gate):** dose years t = **1952 .. 2017** (outcome years 1954-2019), every input
  defined (66 rows if all are). 1952, not 1950: the earliest placebo dose, D(1952 - 42), must
  exist.
- **Statistic:** OLS of y on D, c1, gbar, cbar, dp, constant; t of b with Newey-West (Bartlett)
  2 lags (`gatepower.dk_fit`, period = year). b in log points per unit of D.

## Placebo nulls (both gating)

- **Shifted family:** D_k(t) = D(t-k), k = 3 .. 42 (40, earlier doses only: credit answers
  wealth, gate-null step 1); same rows, controls and function. Every placebo dose exists
  (1952 - 42 = 1910).
- **Surrogate family:** 40 IAAFT surrogates of the full D series 1910-2017,
  `gatenull2.surrogate_doses(D, "iaaft", 40, seed 3865)`, gating (the dose is slow and
  persistent); 40 phase surrogates (same seed) shown.

## Gate (pass only if all hold)

1. b > 0.
2. t >= 2.
3. t ranks among the 2 highest of 41 in the shifted family **and** among the 2 highest of 41
   IAAFT surrogates.

**Kill-only** (gate-null step 7): 66 annual rows on a medium-term dose hold perhaps 4-7
independent swings; the smallest p a rank shows is 1/41 = 0.024, far above the family bar
(0.10 / 126 = 0.0008). The replication is the guard.

**Why post-war is the gate and pre-war the replication:** (1) as-known: credit and GDP
statistics were published within about a year only after the war; (2) data quality: early GDP
and credit are reconstructed (the screen says how much); (3) the pre-war span has only about 22
usable outcome years.

**Replication R65, fixed now, run only if the gate passes:** the same rule on dose years
t = **1910 .. 1936** (outcome years 1912-1938; 1914-1918 drop out through the drop list and the
8-market floor), against the same 40 IAAFT surrogates (shifts would need doses before 1910).
Pass: b > 0, t >= 2, t among the 2 highest of 41.

## Shown, not gating (each one statistic, no rank)

1. No controls; without cbar.
2. Outcome: world equity excess over bills (W62's outcome).
3. Outcome year t+1 instead of t+2 (half a year of look-ahead).
4. House-price synchronisation: the same rule on ln(hpnom / cpi) over the 10 countries above
   (defined from 1935), gate rows.
5. The 8 countries without credit gaps only.
6. Crash-reading dose: Re of the order parameter, mean of cos theta (alignment at the cycle
   peak; under the crash reading b < 0).
7. Look-ahead reference (NOT as-known): two-sided analytic-signal phases of each country's
   annual change of L over 1881-2017, FFT band-passed to periods 8-20 years
   (`wide36.analytic_phase`), order parameter of those phases.
8. Halves: dose years 1952-1984 and 1985-2017; without outcome years 2008-2010.
9. Without the countries the screen classes `smoothed` in 1950-2017.
10. Feedback: D(t) on Y(t) and Y(t-1).
11. Channel check (descriptive): correlation of D(t) with the number of the 12 countries with a
    JST systemic crisis starting (`crisisJST` = 1) in t+1 .. t+3, dose years 1910-2015.
12. The nulls' widths; D's lag-1 acf, mean, SD; corr with cbar and gbar; mean r against the
    random-phase floor; `gatenull6.dry_run_line` (DECISIONS.md 2026-12-02; with annual rows it
    is expected to be n/a: about 11 rows from 2009).

## Power and my guess (written before any number)

t is about sqrt(R^2 x 66): R^2 6% gives 2.0. With a dose of perhaps 4-7 independent swings, one
episode can carry the whole t, in either direction: the synchronised credit booms before 2008
(and the late 1980s) were followed by equities falling below bonds, which pushes b **negative**
(the crash reading, not the premium). Rising synchronisation since the 1980s against the long
bond bull market (bonds beat equities more often after 2000) could also lean b negative.
**Guess: t between -2 and +1, a lean to negative; pass 1%.**

## Tries

One `note` row for the score; one `screen` row for W65 in `tries.md`; R65 a `screen` row only if
run. Count: W65 is a new mechanism (financial-cycle synchronisation as a correlated
crisis-risk premium); a lead who counts it under W62's mechanism may do so (the family bar
moves by one either way).
