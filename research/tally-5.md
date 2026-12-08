# tally-5: the IR map is robust to the DK lag choice (IR95s move 1-5%; keep tally-4's map); with W64, R64, R53 and W74 added the equity IR95 falls from 0.26 to 0.22 (upper-bound rule for three of them), bond from 0.39 to 0.38

DEEPER + WIDER / meta lane `tally-5`, 2026-12-07 (UTC; descriptive, **post hoc by construction**;
desktop cache). Branch `tally-5` (from `main` 41b7544), PR #392. tally-4's (#383) two follow-ups.
Research only: no strategy, no new gate, **nothing re-scored, no verdict or count change, no
mechanism resurrected, nothing adopted**. No download (0 bytes; no Yahoo request; R64's loader
reads cached Yahoo files as they are). New per-draw summaries 3.6 MB in the local cache
(`tally-5/`).

- Card [`cards/tally-5.md`](cards/tally-5.md), pushed before any number (5e1aecc).
- Code `research/lib/tally5.py` and offline tests `tests/test_tally5.py` (6), pushed before the
  first run (930afb7); adapters 496abb8 before the B checks; W74's fallback to own draws and its
  y flip were set while the checks were re-run and pushed with them (38fe663), before any power
  run.
- Checks before any power number: [`results/tally-5-check.md`](results/tally-5-check.md).
- Tables: [`results/tally-5.md`](results/tally-5.md), every number in `results/tally-5.json`.
- Compute: A regenerated all 21 gates' 1,000 draws (up to about 25 s a gate); B ran 4 x 1,000 PS
  draws with nested S 1,000 (R64 5 s, R53 / W64 about 1.5 min, W74 about 3 min), 4 processes x 2
  BLAS threads at most, well under 3 GB RSS in all.

## Questions

- **A (DEEPER):** tally-4's IR map uses each gate's own finite-lag Bartlett DK long-run variance
  V. Does the map, and do the equity / bond IR95s, move when V is estimated with a longer window
  or from non-overlapping block sums of the position's period returns?
- **B (WIDER):** with tally-3's open panels W64, R64, R53 (equity) and W74 (bond) added, which
  common IR do the failed panels rule out at 95%, and does any single gate carry it?

## Method (the card's, as run)

