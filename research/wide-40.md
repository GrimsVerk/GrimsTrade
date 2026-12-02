# wide-40: Wright's level claim on W66's panel: no fresh tradable outcome, and no level relation (no gate)

Lane `wide-40` (WIDER), 2026-12-02 (UTC, from about 22:00). Follow-up 1 of wide-39 (#291, W66):
Wright (2011) tested inflation uncertainty against term-premium **levels**, not realised bond
returns; every return-based version here (W24, W60, W63, W66) failed. Branch `wide-40` (from
`main` a8bbfcc), PR into `main`. Research only: fake money, keyless cached data (no new download,
0 bytes), no change to the gym, the daily runner or the live strategies. Train only: no return
and no CPI after 2025-09.

- Card [`cards/wide-40.md`](cards/wide-40.md), pushed before any number (9c04afc, 22:01:01 UTC).
  The card decided **no gate** and gave the reason before any number (below).
- Code `research/lib/wide40.py` and offline tests `tests/test_wide40.py` (3) pushed before the
  run (d5bf714, 22:02:34 UTC); then one run, no code change after it. `research/lib/wide39.py`
  and `tests/test_wide39.py` are copied byte-for-byte from #291's branch (not yet on `main`); if
  #291 merges first, git sees identical adds.
- Output [`results/inflation-uncertainty-level.md`](results/inflation-uncertainty-level.md)
  (statistics only).

## Result 1 (the card's argument, written before any number): no honest fresh tradable outcome

A term premium is, by definition, the long bond's expected excess return over rolling bills. On
this panel (one long yield, the OECD 10-year, and one 3-month rate per country) every position
that Wright's level claim implies pays the realised relative 10-year excess over bills, which is
W66's outcome y:

1. Hold the bond where uncertainty is high: W66 itself (own-detrended dose t -1.59, gated, dead;
   level dose t -0.40, W66's shown cell).
2. Hold it where the spread is high *because of* uncertainty (spread instrumented by the dose):
   with country dummies the fitted spread is a + pi * D, so the payoff regression is W66's
   reduced form rescaled; its Anderson-Rubin test *is* W66's t.
3. Hold the spread's mean reversion (high uncertainty, high spread, then a carry plus a capital
   gain): the payoff is again y.
4. "Earn the relative carry" (the spread, or the carry realised over the window): a yield level,
   a price; no position collects it without the same bond's capital change. Not an admissible
   outcome (F2 reading of the brief).
5. A duration-neutral curve trade would isolate the long-end premium, but the cache has no mid
   maturities for these countries.
6. Wright's horizon (the bond's life, about ten years) leaves about three non-overlapping
   outcomes per country; 24-36 month horizons overlap W66's seen 6- and 12-month outcomes.

**So Wright's level claim has no fresh tradable test on this panel; its tradable consequence is
W66's, already dead. This is the lane's result (a valid negative); no gate id was taken.** F1
passes (a risk premium); F2 passes for the dose (built from CPI prints); a spread or carry
outcome is a price, not a payoff.

## Result 2 (descriptive, fixed on the card): the level relation is not there either

Same 2,461 W66 gate rows (JP, GB, CH, CA, DE, SE, NO; 1991-01 .. 2024-07), same doses: D
(own-detrended, SD 0.077) and L (level, demeaned across countries, SD 0.189). Shared-phase null
of the own dose: `wide39.shared_phase`, 1,000 draws, seed 6768. Shifted rank: 1 = most positive
of 41.

| Cell | dose | b | DK t | shifted rank | shared-phase pct | P(abs t >= 2) | 95% abs t |
|---|---|---:|---:|---:|---:|---:|---:|
| **A1** relative spread at entry (10y - 3m, month m+2), dummies | D | -0.408 pp | **-0.57** | 24 | 29.3 | 8.9% | 2.31 |
| **A2** same | L | -0.355 pp | **-1.34** | 36 | 13.2 | 10.6% | 2.45 |
| B y (W66 outcome, m+3..m+14), gate spec | D | -6.236% | -1.59 | 40 | 7.1 | 7.0% | 2.11 |
| B C = relative carry part of y | D | -0.201% | -0.34 | 24 | 37.2 | 11.9% | 2.59 |
| B K = relative capital part of y | D | -6.035% | -1.57 | 36 | 9.4 | 8.5% | 2.27 |
| B y | L | -0.712% | -0.40 | 41 | 31.4 | 6.2% | 2.07 |
| B C | L | -0.278% | -0.94 | 31 | 24.4 | 15.8% | 2.67 |
| B K | L | -0.434% | -0.23 | 41 | 37.4 | 9.5% | 2.23 |
| C dS = spread(m+14) - spread(m+2), gate spec | D | +0.331 pp | +0.61 | 29 | 75.7 | 3.3% | 1.83 |

