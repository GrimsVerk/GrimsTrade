# dk-bspec-1: the DK t is oversized for B-spectrum doses because B's power is weighted toward the real outcome's sharp spectral peaks, not because of low-frequency power, long memory or a near-unit root

Methods lane `dk-bspec-1`, 2026-12-03 (UTC; DEEPER, simulation, descriptive). Branch
`dk-bspec-1` (from `main` b4d614f). Follow-up of common-dose-size-1 (#317). Research only: no
strategy, no gate, **no verdict or count change, nothing adopted**. No new download (W73's cached
ALFRED vintages and French returns).

Card [`cards/dk-bspec-1.md`](cards/dk-bspec-1.md) pushed before any number (532c96e); code
`research/lib/dkbspec1.py` and offline tests `tests/test_dkbspec1.py` pushed before the first run
(b1c72f1). Tables: [`results/dk-bspec-1.md`](results/dk-bspec-1.md) (card's run);
[`results/dk-bspec-1-posthoc.md`](results/dk-bspec-1-posthoc.md) (post hoc, not card labels).

## Question

common-dose-size-1 found, on W73's rows, that the DK t of a null dose with B's own spectrum is
past |2| about 19-21% of the time, but only about 9.6% for an AR(1) with B's lag-1 acf. Which
feature of B's dose carries that gap? (This lane's 10,000-draw rates, A1 8.0% and S 21.3%, differ
from #317's 9.6% and 18.8% by about 1.6-1.9 SE of #317's 1,000-draw rates: MC noise.)

## Method

- W73's design unchanged (9,691 rows, 21 markets, controls, market dummies, DK 18; reproduction
  exact: real B b +21.061851, t +3.419069). Only the DK t at the real alignment (k = 0).
- Dose cells (10,000 draws each, seeds 7900 + cell index): S (`wide45.s_doses`, rank-remapped
  shared-phase surrogate of B), G (Gaussian phase-randomised surrogate, B's FFT amplitudes),
  A1 (AR(1) 0.960), A2 (Yule-Walker AR(2): 0.903, 0.059), A24 (Yule-Walker AR(24), largest root
  modulus 0.954), GL / GH (G on Fourier bins 1..8 of 486, periods >= 61 months, holding 62% of
  B's variance / on the other bins), FD (ARFIMA(0, d, 0), GPH d 0.412), U (AR(1) 0.99).
  iid-outcome control (N(0, 1) per row, new per draw): S, G, A1, A24.
- MC SE 0.19-0.42 points per rate. Gap closure g = (r_cell - r_A1) / (r_G - r_A1) on |t| >= 2,
  bootstrap SE.

## Result (card's run; % with MC SE)

| Cell | outcome | abs t >= 2 | t >= 2, b > 0 | 95% abs t | g (SE) | nu |
|---|---|---:|---:|---:|---|---:|
| S | real | 21.33 (0.41) | 11.55 | 3.03 | +0.91 (0.04) | 3.8 |
| G | real | **22.62 (0.42)** | 11.21 | 3.15 | ref | 3.8 |
| A1 | real | **8.04 (0.27)** | 3.81 | 2.27 | ref | 5.8 |
| A2 | real | 6.91 (0.25) | 3.31 | 2.17 | -0.08 (0.03) | 5.7 |
| A24 | real | 11.81 (0.32) | 5.96 | 2.51 | +0.26 (0.03) | 7.1 |
| GL | real | 22.01 (0.41) | 11.19 | 2.91 | **+0.96 (0.04)** | 2.0 |
| GH | real | 22.86 (0.42) | 11.33 | 3.03 | **+1.02 (0.04)** | 2.4 |
| FD | real | 7.36 (0.26) | 3.82 | 2.18 | -0.05 (0.03) | 8.7 |
| U | real | 3.81 (0.19) | 2.03 | 1.88 | -0.29 (0.03) | 5.3 |
| S | iid | 6.86 (0.25) | 3.57 | 2.17 | | |
| G | iid | 7.25 (0.26) | 3.45 | 2.23 | | |
| A1 | iid | 7.70 (0.27) | 3.87 | 2.23 | | |
| A24 | iid | 7.18 (0.26) | 3.64 | 2.20 | | |

Leak-free (|r0| <= 0.10): S 19.32% (3,225 draws), G 21.35% (3,059). S minus G -1.29 points
(SE 0.59). Mean acf of the models beside B (lags 1 / 12 / 24 / 60): B +0.96 / +0.34 / -0.15 /
-0.21; A1 +0.95 / +0.53 / +0.25 / -0.02; A24 +0.95 / +0.30 / -0.17 / -0.01; GL +1.00 / +0.69 /
+0.07 / -0.20; GH +0.90 / -0.25 / -0.52 / -0.23; FD +0.55 / +0.19 / +0.12 / +0.03; U +0.98 /
+0.77 / +0.58 / +0.21.

## Reading (by the card's rule)

1. **Precondition met:** G is oversized (22.6% >= 15%); the reference is G.
2. **Short-lag shape beyond AR(1): little** (A2 g -0.08). **Smooth spectrum to lag 24: little**
   (A24 g +0.26, upper 2-SE bound 0.32, just under the 0.33 cut-off), although A24 matches B's
   acf to lag 36 closely and is itself above A1 (11.8%).
3. **Low-frequency power: not the carrier.** GL and GH each carry the whole gap (g +0.96, +1.02).
   The card's "low-frequency power carries it" needed GL >= 0.67 **and** GH < 0.33; GH fails. B's
   spectrum split into its slow half and its fast half gives two doses that are each as oversized
   as the whole.
4. **Long memory: little** (FD g -0.05; GPH d 0.41 gives an acf far from B's). **Near-unit root:
   little, the opposite** (U 3.8%, below A1 and below nominal 4.55%).
5. **Marginal / rank remap: matters a little** (S minus G -1.29, 2.2 SE): S is slightly less
   oversized than G. Not the carrier.
6. **iid control:** all four iid-outcome cells are 6.9-7.7%, above the 6.5% line and not all
   within 2 SE (S vs A1 0.84 points, SE 0.37; the largest of the six pairwise gaps is 2.3 SE,
   unremarkable over six pairs). So the card's "interaction" label does not fire as
   written: there is a dose-independent **DK floor of about 7%** on this design (482 months,
   18 lags, iid outcome: the small-sample bias dk-smallt-1 found on JST designs), the same for
   every dose. The B-spectrum excess above that floor (+14-15 points) appears only with the real
   outcome: the record's reading (not the card's label, which did not fire) is a dose x outcome
   interaction. A1 on the real outcome (8.0%) is near the floor.

So the card's question "which feature of the dose" gets a negative answer for every feature it
named: none of AR(2) shape, a smooth two-year spectrum, low-frequency power, long memory or a
near-unit root carries the gap. Only doses with B's own periodogram (exact, in either half, or
rank-remapped) do.

## Post hoc (after the card's run, not card labels): where B's power sits against the outcome

The post hoc step asks what G, GL, GH share that A24 lacks. Under random dose phases the
variance of the score sum_t d_t U_t (U_t the monthly sum of residualised outcomes) is
sum_j P_j I_U(j) over Fourier bins, while DK with 18 Bartlett lags sees the outcome's
periodogram smoothed over about +-26 bins, Ibar_U. The ratio R = sum P_j I_U(j) /
sum P_j Ibar_U(j) is how much DK under-states the variance for a dose spectrum P.

| Cell | abs t >= 2 | SD of t | median R [5%, 95%] |
|---|---:|---:|---|
| G (B's periodogram, fixed) | 23.1 (0.9) | 1.67 | 1.80 |
| GL / GH | 22.2 / 24.4 | 1.57 / 1.66 | 1.73 / 1.97 |
| S | 21.0 (0.9) | 1.55 | 1.78 [1.62, 1.94] |
| **GR**: B's periodogram as the expected spectrum, random amplitudes (10,000 draws) | **21.59 (0.41)** | 1.60 | 1.73 [1.06, 2.60] |
| **GO**: fixed amplitudes of 20 AR(24) draws, 500 draws each (10,000) | **12.07 (0.33)** | 1.29 | 1.23 [0.82, 1.60] |
| A24 | 11.9 (0.7) | 1.30 | 1.27 [0.81, 1.85] |
| A1 / A2 / FD | 7.4 / 7.2 / 7.1 | 1.14 / 1.12 / 1.12 | 0.96 / 0.90 / 0.95 |
| U | 4.3 (0.5) | 1.00 | 0.60 [0.36, 1.24] |

(2,000 draws per card cell, the first 2,000 of the card's seeds; GR and GO 10,000 draws, seeds
8100 / 8200.) Real B: R 1.80. B's largest bins and the outcome's I_U / Ibar_U there: 122 months
(22% of B's power; 3.24), 69 m (19%; 0.88), 44 m (10%; 1.42), 243 m (7%; 0.20), 97 m (6%; 2.47),
40 m (6%; 6.38).

- R orders the groups (B-spectrum about 1.8 > A24 1.27 > AR(1)/AR(2)/FD about 0.9-1.0 > U 0.60),
  and so their t SD (and false-pass rate); within the B-spectrum cells the differences are within
  noise (e.g. GH R 1.97, SD 1.66 vs G R 1.80, SD 1.67). sqrt(R) understates the SD by 0.13-0.33
  throughout (the 7% floor and the partialling on controls/dummies are left out of R).
- **Fixed vs random amplitudes is not it:** GR (B's spectrum in expectation, amplitudes random as
  for any Gaussian process) is as oversized as G (21.6%); GO (fixed amplitudes taken from other
  smooth AR(24) paths) is at A24's level (12.1%).
- **Reading (post hoc):** the oversize comes from *where* B's power sits. B's power-weighted
  average of I_U/Ibar_U is 1.8. It is driven by the 122-month bin (22% of B's power at 3.2x) and
  the 40- and 97-month bins (6% each at 6.4x and 2.5x): the outcome's own sharp long-cycle peaks,
  which DK's window cannot resolve. Part of B's power (69 m, 19%) sits near or below the smoothed
  level. A near-unit root does the opposite (power on the 160-240-month
  bins, where the outcome is below its smoothed level: R 0.60, size below nominal). This is a
  property of the pair (B, this outcome), not of B's persistence; it is also what W73's real t
  +3.42 would produce if B and the outcome share cycles, by chance or not. The S null, which
  keeps B's amplitudes and draws its phases, conditions on exactly this, which is why the #284
  S kill restores size (common-dose-size-1: full rule 1.6-2.1%).

**No verdict or count change:** W73 stays killed by R73; this lane adds no gate or mechanism
(counts as on `main` after W76, #316: 127 mechanisms, 29 tested by a strategy, none passed;
74 gates, five kill-only passes; bar 0.00079).

## Proposed, not adopted

- A dry-run line for any common-dose (or slow-dose) panel card: R for the real dose against the
  real outcome (`dkbspec1.ratio`, with `fejer` at the card's DK lags), printed beside the DK t,
  descriptive only. R well above 1 (W73's B: 1.80) warns that the DK t is oversized for doses
  with that spectrum and that the S kill, not the t, carries the size. No rule change: the S
  kill already does the work.

## Limits

- One design, one real outcome; the rates are conditional on it.
- R is an approximation (ignores the partialling of the dose on controls and dummies, the
  unbalanced panel and the floor); its fit to the t SD is descriptive.
- The post hoc block was chosen after seeing the card's run; its GR / GO cells and R are not
  card labels. The 6.5% line and the gap cut-offs are practical lines, not tests.
- AR(p) by Yule-Walker on the biased acf; GPH d on 22 bins is noisy (FD's acf does not match B's).

## Do not redo

DK t size on W73's design for S, G, A1, A2, A24, GL, GH, FD, U doses on the real outcome and S,
G, A1, A24 on an iid outcome (10,000 draws each); R and GR / GO post hoc.

## Follow-ups (not run)

- DEEPER: R as a predictor of the S null's own 95% |t| across past panel gates (W38, W53, W56,
  W73, W76): if it tracks, a cheap dry-run warning; carded, descriptive.
- DEEPER: a frequency-domain long-run variance (e.g. weighted periodogram with few bins, or
  fixed-b with b = 18 / 482) on the G and GR cells, to see whether any HAC choice fixes the size
  for B-spectrum doses without the S kill (dk-smallt-1 found fixed-b does not fix slow S doses).
- WIDER: the same R / G / GR cells on a second common-dose world design (another outcome), to
  see whether B-like doses are oversized there too (joins common-dose-size-1's WIDER follow-up).
