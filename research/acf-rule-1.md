# acf-rule-1: lag-1 acf misses jittery persistence, but on synthetic doses that does not cost the rule its size; W63's oversize lies in its panel design, and "both" would only have brought it to 7.1%

Lane `acf-rule-1`, 2026-12-02 (UTC, from about 21:58). DEEPER methods lane, **descriptive
only**: no strategy, no gate, no new W id, no verdict change, no count change, **nothing
adopted**. Follow-ups 1-2 of dfa-grid-1 (#288, not merged when this ran). Branch `acf-rule-1`
(from `main` a8bbfcc), PR #292. Cached data only (0 bytes downloaded). CPU only, about 2 minutes
of run time.

- Card [`cards/acf-rule-1.md`](cards/acf-rule-1.md), pushed before any number (b091992).
- Code `research/lib/acfrule1.py` (DFA estimator and rotation helpers copied from dfa-grid-1's
  `dfagrid1.py`, unchanged, with attribution), offline tests `tests/test_acfrule1.py` (5; the
  Frisch-Waugh t equals `gatepower.dk_fit` to 1e-8).
- Output: [`results/acf-rule-1-audit.md`](results/acf-rule-1-audit.md) (part 1),
  [`results/acf-rule-1-w63.md`](results/acf-rule-1-w63.md) (part 2a),
  [`results/acf-rule-1-synth.md`](results/acf-rule-1-synth.md) (part 2b).

## Question

The rule from gate-null-2 says the surrogate family gates only when the dose's lag-1 acf is
0.8 or more. W63's DFA dose (acf 0.694) is a slow exponent plus box-grid jitter (dfa-grid-1:
the grid-averaged dose has acf 0.990), so it faced the shifted family alone, and dfa-grid-1 found
an 11.7% false-pass rate for it on rotated real outcomes. (1) Which past gates fell below 0.8
because of jitter rather than low persistence? (2) What do "shifted only" and "both" cost in
size and power for jittery doses? (3) Should the rule read another persistence measure?

## Part 1: audit of the gates whose surrogate family did not gate

Measures on each dose as its gate computed its acf (panels pooled within unit). rho2/rho1
estimates the slow root of "AR(1) + white noise"; phi_L = rho_L^(1/L) with L = one year of
steps (2 for annual); the low-frequency share is the share of the periodogram at periods of two
years or more, next to an AR(1) with phi 0.8 of the same length.

| Gate | dose | stored acf1 | rho1 | rho2/rho1 | rho_L (L) | phi_L | low-freq share (AR 0.8 ref) | class (card rule) | shown-family rank | fails "both" too? |
|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| W63 `inflation-memory` xc | DFA exponent, monthly panel | 0.69 | 0.694 | **0.910** | 0.245 (12) | **0.890** | 0.57 (0.53) | **persistent beneath jitter** | IAAFT 29 of 41 | yes (failed already: wrong sign) |
| W58 `settlement-fails` | weekly fails, minus 52-week mean | 0.68 | 0.684 | 0.809 | -0.162 (52) | n/a | 0.28 (0.15) | genuinely low persistence | IAAFT 34 of 41 | yes (wrong sign) |
| W62 `cycle-sync` | annual Kuramoto r | 0.42 | 0.400 | 0.296 | 0.119 (2) | 0.344 | n/a (annual) | genuinely low persistence | IAAFT 20 of 41 | yes (wrong sign) |
| W41 `cabinet-collapse` | monthly binary events | -0.007 | -0.017 | n/a | 0.032 (12) | 0.751 | 0.08 (0.54) | genuinely low persistence | random-month 39 of 41 | yes (wrong sign) |
| W40 `quake-drift` | daily sparse events (not rebuilt) | +0.008 | - | - | - | - | - | sparse event dose (by construction) | random-day 28 of 41 | yes (wrong sign) |
| W18 `elimination-mood` | daily sparse events (not rebuilt) | -0.001 | - | - | - | - | - | sparse event dose (by construction) | none shown | yes (t > -2) |
| reference: W60 (gated both) | DFA exponent, US | 0.88 | 0.883 | 0.868 | 0.087 (12) | 0.816 | 0.72 (0.54) | above the line | phase 31 of 41 | - |
| reference: W63 grid-averaged dose (not gated) | | - | 0.990 | 0.983 | 0.641 (12) | 0.964 | 0.97 (0.53) | above the line | - | - |

