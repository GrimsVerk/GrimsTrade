# acf-rule-1: lag-1 acf misses jittery persistence, but on synthetic doses that does not cost the rule its size; W63's oversize lies in its panel t, and "both" would have brought it from 9.0% to 5.5%

Lane `acf-rule-1`, 2026-12-02 (UTC, from about 21:58). DEEPER methods lane, **descriptive
only**: no strategy, no gate, no new W id, no verdict change, no count change, **nothing
adopted**. Follow-ups 1-2 of dfa-grid-1 (#288, not merged when this ran; merged since, with its own clean
rerun). Branch `acf-rule-1` (from `main` a8bbfcc), PR #292. Cached data only (0 bytes
downloaded). CPU only, about 2 minutes of run time.

**Leak in the first part 2a run, found in review (disclosed; superseded by a clean run).** Part 2a
copied dfa-grid-1's first-run rotation offsets 24..414 (196 draws). The rotated outcome at month m
is the real outcome at m + o (mod 439, the span), so a shifted placebo k = 25..103 (odd) meets the
real alignment when o + k = 439: for o = 336..414 (40 draws; 51 within 24 months) the real W63
outcome was fitted on the current dose and on the never-gated grid dose inside the shifted ranks.
No real-aligned t was printed or read. The clean rerun (`CLEAN=1`, o <= n - 127 = 312, 145 draws,
pass shares only) replaces it in every number below; the leaky output keeps a header note.

- Card [`cards/acf-rule-1.md`](cards/acf-rule-1.md), pushed before any number (b091992).
- Code `research/lib/acfrule1.py` (DFA estimator and rotation helpers copied from dfa-grid-1's
  `dfagrid1.py`, unchanged, with attribution), offline tests `tests/test_acfrule1.py` (5; the
  Frisch-Waugh t equals `gatepower.dk_fit` to 1e-8).
- Output: [`results/acf-rule-1-audit.md`](results/acf-rule-1-audit.md) (part 1),
  [`results/acf-rule-1-w63-clean.md`](results/acf-rule-1-w63-clean.md) (part 2a, clean; the
  first, leaky run [`results/acf-rule-1-w63.md`](results/acf-rule-1-w63.md) is superseded),
  [`results/acf-rule-1-synth.md`](results/acf-rule-1-synth.md) (part 2b).

## Question

The rule from gate-null-2 says the surrogate family gates only when the dose's lag-1 acf is
0.8 or more. W63's DFA dose (acf 0.694) is a slow exponent plus box-grid jitter (dfa-grid-1:
the grid-averaged dose has acf 0.990), so it faced the shifted family alone, and dfa-grid-1 found
a false-pass rate of 11.7% (first run) / 9.0% (its clean rerun) for it on rotated real outcomes. (1) Which past gates fell below 0.8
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
- **No verdict could change**: every audited gate failed on its sign or t, and the five with a
  shown family rank 20-39 of 41 in it (W18 has none). Under "both" all would still have failed.
- Not audited (card gated both although acf < 0.8): W50, W57, W59, W65. Not a surrogate rule:
  W41n, W64.
- Measure caveats, found in the run: the W58 dose is its level minus its past 52-week mean, so
  its lag-52 acf is pushed negative by construction (L should stay well inside the detrending
  window); for W41's near-white event dose a tiny rho_12 (0.032) gives phi_12 0.75, so phi_L
  alone is fragile near zero (see part 2b, A cells); the low-frequency share sits above the AR
  0.8 reference for W58 too, so it does not separate the cases and is not proposed.
