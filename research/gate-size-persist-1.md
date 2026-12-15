# gate-size-persist-1 (methods; no count change): no kept gate was judged at the bar or against a synthetic value; every one needed t >= 2 plus its own placebo ranks on the real outcome. In slow20, a stress cell (the same cell as #586 and #614; for a return outcome a one-year variance ratio of about 2.7 monthly and 9 weekly, where real returns sit near 1), the t >= 2 condition alone is above 2 x nominal in 54 of 60 persistent designs (34 above 2 x their own Gaussian size), and the gate's main rule with its calendar rank above 2 x its Gaussian size in 22 of 41 (W32 and W111 among them); all ten kill-only passes were already dead. No recorded PASS is flagged, but five PASS rows (breadth-1, reentry-lean-1 and three P1 timing rows) rest partly on a plain value or a short-memory null and were NOT CHECKED

Methods lane `gate-size-persist-1`, 2026-12-15 (UTC), lead 4 (DEEPER, from the review of #614),
PR #618. Card `research/cards/gate-size-persist-1.md`, pushed (664eafcc) before any number.
Simulation only, on the gates' own captured designs; synthetic outcome noise; no outcome series
read beyond what the designs already hold, no new gate, no verdict, nothing re-scored, **no count
change, no SUMMARY figure changed**, no download. Code `research/lib/gatesizepersist1.py`
(offline tests `tests/test_gatesizepersist1.py`); every table in
`research/results/gate-size-persist-1.md` and the JSON beside it.

## In short

- **Rows checked: 75** (power-floor-1's 73 R1-scale rows plus W97 and W102 on their open copies),
  plus the four kill-only passes outside them and the 12 INDEX pass rows. **Dose acf1 >= 0.5: 60
  of the 75.** Every design loaded under the P8 open-audit hook, exit 0, no refusal.
- **What the verdicts were judged against.** Every kept gate predates R1 (#575; the last gate,
  W128, is #535), so **none used a synthetic value (S)**. And **none was judged at the bar**:
  every gate since wide-9 is kill-only, judged by t >= 2 on the predicted side (a plain value,
  nominal 2.275% one-sided) **and** its own placebo ranks on the real outcome (calendar shifts:
  72 of 75 rows; dose surrogates gating: 36; the #284 joint null: 9; permutations with a block
  bootstrap: W64, R64). So the plain value at stake is 2, not 3.209, and every row also has at
  least one real-null condition (R) that keeps the outcome's own persistence.
- **The t condition alone (P, t >= 2) under slow noise.** On each design's own dose grid, DK lags
  and effects: slow20 median size **7.9%** (max 29.3%, W87) against 2.275% nominal; stale 4.9%
  (max 15.2%); Gaussian control 3.1% (max 6.1%: short samples over-reject a little already).
  **54 of the 60 persistent rows exceed 2 x nominal in slow20** (55 in slow20 or stale: W112 by
  stale only; the five under in both: W75, W125, W126, W64, W65). Part of that excess is there
  without any slow part: **10 of the 60 already exceed 2 x nominal under Gaussian noise** (R45,
  R64, W112, W117, W128, W28, W47, W68, W69, W84). **Against each row's own Gaussian size,
  slow20 is above 2 x in 34 of 60** (35 counting stale). slow20 is a **stress cell**, the same
  cell as #586 and #614 (a fifth of the variance in an AR(1) with annual autocorrelation 0.5): for
  a return-like outcome it means noise lag-1 autocorrelation about 0.19 (monthly) / 0.20 (weekly)
  and a one-year variance ratio about 2.7 (monthly) / 9 (weekly), where real returns sit near 1.
  Eight of the twelve largest sizes are weekly designs (W87, W93, W26, W88, W85, W22, W84, W25),
  where the stress is greatest; a slow part is more plausible for level or variance outcomes
  (W87's is a variance outcome). At the bar the slow20 sizes are 3-285 times nominal (median 1.49%
  against 0.067%): the reviewer's "about 20 times at acf1 0.97" holds as an order of magnitude,
  with a wide spread by design.
- **The gate's main rule (P plus the calendar rank, rule (b)) on its own shifts** (41 rows with
  20+ recovered shifts, 20,000 draws): Gaussian 1.2-4.6%, slow20 2.2-12.6%. slow20 is above
  2 x its Gaussian size in **22 of 41**, and above the rank condition's own level (need / (1 +
  K), 4.9% for 2 of 41) in **26 of 41**. So on these synthetic worlds the calendar rank does not
  hold the rule's size when the noise has a slow part and the dose is near a unit root; the
  surrogate and #284 conditions (dose surrogates against the real outcome) were not simulated
  here (section 4).
