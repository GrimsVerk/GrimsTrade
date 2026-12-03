# Card si-swap-2: the outcome swap (S / SI / iid dose x real / iid outcome) for W39, W41 and W41n, and is SI > S on the real outcome common?

Lane `si-swap-2` (2026-12-03, UTC; WIDER methods lane, **descriptive only**; next-steps
follow-ups "WIDER (outcome-swap-1): the same S / SI / iid x real / iid outcome swap for W39, W41,
W41n (cached)" and "WIDER (w63-si-1): S vs SI on the real outcome for W39, W41, W41n; card a
max(S, SI) kill line only if SI > S turns out to be common"). No strategy, no backtest, no gate,
no re-scoring, no verdict change, no count change, no adoption decision. **W39, W41 and W41n stay
failed.** **Card written and pushed before any number of this lane is computed.** (Read to write
it: the records of outcome-swap-1, w63-si-1, panel-snull-2, w38-anatomy-2; `panelsnull2.load_gate`
and the row / fit code of `jstgates1`, `wide25`, `w41neg1`. No null draw has been run.)

## Question

Under panel-snull-2's shared-phase (S) null of their own doses, W39 (`bank-capital-premium`, JST
annual, 16 countries, 1,285 rows, not demeaned), W41 (`cabinet-collapse`, monthly French
international markets, 9,300 rows) and W41n (`cabinet-drift`, JST annual, 305 rows) gave
P(|t| >= 2) 6.1%, 5.0% and 8.9%: near nominal, no S excess. outcome-swap-1 (#321) mapped W38 and
W50 as "common timing" designs and W63 as one where shared timing does not matter (SI >= S on
the real outcome; w63-si-1 (#328): SI 12.4 > S 10.5% with 5,000 draws). (1) Where do W39, W41,
W41n fall under outcome-swap-1's rule? (2) Is SI stricter than S on the real outcome in these
designs too, i.e. is "SI > S" common across the six panel gates (W38, W50, W63 known; these
three new)?

## Data and code

Cached files only (no download): each gate rebuilt with `panelsnull2.load_gate` (imported, its own
rows, dose, controls, dummies, DK lags, fit). New code `research/lib/siswap2.py` (imports
`panelsnull2`, `paneldksize1`, `outcomeswap1`, `jstgates1`, `wide25`, `w41neg1`; the only new
piece of fit code is a W41n fit with the outcome taken from a separate panel, checked to equal
`w41neg1.fit` on the real panel), offline tests `tests/test_siswap2.py` for the pure helpers. Run
with `python -I`.

## Cells (per gate; 2,000 draws per cell; draw j of each dose column meets O1 draw j)

Dose columns, on the gate's dose grid, **not demeaned** (all three gates' doses are not demeaned
by period, so S, SI and iid follow the gate as panel-snull-2's S did; outcome-swap-1's W50/W63
were demeaned):

- **S**: panel-snull-2's S stream regenerated exactly (`paneldksize1.shared_phase`, rng
  `[1442, gate index, 1]`, batches of 25), continued to 2,000 draws. Check before any other
  cell: draws 1-1,000 on the real outcome give panel-snull-2's stored t's
  (`panel-snull-2/<gate>-S.npz`) to 1e-12 and its rate (6.1 / 5.0 / 8.9%). If not, no cell for
  that gate.
- **SI**: the same generator with `shared=False`, rng `[5064, gate index, 1]`.
- **iid**: iid N(0, 1) at every defined cell of the dose grid (not demeaned), rng
  `[5064, gate index, 4]`.

Outcome (controls stay the real ones in every cell):

- **O0 real**: the gate's own rows.
- **O1 iid**: iid normal values per market with the market's real SD, on its real defined
  periods, passed through the gate's own outcome construction (outcome-swap-1's O1):
  - W39: the annual log excess return (`jstgates1.excess`), SD over the years the gate does not
    drop (`jstgates1.dropped` false: no war, closure, hyperinflation or interpolated years; a
    hyperinflation year would otherwise set the SD); no relative step (the gate has none); the
    outcome is the value at t + 1 (`jstgates1.stat(..., out_y=O1)`, controls from the real
    panel).
  - W41: monthly simple returns of all markets of the gate's file (`wide25.load_rets(0)`), iid
    normal log returns with each market's real log-return SD, then `wide25.excess` (minus the
    other markets' mean) and the window sum m+1..m+h (as W50 in outcome-swap-1).
  - W41n: the annual log excess with the gate's dropped years removed, iid normal with each
    country's real SD, then `w41neg1.demean` (minus the cross-country mean) as the outcome at
    t + 1; the controls d(t), d(t-2..t) stay the real demeaned panel's.
  Check before any cell: the construction applied to the real panel gives the rows' outcome
  (max abs difference <= 1e-9) and the rows are unchanged.

