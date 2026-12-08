# tp-country-1: W78's single-country cells are unusual for the dose's own spectrum, and they are the term spread

Lane `tp-country-1` (DEEPER), 2026-12-03 (UTC, from about 08:17). Follow-up of tp-rt-gate-1
(W78, #329): "a single-series S null for W78's per-country cells (CH +4.13, US +3.40,
uncalibrated)". Branch `tp-country-1` (from `main` 2101554), PR into `main`. Research only:
descriptive calibration, **no gate, no gate id, no count change**. No download (W78's cached
inputs and its keyed real-time TP scratch file, snapshot sha256 `161dada1...`, the same as W78's).

- Card [`cards/tp-country-1.md`](cards/tp-country-1.md), pushed before any number (c90979c,
  08:18:26 UTC; the card's own "about 08:20" is an estimate written before the commit and left
  unchanged).
- Code `research/lib/tpcountry1.py` and offline tests `tests/test_tpcountry1.py` (3), pushed
  before the run. One run of the card's cells:
  [`results/tp-country-1.md`](results/tp-country-1.md). Then post hoc cells (not carded, `POSTHOC=1`):
  [`results/tp-country-1-posthoc.md`](results/tp-country-1-posthoc.md). Two `tries.md` rows (note).

**The cells were seen** (W78 printed them, and CH and US were picked from four because they were
the largest). Nothing here makes them a lead: the reading rule only labels them for the queue.

## Design (the card's)

W78's per-country cell: local publisher A 10-year par excess over the 3-month rate summed over
m+3 .. m+14, on the country's own real-time ACM TP10 level, c12 + c36 on local excess, constant,
NW 18 lags, rows 1991-01 .. 2024-07 where the dose exists (CA 344, CH 319, GB 356, US 356). All
four seen t reproduced exactly (CA +0.60, CH +4.13, GB +1.25, US +3.40). Nulls replace only the
dose: (a) own IAAFT, 1,000 per country; (b) clean shifted calendars (abs rho_k <= 0.20; linear
k 25..199 with >= 150 rows, circular k 24..n-24); (c) a joint shared-phase null of the four
own-level doses (keeps each spectrum and the cross-correlation), 2,000 draws, headline
P(max_i t_i >= 4.13); (d) shown: + linear trend.

## Result

| Country | t | (a) own IAAFT P(t >= t obs) | (a) 95% t | (b) clean linear: n, 95% t | (b) clean circular: n, 95% t | (d) + trend | Label |
|---|---:|---:|---:|---|---|---:|---|
| CA | +0.60 | 35.2% | +2.87 | 59, +0.74 | 119, +2.60 | +1.70 | ordinary |
| CH | +4.13 | **0.8%** | +2.39 | 41, +1.70 | 111, +2.27 | +4.16 | **unusual** |
| GB | +1.25 | 17.7% | +2.17 | 34, +1.11 | 79, +2.19 | +2.70 | ordinary |
| US | +3.40 | **1.8%** | +2.45 | 65, +1.72 | 128, +2.30 | +3.13 | **unusual** |

No clean shifted calendar of CH or US reaches their t. **Max over four, joint shared-phase null:
P(max_i t_i >= 4.13) 1.9%** (with the second >= 3.40: 0.2%); the null max's median +0.96, 95%
+3.49; under independent IAAFT draws 2.5% (0.0%). Null t correlate +0.37 to +0.59 across
countries (the doses' shared phases, and four outcomes that share the world bond cycle).
**Panel label: unusual.**

W78's record's suggested cause (`tp-rt-gate-1.md`, 'a likely cause, not checked'; repeated by this
card: both series drift with the long fall in yields) is not it: a linear
trend leaves CH (+4.16) and US (+3.13) about where they were, and the doses are not trend-bound
(rho_k reaches -0.44 to -0.65 within the tried offsets; both shifted families were available for
all four countries).

## Post hoc (after the run; not carded, not in the reading rule)

What the two unusual cells are made of (`results/tp-country-1-posthoc.md`):

| Country | W78 cell | + own term spread (10y - 3m, m+1) | spread as the dose | rows < 2008 / >= 2008 | full-span TP dose | corr(RT TP, spread) |
|---|---:|---:|---:|---|---:|---:|
| CA | +0.60 | -2.59 | +5.45 | +0.05 / +3.24 | +5.35 | +0.51 |
| CH | +4.13 | **+1.25** | +4.78 | +4.74 / +2.96 | +6.23 | +0.45 |
| GB | +1.25 | -1.24 | +2.42 | -0.29 / +2.06 | +3.20 | +0.80 |
| US | +3.40 | **+0.94** | +3.38 | +2.62 / +3.10 | +4.40 | +0.79 |

With the country's own term spread as a control, CH falls to +1.25 (own IAAFT P 17.6%) and US to
+0.94 (P 25.9%): ordinary. The term spread itself gives t +2.4 to +5.5 in all four countries on
the same rows (uncalibrated, seen now). So the unusual per-country TP cells are the old
time-series result that a steep curve predicts bond excess returns (Fama-Bliss, Campbell-Shiller;
`ts-carry`'s mechanism), read through a model TP that correlates +0.45 to +0.80 with the spread.
Post hoc, with one control choice, the model TP adds nothing beyond the spread in any country; in
CA and GB its partial t is negative.

## Reading (card's rule)

**CH and US are `unusual` under every null of the card (own IAAFT P 0.8% and 1.8%, no clean
shifted calendar at or above them), and so is the max over four (joint P 1.9%).** They are not
"two slow series drifting together". By the card this adds a follow-up for a fresh carded gate on
unseen data, never a lead. Post hoc, the signal is the local term spread's time-series
predictability, not the term premium: the follow-up is therefore carded on the spread (the
simpler, published dose), on data none of these cells used. Its prior is low: `ts-carry`
(time-series carry on TLT, as a strategy) is dead, and W76 (relative curve carry) and W78
(relative TP) failed, so the cross-country (relative) version of the same idea has already failed
twice on this panel; what remains is the pure time-series form, which a book can only use as a
duration timing rule, and every series here shares the world bond cycle (null t correlate up to
+0.59), so four countries are not four independent confirmations.

## Guess against result

(a) CH percentile 85-97 (**wrong**: 99.2), US 80-95 (**wrong**: 98.2); per-country unusual CH
30%, US 20% (both unusual). (b) fewer than 10 clean linear offsets for CH and US 60% (**wrong**:
41 and 65; all families available), circular available for all four 70% (**right**). (c) P(max)
10-30% (**wrong**: 1.9%), panel ordinary 75% (**wrong**: unusual). (d) trend halves CH and US
55% (**wrong**: +4.16, +3.13).

## Caveats

- Seen cells: the labels calibrate what was printed; they cannot be counted or used as evidence
  for a gate.
- The nulls keep the outcome fixed and replace the dose; they do not model the outcome's own
  slow cycle, which the shared-phase draws only partly carry through the doses' cross-correlation.
  NW 18 on a 12-month overlapping outcome with about 320-356 rows is the cell's own statistic,
  not a better one; the nulls' 95% |t| (2.6-3.3) show its oversize.
- The post hoc term-spread split is one control choice (publisher A 10y minus the 3-month rate at m+1,
  W78's cell 6 spread, own level); not a calibrated cell.
- The joint null zero-fills CH's months before its 1997-12 start (as the S-null code does). It
  barely moves CH: joint-null 95% t +2.34 and P(t >= 4.13) 0.7%, against own IAAFT +2.39 and
  0.8%. The panel label also holds with independent draws (P(max >= 4.13) 2.5%).

## Do not redo

Null calibration of W78's per-country real-time TP10 cells (own IAAFT, clean linear and circular
shifts, joint shared-phase max over four), and the same cells with the own term spread as a
control.

## Follow-up ideas (not run)

- **WIDER (data)**: a carded time-series gate of the local term spread (10y minus bills) on the
  local 10-year excess over the next 12 months on data none of these cells used: zc-widen-1's
  JP zero curves (10y legs from 1986-07) and US McCulloch-Kwon 1946-1991, own-IAAFT and clean
  circular shifts as gating nulls, `ts-carry`'s mechanism (no count change). Low prior (above).
- **DEEPER (methods)**: the same calibration (own IAAFT, joint max) for other uncalibrated
  per-country or per-market shown cells in past records, as a standing rule: shown single-series
  NW t on slow doses get an own-IAAFT percentile beside them.
