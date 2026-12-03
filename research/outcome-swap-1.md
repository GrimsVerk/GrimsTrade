# outcome-swap-1: the shared-phase null excess of W50 and W63: card's labels W50 "outcome-panel x common-timing driven, like W38"; W63 "outcome-panel driven, not common timing (weak)"

Lane `outcome-swap-1` (2026-12-03, UTC; WIDER methods lane, **descriptive only**; next-steps
summary-18 follow-up "WIDER (w38-anatomy-2): the same outcome swap (S vs SI, iid vs real outcome)
for W50 and W63"). No strategy, no backtest, no gate, no re-scoring, no verdict change, no count
change, no adoption decision. **W50 and W63 stay failed.** Card:
[`cards/outcome-swap-1.md`](cards/outcome-swap-1.md) (pushed before any number, 02d928e). Code:
`research/lib/outcomeswap1.py` (drafted alongside the card and pushed 97 s after it, before the first run, 670f87d; no number computed before the card; imports `panelsnull2`,
`paneldksize1`, `patentgate1`, `inflmemxc1`, `wide25`, copies nothing), offline tests
`tests/test_outcomeswap1.py` (5). Results: [`results/outcome-swap-1.md`](results/outcome-swap-1.md)
(the card's one run, 07:31 UTC, 52 s on one core),
[`results/outcome-swap-1-posthoc.md`](results/outcome-swap-1-posthoc.md) (post hoc dose
diagnostics, not carded). No download (0 bytes), 1,000 draws per cell (no subsampling).

**Reproduction.** Both gates rebuilt with `panelsnull2.load_gate` (W50 t +0.3923, 534 rows; W63
t -0.6975, 2,461 rows); panel-snull-2's S draws regenerated from its seed give its stored t's to
1e-12 and 11.0% each; each gate's outcome construction applied to the real monthly panel gives
the rows' outcome exactly (max abs difference 6e-17 / 0). All checks passed before any cell.

## Answer in four lines

1. **W50: "outcome-panel x common-timing driven, like W38"** (not weak). S doses on an iid
   outcome give 7.0% (R1 no); on the real outcome independent phases per market (SI) give 7.4%
   (R2 no) and an iid dose 7.2%. Only S x real outcome reaches 11.0%: +4.0 points over S x iid
   outcome (2 SE of the difference: 2.5). W38's pattern, smaller.
2. **W63: "outcome-panel driven, not common timing (weak)".** S x iid outcome 9.3% (R1 no, but
   close to the line); SI x real outcome **13.0%**, above S's 11.0%; iid dose x real outcome 7.3%.
   The real outcome oversizes the S and SI doses (acf1 0.71) whether the markets share their
   phases or not, consistent with the dose's persistence (iid dose 7.3%); not isolated here, see
   DEEPER; the S excess over S x iid outcome is only +1.7 points (2 SE: 2.7), so weak.
3. **The DK floor** (iid dose x iid outcome) is 7.8% (W50) and 7.1% (W63), lower than W38's
   8.1% (8.4% in dk-smallt-1): both designs are a little oversized by themselves, less than
   W38's 30-year annual panel.
4. So "real outcome x common-timing dose" is W38's and W50's source of the S excess, not a
   general one: in W63 the timing does not matter (SI >= S); consistent with the dose's
   persistence (iid dose 7.3%), not isolated here (see Next, DEEPER).

## Table (P(|t| >= 2) in %, MC SE about 0.8-1.1)

| gate | dose | O0 real | O1 iid |
|---|---|---:|---:|
| W50 | S | **11.0** | 7.0 |
| W50 | SI | 7.4 | 9.1 |
| W50 | iid | 7.2 | 7.8 |
| W63 | S | **11.0** | 9.3 |
| W63 | SI | **13.0** | 7.8 |
| W63 | iid | 7.3 | 7.1 |
| W38 (w38-anatomy-2) | S / SI / iid | **18.8** / **10.1** / 8.9 | 9.0 / 9.2 / 8.1 (a) |

(a) W38's O1 was row-level iid N(0, 1) (no per-market SD, no relative step); not the same
construction as W50/W63's O1.

Bold: oversized (>= 10%). S 95% |t|: W50 2.44 (O0) / 2.16 (O1); W63 2.36 / 2.36. SI 95% |t| on
the real outcome: W50 2.25, W63 2.62. Signs balanced in every cell (largest one-sided share 6.8%,
W63 SI O0 t >= 2).

## Reading

- **W50**: the dose is near white (pooled acf1 -0.12, post hoc), so persistence plays no part.
  S and SI keep the same within-market spectrum and values (post hoc: same acf); S also keeps
  each market pair's real cross-correlation, both same-period and lead-lag, which SI drops. The
  mean pairwise correlation is pinned near -1/(M-1) by the demeaning and cannot show this
  difference. That difference moves the real-outcome rate from 7.4 to 11.0% (difference
  3.6 points, about 2.8 SE of an unpaired difference). The real relative equity returns of 21
  markets over 28 years carry common episodes that a dose with the real cross-market phase pattern
  can line up with; with 28 signal years and 1 DK lag the slow common score is not seen. The
  same mechanism as W38 (and W53 in panel-dk-size-1).
- **W63**: the dose is persistent (acf1 0.72, acf12 0.25 on the real dose; S and SI keep it).
  The real outcome (12-month overlapping relative bond excess returns, 7 markets) is oversized
  against both persistent dose columns: SI 13.0%, S 11.0% (the 2-point gap is within about 1.4 SE, so
  "SI >= S", not "SI > S"). The iid dose (no persistence) stays at 7.3%. The iid-outcome column
  keeps W63's 12-month overlap, and there S gives 9.3%: the overlap with 18 DK lags is part of the
  floor; the persistent real outcome adds a little on top. With only 7 markets and slow
  country-specific bond cycles, a plausible reading (not isolated here, see Next, DEEPER): a
  persistent dose meets persistent within-market outcome swings
  (a mild spurious-regression effect that DK by month cannot remove), shared timing or not.
- **For the S-null kill condition**: the S null (S x real outcome) catches the excess for W50
  by construction (95% |t| 2.44); for W63 an SI null would be stricter (95% |t| 2.62 against
  S's 2.36). This is one design and one
  outcome path; nothing is adopted here (follow-up below).

## Guess against result

Card guesses: S x O1 W50 8-10% (60%; **no**, 7.0%), W63 8-10% (55%; **yes**, 9.3%); W50 label
"like W38 (weak)" 40% (**label yes, qualifier no**: not weak); W63 "outcome-panel, not common
timing" 30% (**yes, with weak**); "(weak)" on both 65% (**no**: W63 only).

## Limits

- One real outcome path per gate; O1 is Gaussian with per-market SD (no fat tails, no common
  factor, no volatility clustering); the controls stay the real ones in O1 cells, so they do not
  track the synthetic outcome.
- MC SE about 1 point, the size of the effects read; the W63 label rests on SI x O0 13.0% clearly
  over 10.95% (about 3 SE over the line) and on S x O1 9.3% under 10% (0.7 SE): R1 is close.
- W63's SI > S gap (2.0 points) is not resolved by 1,000 draws.
- The post hoc dose diagnostics (acf, pairwise correlation) were chosen after seeing the table.
- The card's "like W38" calibration (W38 under the rule: S x O1 9.0%, SI x O0 10.1%) used
  w38-anatomy-2's row-level iid outcome, not this lane's O1 construction (footnote (a)).

## Rows in `tries.md`

Three `note` rows (W50, W63, the post hoc dose diagnostics), none a try of a strategy or gate;
nothing in `ledger/tries.jsonl` (no strategy).

## Next

1. **Do not redo**: W50's and W63's S / SI / iid doses against the real and an iid outcome
   (built with the gate's own outcome construction), 1,000 draws each (this lane).
2. **DEEPER (method)**: on W63's design, SI vs S on the real outcome with 5,000 draws, and an
   AR(1)-persistent iid-outcome column (per-market AR on the monthly returns, overlap kept), to
   see whether "persistent dose x persistent outcome" is the W63 source and whether an SI kill
   line (95% |t| 2.62) should sit beside S for persistent doses on few markets.
3. **WIDER**: the same swap for W39, W41 and W41n (panel-snull-2's other gates; all cached), to
   map which designs are "common timing" (W38, W50) and which are not (W63; persistence
   suspected, not isolated).