Six cells per gate: {S, SI, iid} x {O0, O1}. Reported per cell: P(|t| >= 2) in % (MC SE),
P(t <= -2) / P(t >= 2), SD of t, 95% |t|.

## Reading rule (fixed now)

**(1) outcome-swap-1's rule, reused verbatim** (`outcomeswap1.label`, `outcomeswap1.weak`):
line 10%; "clearly over" 10.95% (kept as carded for 1,000 draws, so slightly stricter than one
MC SE with 2,000). R1: S x O1 >= 10% -> "dose driven"; else R2: SI x O0 >= 10.95% ->
"outcome-panel driven, not common timing"; else "outcome-panel x common-timing driven, like
W38"; "(weak)" when S x O0 minus S x O1 is less than 2 SE of the difference (n = 2,000 per cell).

Mapping to the lane's three labels:

- **'common timing'**: "like W38" without "(weak)".
- **'not common timing'**: "outcome-panel driven, not common timing" without "(weak)", or "dose
  driven" (the excess does not need the real outcome's timing).
- **'unresolved'**: any label with "(weak)", and always when S x O0 is under the 10% line
  (no S excess to attribute; expected here from panel-snull-2's 6.1 / 5.0 / 8.9%).

**(2) SI > S on the real outcome, per design**: SI x O0 minus S x O0 > 2 SE of the difference
(2 x sqrt(SE_SI^2 + SE_S^2), unpaired MC SE) -> "SI > S"; minus S x O0 below -2 SE -> "S > SI";
else "SI = S". The 95% |t| of each is shown (with a bootstrap SE of the difference, 1,000
resamples), not read. Known: W38 S > SI (18.8 vs 10.1%, w38-anatomy-2), W50 S > SI (11.0 vs
7.4%, outcome-swap-1), W63 SI > S (w63-si-1, fresh draws 12.2 vs 10.4%).

**Tally rule**: "SI > S is common" if "SI > S" holds in at least 3 of the 6 designs (W38, W50,
W63 and the three here), i.e. in at least 2 of W39, W41, W41n. Only then does this lane propose
(not adopt) a follow-up card for a "max(S, SI) 95% |t| on the gate's own outcome" kill line;
otherwise none is proposed and the S-null kill condition stays as adopted.

Floor, shown not read: iid x O1.

## Guesses (before any number)

- S x O0 reproduces 6.1 / 5.0 / 8.9% (draws 1-1,000): 95%.
- Labels: 'unresolved' (no S excess) for all three: 80%.
- S x O1: 5-9% in all three (65%).
- SI > S: in none of the three (55%), in one (30%), in two or more (15%). So "SI > S common":
  15%.

## Limits (known now)

- One real outcome path per gate; O1 is Gaussian with per-market SD (no fat tails, no common
  factor, no volatility clustering).
- With no S excess in these designs the outcome-swap-1 label cannot attribute an excess; the
  informative parts are the SI vs S comparison and the O1 column (is the dose's design oversized
  on a structureless outcome).
- MC SE about 0.5-0.7 points with 2,000 draws.

## Rows in `tries.md`

One `note` row per gate (not a try of a strategy or gate) plus one for the tally; nothing in
`ledger/tries.jsonl` (no strategy).
