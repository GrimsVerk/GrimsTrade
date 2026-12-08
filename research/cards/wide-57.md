# wide-57 card: twelve methods from other sciences (seismology, ecology, epidemiology, hydrology, information theory, climate science) as timing doses for the live trend book, scored before any number; one gate, W93 `fear-quake` (does a heavier upper tail of the US equity implied-volatility index (P10 a)'s daily jumps, the Gutenberg-Richter b-value of the fear gauge, forecast a higher SPY return?); W94 not used

Lane `wide-57` (WIDER, desktop lead, run 7-10 Dec 2026), written 2026-12-07 (14:55-14:59 UTC by the commit clock; first pushed a507ba8 at 14:59 UTC, header time fixed after, no rule text changed;
pushed in the first commit of branch `wide-57`), **before any price, return, variance, dose or
dose-outcome number was read or computed**. What had been read: coverage only (first dates and
row counts, no value): P10 `the US equity implied-volatility index (P10 a) file` (from 1990-01-02, columns DATE, OPEN, HIGH, LOW,
CLOSE) and `the implied-volatility-of-volatility index (P10 b) file` (from 2006-03-06, columns DATE, implied-volatility-of-volatility index (P10 b)), cached 2026-11-12; Yahoo
daily files cached 2026-11-12 for SPY (from 1993-01-29), EFA (2001-08-27), EEM (2003-04-14);
file names in `<P8>/api/latest/` (lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy), H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B, ...), `blockchain-com/`, `p10-ratio/`,
`cftc/tff/`. Gate ids **W93** and **W94** (reserved by the lead for this lane); **W94 is not
used** (below).

## The angle, and what the record already has

Brief: methods and mechanisms from other sciences as timing doses for the live trend book,
computed from data the book has or cached keyless series; not a rewording of a realised-volatility
or trend signal already tested. Searched on `main` (94f8c35) and on `origin/wide-55` /
`origin/wide-56` (cards pushed): `research/wide-*.md`, `research/cards/wide-*.md`, `ideas.md`,
`gate-null.md` (W1 .. W88), SUMMARY's mechanism list, for slowing, AC1, early warning, flicker,
skewness, Omori, aftershock, Gutenberg, tail index, Hill, reproduction, contagion, permutation
entropy, entropy, Hurst, DFA, Kolmogorov, runs, implied-volatility-of-volatility index (P10 b), tail-skew index (P10 f), jump, Bollerslev, Todorov.

| Direction (field) | In the record | Status |
|---|---|---|
| Critical slowing down of returns: rising AC1, variance, skewness (ecology; Scheffer et al. 2009) | W11 `critical-slowing` (wide-6, event-study gate on the six) | dead: variance adds nothing once the volatility level is controlled |
| Critical slowing down of a non-price series, read as a persistence premium | W61 `claims-slowing` (wide-35, weekly initial claims) | dead (t +0.69) |
| Flickering, bimodality, skewness of returns (ecology) | wide-17 Y10 | filtered (F2) |
| Omori aftershock decay of volatility (seismology) | `omori-clock` (omori-1), wide-24 Q3 `aftershock-renewal` | dead (overlap: a smoothed volatility plus time since the shock); Q3 fails F1 |
| Hill tail index of returns as a crash warning (econophysics) | wide-18 P2 `tail-index` | dead (overlap): mostly the volatility level; a year's Hill estimate has an SE near a third of itself |
| Permutation entropy, Hurst, DFA of returns (information theory, hydrology) | wide-18 `perm-entropy`, `hurst-entropy-gate` (parked, F2), `dfa-grid-1` | filtered or overlap |
| Drawdown contagion across markets (epidemiology) | `contagion-catchup` (tested, dead), breadth records, wide-35 K5 | dead or filtered (F2) |
| Earthquakes, epidemics, temperature as shocks | W40, W30, W29 | dead |
| wide-55 (open): P12 `token-contagion` (virology, SIR on new tokens) | filtered (F1) | not reused here |
| wide-56 (open): fourteen fields, none of the above methods | - | no overlap |

**Gutenberg-Richter (the b-value) appears nowhere in the record**, and no tail, skewness or
slowing statistic has been computed on the **US equity implied-volatility index (P10 a)'s own daily changes** (the US equity implied-volatility index (P10 a) enters only as a
level: info-1's inputs, #167's US equity implied-volatility index (P10 a) calls, W88's cell 11). The untried ground is therefore the
same tools on a state variable that is not the held asset's own price, with a signed channel
that passes F1 (wide-11: a hidden flow, or a risk premium).

