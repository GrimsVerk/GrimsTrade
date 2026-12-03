# wide-48 card: gate W77 `employment-turnover`, compositional turnover of US employment (ecology's beta diversity) as a reallocation-risk premium on the US market

Lane `wide-48` (WIDER), written 2026-12-03 (about 07:49 UTC; pushed 57933e1), **before any number of the gate
was computed**: the BLS employment file was downloaded and its coverage read (which series start
when), but no share, turnover, dose, return or dose-outcome statistic has been computed. Gate id
**W77** (W76 wide-47; W42, W52, W67 stay unused).

## Where the mechanism comes from (outside finance)

Community ecology measures how much the **composition** of a community changes between two
dates, apart from its total size: beta diversity / temporal turnover, most simply the
Bray-Curtis dissimilarity of relative abundances, BC = 1/2 sum_i |p_i(t) - p_i(t - L)| (Whittaker
1960; Magurran 2004; Dornelas et al., Science 2014, on turnover without change in richness). High
turnover marks a community being reorganised (a disturbance, a regime shift), even when the
total does not move.

**Translation.** The "community" is US payroll employment, the "species" are the BLS
supersectors, the abundance is jobs. BC between the industry shares now and twelve months ago
measures how fast labour is being moved between industries. The economics twin is Lilien's
sectoral-shifts hypothesis (Lilien, JPE 1982: dispersion of industry employment growth raises
unemployment, because reallocating workers takes time) and the asset-pricing side is
reallocation risk: Loungani, Rush and Tave (1990) measure sectoral shifts with the dispersion of
**stock returns**, which is price-based (F2 fails here) and is not used. Abraham and Katz (JPE
1986) object that dispersion is partly cyclical (industries differ in cyclical sensitivity); the
card handles that with a shown cell that controls for aggregate employment growth, not by
changing the gate.

**Hypothesis (F1 (b)):** when the composition of employment is reorganised faster than usual,
reallocation risk (unemployment spells, firm exits in shrinking industries, uncertain demand) is
high, investors demand a higher premium, prices are low, and the market's excess return over the
next year is higher. **Predicted b > 0.** A premium is earned on public information, so F1 passes
as (b). F2 passes with controls: the dose is built from payroll counts, not prices (employment
reacts to the cycle, which also moves prices; past returns and realised variance are controls).

## Earlier work searched (`ideas.md`, `gate-null.md`, `SUMMARY.md`, open PRs)

- No reallocation, Lilien, sectoral-shift, beta-diversity or labour-composition dose in the
  register (`grep` of ideas.md, gate-null.md, SUMMARY.md for lilien, realloc, sectoral, turnover,
  composition, Bray).
- Nearest: **W73 `contraction-prevalence`** (wide-43/45: the share of US states / markets in
  contraction, a breadth of the **level** of activity) and **W62 / W65** (Kuramoto synchrony of
  cycles). Turnover is neither: it is zero when every industry grows at the same rate, however
  fast or synchronised, and large when some grow while others shrink. **W38
  `consumption-cycle`** (business cycle): turnover is partly cyclical (Abraham-Katz); the shown
  cell 7 below reads that, the mechanism stands apart because the dose is a composition change,
  not a level gap. `portfolio-effect` and `taylor-law` (wide-16, ecology) were book changes on
  prices, dead by overlap; this is a non-price macro dose.
- **Mechanism count: new mechanism** `employment-turnover` (ecology's compositional turnover x
  Lilien reallocation risk): 127 -> **128** mechanisms, bar 0.10 / 128 = **0.00078**. The reviewer
  may reassign it to W38's mechanism if cell 7 shows the dose is the cycle; that would leave 127.

## Candidates scored (ideas.md convention, before any number)

