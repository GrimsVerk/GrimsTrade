# zc-curve-1 card: gate W70 `inflation-uncertainty-curve`, a duration-neutral 5y-10y curve trade on W66's dose

Lane `zc-curve-1` (WIDER), written 2026-12-02 (about 23:00 UTC), **before any number of the
gate was computed** (card pushed first; step 1's coverage table holds data spans only, no
return and no dose). Gate id **W70** (next free on `main`; W69 is wide-42's). Counted under
**W24's mechanism** (`inflation-disagreement`: the inflation-uncertainty premium), as W66.

## Earlier work (searched in `ideas.md`, `tries.md`, `gate-null.md`, open PRs)

- **W24** (US survey dispersion vs TLT/IEF, t -0.75), **W60** / **W63** (inflation persistence,
  US and this panel, t -0.62 / -0.70), **W66** (wide-39: this panel, this dose, relative 10-year
  excess over bills m+3..m+14, **t -1.59**, ranks 40/41 shifted and 36/41 IAAFT, dead).
- **wide-40** (#294, no gate): on 10y + 3m data every tradable consequence of Wright's level
  claim reduces to W66's y; its addendum names the missing trade: a duration-neutral position
  that strips the common level (policy) move, needing mid maturities. W66's negative was 97%
  capital (relative 10-year yield rose), i.e. a level move. w66-capital-1 (#296) split that
  capital part by episode.
- Nobody computed a curve (slope) trade return on any panel here: `ts-carry` and
  `xs-century-1` use carry signals on long bonds, not hedged curve positions.

**What is new:** the outcome. A duration-neutral 10y-vs-5y position is hedged against parallel
moves of the curve, so W66's dominant capital component (level moves) is removed by
construction. The dose is W66's (seen, and dead against the unhedged bond).

## Hypothesis, and what it does and does not test (F1)

Wright (2011) found that inflation uncertainty raises term premia, in 10-year yields and in the
**5-to-10-year forward** term premium. With a term-premium curve TP(n) that moves slowly, the
expected one-month excess return of an n-year zero is about the instantaneous forward term
premium fp(n) (the derivative of n * TP(n)). The duration-neutral trade (long one unit of 10y,
short h = D10 / D5 (2 for zeros) of 5y, cash at the 3-month rate) earns about
**fp(10) - 2 fp(5)**: positive when the premium per unit of duration rises with maturity.

**Prediction (b > 0):** where inflation uncertainty is high (relative to the country's own past
and to the other countries), the long-horizon forward premium is raised more than in
proportion to duration, because inflation risk accumulates with horizon while the near-term
rate path is the policy part. So a country's duration-neutral 5y-10y trade earns more,
relative to the other countries' same trade, over the next twelve months.

**What a fail would not show:** if inflation uncertainty raised the price of level risk only
(expected excess returns proportional to duration at every maturity), the trade's expectation
would not move with the dose (b = 0) even though Wright's level claim holds. So this gate tests
the **long-horizon (forward-premium) channel**, the part of Wright's claim a curve trade can
isolate, not the level claim as a whole. F1: passes as a premium (b), with that narrower
reading. F2: passes (the dose is built from CPI prints; the outcome is a future trade return;
controls are the trade's own past relative returns; placebos use earlier doses).

## Score (ideas.md convention, before any number)

| F1 | F2 | Cause | Dose | Post-sample | Power | Unseen | Not killed | Score | Prior |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| pass (b, forward-premium reading) | pass | 0 | 2 | 1 | 0 | 1 | 0 | **4** | 2% |

Unseen 1: the curve-trade return was never computed here; the dose was (W66). Not killed 0:
W24/W66 killed the unhedged version of the same premium.

## Data (step 1 of this lane; keyless, cached; `research/lib/zccurve1.py`)

- **Curves** (month-end, last business day): CA (BoC zero), CH (SNB Svensson zero), GB (BoE GLC
  zero), US (Fed GSW zero; shown cell only), JP (MoF par), SE (Riksbank benchmarks, par), DE
  (Riksbank's DE 5y/10y benchmarks, par), NO (Norges Bank synthetic par to 2018-12, generic
  from 2019-01). Returns to **2025-09** (train only; CH's curve ends 2025-07).
- **Short rate**: W66's cached 3-month rate per country (`inflmemxc1.load()`'s sr, the rate of
  the month before), for every country (uniform; the curve sources' own bills are not used).
- **Dose**: W66's, unchanged (`wide39.country_unc`, `wide30.detrend`, `inflmemxc1.demean` over
  the 7 gate countries; BIS CPI to 2025-09, used at the end of m+1).

## Rule (frozen)

- **Monthly trade return** of country i, month t (`zccurve1.trade(curve, kind, 10, 5, sr)`):
  T(i, t) = (R10 - rf) - h (R5 - rf), in %, rf = 3-month rate of t-1 / 12.
  Zero curves: R_n = exp(n y_{t-1}(n) - (n - 1/12) y_t(n - 1/12)) - 1 (roll-down from the curve),
  h = 2. Par curves: constant-maturity par bond repriced at the next month-end yield
  (`long_x.bond_step`, no roll-down), h = ratio of par modified durations at t-1.
- **Relative**: r(i, t) = T(i, t) minus the mean over the other gate countries with T defined
  (`inflmemxc1.relative`, at least two others).
- **Outcome** y(i, m) = r(i, m+3) + ... + r(i, m+14) (W66's window; month-end yields would allow
  m+2, the extra month is kept for identical alignment with W66).
- **Controls** c12, c36 (own relative trade return m-10..m+1 and m-34..m+1), country dummies.
- **Gate panel** JP, GB, CH, CA, DE, SE, NO; **rows** m = 1991-01 .. 2024-07 with D, controls
  and y defined (`inflmemxc1.rows_for`).
- **Statistic**: pooled OLS, Driscoll-Kraay t by month, 18 lags (`inflmemxc1.fit`); b in % over
  twelve months per unit of D. **Predicted sign: b > 0.** Ranks on t (most positive = 1).

## Placebo nulls

- **Shifted**: D(i, m - k), k = 25, 27, ..., 103 (40) (`inflmemxc1.SHIFTS`).
- **IAAFT**: 40 per country (`hhcredit1.surrogates`, seed **7070**); **gating if the dry run's
  pooled within-country lag-1 acf of D on the gate rows is >= 0.8** (the acf rule; W66's was
  0.97), else shown.
- **Shared-phase S null** (`wide39.shared_phase`, 1,000 draws, seed **7072**): percentile of the
  true t, P(|t| >= 2) and the null's 95% |t|, **beside** the DK t. #284 (panel-dk-size-1, the
  S-null 95% |t| kill condition) is **not merged** (checked `docs/DECISIONS.md` 2026-12-02), so
  it is **not** a gate condition here; descriptive only.

## Gate (pass only if all hold)

1. b > 0. 2. DK t >= 2. 3. t ranks among the 2 highest of 41 shifted **and** (when gating)
among the 2 highest of 41 IAAFT.

**Kill-only**: the smallest rank p is 1/41 = 0.024, above the family bar 0.10 / 126 = 0.0008.
**No replication sample exists** (curves begin 1985-1988, the train window ends 2025-09; a
1966-1989 R-sample as in W66 is impossible): a pass would stay an unreplicated kill-only pass
and license only a later hold-out read on post-2025-09 data.

## Shown, not gating (all descriptive)

- `panelnull.diagnostic_block` (t_k beside rho_k, drop Japan 1990-98).
- No controls; level dose (W66's lvl); halves 1991-2007 / 2008-2024; without rows 2020-01 ..
  2023-12; + 12-month CPI inflation to m (demeaned); absolute (local trade return, x not
  demeaned); with the US (8 countries); Fama-MacBeth (NW 12); per country (local trade, NW 18).
- **2y-10y** trade (h = 5 for zeros) on the countries with a 2-year rate (CA, CH, GB, JP, SE;
  NO 2015- has zero 2y only, so NO is left out; DE has none), relative within those five.
- Data checks (not the dose relation): per-country correlation of the monthly local unhedged
  10-year excess from the curve with W66's OECD-rebuild excess; pooled correlation of the
  gate's y with W66's y on common rows; SD of y versus W66's y.

## Power and my guess (written before any number)

About 2,300-2,500 rows (CH and DE start later than W66's cache in places, CA and SE 1987-88
start leave the 1991 rows intact). The trade strips level moves, so its return SD is perhaps a
third of the 10-year excess, but so is any premium; the dose is slow (acf near 0.97, IAAFT
gating). W66's negative was a level move, which the hedge removes; nothing suggests a strong
slope relation. **Guess: t between -1.5 and +1.5, middle ranks; shared-phase 95% |t| 2.0-2.6;
pass 2%.**