## Twelve candidates (field, mechanism, dose, data, sign)

`[memory]` marks a literature fact not checked today. Outcomes are four-week log returns of a
held asset unless said otherwise; every dose uses only bars dated on or before the decision.

- **A1 `fear-quake`** (seismology: the Gutenberg-Richter law, log10 N(>= M) = a - b M; Aki's
  1965 maximum-likelihood b-value, which for magnitudes M = log10 x is the Hill estimator of the
  tail exponent of x). Dose: the Hill index xi(T) of the 25 largest positive daily log changes of
  the US equity implied-volatility index (P10 a) close among the 252 bars ending at T (xi = 1 / b in natural-log units: a larger xi, a
  heavier upper tail, a lower b-value). Data: US equity implied-volatility index (P10 a) history (cached). Two opposite readings:
  seismology's (a falling b-value precedes the large event: a public crash warning, b < 0,
  fails F1) and the **jump-tail risk premium** (investors are paid for bearing the risk of large
  fear jumps; Bollerslev and Todorov 2011, Bollerslev, Todorov and Xu 2015, samples to about
  2013 `[memory]`): **a heavier upper tail of fear jumps, a higher SPY return over the next four
  weeks (b > 0)**. Outcome: SPY. Closest old gates: wide-18 P2 `tail-index` (on returns, not
  run), info-1's US equity implied-volatility index (P10 a) level inputs, W86 (US equity implied-volatility index (P10 a) futures positioning). The Hill index is scale-free
  (logs of ratios to the threshold), so it is not the US equity implied-volatility index (P10 a) level or the realised volatility of
  either series; ln US equity implied-volatility index (P10 a) and ln implied-volatility-of-volatility index (P10 b) are shown as extra controls. **Gated as W93.**
- **A2 `fear-aftershock`** (seismology: the Omori-Utsu law, aftershock rate ~ (t + c)^-p). Dose:
  the fitted decay exponent p of the US equity implied-volatility index (P10 a)'s excess over its 252-bar median after the largest US equity implied-volatility index (P10 a)
  jump of the trailing 26 weeks; slow decay (low p), lingering fear, a higher premium (b < 0 on
  p). Data: US equity implied-volatility index (P10 a). Outcome: SPY. Closest: `omori-clock` (the fitted rate is a smoothed volatility
  plus time since the shock).
- **A3 `credit-slowing`** (ecology: critical slowing down, Dakos et al. 2012). Dose: lag-1
  autocorrelation of the detrended daily changes of the BAA-Treasury spread (P8 `lower-grade corporate minus ten-year Treasury spread (P16 a, P8 copy)`,
  cached) in a 252-bar window; the premium reading (shocks that persist carry a higher premium,
  b > 0). Outcome: SPY. Closest: W61 `claims-slowing` (the same mechanism on claims, dead).
