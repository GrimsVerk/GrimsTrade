# variance-null-1: on W83's variance design the full gate rule keeps its size (2.1-3.5% for stationary null doses; at the nominal level for trending ones, 5.0% TR, 4.2% RW) and the phase rank is not mis-sized (4.7-6.2%), but the NW t is not (P(t <= -2) 6.4% at W83's acf, 4.5% for W83's spectrum; longer NW lags do not fix it) and the shifted rank alone is 9-25%; skew is not the cause; no rule change

Methods lane `variance-null-1`, 2026-12-07 (UTC; DEEPER, simulation, descriptive; desktop).
Branch `variance-null-1` (from `main` eca34cc), PR #351. Follow-up of wide-51 (#344): "the size
of the phase rank for a variance outcome with persistent controls". Research only: no strategy,
no gate, **nothing re-scored, no verdict or count change, nothing adopted**. No download (0
bytes); per-draw arrays (40 npz files, 28 MB) stay in a local scratch folder.

- Card [`cards/variance-null-1.md`](cards/variance-null-1.md), pushed before any number
  (26b3c72, 10:13 UTC).
- Code `research/lib/variancenull1.py` and offline tests `tests/test_variancenull1.py` (4),
  pushed before the run (f376a7b). The tests caught one sign slip in the predicted-side t mask
  before the push. Code check before any draw: the batched fitter equals `wide28.fit` to 1.3e-12
  on W83's real dose at k = 0 and all 40 shifts, and reproduces W83's t -1.543, shifted rank 1,
  phase rank 3 and IAAFT rank 5 (seed 5183).
- Output [`results/variance-null-1.md`](results/variance-null-1.md) (all tables, mirror side,
  paired differences), [`results/variance-null-1.json`](results/variance-null-1.json); post hoc
  [`results/variance-null-1-posthoc.json`](results/variance-null-1-posthoc.json).
- One run (five processes, one per null dose, about 4 minutes); nothing cut (the IAAFT family ran
  on all 2,000 draws).

## Design (from the card)

W83's real 1,020 rows (1940-07 .. 2025-06, NW 3) and real controls; only the dose is replaced by
a null series over W83's dose months (1927-01 .. 2025-09, 1,185 months), so the shifted calendars
(k 25..103) and the surrogate span are W83's. Three designs fitted to the same doses: **V** (ln RV
over m+2 .. m+4, controls rv, rv12, c12, c1: W83's gate), **VL** (level RV, same controls: the
skew contrast; W83's outcome is already the log, so the level is the variant), **V0** (ln RV,
controls c12, c1: no persistent variance control). Null doses: WN (white noise), AR (AR(1) at
W83's acf1 0.953), IV (IAAFT surrogates of W83's real dose), TR (linear trend of 3 stationary SD
plus the AR noise), RW (random walk). 2,000 draws each; per draw the true t, 40 shifted t, 40
phase-surrogate t and 40 IAAFT-surrogate t.

## Result (V, W83's gate design; predicted side b < 0; MC SE 0.3-1.1 points)

| Null dose | T: t <= -2 (ref 2.28) | S: shifted rank | P: phase rank | I: IAAFT rank | F: gate's family | B: both | G: full rule | SD of t |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WN | 2.4 | 5.4 | 4.9 | 5.0 | 5.1 | 5.4 | **2.1** | 1.02 |
| AR (acf 0.953) | **6.4** | **13.5** | 4.7 | 4.3 | 4.3 | 3.1 | **2.7** | 1.30 |
| IV (W83's spectrum) | **4.5** | **9.4** | 6.2 | 5.5 | 6.3 | 4.6 | **3.5** | 1.20 |
| TR (trend) | 27.1 | 14.4 | **9.5** | 9.5 | **9.8** | 5.0 | **5.0** | 2.35 |
| RW | 32.3 | 24.5 | 6.3 | 7.2 | 7.3 | 4.2 | **4.2** | 2.67 |

Rank rates against 4.88%; mis-sized above 7.3%, "clearly" if still above after minus 2 MC SE; T
mis-sized above 3.42%. Mirror side (b > 0) the same within MC error (`results/variance-null-1.md`).
Null widths: the median SD of a draw's 40 shifted t is 0.85 (AR), 0.37 (RW) against an SD of the
true t of 1.30 and 2.67: the shifted family is too narrow for persistent doses, as on return
designs. The phase and IAAFT families track the true t's width for the stationary doses (1.25 / 1.26
against 1.30 in AR) but not for the trending ones, where they are too narrow as well (1.85
against 2.35 in TR, 2.36 against 2.67 in RW): TR is where P, I and F leave the line.

