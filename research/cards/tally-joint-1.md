# Card tally-joint-1: a joint draw of the failed panel gates that keeps each gate on its own span, so the cross-gate dose correlations and each gate's own power hold together without calibration

Lane `tally-joint-1` (2026-12-07, UTC; DEEPER / meta lane, descriptive; tally-2's (#372)
DEEPER follow-ups 1 and 2). **Card written and pushed before any number of this lane is
computed.** No strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted.** **Post hoc by construction:** every gate in the tally
is a known fail, and the draw is redesigned after tally-2 showed which checks its draws failed.

Known before the card (records only, no new number): tally-2's tables (J main r95 0.81% / r90
0.61%, J2 0.83% / 0.61%, post hoc marginal-calibrated 0.89-0.91% / 0.65-0.67%, S2 1.10-1.13%;
J2's marginal power above the gates' own runs for W56 at r 2% 62.2 against 51.4% and W59 86.4
against 81.3%), its check tables (J2 keeps all ten dose correlations within 0.10; J dilutes
W55-W56 and W53-W56), tally-3's check E (W41n with W38 +0.06, with W39 -0.04), and the designs'
calendars: quarterly W53 / W54 280 quarters (offset 0), W55 260 (offset 20), W59 196 (84), W56
161 (119); annual (JST years) W38 1880 + 67 years, W39 1880 + 140, W41n 1900 + 59.

## Question

tally-2 drew the five quarterly gates (W53, W54, W55, W56, W59) on one 280-quarter calendar.
That kept their dose dependence (J2) but changed the late-starting gates' own surrogates (their
draws are pieces of a longer series, not circular on their own span), so W56 and W59 got more
power than in their own runs and the headline needed a post hoc calibration (0.81% card against
about 0.9% calibrated). W38 and W39 (and W41n) were taken as independent. Here: **a joint draw
in which every gate's surrogate is a shared-phase surrogate on its own span, with the phases
drawn jointly across the gates**, verified on both checks before any joint rate is read, applied
to the five and to the JST gates, and then the r90 / r95 of tally-2's eight with no calibration.

## Design (fixed now)

**Error model, fitter, rule: unchanged.** panel-power-1's PS cell per gate
(`panelpower1.batch_stats`, `beta_for`, `sd_y`, `resid_sd`, imported unchanged): the real outcome
is the noise, a surrogate D of the gate's own dose is the planted dose, y' = y + beta D at lag 0
with partial R^2 r. Rule (d) per gate and draw (tally-2's `rule_d`): b on the predicted side, DK
abs t >= 2, shifted rank <= 2 of the gate's calendars + 1 (W57 1), IAAFT rank <= 2 of 41, abs t
above the nested S 95% line (1,000). Gate designs loaded as tally-1 / tally-2 (`tally2.Joint`,
`tally1.load`) and tally-3 (`tally3.load` for W41n).

**Construction J3 ("own-span re-phasing of a joint union draw").** Per cluster (quarterly five;
JST W38, W39, W41n):

1. *Joint union draw:* tally-2's J2 step unchanged up to the inverse FFT: every gate's market
   columns stacked on the union calendar (undefined cells filled for the phase draw only by
   `tally2.fill_stack`, the best linear prediction from the other gates' doses for the same
   market and period), one random Fourier phase per union frequency common to all columns,
   back-transformed: a continuous joint series X (union periods x all columns).
2. *Own-span phase per gate:* for gate i, X is restricted to the gate's own rows (its offset to
   offset + G_i) and columns and Fourier-transformed **on its own span G_i**; the gate's own
   zero-filled, market-demeaned dose (exactly the input of `paneldksize1.shared_phase`) is
   transformed the same way; the gate's phase at each own frequency k is
   theta_i(k) = arg sum_m Xhat_m(k) conj(F_m(k)) (the common rotation that brings the gate's own
   spectrum closest, in least squares over all its cells, to the joint draw on its span); 0 at
   frequency 0 and at Nyquist (G_i even), as in `shared_phase`.
3. *Own-span surrogate:* gate i's draw is `shared_phase` on its own grid with the phases
   theta_i in place of uniform draws: inverse FFT on G_i, read at the defined cells, rank-remapped
   per market to its own real values, demeaned by period over its own markets if the gate's S is
   demeaned (the five yes; W38, W39, W41n no).

