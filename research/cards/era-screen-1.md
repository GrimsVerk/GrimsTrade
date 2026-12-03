# Card era-screen-1: the era-dummy screen as a curve over break years 1960-2005

Lane `era-screen-1` (2026-12-03, UTC; DEEPER methods lane, simulation; the era-break-1
follow-up "DEEPER (era-break-1): the era-dummy screen as a curve (step-cell false passes
against |era-dummy t| over break years 1960-2005), to replace the post hoc 1.5"). Methodology
study: no strategy, no backtest, no new gate, **no verdict changes, no count change, nothing
adopted**; any threshold below is proposed only (open decision 7 stays open).
**Card written and pushed before any number of this lane is computed.**

## Question

size-post1950-1 (#312) found, post hoc, that the sign of the era-dummy t (NW t of
1[dose year >= Y] in the gate's own regression, outcome-only) names the side on which an aligned
dose step at Y breaks the post-1950 rules, and proposed |era-dummy t| >= 1.5 as a screen for
"dangerous". era-break-1 (#320) scored that screen out of sample at 1973 and 1980: 8 of 10 right
(no dangerous design-year missed, two elevated false alarms), but the size of t did not order
the damage (O62 at 1980, t +1.58, dangerous; X71bb at 1973, t +2.57, not). Ten design-years on
five outcome histories cannot fix a threshold. This card sweeps the break year:

1. Across break years 1960-2005, how well does |era-dummy t| at Y predict whether a +1.5 AR-SD
   dose step at Y is **dangerous** under the current rules (no remedy)?
2. Which threshold (if any) misses no dangerous design-year, and what does it cost in false
   alarms? Does it replace 1.5?
3. Do carded alternatives predict better, in particular one that mimics the earlier-dose rule
   (the reason X71bb at 1973 held)?

Not redone: era-break-1's DUM variants (no dummy is fitted here: NONE only); the dummy-year
tolerance (separate DEEPER follow-up); power (no planted effect here). No record sweeps the step
year on the post-1950 designs (searched `tries.md`, `gate-null.md`, the size-post1950-1,
era-fix-1 and era-break-1 records).

## Data and code

No new download. Cached JST R6 only (CC BY-NC-SA 4.0: statistics only). Code
`research/lib/erascreen1.py` **imports** `erabreak1` (step paths with a break-year argument,
seeds, rule rates through `annualsize1`), `sizepost1950` (designs, NW t, era-dummy t) and
`annualsize1`; it adds only the NONE-only draw loop, the outcome-only predictors and the
AUC / threshold tables. Offline tests `tests/test_erascreen1.py` pushed before the first run.

## Designs (as size-post1950-1 / era-break-1)

O62 (W62), O65 (W65), O71 (W71) and the auxiliary W71-shaped X71eb (equity minus bonds) and
X71bb (bonds minus bills), rebuilt by `sizepost1950.designs()` (69 / 66 / 66 / 66 / 66 rows, else
stop). Rules, controls, rows, IAAFT spans and the 40 earlier-dose calendars exactly as there.

## Cells, seeds, draws (fixed now)

- **Break years Y = 1960, 1965, ..., 2005** (10 years) x 5 designs = **50 design-years**; phi
  0.30, 0.50, 0.70, 0.80, 0.90, 0.95: **300 null cells**. Dose: synthetic unit-SD AR(1) plus a
  +1.5 AR-SD step on dose years >= Y (era-break-1's `ar1_step_year`). No real dose, no planted
  effect.
- **2,000 draws per cell** (MC SE about 0.6 points at 7.3%). If a timing check on one cell shows
  the full run would not finish by 08:55 UTC, 1,000 draws (MC SE 0.8), stated in the record.
- **Seeds: era-break-1's step-cell seeds** `default_rng([5150, design, phi*100, 15, 0, Y])`,
  batches of 100 (AR paths, then one IAAFT batch). **Code check**: at Y = 1980 with 2,000 draws,
  NONE must reproduce era-break-1's 1980 NONE rows in `results/era-break-1.json` exactly (T, E,
  I, B, SQ both signs, |t| >= 2), else stop and fix before reading anything.
- **Variant: NONE only** (the gates' fits as they are).

## Outcome rate per design-year (the thing to predict)

- Rules B and SQ (as era-break-1), favoured side = sign of the era-dummy t at Y.
- **Dangerous** (era-break-1's rule): B or SQ over 7.3% in at least two of the six phi cells,
  on the favoured side or on the other side (either side counts, as era-break-1 scored the
  screen). The favoured-side and other-side counts are reported separately.
- **Borderline label**: a design-year whose second-highest favoured-side max(B, SQ) over phi
  lies within one MC SE of 7.3% (either way); counted and shown, the main reading uses the
  labels as they fall.
- Severity (descriptive): the design-year's max over phi of max(B, SQ) on the favoured side.

## Predictors (outcome-only, fixed now, computed by the script beside the rates)

- **P1 (primary): |era-dummy t| at Y** (`sizepost1950.era_dummy_t`: NW t of 1[dose year >= Y]
  on the true rows with the gate's controls and lags).
- **P2: |raw outcome shift| at Y** in outcome SDs (mean after minus mean before, over the SD;
  #312 found it misnames the side; expected weak).
- **P3: standardized step**: |coefficient on the dummy| / SD of the residuals of the same OLS
  fit (a step-size / SD measure without the NW and the balance of rows).
- **P4: calendar margin**: the era-dummy t's favoured-signed value at Y minus the second-largest
  favoured-signed era-dummy t of the 40 earlier-dose calendars (each calendar's own rows, dummy
  1[that calendar's dose year >= Y]). A pure step dose passes the earlier-dose rule iff this is
  > 0, so P4 mimics rule E for a large step; P4 can be negative.
- **P5: joint screen**: P1 >= 1.5 and P4 > 0 (a yes/no screen, scored on hits only, no AUC).

## Statistics (fixed now)

- For P1-P4: **AUC** over the 50 design-years (dangerous vs not; ties count 1/2), with a
  **cluster bootstrap SE** (resample the five designs with replacement, 2,000 resamples, keep
  their ten years together; resamples with no dangerous or no safe design-year are skipped and
  counted) and the paired AUC difference P_j minus P1 with its cluster bootstrap SE.
- **Threshold table** for P1: thresholds 0.50, 0.75, ..., 3.00: flagged, dangerous caught,
  missed, false alarms. Also the same at the cell level (300 cells: favoured-side
  max(B, SQ) > 7.3%) as a check.
- **Curve**: the 50 design-years sorted by P1 with their severity and label (the record's main
  table), and the share dangerous by P1 bin (< 1, 1-1.5, 1.5-2, 2-3, >= 3).
- MC SE of every rate: binomial on the draws (`annualsize1.se`). MC noise in the labels is
  covered only by the borderline count, not by the AUC SE.

## Reading rule (fixed now)

1. **t\***: the largest P1 threshold on the 0.25 grid with **no dangerous design-year missed**
   (sensitivity 100%); report its false alarms and specificity, and the same for 1.5.
2. Verdict on the 1.5 screen:
   - **1.5 confirmed**: AUC(P1) >= 0.85 and t\* in 1.25-1.75;
   - **screen holds, threshold moves to t\***: AUC(P1) >= 0.85 and t\* outside 1.25-1.75;
   - **weak screen**: 0.70 <= AUC(P1) < 0.85 (state the misses of 1.5 and t\*);
   - **no usable screen**: AUC(P1) < 0.70.
3. An alternative P2-P4 **beats P1** if its AUC exceeds P1's by more than two cluster bootstrap
   SE of the paired difference; **ties** otherwise. P5 is scored against P1 >= 1.5 on hits and
   on misses of dangerous design-years (a joint screen that misses one is not proposed).
4. Era-break-1's 1973 rows and #312's 1984 rows are not in the grid; they are shown beside as
   earlier evidence only, not scored.

## Guess (before any number)

AUC(P1) about 0.80-0.90 (a weak-to-holding screen); t\* about 1.25-1.5 (dangerous design-years
cluster on X71bb across most years 1970-1990 and on O62 near 1980); P2 weaker (AUC < 0.75); P3
about equal to P1; P4 beats P1 or ties with fewer false alarms; 10-20 of the 50 design-years
dangerous, most of them on X71bb.