**Skew (VL against V, paired):** the level outcome is not worse; it is a little better sized: T
1.3 / 4.2 / 3.0% (WN / AR / IV), 1.1-2.2 points below V (paired SE 0.4-0.6); P 3.5-5.0%; G
1.2-2.4%. The outcome's skew does not drive any mis-size.

**Persistent controls (V0 against V, paired):** dropping rv and rv12 inflates the t and the
shifted rank (AR: T 20.0%, +13.6 points, SE 0.8; S 19.0%, +5.5; IV: T 7.5%, S 13.1%), while P, F
and G move by about 1 point or less for the stationary doses (G 2.0-3.5%). By the card's rule 4
(beyond 2 paired SE) **the variance controls change the size** of S in every null dose, of T in
all but WN, and, by small amounts, of F for IV (-1.1, SE 0.5); P for IV (-1.0, SE 0.5) and G for
AR (+0.8, SE 0.4) sit at 2 SE, not beyond. The variance controls absorb most of the outcome's
persistence; what is left still widens the t on V.

**Post hoc (not on the card): longer NW lags do not fix the t.** The same doses on V with NW 3, 6,
12, 24: P(t <= -2) 6.4 / 5.4 / 4.8 / 4.3% (AR), 4.5 / 4.0 / 3.9 / 3.9% (IV), 2.3-2.6% (WN),
24.6-32.3% (TR, RW); the t value that is beaten 2.28% of the time is -2.51 / -2.44 / -2.38 /
-2.36 (AR) and -2.36 .. -2.28 (IV). A persistent dose against a persistent residual has a t null
wider than NW's at any of these lags on 1,020 monthly rows.

## Card rule 3

- **(a) No new convention: yes.** G is sized on V for WN, AR and IV (2.1 / 2.7 / 3.5%) and P is
  not clearly mis-sized for any of them (4.9 / 4.7 / 6.2%). The current rule ("both" + t, the
  phase or IAAFT family by end gap) carries over to variance outcomes as is. On the trending
  doses G is 5.0% (TR) and 4.2% (RW): at the nominal level, not above the 7.3% line.
- **(b) Log outcome required: no** (VL clearly mis-sized in 0 of WN, AR, IV).
- **(c) Surrogate rank not enough: no** (P not clearly mis-sized in AR or IV).
- **(d) t bar too low: fires.** T is clearly mis-sized on V for AR (6.4%, SE 0.6) and, just,
  for IV (4.5%, SE 0.5; 4.5 - 1.0 = 3.5 > 3.42). **Card's proposal as written (for the owner,
  not adopted):** a stricter t for variance gates with a persistent dose, at the generator's
  2.28% quantile (-2.51 AR, -2.36 IV, so about abs 2.4-2.5). This lane's own view, beside it: (a)
  also holds (G 2.1-3.5%), so the full rule already keeps its size through the ranks; the
  stricter bar matters mainly for t read alone (shown cells).
- **(e) Phase-only: fires as written, but not recommended.** The code read the card's "P and G
  are sized there" as: S clearly mis-sized in AR or IV, and in both AR and IV P not clearly
  mis-sized and G at or below 4.88%. S is clearly mis-sized for AR and IV while P is not and G is
  sized there, so on stationary doses the shifted rank only costs power (phase
  rank with t: 3.8% AR, 4.0% IV). The trending doses show why it stays: the phase family
  is mis-sized for TR (P 9.5%, phase with t 9.4%) and the end-gap switch to IAAFT does not fix it
  (F 9.8%); the shifted rank is what brings "both" back to 5.0%. Dropping the shifted rank would
  trade the trend guard for power on stationary doses; this record recommends keeping "both"
  (shift-wave-1 kept it for the same reason on return designs).

