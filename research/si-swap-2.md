# si-swap-2: W39, W41 and W41n have no S excess to attribute ('unresolved' all three); SI = S on the real outcome in all three, so SI > S holds in 1 of 6 panel designs (W63 only): not common, no max(S, SI) kill line proposed

Lane `si-swap-2` (2026-12-03, UTC; WIDER methods lane, **descriptive only**; next-steps
follow-ups "WIDER (outcome-swap-1): the same S / SI / iid x real / iid outcome swap for W39, W41,
W41n" and "WIDER (w63-si-1): S vs SI on the real outcome for W39, W41, W41n"). No strategy, no
backtest, no gate, no re-scoring, no verdict change, no count change, no adoption decision.
**W39, W41 and W41n stay failed.** Card: [`cards/si-swap-2.md`](cards/si-swap-2.md) (pushed
before any number, ee47bb8). Code: `research/lib/siswap2.py` (pushed before the first run,
a90a11c; imports `panelsnull2`, `paneldksize1`, `outcomeswap1`, `jstgates1`, `wide25`,
`w41neg1`, `gatepower`; the one new fit is W41n's with the outcome taken from a separate panel,
equal to `w41neg1.fit` on the real panel), offline tests `tests/test_siswap2.py` (5). Results:
[`results/si-swap-2.md`](results/si-swap-2.md) (the card's one run, 08:27-08:29 UTC, 2 minutes
on two cores). No download (0 bytes), 2,000 draws per cell.

**Reproduction.** Draws 1-1,000 of the regenerated S stream give panel-snull-2's stored t's
exactly (equal to 1e-12; 6.1 / 5.0 / 8.9%); the outcome construction on the real panel gives the
rows' outcome (W41 max abs difference 6e-17) or the gate's t exactly (W39, W41n: 0). All checks
passed before any cell was read.

## Answer in four lines

1. **No S excess in any of the three**: S x real outcome 5.1% (W39), 4.5% (W41), 9.2% (W41n),
   with 2,000 draws. By the card's mapping all three are **'unresolved'** (outcome-swap-1's rule
   gives "like W38 (weak)" for W39 and W41 and "dose driven (weak)" for W41n, but there is no
   excess for the label to explain).
2. **SI = S on the real outcome in all three** (SI 5.1 / 5.0 / 10.8% vs S 5.1 / 4.5 / 9.2%;
   95% |t| SI 2.00 / 2.00 / 2.47 vs S 2.00 / 1.97 / 2.41). W41n's +1.6 points is SI's side, as
   W63, but inside 2 SE (1.9).
3. **Tally: 'SI > S' in 1 of 6 designs** (W63; W38 and W50 S > SI; W39, W41, W41n SI = S):
   **not common** by the card's rule (>= 3 of 6). **No max(S, SI) kill line is proposed**; the
   S-null kill condition stays as adopted. In 5 of 6 designs S is at least as strict as SI.
