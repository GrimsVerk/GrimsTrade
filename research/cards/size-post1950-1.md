# Card size-post1950-1: size and power of the post-1950 JST world gate rules (W62, W65, W71 designs)

Lane `size-post1950-1` (2026-12-03, UTC; DEEPER methods lane, simulation). Next-steps 16(l2),
from annual-size-1 (#302). Methodology study: no strategy, no backtest, no new gate, **no verdict
changes, no count change, nothing adopted** (descriptive only). **Card written and pushed before
any number of this lane is computed.**

## Question

annual-size-1 found, on the pre-1939 JST world designs (37-46 rows, 3-year outcomes,
outcome-forward calendars), that the NW t is conservative on an equity-minus-bond outcome (O68)
but no evidence at all on a slow bond-minus-bill outcome (O69: |t| >= 2 in 28-50% of AR nulls),
and that a dose step lined up with the outcome's era shift breaks every rule there. It did not
simulate the post-1950 designs. This lane asks, for persistent synthetic doses on the real
post-1950 outcome designs:

1. What is the size of (i) the NW t alone (|t| >= 2; one-sided t >= 2 on the predicted side),
   (ii) **E** = t plus rank <= 2 of 41 among the ordinary **earlier-dose calendars** (dose
   B(t-k) against the gate's own rows, k = 3..42: the family W62, W65 and W71 used), (iii) **I**
   = t plus IAAFT rank <= 2 of 41, (iv) **B** = t plus both, (v) **SQ** = the status-quo acf rule
   (E if the gate-span acf1 < 0.8, else B)?
2. Does annual-size-1's split hold after 1950: is NW t sized on equity outcomes and oversized on
   a bond-minus-bill outcome? (Two auxiliary designs with W71's exact shape and rows but other
   outcomes isolate the outcome: equity minus bond, bond minus bill.)
3. Do the rules keep size with a dose step lined up with a post-war era cut, and what power do
   they have against gate-sized effects?
4. Descriptive (wide-43's DEEPER follow-up): how often does "one half of the gate crosses 2
   while the other is negative" happen under the same nulls (W71: 1984-2016 t +3.53, 1951-1983
   -0.96, full t +1.58)?

Not redone: annual-size-1 (pre-1939, outcome-forward calendars, 37-46 rows); gate-null-2 (#207,
long monthly designs, shifted calendars vs phase surrogates); gate-null-4 (post-2008 break,
monthly US); gate-null-5/6, acf-rule-1, panel-dk-size-1, panel-snull-2 (panel or real-dose
nulls). None simulated the 66-69-row post-1950 annual world designs, their earlier-dose
calendars, or the half-sample pattern.

## Data and code

No new download. Cached JST R6 only (`JSTdatasetR6.xlsx`, CC BY-NC-SA 4.0: statistics only).
Code `research/lib/sizepost1950.py`, importing (not copying) `research/lib/annualsize1.py`
(`t_stats`, `rank`, `rule_rates`, `acf1_rows`, `iaaft_batch`, `se`, `load`) and the gates' own
builders (`wide36`, `wide38`, `wide41`, `jstgates1`); offline tests
`tests/test_sizepost1950.py` (the vectorised t equals `wide36.fit` with `shift=k` for the true
and earlier-dose calendars on synthetic data; the half-sample pattern; the step; rates).

## Design

**Outcome designs (real, fixed, rebuilt as the gates did; check: rows must match):**

- **O62** (W62, wide-36): equal-weight JST world equity minus bills (jst-gates-1 drop list, >= 8
  markets) of year t+2; controls Y(t+1), world GDP growth of t (17 countries, wide-36's set),
  mean `eq_dp` of t+1; NW 2; dose years 1950-2018, **69 rows**; predicted b > 0.
- **O65** (W65, wide-38): world equity minus government bonds of t+2; controls Y(t+1), world GDP
  growth of t (wide-38's 12), world credit-cycle level cbar(t) (wide-38's, from the real credit
  data: a control, not the dose), mean `eq_dp` of t+1; NW 2; dose years 1952-2017, **66 rows**;
  predicted b > 0.
- **O71** (W71, wide-43): mean world equity minus bills over t+2..t+4; controls Y(t+1), Y(t),
  world GDP growth of t (wide-38's 12); NW 3; dose years 1951-2016, **66 rows**; predicted b > 0.
- **X71eb / X71bb** (auxiliary, not gates; for question 2): O71's exact shape, rows, controls and
  lags with the outcome replaced by world equity minus bonds (X71eb) or world bonds minus bills
  (X71bb), each with its own Y(t+1), Y(t) controls. Both signs are reported (no predicted sign).

Check before any simulation: rows 69 / 66 / 66 / 66 / 66 and every earlier-dose calendar keeps
all rows (the synthetic dose covers dose years from the gate's first year minus 42). If not,
stop and say so. The check also prints outcome-only statistics (no dose): the outcome's lag-1
acf on the gate rows and its era shift at 1984 (mean after minus before, in outcome SDs), to say
which sign a 1984 step favours.

**Doses (synthetic, independent of the outcome):** AR(1), unit marginal SD, stationary start,
on dose years gate start - 42 .. gate end, phi in **{0.30, 0.50, 0.70, 0.80, 0.90, 0.95}** (the
real doses' acf1: W62 0.42, W65 0.65, W71 0.38), with or without an era **step of +1.5 AR SDs
on dose years >= 1984** (1984 is the half-sample cut all three gates used, 1983/1984 or
1984/1985; the earlier-dose calendar k sees the step at 1984 + k, IAAFT moves it). Realised
gate-span acf1 and the realised step (gate rows, after minus before / SD) are printed.
**No real dose is used in this lane, not even resampled** (no IAAFT copies of real doses: that
avoids annual-size-1's cell R alignment leak entirely). 5 designs x 6 phis x 2 steps = 60 null
cells.

**Per draw:** the true t; 40 earlier-dose calendars (k = 3..42, same rows, dose of t - k); 40
IAAFT surrogates (`gatenull2.iaaft_surrogates` via `annualsize1.iaaft_batch`) of the draw's dose
over each gate's own IAAFT span (W62: the dose span the gate fitted, here 1908-2018; W65:
1910-2017 as wide-38; W71: 1951-2016 as wide-43), fitted on the true rows; the two half-sample
t's of the true dose on the gate's own halves (W62 1950-1983 / 1984-2018, W65 1952-1984 /
1985-2017, W71 and the X designs 1951-1983 / 1984-2016; same controls and lags). Ranks strict as
the gates count them; NaN placebos skipped.

**Draws and seeds:** 2,000 per null cell (MC SE of a 5% rate about 0.49 points), 1,000 per
power cell. numpy `default_rng([5150, design number, phi x 100, step x 10, size x 10])`, fixed in
the code before the first run. MC SEs printed next to every rate.

**Power (planted-signal controls; `control` rows in tries.md):** on O62, O65, O71 only, the
regression's outcome becomes y(t) + beta z(t) on every gate row (z the dose standardised on the
gate span), controls unchanged; the earlier-dose calendars and IAAFT surrogates are fitted to the
same planted outcome (so the placebos see the echo through persistence). beta in the predicted
sign at 1x and 2x a benchmark per dose SD: O65 +0.0222 (W65: +0.117 x 0.19), O71 +0.0282 (W71:
+0.106 x 0.266); O62 +0.0222 (W65's: W62's own estimate is wrong-signed and tiny, -0.016 x
0.20). 3 designs x 6 phis x 2 steps x 2 sizes = 72 power cells. The benchmarks are failed gates'
slopes: "gate-sized" means only "an effect of that slope".

**Half-sample pattern (descriptive, question 4):** per draw, **H+** = one half has t >= 2 on
the predicted side (b > 0 for the X designs: both signs shown) and the other half's t < 0;
**H2** = one half |t| >= 2 and the other half's t of the opposite sign. Rates over draws, all
draws and among draws whose full-sample t is in [1, 2) on the predicted side (W71's full t +1.58
was there). The halves of the placebos are not fitted: under these nulls each placebo is a draw
of the same stationary process, so the true-dose rate is also the rate the gate's own
earlier-dose null would show. Reported for null and power cells.

## What is reported (fixed now)

Per cell and sign: rates of T (one-sided), |t| >= 2, E, I, B, SQ, rank-only rates for E and I,
share with acf1 >= 0.8, mean earlier-dose and IAAFT null SD and median, true t SD, H+ and H2
(all and conditional on full t in [1, 2)), realised acf1 and step. Calibration line (descriptive):
the simulated null SDs beside the gates' own (W62 shifted 1.11 / IAAFT 1.32; W65 1.05 / 1.17;
W71 1.07 / 1.14).

## Labels (descriptive, fixed now; no rule adopted)

- Nominal rank level 2/41 = 4.9%. A rule **keeps its size** in a cell if its false-pass rate is
  <= **7.3%** (gate-null-2's mis-size line, as annual-size-1), **oversized** above it. For step
  cells the two signs are labelled separately (the favoured sign is the one the outcome's 1984
  era shift favours with an upward dose step).
- A power gap between two rules is **material** if > 5 points (#207's line): the power cost line
  is B vs E (what requiring IAAFT too costs) and SQ vs E.
- **The split holds after 1950** if, without a step, |t| >= 2 on X71bb exceeds 10% for phi >=
  0.8 while on X71eb and O71 it stays <= 7.3%; **does not hold** if X71bb stays <= 7.3% at every
  phi; otherwise **partly**.
- **The post-war rules keep their size** on a design if SQ (the rule the gates used, or B where
  the card chose both, W65) is <= 7.3% in every no-step cell for both signs.
- No verdict changes: W62, W65, W71 stay FAIL, R62 / R65 / R71 stay not run, whatever the
  tables say.

## Guess (before any number)

One-year equity outcomes (O62, O65) are nearly white: NW t near nominal (|t| >= 2 4-8%), E and
SQ 1-4%, every rule sized. O71 (overlapping 3-year mean, NW 3 on 66 rows) mildly oversized t
(|t| >= 2 8-15% at phi >= 0.8), E and B sized. X71bb: post-war bonds minus bills has a slow
1950-1981 / 1982-2020 swing, so |t| >= 2 20-40% at phi >= 0.8 (the split holds), E oversized
(6-10%) but B sized. The 1984 step: on X71bb the favoured sign breaks E and I (10-20%); on the
equity designs little harm. Half-sample H+ about 5-10% of nulls on the 3-year designs, 3-5% on
the one-year ones. Power at 1x for B: 20-50% (falling with phi).
