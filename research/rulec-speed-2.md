# rulec-speed-2: volatility-dependent models do not reproduce the real rule-C gap; under the null most of the gap is rule X's handicap (post hoc, methods)

Lane `rulec-speed-2` (DEEPER, methods; rulec-speed-1 follow-up), 2026-12-07 (UTC). Branch
`rulec-speed-2`, PR #382. **Post hoc**: both questions were raised after seeing #347's per-market
gaps and rulec-speed-1's tables. Research only: fake money, synthetic series and the cached data
of #347's 26 markets (US Treasuries and currencies from the macro cache; 15 ETF closes copied
from #347's git-ignored `research/data/adj/` in an older lane worktree, 5.7 MB, read as they are,
**no Yahoo request**). CPU only (4 workers, BLAS threads 1, about 330 MB RSS in all), no change to
the gym, the daily runner, the scoreboard, the workflows, the live strategies or the paper book.
Nothing after 2025-10-31 read; the held-out year untouched. Card (pushed at 19:10 UTC before any
number of the test; clock line corrected in a second commit): [`cards/rulec-speed-2.md`](cards/rulec-speed-2.md).
Tables: [`results/rulec-speed-2.md`](results/rulec-speed-2.md) (+ `.json`; fitted parameters
`results/rulec-speed-2-fits.json`). Code: `lib/rulecspeed2.py` (imports #347's `fastcap1`,
`fastcap_stocks1`, `kfair1`, `reshare1` and rulec-speed-1's `rulecspeed1`, none edited); tests
`tests/test_rulecspeed2.py`. On the 26 real series the lane's books reproduce #347's published
per-market C and X Sharpe exactly (max difference 0).

**Nothing is re-scored.** Every old verdict stands as written (as the card said in advance).

## The answer on one screen

**(A) No.** Neither fitted model reproduces the real gaps. GJR-GARCH-t with a leverage effect
(`gjr`) gives an expected pooled G (mean over the 26 markets of the fast-minus-slow change from
rule X to rule C) of +0.014; adding a drift tied to the volatility level and to volatility shocks
(`gjr-edge`) gives +0.015. Both sit where rulec-speed-1's history-length expectation was
(+0.013). The real +0.048 lies at the 99th (`gjr`) and 96th (`gjr-edge`) percentile of the
models' pooled distributions, and the 8 currencies' real +0.041 at the 100th and 96th: **"does
not reproduce"** for both models by the card. Neither explains a material part beyond history
length (needed: +0.026). The fitted leverage effects are small outside a few commodities; the
vol-shock drift of the currencies moves their expected G from +0.004 to +0.011, under the line.
Nine of 26 real per-market gaps lie above their own model 95th percentile (about 1.3 expected by
chance), in both models; and the real gaps are more dispersed than the models' (cross-market SD
0.109 against 0.071-0.074, 94th-95th percentile).

**(B) Mostly rule X's handicap, and the tried variants do not remove it.** An oracle constant k
(K*, solved on a 300-year null path of the same DGP) splits the null pair gap G into rule C
flattering (C - K*) and rule X handicapping (K* - X). Over the 12 short cells (3 DGPs x 10-19
years) the pair split averages **+0.007 (C - K*) and +0.021 (K* - X)**: about three quarters of
the null gap is the monthly expanding k costing the fast book Sharpe, one quarter is the
in-sample constant. By the card's strict terms the reading is **mixed**: K* - X is material in
6 of 12 short cells (needed 8, and all four `garch-slow` cells; it is material there only at 10
years), C - K* in 0 of 12. The fast book's **own** K* - X is material in 11 of 12 short cells
(+0.021 to +0.063). None of the four rule-X variants is **fairer** by the card (pair v - X
material in at most one short cell each): a 3-year warm-up, 3 more years of history, a 3-year
rolling window and a yearly re-solve all leave the rule-C gap about where it was. **The card's
prediction for B was wrong**: it expected most of the gap to be rule C flattering.

| Null, pair (fast minus slow), mean over draws (SE) | 10 y | 13 y | 16 y | 19 y | 30 y | 50 y |
|---|---:|---:|---:|---:|---:|---:|
| `garch-slow` G = C - X | **+0.043** (0.010) | **+0.026** (0.009) | +0.014 (0.008) | **+0.020** (0.007) | **+0.017** (0.004) | +0.011 (0.003) |
| `garch-slow` C - K* (rule C flatters) | -0.003 (0.008) | +0.009 (0.008) | +0.000 (0.009) | +0.011 (0.004) | +0.002 (0.003) | +0.007 (0.003) |
| `garch-slow` K* - X (rule X handicaps) | **+0.046** (0.013) | +0.017 (0.012) | +0.014 (0.011) | +0.009 (0.007) | **+0.015** (0.004) | +0.004 (0.004) |
| `iid` K* - X | **+0.030** (0.009) | +0.015 (0.009) | **+0.033** (0.007) | **+0.019** (0.005) | +0.009 (0.004) | +0.007 (0.004) |
| `garch` K* - X | **+0.030** (0.012) | +0.010 (0.010) | **+0.018** (0.007) | +0.015 (0.009) | **+0.020** (0.005) | +0.001 (0.004) |

