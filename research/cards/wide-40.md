# wide-40 card: Wright's (2011) level claim on W66's panel: is there an honest tradable outcome? (no gate)

Lane `wide-40` (WIDER), written 2026-12-02 (about 22:05 UTC), **before any number of this lane
was computed** (card pushed first). Follow-up 1 of wide-39 (#291, W66): Wright (2011) tested
inflation uncertainty against term-premium **levels** (yield-curve model estimates), not against
realised bond returns; every return-based version here (W24, W60, W63, W66) failed. The brief:
design an outcome that is a tradable consequence of a term-premium level and tests the level
claim honestly, state F1/F2, and if no tradable outcome is honest, write that as the result (a
valid negative) without a gate.

**Decision on this card, before any number: no gate.** The argument is below; it is the main
result of the lane. What is computed afterwards is descriptive only, fixed here, and changes no
count.

## Earlier work (searched in `ideas.md`, `tries.md`, `gate-null.md`, open PRs)

- **W24 `inflation-disagreement`** (wide-12): US SPF 10-year CPI forecast dispersion against
  TLT/IEF next quarter, t -0.75, dead.
- **W60** (US) and **W63** (this panel): inflation persistence (DFA), t -0.62 and -0.70, dead.
- **W66** (wide-39, #291, open): this panel, dose D = ln AR(4) residual SD of monthly inflation
  over 120 months minus its own past 60-month mean, demeaned across countries; outcome y =
  relative 10-year excess over bills, months m+3..m+14; **t -1.59** (rank 40/41 shifted, 36/41
  IAAFT, shared-phase percentile 7.0). Its shown cells include **the level dose** (u not
  own-detrended, demeaned across countries; **t -0.40**) and **+ term spread** (t -1.59).
- `ts-carry` (time-series carry on TLT, dead) and `xs-century-1` (cross-country bond carry inside
  a style book, informational): carry as a *signal*; nobody tested inflation uncertainty against
  the *level* of a term spread or a carry on any data here.

## Why no tradable outcome is honest here (written before any number)

Wright's claim: where inflation uncertainty is higher, the term premium (TP) is higher. A TP is
by definition the expected excess return of the long bond over rolling short bills (over the
bond's life). Its tradable consequences on this panel, which has one long maturity (publisher A 10-year
yield) and one short rate (3-month), are:

1. **Hold the 10-year against bills** (relative to the other countries) when uncertainty is
   high. Its payoff is exactly W66's outcome y. With the own-detrended dose: t -1.59 (gated,
   dead); with the level dose, the closest to Wright's level claim: t -0.40 (W66 shown cell).
   Both are already computed and seen; a gate on either is not a fresh test.
2. **Hold it when the spread is high because of uncertainty** (the D-fitted part of the relative
   spread, i.e. a two-stage "spread instrumented by uncertainty" signal). Within a country (with
   country dummies) the fitted part is a + pi * D, so the strategy's payoff regression is W66's
   y-on-D regression rescaled by 1/pi: the Anderson-Rubin test of its slope **is** W66's
   reduced-form t, and its sign is sign(b_W66) x sign(pi). Nothing new to test.
3. **Hold the spread's mean reversion** (high uncertainty -> high spread now -> spread falls
   later, with a carry and a capital gain): the payoff of that position is again the 10-year's
   excess return over bills, y (carry plus capital), over whatever horizon. Same as 1.
4. **Earn the relative carry** (the spread itself, or the carry realised over m+3..m+14): this
   is a yield level, a price. It is not a payoff: no position collects the carry without the
   capital change of the same bond. As an outcome it fails the brief's F2 reading ("the spread
   is a price, so the outcome must be a future return").
5. **A curve trade** (duration-neutral steepener, 10-year vs 2-5 years): would isolate the
   long-end TP from the policy path, but the cached panel has no mid maturities for these
   countries; a new download is out of scope for a follow-up and adds a different instrument.
6. **The horizon Wright's TP is about** (the bond's life, about ten years): 34 years of rows give
   about three non-overlapping ten-year outcomes per country (power nil); 24-36 month horizons
   overlap the 12-month outcome already seen in W66 (and its 6-month cell, also t -1.59).