4. **W41n's design is oversized by itself**: every cell 7.8-11.0% (iid dose x iid outcome 7.8%,
   S x iid outcome 11.0%), 95% |t| 2.21-2.47: 305 rows on about 31 annual periods with DK 2 lags,
   the small-T DK floor (as dk-smallt-1's W38). The real outcome adds nothing on top of it. W39
   and W41 sit at 4.5-7.2% in every cell (95% |t| 1.96-2.18): near nominal whatever the dose or
   outcome.

## Table (P(|t| >= 2) in %, 2,000 draws, MC SE 0.5-0.7)

| gate | dose | O0 real | O1 iid |
|---|---|---:|---:|
| W39 | S | 5.1 | 7.2 |
| W39 | SI | 5.1 | 6.1 |
| W39 | iid | 6.2 | 5.8 |
| W41 | S | 4.5 | 4.7 |
| W41 | SI | 5.0 | 5.8 |
| W41 | iid | 5.5 | 5.1 |
| W41n | S | 9.2 | **11.0** |
| W41n | SI | **10.8** | 8.5 |
| W41n | iid | 9.3 | 7.8 |

Signs balanced in every cell (largest one-sided share 5.6%, W41n SI x O0 t <= -2). Full table
(sign shares, SD of t, 95% |t|) in the results file.

## The six panel designs so far (real outcome, S vs SI)

| design | S x O0 | SI x O0 | SI vs S | outcome-swap label (lane's mapping) | source |
|---|---:|---:|---|---|---|
| W38 | 18.8 | 10.1 | S > SI | common timing | w38-anatomy-2 |
| W50 | 11.0 | 7.4 | S > SI | common timing | outcome-swap-1 |
| W63 | 10.4 | 12.2 | SI > S | not common timing (weak: unresolved) | w63-si-1 (fresh draws) |
| W39 | 5.1 | 5.1 | SI = S | unresolved (no excess) | this lane |
| W41 | 4.5 | 5.0 | SI = S | unresolved (no excess) | this lane |
| W41n | 9.2 | 10.8 | SI = S | unresolved (no excess) | this lane |

## Reading

- **The outcome swap has nothing to explain here.** outcome-swap-1's rule was written to
  attribute an S excess on the real outcome; W39, W41 and W41n have none (panel-snull-2 already
  found 6.1 / 5.0 / 8.9%, and 2,000 draws keep them under the line). The card set 'unresolved'
  for this case before any number; the rule's raw labels ("like W38 (weak)", "dose driven
  (weak)") are shown but not read.
- **W39 and W41**: no cell moves. The slow JST bank-leverage dose (W39) and the event-month
  cabinet dose (W41), with shared or independent phases or replaced by iid noise, give 4.5-7.2%
  on the real and the iid outcome. These designs (16 countries over about 95 years; 9,300
  market-months with DK 6 lags) are near nominal; the real outcome's common episodes do not
  line up with these doses' timing.
- **W41n**: the design's own DK floor is high (iid x iid 7.8%), and S on an iid outcome reaches
  11.0%: the dose's persistence with about 31 annual periods and DK 2 lags oversizes a little by
  itself, whatever the outcome; the real outcome does not add (S x O0 9.2%). SI's 10.8% on the
  real outcome is the same side as W63's SI premium but not resolved (2 SE 1.9 points); the
  95% |t| difference (+0.06, bootstrap SE 0.08) is nil. W41n's true t (-1.27) is far inside any
  of these nulls' 95% |t|.
- **For the S-null kill condition**: an SI null would be the stricter one only on W63's design
  (w63-si-1), and there the premium belongs to the one real outcome path. With SI > S in 1 of 6
  designs, a "max(S, SI)" kill line is not warranted by the card's rule; nothing is proposed.

## Guess against result

Card guesses: S x O0 reproduces (95%; **yes**); 'unresolved' for all three (80%; **yes**); S x O1
5-9% in all three (65%; **no**: W41 4.7%, W41n 11.0%); SI > S in none of the three (55%; **yes**),
so "SI > S common" 15% (**no**, as guessed most likely).

## Limits

- One real outcome path per gate; O1 is Gaussian with per-market SD (no fat tails, no common
  factor, no volatility clustering); controls stay real in O1 cells.
- The SI vs S rule uses the unpaired MC SE (S and SI are separate draw streams); W41n's 1.6-point
  gap is not resolved by 2,000 draws.
- The W63 entry of the tally uses w63-si-1's fresh draws (4,000 each); W38 and W50 use 1,000.
- The "clearly over" threshold 10.95% was kept from outcome-swap-1 (1,000 draws); with 2,000
  draws it is a little stricter than one MC SE (it decides nothing here: SI x O0 is 10.8% for
  W41n, which the 'no excess' rule makes unresolved anyway).
- W39's O1 per-country SD uses the years the gate does not drop (carded: a hyperinflation year
  would set it); a choice, not tested both ways.

## Rows in `tries.md`

Four `note` rows (W39, W41, W41n, the tally), none a try of a strategy or gate; nothing in
`ledger/tries.jsonl` (no strategy). Counts unchanged.

## Next

1. **Do not redo**: W39's, W41's and W41n's S / SI / iid doses against the real and an iid
   outcome (gate's own outcome construction), 2,000 draws each (this lane); the 'SI > S common?'
   tally over the six older panel gates (1 of 6).
2. **WIDER (method)**: SI vs S on the real outcome for panel-dk-size-1's designs (W53-W57, W59)
   and the panel gates carded after #284 under the adopted S-null kill condition (cached), to see
   whether SI > S appears where the S kill line actually binds; only if it does in at least a
   third of them, card a max(S, SI) line.
3. **DEEPER (method, low priority; W41n is dead)**: W41n's small-T floor (iid x iid 7.8%, S x
   iid 11.0%) with fixed-b DK critical values (nw-fixedb-1's tool), to see whether its 95% |t|
   2.4 comes down to about 2 on this 31-period annual design.
