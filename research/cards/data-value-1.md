# Card data-value-1: which class of data we lack would buy the most power at our bars?

Lane `data-value-1` (2026-12-07, UTC; methods / meta lane, arithmetic and one small simulation
check; desktop cache not read). **Card written and pushed before any number of this lane is
computed.** No strategy, no gate, no backtest, no download, no price read; **no verdict or count
change, nothing adopted.** Generic only: data classes, not sources, vendors or prices (a separate
lane surveys paid data).

Known before the card (from the records, no new number): power-map-1 (#150; the bar in IR terms
depends on years, not on bars or bets; k = 1.08; cross-market correlation of trend difference
series 0.26; plausible trend-variant edge over `tsmom12` at most +0.10; costs 10-30 bps a round
trip for coins); xs-century-1 (#170; a long-short style book on a century of US portfolios: IR
+0.31, z 2.75); tally-4 (#383; annual IR of a gate's implied position as the yardstick; the eleven
failed equity panels rule out a common IR of about 0.26 or more at 95%); panel-power-1 (#348; the
adopted panel rule is underpowered at partial R^2 1%, IR about 0.14 a market); survey-6 (published
effects kept a median 8% of the paper Sharpe live, after fees).

## Question

Owner priority 2026-12-07: results stay undecidable because there is too little data. For each
**class** of data the project does not have, how much statistical power would it buy at our two
bars, and which class would let us **decide** (pass or cleanly refute) an edge of a plausible size,
rather than only add cleaner negatives?

## The two bars (counted on main `efbb679`)

- **Pick bar** (`research/register/BAR.md`): z >= **4.72** one-sided (N = 539 effectively
  independent trials, DSR 0.95). A card on other data uses this z with its own SE.
- **Mechanism bar** (`research/gate-null.md`): one-sided p < 0.10 / 135 = **0.00074**, i.e.
  z >= Phi^-1(1 - 0.10 / 135) (about 3.2; computed by the script). Counts on main: 135
  mechanisms, 96 gates.

## Formula (fixed)

Yardstick: the annual information ratio (IR) of the rule's implied position (tally-4's yardstick;
for a self-financing long-short book this is its Sharpe against zero, for an overlay its alpha
over the class benchmark or `tsmom12`, power-map-1's alpha form M2).

1. **Width.** A rule applied to N instruments, each stream with annual IR s, average pairwise
   correlation rho of the per-instrument strategy streams (equal weights, equal risk):
   N_eff = N / (1 + (N - 1) rho), IR_p = s sqrt(N_eff). N_eff never exceeds 1 / rho: past a few
   multiples of 1 / rho, more instruments add almost nothing.
2. **Years.** t = IR_p sqrt(Y) / k, with k = 1.08 (power-map-1's median ratio of a 52-week block
   bootstrap SE to the iid formula; sensitivity k = 1.27, its p75).
3. **Chance to pass** at bar z*: P = Phi(IR_p sqrt(Y) / k - z*).
4. **Minimum detectable edge** at 80% power: MDE80 = (z* + 0.8416) k / sqrt(Y) (portfolio IR),
   and per instrument MDE80 / sqrt(N_eff). Also at 50% power (= z* k / sqrt(Y)).
5. **What a null rules out.** If the true IR is 0, the one-sided 95% upper bound on IR is
   UB95 = 1.645 k / sqrt(Y).
6. **Pooling two samples of the same rule** (US + international; two eras): z_pool^2 =
   z_a^2 + z_b^2 (1 - rho_ab^2), rho_ab the correlation of the two samples' strategy returns
   over their overlap (an approximation; independent samples: rho_ab = 0).
7. **Costs, many bets.** A rule making b non-overlapping bets a day per instrument, fully
   invested, in a market with daily return SD sigma_d (bps) and a round-trip cost c (bps) per bet:
   the cost drag in annual IR units is drag = c b sqrt(252) / sigma_d; for one short bet a day of
   horizon h (fraction of the session) it is c sqrt(252) / (sigma_d sqrt(h)). Net per-instrument
   IR = gross IR - drag. Equivalent statement: the net daily alpha needed for an IR is
   IR sigma_d / sqrt(252) whatever b is, while the daily cost is b c. More bets add power only if
   the per-bet edge outruns c.

## Edge sizes (plausible true IR, fixed)

