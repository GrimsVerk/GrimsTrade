# trend-dgp-1: neither fitted trends nor the real returns' own within-year dependence explain the real rule-C gap (post hoc, methods)

Lane `trend-dgp-1` (DEEPER, methods; rulec-speed-2 follow-up), 2026-12-07 (UTC). Branch
`trend-dgp-1`, PR #386. **Post hoc**: the question and both explanations were raised after
seeing #347's per-market gaps and the tables of rulec-speed-1 and rulec-speed-2; the monthly
fitting horizon was chosen after seeing a daily fit (returns only, no book; disclosed on the
card). Research only: fake money, synthetic and resampled series built from the cached data of
#347's 26 markets (US Treasuries and currencies from the macro cache; 15 ETF closes copied from
rulec-speed-2's git-ignored `research/data/adj/`, 5.7 MB, read as they are, **no Yahoo
request**). CPU only (4 workers, BLAS threads 1, about 560 MB RSS in all), one run of 21 minutes
(20:15-20:36 UTC, `--draws 60 --log`). No change to the gym, the daily runner, the scoreboard,
the workflows, the live strategies or the paper book. Nothing after 2025-10-31 read; the
held-out year untouched. Card (pushed at 20:15 UTC before any number of the test):
[`cards/trend-dgp-1.md`](cards/trend-dgp-1.md). Tables:
[`results/trend-dgp-1.md`](results/trend-dgp-1.md) (+ `.json`; fitted parameters and block
lengths `results/trend-dgp-1-fits.json`). Code: `lib/trenddgp1.py` (imports rulec-speed-2's
`rulecspeed2` for the books, G, the GJR fit and the summaries, unchanged; the lane started from
a byte-identical copy of branch commit 8629641 before #382 merged); tests
`tests/test_trenddgp1.py`.

**Nothing is re-scored.** Every old verdict stands as written (as the card said in advance).

## The answer on one screen

G = mean over #347's 26 markets of (C - X Sharpe of `fc-ewma10`) - (C - X Sharpe of `slow-d`);
real **+0.048** (currencies fx8 +0.041). No arm's expected G reaches the card's 0.026 line
("a material part beyond history length"); all four land at +0.016 to +0.024, about half the
real value, a little above rulec-speed-1's history-length +0.013 and rulec-speed-2's
volatility models (+0.014 / +0.015).

| Arm | model mean G (SE) | 5% / 95% | real pct | fx8 mean | fx8 5% / 95% | real fx8 pct | markets above own 95th | reading |
|---|---:|---|---:|---:|---|---:|---:|---|
| `ar-drift` (AR(1) drift on GJR) | +0.021 (0.002) | -0.009 / +0.048 | 95 | +0.018 | -0.007 / +0.043 | 88 | 10 of 26 | **partly**, no material part |
| `ms-drift` (switching drift on GJR) | +0.024 (0.002) | -0.001 / +0.053 | 90 | +0.019 | -0.006 / +0.044 | 88 | 6 of 26 | **reproduces**, no material part |
| `sb-252` (block bootstrap, mean 252) | +0.022 (0.002) | -0.003 / +0.044 | 95 | +0.013 | -0.006 / +0.033 | 100 | 8 of 26 | **does not**, no material part |
| `sb-pw` (block bootstrap, Politis-White) | +0.016 (0.002) | -0.011 / +0.042 | 97 | +0.010 | -0.007 / +0.026 | 100 | 10 of 26 | **does not**, no material part |

- **(A) Trends: not the explanation.** Fitted monthly trends (AR(1) or two-state switching drift,
  half-lives 5-16 months) raise the expected pooled G from rulec-speed-2's +0.014 to +0.021 /
  +0.024, under the line. The trend-strength check passes: the trend arms' sleeves earn **more**
  than the real one (pooled rule-X Sharpe of `slow-d` +0.236 / +0.248 against the real +0.218;
  of `fc-ewma10` +0.216 / +0.226 against +0.155), so this is not a model with too-weak trends.
  `ms-drift` "reproduces" by the card's terms only because its pooled distribution is wider
  (real at its 90th and 88th percentile), not because it moves the centre: read it as "trends
  make the real gap less unusual", not as "trends produce it". `ar-drift`'s "partly" is a
  knife edge (real pooled +0.0477 against a 95th percentile of +0.0476).
- **(B) The real dependence within a year: carries about half.** A stationary bootstrap of each
  market's own returns with year-long mean blocks gives +0.022 (the currencies only +0.013,
  real +0.041 above all 60 draws); with the data-driven Politis-White blocks (3-309 sessions)
  +0.016. So the returns' own distribution and their dependence within about a year give about
  what history length plus volatility give; **the rest of the real gap depends on the order of
  each history beyond a year (decade-scale volatility or trend regimes, how the early sample
  differs from the late one) or on chance**. The card's reading for this outcome is "does not,
  mean near +0.013" (here +0.022, between that and the 0.026 line).
