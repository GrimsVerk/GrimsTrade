# panel-snull-2: under the shared-phase (S) null of their own doses, the older panel gates' DK t is oversized for W38 (18.8%), W50 and W63 (11.0%, just), near nominal for W39, W41, W41n; by the card's dose-side rule five of six keep their size; W38's 7.1% (an upper bound, three conditions left out) is over the line, 4.6% post hoc with its full rule

Lane `panel-snull-2` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps
14(g2)). No strategy, no backtest, no gate, no verdict change, no count change, no adoption
decision. Card: [`cards/panel-snull-2.md`](cards/panel-snull-2.md) (pushed before any number,
a5a6447). Code: `research/lib/panelsnull2.py` (pushed before the first run, ddfa52e; imports
`paneldksize1.shared_phase`, `rule_rates`, `pooled_acf`, `lomonull1.load_gate` for W38 and the
records from `paneltdrop1.load_gate`), offline tests `tests/test_panelsnull2.py` (5). Results:
[`results/panel-snull-2-real.md`](results/panel-snull-2-real.md) (reproduction, before any
null), [`results/panel-snull-2.md`](results/panel-snull-2.md) (the card's cells),
[`results/panel-snull-2-posthoc.md`](results/panel-snull-2-posthoc.md) (post hoc, W38's full
rule). No download (0 bytes); per-draw arrays 1.9 MB in the local cache (`panel-snull-2/`).
Run time about 6 minutes on one core.

**Not re-scored.** `docs/DECISIONS.md` (2026-12-02) adopted the S-null percentile and the S-null
95% |t| kill condition only for panel gates carded after #284 merged. All six gates here were
carded before: **none is re-scored**, their verdicts stand as written. None of them passed, so
the kill-only condition could not have changed any of them in any case; the "above S 95%?"
column below is for the record only.

**Question.** panel-dk-size-1 (#284) found the DK t of W53-W57 and W59 past |2| in 6-35% of S
draws and the full rule passing falsely about 10% of the time for W53 and W56. Do the older panel
gates, with other designs, behave the same? Per gate, 1,000 S draws of its own dose (each
market's values kept, one random Fourier phase per frequency common to all markets; demeaned by
period only where the gate's dose is, W50 and W63), the gate's own fit at k = 0 and at its own
shifts, and for W50 its gating IAAFT family on each null dose.

**Reproduction.** All six rebuilds reproduce their records before any null: t -1.8753 / +0.1734
/ -1.7372 / -1.2730 / +0.3923 / -0.6975 and rows 355 / 1,285 / 9,300 / 305 / 534 / 2,461 (W38,
W39, W41, W41n, W50, W63), with the recorded shifted ranks (3 of 21, 19 of 41, 41 of 41, 5 of
21, 4 of 13, 24 of 41) and W50's surrogate rank (12 of 41). No gate stopped.

## Answer in five lines

1. **The DK t is oversized for W38 (18.8% of S draws past |2|, at the "badly" line), and just
   for W50 and W63 (11.0% each, one SE over the 10% line);** near nominal for W39 (6.1%), W41
   (5.0%) and W41n (8.9%). The S null's 95% |t| is 2.88 (W38), 2.08, 2.00, 2.50, 2.44 and 2.36.
   The excess is far smaller than for #284's slow BIS doses (17-35%), except W38.
2. **By the card's dose-side rule five of six keep their size; W38's 7.1% (an upper bound,
   three conditions left out) is over the line, 4.6% post hoc with its full rule.** The card's
   rule (t + shifted rank, plus W50's gating IAAFT rank) passes falsely on the predicted side in
   7.1% (W38), 3.4, 2.4, 3.9, 3.2 and 4.2% (line 5.9%). Post hoc, W38 with its three left-out
   conditions (both halves b < 0, no-suspect years b < 0, returns-side bootstrap p <= 0.05) gives
   4.6% (SE 0.7). W39's and W41n's rates are upper bounds too, already under the line.
3. **The true t's S percentiles:** W38 9.8, W39 58.6, W41 3.4, W41n 12.7, W50 59.4, W63 30.3
   (share of S t below the true t). Only W38 (predicted b < 0) sits on its predicted side near
   the tail; its |t| 1.88 is below the S 95% (2.88). W41 (3.4) and W63 (30.3) lean to the side
   opposite their prediction (b > 0); W39 and W50 sit near the middle.
4. **No leak.** The pooled correlation of each S dose with the real dose has median -0.02 to
   +0.04, largest +0.06 (W41) to +0.67 (W39); no draw reaches 0.95. Partial alignment by chance
   exists (correlation SD 0.12-0.22 across draws, W41 near 0), but excluding draws with |corr| >
   0.3 changes the rates by at most 0.4 points (reviewer's check).
5. **Cross-check:** W63's S percentile 30.3 and P(|t| >= 2) 11.0% agree with chf-drop-1's 28.1
   and 10.2% (another seed) within Monte Carlo error.

## The per-gate table

| Gate | design | true t | P(abs t >= 2) in S (SE) | S 95% abs t | true t pct in S | rule, predicted side (SE) | rule vs 5.9% | reading (card) |
|---|---|---:|---:|---:|---:|---|---|---|
| W38 `consumption-cycle` | JST annual, 14 countries, DK 2, z-scored dose | -1.88 | **18.8** (1.2) | 2.88 | 9.8 | **7.1** (0.8), upper bound; 4.6 with all conditions (post hoc) | over (card); under post hoc | oversized (at the "badly" line) |
| W39 `bank-capital-premium` | JST annual, 16 countries, DK 2, crisis control | +0.17 | 6.1 (0.8) | 2.08 | 58.6 | 3.4 (0.6), upper bound | under | near nominal |
| W41 `cabinet-collapse` | monthly binary event dose, 18 markets, DK 6 | -1.74 | 5.0 (0.7) | 2.00 | 3.4 | 2.4 (0.5) | under | near nominal |
| W41n `cabinet-drift` | annual binary event dose, 13 countries, DK 2 | -1.27 | 8.9 (0.9) | 2.50 | 12.7 | 3.9 (0.6), upper bound | under | near nominal |
| W50 `patent-surge` | 28 annual cross-sections, 20 markets, DK 1 | +0.39 | **11.0** (1.0) | 2.44 | 59.4 | 3.2 (0.6) | under | oversized (just) |
| W63 `inflation-memory` | monthly, 7 countries, DK 18 | -0.70 | **11.0** (1.0) | 2.36 | 30.3 | 4.2 (0.6) | under | oversized (just) |

Predicted sides: b < 0 for W38, W39, W41n; b > 0 for W41, W50, W63. Mirror-side rule: 8.0, 2.3,
2.1, 4.6, 3.1, 4.9%. t-only / t + shifted on the predicted side: W38 8.7 / 7.1, W39 3.5 / 3.4,
W41 2.5 / 2.4, W41n 4.1 / 3.9, W50 6.1 / 3.6, W63 5.4 / 4.2. Mean t within +-0.07 of 0 for
all six; SD of t 1.48, 1.06, 1.01, 1.22, 1.25, 1.25. Monte Carlo SE of a 5% rate 0.7 points, of
10% 0.9, of 20% 1.3.

## Reading

- **W38 is the one older gate whose DK t is oversized like #284's slow doses** (SD 1.48, the
  same as its own shared-phase family's 1.49, shown in jst-gates-1). Its dose (Hamilton
  consumption cycle, 14 countries, 1904-1947 rows) is less persistent (pooled acf1 0.50) than
  the BIS doses, but the panel is short (30 outcome years, 2 DK lags) and spans two world wars and
  the Depression, shared episodes of the kind #284 named. Its shifted calendars remove little of
  the excess (t-only 8.7%, t + shifted 7.1%); the conditions that do the work are the
  sub-period signs and the returns-side bootstrap (post hoc 4.6%).
- **W50 and W63 are oversized only just** (11.0%, one SE over the line), W63 with 18 DK lags on
  7 countries and a monthly dose of acf1 0.72, W50 on 28 short annual cross-sections whose
  outcomes co-move (its gate-null row already showed wide shifted and IAAFT families). Their
  rules hold (3.2%, 4.2%).
- **The binary event doses (W41, W41n) and W39 are near nominal.** W41's monthly event dose has
  no persistence (acf1 0.01): S moves the events of all markets together, but 171 scattered event
  months give no slow common score. W39's leverage dose is slow (acf1 0.88) yet its S t is near
  nominal (6.1%): over 1925-2020 with a crisis control, slow dose and outcome episodes did not
  line up as for #284's doses; this is a reading, not tested.
- So the size problem #284 found is **not general to the panel gates**: it is large for slow
  doses on the 21-market relative-return panel (W53, W56), present for W38's short war-time
  panel, small or absent here otherwise. The adopted convention (S percentile and S 95% |t|
  kill condition for new gates) is cheap on these designs (seconds to 3.5 minutes per gate).

## Guess against result

The card guessed: W39 and W63 oversized (10-20%), W38, W41, W41n, W50 near nominal (50%):
**half right** (W63 11.0% and W41, W41n near nominal right; W39 6.1% wrong; W38 18.8% and W50
11.0% wrong). "The rule keeps its size in all six" (70%): **wrong by the card's letter** (W38
7.1%, an upper bound), right for W38's full rule post hoc (4.6%). W63 agreeing with chf-drop-1
(85%): **right** (30.3 vs 28.1; 11.0 vs 10.2%).

## Limits

- One null (S) only; #284's contrasts (calendar-year permutation, independent phases, feedback)
  were not run on these gates. S is a stationary Gaussian-phase resampling read off a zero-filled
  grid; for binary doses the rank-remap keeps each market's event count, but the null's event
  clustering is whatever the phase-randomised series' top values give.
- The card's "rule" leaves out W38's, W39's and W41n's returns-side and sub-sample conditions
  (upper bounds). Only W38's were added, post hoc, because it was the only gate over the line;
  W39's and W41n's are already under it.
- W63's IAAFT family and W41's random-month family were shown only in their gates, so they are
  not in the rule; W50's IAAFT family runs to convergence, as in the gate.
- Per-gate SEs are Monte Carlo SEs of 1,000 draws; each gate has one real outcome path.

## Rows in `tries.md`

Two `note` rows (the card's cells for six gates; the post hoc W38 full rule), none counted as a
try of a strategy or gate.

## Next

1. **Do not redo:** the S null (1,000 draws, own dose, own fit, own shifts, W50's IAAFT family)
   for W38, W39, W41, W41n, W50, W63 (this lane); W53-W57, W59 (#284).
2. **DEEPER:** why W38 is oversized: its S null against synthetic outcomes (iid, AR(1),
   common-factor) as #284's post hoc did for W53, and a "without 1914-1920 and 1939-1946"
   cell, to tell the short war-time panel from the dose.
3. **WIDER:** the S null on W64 (`country-reversal`, JST 1880-1977, calendar-year permutation
   gate) and on the replications R53 and others with a panel DK t, which this card left out.
