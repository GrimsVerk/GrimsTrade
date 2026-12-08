# wide-36 card: W62 `cycle-sync`, phase synchronisation of national business cycles (Kuramoto order parameter) as a world equity premium dose

Lane `wide-36` (WIDER, cross-field), written 2026-12-02 (UTC) **before any value of the tested
data was read** (card pushed first; the commit time is in git). From wide-35's candidate K3
(`research/wide-35.md` on branch `wide-35`, PR #275), parked there because monthly publisher A CLI
dating is unreliable; here the dose comes from annual JST real GDP, which has a fixed, stated lag.

Gate id **W62**, replication **R62**. `main`'s `gate-null.md` ends at W59 (W60 unused there);
open PR #275 uses W60 and W61. If another lane lands a W62 first, the merging lead may renumber;
the card keeps this id.

## What was seen before this card (disclosed)

- The JST R6 file (`JSTdatasetR6.xlsx`, cached by data-long-4; CC BY-NC-SA 4.0; Jorda,
  Schularick and Taylor 2017). JST equity and bill returns were read by earlier lanes
  (insure-1870-1, jst-autocorr-1/2, jst-gates-1, hh-credit-1's R53), never against GDP
  synchronisation. No run in this repo has read `rgdpmad` (searched `research/` for it).
- For this card: the column header and **presence counts only** (first and last year, gaps) of
  `rgdpmad`, `pop`, `eq_tr`, `bill_rate`, `eq_dp`. No value was printed. `rgdpmad` (real GDP per
  capita) runs 1870-2020 without gaps in 17 countries (AUS, BEL, CAN, CHE, DEU, DNK, ESP, FIN, FRA,
  GBR, ITA, JPN, NLD, NOR, PRT, SWE, USA); IRL from 1922. `eq_tr` has 16 markets (no CAN, no IRL),
  most from 1870-1900; JPN misses 1946-1947. `eq_dp` has long gaps for CHE, NLD and PRT.
- PR #275 (wide-35, open): W60 and W61 failed; its K3 row scored this idea 5.

## Prior work, and how this differs

Searched `ideas.md`, `tries.md`, `gate-null.md`, `SUMMARY.md` on 2026-12-02 for synchron*,
dispersion, Kuramoto, co-movement, coherence, concordance, average correlation:

| Record | What it measured | Status | Difference |
|---|---|---|---|
| `absorption-ratio` (run 1) | share of return variance in the first principal components of asset **returns** (Kritzman et al.), read as a crash warning | dead (tested) | prices, crash sign; this dose is **real GDP** (not a price) and the sign is a premium |
| breadth records, `contagion-catchup`, wide-35 K5 | share of markets trending or in a drawdown | dead or filtered (F2: transforms of prices) | not a price transform |
| W24 (wide-12) | dispersion of SPF inflation **forecasts** across forecasters | dead | disagreement of forecasters, not co-movement of economies |
| W38 (jst-gates-1), W59 (wide-34), wide-35 K4 | the **level** of the consumption or income cycle; share of economies contracting | dead / dead / parked | those measure how bad times are; the order parameter measures how **aligned** the cycles are, whatever their level, and the gate controls for the world growth level |

So no gate has used business-cycle synchronisation. The order parameter is new to the record.

## Score (ideas.md convention, wide-10 columns, wide-11 F-filters, wide-31 cause rule; before any number)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 1 | 2 | 1 | 0 | 1 | 1 | -1 | **5** | 1-2% |

- **F1** pass (b): a risk premium, not a forecast of public news. The crash-warning reading (high
  synchronisation as a sign of a coming global fall, b < 0 at a short horizon) is a forecast from
  public data and fails F1; it is **not** gated.
- **F2** with controls: GDP and stock markets both follow the cycle (wealth effects, common
  shocks), so the past world return and the world growth level are controls; placebos are
  earlier doses only.
- **Cause 1**: one signed channel (below). **Dose 2**: continuous, known at a fixed date.
  **Post-sample 1**: no source tested GDP-phase synchronisation against equity returns; the
  closest (Pollet and Wilson 2010) used US stock correlations 1963-2006. **Power 0**: about 69
  annual rows, far under 300. **Unseen 1**: nobody here has read `rgdpmad`. **Not killed 1**:
  not a price transform (`absorption-ratio`), not the level of the cycle (W38, W59).
- Same score as wide-35's K3 (5); the lead picked it for the JST dating fix.

## Hypothesis and sign (fixed before any number)

**Mechanism (premium reading).** When national business cycles move in phase, the world economy
is driven by a common shock and cross-country diversification buys less; a world investor then
bears more undiversifiable risk and requires a higher world equity premium, so expected excess
returns are higher after synchronised years. Sources `[memory]`: Pollet and Wilson (JFE 2010),
average correlation among stocks predicts higher market excess returns (aggregate risk rises
with correlation); Kose, Otrok and Whiteman (AER 2003) and Kose, Otrok and Prasad (2012), a world
business-cycle factor that waxes and wanes; Christoffersen, Errunza, Jacobs and Langlois (RFS
2012), falling diversification benefits as correlations rise; Ikeda, Aoyama and Yoshikawa (2013,
RIETI DP), Kuramoto order parameter of Hilbert phases of GDP growth for publisher A countries (rising
synchronisation; descriptive, no returns).

**Predicted sign: b > 0** (higher order parameter in year t, higher world-average excess return
in year t+2). Ranks are taken on t (the most positive t ranks 1).

## Data

- JST R6 (cached, no new download, no new host): `rgdpmad`, `eq_tr`, `bill_rate`, `eq_dp`, `cpi`.
- **Smoothing screen** (`research/lib/smoothscreen1.py`, annual, kind `price`) on each of the 17
  countries' `rgdpmad` levels in four periods: 1871-1913, 1914-1949, 1950-1984, 1985-2020;
  classes and flags reported in the result before the gate's number. Reconstructed early GDP is
  often interpolated or smoothed; a smoothed country's phase lags. Treatment fixed now: the gate
  uses all 17 countries; a shown cell drops the countries the screen classes `smoothed` in
  1950-1984 or 1985-2020.

## Rule (frozen)

- **Countries (dose):** the 17 with `rgdpmad` from 1870 (IRL left out: starts 1922, no equity
  data). A fixed set, so the order parameter's noise floor does not move with N (for random
  phases E[r] is about sqrt(pi / (4 x 17)) = 0.21).
- **Growth:** g(i, t) = ln rgdpmad(i, t) - ln rgdpmad(i, t-1).
- **Growth cycle (one-sided):** x(i, t) = g(i, t) - mean of g(i, t-10 .. t-1).
- **Phase (causal phase plane; a Hilbert transform would need future years):**
  v(i, t) = x(i, t) - x(i, t-1); sx(i, t), sv(i, t) = sample SDs (ddof 1) of x and v over
  t-19 .. t; theta(i, t) = atan2(-v(i, t) / sv(i, t), x(i, t) / sx(i, t)). For a sine wave of any
  period this is its phase up to a constant shared by all countries.
- **Dose:** D(t) = r(t) = | mean over the 17 countries of exp(i theta(i, t)) |, the Kuramoto order
  parameter. Defined for t = 1901 .. 2020.
- **As known:** GDP of year t is used from mid t+1 (first annual national-accounts estimates
  appear in the first half of the next year; JST values are later revisions, a stated limitation:
  no vintages exist). The first full calendar year after that is **t+2**.
- **Outcome:** e(i, s) = ln(1 + eq_tr(i, s)) - ln(1 + bill_rate(i, s)) (local-currency equity
  excess over bills); Y(s) = equal-weight mean of e(i, s) over the markets with both values that
  are not dropped by `jstgates1.dropped` (war, closure, hyperinflation, interpolated years);
  Y(s) missing if fewer than 8 markets. Row for dose year t: y = Y(t+2).
- **Controls** (all known at the start of t+2): c1 = Y(t+1); gbar(t) = mean over the 17 of g(i, t)
  (the world growth level: the dose must not be "bad times" in disguise); dp(t+1) = mean of
  `eq_dp` at t+1 over the markets with a value. Constant.
- **Rows (gate):** dose years t = **1950 .. 2018** (outcome years 1952-2020), every input defined
  (69 rows if all are).
- **Statistic:** OLS of y on D, c1, gbar, dp, constant; t of b with Newey-West (Bartlett) 2 lags
  (`gatepower.dk_fit`, period = year). b in log points per unit of D.

## Placebo nulls

- **Shifted family (deciding):** D_k(t) = D(t-k), k = 3 .. 42 (40, earlier doses only: GDP can
  answer wealth, gate-null step 1); same rows and controls, same function. k >= 3 so a placebo is
  not a one-year lag of a persistent dose. Every placebo dose exists (t - 42 >= 1908).
- **Surrogate family:** 40 surrogates of the full D series 1901-2020, `gatenull2.surrogate_doses`,
  seed 3662: phase, or IAAFT if |D(2020) - D(1901)| exceeds one SD of D (dry run). The family
  gates if the dry run's lag-1 acf of D (1901-2020) is 0.8 or more; otherwise shown only (as
  wide-35). Business cycles are a cycle of their own (W35's lesson): surrogates are reported
  either way.

## Gate (pass only if all hold)

1. b > 0.
2. t >= 2.
3. t ranks among the 2 highest of 41 in the shifted family **and** (when gating) among the 2
   highest of 41 surrogates.

**Kill-only** (gate-null step 7): 69 annual rows hold perhaps 8-12 shared world cycles; the
smallest p a rank shows is 1/41 = 0.024, far above the family bar (0.10 / 125 = 0.0008). The
replication is the guard.

**Why post-war is the gate and pre-war the replication:** (1) as-known: national accounts were
published within about a year only after the war; before 1940 there was no real-time GDP, so a
pre-war test checks the economics, not a signal a reader could have had; (2) data quality: early
GDP is reconstructed and often interpolated (the screen says how much), and early JST equity
indices show smoothing (jst-autocorr-1/2); (3) the pre-war span after the drop list has only about
31 outcome years, too few to gate first.

**Replication R62, fixed now, run only if the gate passes:** the same rule on dose years
t = **1901 .. 1936** (outcome years 1903-1938; outcome years 1914-1918 drop out through the drop
list and the 8-market floor), against the same 40 surrogates (shifts would need doses before
1901). Pass: b > 0, t >= 2, t among the 2 highest of 41.

## Shown, not gating (each one statistic, no rank unless named)

1. No controls; without gbar.
2. Dose forms: 3-year mean of r (t-2 .. t); r minus its mean over t-10 .. t-1.
3. Look-ahead reference (NOT as-known, shown only): the two-sided analytic-signal phase of each
   country's growth g, demeaned over 1871-2020 and band-passed by FFT to periods 2.5 .. 10 years,
   order parameter of those phases.
4. Concordance by correlation (the economists' measure): mean pairwise correlation of x(i, .)
   over t-9 .. t across the 17.
5. Outcome year t+1 instead of t+2 (half a year of look-ahead: shown only).
6. Real total return outcome: ln(1 + eq_tr) - ln(cpi(s) / cpi(s-1)), same drop list.
7. Halves: dose years 1950-1983 and 1984-2018; without outcome years 2008-2010.
8. Without the countries the screen classes `smoothed` in 1950-2020.
9. Feedback: D(t) on Y(t) and Y(t-1) (does synchronisation follow the market?).
10. The null's width in both families; D's lag-1 acf, mean, SD, corr with gbar; mean r against
    the random-phase floor.

## Power and my guess (written before any number)

t is about sqrt(R^2 x 69): R^2 6% gives 2.0. Pollet and Wilson's one-month R^2 for average
correlation is a few percent; for an annual world premium measured two years later, a true R^2
above 5% would be surprising. Global recessions (1975, 1982, 2009, 2020) are both synchronised
and followed by rebounds, which the gbar control is meant to take out; if it does not, b leans
positive for the wrong reason. Rising synchronisation since the 1980s against falling yields
could also lean b either way. **Guess: t between -1.5 and +1.5, middle ranks; pass 2%.**

## Tries

One `screen` row for W62 in `tries.md`, one `note` row for the score; R62 a `screen` row only if
run.
