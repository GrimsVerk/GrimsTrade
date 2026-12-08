# Card w54-lomo-1: which markets and decades carry W54's leaning shifted band?

Lane `w54-lomo-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps Lane
queue 14(c)). No strategy, no backtest, no gate, no new verdict, no count change, no adoption
decision. **Card written and pushed before any number of this lane is computed.**

## Question

W54 `corp-credit` (corp-credit-1, #258; fails, t -1.20, rank 21 of 41) has an earlier-dose
("shifted") family that leans toward the predicted b < 0 (median -1.21, SD 1.34). The lean sits
in one band: t_k <= -2 at every k = 24..37 quarters (6-9 years earlier; -2.07 to -3.51 on the
record), with rho_k near 0 there (gate-null-5, #259: not an echo). Two lanes ruled out sources:

- panel-episodes-1 (#262): dropping the five literature episodes (Nordic, Japan 1990-98, Asian,
  euro periphery, GFC US/GB) leaves the band mean t over k 25-37 at -2.89 (base -3.05);
- panel-cycle-1 (#277): the outcome's own 5-10-year past returns as controls deepen the band
  (-3.07 to -3.48 on its rows).

**Where does the band come from: one market, a few markets, or one decade?**

## Fixed here before any number

- **Gate**: W54 exactly as corp-credit-1, rebuilt by `gatenull5.load_w54` (cached P8 vintage files
  and French returns; imported, not edited). Reproduction check: t -1.20, shifted median -1.21,
  SD 1.34, rank 21 of 41, 3,077 rows. If it does not reproduce, the lane stops and says so.
- **Band B**: k = 24..37 (the 14 shifts with t_k <= -2 on the record). The rest of the family
  (k 13..23 and 38..52) is "outside".
- **Statistics per cell** (all 40 shifted fits and the true fit recomputed on the kept rows,
  exactly as `hhcredit1.fit`; rows whose shifted dose is undefined drop out at that k):
  rows, true b and t, -t rank of the true t among the 41, full-family median and SD (40 shifts),
  **band median t** and band mean t, the number of band shifts with t_k <= -2, and, **in ranks**
  (panel-cycle-1's note: a DK t on a slow regressor can be oversized on this panel with market
  dummies, so the band is also read without the t scale), the **band mean rank**: the mean rank
  (1 = lowest) of the 14 band t_k among the cell's own 40 shifted t. If the band is the 14 lowest,
  that is 7.5; a band with no special place has 20.5.

## Cells

1. Base (reproduction).
2. **Leave one market out**: each of the 21 markets dropped in turn (all its outcome rows; the
   dose is not touched, so the other markets' D, demeaned with it, stay as on the record).
3. **Leave one decade out**, by decision quarter d: 1978Q1-1989Q4, 1990Q1-1999Q4,
   2000Q1-2009Q4, 2010Q1-2024Q3 (the last bin holds the short 2020s).
4. **Cumulative market drops**: markets ordered by their single-drop move of the band median
   toward the full-family centre (largest first), dropped cumulatively, up to five markets;
   shown: the band median, band mean rank and rows after each step.
5. **Re-demeaned cell** (one): for the market whose single drop moves the band median most, also
   rebuild D without it in the cross-market mean (20-market demeaning) and drop its rows: shows
   whether the market works through its own rows or through the other markets' demeaned dose.
6. **Decomposition** (exact, full sample): for each band k, partial the controls and market
   dummies out of the shifted dose and of the outcome on the rows of shift k (FWL); then
   b_k = sum over rows of x~ y~ / sum x~^2 splits exactly into per-market and per-decade
   (same bins as 3) contributions. Shown: each market's and each decade's share of the band's
   summed slope (sum over k in B of its contribution, divided by the sum of b_k over B), and the
   five outcome calendar years (year of the decision quarter d) with the largest shares.
7. The adopted descriptive block (`panelnull.diagnostic_block`, DECISIONS 2026-12-02) on the base
   rows: drop Japan 1990-98 and the within-market rho_k table.

## Reading rule (descriptive, fixed now)

Reference points: B0 = the base band median, M0 = the base full-family median (the "full null's
centre", -1.21 on the record), R0 = the base band mean rank.

- **t rule**: a drop moves the band median past half-way from B0 to M0
  (B_drop - B0 >= 0.5 (M0 - B0)).
- **Rank rule**: a drop moves the band mean rank past half-way from R0 to 20.5
  (R_drop - R0 >= 0.5 (20.5 - R0)).
- **"One market carries it"**: a single market's drop meets both rules. **"One decade carries
  it"**: a single decade's drop meets both. One rule only: "partly" (said which).
- **"A few markets"**: no single market meets both, but the cumulative drop (cell 4) meets both
  within 2-5 markets (the number is shown). **"Spread"**: not even five markets meet both.
- Decomposition (cell 6) is read beside it: a market or decade with a band share >= 50% is
  "the main contributor"; shares can be negative or above 100% (others push the other way).
- Read every cell against the 21-drop spread itself: one market among 21 moving the band by more
  than the others is expected by chance; the card's line is the half-way rule, not "the largest".

None of this changes a verdict: W54 stays failed, W53 stays killed by R53. Nothing proposed for
adoption by this card.

## Guess (before any number)

No single market carries the band (55%). If one does, Japan outside 1990-98, a Nordic market
or a financial centre with large corporate-credit swings (IE, NL, HK, SG) (30% together). One
decade carries it (35%), most likely the d 1990s or 2000s bins (the band needs D 6-9 years
before d, so d before 1984 has few band rows).

## Data and code

No download (0 bytes). Cached inputs only, through `gatenull5.load_w54` / `hhcredit1` /
`panelnull` (imported, not edited). Code `research/lib/w54lomo1.py`, tests
`tests/test_w54lomo1.py` (offline, the decomposition sums to b_k and the band-rank statistic).
At most one process. Results `research/results/w54-lomo-1.md`, record `research/w54-lomo-1.md`,
`tries.md` note rows.