Why both checks should hold by construction: every gate's draw is a circular shared-phase
surrogate of its own dose on its own span, with exactly its own Fourier amplitudes (each market's
periodogram and the cross-market spectrum within the gate are those of its own run); a gate whose
own span is the union span (W53, W54; W39 for the JST cluster) gets theta_i = union phase plus a
fixed offset per frequency, i.e. iid uniform phases, **the law of its own run exactly**. For the
shorter gates theta_i(k) is uniform at each k but weakly dependent across neighbouring k (each
own frequency mixes the union frequencies near it); check (b) tests whether that changes their
power. The cross-gate dependence comes from step 1 (J2, which kept all ten dose correlations);
step 2 loses part of it for the short gates (the own-span approximation of the joint draw is not
exact); check (a) tests whether the loss stays inside the tolerance. With iid own-span phases and
nothing else, the drawn correlation of two gates with nested spans cannot exceed about
sqrt(short / long span) of the real one, so exact marginal law and exact dependence cannot both
hold; J3 trades a small phase dependence in the short gates for the dependence.

**Pre-stated fallback (only if J3 fails check (a); chosen on check (a) alone, before any rate):**
J3s(h): step 1's union phases replaced by the argument of a complex Gaussian white sequence over
the union frequencies smoothed with a Gaussian kernel of h union bins (h = 1, then 2; the smallest
h that passes (a) is run). This makes neighbouring union phases co-move, so the short gates'
own-span phases follow the union draw more closely; it also makes the long gates' phases weakly
dependent (check (b) then tests them too). If no variant passes (a), J3 is run anyway and
reported with (a) failed and the shortfall named; no headline is called "passing both".

**Draws and seeds.** 1,000 joint draws per cluster (40 batches of 25), r grid tally-2's R2 (0,
0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4%), nested S 1,000, IAAFT 40 x 30 rounds. Quarterly union
stream = tally-2's [3622, 1, batch] (so J3's step 1 is J2's draw, paired), per gate IAAFT /
nested S [3625, gate, batch, 1 / 2]; JST union stream [3625, 50, batch], per gate [3625, 50 +
gate, batch, 1 / 2]. Batches checkpointed to the local cache `tally-joint-1/`, each gate's
process regenerating the joint batch. Up to 6 processes x 2 BLAS threads, total RSS < 3 GB. CPU
only. No download.

## Checks (all before any joint rate is read)

0. Offline tests: (i) `shared_phase` with given phases equals `paneldksize1.shared_phase` on the
   same stream; (ii) J3 with one gate whose span is the union and no fill equals
   `paneldksize1.shared_phase` on the same stream (to 1e-10); (iii) theta_i of a gate equals the
   union phase plus a fixed offset when its span is the union span.
1. Cache: each gate's real t as recorded (tally-2's five; W38 -1.875, W39 and W41n their tally-1
   / tally-3 values to 1e-3).
2. **(a) Dependence:** mean over the first 200 joint draws of each pooled dose correlation (tally-1's
   `pair_corr`, common cells) against the real one, **within 0.10 for all ten quarterly pairs**
   (tally-2's tolerance), and for the JST pairs with at least 200 common cells (W38-W39, W38-W41n,
   W39-W41n). Reported next to J2's mean (tally-2) for the ten.
3. **(b) Marginals:** each gate's rule (d) power on the joint draws against its own PS run
   (panel-power-1: W39, W53, W55, W56; tally-1: W38, W54, W59; tally-3: W41n) at every r of the
   own run's grid (0, 0.25, 0.5, 1, 2, 4%): z = difference / SE of the difference (two
   binomials). **Pass: every abs z <= 3** (tally-2's check 5 rule) **and** the number of abs z > 2
   no more than the 0.05 x cells expected by chance plus 2 SD of that count; all z listed. Read
   from per-gate marginals only (no all-fail share is computed before (a) and (b) are written
   down).
4. Size at r = 0: each gate's rule (d) rate <= 5%.

If (b) fails for a gate, the gap is reported and that gate's role named; **no post hoc
calibration is applied** in any J3 reading (that is the point of the lane).

## Readings (fixed now)

- **F5(r)** = share of joint draws in which all five quarterly gates fail; **FJ(r)** = share in
  which W38 and W39 both fail (JST joint draw); F5_ind, FJ_ind products of the marginals.
- **Main:** F(r) = F5(r) x FJ(r) x (1 - p_W57(r)), F5 and FJ linear in sqrt(r) on tally-2's fine
  grid, W57 from tally-1's cached PS draws (independent: annual July-June dose; tally-2's main
  treated it so). **r90 / r95** = smallest r with F < 0.10 / 0.05. This is tally-2's eight with
  no independence assumption inside either outcome panel and no calibration.
