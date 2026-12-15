# wide-51 card: twelve mechanisms from fields no wide lane used, cross-pollinated with computational maths, scored before any price; gates W82 `serial-test-exit` (does an as-known labour-market test tell the trend rule's false exits from real ones?) and W83 `slow-variance-load` (does as-known real activity forecast the market's variance beyond its own past variance?)

Lane `wide-51` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (09:20-09:33 UTC; pushed 8f7d697 at 09:33:55 UTC; its first time stamp, "09:32-09:55", was a slip, fixed before any number), **before
any price, return, variance, dose or dose-outcome number was read or computed**. What had been
read: the coverage of three cached files (first and last dates and counts only, no value): the
P8 vintage files of `BLS LNS14000000` (801 vintages 1960-03-15 .. 2026-11-06, observations 1948-01 ..
2026-10) and `G.17 IP.B50001.S` (1,224 vintages 1927-01-26 .. 2026-10-16, observations 1919-01 .. 2026-09),
cached 2026-11-12 under `<P8>/api/vintages/`, and the French daily factor file cached
2026-11-12 (days 1926-07-01 .. 2026-09-30; read to 2025-10 only). Gate ids **W82** and **W83**
(reserved by the lead; W81 is wide-50's, PR #341, open).

## Fields

Fields of wide-1 .. wide-48 are listed on `cards/wide-49.md`; wide-49 added physiology,
insurance mathematics, control engineering (macro), soil science, traffic flow, forestry,
evolutionary game theory on surveys, epidemiology of information, immunology, acoustics, optics /
astrometry and central-bank linguistics; wide-50 (PR #341, open) added infrastructure
engineering, scheduling theory, coding theory, sedimentology, geomorphology, bibliometrics,
ethology, anaesthesiology, naval architecture, pharmacodynamics and the thermodynamics of
computation (and dropped sleep science and conflict studies as used).

**Fields picked here, none of them the source of a scored mechanism before:** medical screening
(serial testing), numerical analysis (multigrid / multiscale correction), optimal transport,
computational geometry (statistical depth), glaciology, nuclear physics (decay and half-life),
tribology, archaeology (coin hoards), percolation theory, allometry / scaling laws, fluid
dynamics (shear instability) and computational topology. Each was paired with a computational-
maths object (a Bayes update of two imperfect tests, a coarse-grid correction, a Wasserstein
distance, a depth function, a hysteresis loop, a decay constant, a stick-slip threshold, a
percolation threshold, a Herfindahl / Zipf exponent, a Richardson number, a persistence diagram)
that names a measurable state.

**Brief's angle: when to hold or reduce risk in the live trend book.** So two of the twelve
are not premia on a macro state (the class `SUMMARY.md` shows exhausted: W38, W44, W59, W71,
W73, W77, W80 and W81 all dead): M1 is a rule about the trend rule's own exits, M2 forecasts the
quantity of risk rather than its price.

## Twelve mechanisms (claim, dose and source, dating, outcome)

`[memory]` marks a literature fact not checked today.

- **M1 `serial-test-exit`** (medical screening: two imperfect tests applied in series raise
  specificity; a positive screen is confirmed by a second, independent test before treatment;
  Bayes' rule on the false-positive rate). The trend rule is a screening test for bear markets
  with a high false-alarm rate: #182 put its false-alarm rate at 0.21 and #203 found the whole
  calm drag in exits on dips that never became 25% falls. **Claim:** a price fall that comes
  with a deteriorating labour market is a fundamental fall and tends to continue; one with a
  healthy labour market is a non-fundamental dip and tends to reverse. So **inside the months
  when the 12-month trend is negative, the market's excess return over the next three months is
  lower the further the as-known unemployment rate sits above its own 12-month average**
  (predicted b < 0). Practitioner source: "Growth-Trend Timing" (P. Livermore, 2016, US data
  1930s-2016, unemployment above its 12-month average confirming a price below its 10-month
  average) `[memory]`; finance twins: fundamental against non-fundamental price falls (Cutler,
  Poterba and Summers 1989) `[memory]`. Dose: `BLS LNS14000000` as known (P8 vintage of the
  month-end). Outcome: French Mkt-RF. **Gated as W82.**
- **M2 `slow-variance-load`** (numerical analysis: a multigrid solver adds a coarse-grid
  correction because smooth error components are invisible to fine-grid relaxation; finance
  twin: the long-run component of variance in GARCH-MIDAS, Engle, Ghysels and Sohn 2013, and
  Schwert 1989: market volatility is higher in recessions `[memory]`). **Claim:** past
  variance (the fine grid) misses a slow component set by real activity: **when as-known
  industrial production has grown less over the past year, the market's realised variance over
  the next three months is higher than its own past variance predicts** (predicted b < 0 on
  growth). For the live book this is a risk dial input (own-vol sizing), not a return forecast.
  Dose: twelve-month log growth of `G.17 IP.B50001.S` as known (P8 vintages). Outcome: log realised variance of
  daily French Mkt-RF. **Gated as W83.**
- **M3 `regional-transport`** (optimal transport: the Wasserstein-1 distance between this year's
  and last year's cross-state distribution of unemployment rates measures how much regional
  labour has to move). Claim: high regional reallocation is reallocation risk, a higher premium
  (b > 0). Dose: 50 P8 state unemployment series (current vintage). Outcome: Mkt-RF, 12 months.
- **M4 `macro-depth`** (computational geometry: Mahalanobis / Tukey depth of a point in a
  cloud). Claim: when the as-known macro vector (unemployment change, production growth,
  inflation, payroll growth) sits far outside its ten-year cloud, the state is unfamiliar and
  the premium is higher (b > 0). Dose: depth of the P8 vintage vector. Outcome: Mkt-RF, 12 months.
- **M5 `policy-hysteresis`** (glaciology: an ice sheet advanced by forcing retreats along a
  different path; hysteresis loop). Claim: when the policy rate sits far below its own five-year
  maximum, policy is on its retreat branch and risk assets earn more. Dose: H.15 RIFSPFF_N.D minus its
  five-year max. Outcome: Mkt-RF.
- **M6 `backlog-half-life`** (nuclear physics: decay of a stock at a constant rate; the backlog's
  half-life is unfilled orders over shipments). Claim: a long backlog is a demand cushion, lower
  risk and a lower premium (b < 0). Dose: Census M3 unfilled orders / shipments (P8
  Census M3 total manufacturing unfilled orders (P8 copy), Census M3 total manufacturing shipments (P8 copy), 1992 on). Outcome: Mkt-RF, 12 months.
- **M7 `stick-slip-inflation`** (tribology: static friction holds until stress passes a
  threshold, then the surface slips). Claim: when flexible-price inflation runs ahead of
  sticky-price inflation, stress builds on sticky prices that will slip later, an inflation
  risk for nominal bonds (b < 0 on the 10-year bond's excess return). Dose: Atlanta Fed
  flexible minus sticky CPI (P8, 1967 on). Outcome: 10-year bond excess, 12 months.
- **M8 `currency-hoard`** (archaeology: coin hoards are buried in times of insecurity; hoard
  counts date wars and unrest). Claim: when households and firms hold more currency than trend,
  fear is high and the premium is high (b > 0). Dose: growth of currency in circulation
  (P8 Board currency in circulation) against its five-year mean. Outcome: Mkt-RF, 12 months.
- **M9 `delinquency-percolation`** (percolation theory: a giant cluster appears when the share
  of occupied sites passes a threshold). Claim: when the share of loan categories (cards,
  mortgages, business, commercial real estate) whose delinquency rate is above its own norm
  passes a threshold, credit stress has become systemic; returns are lower. Dose: P8
  delinquency rates (1985-1991 on, quarterly). Outcome: Mkt-RF.
- **M10 `granular-share`** (allometry / scaling laws: Zipf exponents; the granular hypothesis,
  Gabaix 2011 `[memory]`). Claim: when payroll growth is concentrated in few industries (high
  Herfindahl of contributions), aggregate risk is high, a higher premium (b > 0). Dose: CES
  industry payrolls. Outcome: Mkt-RF, 12 months.
- **M11 `shear-instability`** (fluid dynamics: Kelvin-Helmholtz instability when the shear
  between two layers beats stratification; Richardson number). Claim: when stock and bond trends
  diverge strongly, the stock-bond correlation is about to flip and the book's diversification
  fails. Dose: a function of SPY and TLT returns.
- **M12 `yield-homology`** (computational topology: persistence diagrams of the yield curve's
  point cloud; Gidea and Katz 2018 on returns `[memory]`). Claim: loops in the curve's shape
  space precede bond sell-offs. Dose: persistence norm of yields.

## Score (wide-11's filters F1 and F2, wide-10's six points; before any number)

Points: cause 1, dose 2, post-sample 1 (8 train years after the source's sample, or after the
idea was formed), power 1 (>= 200 dosed events or >= 300 non-overlapping observations), unseen 1,
not killed in other words 1; passing F2 only with controls costs 1. **The brief adds a filter:
a mechanism already tested in other words is filtered**, whatever its score (it would only be
counted under the old one).

| # | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Filter / nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| M2 `slow-variance-load` | pass (b): the quantity of risk; a forecast of variance is not front-run away (variance is not a price that knowing the forecast moves) | with controls (falls raise variance: c12, c1 and two past variances are controls) | 0 | 2 | 1 (Engle, Ghysels and Sohn's sample ends about 2010 `[memory]`: 15 train years) | 1 (about 1,000 monthly rows; 330 non-overlapping quarters) | 1 (no gate here has a variance outcome; macro-skill scored features against returns only) | 1 (own-vol and fast-cap use price variance only) | -1 | **5** | **new**: first gate on the quantity of risk |
| M1 `serial-test-exit` | pass (b): a fall that continues is the premium of a recession not yet priced; read as (a) it would fail (unemployment is public). Carried as (b) with the caveat | with controls (unemployment follows the cycle that prices lead; the trend state is price by design, it is the book's own state, not the dose) | 0 | 2 | 1 (Livermore's sample to 2016 `[memory]`: 2017-2025 is 8.8 train years) | 0 (trend-negative months since 1960: about 150-200, about 15-20 spells) | 1 (macro-1 ran unemployment only as an RL input and as an all-months rank IC; no gate conditioned on the trend state) | 1 (macro-1's gates add exits; this one tests whether a second test tells good exits from bad; the cycle premium W38/W73 is an unconditional slope of the opposite sign) | -1 | **4** | **new** (lead's call: could be read as W38's cycle; the card argues not, the dose's role is diagnostic inside trend-negative months) |
| M3 `regional-transport` | pass (b) | with controls | 0 | 2 | 1 | 1 | 1 | 0 | -1 | 4 | **filtered**: reallocation risk, W77 `employment-turnover` in other words |
| M7 `stick-slip-inflation` | pass (b) | pass | 0 | 2 | 1 (Bryan and Meyer 2010 `[memory]`) | 1 | 1 | 0 | 0 | 5 | **filtered**: inflation-risk term premium, W24's mechanism (W24, W60, W63, W66, W70, W74 dead) |
| M8 `currency-hoard` | pass (b) | pass (currency follows rates and foreign demand, not stock prices) | 0 | 2 | 0 (no literature: formed today) | 1 | 1 | 0 | 0 | 4 | **filtered**: household fear premium, W45 `arms-fear` in other words (killed by R45) |
| M4 `macro-depth` | pass (b) | with controls | 0 | 2 | 0 | 1 | 1 | 0 | -1 | 3 | **filtered**: uncertainty premium, W44 / W80 in other words |
| M6 `backlog-half-life` | pass (b) | with controls | 0 | 2 | 0 | 1 (1992 on: about 390 rows) | 1 | 0 | -1 | 3 | **filtered**: q-theory of investment, W48 `inventory-build` in other words |
| M9 `delinquency-percolation` | pass (b) | with controls | 0 | 2 | 0 | 0 (quarterly, 1991 on) | 1 | 0 | -1 | 2 | **filtered**: credit cycle, W51 / W54 in other words; too few events |
| M10 `granular-share` | pass (b) | with controls | 0 | 2 | 1 | 1 | 1 | 0 | -1 | 4 | **filtered**: composition of employment, W77 in other words |
| M5 `policy-hysteresis` | **fail**: announced policy decisions, a mispricing story | - | - | - | - | - | - | - | - | filtered | `fed-hiking` (macro-1) |
| M11 `shear-instability` | - | **fail**: the dose is a transform of the book's own prices | - | - | - | - | - | - | - | filtered | `crypto-corr`, `turbulence` |
| M12 `yield-homology` | - | **fail**: the dose is a transform of the yield (TLT's price) | - | - | - | - | - | - | - | filtered | `tda-landscape` (dead in the literature) |

**Picked: M2 (score 5) as W83 and M1 (score 4) as W82**, the only two that pass every filter.
Gate order follows the reserved ids (W82 first). Priors that the gate passes: M1 4%, M2 10%
(variance forecasts by macro data are a known, small effect; the controls make it harder).

## Data (cached on the desktop; no download needed)

- P8 vintage `BLS LNS14000000` vintages (P8 API JSON, cached 2026-11-12; `realtime_start` / `realtime_end`
  per observation). A value is read as known at a month-end if that day lies inside its real-time
  period. Before the first vintage (1960-03-15) the first vintage's values count as public
  (protocol's macro as-of rule: values older than a series' first vintage take the first
  vintage's value); used only by shifted placebo doses, never by a gate row.
- P8 vintage `G.17 IP.B50001.S` vintages (same file type, from 1927-01-26).
- French daily and monthly factors (cached 2026-11-12), Mkt-RF and RF, read to 2025-10.
- Today's revised series (shown cells only): the latest observation of each date in the same
  vintage files.

## W82 `serial-test-exit` (frozen)

- **Rows.** Month m enters at the end of month m+1 (as every monthly gate here). The trend state
  OUT(m) = 1 when the market's total return (Mkt-RF + RF, compounded) over months m-10 .. m+1 is
  negative: the `tsmom12` signal on the US market at the entry date, monthly. Gate rows: months
  m with OUT(m) = 1, m from 1960-02 (the first vintage month-end is 1960-03-31) to 2025-06 (the
  outcome ends 2025-10).
- **Dose.** U(m) = the unemployment rate of the last month L <= m in the vintage of the end of
  m+1, minus the mean of that vintage's rates over L-11 .. L (Livermore's comparison as a
  continuous gap, percentage points). L = m-1 allowed, staler rows dropped. The dose series is
  defined on every month (gate rows are a subset).
- **Outcome.** Mkt-RF summed over months m+2 .. m+4 (%), NW 3 lags with lags measured in
  calendar months (`gatepower.dk_fit` with the month index as period; gaps count as gaps).
- **Controls.** c12, c1, rv (`wide28.build`: past 12-month Mkt-RF, the entry month's Mkt-RF, log
  realised variance of the last three months).
- **Pass.** b < 0, t <= -2, rank of -t <= 2 of 41 among 40 earlier-dose calendars (U(m-k), k
  25 .. 103 odd, same rows and controls), and rank <= 2 of 41 among 40 surrogates of U (family by
  the end-gap rule: IAAFT if |end - start| / SD > 1, else phase; gating if the lag-1 acf of U >=
  0.8; seed 5182; the surrogate series is the full monthly U, read on the gate rows). Smallest
  honest p 1/41: kill-only against the family bar.
- **Dry run** (printed and pushed before the real run): rows, spells of OUT, lag counts, U's SD,
  acf, end gap, family, rho_k, `gatenull6.dry_run_line` (cut 2009 and, shown, 1984), smoothing
  screen (`smoothscreen1` on the as-known monthly rate's first differences, latest vintage), and
  corr(U, c12).
- **Shown cells (not gating):** h 1 (NW 0) and h 6 (NW 6); no controls; binary dose 1{U > 0}
  (Livermore's rule); rows 1960-1992 / 1993-2025; post-sample rows 2017-2025; **all months**
  (the unconditional slope: the cycle premium's sign check); **trend-positive months** (is the
  link special to exits?); today's revised series as the dose; without 2008-01 .. 2009-12;
  without 2020-01 .. 2020-12; crash cell (100 if summed Mkt-RF from m+2 reaches -15% within six
  months, predicted b > 0); production instead of unemployment (minus the gap of ln G.17 IP.B50001.S to
  its 12-month mean, as known; predicted b < 0).
- **R82 (kill-only replication, only if W82 passes):** the production form on 1927-1959 (G.17 IP.B50001.S
  vintages), trend-negative months 1928-01 .. 1959-12, same rule, IAAFT rank only (no earlier
  doses exist). W82 stands only if R82 also passes.

## W83 `slow-variance-load` (frozen)

- **Rows.** m from 1940-07 to 2025-06 (W80's first row; the outcome ends 2025-10), all months.
- **Dose.** G(m) = 100 x ln(G.17 IP.B50001.S(L) / G.17 IP.B50001.S(L-12)) in the vintage of the end of m+1 (L as
  in W80: the last month <= m, staler than m-1 dropped). W80's cycle control, here the dose.
- **Outcome.** y(m) = ln of the sum of squared daily Mkt-RF over months m+2 .. m+4.
- **Controls.** rv = ln RV of months m-1 .. m+1 (as `wide28.build`), rv12 = ln RV of months
  m-10 .. m+1, c12, c1 (falls raise variance: the leverage effect). NW 3.
- **Pass.** b < 0, t <= -2, rank of -t <= 2 of 41 earlier-dose calendars (k 25 .. 103 odd), rank
  <= 2 of 41 surrogates (end-gap rule; gating if acf >= 0.8; seed 5183).
- **Dry run:** as W82 (regime line with predicted sign -1; smoothing screen on as-known G.17 IP.B50001.S
  log changes), plus corr(G, rv12).
- **Shown cells:** h 1 (NW 0) and h 6 (NW 6); no rv12; no controls; rows 1940-1982 / 1983-2025;
  post-sample rows 2011-2025; today's revised series; without 2008-2009; without 2020; the
  unemployment gap U of W82 as the dose (1960 on; predicted b > 0); level outcome RV (not log);
  **the return cell** (Mkt-RF over m+2 .. m+4 on G with c12, c1, rv: if variance rises without
  the return rising, a cut removes risk, not return; descriptive).
- **R83 (kill-only, only if W83 passes):** rows 1928-01 .. 1940-06 (before the gate rows), same
  rule, IAAFT rank only.

## Guesses (before any number)

- W82: t between -2.0 and +1.0; rank in the lower half; all-months cell near zero or positive
  (the cycle premium); P(pass) 4%.
- W83: t between -3.0 and 0; P(pass) 10%; the return cell flat.

## Counting

- W82 and W83 are new mechanisms by this card's call (lead decides): W82 diagnostic
  confirmation of the trend rule's exits; W83 the macro forecast of the quantity of risk.
- Count carried in (`gate-null.md`, "Count after W80", main): 128 mechanisms, 29 tested by a
  strategy, none passed; 79 gates; bar 0.10 / 128 = 0.00078. wide-50 (#341, open) adds W81
  under W36's mechanism: 80 gates. After this lane, if both are counted new: 130 mechanisms,
  82 gates (with W81), bar 0.10 / 130 = 0.00077.
- Do not redo after the fact: no other windows, horizons, doses or thresholds once the gate
  numbers are seen; shown cells are shown, not gates.
