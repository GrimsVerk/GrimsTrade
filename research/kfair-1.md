# kfair-1: how much does an in-sample constant k flatter own-vol books and their comparisons?

Lane `kfair-1` (DEEPER, methods check), 2026-12-02 (UTC). Branch `kfair-1`, PR #267. Research
only: fake money, cached keyless data, no download (the six's price cache is a local copy of the
git-ignored `research/data/` of an older lane worktree, 32 MB; French daily files from the cache
snapshot `french/2026-11-12`; pooled-1's index files from the cache), no change to the gym, the
daily runner, the scoreboard, the workflows, the live strategies or the `own_vol_70` paper book.
Nothing after 2025-10-31 read; the held-out year untouched. Card (pushed at 16:51 UTC before any
number, not amended; its "~16:55" is a clock estimate, the commit time is the record):
[`cards/kfair-1.md`](cards/kfair-1.md). Tables: [`results/kfair-1.md`](results/kfair-1.md)
(+ `.json`). Code: `lib/kfair1.py` (imports `fastcap1.py`, `reshare1.py`, `conformal1.py`,
`volreset1.py`, `fastcap_stocks1.py`, `pooled1.py`, `pooled1_core.py`, none edited); tests
`tests/test_kfair1.py`. `volreset1.py` and `fastcap_stocks1.py` come from vol-reset-1 (#263)
and fastcap-stocks-1 (#266), both merged to `main` before this lane's PR.

**What is new.** vol-reset-1 found that +0.035 of fastcap-1's +0.047 side note was the
in-sample constant k ("rule C": one k per book, solved over the whole scored window for a target
mean share). Five lanes compared books with rule C. Nobody had measured how much it moves a
book's own Sharpe and, more to the point, the **difference** between two books that the kill
rules use, or checked whether any verdict rests on it. This lane rebuilds every rule-C book
(all reproduce their lanes' Sharpe, d, SE and pooled D to the printed digits: 44 checks) and
re-scores each lane's deciding pair with **rule X**: k re-solved at the first step of each
calendar month (the 1st on day grids, the first session on session data) from the book's own
earlier sigmas only, one year of warm-up at the target share (`expanding_k_x`; on a day grid at
0.70 it is fastcap-1's `expanding_k` exactly, tested).

## The answer on one screen

**Rule C flatters a book's own Sharpe by about +0.03 to +0.06 on the six (about 2 SE), +0.015
on the pooled markets and almost nothing on the US market 1930-1993 (except conformal-1's
weekly twin, +0.03, SE 0.030). It hardly moves a
difference when both books use it (at most 0.026, all within 1.5 SE), but it moves it by
0.035-0.047 when only one book does (fastcap-1, conformal-1 on the six), always in favour of
the rule-C twin. No deciding Sharpe condition flips. One verdict flips on a count:
fastcap-stocks-1's `fc-ewma10`, killed by K4 with 8 of 23 markets ahead (9 needed), has 9 of 23
under rule X, so it would pass its card (description only); its pooled D does not move
(-0.029 both ways).**

(a) Own Sharpe, rule C minus rule X at the same target (SE):

| Book | Six 1997-2025 | US-A 1930-1993 | Pooled |
|---|---:|---:|---:|
| `slow-d` / `ov-d` (sigma52, daily) | +0.032 (0.018) | +0.008 (0.033) | +0.016 (0.008), 41 markets; +0.014 (0.009), 23 non-US |
| `ov-w` (weekly) | +0.041 (0.017) | +0.010 (0.034) | +0.014 (0.008), 41 |
| `ov-m` (monthly) | +0.035 (0.017) | +0.004 (0.034) | +0.015 (0.008), 41 |
| `fc-ewma10` | +0.058 (0.024) | +0.001 (0.019) | +0.014 (0.009), 23 non-US |
| `fc-range10` | +0.052 (0.020) | | |
| `rs-42` | +0.040 (0.021) | +0.004 (0.046) | +0.019 (0.012), 23 |
| `ownvol-w` (conformal-1's weekly twin, target 0.77 / 0.85) | +0.047 (0.023) | +0.030 (0.030) | |

(b) Difference, d under C minus d under X (d = book minus twin; SE from the same draws):

| Lane pair | Rule C used by | Six | US-A | Pooled |
|---|---|---:|---:|---:|
| fastcap-1 `fc-ewma10` - sigma52 twin | twin only | -0.035 (0.017) | -0.006 (0.032) | |
| fastcap-1 `fc-range10` - twin | twin only | -0.035 (0.017) | | |
| conformal-1 `aci-main` - weekly twin | twin only | -0.047 (0.023) | -0.030 (0.030) | |
| reshare-1 `fc-ewma10` - `slow-d` (T 0.66; fastcap-1's reviewer, other targets, printed -0.135) | both | +0.026 (0.018) | -0.007 (0.029) | +0.001 (0.006), 23 |
| reshare-1 `rs-42` - `slow-d` | both | +0.008 (0.018) | -0.004 (0.029) | +0.005 (0.008), 23 |
| vol-reset-1 `ov-d` - `ov-m` | both | -0.003 (0.008) | +0.004 (0.009) | +0.000 (0.002), 41 |
| vol-reset-1 `ov-w` - `ov-m` | both | +0.006 (0.009) | +0.007 (0.009) | -0.001 (0.002), 41 |

## Every verdict under the lane's rule and under rule X

| Lane, book | Deciding data | Lane's rule: conditions that kill (or pass) | Rule X | Verdict changes? |
|---|---|---|---|---|
| fastcap-1 `fc-ewma10` | six | K2, K3 (d -0.182, SE 0.073) | K2, K3 (d -0.147, SE 0.070) | no (dead) |
| fastcap-1 `fc-range10` | six | K2, K3 (d -0.241) | K1, K2, K3 (d -0.206; crash ratio 0.73 -> 0.752, just over 0.75) | no (dead) |
| fastcap-1 `fc-ewma10` | US-A (confirmation) | K1, K2, K3 (d -0.119) | K3 (d -0.113, SE 0.059) | no (dead on K3) |
| reshare-1 `rs-42` | six | K3 (d -0.063, SE 0.055, -1.15 SE) | K3 (d -0.071, SE 0.054, -1.32 SE) | no (dead) |
| reshare-1 `rs-42` | US-A (shown) | K1, K3 | K1, K2, K3 | no |
| conformal-1 `aci-main` | six | K1 (112 vs 109 breaches), K2 (19.8% vs 17.2%) | K1 (112 vs 99), K2 (19.8% vs 14.6%); K3 now +0.047 for aci | no (dead) |
| conformal-1 `aci-main` | US-A | K1, K2 | K1 (260 against 295: fewer, but not 20% fewer; see note) | no (dead on the six) |
| vol-reset-1 `ov-d` - `ov-m` | P1 US-A, P2 pooled-41, P3 six | P1 +0.36 SE, P2 z -0.90, P3 -0.011: all fail | P1 +0.04 SE, P2 z -0.96, P3 -0.008: all fail | no (not confirmed) |
| vol-reset-1 `ov-w` - `ov-m` | same | all fail | P1 -0.65 SE, P2 z -1.22, P3 -0.015: all fail | no |
| fastcap-stocks-1 `fc-ewma10` | 23 non-US indices | K4 (8 of 23 ahead) | none (9 of 23; K1 0.70, K2 does not kill, D -0.029, -0.91 SE) | **yes: dead -> passes (description only)** |
| fastcap-stocks-1 `rs-42` | 23 non-US indices | K1 (0.77) | K1 (0.90), K3 (-1.09 SE), K4 (8) | no (dead) |

Note on conformal-1 US-A under X: the X twin runs at a mean share of 0.92 (target 0.85), so it
breaches more (295) and draws down more (39.1%) than `aci-main` (260, 30.7%); K1 still kills
(aci's 260 is not at most 0.8 x 295 = 236), K2 no longer does. conformal-1's verdict is set on
the six anyway.

## Why (descriptive)

- **Rule C uses the future distribution of sigma, rule X the past one.** On the six the sleeve
  became more volatile when the coins joined, so a k solved on earlier, calmer sigmas is too
  small for the later years: the plain capped X books run below their target (mean share
  0.62-0.63 at 0.66, 0.65-0.66 at 0.70) and below the C book in the high-return coin years. That is most of the +0.03 to +0.06 own
  flattery. On US-A it is the other way round (the 1930s were the most volatile years, so k
  solved on them is large and the X books run at 0.75-0.76 against 0.66), and Sharpe barely
  moves: on a long, roughly stationary history rule C buys little.
- **When both books use the same rule the error mostly cancels.** Both books' k is off in the
  same direction, so their difference moves by at most 0.026 on the six (fast cap: the fast
  forecast's realised share drifts less than sigma52's) and by 0.005 or less pooled.
- **When only one book uses rule C, it gets the whole advantage.** fastcap-1 gave its fast
  books rule X (0.70) and its twin rule C matched to their share; the twin's +0.035 own
  flattery passes into d one for one (-0.035, SE 0.017, both forecasts). conformal-1's ACI book
  has no k at all (a fixed loss cap), so its twin's +0.047 is the whole gap: with the X twin,
  ACI is 0.047 *ahead* on the six (SE 0.038). Its kill (K1, K2) is on breaches and drawdown,
  which the X twin wins at its lower share (0.72 against 0.77).
- **Rule X does not hold exposure; that, not Sharpe, is what moves the crash conditions.** The
  realised share of an X book depends on its forecast's path: on US-A the fast book runs at
  0.67-0.72 and sigma52 at 0.76-0.80, so the fast book's crash loss looks a third lower partly
  because it holds less (US-A `fc-ewma10` K1 and K2 stop killing under X). Per unit of mean
  share the US-A crash loss ratio is 0.69 under X against 0.79 under C. On the 23 non-US
  indices the X books run at 0.68 (`fc-ewma10`), 0.72 (`slow-d`) and 0.75 (`rs-42`): the
  re-share floor lifts `rs-42` above its target (rule C rescaled it back), so its crash loss
  ratio rises from 0.77 to 0.90.
- **The one flip is a threshold count, not an effect.** Under X one market (Italy) changes sign
  for `fc-ewma10` (d -0.010 -> +0.009), so the count reaches 9; the pooled D and its SE are the
  same (-0.029, 0.032; C minus X +0.001, SE 0.006). fastcap-stocks-1's record already said that 9
  would have passed it. A count rule this close to its threshold is decided by noise of this
  size under either k rule.

## Proposal for a convention (not adopted; for the lead)

1. **Headline numbers of any own-vol style book use rule X** (k re-solved monthly from the
   book's own past sigmas, one-year warm-up at the target; `kfair1.expanding_k_x`, which also
   works on session data). Never quote a rule-C Sharpe as achievable, and never compare a rule-C
   book with a book that is tradable as it stands (`own_vol_70`, ACI): rule C adds +0.03 to
   +0.06 to its own Sharpe on the six.
2. **Never mix rules inside a pair.** Both books get rule X with the same target. The mixed case
   is where the bias was largest (0.035-0.047, always for the rule-C side).
3. **Exposure-sensitive kill conditions (crash loss, drawdown, breaches) need an exposure
   statement on the card**, because rule X lets the realised share drift (0.62-0.80 here at
   targets 0.66-0.70) and differently for different forecasts: either judge them per unit of
   mean share, or keep a rule-C (in-sample matched) run as a labelled secondary check for those
   conditions only. Sharpe conditions are robust to the choice (largest same-rule shift 0.026).
4. **Count conditions (K4-style) should carry a margin or be reported with the count under both
   k rules**, since one market's sign can turn on the k rule alone.

## Card against run (deviations and disclosures)

- None in the data, rules, targets, pairs, frames, measures or reproduction gate (44 of 44
  checks passed: Sharpe and d to 5e-4, pooled D and SE to 5e-5, fastcap-stocks-1's kills
  identical).
- Label: the pair called "fastcap-1 fc-ewma10, all C (review run)" in the tables is reshare-1's
  pair at T 0.66 (d -0.131), the same numbers as "reshare-1 fc-ewma10"; fastcap-1's reviewer ran
  both books on rule C at other targets and printed -0.135. It is not a separate check.
- The 44 reproduction checks compared, against each lane's results JSON: fastcap-1 (six, US-A)
  `fc-ewma10` and its twin's Sharpe, d and SE, and the six's `fc-range10` d; reshare-1 (six,
  US-A) `slow-d`, `fc-ewma10` and `rs-42` Sharpe and `rs-42 - slow-d` d and SE; vol-reset-1
  (six, US-A) `ov-w` and `ov-m` Sharpe and `ov-d - ov-m` d and SE; conformal-1 (six, US-A)
  `aci-main` and twin Sharpe, the twin's breach count and d; vol-reset-1's pooled-41 D and SE
  for `ov-d` and `ov-w` against `ov-m`; fastcap-stocks-1's `nonus23` D and SE for both books
  and its kill table.
- First run: stopped at the US frame (the data cache variable was not set); only the six's
  books had been computed and nothing was printed or read. Second run: complete, but the
  C-minus-X gap for the fastcap-1 pairs was wrong (the fast book is the same under both rules
  and the combination dropped it); seen in the tables, fixed with a test, third run with the
  tries log. Every other number is identical between the second and third runs.
- The `vol-reset-1` X books here use target 0.66 (the lane's T); vol-reset-1's own `-x` books
  aimed at 0.70 (its numbers: six -0.011, US-A +0.003). Same conclusion.
- US-B (1994-2025) was not re-scored, as the card said.

## Counts

21 rows in `tries.md`, all `robustness`, labelled `(methods check)`: the rule-X books on the six
(7) and US-A (6), conformal-1's X twin on both (2), `ov-d/w/m-X66@pooled-41` (3, mean
per-market weekly Sharpe) and `slow-d/fc-ewma10/rs-42-X66@nonus23` (3). No `variant` rows. The
rule-C books are the lanes' own rows and were not logged again; fastcap-1's `fc-*-X70` books are
its own rows. The project bar (`research/register/BAR.md`) is not touched.

## Caveats

- Rule X is one tradable choice (monthly re-solve, expanding window, one-year warm-up). A
  rolling window would follow regime shifts faster and change the drift of the realised share;
  not tested here.
- conformal-1's X twin keeps one in-sample number, its target (ACI's realised mean share), so
  that only the timing of k changes.
- The SEs of the gaps (b) come from the same paired bootstrap as the lanes' d; the pooled gaps
  from the lanes' joint bootstraps (vol-reset-1's 52-week blocks for pooled-41, fastcap-stocks-1's
  20-day stationary blocks for the 23 indices).

## Do not redo

Rule C against an expanding monthly k for the five own-vol lanes (fastcap-1, reshare-1,
conformal-1, vol-reset-1, fastcap-stocks-1) on the six, US 1930-1993, pooled-1's 41 markets and
the 23 non-US indices: own Sharpe +0.03..+0.06 on the six, ~0 on US-A, +0.015 pooled; same-rule
differences move by at most 0.026; mixed-rule differences by 0.035-0.047. No Sharpe condition
flips; fastcap-stocks-1's K4 count flips from 8 to 9.