- **A4 `curve-flicker`** (ecology: flickering between alternative stable states before a
  transition; Sarle's bimodality coefficient). Dose: the bimodality coefficient of the daily
  10-year less 3-month spread (P8 `H.15 RIFLGFCY10_N.B minus RIFLGFCM03_N.B`, cached) in a trailing year; read as a warning of a
  recession regime (b < 0 for SPY). Closest: macro-1's yield-curve card (dead).
- **A5 `hash-slowing`** (ecology: critical slowing down). Dose: lag-1 AC1 and variance of
  detrended daily hash-rate growth (blockchain.com, cached) in a 26-week window; a mining network
  losing resilience precedes capitulation selling (b < 0 for BTC). Closest: info-1's
  `hash_growth`; wide-56 M6 `miner-stress`.
- **A6 `drawdown-R`** (epidemiology: Cori et al.'s renewal-equation R_t). Dose: new markets
  entering a 10% drawdown this week over the infectivity-weighted count of earlier entrants,
  across the 30-odd cached ETFs; R_t > 1 an epidemic of drawdowns (b < 0 for the book's stocks).
  Closest: `contagion-catchup` (dead), breadth records.
- **A7 `ordered-flow`** (information theory: Bandt-Pompe permutation entropy). Dose: one minus
  the permutation entropy (order 3) of weekly changes of asset managers' net position in E-mini
  S&P 500 futures (TFF, cached) over 52 weeks, signed by the 13-week change: an ordered
  (low-entropy) institutional flow continues, and its continuation is not public (b > 0 for
  SPY). Closest: info-1's `cot_am`, W22 (one group's net position in one COT market).
- **A8 `hurst-drift`** (hydrology: Hurst's rescaled range on the Nile, Hurst 1951). Dose: the
  change in the R/S Hurst exponent of the held asset's daily returns over a year; persistence
  rising, trend more reliable, hold (b > 0). Closest: `dfa-grid-1`, `hurst-entropy-gate`.
- **A9 `perm-entropy`** (information theory on prices). Dose: permutation entropy of the held
  asset's daily returns; low entropy, predictable path (b > 0 for the trend book). Closest: wide-18
  `perm-entropy` (dead, overlap).
- **A10 `fear-skew`** (ecology: skewness rises before a transition, Guttal and Jayaprakash
  2008). Dose: skewness of the 252 daily US equity implied-volatility index (P10 a) log changes ending at T; under A1's premium reading
  a more right-skewed fear gauge, a higher SPY return (b > 0). Closest: A1 (the same tail, by
  moments instead of the Hill estimator).
- **A11 `yield-quake`** (seismology, as A1). Dose: the Hill index of the 25 largest daily rises
  of the 30-year yield (`^TYX`, cached) in 252 bars; a heavier tail of yield jumps, a higher term
  premium, a higher TLT return (b > 0). Closest: wide-18 P2.
- **A12 `putcall-flicker`** (ecology: flickering). Dose: the bimodality coefficient of the daily
  total put-call ratio (P10, cached) in a trailing 26 weeks; read as sentiment flipping before a
  turn. Closest: wide-20's put-call and sentiment ground.

## Score (wide-11's filters F1 and F2, wide-10's six points; before any number)

Points: cause 1, dose 2, post-sample 1, power 1 (>= 200 dosed events or >= 300 non-overlapping
observations in the judging years), unseen 1, not killed in other words 1; passing F2 only with
controls costs 1. Cause is 0 when the mechanism has two opposite signed channels (wide-31 S6,
wide-35 K2). The brief's filter: a rewording of a tested realised-volatility or trend signal is
filtered whatever its score.

| # | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Filter / nearest tested mechanism |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---|
| A1 `fear-quake` | pass (b): jump-tail premium (the warning reading fails and is not gated) | with controls (US equity implied-volatility index (P10 a) jumps follow SPY falls) | 0 (two opposite readings) | 2 | 1 (BTX's samples end about 2013 `[memory]`) | 1 (rows 1994-2025: about 400 non-overlapping four-week windows) | 1 (no tail or b-value of US equity implied-volatility index (P10 a) changes in the record) | 1 (wide-18 P2 was on returns and was never run; reviewer option 0 if read as "volatility in other words") | -1 | **5** | **gated as W93**; nearest: wide-18 P2, US equity implied-volatility index (P10 a) level inputs |
| A10 `fear-skew` | pass (b) | with controls | 0 | 2 | 1 | 1 | 1 | 1 | -1 | 5 | same tail as A1 by moments: **W93's shown cell 9**, not a second gate |
| A3 `credit-slowing` | pass (b) on the premium reading only | with controls (spreads follow stocks) | 0 | 2 | 1 | 1 (daily from 1986) | 1 | **0**: W61's mechanism (critical slowing read as a persistence premium, dead) | -1 | 4 | not gated: killed in other words |
| A11 `yield-quake` | pass (b) | **fail**: a transform of TLT's own yield | - | - | - | - | - | - | - | filtered | wide-18 P2 |
| A2 `fear-aftershock` | pass (b) | with controls | 0 | 2 | 1 | 0 (about 30 spikes) | 1 | **0**: `omori-clock` (a smoothed volatility plus time since the shock) | -1 | 3 | not gated |
| A7 `ordered-flow` | pass (a) | with controls (asset managers add after rallies) | 0 | 2 | 1 | 0 (2006 on: about 220 windows) | 1 | **0**: W22 (one group's net position in one COT market) and info-1's `cot_am` | -1 | 3 | not gated |
| A4 `curve-flicker` | **fail**: a public series read as a recession warning, no premium | with controls | - | - | - | - | - | - | - | filtered | macro-1 yield curve |
| A5 `hash-slowing` | **fail**: a public on-chain series read as news of coming selling (wide-54 N8's ground) | with controls | - | - | - | - | - | - | - | filtered | info-1 `hash_growth` |
| A12 `putcall-flicker` | **fail**: a public count read as contrarian sentiment (wide-20's ground) | with controls | - | - | - | - | - | - | - | filtered | wide-20 |
| A6 `drawdown-R` | pass (a) | **fail**: a transform of the panel's prices | - | - | - | - | - | - | - | filtered | `contagion-catchup`, breadth |
| A8 `hurst-drift` | - | **fail**: a transform of the held asset's price path | - | - | - | - | - | - | - | filtered (brief: a trend-reliability rewording) | `dfa-grid-1` |
| A9 `perm-entropy` | - | **fail**: as A8 | - | - | - | - | - | - | - | filtered | wide-18 `perm-entropy` |

Tie rule (wide-10): fewest data fetches (cached first), then the higher prior. A1 and A10 tie
at 5, both cached; they are one mechanism (a jump-tail premium on the fear gauge's upper tail),
so A10 is W93's shown cell 9. **Picked: A1 as W93; prior 3%** (a Hill estimate on 25 points is
noisy, and the dose may still be the volatility level in a costume, which the controls and
cells 5-6 check). **W94 is not used**: the only other candidate above 3 (A3) is killed in other
words by W61, and gating a dead mechanism on a new series would spend a gate on W61 again. Six of
twelve are filtered (four by F2: the "other sciences on the book's own prices" directions the
brief names are F2 fails in this repo, and the record has run or dismissed each of them).

## Data (cached on the desktop; no download)

- P10 `the US equity implied-volatility index (P10 a) file` and `the implied-volatility-of-volatility index (P10 b) file` (the held P10 folder (2026-11-12)/`), read to 2025-10-31.
  The US equity implied-volatility index (P10 a) close of day d is known at d's close (decision at T's close, outcome starts at the next
  bar's close, as the gym's next-open fill or later).
- Yahoo daily files cached 2026-11-12 (`yahoo-1d/2026-11-12/`): adjusted close of SPY, EFA, EEM,
  read to 2025-10-31. **No new request to any Yahoo host** (lead's rule of 2026-12-07); only these
  cached files.
- Code: `research/lib/wide57.py`, reusing `wide53.py`'s helpers (price windows, controls, NW fit
  via `wide28.fit`, ranks, surrogates, dry-run head, regime and screen lines) so the design is
  W88's with the dose and the timing swapped.

## W93 `fear-quake` (frozen)

- **Weeks.** Week index `wk` (Saturday to Friday, as wide-53). T(w) = the last US equity implied-volatility index (P10 a) bar dated on
  or before the Friday of week w.
- **Dose.** x_i = ln(US equity implied-volatility index (P10 a) close_i / US equity implied-volatility index (P10 a) close_{i-1}) for the 252 US equity implied-volatility index (P10 a) bars ending at T (bars
  i-251 .. i). Keep x > 0, sorted descending u_1 >= u_2 >= ...; with k = 25,
  **D(T) = xi(T) = (1/k) sum_{j=1..k} ln u_j - ln u_{k+1}** (Hill; the GR b-value is 1 / xi in
  natural-log units). Undefined if fewer than 26 positive changes (or u_{k+1} = 0 is impossible:
  x > 0). Weekly series from the first T with 252 earlier changes (about 1991-01) to 2025-10-31.
- **Rows.** Weeks with T from **1994-02-04** (first Friday at which SPY's rv52 exists and all 40
  earlier-dose calendars, 105 weeks back, are inside the dose series) to **2025-09-26** (exit
  bar by 2025-10-31).
- **Outcome.** y(T) = ln(SPY adjusted close at the first bar dated >= T+29 / at the first bar
  dated >= T+1); NaN if the exit bar is later than T+36 (`wide53.window(px, T, 1, 29)`).
- **Controls.** rv4, rv52, c4, c52 of SPY at T (wide-53's `ctrl_at`); constant. **NW t, 4 lags.**
- **Placebos.** (1) Earlier-dose calendars D(week of T - k), **k = 27, 29, ..., 105 weeks (40,
  odd)**, controls at T. (2) 40 surrogates (`gatenull2.surrogate_doses`, **seed 5393**) of D on
  its full weekly series, IAAFT if |end - start| / SD > 1, else phase; **gating if the dry run's
  lag-1 acf of D >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= 2; rank of t <= 2 of 41 earlier-dose calendars (most positive =
  1); rank <= 2 of 41 surrogates when gating. Smallest rank p 1/41: kill-only against the family
  bar. A single-series gate, so #284's S-null kill and the panel MDE line do not apply.
- **Dry run** (printed and pushed before the real run): rows, dose coverage and gaps, D's SD,
  acf, end gap, family, rho_k for every k, corr(D, c52) and corr(D, rv4) on the gate rows, plus
  corr(D, ln US equity implied-volatility index (P10 a) at T) and corr(D, ln implied-volatility-of-volatility index (P10 b) at T) (rows where implied-volatility-of-volatility index (P10 b) exists); the regime line
  (`gatenull6.dry_run_line`, predicted sign +1) at the #272 cut **2009-01-01** (2017-01-01 shown
  beside it); the smoothing screen (`smoothscreen1`, kind `yield`) on the weekly D series.
- **Shown cells (not gating).** 1. Horizon 1 week (bars T+1 .. T+8; NW 0). 2. Horizon 13 weeks
  (T+1 .. T+92; NW 12). 3. No rv52. 4. No controls. 5. ln US equity implied-volatility index (P10 a) at T added as a control. 6. ln implied-volatility-of-volatility index (P10 b)
  at T added as a control (rows from 2007-03 where implied-volatility-of-volatility index (P10 b) has a year of history; the column is
  `implied-volatility-of-volatility index (P10 b)`, not `CLOSE`). 7. k = 13. 8. k = 50. 9. A10: skewness of the 252 daily US equity implied-volatility index (P10 a) log changes
  as the dose (predicted b > 0). 10. The price-tail twin (wide-18 P2's ground, descriptive):
  Hill index (k = 25) of the 252 daily SPY log losses (-r for r < 0) as the dose. 11. Rows
  1994-02 .. 2009-12 / 2010-01 .. 2025-09. 12. Without rows 2008-09 .. 2009-06. 13. Without rows
  2020-02 .. 2020-06. 14. Variance cell: ln RV of SPY over the same window (seismology's reading:
  heavier tail, more variance; no predicted sign; variance-null sizing unverified).
- **R93 (kill-only replication, only if W93 passes; fixed now).** Dose D unchanged; outcome the
  mean of EFA's and EEM's log returns over the same window (each over its own bars); controls
  rv4, rv52, c4, c52 of EFA; NW 4; rows **2004-05-07 .. 2025-09-26**; rank among the 40 shifted
  calendars and 40 IAAFT surrogates (seed 5393); pass b > 0, t >= 2, both ranks <= 2. W93 stands
  only if R93 also passes. Not independent of SPY (world stocks co-move): it can kill, not
  confirm.

## Guesses (before any number)

- D's lag-1 acf above 0.9 (a 252-bar window moved by a week); surrogates gate. corr(D, ln US equity implied-volatility index (P10 a))
  negative (when the US equity implied-volatility index (P10 a) is high, its next rises are measured from a high base and are
  relatively smaller; calm years have the spikiest jumps), between -0.6 and 0; corr(D, rv4)
  likewise negative.
- W93: t between -1.5 and +1.5; cell 5 (ln US equity implied-volatility index (P10 a) control) close to the gate; cell 10 (SPY's own
  tail) of the same sign but weaker; P(pass) 3%.

## Counting

- **Proposed: W93 as a new mechanism** (the jump-tail risk premium read off the fear gauge's own
  tail; no gate or strategy in the record prices tail shape rather than a level), lead decides.
  Reviewer options: under W11 `critical-slowing` (an early-warning statistic of a volatility
  path), or under `tail-index` (dead by overlap, never gated, so not a counted mechanism).
- Count carried in (brief, counts on `main` at 94f8c35, after #364): **131 mechanisms, 29 tested
  by a strategy, none passed; 88 gates, five kill-only passes (W32, W36, W45, W53, W73), each
  killed by its replication; bar 0.10 / 131 = 0.00076.** (wide-55 and wide-56, open, may add
  W89-W91.) After this lane, counted new: **132 mechanisms, 89 gates, bar 0.10 / 132 = 0.00076**;
  under W11: 131 mechanisms, 89 gates, bar 0.00076.
- Do not redo after the fact: no other windows, k, thresholds, horizons, fear gauges or
  outcomes once the gate number is seen; shown cells are shown, not gates.
