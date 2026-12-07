# trend-dgp-1: do trends or the real returns' own dependence explain the real rule-C gap? (post hoc, methods)

Lane `trend-dgp-1` (DEEPER, methods; rulec-speed-2 follow-up), card written 2026-12-07 ~20:15
UTC **before any number of this lane's test was computed**: no synthetic or resampled book was
built and no rule-C or rule-X Sharpe of a simulated series was printed. Done before the card,
and allowed by it: (1) the trend models below were fitted to the 26 markets' returns and the
block lengths computed from them (both look at returns only, never at a book); (2)
rulec-speed-2's `check` rebuilt #347's books on the 26 real series and matched #347's published
per-market C and X Sharpe exactly (max difference 0; an old number); (3) a timing run printed
seconds only; (4) a first fit of both trend models on **daily** returns (13 of 26 markets, then
stopped; not simulated, see "Fitting" below). Seen before writing: the records, cards and code of
fastcap-nonstock-1 (#347), rulec-speed-1 (#369) and rulec-speed-2 (#382, merged to main while
this card was written; the lane first used a copy of its `research/lib/rulecspeed2.py` from
branch commit 8629641, byte-identical to main's file, so the merge changed nothing). Research
only: fake money, synthetic and resampled series built from the cached data of #347's 26 markets
(US Treasuries and currencies from the macro cache; 15 ETF closes copied from rulec-speed-2's
git-ignored `research/data/adj/`, 5.7 MB, read as they are, **no Yahoo request**). CPU only, 4
processes, BLAS threads 1, total RSS < 3 GB. Nothing after 2025-10-31 read; the held-out year
untouched. No change to the gym, the daily runner, the scoreboard, the workflows, the live
strategies or the paper book.

**Post hoc.** The question and both explanations were raised after seeing #347's per-market gaps
and the tables of rulec-speed-1 and rulec-speed-2; read as an explanation attempt, not as a test
of a fresh hypothesis.

## Question

The real gap G (mean over #347's 26 markets of (C - X Sharpe of `fc-ewma10`) - (C - X Sharpe of
`slow-d`)) is +0.048 (currencies fx8 +0.041). History length explains about +0.013
(rulec-speed-1); GJR-GARCH-t volatility with or without a vol-tied drift gives +0.014 / +0.015
(rulec-speed-2). Two more candidates, on the same 26 markets and the same G:

- **(A) Trends.** Does a data model with an autocorrelated drift (trend), fitted per market,
  reproduce the real gaps? Idea: real trends could make a fast book's in-sample constant k fit
  better than a monthly expanding one.
- **(B) The real dependence, without a model.** Does a stationary block bootstrap of each
  market's own real returns reproduce them? It keeps the returns' distribution and their
  dependence up to about the block length, and destroys the order of the history beyond it.

## Design (fixed)