- **Kill-only passes: six simulated, all six flagged** on the t condition: W32 8.8% (3.9 x
  nominal), W36 6.2% (2.7x), W45 6.0% (2.6x), W111 9.8% (4.3x), W114 7.0% (3.1x), W117 7.1%
  (3.1x), slow20. Against their own Gaussian size only **W32 (3.1x), W36 (2.2x) and W111
  (4.2x)** are above 2 x; W45, W114 and W117 are at 1.4-1.8x (W117's Gaussian size is already
  4.89%). On the gate's own main rule: **W32** 5.5% against 2.5% Gaussian and **W111**
  6.2% against 2.0% (both above the rank level 4.9%; both gates' full rule was exactly t >= 2 plus
  the calendar rank); W36 4.2% vs 2.3% and W45 3.6% vs 2.7% stay under it (W45 also needed an
  IAAFT rank); W114 and W117 have no recovered shifts here, and their full rule also needed the
  #284 joint null on the real outcome. **All ten kill-only passes were already killed by their
  replications** (R32, R36, R45, R53, R73, R99, R111, R114, R117, R123), so no standing verdict
  rests on them. W53, W73, W99 (P8 custody, not loaded; recorded dose acf1 0.98, 0.96, 0.998) and
  W123 (recorded acf1 0.297, below 0.5) are not simulated.
- **Recorded PASS rows: none flagged, five NOT CHECKED.** None of the 12 INDEX pass rows is a
  DK or HAC t on a dose judged against a plain or synthetic value alone, and none is a gate
  design this lane can simulate. **Five rest partly on a plain value or a short-memory null and
  were NOT CHECKED**: breadth-1 (IC t >= 3.0 plain, beside a 20-day block-bootstrap Sharpe
  test), reentry-lean-1 (z >= 1.645 on a 12-month block-bootstrap SE), and the three P1 timing
  passes p1-joint-null-1, p1-bonds-1 and p1-railway-issuer-1 (3-month blocks and AR(1) nulls).
  "Not flagged" means not simulated, not "not affected" (section 5).
- **No verdict, count or SUMMARY figure changes.**

## 1. Question and set-up

r1-persistence-map-1 (#614, section 4, last paragraph) found the gate's own DK t oversized under
slow outcome noise with a persistent dose (13.0% at nominal 5% in slow20 at AR(1) acf1 0.97). The
review asked which past gates could be affected and whether any recorded PASS or kill-only pass
depends on it. This lane answers on the gates' own designs instead of #614's AR(1) one-market
axis.

- **Rows.** power-floor-1's 73 R1-scale rows (`powerfloor1.load_built`: gate-power-2 / -3 / -4
  captures, W96's open copy) and held-rows-cure-4's W97 / W102 open-copy pickles.
- **Dose acf1.** Pooled within-market lag-1 autocorrelation of the design's k = 0 dose grid (each
  market demeaned on its own periods; consecutive DK periods both defined). Design only.