So every tradable position the level claim implies is the realised relative excess return,
which W66 already measured for both the change-like (own-detrended) and the level dose. **Result
written here: a valid negative. Wright's level claim has no fresh tradable outcome on this panel;
its tradable consequence was tested in W66 (t -1.59 gated, t -0.40 level cell) and is dead.**

**F1/F2.** F1 passes (a risk premium, b). F2 passes for the dose (built from CPI prints, not
bond prices). F2 for the outcome: a spread or a carry is a price, so it is not an admissible
tradable outcome; only y is, and y is spent.

## Descriptive only (fixed now; no gate id, no count change, never a pass or kill)

What can still be learned honestly is *where W66's negative comes from*: does the level relation
Wright reported show up here as a price relation, and if it does, is it eaten by capital losses?

Data, rows, doses and fit exactly as W66 (`research/lib/wide39.py` and `inflmemxc1.py`
unchanged; `wide39.py` is copied byte-for-byte from #291's branch because #291 is not merged):
7 countries (JP, GB, CH, CA, DE, SE, NO), gate rows m = 1991-01 .. 2024-07, D (own-detrended),
L (level dose: u(i, m) where D is defined, demeaned across countries; W66's `lvl`). Monthly
bond excess of month t: e(t) = carry(t) + capital(t), with **carry(t) = (ly(t-1) - sr(t-1)) / 12**
(%; the par bond rebuild reprices at the same 10-year yield, so roll-down is zero by construction
and any true roll-down sits in capital) and capital(t) = e(t) - carry(t). Relative versions by
`inflmemxc1.relative` (own minus the other countries' mean).

- **A. Level relation (Wright's claim as a price).** S(i, m) = relative term spread at entry,
  (ly - sr) of month m+2 (the yields the first outcome month m+3 starts from; in % a year),
  minus the other countries' mean. Fit S on D (A1) and on L (A2): country dummies, no return
  controls, DK 18 by month. Wright predicts b > 0. Shown with: the shifted family (D(i, m - k),
  k = 25..103 step 2, 40 calendars, rank of t, 1 = highest), the **shared-phase null of the own
  dose** (`wide39.shared_phase`, 1,000 draws, seed **6768**: percentile of the true t, P(|t| >=
  2), 95% |t|), and for A1 `panelnull.diagnostic_block`.
- **B. Decomposition of W66's y.** On W66's gate rows and gate spec (c12, c36, dummies, DK 18):
  y = C + K with C = relative carry summed over m+3..m+14 and K = relative capital over the same
  months; fit y, C and K on D (B1) and on L (B2). OLS is linear, so b_y = b_C + b_K exactly on
  the same rows (checked in the output). C and K each get the shifted rank and the shared-phase
  percentile.
- **C. Mean reversion.** dS = S at m+14 minus S at m+2 (relative spread change over the outcome
  window), W66's gate spec, on D. Shown with the shared-phase percentile.

**Reading rule (descriptive, fixed now).** "Wright's level relation shows on this panel" only if
A1 or A2 has b > 0, shifted rank <= 2 of 41 **and** a shared-phase percentile >= 97.5 (the slow
dose and the slow spread make the DK t of a level-on-level fit unreliable; the null of the own
dose is the yardstick). "The carry channel is eaten by capital" only if b_C > 0 with shared-phase
percentile >= 97.5 and b_K < 0. Anything else: "no level relation beyond chance alignment of two
slow series".

## Power and my guess (written before any number)

The spread and the dose are both slow (acf near 1); level-on-level DK t's will be wide under the
shared-phase null (95% |t| likely 3-5). Guess: A1 t between -1 and +2, percentile 30-90; A2 t
between 0 and +3, percentile 40-95 (high-uncertainty episodes, the early 1990s disinflations and
2021-2023, came with policy-rate swings that move the 3-month rate more than the 10-year: in
2022-2023 the relative spread likely *fell* where inflation surprised most, against Wright);
B: |b_C| below 1.5% per unit of D, so K carries almost all of W66's -6.24. Reading rule met by
neither: 85%.

## Data

No new download (0 bytes): BIS CPI (data-long-4), publisher A 10-year yields and 3-month rates via
P8 vintage (data-long-3), through `inflmemxc1.load()`. Train only: no return or CPI after 2025-09.

## Count

No gate. Mechanisms stay as on `main` (W66 on #291 is under W24's mechanism); no new gate id.
One `tries.md` note row (descriptive).
