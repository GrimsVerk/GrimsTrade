# shift-wave-2: on panel DK designs with an own-normed dose the shifted rank alone is mis-sized (13-23% on W55 / W56, up to 12.8% on W39), the own-norm step helps only where it shortens the dose's memory, and the full adopted panel rule keeps its size everywhere (0.8-3.3%); no rule change

Methods lane `shift-wave-2`, 2026-12-07 (UTC; DEEPER, simulation, descriptive; desktop cache).
Branch `shift-wave-2` (from `main` faec799; `main` merged in at 627ea8f after #344), PR #342. Follow-up of shift-wave-1 (#339): "the same
paired study on a panel DK design with an own-normed dose (W39, W55, W56)". Research only: no
strategy, no gate, **nothing re-scored, no verdict or count change, nothing adopted**. No
download (0 bytes); per-draw arrays (27 npz files, about 30 MB) stay in the local cache
(`shift-wave-2/`).

- Card [`cards/shift-wave-2.md`](cards/shift-wave-2.md), pushed before any number (e7d3053).
- Code `research/lib/shiftwave2.py` and offline tests `tests/test_shiftwave2.py` (7), pushed
  before the run (bb92a31; a typing-only fix followed). Code check before any draw
  [`results/shift-wave-2-check.md`](results/shift-wave-2-check.md).
- One run (three worker processes, one per gate, 1.5-3.5 minutes each; the card said one or two; seeds are per cell-arm, so no effect); tables
  [`results/shift-wave-2.md`](results/shift-wave-2.md), every number in
  `results/shift-wave-2.json`. **No cell was cut.**

## Question

shift-wave-1 found on single-series designs (W80, W51; Newey-West t) that the shifted rank alone
(rank <= 2 of 41 earlier-dose calendars) passes 9.8-17.4% of null doses with a memory of a year
or more, that a 60-month own-norm step makes that smaller than for the same raw series as a
level, that the step makes the shifted family wave only partly, and that "both" keeps its size.
Panel gates are judged differently: a Driscoll-Kraay (DK) t on a cross-country panel with market
dummies, shifted and per-market IAAFT ranks, and for gates carded after #284 a kill condition
from a shared-phase (S) null of the gate's own dose. Does the same hold on the real rows of
three panel gates whose dose is a raw series put through an own-norm step?

## What was already known (not redone)

- panel-dk-size-1 (#284): W55's and W56's DK t under S nulls of their **real dose** (16.9% and
  35.3% past abs 2; "both" 5.0% and 10.3%); the kill condition adopted from it.
- panel-snull-2: the same for W39 (6.1%; dose-side rule 3.4%). dk-smallt-1: small-T DK
  corrections on W39's design. common-dose-size-1 (#317): shifted rank alone 17-25% on W73's
  common-dose panel design, full rule sized.

New here: the gate's own-norm step as a paired contrast on the same raw draw (N against L) on
panel designs; the shifted rank **alone** and the **full adopted rule with the nested S kill**
for synthetic doses of matched memories; the wave statistics on panels and the three real
families' place in them.

## Method (the card's, as run)

- **Designs** (real rows, outcome, controls, DK lags, shifts; only the dose replaced): W39 (JST
  annual, 16 countries, 1,285 rows, DK 2, shifts k 5..44 years; step lev minus its trailing
  10-year mean, then z per country), W55 (21 markets, quarterly, 2,500 rows, DK 6, k 13..52
  quarters; step a 12-quarter log change, then demeaned by quarter), W56 (18 markets, 2,615 rows;
  step gap to the trailing 40-quarter mean, then demeaned by quarter). Predicted side b < 0 for
  all three.
- **Code check** (before any draw): the vectorised DK t equals each gate's own fit at k = 0 and
  all 40 shifts to 2e-14; t +0.1734 / -1.3673 / -2.2378, rows and shifted ranks (19, 5, 11 of
  41) as recorded; the first 1,000 S draws regenerate the earlier lanes' stored t to 3e-14.
- **Null doses**: raw series independent across markets, white noise (WN), AR(1) with
  calendar-time memory of shift-wave-1's monthly 0.96 (A96: quarterly 0.885, annual 0.613) and
  0.99 (A99: 0.970, 0.886), and a random walk (RW); arm **N** = the gate's own step and
  after-step, arm **L** = the raw level with the same after-step, both on the real dose mask.
  Arm **S** = #284's shared-phase surrogates of the real dose (keeps the cross-market timing the
  independent synthetic arms lack). 27 cell-arms x 2,000 draws.