- **The card's prediction was right for A and for `sb-252`'s level** (expected +0.01 to +0.025
  for the trend arms, "does not reproduce"; +0.02 to +0.035 for `sb-252`, "partly or does
  not"); it did not foresee that `ms-drift`'s wider spread would reach "reproduces".

## What it shows (descriptive)

- **The same markets are unexplained in every model.** Real G above its own 95th percentile in
  all four arms: UST10 (+0.118; arms +0.004 to +0.018), UST30 (+0.098), FX-GBP (+0.121), FX-SEK
  (+0.082), USO (+0.112) and CPER (+0.234); all but USO also in both of rulec-speed-2's models
  (USO at the 87th percentile of its `gjr-edge`); in three of four arms also FX-CHF and FX-NOK.
  Below the 5th percentile: IBGS (-0.235) in all four (and in rulec-speed-2's `gjr`; 6th
  percentile of its `gjr-edge`), FX-AUD (-0.075) in three. (Corrected at review: the first
  version said all six were above the 95th in both of rulec-speed-2's models.) The US bond group (real +0.073) is at the 100th percentile of every arm;
  the euro bond group (real -0.061) at the 0th-3rd. The real gaps are more spread out than every
  arm's (cross-market SD 0.109 against 0.065-0.085; 82nd-95th percentile).
- **Those markets are not the ones with the strongest fitted trends.** UST2, FX-JPY and FX-NZD
  have the largest AR likelihood ratios (23-34) and are not outliers; UST30 and CPER have weak or
  no fitted trend (LR 5.6 and 0.0) and are. A trend of the fitted kind does not line up with
  where the real gap is large.
- **Bootstrap block length matters for the sleeve, less for G.** `sb-252` keeps most of the
  sleeve's real profit (pooled X Sharpe `slow-d` +0.181 against +0.218), `sb-pw` keeps about
  half (+0.123): short blocks cut the 12-month trend. G moves less (+0.022 against +0.016).
- **Under rule X the real fast book trails the slow one by more than in the trend arms**: pooled
  rule-X Sharpe fast minus slow -0.063 real against -0.020 / -0.022. That fits a large real G
  (rule X costs the real fast book more), and neither trend model reproduces its size.
- Floored simulated returns: 125 in `ar-drift` and 20 in `ms-drift` over all series (mostly the
  near-unit-persistence GJR markets, as in rulec-speed-2); none in the bootstrap arms. Every
  draw had a scored window (60 kept per market and arm).

## Readings by the card

- **A, `ar-drift`: partly reproduces** (pooled real just above the 95th percentile, fx8 at the
  88th); **no material part** beyond history length (+0.021 < 0.026). Trend-strength check
  passed (sleeve earns more than the real one).
- **A, `ms-drift`: reproduces** (90th and 88th); **no material part** (+0.024 < 0.026).
  Trend-strength check passed.
- **B, `sb-252`: does not reproduce** (95th, fx8 100th); **no material part** (+0.022).
- **B, `sb-pw`: does not reproduce** (97th, 100th); **no material part** (+0.016); shown against
  `sb-252`.
- **Old verdicts: none changes** (stated in advance). Rule X stays the headline; nothing
  re-scores a record.

## Card against run (deviations and disclosures)

- None in arms, fits, draws (60, as carded from the timing run), seeds or readings. One run.
- The GJR parameters were refitted with rulec-speed-2's code and equal its published fits
  (max difference 0).
- After the fit and before the card the code was reformatted (ruff) and one return annotation
  added; no change to what it computes.
- #382 merged to main while the card was being written; the lane's copy of `rulecspeed2.py` was
  byte-identical (blob b1e5de1), so the merge changed no code.

## Counts

4 `note` rows in `tries.md` (one per arm). No `variant`, no gate, no mechanism; the bar is not
approached; `register/BAR.md` not edited.

## Caveats

- In sample: trend parameters and block lengths come from the same returns as the real G.
- Two-stage fits (GJR first, then the drift with Gaussian errors), monthly horizon chosen after
  seeing a daily fit; three GJR fits sit at the 0.9995 persistence cap (UST30, FX-GBP, FX-SEK)
  and three more at 0.9993-0.9994, so those markets' simulated volatility wanders; several
  switching fits sit at a parameter bound (SLV, PPLT, USO, UGA, CORN, WEAT).
- 60 draws: the 5th / 95th percentiles rest on about 3 draws a tail; `ar-drift`'s "partly" and
  `ms-drift`'s "reproduces" could flip with more draws. The robust result is the level of the
  means (+0.016 to +0.024, SE 0.002), all under the line and about half the real value.
- The bootstrap draws share the real marginal distribution and long pieces of the real path, so
  they are not independent of the real G; the pooled distributions treat the 26 markets as
  independent although they share shocks, which overstates how unusual the real values are.
- Only Sharpe is covered.

## Do not redo

AR(1) latent drift and two-state switching drift, fitted per market on 21-session sums on top of
rulec-speed-2's GJR-GARCH-t, and stationary block bootstraps of each market's real returns (mean
block 252 sessions; Politis-White on squared returns), 60 draws a market and arm on #347's 26
markets: expected pooled G +0.021 / +0.024 / +0.022 / +0.016 against the real +0.048, none at the
0.026 line; the fitted trend sleeves earn more than the real one. UST10, UST30, FX-GBP, FX-SEK
and CPER (high) are outliers in all six models tried so far (these four arms and rulec-speed-2's
`gjr` and `gjr-edge`); USO (high) and IBGS (low) in five of six (rulec-speed-2's `gjr-edge`: 87th
and 6th percentile).

## Follow-ups

- DEEPER (methods): the remaining candidates are order beyond a year and chance. A test of
  order: per market, split the history in halves and compare the real G with G on the halves
  swapped (or reversed in time), which keeps every within-half property and changes only the
  order; and a decade-scale volatility-trend check (does the k rule X learns early differ from
  the full-sample k mostly in the six outlier markets?).
- DEEPER (methods, low priority): the six outlier markets one by one: where in time their rule-C
  and rule-X fast books diverge (a cumulative-difference plot of C minus X Sharpe contributions).
- Note for the lead (no rule change proposed): the adopted reading guidance (rule-C vs rule-X gap
  of about 0.015-0.03 per market on short histories without edge) is not contradicted; on the 26
  real markets the excess over the expectation sits in a handful of bond, currency and commodity
  series, not spread evenly.

## Lead's calls (Desktop lead 2026-12-07, after review, reversible by the owner)

- The rule-C vs rule-X explanation line closes after this lane: history length (rulec-speed-1,
  +0.013), volatility dependence (rulec-speed-2, +0.014 / +0.015), fitted trends and a block
  bootstrap of the real returns (this lane, +0.016 to +0.024) all fall short of the real pooled G
  (+0.048). Rule X stays the headline rule; the reworded reading note (rulec-speed-2's lead's
  calls) stands.
- Only the cheap "order beyond a year" check (per market, real G against G with the two halves
  swapped or time-reversed) stays queued, LOW priority. The early-k check and the outlier
  divergence follow-up above are not queued; no trend-dgp-2.
- Counts unchanged (4 `note` rows; no variant, gate or mechanism). On main after #387 (wide-59),
  by `gate-null.md`: 135 mechanisms, 29 tested by a strategy, none passed; 96 gates, five
  kill-only passes; bar 0.10 / 135 = 0.00074.

## Review checks (2026-12-07, independent reviewer)

- Push order: card pushed 20:15:24 UTC, results 20:37:22. The daily-fit version of the code
  (a72c4bb, 20:11) wrote the fits file only after all 26 markets and `time` / `run` read that
  file, so the stopped daily fit could not have fed a book: the switch to 21-session sums was
  decided on returns only, as disclosed.
- Daily-fit arm (not carded, shown only): both trend models fitted on daily returns for UST10,
  FX-GBP, UST2 and FX-JPY (30 draws each) give per-market G at or below the monthly-fit arms
  (AR +0.010 / +0.006 / -0.001 / +0.018 against +0.004 / +0.009 / +0.010 / +0.046; switching
  +0.006 / -0.001 / +0.003 / +0.012 against +0.009 / +0.015 / +0.016 / +0.057). A daily-fit arm
  would not have raised the expected G toward the 0.026 line; if anything it would have moved
  `ar-drift` / `ms-drift` toward "does not reproduce". Not a material forking path for the
  conclusion.
- Re-run of one market per arm (first 20 of the 60 draws: `ar-drift` FX-GBP, `ms-drift` UST10,
  `sb-252` CPER, `sb-pw` IBGS) within 1 MC SE of the published means; the four pooled G's,
  percentiles, outlier lists and trend-strength numbers recomputed from the JSON match the
  tables.