Decomposition check: b_y = b_C + b_K exactly on the same rows (D: -6.236 = -0.201 - 6.035;
L: -0.712 = -0.278 - 0.434). Pooled within-country acf1 of the relative spread on the rows 0.927.

**A1's panel diagnostic** (`panelnull.diagnostic_block`, descriptive): drop Japan 1990-98 t
-0.12 (2,379 rows; shifted median +0.27). Near shifts (k 25-55) have rho_k +0.49 to +0.14 and
t_k -0.76 to -1.87 (echoes of the slightly negative true t, deepening to k 43 and fading); far
shifts (k 65-103, rho_k near 0 or negative) t_k +0.03 to +0.41.

**Reading (card's rule).** "Wright's level relation shows on this panel" needed b > 0, shifted
rank <= 2 and a shared-phase percentile >= 97.5 in A1 or A2: **not met; both slopes are on the
wrong side** (percentiles 29 and 13). "The carry channel is eaten by capital" needed b_C > 0 at
percentile >= 97.5 and b_K < 0: **not met** (b_C is negative and small). So W66's negative is
**97% capital** (the relative 10-year yield rose after high uncertainty: dS +0.33 pp per unit,
t +0.61, percentile 76, not distinguishable from chance) and only 3% carry. There is nothing for
a return test to miss: across these seven countries since 1991, relatively more uncertain
inflation did not come with a relatively steeper curve at entry (neither the change-like nor the
level dose), so even the price relation Wright reported is absent here.

## Guess against result

The card guessed A1 t in -1..+2 with percentile 30-90 (**t right, percentile 29.3, just
below**), A2 t in 0..+3 with percentile 40-95 (**wrong**: -1.34, 13.2), |b_C| < 1.5% with K
carrying almost all of W66 (**right**: -0.20 of -6.24), reading rule met by neither, 85%
(**right**).

## Caveats

- The relative 10y-minus-3m spread is not Wright's term premium: he used affine-model TP
  estimates that strip the expected short-rate path; a raw spread mixes TP with expected policy
  moves (in 2022-2023 the 3-month rate rose most where inflation surprised most). The spread is
  the only level the cache holds for all seven countries since 1991; an affine-model TP
  estimate per country would need a full yield curve (not cached). So Result 2 rules out a raw
  relative-spread relation, not Wright's model-based one.
- Carry is the par bond's yield over the 3-month rate (roll-down is zero by construction in the
  rebuild and sits in K). OECD yields are monthly averages; the 3-month rate is interbank or
  call money (IMF T-bill or discount rate in early years).
- Everything inherits W66's caveats (BIS CPI vintage with DE and JP rebasing, 0.1 rounding,
  the stale rule, seven countries, about 235 non-overlapping country-years). The outcome panel
  and its relation to D were seen in W63 and W66; only the spread level, carry/capital split
  and spread change against the doses were new.
- Shared-phase null re-implemented in #291 (from #284, in review); a review of #284 could change
  the method.

## Count

No gate: **126 mechanisms, 29 tested by a strategy, none passed; gates unchanged** (63 on
`main` through W65; 64 once #291's W66 lands). One `tries.md` note row.

Do not redo: inflation uncertainty (AR residual SD, level or own-detrended) against the raw
relative 10y-minus-3m spread level, its carry part, or its twelve-month change on this
seven-country panel; any "tradable term-premium level" outcome built from 10-year and 3-month
yields alone (it reduces to W66's y).

## Data size

No new download (0 bytes); `inflmemxc1.load()` (BIS CPI, OECD long and short rates via ALFRED).
Runtime 17 seconds (9 cells x 1,040 fits).

## Follow-up ideas (not run)

- **WIDER**: Wright's own outcome needs a full curve: a keyless zero-coupon curve per country
  (e.g. central-bank published zero curves for a few countries) would allow an affine TP
  estimate or at least a 2y-10y duration-neutral curve trade, the one tradable outcome this
  panel could not build (item 5).
- **DEEPER**: decompose W66's capital part K by episode: is the -6.04 all 2021-2023 (relative
  yield rises where inflation surprised), i.e. policy-path repricing rather than a premium? A
  descriptive split of K into the 3-month-rate change and the spread change over the window.