- **Per draw**: DK t, the 40 shifted t, wave statistics (A, R1, LF, WA = A x sqrt(LF)), the
  nested per-market IAAFT rank (40 surrogates, for abs t >= 2) and the nested S 95% abs t (400
  surrogates of the draw's own null dose, for the 76-373 draws per cell-arm that pass t and both
  ranks on either side). The IAAFT seed is one stream per cell-arm consumed batch by batch (the
  card says "per batch"; same seeds, no choice involved).
- **Rules**: R shifted rank alone; T b < 0 and t <= -2; TR T and shifted rank; TB T and both
  ranks; **FULL** TB and abs t above the nested S 95% (W39's halves, no-suspect and bootstrap
  conditions left out: an upper bound, as in panel-snull-2).

## Result

Rates in % of 2,000 draws, predicted side (MC SE 0.5 at 5%, 0.6 at 8%, 0.8-0.9 at 15-20%). The
mirror side agrees within about 2 points in every cell-arm (all tables in the results file).

| Gate | Cell-arm | dose acf1 | P(abs t >= 2) | R | T | TR | TB | **FULL** |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| W39 | S (real dose) | 0.82 | 5.1 | 8.8 | 2.9 | 2.6 | 2.5 | **2.4** |
| W39 | WN N / L | 0.00 | 5.5 / 5.7 | 4.8 / 5.1 | 2.9 / 2.9 | 2.5 / 2.5 | 2.2 / 2.2 | **2.0 / 2.0** |
| W39 | A96 N / L | 0.56 / 0.58 | 7.0 / 6.7 | 5.8 / 6.3 | 3.5 / 3.5 | 3.0 / 2.9 | 2.5 / 2.3 | **2.1 / 2.1** |
| W39 | A99 N / L | 0.77 / 0.85 | 5.8 / 7.4 | 6.8 / 9.5 | 3.2 / 4.2 | 2.9 / 3.5 | 2.5 / 2.8 | **1.9 / 2.1** |
| W39 | RW N / L | 0.83 / 0.94 | 5.9 / 9.5 | 8.2 / 12.8 | 3.2 / 5.3 | 3.1 / 3.5 | 2.5 / 3.1 | **2.1 / 2.2** |
| W55 | S (real dose) | 0.93 | 16.1 | 18.2 | 8.0 | 5.9 | 4.2 | **2.0** |
| W55 | WN N / L | 0.00 | 5.1 / 5.9 | 6.9 / 7.2 | 2.6 / 3.3 | 2.2 / 2.8 | 2.0 / 2.4 | **1.8 / 1.7** |
| W55 | A96 N / L | 0.84 / 0.86 | 10.1 / 9.8 | 13.1 / 14.3 | 5.3 / 5.1 | 4.5 / 4.5 | 3.3 / 3.5 | **1.7 / 1.7** |
| W55 | A99 N / L | 0.89 / 0.94 | 9.6 / 8.5 | 14.5 / 19.1 | 4.2 / 4.2 | 3.8 / 3.4 | 2.8 / 2.4 | **1.6 / 1.1** |
| W55 | RW N / L | 0.90 / 0.97 | 9.8 / 8.0 | 14.6 / 21.1 | 4.8 / 4.0 | 4.1 / 2.9 | 2.9 / 2.0 | **1.5 / 0.8** |
| W56 | S (real dose) | 0.94 | 36.6 | 23.0 | 18.9 | 13.1 | **10.2** | **3.3** |
| W56 | WN N / L | 0.00 | 6.8 / 6.5 | 8.2 / 8.0 | 4.0 / 3.6 | 3.6 / 3.0 | 3.0 / 2.7 | **2.7 / 2.3** |
| W56 | A96 N / L | 0.86 / 0.86 | 9.6 / 8.7 | 13.9 / 13.6 | 4.8 / 4.2 | 4.6 / 3.5 | 3.4 / 2.9 | **2.1 / 1.8** |
| W56 | A99 N / L | 0.93 / 0.94 | 11.1 / 9.8 | 17.8 / 17.4 | 5.6 / 4.3 | 4.7 / 3.1 | 3.6 / 2.1 | **1.8 / 1.3** |
| W56 | RW N / L | 0.94 / 0.96 | 10.0 / 9.6 | 18.9 / 18.5 | 4.7 / 5.1 | 4.1 / 3.5 | 2.9 / 2.8 | **1.7 / 1.2** |

The S arm reproduces the earlier lanes on twice the draws: P(abs t >= 2) 5.1 / 16.1 / 36.6%
(panel-snull-2 and #284: 6.1 / 16.9 / 35.3%), W55's and W56's TB 4.2 / 10.2% (#284's "both"
5.0 / 10.3%).

Paired N minus L (points, paired SE) and the wave (median WA N / L, paired share WA_N > WA_L):