Bold: material (mean above 0.013 and above 2 SE). Part A, pooled:

| Model | real pooled G | model mean (5% / 95%) | real pct | real fx8 | model fx8 (5% / 95%) | real pct | markets above own 95th |
|---|---:|---|---:|---:|---|---:|---:|
| `gjr` | +0.048 | +0.014 (-0.013 / +0.039) | 99 | +0.041 | +0.004 (-0.015 / +0.026) | 100 | 9 of 26 |
| `gjr-edge` | +0.048 | +0.015 (-0.006 / +0.042) | 96 | +0.041 | +0.011 (-0.013 / +0.036) | 96 | 9 of 26 |

## What it shows (descriptive)

- **Part A, where the models miss.** Above their own 95th percentile in both models: UST10,
  UST30, FX-GBP, FX-SEK, FX-NOK, CPER, CORN, CANE; in one model each USO (`gjr`) and SOYB
  (`gjr-edge`). Below the 5th: FX-AUD (-0.075) in both and IBGS (-0.235) in `gjr`. So the
  real gaps are both larger on average and more spread out, in either direction, than volatility
  paths and volatility-tied drifts of this form produce. What the models lack is trend
  (autocorrelated drift), the `tsmom12` sleeve's actual source of profit: when trends pay
  relative to the fast forecast's volatility is a sign pattern neither model contains, as
  rulec-speed-1's random-sign `real4` runs already suggested for four ETFs.
- **Part A, the fit.** Leverage gamma is near 0 or slightly negative for bonds and currencies and
  positive for USO, UGA, CAD, AUD (0.04-0.07); persistence is 0.994-0.9995 for bonds and
  currencies (slowly wandering volatility), 0.97-0.999 for the commodities except CPER (0.73). The
  drift terms are mostly within 2 t; the vol-shock term b2 is negative in six currencies (t -1.1
  to -4.7). Floored simulated returns (at -0.9): 0 to 85 a market over its 100 series of thousands of
  sessions each, mostly UNG (both models) and UST30 (`gjr-edge`) (near-unit persistence lets a
  simulated volatility path wander to extreme levels in a few series; kept as carded, not
  investigated further).
- **Part B, the handicap is estimation of k from a short own history, not its schedule.** Rule
  X's fast book under the null has Sharpe -0.07 to -0.10 at 10 years; the same forecast with the
  oracle k has -0.03 to -0.05, and rule C -0.00 to -0.04 (SE 0.03 each; the paired differences
  are what is established). Waiting longer for the first k (warm3), adding three years of history
  (hist3), using only recent sigmas (roll3) or re-solving yearly (year) each move the fast book by
  -0.012 to +0.035 at 10-19 years, mostly within 2 SE; only K* (unlimited history) closes the gap.
  The slow book also loses under X (own K* - X +0.009 to +0.023 at 10-19 years), less than the
  fast one. Why an unbiased but noisy k costs Sharpe (rather than only adding noise) is not
  decomposed here; the k path's correlation with the realised volatility level is the obvious
  candidate.
- **Exposure.** K* books hold mean shares 0.62-0.67 (fast) and 0.69-0.71 (slow) after band and
  lag, close to rule X's 0.65-0.68 and 0.69-0.71; rule C holds 0.66 by construction. The K*
  comparison is therefore not an exposure artefact of more than about 0.03 of share.
- **rulec-speed-1's reading, re-read.** Its "rule C flatters a fast book on short histories" is
  right about the C-X gap but mostly for the other reason: against an oracle the constant
  in-sample k adds +0.007 a pair at 10-19 years (not material in any short cell), while the
  monthly expanding k takes about +0.021. The lead's adopted reading guidance (a rule-C check on
  fewer than 20 years favours the fast book by about 0.015-0.03 per market against rule X) is
  unchanged in size; only its attribution moves (reworded by the lead, see "Lead's calls").

## Readings by the card

- **A, `gjr`: does not reproduce** (pooled 99th, fx8 100th percentile); **no material part**
  beyond history length (+0.014 < 0.026).
