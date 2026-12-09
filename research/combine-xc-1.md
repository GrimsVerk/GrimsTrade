# combine-xc-1: combining four failed country-panel doses does not clearly beat the best single one. The primary combination edges ahead (t +2.23 against +1.75) but stays inside its shared-phase null; the other three readings show nothing (post hoc, descriptive, no gate)

**Verdict (post hoc, descriptive; nothing counted).** On the 18 developed markets where all four
doses exist (2003-2022), the equal-weight combination of the signed, standardized doses of W121,
W126, W127 and W128 has DK t **+2.23**. The best single dose on the same rows is W126 at
**+1.75**. The combination ranks 1 of 41 calendars, but sits at the 3.9% tail of its shared-phase
null, whose 95% |t| quantile is **2.59**. By the card's rule that reads **"adds, but not beyond
noise"**. The three other fixed readings all read **"no signal is the better reading"**: the
expanding-window forecast combination on the same frame (t +0.00, rank 30), and both
combinations on the wider frame without W121 (43 markets, 1999-2022: t -0.93 and -0.43, wrong
sign). The family is better described as "no reliable signal" than as "many small signals that
add up". Nothing is a gate, nothing is counted, no verdict changes.

Lane `combine-xc-1`, 2026-12-09 UTC, branch `combine-xc-1` from `main` 24681687, PR #566.
Card `research/cards/combine-xc-1.md`, pushed in 83796e2e before any outcome number. Code
`research/lib/combinexc1.py`; run code and tests committed in ac39fb59 before the run. Tests
`tests/test_combinexc1.py` (5, offline, synthetic). Dose-only design output
`research/results/combine-xc-1-design.md`. Results `research/results/combine-xc-1.md`, from one
run at 19:37-19:38 UTC under the open-audit hook
(`uv run python -I research/lib/p8audit.py research/lib/combinexc1.py run`; exit 0, no refusal).
Review fix (18995fd8): the IR benchmark line is now computed per frame from that frame's
effective number of components (it had quoted frame A's 0.53 for both frames), and a line lists
the dose months without rows. Re-run at 22:54 UTC, seed 5661, same hook, exit 0. Every number is
identical to the first run; only the header time, the two benchmark lines and the two gap lines
differ (first run's file kept in the lane's scratch).

## In plain words

- **Question.** Forecast-combination theory (Rapach, Strauss and Zhou 2010) says many weak
  predictors that each fail alone can work together. Each of our open country-panel gates failed
  alone. If their doses, combined, are no stronger than the best one alone, "no signal" is the
  better reading than "many small signals".
- **What was combined.** Four failed gates' doses, each as its own card defined it and signed by
  its card's predicted direction: the cabinet's left share (W121), the central bank's recent
  hiking (W126), the as-known change in share turnover (W127) and the top 1% income share's
  change (W128). Every row uses the same outcome: the market's dollar return the next month,
  relative to the other markets that month and to its own average. On the common rows the four
  doses are almost unrelated to each other (mean correlation -0.04, about 4.6 effective
  components), which is the best case for a combination.
- **What came out.** On the main frame the simple average edges past the best single dose
  (+2.23 against +1.75), close to what simple adding up would give (+1.95). That is still inside
  what random doses with the same timing produce: 3.9% of shared-phase surrogates reach it, and
  5% of them pass an absolute t of 2.59. The fitted (expanding-window) combination gives nothing.
  On the wider frame (43 markets, without the cabinet dose) both combinations have the wrong sign,
  because the top-share dose there points the wrong way (t -2.01).
- **Against the family tally.** The main combination's implied IR is 0.22, with a one-sided 95%
  upper bound of 0.38. If each of four nearly independent components carried the tally's upper
  bound (IR95 0.249, tally-11-open), the combination would carry about 0.53. So "every component
  at the tally's upper bound, all adding up" is not what these rows show; a combined IR around
  the tally's bound is not ruled out on this frame. On the wider frame the upper bound is 0.05,
  well below 0.249.

## Results (one run)

### Frame A (primary): W121, W126, W127, W128; 2,501 market-months, 18 developed markets, dose months 2002-12 .. 2022-11

216 of the span's 240 dose months have rows: W127 has no dose for these 18 markets in outcome
years 2008 and 2015 (dose months 2007-12 .. 2008-11 and 2014-12 .. 2015-11). Its gate keys hold
only data years first published in the year before the outcome year, and for 2015 none was (as in
W127's own rows). Frame B lacks only 2015.

| component alone (signed) | b (% a month per SD) | DK t |
|---|---:|---:|
| W121 left share | +0.050 | +0.96 |
| W126 hiking flag | +0.076 | **+1.75** (best single) |
| W127 turnover change | +0.035 | +0.79 |
| W128 top-share change | +0.008 | +0.14 |

Additive benchmark t_add = (sum of t) / sqrt(1'R1) = +1.95.

| combination | b | DK t | rows | calendar rank | null: median, SD; 95% q; 95% abs q | share of null >= t | > best | t >= 2 | rank <= 2 | beyond null | reading |
|---|---:|---:|---:|---:|---|---:|---|---|---|---|---|
| **EW** (primary) | +0.191 | **+2.23** | 2,501 | **1 of 41** | +0.04, 1.31; +2.02; **2.59** | 0.039 | yes | yes | yes | **no** | **adds, but not beyond noise** |
| XW | +0.018 | +0.00 | 1,766 | 30 of 41 | -0.05, 1.46; +2.42; 2.88 | 0.479 | no | no | no | no | no signal is the better reading |

EW calendars: median -0.67, 5% / 95% -2.80 / +1.42. XW calendars: median +0.53, 5% / 95% -0.77
/ +2.22. EW implied IR (N_eff 121) +0.218, one-sided 95% upper bound +0.380.

### Frame B (secondary): W126, W127, W128; 5,613 market-months, 43 markets, dose months 1998-12 .. 2022-11

| component alone (signed) | b | DK t |
|---|---:|---:|
| W126 | +0.035 | +0.65 (best single) |
| W127 | +0.004 | +0.07 |
| W128 | -0.130 | -2.01 (wrong sign) |

Additive benchmark -0.72.

| combination | b | DK t | rows | calendar rank | null: median, SD; 95% q; 95% abs q | share of null >= t | reading |
|---|---:|---:|---:|---:|---|---:|---|
| EW | -0.082 | -0.93 | 5,613 | 31 of 41 | +0.00, 1.05; +1.72; 1.98 | 0.801 | no signal is the better reading |
| XW | -0.485 | -0.43 | 5,036 | 20 of 41 | +0.07, 1.05; +1.80; 2.05 | 0.679 | no signal is the better reading |

EW implied IR (N_eff 227) -0.066, one-sided 95% upper bound +0.052. Frame B's benchmark: three
components, 2.76 effective, each at the tally's IR95 would give about 0.249 x sqrt(2.76) = 0.41.

## Reading

- **Primary (frame A, EW): adds, but not beyond noise.** The combination beats the best single
  dose and clears t 2 with the top calendar rank, but misses the #284 condition: with 216 months,
  slow annual doses and 12 DK lags, the null of this design is wide (SD 1.31, 95% |t| 2.59), as
  the parents' nulls were. This is the same pattern as W126 alone (t -2.07 against a 95% |t| of
  2.14): near the line, inside the null.
- **The other three readings disagree with the primary and show nothing.** As the card requires,
  the stronger reading is not chosen. The XW combination, which learns each component's slope
  from the past only (closest to what an investor could have done), gives t +0.00 on frame A. The
  wider frame gives the wrong sign for both.
- **Where frame A's edge comes from.** The EW t (+2.23) is close to the additive benchmark (+1.95)
  and rests mostly on W126 (+1.75 here, without its rate-level control) and W121 (+0.96). W128
  adds almost nothing on frame A and points the wrong way on frame B. Post hoc; decides nothing.
- **Answer to the brief.** A combination of the failed open doses is not clearly stronger than the
  best single dose. In three of four fixed readings it is weaker, and in the fourth its edge is
  inside noise. "No signal" stays the better reading of the family. "Many small signals at about
  the tally's IR95 each, adding up" fits worse: the primary's upper bound (0.38) is below the
  0.53 that four such components would give.

## Limits

- **Post hoc.** Every outcome year was already read by a parent (W126 read JKP 1996-2025 for 57
  markets; W127 1999-2022). The components, frames and combinations were fixed on the card before
  this lane's outcome run, but after every parent's result was known.
- Each component's t here is **not** its parent's t: one outcome (JKP, next month) and one
  control set for all; W121's parent used French returns over twelve months and the dividend
  yield; W126's used the rate level; W128 is not restricted to its untouched keys (card,
  deviations 1-3).
- Frame A has 18 developed markets and 20 years; with the slow doses its N_eff is about 121, so
  its power to separate a real combined IR of about 0.2-0.3 from noise is modest (analytic about
  0.44 at IR 0.30 at the mechanism bar).
- The additive benchmark and the IR comparison are approximations (components differ in N_eff),
  stated as such on the card.
- W114 / R114 / W117 were not included (card, deviation 4).

## Custody

Inputs opened (all open, no P8-origin path, no P0, nothing held): ParlGov `view_cabinet.csv`
(wide-25 cache, CC0 release terms), BIS WS_CBPOL (policy-rate-xc-1 cache, cite BIS), World Bank
WDI and WDI archive JSON (turnover-xc-1 cache, CC BY 4.0), WID bulk files (top-share-xc-1 cache,
open), JKP country market returns, monthly and daily (data-wide-3 pin, CC BY-NC 4.0, statistics
only). The `design` and `run` commands ran under `research/lib/p8audit.py` with
`GRIMSTRADE_P8_REPRODUCE` unset; both exited 0. No download (0 bytes). No raw row printed or
committed.

## Tries

Four `robustness` rows in `research/tries.md`, variant cell starting "post hoc, descriptive, no
gate". No W id, no mechanism, no change to N, the bars or any verdict.

## Follow-ups

- **WIDER (low value): a pre-registered combination on future years.** It is not worth a card
  now. The primary edge is inside the null, the forecast combination shows nothing, and the
  dose set would need years after 2025 for W121 (ParlGov development version ends 2022) and W127
  (the newest turnover data year first published in 2021). If the lead wants one, the cheapest
  form is frame A's EW dose fixed now, read once on 2026-2030 outcomes as a new gate under the
  re-test rule. With about 18 markets x 5 years it would not reach 0.70 power at IR 0.30, so
  under the current rules it would not run.
- DEEPER (optional): add W114 / R114 / W117's EC confidence doses on a European frame 2006-2024
  to see whether a fifth component changes the pattern. It probably will not: their mechanism is
  dead after two failed replications.