- **Compare:** tally-2's J 0.81% / J2 0.83% / calibrated ~0.9% (r90 0.61 / 0.61 / 0.65-0.67%).
  Also reported, to split the change: (i) J3 five x W38, W39 own runs independent x W57 (only the
  five's draw changed); (ii) S1: min(F5, 1 - p_W57) x FJ (W57 bounded with the five).
- **Side reading (post hoc set, tally-3's "without W41"):** the same with W41n joining the JST
  joint draw (FJ over W38, W39, W41n) and W50 (tally-3's own PS draws, independent), against
  tally-3's 0.62% (calibrated 0.66%).
- **MC error:** 2,000 bootstrap resamples, whole joint draws resampled within each cluster, W57's
  and W50's draws resampled; 5 / 50 / 95% of the main r90 / r95. Target: 5-95% width of the main
  r95 <= 0.20 points (no extension otherwise planned; reported as is).
- Dependence: correlation of t across draws for the JST pairs at r 0 and 1% (the five: next to
  tally-2's J2 values).

W41n is in the JST draw because its dose sits on the same JST year calendar (dose at t1 - 1) as
W38 / W39; it does not enter the main reading (not one of tally-2's eight).

## What it would imply, and what not

If J3 passes (a) and (b), its main r95 is the smallest common partial R^2 the eight failed
gates jointly rule out at 95% with both shared-outcome clusters simulated and each gate's own
power kept, replacing tally-2's pair "0.81% card / ~0.9% calibrated" by one number without a
post hoc step; W57 remains the one independence assumption. It says nothing about any one
mechanism, effects that differ across gates, other lags, or gates outside the set. **No past
verdict changes, no mechanism is resurrected, no count or rule changes; nothing is adopted.**

## Guess (before any number)

(a): J3 keeps the ten quarterly correlations within 0.10 except possibly W55-W56 (real +0.67,
J3 about +0.58-0.62) and W53-W56 (about +0.35); JST pairs small and kept. (b): passes; W56 / W59
marginals back to their own runs (W56 at r 2% about 51-54%). Main r95 about 0.85-0.95% (between
tally-2's card and calibrated numbers, slightly above calibrated because W38 / W39 now co-move),
r90 about 0.65-0.70%. JST t correlation W38-W39 at r 0 about +0.3-0.5. MC width about 0.1 points.

## Size and data

No download (0 bytes); no Yahoo request (cached gate inputs read as they are, through the gates'
own loaders). New per-draw summaries (a few MB) in the local cache `tally-joint-1/`. Code
`research/lib/tallyjoint1.py`, offline tests `tests/test_tallyjoint1.py`, pushed before the first
run. Record `research/tally-joint-1.md`; results `research/results/tally-joint-1.md` / `.json`,
checks `research/results/tally-joint-1-check.md`. Tries: `note` rows only.

## Addendum (20:22 UTC, after check (a) failed for J3, J3s1 and J3s2, before any rate is read)

**Check (a) failed for all three pre-stated variants** on one pair, W55-W56 (real +0.666; J3
+0.305, J3s1 +0.463, J3s2 +0.528), and for J3 also on W53-W56 (+0.264 against +0.411); every
other quarterly pair and all three JST pairs pass ([`results/tally-joint-1-check.md`](../results/tally-joint-1-check.md)).
The loss is larger than the card guessed, also for W55 (260 of 280 quarters): the cause is the
misalignment of the own and union frequency grids (an own frequency k / G_i falls between union
bins and mixes the two nearest, whose phases are independent), not mainly the span ratio; it
shrinks as neighbouring union phases co-move (h = 1, 2). The JST real dose correlations are about
zero (W38-W39 -0.000, W38-W41n +0.061, W39-W41n -0.038): their dependence is the shared outcome
only.

As pre-stated, **J3 is run** (all eight gates, 1,000 draws) and reported with (a) failed. **Post
hoc (this addendum):** J3s(h) with h = 4, then 8 union bins is checked on (a) alone; the smallest
passing h is run beside J3 on the same per-gate seeds (union stream [3625, 60, h, batch]). It is
the headline **only if it also passes (b) and size**; otherwise the lane reports that no variant
of this family passes both checks and gives J3 (and the closest variant) as bounds on either
side, with no calibration. If neither h passes (a), nothing more is run.