- **Only W63 is "persistent beneath jitter"**; every other audited dose is genuinely of low
  persistence (sparse events, a one-year Kuramoto parameter) or, for W58, a spike dose whose slow
  root estimate (0.81) is under the 0.9 ratio bar, which gate-null-6 already simulated (size
  3.7%).
- **No verdict could change**: every audited gate failed on its sign or t, and each also ranks
  20-39 of 41 in its shown family. Under "both" all would still have failed.
- Not audited (card gated both although acf < 0.8): W50, W57, W59, W65. Not a surrogate rule:
  W41n, W64.
- Measure caveats, found in the run: the W58 dose is its level minus its past 52-week mean, so
  its lag-52 acf is pushed negative by construction (L should stay well inside the detrending
  window); for W41's near-white event dose a tiny rho_12 (0.032) gives phi_12 0.75, so phi_L
  alone is fragile near zero (see part 2b, A cells); the low-frequency share sits above the AR
  0.8 reference for W58 too, so it does not separate the cases and is not proposed.

## Part 2a: W63's real design on rotated outcomes, current dose with the IAAFT family added

dfa-grid-1's setup reproduced exactly (196 rotations, 2,461 rows, DK 18; shifted-only size of
the current dose 11.7%, grid dose under both 2.6%, power 24.0% / 42.3%), plus 40 IAAFT
surrogates per country of the current dose (seed 6363, W63's own card family).

| truth | R^2 | dose | shifted only | **both** | t >= 2 alone | rank-only shifted | rank-only IAAFT |
|---|---:|---|---:|---:|---:|---:|---:|
| none | 0 | current | 11.7% | **7.1%** | 12.8% | 19.9% | 8.7% |
| none | 0 | grid | 7.7% | 2.6% | 7.7% | 26.5% | 5.1% |
| grid | 1% | current | 24.0% | 21.4% | 25.0% | 31.1% | 23.0% |
| grid | 1% | grid | 48.0% | 42.3% | 48.0% | 67.3% | 43.9% |
| current | 1% | current | 54.1% | 49.0% | 59.7% | 66.3% | 56.1% |

- **"Both" would have cut W63's false passes from 11.7% to 7.1%**, just under the 7.3% line and
  still above nominal, at a power cost of 2.6 points (truth A) or 5.1 points (truth B).
- **Most of W63's oversize is not the rank rule but its t**: the DK t alone is past 2 in 12.8%
  of rotations (nominal 2.3%). With 7 co-moving countries, 18 lags and a 12-month overlapping
  outcome, the t is too wide; the shifted rank (rank-only 19.9% against 4.9% nominal) does not
  fix it because the shifted doses share the slow part. IAAFT ranks are closer to nominal (8.7%).
- 196 overlapping rotations of one history: SE of a 7% share is several points; descriptive.

## Part 2b: synthetic jittery and AR(1) doses on W60's real bond outcome (true nulls)

W60's 405 rows (bond excess m+2..m+13, controls c12, c1, rv, NW 12), a fresh synthetic dose per
draw, 40 shifts, 40 surrogates (phase, IAAFT when the end mismatch exceeds 1 SD). 2,000 nulls and
1,000 planted draws (R^2 1% through the slow part) per cell.

| cell | mean rho1 | flagged by rho1 >= 0.8 | by phi_12 >= 0.8 | by rho2/rho1 >= 0.9 | size shifted only | size both | power shifted only | power both |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A50 (AR 0.5) | 0.495 | 0% | 9.6% | 0% | 2.9% | 2.3% | 26.4% | 22.7% |
| A70 (AR 0.7) | 0.692 | 0% | 17.3% | 0% | 4.5% | 3.4% | 20.2% | 15.3% |
| A90 (AR 0.9) | 0.891 | 100% | 92.9% | 35.2% | 5.7% | 3.9% | 16.3% | 11.2% |
| J99-70 (AR 0.99 + jitter) | 0.568 | 1.8% | 99.7% | 91.0% | 5.7% | 4.0% | 11.4% | 6.9% |
| J99-50 | 0.378 | 0% | 98.0% | 74.8% | 4.3% | 3.4% | 11.8% | 8.1% |
| J95-70 (AR 0.95 + jitter) | 0.669 | 1.5% | 99.2% | 85.5% | 5.3% | 3.4% | 13.9% | 9.5% |

(Finite-sample bias pulls the J cells' mean rho1 below the 0.70 / 0.50 targets.)

- **The measure question has a clear answer**: phi_12 >= 0.8 flags the jittery doses in
  98-99.7% of draws and the AR 0.5/0.7 doses in 9.6% / 17.3% (card bars: >= 80% and <= 20%);
  the ARMA ratio flags 75-91% of J draws and no A50/A70 draw. Lag-1 acf flags under 2% of J
  draws: it does miss jittery persistence.
- **But the miss does not make the gate oversized here**: shifted-only false passes in the J
  cells are 4.3-5.7%, the same as AR 0.9 (5.7%) and under the 7.3% line. The shifted rank is
  liberal for them (rank-only 15-19% against 9-10% for A50/A70), as gate-null-2 found for
  persistent doses, but the t >= 2 condition holds the full gate near nominal on this outcome.
- Power cost of "both" over shifted only, R^2 1%: 3.7-5.1 points, mean 4.4 over the six cells;
  the jitter-robust rule (both when max(rho1, phi_12) >= 0.8) would move the J cells' size from
  4.3-5.7% to 3.4-4.0% at that cost and leave A50/A70 nearly untouched (2.8% / 4.4%).

## Reading by the card

- **Hypothesis fails by the card's rule**: W63 (11.7%) is above the 7.3% line, but no J cell is
  (largest 5.7%). Jitter alone, on a single-series outcome, does not oversize the rule.
- **So, by the card, nothing is proposed beyond a shown line.** Proposed (for the lead, not
  adopted): every dry run that decides the surrogate family prints rho1, rho2/rho1 and phi_12
  (L = one year, kept well inside any detrending window) next to the 0.8 test, and says
  "persistent beneath jitter" when rho1 < 0.8 but phi_L >= 0.8 or rho2/rho1 >= 0.9 (with rho1 >=
  0.2). A card that sees that flag may choose to gate both families, as W50/W57/W59/W65 did.
- **Not proposed, but measured for the lead**: "always both" costs about 4.4 points of power at
  R^2 1% on these cells (2.6-5.1 on W63) and buys 0.6-1.8 points of size; the measure-based rule
  costs the same in the cells it flags. W63's real problem is the panel DK t (12.8% past 2 under
  rotation), which neither rule fixes: a panel-t size check (rotations of the real outcome, as
  dfa-grid-1 and here) belongs in a panel dry run before a rule change.

## Verdict

Lag-1 acf is the wrong measure for a dose that is a slow series plus estimator jitter: it flags
under 2% of such synthetic doses where a one-year implied root (phi_12) or the ARMA ratio flags
75-100%. Of the six past gates whose surrogate family stayed out, only W63 is such a dose. But on
synthetic jittery doses against W60's real outcome the current rule kept its size (4.3-5.7%
against a 7.3% line), so the card's hypothesis fails and no rule change is proposed, only a shown
persistence line in dry runs. W63's 11.7% false-pass rate comes mostly from its panel t (12.8%
past 2 under rotation); "both" would have brought it to 7.1% at 2.6-5.1 points of power. No
verdict changes: all audited gates failed on their sign or t and would also have failed "both".

## Caveats

- One outcome in part 2b (US bond excess, NW 12); the synthetic doses skip W60's "minus past
  60-month mean" transform; jitter is white (a DFA grid's jitter has structure at the box scales).
- Part 2a's 196 rotations overlap: their effective number is far smaller; no p-values.
- W40 and W18 were not rebuilt (daily sparse event doses; their stored acf is near 0 by
  construction).

## Files

`research/cards/acf-rule-1.md`, `research/lib/acfrule1.py`, `tests/test_acfrule1.py`,
`research/results/acf-rule-1-{audit,w63,synth}.md`, this record; rows in `research/tries.md`; a
section in `research/gate-null.md`.