- **Simulation** (card step 2). `gatepower4.syn_crit`'s null on the design's own dose grid, DK
  lags, effects (two-way where the projection spans the period dummies) and ppy, with four noise
  cells built like syn_crit's (common share 0.40): Gaussian (control), t(4), slow20 (a fifth of
  the variance in an AR(1) with annual autocorrelation 0.5) and stale (60% in an AR(1) with
  monthly autocorrelation 0.5). 100,000 draws per row and cell. **Check: the Gaussian cell with
  syn_crit's seed reproduces the recorded c_syn exactly in all 60 simulated rows (58 against power-floor-1, W97 and W102 against gate-power-5, #615, merged while this lane ran).**
- **Rule (b).** The same noise on the panel's own rows against the dose at k = 0 and at each
  recovered shift (controls dropped, as syn_crit; outcome replaced by zeros before any use):
  t <= -2 on the predicted side and rank <= need of 1 + K (gate-power-2's `need_of`), 20,000
  draws, Gaussian and slow20.

## 2. What each verdict was judged against

| class (brief) | rows of the 75 | note |
|---|---:|---|
| (P) plain value at the bar | 0 | every kept gate is kill-only; the bar applies to picks, and none was reachable (gate-null step 7) |
| (P) plain value t >= 2 | 75 | gate-null step 4, every gate since wide-9 |
| (S) synthetic independent-noise value | 0 | R1 (#575) postdates W128 (#535) |
| (R) real null keeping the outcome's persistence | 75 | calendars 72, dose surrogates 36, #284 joint null 9, permutations with block bootstrap 2 (classes read from each gate's placebo cell in `gate-null.md`, per row in the results file) |

So every verdict combined one plain condition with at least one real-null condition. The size
question is whether the real-null conditions hold the combined rule near its size when the plain
one inflates. Rule (b) answers it for the calendar rank on synthetic noise (section 4).

## 3. Affected rows: the t condition (slow20 and stale)

Full table, every cell and the bar / 1.645 columns: `results/gate-size-persist-1.md`. Size at
t >= 2 (nominal 2.275%), %, with slow20's ratio to nominal; rule (b) Gaussian / slow20, %; KOP =
kill-only pass.

| gate | dose acf1 | value type | Gaussian / slow20 / stale (slow20 x nominal) | rule (b) Gaussian / slow20 |
|---|---:|---|---|---|
| W35 | 0.996 | P: t >= 2; R: calendars | 2.56 / 7.71 / 3.19 (3.4x) | 2.19 / 5.43 |
| W102 | 0.996 | P: t >= 2; R: calendars; R: dose surrogates | 2.34 / 19.66 / 5.18 (8.6x) | 1.23 / 8.38 |
| W97 | 0.993 | P: t >= 2; R: calendars; R: dose surrogates | 2.66 / 20.09 / 5.53 (8.8x) | 1.63 / 8.96 |
| W49 | 0.990 | P: t >= 2; R: calendars; R: dose surrogates | 4.02 / 12.93 / 4.81 (5.7x) | 3.56 / 10.27 |
| W87 | 0.990 | P: t >= 2; R: calendars; R: dose surrogates | 2.41 / 29.26 / 12.13 (12.9x) | 1.33 / 11.97 |
| W116 | 0.989 | P: t >= 2; R: calendars; R: dose surrogates | 3.07 / 9.56 / 3.78 (4.2x) | 2.57 / 6.93 |
| W46 | 0.988 | P: t >= 2; R: calendars; R: dose surrogates | 3.65 / 7.22 / 4.48 (3.2x) | 3.14 / 5.93 |
| W47 | 0.986 | P: t >= 2; R: calendars; R: dose surrogates | 5.85 / 7.68 / 6.81 (3.4x) | 4.64 / 5.66 |
| W29 | 0.984 | P: t >= 2; R: calendars | 2.79 / 10.51 / 4.73 (4.6x) | 2.35 / 5.45 |
| W26 | 0.978 | P: t >= 2; R: calendars | 2.78 / 20.22 / 12.45 (8.9x) | - |
| W122 | 0.978 | P: t >= 2; R: calendars; R: dose surrogates | 3.38 / 7.13 / 3.98 (3.1x) | - |
| W121 | 0.975 | P: t >= 2; R: calendars; R: #284 joint null | 2.84 / 9.20 / 3.36 (4.0x) | - |
| W88 | 0.974 | P: t >= 2; R: calendars; R: dose surrogates | 2.60 / 19.02 / 11.37 (8.4x) | 2.02 / 12.57 |
| W93 | 0.972 | P: t >= 2; R: calendars; R: dose surrogates | 2.53 / 23.63 / 11.32 (10.4x) | 1.94 / 11.62 |
| W106 | 0.971 | P: t >= 2; R: calendars; R: dose surrogates | 2.90 / 12.75 / 5.89 (5.6x) | 2.86 / 9.48 |
| W44 | 0.966 | P: t >= 2; R: calendars; R: dose surrogates | 3.23 / 14.84 / 5.56 (6.5x) | 2.92 / 10.27 |
| W84 | 0.964 | P: t >= 2; R: calendars; R: dose surrogates | 4.82 / 17.10 / 15.21 (7.5x) | 3.67 / 7.40 |
| W72 | 0.964 | P: t >= 2; R: calendars; R: dose surrogates | 2.96 / 14.41 / 5.20 (6.3x) | 2.60 / 8.79 |
| W85 | 0.957 | P: t >= 2; R: calendars; R: dose surrogates | 2.57 / 18.71 / 10.55 (8.2x) | 2.21 / 10.63 |
| W96 | 0.950 | P: t >= 2; R: calendars; R: dose surrogates | 2.57 / 17.22 / 5.28 (7.6x) | 2.11 / 11.04 |
| W45 (KOP) | 0.948 | P: t >= 2; R: calendars; R: dose surrogates | 3.54 / 5.99 / 5.91 (2.6x) | 2.71 / 3.61 |
| W77 | 0.941 | P: t >= 2; R: calendars; R: dose surrogates | 3.03 / 4.83 / 3.53 (2.1x) | 2.87 / 4.00 |
| R32 | 0.939 | P: t >= 2; R: calendars | 2.99 / 10.18 / 5.15 (4.5x) | - |
| W43 | 0.936 | P: t >= 2; R: calendars; R: dose surrogates | 2.53 / 8.89 / 4.32 (3.9x) | 2.56 / 5.94 |
| W22 | 0.931 | P: t >= 2; R: calendars | 2.72 / 18.38 / 11.43 (8.1x) | - |
| W32 (KOP) | 0.927 | P: t >= 2; R: calendars | 2.86 / 8.77 / 4.86 (3.9x) | 2.53 / 5.54 |
| W114 (KOP) | 0.922 | P: t >= 2; R: calendars; R: #284 joint null | 3.81 / 7.00 / 4.74 (3.1x) | - |
| W117 (KOP) | 0.921 | P: t >= 2; R: calendars; R: #284 joint null | 4.89 / 7.06 / 5.88 (3.1x) | - |
| R114 | 0.919 | P: t >= 2; R: calendars; R: #284 joint null | 4.08 / 11.32 / 4.94 (5.0x) | - |
| W79 | 0.917 | P: t >= 2; R: calendars; R: dose surrogates | 3.66 / 6.02 / 4.10 (2.6x) | 3.38 / 5.66 |
| W86 | 0.916 | P: t >= 2; R: calendars; R: dose surrogates | 2.51 / 12.87 / 9.37 (5.7x) | 2.20 / 7.78 |
| W118 | 0.907 | P: t >= 2; R: calendars; R: dose surrogates | 3.07 / 11.14 / 5.43 (4.9x) | 2.99 / 9.10 |
| W113 | 0.906 | P: t >= 2; R: calendars; R: dose surrogates | 2.47 / 9.97 / 4.91 (4.4x) | 2.25 / 7.51 |
| W60 | 0.894 | P: t >= 2; R: calendars; R: dose surrogates | 3.14 / 6.04 / 3.86 (2.7x) | 2.73 / 4.32 |
| W89 | 0.892 | P: t >= 2; R: calendars; R: dose surrogates | 3.15 / 7.69 / 5.22 (3.4x) | 2.10 / 4.17 |
| W36 (KOP) | 0.878 | P: t >= 2; R: calendars | 2.74 / 6.16 / 4.59 (2.7x) | 2.29 / 4.15 |
| W112 | 0.871 | P: t >= 2; R: calendars; R: dose surrogates | 4.58 / 3.82 / 5.66 (1.7x) | 2.69 / 2.23 |
| W126 | 0.858 | P: t >= 2; R: calendars; R: #284 joint null | 3.18 / 4.02 / 3.58 (1.8x) | - |
| R117 | 0.857 | P: t >= 2; R: calendars; R: #284 joint null | 4.46 / 7.23 / 5.07 (3.2x) | - |
| W61 | 0.854 | P: t >= 2; R: calendars; R: dose surrogates | 3.19 / 4.90 / 3.70 (2.2x) | 2.70 / 4.25 |
| W103 | 0.840 | P: t >= 2; R: calendars; R: dose surrogates | 2.43 / 11.56 / 4.52 (5.1x) | 1.96 / 5.44 |
| W104 | 0.840 | P: t >= 2; R: calendars; R: dose surrogates | 2.51 / 11.63 / 4.49 (5.1x) | 1.44 / 2.41 |
| W107 | 0.837 | P: t >= 2; R: calendars; R: dose surrogates | 3.07 / 4.94 / 4.99 (2.2x) | 2.44 / 3.26 |
| W115 | 0.808 | P: t >= 2; R: calendars | 3.19 / 5.73 / 3.52 (2.5x) | 2.49 / 4.08 |
| W69 | 0.805 | P: t >= 2; R: calendars; R: dose surrogates | 4.94 / 5.94 / 4.84 (2.6x) | - |
| W23 | 0.797 | P: t >= 2; R: calendars | 2.61 / 5.17 / 4.78 (2.3x) | 2.47 / 3.12 |
| W125 | 0.750 | P: t >= 2; R: calendars; R: #284 joint null | 2.94 / 3.60 / 2.97 (1.6x) | 2.45 / 2.82 |
| W64 | 0.705 | P: t >= 2; R: permutations; R: block bootstrap | 3.35 / 4.07 / 3.46 (1.8x) | - |
| W111 (KOP) | 0.695 | P: t >= 2; R: calendars | 2.34 / 9.81 / 4.13 (4.3x) | 1.98 / 6.17 |
| W75 | 0.694 | P: t >= 2; R: calendars | 3.19 / 3.16 / 4.25 (1.4x) | 2.85 / 2.67 |
| W24 | 0.681 | P: t >= 2; R: calendars | 3.54 / 7.75 / 4.06 (3.4x) | 3.06 / 5.37 |
| R53 | 0.675 | P: t >= 2; R: dose surrogates | 3.84 / 4.69 / 3.89 (2.1x) | - |
| R111 | 0.668 | P: t >= 2; R: calendars | 2.49 / 8.06 / 4.54 (3.5x) | - |
| W25 | 0.649 | P: t >= 2; R: calendars | 2.46 / 16.54 / 7.93 (7.3x) | - |
| W68 | 0.644 | P: t >= 2; R: calendars | 5.50 / 6.45 / 5.57 (2.8x) | - |
| R45 | 0.620 | P: t >= 2; R: calendars; R: dose surrogates | 6.09 / 7.45 / 6.46 (3.3x) | - |
| W65 | 0.615 | P: t >= 2; R: calendars; R: dose surrogates | 3.54 / 4.13 / 3.47 (1.8x) | 2.86 / 3.53 |
| W28 | 0.586 | P: t >= 2; R: calendars | 5.92 / 11.32 / 12.27 (5.0x) | - |
| R64 | 0.583 | P: t >= 2; R: permutations; R: block bootstrap | 5.67 / 6.26 / 5.71 (2.8x) | - |
| W128 | 0.565 | P: t >= 2; R: calendars; R: #284 joint null | 4.57 / 5.17 / 4.45 (2.3x) | 1.78 / 2.27 |

Medians over the 60 rows: Gaussian 3.07%, slow20 7.91%, stale 4.88%. At the bar 3.209: Gaussian
0.196%, slow20 1.49%, stale 0.52% (nominal 0.067%). The slow20 critical value at the bar has a
median 5.08 (3.62-12.19) against the recorded c_syn's 3.60: R1's synthetic floor, built from
independent noise, would not cover a slow part of this size.

Rows below acf1 0.5 (15, not simulated): W41n -0.12, W41 -0.02, W18 0.00, W40 0.01, R106b 0.18,
W33 0.24, W34 0.35, W62 0.35, W30 0.35, W39 0.35, W127 0.37, W71 0.38, W38 0.41, R106 0.42,
W57 0.49.

## 4. Reading

- **The plain condition is oversized almost everywhere a dose is persistent**, if the outcome
  noise has a slow part like slow20. The ratio to nominal grows with how long the dose's memory
  is and how many years the design spans (W87, W93, W97, W102, W26, W88: 8-13 x at t >= 2).
- **The calendar rank holds part of it, not all.** In 26 of 41 rows rule (b)'s slow20 size
  exceeds the rank's own level. A guess, not tested here: the shifted windows of a near-unit-root
  dose hold different low-frequency content from the true window, so under slow noise the true
  calendar's t is not exchangeable with its shifts. shift-wave-1 (#339) and common-dose-size-1
  (#317) found related mis-sizing of the shifted family on persistent doses with real outcomes,
  and that "both" (calendars plus surrogates) keeps its size there.
- **Not simulated: the surrogate and #284 conditions.** They draw surrogates of the dose against
  the real outcome, so under any outcome persistence they are a real null; whether they hold the
  full rule's size under slow20 needs a nested simulation (1,000 surrogates per null draw), left
  as a follow-up. For 47 of the 75 rows (surrogates or #284 gating, or permutations) the full rule
  is therefore an open question, not shown oversized.
- **slow20 is a stress cell, not a measurement** (the same cell as #586 and #614; stale is #604's
  and #614's post hoc cell). For a return-like outcome it means noise lag-1 autocorrelation about
  0.19-0.20 and a one-year variance ratio about 2.7 (monthly) and 9 (weekly), against about 1 for
  real returns; 8 of the 12 largest sizes are weekly designs, where it bites hardest. A slow part
  of this size is more plausible for level or variance outcomes (W87). Whether the gates' real
  outcomes carry one is what decides whether any of this bites.
- **Attribution.** 10 of the 60 rows exceed 2 x nominal at t >= 2 under Gaussian noise alone
  (short samples, few periods); against their own Gaussian size, slow20 is above 2 x in 34 of 60.

## 5. Passes

**Kill-only passes** (all ten killed by their replications; nothing standing rests on them):

| gate | dose acf1 | its rule | t >= 2: Gaussian / slow20 / stale | rule (b) Gaussian / slow20 | flag |
|---|---:|---|---|---|---|
| W45 | 0.948 | t >= 2; calendars; dose surrogates | 3.54 / 5.99 / 5.91 | 2.71 / 3.61 | yes (t condition) |
| W32 | 0.927 | t >= 2; calendars | 2.86 / 8.77 / 4.86 | 2.53 / 5.54 | yes (t condition) |
| W114 | 0.922 | t >= 2; calendars; #284 joint null | 3.81 / 7.00 / 4.74 | - | yes (t condition) |
| W117 | 0.921 | t >= 2; calendars; #284 joint null | 4.89 / 7.06 / 5.88 | - | yes (t condition) |
| W36 | 0.878 | t >= 2; calendars | 2.74 / 6.16 / 4.59 | 2.29 / 4.15 | yes (t condition) |
| W111 | 0.695 | t >= 2; calendars | 2.34 / 9.81 / 4.13 | 1.98 / 6.17 | yes (t condition) |
| W53 | 0.98 (record) | calendars + IAAFT | P8-origin, not loaded | - | not simulated |
| W73 | 0.96 (record) | calendars + IAAFT + #284 | P8-origin, not loaded | - | not simulated |
| W99 | 0.998 (record) | calendars + surrogates | refused design, not loaded | - | not simulated |
| W123 | 0.297 (record) | calendars | below 0.5 | - | below 0.5, not simulated |

**Recorded PASS rows (INDEX, 12).** Read from their records and cards, not simulated: none is a
DK / HAC t on a dose judged against a plain or synthetic value alone, so none is flagged under
the card's rule. **Five were NOT CHECKED** and rest partly on a plain value or a short-memory
null: breadth-1, reentry-lean-1, p1-joint-null-1, p1-bonds-1, p1-railway-issuer-1:

| row | deciding test | null | exposure to a slow outcome part |
|---|---|---|---|
| breadth-1 | IC t >= 3.0 and a Sharpe difference vs the twin | IC t plain; Sharpe: paired stationary bootstrap, mean block 20 days | both conditions needed; 20-day blocks keep no year-long memory |
| eu-1, eu-5 | descriptive tolerances (character) | no test | none |
| gsy-1 | Sharpe difference vs tsmom12 | stationary bootstrap, mean block 20 days (125 shown) | short blocks; did not survive dsr-1 anyway |
| insure-1, insure-2 | insurance I and timing S / P | whole-episode cluster bootstrap; 1,000 rotations of the rule's positions against the real returns | rotations keep the real series: covered |
| reentry-lean-1 | D_B >= 1.645 x SE | SE from a joint circular bootstrap of 12-month calendar blocks, normal value | plain value on a block SE; one-year blocks reach about a year of memory |
| p1-joint-null-1, p1-bonds-1, p1-railway-issuer-1 | timing gap G | joint / per-segment bootstrap with 3-month blocks and AR(1) nulls (the larger p) | short memory only: a year-long slow part is not kept (their records say long blocks would absorb the 12-month trend) |
| insure-1709-1, insure-1870-1 | I sign test and rotation p on S | rotations of the rule's positions against the real series | covered |

## 6. Housekeeping

- Runs: `gatesizepersist1.py acf | size | ruleb | report` under `research/lib/p8audit.py`, exit
  0, no refusal; 3 worker processes (plus one for rule (b)), one BLAS thread each; per-design
  outputs in `<cache>/gate-size-persist-1/` (not committed). The size step took about 20 minutes.
- Departures from the card: rule (b) was not run for W121 and W126 (two-way panels of 9,225 and
  17,445 rows; 20,000 draws over 37-41 shifts would take hours); their t-condition sizes are in.
  The value-type classes are read by a parser from each gate's placebo cell (tested; "as W22"
  resolved to W22's cell).
- No recorded number edited; no verdict, count or SUMMARY figure changed.
- tries.md: one methods-note row (precedent #591, #614).

## Follow-ups

- DEEPER: the full rule's size under slow20 with the surrogate and #284 conditions (nested
  simulation) for the 47 rows that have them; whether real outcomes carry a slow part (a
  spectrum check of the outcomes the gates used, outcome statistics only, needs a card).
- LEAD / CoS: R1's synthetic floor is built from independent noise; under slow20 the designs'
  critical values at the bar are 3.6-12.2 (median 5.1) against c_syn's median 3.6. Whether
  future cards add a slow-noise cell to the floor is a ruling, not this lane's.