**Books and G: imported unchanged.** `rulecspeed2.books_cx` (#347's rule C and rule X books on a
series; reproduces #347's JSON exactly), the per-market G as in `rulecspeed2.job_a`, the
summaries `rulecspeed2.summarise_a` (pooled = mean over the 26 markets of one draw each, and per
group; the real per-market G from #347's JSON). Every simulated or resampled series has the
market's own dates and length (up to 2025-10-31), daily returns floored at -0.9 (counted).

### Four arms

| Arm | series |
|---|---|
| `ar-drift` | r_t = d_t + e_t; e_t from rulec-speed-2's fitted GJR-GARCH-t (its parameters, refitted here identically: max difference 0), the volatility recursion driven by e_t only; d_t an AR(1) latent drift, fitted per market |
| `ms-drift` | the same, d_t a two-state Markov-switching drift (up / down state), fitted per market |
| `sb-252` | stationary block bootstrap (Politis-Romano 1994) of the market's real daily returns, geometric block lengths with mean **252 sessions** (one year, the `tsmom12` sleeve's look-back), circular |
| `sb-pw` | the same with the mean block length from the **Politis-White (2004) rule with the Patton-Politis-White (2009) correction, computed on squared returns** (the volatility dependence the k rules react to), capped at min(3 sqrt(n), n/3) |

`sb-252` is the main bootstrap arm (a year keeps most of the 12-month trend the sleeve trades);
`sb-pw` is the data-driven rule (it targets the variance of the mean of squared returns, not the
12-month trend; its lengths run from 3 to 309 sessions).

### Fitting (trend arms)

Both trend models are fitted on **non-overlapping 21-session sums** of the daily returns
(about months; the tail that does not fill a month dropped), with the error variance of each
month the sum of the fitted daily GJR variances (Gaussian quasi-likelihood): AR(1) by the Kalman
filter (parameters m, phi, q; stationary start; three starts at drift half-lives of 1, 6 and 24
months), the switching drift by the Hamilton filter (two drifts, two stay probabilities via
logits bounded to [0.5, 1); three starts at mean durations of 2, 6 and 24 months); L-BFGS-B, best
of the starts. For the daily simulation: daily drift = monthly drift / 21; AR: phi_d = phi^(1/21)
(same half-life in sessions), q_d keeping the stationary SD of the daily drift; switching: mean
durations x 21 sessions, stationary start.

Why monthly, disclosed: the first fit on daily returns gave AR drifts with half-lives of 15-150
sessions and large drift SDs for the bonds (UST10: 15 sessions, 13% a year), i.e. it picks up
day-to-week autocorrelation, not the 12-month trend the sleeve trades, and the daily switching
fit put UST2 in a 2-session outlier state. The monthly fit targets the horizon of the question.
This choice was made after seeing those daily fits (returns only, no book), so it is part of the
post hoc design. The daily fits are not simulated.

Parameters (fitted before this card; full values in `results/trend-dgp-1-fits.json`). AR: phi
monthly, half-life in months, stationary drift SD in % a year, LR = likelihood ratio against no
drift variation (not a calibrated test: q = 0 is on the boundary). MS: the two drifts in % a year,
mean durations in months, stationary share of the up state, LR against one state. PW: the
Politis-White mean block (sessions) on squared returns (used) and on returns (shown). GJR
persistence as fitted by rulec-speed-2 (0.9995 is its cap):

| Market | group | sessions | AR phi | AR half-life (mo) | AR drift SD (%/yr) | AR LR | MS drift dn / up (%/yr) | MS dur dn / up (mo) | MS up share | MS LR | PW r^2 | PW r | GJR persistence |
|---|---|---:|---:|---:|---:|---:|---|---|---:|---:|---:|---:|---:|
| UST2 | usb3 | 12351 | 0.929 | 9.4 | 1.8 | 33.6 | -0 / +5 | 51 / 14 | 0.22 | 40.4 | 273 | 6.1 | 0.9994 |
| UST10 | usb3 | 15943 | 0.930 | 9.5 | 4.7 | 16.1 | -2 / +9 | 32 / 15 | 0.33 | 18.8 | 309 | 5.3 | 0.9993 |
| UST30 | usb3 | 12173 | 0.880 | 5.4 | 8.2 | 5.6 | -7 / +7 | 82 / 188 | 0.70 | 7.7 | 231 | 2.1 | 0.9995 |
| FX-JPY | fx8 | 13214 | 0.881 | 5.5 | 11.6 | 32.7 | -11 / +9 | 31 / 20 | 0.39 | 33.0 | 251 | 2.4 | 0.9994 |
| FX-GBP | fx8 | 13214 | 0.923 | 8.6 | 7.5 | 12.1 | -8 / +7 | 19 / 31 | 0.62 | 12.7 | 252 | 4.4 | 0.9995 |
| FX-CHF | fx8 | 13214 | 0.894 | 6.2 | 8.4 | 8.3 | -17 / +1 | 32 / 156 | 0.83 | 9.7 | 33 | 3.3 | 0.9968 |
| FX-CAD | fx8 | 13214 | 0.954 | 14.8 | 4.0 | 11.9 | -2 / +8 | 119 / 39 | 0.25 | 19.5 | 261 | 1.3 | 0.9990 |
| FX-AUD | fx8 | 13213 | 0.954 | 14.8 | 7.1 | 16.1 | +2 / +20 | 153 / 32 | 0.17 | 18.4 | 85 | 2.5 | 0.9974 |
| FX-NZD | fx8 | 13001 | 0.948 | 13.1 | 8.5 | 23.1 | -3 / +14 | 54 / 30 | 0.36 | 27.1 | 3 | 1.2 | 0.9988 |
| FX-SEK | fx8 | 13213 | 0.917 | 8.0 | 8.9 | 13.9 | -9 / +8 | 21 / 25 | 0.54 | 13.8 | 4 | 1.7 | 0.9995 |
| FX-NOK | fx8 | 11731 | 0.927 | 9.2 | 9.0 | 13.2 | -6 / +11 | 69 / 56 | 0.45 | 14.9 | 236 | 1.0 | 0.9969 |
| IBGS | egb3 | 4560 | 0.943 | 11.7 | 0.9 | 8.8 | -0 / +2 | 58 / 31 | 0.35 | 10.7 | 17 | 1.0 | 0.9994 |
| IBGM | egb3 | 4556 | 0.883 | 5.6 | 2.6 | 2.6 | -22 / +5 | 3 / 71 | 0.96 | 3.5 | 133 | 1.4 | 0.9945 |
| IBGL | egb3 | 4559 | 0.916 | 7.9 | 7.8 | 8.5 | +3 / +23 | 52 / 10 | 0.16 | 9.2 | 139 | 2.1 | 0.9974 |
| GLD | com12 | 5271 | 0.958 | 16.1 | 10.1 | 2.1 | +1 / +25 | 49 / 46 | 0.49 | 3.1 | 142 | 1.7 | 0.9957 |
| SLV | com12 | 4909 | 0.941 | 11.4 | 15.2 | 1.5 | -6 / +60 | 8 / 2 | 0.20 | 2.1 | 129 | 1.0 | 0.9979 |
| PPLT | com12 | 3978 | 0.001 | 0.1 | 7.9 | 1.0 | -11 / +5 | 2 / 2 | 0.50 | 1.0 | 67 | 1.0 | 0.9942 |
| PALL | com12 | 3978 | 0.911 | 7.5 | 8.3 | 0.2 | +8 / +27 | 27 / 21 | 0.44 | 0.2 | 49 | 3.7 | 0.9916 |
| USO | com12 | 4922 | 0.934 | 10.1 | 13.6 | 5.0 | -60 / +15 | 9 / 100 | 0.92 | 5.5 | 116 | 1.0 | 0.9861 |
| UNG | com12 | 4666 | 0.776 | 2.7 | 15.6 | 0.1 | -44 / -8 | 7 / 13 | 0.66 | 0.2 | 131 | 3.5 | 0.9986 |
| UGA | com12 | 4448 | 0.929 | 9.5 | 11.0 | 1.2 | +9 / +60 | 86 / 12 | 0.13 | 1.9 | 115 | 1.0 | 0.9901 |
| CPER | com12 | 3510 | 0.001 | 0.1 | 0.1 | 0.0 | +6 / +6 | 6 / 6 | 0.51 | 0.0 | 8 | 14.5 | 0.7335 |
| CORN | com12 | 3874 | 0.909 | 7.2 | 10.0 | 0.5 | -9 / +59 | 83 / 16 | 0.16 | 5.9 | 61 | 2.0 | 0.9883 |
| WEAT | com12 | 3551 | 0.001 | 0.1 | 0.0 | 0.6 | -14 / -14 | 2 / 2 | 0.48 | 0.6 | 52 | 3.0 | 0.9801 |
| SOYB | com12 | 3551 | 0.662 | 1.7 | 0.0 | 0.3 | -1 / -1 | 7 / 6 | 0.45 | 0.3 | 48 | 4.2 | 0.9821 |
| CANE | com12 | 3551 | 0.945 | 12.2 | 13.5 | 1.1 | -19 / +19 | 57 / 22 | 0.28 | 2.0 | 38 | 6.8 | 0.9709 |

Reading the fits: the bonds and currencies have clear monthly trends by this measure (AR LR 6
to 34, half-lives 5-15 months, drift SD 2-12% a year); most commodity ETFs do not (LR 0 to 5;
PPLT, CPER, WEAT, SOYB fit essentially no trend, and several switching fits sit at a bound: drift
at the +/-5% a month box for SLV, USO, UGA, CORN, or stay probability 0.5 for SLV, PPLT, WEAT).
All are kept as fitted. Three GJR fits sit at the persistence cap (UST30, FX-GBP, FX-SEK) and
three more at 0.9993-0.9994 (UST2, UST10, FX-JPY): their simulated volatility wanders like a slow
level (rulec-speed-2's caveat; the lead's note on #382); the bootstrap arms do not use them.

Draws: **60 a market and arm** (the timing run: about 1.4 s a long-history series, 0.3-0.5 s a
short one, so 100 draws would take about 40 minutes with 4 workers, over this lane's budget; 60
take about 25). Seeds `SeedSequence([20261209, arm, market, draw])`.

## What counts as material, and the readings (fixed now)

Same lines as rulec-speed-2, so the four arms sit in one table with its `gjr` and `gjr-edge`:

- **Reproduces** if the real pooled G (+0.048) and the real fx8 mean (+0.041) both lie between
  the arm's 5th and 95th percentile; **partly** if one of the two does; **does not** if neither.
- **Explains a material part beyond history length** if the arm's mean pooled G is at least
  0.026 (rulec-speed-1's +0.013 plus the 0.013 line).
- Shown with it: markets whose real G lies above their own 95th percentile (about 1.3 of 26 by
  chance; rulec-speed-2's models: 9); the real cross-market SD against the arm's.
- **Trend-strength check** (descriptive, read before the trend verdicts): the pooled rule-X
  Sharpe of `slow-d` and of `fc-ewma10` in each arm against the real pooled values. If a trend
  arm's sleeve earns clearly less than the real one (real above the arm's 95th percentile), its
  "does not reproduce" says only that **trends of the fitted strength** do not, not that trends
  do not.

What each outcome would mean:

- **Trend arm reproduces** (or explains a material part): trends are a sufficient candidate for
  the real gap, fitted on the same data (in sample), so a candidate, not a proof.
- **Trend arm does not, with a realistic sleeve Sharpe**: autocorrelated drift of this form is
  not what makes rule C favour the fast book in the real data; with rulec-speed-1 and -2, the
  remaining candidates are nonstationarity on the scale of decades and chance.
- **`sb-252` reproduces**: the gap is carried by the real returns' own distribution and
  dependence within about a year; the real G is a typical draw of its own data's dependence.
- **`sb-252` does not, mean near +0.013**: what makes the real gap depends on the order of the
  history beyond about a year (for example volatility regimes over decades, how the early sample
  differs from the late one) or on chance; no stationary dependence within a year carries it.
- **Between the two** (mean between 0.026 and the real value, or partly): a part is carried by
  within-year dependence, the rest by longer structure or chance.
- `sb-pw` against `sb-252`: shown, read as how much of the bootstrap result depends on the block
  length.

## Prediction (written before any number)

The trend arms give the fast and slow books higher rule-X Sharpe than rulec-speed-2's models, but
G is about how the two k rules size the fast book against the slow one, which depends mostly on
volatility; I expect both trend arms near rulec-speed-2's +0.014 (perhaps +0.01 to +0.025): **does
not reproduce**, no material part. For the bootstrap I expect `sb-252` to land between (+0.02 to
+0.035): **partly** or **does not**, with the currencies' real +0.041 near its upper tail, and
`sb-pw` a little lower than `sb-252` on markets where its blocks are short.

## What would change an old verdict (stated in advance: none can)

Nothing is re-scored and no old verdict can change, whatever the outcome. Rule X stays the
headline (`docs/DECISIONS.md`, 2026-12-02); #347's rule-C check is a labelled check that decided
nothing; rulec-speed-1's and -2's readings are not re-opened (this lane adds candidates, it does
not change their numbers). Counts unchanged: no `variant`, no gate, no mechanism; the bar is not
approached.

## Logging

Four `note` rows in `research/tries.md` (one per arm); Sharpe, return, drawdown and turnover
cells `-`. Code `research/lib/trenddgp1.py` (imports `rulecspeed2`, unchanged), tests
`tests/test_trenddgp1.py`, tables `research/results/trend-dgp-1.md` (+ `.json`, fits
`-fits.json`), record `research/trend-dgp-1.md`. One run (`run --draws 60 --workers 4 --log`).

## Caveats known now

- In sample: the trend parameters and block lengths come from the same returns as the real G.
- The trend models keep rulec-speed-2's volatility model, persistence caps included; trend and
  volatility are fitted in two stages, not jointly, and the trend fit uses Gaussian errors.
- Monthly sums ignore within-month averaging of the drift (a small smoothing at half-lives of
  5-15 months).
- The bootstrap resamples each market's own path, so its draws share the real marginal
  distribution and, with year-long blocks, long pieces of the real path; it is not independent of
  the real G. It breaks the order of the history beyond the block length and joins blocks across
  the wrap-round.
- The 26 markets share shocks; the pooled draws treat them as independent.
- 60 draws: the 5th and 95th percentiles of a market's or the pool's distribution are rough (about
  3 draws in each tail).