| Gate | Generator | R: N - L | T: N - L | WA ratio N / L | P(WA_N > WA_L) |
|---|---|---|---|---:|---:|
| W39 | A96 / A99 / RW | -0.6 (0.5) / **-2.7 (0.7)** / **-4.6 (0.9)** | -0.1 / -0.9 / **-2.0 (0.6)** | 0.96 / 0.99 / 1.16 | 44 / 51 / 64% |
| W55 | A96 / A99 / RW | -1.3 (0.9) / **-4.6 (1.0)** / **-6.5 (1.1)** | +0.1 / +0.0 / +0.7 | 1.16 / 1.33 / 1.66 | 69 / 75 / 84% |
| W56 | A96 / A99 / RW | +0.2 (0.7) / +0.5 (0.9) / +0.3 (1.0) | +0.6 / **+1.3 (0.6)** / -0.3 | 1.01 / 1.12 / 1.29 | 53 / 61 / 68% |

WN: R N - L within 0.4 points everywhere; WA ratio 0.97 / 1.15 / 1.01.

## Reading (by the card's rules)

1. **The shifted rank alone is mis-sized on every quarterly design with a slow dose, and the
   own-norm step helps only where it shortens the memory.** R is over the 7.3% line, clearly
   (minus 2 SE), in all A96 / A99 / RW cell-arms and the S arm of W55 and W56 (13.1-23.0%, 2.7 to
   4.7 times nominal), and already for white noise on W56 (8.0-8.2%, not clearly) and at the line
   on W55 (6.9-7.2%): the 12-month overlapping outcome alone costs size, as on W80's design. On
   W39's annual design it is milder: S 8.8% (clearly), A99-L 9.5 and RW-L 12.8% (clearly), RW-N
   8.2% (over, not clearly), the rest 4.8-6.8%.
   The step **improves** R where it makes the dose less persistent: W39's 10-year-mean gap (RW
   acf1 0.94 -> 0.83: -4.6 points; A99 -2.7) and W55's 12-quarter difference (0.97 -> 0.90: -6.5;
   A99 -4.6), all beyond 2 paired SE. W56's 40-quarter gap barely shortens it (0.96 -> 0.94) and
   changes nothing (N - L +0.2 to +0.5, within noise). So on panels too it is the dose's memory
   relative to the shifts, not the step as such, that sets the rank's size.
2. **The full adopted panel rule keeps its size in all 27 cell-arms: FULL 0.8-3.3%** (largest
   W56's S arm, 3.3%, SE 0.4), mirror 0.9-2.6%. T is sized in every synthetic cell-arm (2.6-5.6%)
   but not under the real-dose S arm of W55 (8.0%) and W56 (18.9%). TR is over the line only for
   W56's S arm (13.1%; W55's S 5.9%, at it); TB only for W56's S arm (**10.2%**). There the nested
   S kill does the work (10.2% -> 3.3%), as #284 found. In the synthetic arms, where the markets
   are independent, the kill is not needed for size (TB 2.0-3.6%) and costs 0.2-1.9 points of
   false passes (power not measured).
3. **Proposal trigger: not met.** No N, S or persistent-level cell-arm has FULL over 5.9% (none
   over 3.3%). **No rule change is proposed.** By the card, the TB excess in W56's S arm, removed
   by the kill, supports keeping #284's kill condition for new panel gates (no change).
4. **Does the own-norm step make the wave? Partly** (card's rule): the slow-wave size WA grows
   with the step on W55 (ratio 1.33 / 1.66 for A99 / RW, paired share 75 / 84%) and for W56's RW
   (1.29, 68%), not on W39 (0.99 / 1.16) or W56's A99 (1.12); and level arms with a shorter memory
   wave as much as the N arms (W55 A96-L 0.82 against A99-N 0.91, W56 A96-L 0.87 against 0.81),
   so the wave belongs to "a dose with a memory shorter than the shifts on a 12-month outcome",
   as on W80's design. Even white noise gives a wave on the quarterly designs (WA 0.58-0.66, R1
   0.70-0.73, overlapping outcome) but not on W39's annual one (0.28, R1 0.01).
5. **The real families** (descriptive; all three gates stay failed):
   - **W39**: WA 1.02, A 1.09, LF 0.87, R1 0.90: unusually smooth (LF at the 99.8th, R1 at the
     99.3rd percentile of the S arm; 89-99.8th in the A99 / RW arms), WA at the 88th-96th. This
     is jst-gates-1's "placebos k 20-29 near +2", a single slow swing across 40 years of shifts.
   - **W55**: A 0.55, WA 0.41: an unusually **tight** family (A at the 6th-9th percentile of the
     S and N arms, WA at the 5th-7th; LF at the 6th-8th). shift-wave-1's warning case: tight
     families are where the rank is worst (below).
   - **W56**: ordinary on every statistic (24th-65th percentiles).