- **A, `gjr-edge`: does not reproduce** (96th and 96th); **no material part** (+0.015 < 0.026).
- **B, split: mixed** (K* - X material in 6 of 12 short cells, in `garch-slow` only at 10 years;
  C - K* material in none).
- **B, variants:** X-warm3, X-hist3, X-roll3, X-year: **no material change** (none fairer, none
  worse by the card's terms).
- **Old verdicts: none changes** (stated in advance). Rule X stays the headline; nothing here
  re-scores a record.

## Lead's calls (Desktop lead 2026-12-07, after review; reversible by the owner)

- The adopted rule-C reading note (rulec-speed-1) is **reworded**, as descriptive guidance, not
  a rule: "for fast-vs-slow pairs on fewer than 20 years, the rule-C vs rule-X gap is expected to
  favour the fast book by about 0.015-0.03 per market even without edge, mostly from rule X's
  short-history handicap (rulec-speed-2) and partly from rule C's in-sample k; a rule-C pass
  within that distance of the line is no evidence, and a rule-X fail within it is only weak
  evidence against the fast book".
- Rule X stays the headline rule (`docs/DECISIONS.md`, 2026-12-02); no rule change.
- Counts unchanged by this lane. Main after #381: 134 mechanisms, 94 gates, bar 0.10 / 134 =
  0.00075 (the "133 / 92" of older entries is stale; committed `tries.md` rows not edited).

## Card against run (deviations and disclosures)

- None in models, books, variants, draws (100 a market and model in A; 100 a cell in B, no switch
  needed: run 19:11-19:46 UTC, one run, `--log`) or readings.
- `garch` 10 years: 2 of 100 series had no 5-year scored window and were dropped (counted in the
  JSON); every other part-B cell kept 100.
- Part A, `gjr` on WEAT: 4 of 100 simulated series gave no 5-year scored window and were dropped
  (WEAT's `kept` 96 in the JSON; the pooled draws average the other 25 markets for those 4
  draws); every other market and model kept 100.
- X-hist3's longer series gives the same sleeve returns in the scored window as the base series
  (checked per draw: max difference 0).
- The card's real pooled number: rulec-speed-1 quoted +0.047; the exact mean of #347's 26
  per-market G is +0.0477 (shown as +0.048).
- Lint after the run: the code was reformatted (line wrapping, a default-argument binding in a
  summary helper, a renamed loop variable); no change to what it computes. The run used the code
  as committed in the card commit.

## Counts

5 `note` rows in `tries.md` (part A `gjr`, `gjr-edge`; part B `iid`, `garch`, `garch-slow`). No
`variant`, no gate, no mechanism; the bar is not approached; `register/BAR.md` not edited.

## Caveats

- Fitted parameters are point estimates on the same data the real gaps come from; the drift
  terms are mostly noise-level, so `gjr-edge` is one plausible vol-tied drift, not the only one.
- Neither model has trends or regime switches; "does not reproduce" says the real gaps need more
  than volatility dynamics and volatility-tied drift, not what they need.
- The pooled distribution treats the 26 markets as independent; markets share shocks, so the real
  values' percentiles overstate how unusual they are somewhat.
- K* comes from one 300-year path per DGP (its own sampling error in k is small next to a
  10-year expanding k's, but not zero).
- Only Sharpe is covered; exposure-sensitive conditions are not.

## Do not redo

GJR-GARCH-t (leverage effect) and GJR-GARCH-t with a drift tied to the volatility level and to
volatility shocks, fitted per market to #347's 26 markets, simulated on each market's own dates
(100 draws): neither reproduces the real rule-C-minus-rule-X gaps (pooled +0.014 / +0.015 against
+0.048; currencies +0.004 / +0.011 against +0.041). Under the null, an oracle constant k splits
rulec-speed-1's pair gap into about +0.007 rule C flattery and +0.021 rule X handicap at 10-19
years; a 3-year warm-up, 3 more years of history, a 3-year rolling window and a yearly re-solve do
not remove the handicap.

## Follow-ups

- DEEPER (methods): a DGP with trends (regime-switching or AR drift in the sleeve's underlying),
  fitted to the 26 markets, is the remaining candidate for the real gaps; or a block bootstrap of
  the real returns to put a sampling band on each real G without a model.
- DEEPER (methods, low priority): why a noisy but unbiased expanding k costs Sharpe under the null
  (correlation of the k path with the volatility level; a shrunk k toward a cross-market prior as a
  fairer rule X on short histories).
- Note for the lead (no rule change proposed): the adopted reading guidance stands in size; its
  wording "rule C flatters" could say "the gap between the rules favours the fast book", since
  most of it is rule X's handicap. Done: see "Lead's calls" above.
