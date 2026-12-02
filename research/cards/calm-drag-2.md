# calm-drag-2: are fast-volatility spikes outside crashes false alarms, and does the trend state tell them apart?

Lane `calm-drag-2` (DEEPER, risk sizing; descriptive with one carded test), card written
2026-12-02 ~17:15 UTC **before any number of this lane was computed** (no trial run of any rule
or table below; the commit time is the record). Seen before writing: fastcap-1 (#253),
reshare-1 (#256), fastcap-stocks-1 (#266) records, cards and code (`lib/fastcap1.py`,
`lib/reshare1.py`, `lib/fastcap_stocks1.py`), pooled-1's loaders (`lib/pooled1.py`), calm-drag-1
(#203, record), the vol-reset-1 (#263) summary in `next-steps.md` and the kfair-1 PR text (#267,
open). Research only: fake money, cached keyless data (no download), no change to the gym, the
daily runner, the scoreboard, the workflows, the live strategies or the `own_vol_70` paper book.
Nothing after 2025-10-31 is read; the held-out year is not touched.

## What was tried before, and what is new here

- fastcap-1, reshare-1, fastcap-stocks-1: a fast (10-day EWMA) cap on the `tsmom12` sleeve cuts
  fast-crash losses but loses about 2-3 points a year of calm-day excess against slow own-vol
  (sigma52), and that "calm drag" decides its Sharpe (non-US 23: D -0.029, SE 0.032; 8 of 23
  markets ahead). Their reading, never measured directly: the cap cuts after volatility spikes
  that are **not** followed by losses.
- calm-drag-1 (#203) split a different drag: the **trend signal's** calm drag against holding
  (whipsaw exits of `tsmom12` itself), not the size of a risk cap. Not redone here.
- vol-reset-1 (own-vol reset frequency) and kfair-1 (in-sample constant k against expanding k for
  the existing books) are not touched: this lane's k rule is reshare-1's constant k, with one
  expanding-k sensitivity on its own new book only.

**New here:** (1) a direct measurement of the sleeve's forward return after fast-volatility
spikes, against non-spike days, and whether it depends on the 12-month trend state at the spike;
(2) one gate a fast cap could use (cut only when a spike meets a weak trend), tested once.

**Prior: low (about 10-15%).** Equity volatility spikes in rising markets tend to be followed by
normal or better returns (the calm drag itself says so); in weak trends the `tsmom12` signal is
close to exiting anyway, so the gate would mostly cut what the signal is about to cut. The pass
bar below asks the gated book to *beat* slow own-vol (no fast variant has done so on stocks), so
a death on G1 is the expected outcome.

## Data (all already in the local cache, as fastcap-stocks-1)

- **Test set `nonus23` (deciding):** pooled-1's 23 non-US stock indices (`pooled1.load_indices`):
  DEV13 and WIDE10, price indices in local currency, each from its own first day.
- **Shown only:** `dev13`, `wide10` separately; `us10`, the 10 French US industries
  (`pooled1.load_us10`; the US was seen by the earlier lanes). No ETFs, coins, bonds.

## Per market (fastcap-stocks-1's frame, imported unchanged)

`fastcap_stocks1.market_frame`: paper `tsmom12` on the index, bill rate 0, calendar-day grid;
sleeve forecasts `sigma52` and `ewma10` (half-life 10 days); scored window
`fastcap_stocks1.scored_window` (first 1st at least 371 days after the first invested day, to
2025-10-31, at least 5 years); fast-crash windows `fastcap_stocks1.counted(fastcap1.fast_falls)`
(15% below the 92-day high) and `fastcap1.calm_mask` (outside every window and its 91-day
rebound, outside the 2008 and 2022 slow windows).

## Definitions (fixed here)

- **Spike at D:** `ewma10(D) / sigma52(D) >= 1.5` (the sleeve's forecasts, data through D).
- **Trend state at D:** `m(D) = ln(index(D) / index(D - 365 days)) / s52(D)`, where `s52` is the
  index's own 52-week sigma (`fastcap1.sig52_series` on the index's daily returns, so it does not
  depend on whether the sleeve was invested). **Weak** if `m(D) < 0.5`, **strong** otherwise.
- **Forward return:** `F_h(D)` = sum of `log(1 + sleeve excess)` over calendar days
  `D + 2 .. D + 1 + h` (the cap's lag: decided on D, first full day D + 2), for `h` = 30, 91 and
  182 days (1, 3, 6 months). **Forward vol:** sd of the sleeve's daily excess over
  `D + 2 .. D + 92`, times sqrt(365).

## Part A, descriptive (no rule, no selection)

**Day populations** (per market, days D in the scored window with the sleeve invested at D,
both sleeve forecasts and `s52` finite, and `D + 183` inside the scored window, so every horizon
uses the same days):

- **A-calm (the question as asked):** D also on `calm_mask`. Caveat fixed now: the calm label is
  hindsight (a spike that turned into a 15% fall sits inside a window and is excluded), so A-calm
  is biased toward "spikes were false alarms". Reported because it is the calm drag's own domain.
- **A-all (ex ante, no hindsight):** every such day. The gate (Part B) can only use this view.

**Per market and population:** the mean of `F_h` and of forward vol in six groups: spike,
non-spike, spike & weak, non-spike & weak, spike & strong, non-spike & strong; the share of days
that are spikes; differences `Delta_h` = spike - non-spike (all), within weak, within strong, and
the interaction (within weak - within strong). A market enters a cell only if each of the two
groups compared has at least 20 days (count shown).

**Pooled:** the equal-weight mean of the per-market differences; SE by a joint stationary block
bootstrap of calendar days (the same resampled days D for every market, mean block 365 days,
1,000 draws, seed 0; forward windows overlap, so the long block); count of markets with
`Delta_h < 0`. Reading fixed now: "lower after spikes" means pooled `Delta_h < 0` by more than
one SE; "depends on the trend state" means the pooled interaction differs from 0 by more than one
SE. Description only: no row of Part A can be selected.

## Part B, the one carded test: a trend-gated fast cap

- **Gate at D:** spike(D) AND weak(D) (both as above, data through D).
- **Book `gc-ewma10` (variant):** target share `min(1, k / sigma_g(D))`, with
  `sigma_g = ewma10` on gate days and `sigma52` otherwise; decided daily, lag 2 calendar days,
  no-trade band 0.05, 5 bps a reset (`fastcap1.overlay`, as every book of fastcap-stocks-1).
- **Twin `slow-d` (baseline):** `min(1, k / sigma52)`, same settings.
- **References, shown only, never selectable (`note` rows):** `fc-ewma10` (plain fast cap; must
  reproduce fastcap-stocks-1: non-US 23 D -0.029) and `sc-ewma10` (spike-only gate: `ewma10` on
  every spike day, any trend; isolates what the trend condition adds).
- **k rule (reshare-1's):** per market and book, one constant k solved in-sample by bisection so
  the mean daily share over the scored window is 0.66 (`reshare1.match`). In-sample, the same for
  every book.
- **Tradable sensitivity (shown, but see the pass wording):** `gc-ewma10-x` and `slow-d-x` with
  an expanding k: re-solved on each 1st of a month from every finite past value of the book's own
  `sigma_g` (resp. `sigma52`) before that day, so that the mean of `min(1, k / sigma)` over those
  values is 0.66 (`fastcap1.solve_k`); share 0.66 until 365 such values exist; same scored window.

**Measures:** fastcap-stocks-1's (`fastcap1.measures`, `fastcap1.sharpe_diff`,
`fastcap_stocks1.pooled_se` with its joint calendar-day bootstrap, mean block 20 days, 2,000
draws, seed 0; 260-day block shown), plus the gate's share of scored days.

**Kill rule (decided on `nonus23`, `gc-ewma10` against `slow-d`), each condition kills alone:**

- **G1:** pooled D / pooled SE < 1.28 (the protocol's "beats its twin at p < 0.10", one-sided,
  normal approximation). A gate meant to remove the drag has to beat the twin, not tie it.
- **G2 (breadth):** d > 0 in fewer than 9 of the 23 markets (fastcap-stocks-1's K4).
- **G3 (insurance kept in net):** pooled crash + rebound sum (`crash_rebound`, peak to trough +
  91 over every counted window) below the twin's.

If none kills: "pass on non-US stock markets, **description only**". If the expanding-k
sensitivity then has pooled D <= 0, the pass is reported as "not robust to a tradable k". No live
change in any case (the live book holds coins; any pick would have to clear
`research/register/BAR.md`, which a risk dial cannot). Shown, never deciding: `dev13`, `wide10`,
`us10`, the references, the 260-day check, per-market rows, `gc-ewma10` against `fc-ewma10`.

## Counting (`tries.md`, appended by the run, first run only)

`gc-ewma10@nonus23` = `variant`; `slow-d@nonus23` = `baseline`; `gc-ewma10` and `slow-d` on
`dev13`, `wide10`, `us10`, and `gc-ewma10-x@nonus23`, `slow-d-x@nonus23` = `robustness`;
`fc-ewma10@nonus23` and `sc-ewma10@nonus23` = `note` (references, not selectable); one `note` row
each for Part A on `nonus23` (A-calm and A-all). Sharpe cell = mean per-market Sharpe; total and
drawdown = per-market medians; turnover = mean a year.

## Tests (offline, synthetic, `tests/test_calmdrag2.py`)

- Spike, trend state and gate at D do not change when returns after D change.
- `F_h(D)` sums exactly days D + 2 .. D + 1 + h.
- `sigma_g` equals `ewma10` exactly on gate days and `sigma52` elsewhere.
- The expanding k through day i does not change when sigmas after i change.
- The group differences and the joint bootstrap: a duplicated market gives the single market's
  pooled values.
- G1-G3 on hand-built inputs (each kills alone).