- **The card's rebuild check (stored acf1 to two decimals) fails for two doses as printed**: W62
  0.400 against the stored 0.42, W41 -0.017 against -0.007. The doses are the same; the estimator
  differs. The gates used `np.corrcoef` on the lag pairs (each side demeaned and scaled by its own
  pairs); `acfrule1.pooled_acf` demeans each unit over all its values and divides by the full
  variance. With the gates' own functions the rebuilt doses give 0.419 (`wide36.acf1`) and -0.0068
  (`wide25.lag1_acf`), matching. Classifications are unchanged (both far below 0.8 on either
  estimator; W62's ratio 0.30, W41 near white).

## Part 2a: W63's real design on rotated outcomes, current dose with the IAAFT family added

dfa-grid-1's setup (2,461 rows, DK 18), clean offsets only: o = 24..312 (145 rotations), so no
shifted placebo lies within 24 months of the real alignment. Deviation from card lines 59/64
(written for the 196-draw design): the draws are 145, and the reproduction check targets
dfa-grid-1's clean shifted-only size of 9.0%, which this run reproduces (9.0%). Added: 40 IAAFT
surrogates per country of the current dose (seed 6363, W63's own card family). Pass shares only.

| truth | R^2 | dose | shifted only | **both** | t >= 2 alone | rank-only shifted | rank-only IAAFT |
|---|---:|---|---:|---:|---:|---:|---:|
| none | 0 | current | 9.0% | **5.5%** | 9.0% | 18.6% | 6.2% |
| none | 0 | grid | 10.3% | 3.4% | 10.3% | 32.4% | 6.9% |
| grid | 1% | current | 18.6% | 15.9% | 18.6% | 28.3% | 17.2% |
| grid | 1% | grid | 45.5% | 41.4% | 45.5% | 64.1% | 43.4% |
| current | 1% | current | 47.6% | 42.8% | 51.0% | 64.1% | 51.7% |

- **"Both" would have cut W63's false passes from 9.0% to 5.5%** (under the 7.3% line, still a
  little above nominal), at a power cost of 2.8 points (truth A: 27 against 23 of 145 draws) or
  4.8 points (truth B: 69 against 62).
- **W63's oversize is its t, not the rank rule**: the DK t alone is past 2 in 9.0% of rotations
  (nominal 2.3%), and the shifted-only gate passes exactly those draws (9.0%): the shifted rank
  removes nothing, because the shifted doses share the slow part (rank-only 18.6% against 4.9%
  nominal). IAAFT ranks are near nominal (rank-only 6.2%) and do the trimming.
- 145 overlapping rotations of one history: SE of a 5% share is several points; descriptive.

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

- **Hypothesis fails by the card's rule**: W63 (9.0%, clean) is above the 7.3% line, but no J cell is
  (largest 5.7%). Jitter alone, on a single-series outcome, does not oversize the rule.
- **So, by the card, nothing is proposed beyond a shown line.** Proposed (for the lead, not
  adopted): every dry run that decides the surrogate family prints rho1, rho2/rho1 and phi_12
  (L = one year, kept well inside any detrending window) next to the 0.8 test, and says
  "persistent beneath jitter" when rho1 < 0.8 but phi_L >= 0.8 or rho2/rho1 >= 0.9 (with rho1 >=
  0.2). A card that sees that flag may choose to gate both families, as W50/W57/W59/W65 did.
- **Not proposed, but measured for the lead**: "always both" costs about 4.4 points of power at
  R^2 1% on these cells (2.8-4.8 on W63) and buys 0.6-1.9 points of size; the measure-based rule
  costs the same in the cells it flags.
- **Observation (not a proposal)**: W63's real problem is the panel DK t (9.0% past 2 under
  clean rotation), which neither rule fixes; a panel-t size check on rotations of the real
  outcome would show it in a dry run.

## Verdict

Lag-1 acf is the wrong measure for a dose that is a slow series plus estimator jitter: it flags
under 2% of such synthetic doses where a one-year implied root (phi_12) or the ARMA ratio flags
75-100%. Of the six past gates whose surrogate family stayed out, only W63 is such a dose. But on
synthetic jittery doses against W60's real outcome the current rule kept its size (4.3-5.7%
against a 7.3% line), so the card's hypothesis fails and no rule change is proposed, only a shown
persistence line in dry runs. W63's false-pass rate (9.0% on clean rotations) is its panel t
(past 2 in 9.0% of rotations); "both" would have brought it to 5.5% at 2.8-4.8 points of power.
No verdict changes: all audited gates failed on their sign or t and would also have failed "both".

## Caveats

- One outcome in part 2b (US bond excess, NW 12); the synthetic doses skip W60's "minus past
  60-month mean" transform; jitter is white (a DFA grid's jitter has structure at the box scales).
- Part 2a's 145 clean rotations overlap: their effective number is far smaller; no p-values.
- W40 and W18 were not rebuilt (daily sparse event doses; their stored acf is near 0 by
  construction).

## Files

`research/cards/acf-rule-1.md`, `research/lib/acfrule1.py`, `tests/test_acfrule1.py`,
`research/results/acf-rule-1-{audit,w63-clean,w63,synth}.md` (w63 superseded), this record; rows in `research/tries.md`; a
section in `research/gate-null.md`.