## W83 (descriptive; its verdict does not change)

W83's card rule is the only one that can move it, and nothing here re-runs it. Its shifted rank 1
of 41 is the kind of event the shifted family gives a persistent null dose 9-14% of the time
(S for IV and AR); its phase rank 3 of 41 was a fail under a phase family that this study finds
not mis-sized (4.7-6.2%). Its t -1.54 is beaten (t <= -1.54) by 12.1% of AR null doses and 9.4% of IV
null doses on V. Its shown cells past abs 2: no rv12 -2.08 and revised dose -2.03 lie inside V's
2.28% quantile for persistent doses (-2.36 IV, -2.51 AR); level RV -2.24 lies inside AR's VL
quantile (-2.26) but just past IV's (-2.09). They were noted only under W83's own rule, which
this does not change. W83 stays dead.

## Lead's calls (after a fresh review that reproduced code and numbers to 1e-12; reversible by the owner)

- (d) goes to the owner as an **open proposal, not adopted**.
- (e) phase-only is **rejected** (trend dose: phase rank with t 9.4%; the shifted rank brings the
  rule back to 5.0%): keep "both". The power study of (e) is **not queued**.

## Guesses against results

- T on V 2.0-3.5% for WN, AR, IV: **wrong** for AR (6.4%) and IV (4.5%), right for WN (2.4%).
  VL somewhat higher from skew: **wrong** (VL lower: 1.3-4.2%).
- S: WN 5-6%, AR and IV 9-15%, RW 15-25%: **right** (5.4, 13.5, 9.4, 24.5%).
- P 4-6.5% for WN, AR, IV: **right** (4.9, 4.7, 6.2%). TR clearly mis-sized: **right** (9.5%).
  F sized-ish on TR because of the switch: **wrong** (9.8%: IAAFT is mis-sized on the trend too).
- G 1-3% everywhere, proposal (a): **partly** (2.1-3.5% on the stationary doses, 4.2-5.0% on the
  trending ones; (a) holds, but (d) and (e) also fire).
- V0: S and P a little higher, T within 2 SE: **partly** (S +3.3 to +5.7 points; P within 1 point;
  T +13.6 points for AR, wrong).

## Caveats

- One real design (W83's rows and controls). The size of the t depends on the residual's
  persistence after the controls; a variance gate with other controls or another horizon needs
  its own check (V0 shows how much the controls matter).
- The trend generator is one shape (a straight line of 3 stationary SD); TR's G of 5.0% sits at
  the nominal level, and other trend shapes (a break, a slow cycle) were not tried.
- Rates are on the predicted side; the mirror side and the two-side mean agree within MC error.
- 2,000 draws: MC SE 0.3-0.6 points at 2-7%, about 1 point at 25-30%.
- The card listed `shiftwave1` among the imports; the code does not import it (it reuses
  `gatenull2`'s surrogates and NW t, `wide51`'s rows and `wide28.fit` for the check, and writes
  its own small fitter on shift-wave-1's pattern).

## Rows logged

`tries.md`: two `note` rows (the study, the post hoc NW-lag line); no strategy try, no screen,
no count change.

## Follow-ups

- **DEEPER (method)**: why the surrogate families fail on a linearly trending dose (TR) on this
  design, and whether a detrended surrogate (surrogate of the dose's residual around its line,
  trend added back) restores the size; only if a future variance gate's dose has end gap > 1.
- **DEEPER (method, cheap)**: the same size table for the next variance-outcome gate's own design
  (other asset, other controls), run before its gate as a dry-run line; the code takes a design.
- Open proposal for the owner (not adopted, lead's call): (d) a stricter t (about abs 2.4-2.5)
  for variance gates with a persistent dose, mainly for t read alone (shown cells).
