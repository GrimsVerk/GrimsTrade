# rulec-speed-2: do volatility-dependent returns explain the real rule-C gap, and is rule X's monthly k a handicap? (post hoc, methods)

Lane `rulec-speed-2` (DEEPER, methods; rulec-speed-1 follow-up), card written 2026-12-07 ~19:40
UTC **before any number of this lane's test was computed**: no synthetic book was built and no
rule-C or rule-X Sharpe of a simulated series was printed. Done before the card, and allowed by
it: (1) the model parameters below were fitted to the 26 markets' returns (fitting looks at
returns only, never at a book); (2) `rulecspeed2.py check` rebuilt #347's books on the 26 real
series and matched #347's published per-market C and X Sharpe exactly (max difference 0; an
old number, not a new one); (3) a timing run printed seconds only. Seen before writing: the
records and code of fastcap-nonstock-1 (#347), rulec-speed-1 (#369) and its review, kfair-1
(#267), the k convention (`docs/DECISIONS.md`, 2026-12-02). Research only: fake money, synthetic
series and the cached data of #347's 26 markets (US Treasuries and currencies from the macro
cache; 15 ETF closes copied from #347's git-ignored `research/data/adj/` in an older lane
worktree, 5.7 MB, read as they are, **no Yahoo request**). CPU only, 4 processes, BLAS threads 1,
total RSS < 3 GB. Nothing after 2025-10-31 read; the held-out year untouched. No change to the
gym, the daily runner, the scoreboard, the workflows, the live strategies or the paper book.

**Post hoc.** Both questions were raised after seeing #347's per-market gaps and rulec-speed-1's
tables; the models and variants below are chosen with that knowledge. Read as an explanation
attempt, not as a test with a fresh hypothesis.

## Question

rulec-speed-1 showed that rule C (constant in-sample k) favours the fast own-vol book over rule X
(expanding k re-solved monthly) even with no edge, but its synthetic expectation for #347's 26
markets (pooled G about +0.013) is far below the real +0.047 (mean of the 26 per-market G), and
#347's 8 currencies (about 50 years, where the length effect is about +0.005) show +0.040.

- **(A)** Does a data model where returns depend on volatility, fitted to each real market,
  reproduce the real gaps, including the 50-year currencies?
- **(B)** Under the null, is rule X's monthly re-solved expanding k itself a handicap for the fast
  book? Its reviewer noted that rule-X and rule-C levels cannot tell "rule C flatters" from "rule
  X handicaps"; an oracle constant k separates the two.

G = (Sharpe under C minus Sharpe under X of `fc-ewma10`) minus (the same for `slow-d`), as in
rulec-speed-1.

## Prediction (written before any number)

(A) The fitted leverage effects are small outside a few commodities (gamma near 0 for bonds and
currencies, see the table) and the fitted drift terms are mostly within 2 t, so I expect both
models to give pooled G close to rulec-speed-1's +0.013 (perhaps +0.01 to +0.025), well below
+0.047: "does not reproduce", with the real values as a whole above the models' 95th percentile.
The vol-shock drift (negative and up to t -4.7 in several currencies) is the one term that could
move G for the currencies; I expect it to move their mean G by less than 0.013.
(B) Most of the null G is rule C flattering (C - K* positive), with a smaller rule-X handicap
(K* - X) at 10-13 years; a rolling window makes X worse on stationary series; a yearly re-solve
and three more years of history help a little (below 0.013); a 3-year warm-up (flat 0.66 share
until then) is a different book and is shown only.

## Design (fixed)

**Books: #347's code, imported unchanged.** Per series: `fastcap_stocks1.market_frame`,
`scored_window`, `build_books` (rule C: `slow-d`, `fc-ewma10`, `rs-42`), rule X as in
`fastcap_nonstock1.run_market` (`kfair1.expanding_k_x` + `kfair1.x_share` at 0.66, `rs-42` from
the two X shares). `rulecspeed2.books_cx` equals `run_market`'s books (test; and on the 26 real
series it reproduces #347's JSON exactly). Synthetic null series for B are rulec-speed-1's
(`rulecspeed1.synthetic`, `iid`, `garch`, `garch-slow`).

### Part A: fitted volatility-dependent models on the 26 markets

Each market's own daily returns of #347's series (own dates, own length, up to 2025-10-31), one
fit per market:

- **`gjr`** (leverage effect): r_t = mu + e_t, h_t = omega + (alpha + gamma 1[e_{t-1} < 0])
  e_{t-1}^2 + beta h_{t-1}, e_t = sqrt(h_t) z_t, z standardised Student t with nu df; maximum
  likelihood (L-BFGS-B, three starts, persistence alpha + gamma/2 + beta < 0.9995), h_0 = the
  sample variance.
- **`gjr-edge`** (time-varying drift tied to volatility): the same volatility, drift
  mu_t = a + b1 (h_t / hbar - 1) + b2 log(h_t / mean of h over the previous 252 sessions), b1 the
  volatility level, b2 the volatility shock; second stage, weighted least squares of r_t on the
  fitted h (weights 1/h), hbar the fitted mean of h.

Simulation: the same number of returns on the market's own dates, z drawn fresh, the drift and
the GJR recursion as fitted (h starts at h_0); daily returns floored at -0.9 (counted). 100 draws
a market and model (seeds `SeedSequence([20261208, 1, market, model, draw])`). Parameters
(fitted before this card; full values in `results/rulec-speed-2-fits.json`; mu and a in basis
points a session, b1 and b2 in basis points a session per unit of regressor, t in brackets):

| Market | group | sessions | mu (bp/day) | alpha | gamma | beta | persistence | nu | a (bp/day) | b1 (t) | b2 (t) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| UST2 | usb3 | 12351 | +0.07 | 0.056 | -0.006 | 0.946 | 0.9994 | 5.0 | +0.35 | +0.39 (+2.4) | +0.04 (+0.3) |
| UST10 | usb3 | 15943 | -0.31 | 0.120 | +0.017 | 0.871 | 0.9993 | 5.9 | +0.59 | +1.32 (+2.5) | -0.29 (-0.5) |
| UST30 | usb3 | 12173 | +0.31 | 0.054 | -0.011 | 0.951 | 0.9995 | 6.3 | +1.41 | +0.29 (+0.2) | +0.32 (+0.2) |
| FX-JPY | fx8 | 13214 | -1.70 | 0.057 | -0.006 | 0.946 | 0.9994 | 5.0 | -0.28 | -0.48 (-0.5) | +1.63 (+2.1) |
| FX-GBP | fx8 | 13214 | +1.69 | 0.060 | +0.006 | 0.936 | 0.9995 | 5.7 | -0.09 | +1.92 (+1.7) | -2.98 (-3.6) |
| FX-CHF | fx8 | 13214 | -1.06 | 0.062 | -0.013 | 0.941 | 0.9968 | 5.8 | +0.32 | -0.99 (-0.8) | +2.29 (+1.8) |
| FX-CAD | fx8 | 13214 | -0.20 | 0.062 | +0.056 | 0.909 | 0.9990 | 5.4 | +0.01 | +0.67 (+1.3) | -0.60 (-1.1) |
| FX-AUD | fx8 | 13213 | +1.56 | 0.149 | +0.043 | 0.826 | 0.9974 | 5.9 | -0.24 | +2.38 (+2.2) | -2.53 (-4.7) |
| FX-NZD | fx8 | 13001 | +2.17 | 0.107 | -0.007 | 0.895 | 0.9988 | 5.4 | +0.43 | +3.12 (+2.6) | -1.51 (-2.5) |
| FX-SEK | fx8 | 13213 | -0.07 | 0.078 | -0.007 | 0.925 | 0.9995 | 5.7 | -0.50 | +2.03 (+1.7) | -1.87 (-1.9) |
| FX-NOK | fx8 | 11731 | +0.21 | 0.049 | +0.020 | 0.938 | 0.9969 | 6.8 | +0.11 | +2.52 (+1.8) | -2.30 (-1.6) |
| IBGS | egb3 | 4560 | +0.40 | 0.132 | -0.039 | 0.887 | 0.9994 | 4.4 | +0.32 | +0.48 (+2.1) | -0.06 (-0.6) |
| IBGM | egb3 | 4556 | +2.23 | 0.057 | -0.007 | 0.941 | 0.9945 | 6.3 | +0.96 | -0.85 (-0.9) | -0.37 (-0.4) |
| IBGL | egb3 | 4559 | +3.37 | 0.050 | -0.004 | 0.950 | 0.9974 | 6.7 | +1.12 | -5.33 (-2.7) | +1.13 (+0.5) |
| GLD | com12 | 5271 | +5.29 | 0.065 | -0.038 | 0.950 | 0.9957 | 5.5 | +4.79 | +0.41 (+0.1) | +2.14 (+0.6) |
| SLV | com12 | 4909 | +5.01 | 0.048 | -0.020 | 0.959 | 0.9979 | 4.6 | +4.71 | +4.50 (+0.8) | +4.20 (+0.7) |
| PPLT | com12 | 3978 | -0.17 | 0.046 | -0.011 | 0.954 | 0.9942 | 9.5 | +0.52 | +12.19 (+2.1) | -9.57 (-1.3) |
| PALL | com12 | 3978 | +8.77 | 0.067 | -0.008 | 0.928 | 0.9916 | 7.6 | +4.70 | +2.14 (+0.3) | -3.96 (-0.5) |
| USO | com12 | 4922 | +4.14 | 0.043 | +0.069 | 0.908 | 0.9861 | 8.9 | -2.55 | -0.26 (-0.0) | -7.30 (-1.4) |
| UNG | com12 | 4666 | -8.69 | 0.072 | +0.004 | 0.924 | 0.9986 | 6.9 | -8.57 | -8.63 (-0.8) | +0.21 (+0.0) |
| UGA | com12 | 4448 | +5.03 | 0.023 | +0.059 | 0.938 | 0.9901 | 9.6 | +1.73 | +7.36 (+1.2) | -10.53 (-1.6) |
| CPER | com12 | 3510 | +1.83 | 0.134 | +0.025 | 0.587 | 0.7335 | 3.6 | +4.11 | +7.21 (+1.2) | +10.94 (+1.6) |
| CORN | com12 | 3874 | -2.74 | 0.053 | +0.024 | 0.923 | 0.9883 | 6.3 | +0.88 | +4.60 (+0.9) | +5.51 (+1.0) |
| WEAT | com12 | 3551 | -7.47 | 0.062 | -0.014 | 0.925 | 0.9801 | 10.5 | -2.04 | -5.38 (-0.7) | +16.33 (+1.8) |
| SOYB | com12 | 3551 | -0.77 | 0.057 | -0.000 | 0.926 | 0.9821 | 6.5 | +1.68 | -2.80 (-0.5) | +10.93 (+1.6) |
| CANE | com12 | 3551 | -3.58 | 0.059 | -0.009 | 0.917 | 0.9709 | 6.1 | -0.56 | -8.20 (-0.9) | +12.54 (+1.2) |

### Part B: rule-X variants and an oracle k under the null

rulec-speed-1's null cells: `iid`, `garch`, `garch-slow` x 10, 13, 16, 19, 30, 50 scored years, 100
draws a cell (seeds `SeedSequence([20261208, 2, cell, draw])`). Each draw simulates L + 2.1 + 3
years; the **base series** is its last L + 2.1 years (as in rulec-speed-1) and every book is
scored on the base series' scored window. For `fc-ewma10` and `slow-d`:

| Rule | k |
|---|---|
| C | `build_books` (constant in-sample k, realised share matched) |
| X | `kfair1.expanding_k_x` (365-day warm-up, monthly, expanding) |
| X-warm3 | `kfair1.expanding_k_x(warm_days=1096)`: first k after 3 years of own sigma; share 0.66 before (a different book in the first scored years; shown) |
| X-hist3 | `kfair1.expanding_k_x` on the full series: 3 more years of the book's own sigmas before the window (same window, same returns) |
| X-roll3 | as X but each monthly solve uses only the sigmas of the last 1,096 calendar days |
| X-year | as X for the first solve, then re-solved only at the first step of each January |
| K* | oracle constant k: `fastcap1.solve_k` (target 0.66) on every finite sigma of one 300-year null path of the same DGP, a separate seed (what X's expanding k tends to with unlimited history) |

Quantities per draw and book: Sharpe (`fastcap1.sharpe`) under each rule, mean share, S_v - S_X;
pair (fast minus slow) of S_v - S_X, of S_C - S_v and the split **G = (C - K*) + (K* - X)**.
Per cell: mean, SD, SE, 5th / 95th percentile.

## What counts as material, and the readings (fixed now)

The line is rulec-speed-1's **0.013** (half of kfair-1's largest same-rule gap); "material" =
mean above 0.013 and above 2 SE.

**A, per model:** pooled = mean over the 26 markets of one draw each (and per group); the
distribution over 100 draws against the real mean (+0.048 all (rulec-speed-1 quoted +0.047), +0.041 fx8, +0.073 com12).
- **Reproduces** if the real pooled G and the real fx8 mean both lie between the model's 5th and
  95th percentile; **partly** if one of the two does; **does not** if neither.
- **Explains a material part beyond history length** if the model's mean pooled G is at least
  0.026 (rulec-speed-1's +0.013 plus the line).
- Count of markets whose real G lies above their own 95th percentile (about 1.3 of 26 expected by
  chance); and the real cross-market SD of G against the model's (dispersion check, descriptive).

**B, on the 12 short cells (3 DGPs x 10-19 years) and the `garch-slow` cells:**
- **Rule X handicaps the fast book** if pair K* - X is material in `garch-slow` at 10-19 years and
  in at least 8 of the 12 short cells; **rule C flatters** if pair C - K* is material on the same
  terms; **both**, **neither** or **mixed** as it comes.
- A variant v is **fairer** than X if pair v - X is material on the same terms (it shrinks the
  rule-C gap by more than the line); **worse** if pair X - v is; **no material change** otherwise.

## What would change an old verdict (stated in advance: expected none)

Nothing is re-scored. Rule X stays the headline (`docs/DECISIONS.md`, 2026-12-02); every old
verdict was judged under its card's rule and stands. Part A can only explain #347's labelled
rule-C check, which decided nothing. Part B could at most motivate a proposal for **future** cards
(a fairer rule X, or a rule-C allowance), which the lead decides; it does not re-open any record.
Counts unchanged: no `variant`, no gate, no mechanism.

## Logging

Five `note` rows in `research/tries.md` (part A: `gjr`, `gjr-edge`; part B: `iid`, `garch`,
`garch-slow`); Sharpe, return, drawdown and turnover cells `-`. Code `research/lib/rulecspeed2.py`,
tests `tests/test_rulecspeed2.py`, tables `research/results/rulec-speed-2.md` (+ `.json`, fits
`-fits.json`), record `research/rulec-speed-2.md`. If the full run would take over 60 minutes
with 4 workers, part A drops to 60 draws before any number is seen (the timing run says about 30
minutes).

## Caveats known now

- Fitted parameters are point estimates; the drift terms are mostly within 2 t, so `gjr-edge`
  plants whatever noise the fit picked up (in sample on the same data the real G comes from).
- Persistence is close to 1 for the bonds and currencies (0.997-0.9995), so the simulated
  volatility wanders like a slow level; CPER's fit is unusual (persistence 0.73, nu 3.6).
- Neither model has trends (autocorrelated drift), the `tsmom12` sleeve's actual source of
  profit; a sign pattern beyond these models stays unexplained by construction.
- The 26 markets share shocks; the pooled draws treat them as independent.