- **A.** At k = 0 the planted term is the regressor, so per draw t(0) - t(r) = beta sxx / sqrt(V)
  with V unchanged by beta; a different V re-weights each draw's planted shift by
  sqrt(V_gate / V_alt), exactly. Every cached draw was **regenerated from its stored seed**
  (tally-1 / panel-power-1 PS cells, tally-2's J joint batches, tally-3's PS and J2 joint
  batches); **check A0 passes**: the regenerated draws' own-lag V reproduces every cached t at
  r 0 and r 1% for all 21 gates with gap 0. Maps: **A1** Bartlett lags 2L + 1; **A2**
  non-overlapping annual blocks (the position's annual P&L); **A3** non-overlapping blocks of the
  smallest whole number of years covering L + 1 periods. Pass booleans per draw are unchanged;
  only the r a given IR maps to moves. **Check T passes:** this lane's tally code on tally-4's
  map gives tally-4's six IR95s exactly.
- **B. Adapters:** each gate's own code builds its rows and dose; the design is captured from its
  own `gatepower.dk_fit`. **All four reproduce** (adapter t equal to the gate's fit to 1e-15,
  record t to its rounding, rows 415 / 1,056 / 175 / 1,636 equal the record; W74's 40 shifted
  calendars to 3e-15 with equal rows). R53, W64 and R64 have no shifted calendars in their gate
  runs, so they get **rule (d')** (rule (d) without the shift condition; W64 / R64's permutation
  null replaced by per-market IAAFT): their power is an **upper bound**. W74 gets rule (d).
- **Check B1 fails, so W74 is not on the joint bond draw:** W74's dose demeans the
  inflation-uncertainty series across CA, CH, GB, US, but W66's dose (the joint draw's column) is
  demeaned across its gate panel, which leaves the US out, so W74's dose cannot be derived from
  W66's drawn dose. By the card, W74 got its own PS draws and enters the bond tally as
  independent. (The brief's "W74 uses W66's dose" holds for the construction, not for the panel.)
- PS cell, planted lag-0 slope of partial R^2 r, r grid 0-4% (tally-2's), nested S 1,000, IAAFT
  40 per market, SEED 3625, 40 batches of 25 per gate, checkpointed.

## Result A: the map barely moves

**V ratios are close to 1** (median per gate, V_alt / V_gate): A1 0.82-1.02 for the equity gates
(the longer window mostly *lowers* V: the extra Bartlett lags pick up negative autocovariances),
0.98-1.12 for the six bond gates (1.32 for W74); A3 0.88-1.24 (the quarterly five 1.01-1.24, the
bond six 1.03-1.12); A2 0.72-1.17. IR at r 1% moves by at most about 10% for the 17 tally-4 gates
(W53-W55 -7% to -9% on A3, W41n / W50 +7-8% on A1, W53 +9% on A2) and W41 by +1-2% on all
three; among the additions R64 (+14% on A1) and W74 (-11% on A1, +17% on A2) move more.

| Reading (IR95, IR90 in brackets) | tally-4 map | A1 Bartlett 2L + 1 | A2 annual blocks | A3 blocks covering L + 1 |
|---|---:|---:|---:|---:|
| **equity main (eleven)** | **0.262** (0.220) | 0.271 (0.228) | 0.258 (0.217) | 0.257 (0.216) |
| equity E-S1 / E-S2 | 0.326 / 0.355 | 0.337 / 0.370 | 0.322 / 0.346 | 0.315 / 0.343 |
| equity without W41 | 0.288 | 0.299 | 0.282 | 0.281 |
| **bond J2 six** | **0.393** (0.350) | 0.390 (0.347) | 0.414 (0.370) | 0.386 (0.344) |
| bond six, independent | 0.419 | 0.415 | 0.441 | 0.411 |

Moves against tally-4's map (equity main / bond J2): **A1 +3.4% / -0.8%, A2 -1.5% / +5.3%,
A3 -1.9% / -1.8%.** By the card's rule (A1 and A3 each under 10% on both), **proposal: keep
tally-4's map as the headline**, with the A1 / A3 range beside it (equity 0.257-0.271, bond
0.386-0.393). The lead decides.

**tally-4's caveat, settled in size and sign:** a longer window does not systematically raise V
for the slow-dose gates. For the bond gates it does slightly (A1 / A3 V -2% to +12%), lowering their IR
at a given r by up to 4%, and the bond IR95 by about 1-2% (conservative direction, as tally-4's
review said). For the equity gates A1 lowers V, so tally-4's equity IR95 was, if anything, about
3% too *low* on A1 and about 2% too high on A3. Either way the readings hold to about +-5%.

## Result B: the four additions

**Per gate (rule (d') for R53, W64, R64 is an upper bound; W74 rule (d)), power %:**

| Gate | rule | rows | Y | mean t at r 0 | r 0 | 0.5% | **1%** | 2% | 4% | r50 | IR at r 1% |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R53 | d' | 415 | 80.0 | -0.00 | 2.9 | 23.5 | **38.6** | 67.5 | 93.3 | 1.37% | 0.247 |
| W64 | d' | 1,056 | 74.0 | -0.03 | 4.6 | 16.9 | **27.7** | 43.3 | 64.5 | 2.55% | 0.337 |
| R64 | d' | 175 | 22.0 | +0.02 | 2.4 | 4.8 | **6.4** | 8.7 | 14.6 | > 4% | 0.250 |
| W74 | d | 1,636 | 34.6 | +0.01 | 2.4 | 6.4 | **9.5** | 15.7 | 26.6 | > 4% | 0.204 |

No addition reaches 95% power alone within the grid. W64's size under (d') is 4.6% (no shift
condition).

**Tallies with the additions (tally-4's map; A1 / A3 in brackets):**

| Reading | IR95 | IR90 |
|---|---:|---:|
| equity main, eleven (tally-4) | 0.262 (0.271 / 0.257) | 0.220 |
| **equity with additions (fourteen; three on rule (d'))** | **0.223** (0.234 / 0.222) | 0.184 |
| equity with additions, E-S2 (JST group W38 / W39 / W41n / W41 / W64 / R53 bounded) | 0.351 (0.366 / 0.339) | 0.311 |
| equity with additions, without W41 | 0.245 (0.258 / 0.243) | 0.206 |
| bond J2 six (tally-4) | 0.393 (0.390 / 0.386) | 0.350 |
| **bond with W74 (six J2 x W74 independent)** | **0.376** (0.370 / 0.368) | 0.336 |

**Leave one out (the card's 25% line), tally-4's map:** equity with additions (0.223): largest
W39 +16%, R53 +11%, W41 +10%, the rest +1-6% (R64 +1%); bond with W74 (0.376): +5% (W78, W74) to
+14% (W76). **No single gate carries either reading.** (Eleven-gate and six-gate leave one out
reproduce tally-4's.)

## Reading (by the card's rules, post hoc throughout)

1. **A: the IR yardstick does not hinge on the DK lag choice.** Doubling the Bartlett window or
   replacing it by non-overlapping annual (or DK-window) block sums moves every equity and bond
   IR95 by 1-5% (largest: A2 bond +5%, A1 equity E-S2 +4%). **Proposal (card rule): keep tally-4's
   map; cite the range.** tally-4's second Limits item is bounded at about +-5% on the readings.
2. **B, equity:** with R53, W64, R64 added, the failed equity panels rule out a common annual IR
   of about **0.22 or more at 95%** (IR90 0.18; 0.23-0.24 on A1), against 0.26 without them. The
   drop leans on rule (d'), an upper bound on those three gates' power, so 0.22 is the optimistic
   end; the bounded reading (E-S2) barely moves (0.355 to 0.351) because the bound takes the
   JST gates' minimum and W64 / R53 are JST gates.
3. **B, bond:** with W74 (independent; its dose cannot come from the joint draw) the bond IR95
   goes from 0.393 to **0.376** (IR90 0.336). W74 is weak alone (9.5% at r 1%).
4. **What it does not say:** nothing about any one mechanism, effects that differ across gates,
   other lags, net-of-cost trading, or the day / week panels. No past verdict changes, no
   mechanism is resurrected, no count or rule changes; which map and which set the headline uses
   is the lead's call.

## Guess against result

A: bond V ratio 1.3-1.8 on A1 / A3 (**wrong, smaller**: 0.98-1.12; only W74 1.32 on A1); the
quarterly five and W41 move < 10% (**right**); equity IR95 down 5-10% (**wrong**: A1 +3%, A3
-2%); bond down 10-20% (**wrong**: -1% to -2%; A2 +5%); "A1 proposed for bond" (**wrong**: the
rule keeps tally-4's map). B: all four reproduce (**right**); W64 and R53 at 20-35% at r 1%
(**half right**: W64 27.7%, R53 38.6%); R64 < 15% (**right**, 6.4%); W74 < 20% (**right**,
9.5%); equity IR95 down 5-15% (**right**, -15%, at the edge); bond down 0-5% (**right**, -4%); no
gate carries either (**right**). Not foreseen: check B1 failing (W66's dose leaves the US out).

## Limits

- **Post hoc maps and set:** the robust maps and the additions were chosen after tally-4's
  readings; every gate is a known fail. Descriptive, never a test.
- **Rule (d') for R53, W64, R64** drops the shift condition (none existed in their runs) and
  replaces W64 / R64's permutation null by IAAFT: their power is an upper bound, so the
  with-additions equity IR95 (0.223) is optimistic. Under the PS error model W64 / R64's dose
  (the market's own past relative returns) is drawn independently of the outcome, which removes
  the market-dummy small-sample bias their own permutation nulls carried.
- **Independence by assumption:** the three equity additions are independent of each other and of
  every other gate in the main reading (W64 and R53 share JST years with W38 / W39 / W41n; the
  E-S2 bound covers that). W74 is independent of the six bond gates (check B1 failed); its real
  dose correlation with W66's on the common countries is not used.
- **Few blocks:** R64 has 8 blocks on A3 (22 years, 3-year blocks); delta, a mean of 1 / sqrt(V),
  is biased up by roughly 1 + 3 / (4 n_B), about 9% there. R64 is +1% in leave one out, so this
  does not touch a reading.
- **Blocks counted over the span** (empty periods add 0): W38 / W41n / W39 have gaps, so their
  effective block counts are a little lower than shown.
- **Found on the way (not fixed here, no number changed):** tally-3's code passes its `SIGN`
  (+1 for W41 and the bond gates, -1 for W41n) as `panel_from_capture`'s y flip, the reverse of
  its stated convention ("y -> -y for gates predicted positive"). So tally-3's W41 and six bond
  gates were planted and tested on the negative side of the unflipped outcome (the mirror of
  their prediction), and W41n on the mirror of its own. Under the PS error model (dose drawn
  independently of the fixed outcome, random Fourier phases) the mirror test has about the same
  power; only the rank remap of a skewed dose (W41's 0/1 events) breaks the symmetry. This lane's
  four additions use the stated convention (W74 y -> -y). A follow-up can quantify the mirror
  effect for W41.
- Inherits tally-1's to tally-4's limits (rule (d) as a uniform yardstick, the PS error model,
  lag-0 linear plant, the bond draw's conditioning on fixed outcomes, Y counting distinct DK
  periods, the grid top at 4%).

## Lead's calls (Desktop lead 2026-12-07, after review, reversible by the owner)

- **Headline map:** tally-4's map stays the headline map, with the range of the robust maps
  beside it: equity 0.257-0.271, bond 0.386-0.414 (A1 to A3, A2 included).
- **Equity headline:** stays about **0.26** (rule (d) set), with "0.22 with R53 / W64 / R64 added,
  optimistic (rule (d'))" beside it (W74 is a bond gate and enters only the bond reading).
- **Bond headline:** becomes about **0.38** with W74 (rule (d), entered as independent; 0.39
  without it).
- **Mirror-side finding:** queued as lane `tally-6` (measure on W41 with the same draws planted
  on the other side; fix the convention in tally-3's code; report whether any tally-3 / tally-4
  number moves).
- **Counts unchanged** by this lane. Recount at review, #390 (wide-61) and #391 (wide-60) merged
  first: main has 137 mechanisms, 29 tested by a strategy, none passed; 100 gates, six kill-only
  passes (W99 pending R99); bar 0.10 / 137 = 0.00073.

## Review checks (independent reviewer, 2026-12-07)

- Re-weighting exact: on R53, W41, W63 and W74 (5 draws each, r 1% and r 4%), refitting the
  planted outcome by least squares and computing V on A1 / A2 / A3 from its own residuals gives
  the lane's re-weighted shift to 2e-15 (relative); V is unchanged by the plant (3e-16); the
  regenerated t match the cached t (4e-14).
- All IR95s of the tallies (A0 map and A1-A3, with and without the additions, E-S2, without W41)
  and both leave-one-out lists recomputed with a separate script from the cache: equal to the
  results JSON (largest gap 6e-17). R53 and W74 adapters re-run: t +0.726442 / +0.543913 (W74
  on the flipped panel -0.543913), rows 415 / 1,636, W74's shifted calendars to 2e-15.
- **Correction to the mirror-side finding:** tally-3's card lists W50 among the gates predicted
  positive, and its code's `SIGN` gives W50 +1 too, so **W50 was also planted on the mirror
  side**: all nine tally-3 gates (W41, W41n, W50 and the six bond gates), not only W41, W41n and
  the bond gates. The symmetry argument holds in law only where each market's dose marginal is
  symmetric (the PS draw rank-remaps to the real values; the fixed Nyquist phase is negligible):
  W41's 0/1 dose is the extreme (per-market skew median 7.5), but W41n (up to 4.1 in one market),
  W78 (-3.2 in one market) and W66 / W70 (median +0.44) are skewed too, so `tally-6` should
  check more than W41.
- A0 and T were recorded in the same commit as the IR95s (the card asks for A0 before any robust
  number; the B checks were pushed before the power runs). No consequence here (A0 gap 0, T
  exact).

## Do not redo

The robust IR maps (A1 / A2 / A3) for the 17 tally-4 gates and the four additions from
regenerated draws; rule (d) / (d') PS power for R53, W64, R64, W74 (1,000 draws, nested S 1,000,
r 0-4%); the equity-with-additions and bond-with-W74 IR tallies above.

## Follow-ups (not run)

- **DEEPER (queued as lane `tally-6`):** quantify tally-3's mirror-side plant (W41: planted
  positive on the flipped outcome vs the stored negative plant, same draws), fix the convention in
  tally-3's code, and say whether any tally-3 / tally-4 number moves.
- **DEEPER:** shifted-calendar conditions for R53 / W64 / R64 (earlier-dose calendars as W53's
  k = 13..52 analogue) so they enter on rule (d), not the upper-bound (d').
- **WIDER:** a joint bond draw that includes W74's own four-country dose as a column (a new joint
  draw for all seven; the stored six would be re-run), instead of W74 independent.
- **WIDER (still open):** the day / week panels need their own fitter.
- **Lead's decision:** taken, see "Lead's calls" below.

## Rows in `tries.md`

Two `note` rows (the robust maps and checks; the additions and tallies), none counted as a try of
a strategy or gate.

## Correction (tally-6, 2026-12-08; appended, nothing above edited)

The mirror-side finding above is settled by [`tally-6`](tally-6.md): tally-3's nine gates re-run
on the same seeded draws on the correct side (V and the planted shift per draw unchanged, so the
A ratios stand; only pass rates move). On the correct side, tally-4's map: **equity with additions
IR95 0.223 -> 0.227** (IR90 0.184 -> 0.188; E-S2 0.351 unchanged; without W41 0.245 -> 0.249);
**bond with W74 IR95 0.376 -> 0.380** (IR90 0.336 -> 0.338); robust maps: equity main 0.275 (A1)
/ 0.261 (A3), bond J2 0.400 (A1) / 0.422 (A2) / 0.396 (A3), so the lead's ranges read equity
0.261-0.275 and bond 0.396-0.422. Leave one out: no gate carries any reading (largest W39 +16%,
W76 +16%). No headline moves by more than 10%; numbers above this note are the mirror-side
history.