Post hoc (not on the card; same stored draws): within a cell-arm the half of the draws with the
smaller WA has about twice the R rate of the other half (W55 A99-N 19.8 against 9.2%, W56 A99-N
23.8 against 11.9%, W39 RW-N 11.9 against 4.6%), as shift-wave-1 found on W80's design: a
visible wave is not the warning sign; a tight family is.

**Verdict (2026-12-07).** On the three panel designs the shifted rank alone is mis-sized for
slow doses (13-23% on W55 / W56, up to 12.8% on W39, nominal 4.9%), the gate's own-norm step
lowers that only where it shortens the dose's memory (W39, W55; not W56's ten-year gap), and the
step makes the shifted family wave only partly. The **full adopted panel rule** (t, shifted rank,
IAAFT rank, #284's S kill) passes **0.8-3.3%** of null doses in every cell-arm; the S kill is
what keeps W56's real-dose surrogates sized (TB 10.2% -> 3.3%). By the card: **no rule change
proposed**; nothing re-scored, no verdict or count change.

Guess against result. S arm reproduces #284 / panel-snull-2 (**right**: 5.1 / 16.1 / 36.6%).
Synthetic T 3-7% (**right**: 2.6-5.6%), P(abs t >= 2) 7-14% (**partly**: 5.1-11.1%). R mis-sized
in every A99 / RW cell-arm at 10-25% (**right** for W55 / W56, 14.5-21.1%; **wrong** for W39,
6.8-12.8%, A99-N not over the line). N lower than L for RW (**right** for W39 and W55, **wrong**
for W56). WN 5-7% on the quarterly designs (**nearly** for W55: 6.9-7.25%, WN-L just over 7; **wrong** for W56: 8.0-8.2%). TB
under 5.9% in the synthetic arms (**right**: 2.0-3.6%) and over it in W56's S arm (**right**:
10.2%). FULL <= 3% everywhere (**nearly**: W56's S arm 3.3%). No rule change (**right**). Rule 4
partly (**right**).

## Proposed (for the lead and the owner; nothing adopted)

- **No rule change.** The full panel rule keeps its size on own-normed panel doses; the #284 kill
  condition is needed for W56's real-dose timing and costs little in the synthetic arms.
- **Reading convention** (extends shift-wave-1's to panels): on a panel design with a 12-month
  overlapping outcome the shifted rank is never a p-value of rank / 41, not even for a white-noise
  dose (W56 8.0-8.2%); a tight shifted family (W55's) is the warning case, not a wavy one.

## Limits

- Synthetic raw series are independent across markets and Gaussian; the S arm carries the real
  cross-market timing but has no N / L pairing. Surrogates of the real **raw** series (the panel
  analogue of shift-wave-1's IV arm) were not run: W55's and W56's raw series are vintage
  triangles, not one series per market.
- The nested S null uses 400 draws, not DECISIONS' 1,000 (stated on the card); its 95% quantile is
  less precise, which, if anything, adds noise to FULL, not bias.
- W39's FULL leaves out its halves, no-suspect and bootstrap conditions (an upper bound). The
  nested IAAFT and S families are computed only where they can change a rule, so the IAAFT rank
  alone and the S kill alone are not reported.
- Power is not measured: the low FULL rates in the synthetic arms (0.8-2.7%) may come with a
  power cost.
- Three designs; W55's and W56's outcomes overlap (the same 21-market relative-return panel).

## Do not redo

Size of the shifted rank alone, DK t, t + shifted, t + both ranks and the full adopted panel rule
(nested S kill, 400) plus the wave statistics, on W39's, W55's and W56's real rows, for N / L
doses from white noise, AR(1) with calendar memory of monthly 0.96 / 0.99 and a random walk
(independent markets) and for S surrogates of the real dose, 2,000 draws per cell-arm.

## Follow-ups (not run)

- **DEEPER** (power): the full panel rule's power against a planted slope on these designs, with
  and without the nested S kill, to price the 0.2-1.9 points (synthetic) and 6.9 points (W56's S
  arm) the kill removes; card first.
- **DEEPER**: synthetic doses with a common factor across markets (between the independent arms
  and S), to find where on that axis T and TB leave the line on W55 / W56.
- **WIDER**: the same paired study on W53 (`hh-credit`, a 3-year change like W55's) and W54, the
  other slow BIS doses, if a future gate uses such a dose; low priority while the full rule holds.
