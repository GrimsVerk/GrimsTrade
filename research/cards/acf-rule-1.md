# Card acf-rule-1: does the "both families only at lag-1 acf >= 0.8" rule miss jittery persistent doses?

Lane `acf-rule-1` (2026-12-02, UTC; DEEPER methods lane). Methodology study: no strategy, no
backtest, no new gate, no new W id, no verdict change, no count change, **no adoption decision**
(anything below is proposed only). **Card written and pushed before any number of this lane is
computed.** Facts already in the record and looked at before this card: the stored lag-1 acf of
each audited gate's dose (W40 +0.008, W41 -0.007, W18 -0.001, W58 0.68, W62 0.42, W63 0.69),
the stored ranks in their shown surrogate families, and dfa-grid-1's (#288, not merged) numbers:
W63's current DFA dose acf 0.694 vs 0.990 grid-averaged, and a shifted-only false-pass rate of
11.7% for the current dose on rotated real outcomes (2.6% for the grid dose under "both").

Source: dfa-grid-1 follow-ups 1-2. Do not redo: gate-null-2 (#207: the 0.8 threshold, AR(1)
doses), gate-null-6 (W58-like spike doses and Gaussian doses at acf 0.55-0.78 on W58's real TLT
rows: shifted-only size 2.9-4.3%, "both" 2.3-3.3%), dfa-grid-1 (W60/W63 jitter, power through
the grid dose). **New here**: doses whose low lag-1 acf comes from fast noise laid over a slow
component (a rolling-window estimator's jitter), and which persistence measure the rule should
read.

## Hypothesis

Lag-1 acf mixes two things: the persistence of the dose's slow part and the share of fast noise.
The shifted-calendar rank is liberal when the shifted doses are near-copies of each other at the
frequencies that matter for the outcome (gate-null-2). For a dose = slow part + white jitter,
the shifted doses still share the slow part, the overlapping outcome barely sees the jitter, so
the rank behaves like that of the slow part while lag-1 acf says "not persistent". The rule then
sends such a dose to the shifted family alone, and its size is too large (W63: 11.7%).

## Part 1: audit (descriptive)

**Gates in scope**: every gate since gate-null-2's rule (2026-11-25) whose surrogate family did
not gate because the dose's lag-1 acf was below 0.8: W40 (wide-24), W41 (wide-25), W18
(wide-26), W58 (wide-33), W62 (wide-36), W63 (infl-memory-xc-1). Listed, not audited: gates
whose card gated both families although acf < 0.8 (W50, W57, W59, W65) and gates whose rule is
not a surrogate rule (W41n, W64). Gates before the rule (W19..W39) are out of scope.

**Rebuild** each dose with the gate's own module from cached inputs (no download) and check the
stored lag-1 acf to two decimals; a dose that cannot be rebuilt in reasonable time is reported
from its record only (sparse event doses W40/W41/W18 may be; their low acf is by construction).

**Measures**, on the gate rows (panels: pooled within unit, as each gate computed its acf):

- rho1, rho2 and the ARMA ratio rho2 / rho1 (for slow AR(1) + white noise, rho_k = c phi^k for
  k >= 1, so the ratio estimates the slow root phi whatever the jitter; shown only if rho1 >= 0.2);
- rho_L at L = one year of the dose's steps (12 months, 52 weeks; 2 for annual doses) and the
  implied root phi_L = rho_L^(1/L) (n/a if rho_L <= 0);
- low-frequency share: share of the dose's periodogram variance at periods of 2 years or more,
  next to the share a Gaussian AR(1) with phi 0.8 of the same length has (mean of 500 draws);
- W63 only: the grid-averaged dose's acf (cited from dfa-grid-1, not recomputed).

**Classification (fixed now)**: "persistent beneath jitter" if rho1 < 0.8 and (phi_L >= 0.8 or
(rho1 >= 0.2 and rho2 / rho1 >= 0.9)); otherwise "genuinely low persistence". Each gate also
gets: its shown-family rank (from the record) and whether it would have failed under "both"
(descriptive; every audited gate failed already, so no verdict can change either way).

## Part 2: simulation (size and power of "shifted only" vs "both")

**(2a) W63's real design, current dose** (dfa-grid-1's exact setup, code copied with
attribution since #288 is not merged): the 7-country relative-excess panel rotated circularly
(offsets 24, 26, ..., L-24; 196 draws), outcomes and controls rebuilt, DK 18 lags, 40 shifts
k = 25..103. New: 40 IAAFT surrogates per country of the **current** dose (`hhcredit1.surrogates`,
seed 6363, W63's own card family) added as a second family. Report pass share of the gate
(b > 0, t >= 2, rank <= 2 of 41) under shifted only and under both, at R^2 0 (size) and 1%
(truth A through the grid dose; truth B through the current dose). Before any new number, the
shifted-only share at R^2 0 must reproduce dfa-grid-1's 11.7%; if not, stop and say so.

**(2b) Synthetic doses on W60's real outcome** (true null, real outcome kept at its dates): the
10-year bond excess over months m+2..m+13, controls c12, c1, rv, NW 12, 405 months 1991-2024
(`wide35.build`, the W60 rows). Statistic: slope t of y on [dose | 1, controls], vectorised by
Frisch-Waugh (test: equals `gatepower.dk_fit` with one-month periods to 1e-8). Each draw makes a
fresh synthetic dose on the 405 months plus 103 earlier months (so every shift k = 25..103 odd
has a value), independent of y. **Cells (fixed now), 2,000 nulls each:**

| Cell | slow part | jitter | target mean rho1 of the dose |
|---|---|---|---|
| A50, A70, A90 | AR(1), phi 0.5 / 0.7 / 0.9 | none | 0.5 / 0.7 / 0.9 |
| J99-70, J99-50 | AR(1), phi 0.99 | white noise | 0.70 / 0.50 |
| J95-70 | AR(1), phi 0.95 | white noise | 0.70 |

(jitter variance set analytically: rho1 = phi s / (s + n) on the stationary variances s, n.)
Surrogate family per draw as the rules say: phase-randomised, IAAFT when the end mismatch
|x_last - x_first| / SD exceeds 1 (`gatenull2`), 40 each, seed fixed per cell. Report per cell:
mean rho1, mean phi_L, share of draws the jitter-robust rule would send to "both"; gate pass
share (b > 0) shifted only and both; rank-only and t >= 2 shares. Power: 1,000 draws per cell
with a planted link y + beta x_slow, beta so the planted part is R^2 1% of y (through the slow
part: the jitter is noise by assumption; for A cells slow = dose).

## Reading (fixed now)

- **Mis-size line**: shifted-only false passes above **7.3%** (gate-null-2's line, about 1.5
  times nominal) in a cell is material.
- **Hypothesis holds** if W63 (2a) and at least one J cell with rho1 < 0.8 are above 7.3%
  shifted-only while A50 and A70 are not.
- **Proposal** (only proposed): if the hypothesis holds and phi_L >= 0.8 (or the ARMA ratio
  rule) sends the J cells and W63 to "both" in at least 80% of draws while sending A50/A70 to
  "both" in at most 20%, propose "gate both when max(rho1, phi_L) >= 0.8". If no measure separates
  them, propose "always gate both" provided its mean power cost at R^2 1% over the cells is at
  most 5 points; otherwise propose keeping the rule and adding the measure as a shown line.
  If the hypothesis fails, propose nothing beyond a shown line.
- Draws in (2a) are overlapping rotations of one history: descriptive, no p-value.

## Outputs

`research/lib/acfrule1.py`, `tests/test_acfrule1.py`, `research/results/acf-rule-1.md`, record
`research/acf-rule-1.md`, rows in `research/tries.md`, a section in `research/gate-null.md`.
CPU only, cached data only (0 bytes downloaded).