| # | Candidate (field) | Data | F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score |
|---|---|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|
| C1 | **employment-turnover**: Bray-Curtis turnover of industry employment shares (community ecology; Lilien) | BLS CES supersectors, keyless API v1, 1939 on, 1.4 MB | pass (b) | with controls | 1 | 2 | 0 | 1 | 1 | 1 | **6** |
| C2 | goodwin-cycle: Lotka-Volterra predator-prey phase of labour share and employment (population dynamics; Goodwin 1967) | quarterly labour share (FRED: bot-blocked from this machine today; BLS productivity release) | pass (b) | with controls | 1 | 1 | 0 | 0 | 1 | 1 | 4 |
| C3 | sector-synchrony: Moran effect / portfolio effect of industry employment growth (ecology) | same as C1 | pass (b) | with controls | 1 | 2 | 0 | 1 | 0 | 0 | 4 (W62/W65's synchrony mechanism, dead twice) |
| C4 | flu-absenteeism: ILINet severity (epidemiology) | Delphi epidata, keyless, 1997 on | contested (mood / productivity class, W31) | pass | 0 | 1 | 0 | 0 | 1 | 1 | 3 (already listed, wide-23 C8) |
| C5 | granular-zipf: Pareto exponent of firm sizes (physics power laws; Gabaix 2011) | French ME breakpoints | pass (b) | **fail** (market caps are prices) | - | - | - | - | - | - | filtered |

C1 is picked: highest score, new mechanism, data in hand, sign stated in advance. Post-sample 0:
no replication sample is at hand (a UK or Canadian industry-employment panel would be one; not
fetched). Power 1: about 850 monthly rows, but a 12-month overlapping outcome (about 70
independent years). Unseen 1: no paper found (from memory) that predicts market returns with
employment-share turnover.

## Data

- **BLS Current Employment Statistics**, seasonally adjusted "all employees" (thousands), via the
  keyless public API v1 (`research/lib/wide48_fetch.py`; cache `wide-48/bls/2026-12-03/`, nine
  decade files, 1.4 MB; nothing raw in git). Current vintage (revised, benchmarked): **not
  as-known** (caveat; revisions move levels by small amounts and shares by less).
- **Thirteen supersectors present from 1939-01**: mining and logging (CES10), construction
  (CES20), durable goods (CES31), nondurable goods (CES32), wholesale trade (CES41 42), retail
  trade (CES42), information (CES50), financial activities (CES55), professional and business
  services (CES60), education and health services (CES65), leisure and hospitality (CES70), other
  services (CES80), government (CES90). Transportation and warehousing (CES43, from 1972) and
  utilities (CES44 22, from about 1964) are **left out** (fixed now, from the coverage check: a
  fixed species list for the whole span; adding a sector mid-span would itself be "turnover").
- **Outcome**: Ken French's monthly Mkt-RF (cached `french/2026-11-12/`), last return month
  2025-10 (`wide28.LAST`, train only). Daily Mkt-RF for the realised-variance control.

## Rule (frozen)

- Shares p_i(m) = E_i(m) / sum_j E_j(m) over the 13 supersectors.
- **Turnover** T(m) = 100 x 1/2 x sum_i |p_i(m) - p_i(m - 12)| (Bray-Curtis on shares, in
  percent of jobs reallocated across supersectors over twelve months), from 1940-01.
- **Dose** D(m) = ln T(m) minus the mean of ln T(m - 60) .. ln T(m - 1) (own-detrended, the house
  60-month form as W46; the log because T is positive and right-skewed and the 2020 shutdown
  makes a spike: fixed now so that no single month dominates by construction), from 1945-01.
- **Entry** at the end of m+1 (the month-m payroll report comes out on the first Friday of m+1).
  **Outcome** y(m) = sum of Mkt-RF over m+2 .. m+13 (`wide28.build`, h = 12).
- **Controls**: c12, c1, rv (`wide28.build`: past twelve-month and one-month Mkt-RF, realised
  variance of daily Mkt-RF over m-1 .. m+1), constant. **Newey-West t, 12 lags.**
- **Rows** m = **1954-01 .. 2024-09** (the first row with every shifted dose defined, k up to 103,
  is 1953-08; the last row whose outcome ends by 2025-10). About 849 rows.
- **Statistic**: b in % over twelve months per unit of D (log points of turnover against its
  five-year mean). **Predicted b > 0**; ranks on t, most positive = 1.

## Placebo nulls

- **Shifted earlier-dose calendars** (gating): D(m - k), k = 25, 27, ..., 103 (40). **Clean**: the
  shifted dose's own alignment (outcome m - k + 2 .. m - k + 13) ends by m - 12 for every k >= 25,
  before the gate outcome begins; the dose at m - k uses payroll months m - k - 72 .. m - k only
  (a unit test checks disjointness for every k).
- **IAAFT / phase surrogates** (`gatenull2.surrogate_doses`, 40, seed **4877**): family IAAFT if
  |end - start| / SD of the full dose > 1, else phase (as W75); **gating if the dry run's lag-1 acf
  of D (full span) is >= 0.8** (the acf rule), else shown. The other family is shown.
- **#284's S null does not apply** (single series, not a panel); nor does the panel
  `diagnostic_block`. Shown in its place: rho_k (correlation of D(m) and D(m - k) on the gate
  rows) beside t_k, and an episode drop (cell 5).
- **Regime-shift line** (`gatenull6.dry_run_line`, cut 2009-01-01, the #272 rule for single-
  series gates) in the dry run; a 1984-01-01 cut shown.

## Gate (pass only if all hold)

1. b > 0. 2. NW t >= 2. 3. Rank of t <= 2 of 41 shifted calendars. 4. Rank <= 2 of 41
surrogates (when gating).

**Kill-only**: the smallest rank p is 1/41 = 0.024, far above the bar 0.00078. A pass is a lead to
replicate, never a strategy input. **Replication (fixed now, not run here):** the same rule on a
second country's industry-employment panel (UK ONS workforce jobs by industry, quarterly, or
Statistics Canada's survey of employment), carded by the next lane before its data is read.

## Shown, not gating

1. Horizon 3 months (m+2 .. m+4, NW 3). 2. Horizon 6 months (NW 6). 3. No controls. 4. Rows
1954-01 .. 1988-12 / 1989-01 .. 2024-09. 5. Without rows 2019-10 .. 2021-12 (the shutdown and
reopening). 6. Raw T (not logged), own-detrended the same way. 7. **Cycle control**: add the
twelve-month log growth of the 13-sector total, ln(sum E(m) / sum E(m - 12)), as a control
(Abraham-Katz). 8. Level dose: ln T(m) without detrending. 9. Without rows 2008-01 .. 2009-12.
10. Data checks: T's mean by decade, the month of its maximum, dose SD and acf, correlation of
D with the employment-growth control.

## Power and my guess (written before any number)

About 849 rows, 12-month overlapping outcome, NW 12. Turnover is slow (12-month window; acf
likely above 0.9, so IAAFT gates). Recessions raise turnover (manufacturing falls faster than
services) and recessions are followed by high returns, so a positive b would partly be the
countercyclical premium; the 2020 spike sits under the 2020-21 rebound. Against that the
shifted family on a slow dose and a 12-month outcome is wide (W46, W76), so rank <= 2 is hard.
**Guess: t between -0.5 and +2.0, rank in the upper half; cell 7 weaker than the gate; pass 5%.**