Published = the literature's portfolio IR (gross of trading costs unless stated). Haircut for
publication bias and decay: **top of the plausible range = 0.5 x published** (McLean and Pontiff
2016: anomaly returns 26% lower out of sample and 58% lower after publication; Harvey, Liu and Zhu
2016: t of 3 or more needed, implying large haircuts at t near 2-4); **low = 0.1 x published**
(survey-6: a median 8% kept live after fees). Sensitivity: 0.74 x published (only the statistical
bias part, McLean and Pontiff's 26%; for a known effect tested in a truly new era). Then
**minus a cost drag** (IR units): 0.05 for low-turnover monthly cross-sectional books
(Novy-Marx and Velikov 2016: low-turnover anomalies largely survive costs), 0.25 for high-turnover
composites, formula 7 for intraday. Chance to pass is reported at the top and at the low end.

## Classes and inputs (fixed; Y = years the class would give, N, rho with its source)

| Row | Class: test | Y | N | rho (source) | Published IR (source) | Cost drag |
|---|---|---:|---:|---|---|---|
| A1 | US individual stocks with delistings 1926-2025: one new cross-sectional signal, long-short | 99 | 4,000 | 0.02 single-stock market-residual correlation (assumed; range 0.01-0.05; raw large-stock correlation about 0.2-0.4, Pollet and Wilson 2010) | 0.5 (median predictor's in-sample long-short Sharpe, about 0.5-0.6 from t near 3.5-4 over 40-50 years, Chen and Zimmermann 2022) | 0.05 |
| A2 | A1 plus US stocks 1866-1925 (pooled, rho_ab 0) | 99 + 60 | 4,000 / 300 | 0.02 | 0.5 (pre-1926 factor premia of similar size, Baltussen, Van Vliet and Van Vliet 2023) | 0.05 |
| B1 | International individual stocks about 1990-2025: the same signal, ex-US alone | 35 | 4 regions | 0.3 across regions' factor returns (assumed; range 0.2-0.5; power-map-1 measured 0.26 for cross-market trend differences) | 0.5 per region (Jacobs and Mueller 2020; Jensen, Kelly and Pedersen 2023: similar replication rates abroad) | 0.05 |
| B2 | A1 and B1 pooled (rho_ab 0.3) | 99 / 35 | | | | |
| C1 | Broad futures 1985-2025 (60 markets, daily, true roll returns): a trend variant's edge over plain trend, pooled | 40 | 60 | 0.15 difference-series correlation (assumed for a mixed universe; 0.26 measured on stock markets, power-map-1) | 0.2 per market (so the top is power-map-1's plausible +0.10) | 0 (in the difference) |
| C2 | Broad futures: cross-asset carry book as alpha over trend | 40 | 1 book | (inside the published book) | 1.0 (diversified carry across asset classes, Koijen, Moskowitz, Pedersen and Vrugt 2018) | 0.05 |
| D1 | Century-long multi-asset indices, monthly, 1900-2025 (about 60 country-asset series): trend variant over `tsmom12`, pooled | 125 | 60 | 0.26 (measured, power-map-1) | 0.2 per series | 0 |
| D2 | Century-long multi-asset indices: cross-asset style book (value, momentum, carry across 5 asset classes), long-short | 125 | 5 classes | 0.1 across asset-class books (assumed; Asness, Moskowitz and Pedersen 2013 report low cross-class correlation of same-style books) | 0.4 per asset class (Baltussen, Swinkels and Van Vliet 2021, global factor premiums 1800-2016) | 0.05 |
| E1 | Options / implied volatility, about 1996-2025: index variance-premium book as alpha over the stock book | 30 | 1 | - | 0.6 (short index variance, gross; Carr and Wu 2009 document the premium; crash losses cut it) | 0.10 |
| E2 | Options: cross-sectional single-stock option book | 30 | 1 book | (inside the published book) | 1.0 (Goyal and Saretto 2009, before option spreads) | 0.25 |
| F1 | Intraday bars, broad futures about 1990-2025: one half-hour bet a day per market (intraday momentum type), pooled | 35 | 60 | 0.2 (assumed; equity indices high, across classes low) | 1.0 per market (Gao, Han, Li and Zhou 2018, about 1 on the US index; Baltussen, Da, Lammers and Martens 2021 across futures) | formula 7: sigma_d 100, c 1 (range 0.5-2), h 1/13 |
| F2 | Intraday bars / ticks, US single stocks about 1995-2025: 13 half-hour bets a day, cross-sectional | 30 | 1,000 | 0.02 | per-bet gross Sharpe from 1-3 bps on a half-hour (Heston, Korajczyk and Sadka 2010), shown as the gross IR needed | formula 7: sigma_d 180, c 8 (range 5-20), b 13 |
| G1 | Crypto ticks / order book about 2018-2025: taker rule, hourly bets on 10 coins | 8 | 10 | 0.6 (assumed raw coin correlation; range 0.5-0.8) | unknown (only the gross IR needed is shown) | formula 7: sigma_d 420 (power-map-1's 4.2%), c 20 (range 10-30), b 24 |
| H1 | Fundamentals / estimates, US 1963-2025: one fundamental signal, long-short | 62 | 4,000 | 0.02 | 0.5 (as A1) | 0.05 |
| H2 | Fundamentals + prices: one pre-specified composite (many characteristics), walk-forward test years | 40 | 4,000 | 0.02 | 1.35 (value-weighted long-short, out of sample, Gu, Kelly and Xiu 2020; Avramov, Cheng and Metzker 2023: much of it in microcaps, high turnover) | 0.25 |
| I1 | Alternative data (text, web, transactions, images), about 2012-2025 | 12 | 1 book | - | 1.0 (assumed typical published claim; e.g. Ke, Kelly and Xiu 2019 report larger, gross of daily turnover) | 0.10 |

A1/H1/F2 give N and rho only to show the width shrinkage (N_eff); their published IRs are
portfolio-level, so N_eff is not multiplied in again. For C1, D1, F1 the published figure is per
instrument and IR_p = s sqrt(N_eff). For B1 the four regions are the instruments.

**Calibration check of formula 1 (before the table is read):** Moskowitz, Ooi and Pedersen (2012)
report a per-instrument time-series momentum Sharpe of roughly 0.3 and a diversified one of
roughly 1.2 on 58 futures; the implied N_eff = (1.2 / 0.3)^2 = 16 corresponds to rho of about
0.045 at N 58. The script prints this implied rho; it is a plausibility check, not an input.

## Labels (fixed)

At each bar, with the plausible top (0.5 x published minus costs):

- **DECIDES:** P(pass) >= 0.5 and UB95 < the plausible top. A real edge of plausible size likely
  passes, and a fail rules that size out.
- **COULD PASS:** 0.05 <= P(pass) < 0.5.
- **CLEANER NEGATIVES ONLY:** P(pass) < 0.05, but UB95 is below the published IR: a null result
  would show the published size is not there, it cannot show a plausible edge.
- **NEITHER:** P(pass) < 0.05 and UB95 at or above the published IR (or the edge is unknown and the
  cost drag alone exceeds MDE80).

Ranked by P(pass) at the pick bar at the plausible top; the mechanism bar beside it; ties by the
mechanism bar.

## Simulation check (formula, not strategies)

Equicorrelated Gaussian panel (one common factor), N 50, rho 0.1, per-instrument IR 0.2, Y 40
monthly, 4,000 draws, seed 20261207: the detection rate of t >= z* (mechanism bar) against
Phi(IR_p sqrt(Y) - z*) with k = 1; pass if within 3 Monte Carlo SEs. Tested offline.

## Outputs

- `research/lib/datavalue1.py` (pure functions + the class table + report; numpy, stdlib), tests
  `tests/test_datavalue1.py`, ruff clean.
- `research/results/data-value-1.md` and `.json` (every number, k 1.08 and 1.27, haircut 0.5 and
  0.74, rho ranges).
- `research/data-value-1.md`: plain-language summary first, then the ranked table "what data
  would let us decide what", honest where only cleaner negatives are likely.
- One `note` row in `research/tries.md`. Counts unchanged (135 mechanisms / 96 gates / bar
  0.00074).

## Limits known in advance

Published IRs are single reference points with wide error; the rho for single stocks, regions,
mixed futures and coins are assumptions with stated ranges; the haircuts are literature averages
applied to every class alike; the cost model is a flat round-trip cost (no impact growth with
size); intraday latency and fill risk are outside it. The table ranks classes; it does not
predict any one test.
