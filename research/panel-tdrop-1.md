# panel-tdrop-1: no 1/2/3-market drop halves W53's in-sample true t (no null; W53 stays dead by R53); 11 of the other 13 panel t's are halved by some single or pair drop

Lane `panel-tdrop-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps
item 14(i2), the follow-up named by panel-lomo-2, #285). No strategy, no backtest, no gate, no
new verdict, no count change, no adoption decision. Card:
[`cards/panel-tdrop-1.md`](cards/panel-tdrop-1.md) (pushed before any number, 5557c17). Code:
`research/lib/paneltdrop1.py` (pushed before the first run, 473ba66), tests
`tests/test_paneltdrop1.py` (4, offline: the halving rule, the enumeration counts, the FWL split
summing to the OLS slope, the summary line). Results:
[`results/panel-tdrop-1.md`](results/panel-tdrop-1.md) (the card's one run, 22:08 UTC). No
download (0 bytes): every gate rebuilt from cached files with its own loader and fit (imported,
not edited). **All 14 reproduce their records** (t within 0.006, rows exact).

**Question.** panel-lomo-2 and w54-lomo-1 asked which markets carry the *placebo bands* of
W53-W56. Here: on how few markets does each past panel gate's **true** t rest? For every past
panel gate, every 1-, 2- and 3-market drop (exact enumeration; no sample was needed, the whole
run took about one minute), the share that **halves** the true t (s x t_drop <= |t_true| / 2 with
s its sign: |t| to half or less, or a sign cross), the markets that do it, and the exact FWL split
of the true b by market.

## Answer in five lines

1. **W53's in-sample true t is not halved by any 1/2/3-market drop** (1,561 drops; it also has
   the largest |t|, 2.71; no null). The weakest three-market drop (FI + NZ + SG) leaves t -1.68
   (line -1.36); no market holds more than 21% of b (IE 21%, SG 20%, HK 15%, FI 14%). This
   neither explains nor softens its kill: W53 stays dead by R53 (JST annual, other years and
   markets).
2. **W56 (|t| 2.24) and W57 (|t| 1.91, wrong sign) are not halved by any single or pair drop**;
   3.1% and 0.5% of triples halve them (W56: FI, IT, NZ in most; W57: always with IE).
3. **Every other gate's true t "rests on <= 2 markets"** (card's line: some single or pair drop
   halves it). Among the middle t's, **only W54 is halved by one market** (Ireland: drop IE alone
   -0.52 against the line -0.60; IE in all 14 halving pairs; FWL 67%). In W38 and W55 one market
   is in all or most halving pairs (**SWE 8 of 8**, **NZ 6 of 7**), but neither halves alone (SWE
   alone -0.97 against the line -0.94, FWL 51%; NZ alone -0.85 against -0.685, FWL 39%). **W41**
   needs JPN + NZL together (the one halving pair; FWL 34% + 32%). **W41n**: FRA is in 3 of its 4
   halving pairs (with SWE, DEU or GBR; the fourth is GBR + SWE), but SWE has the larger FWL share
   (34% vs FRA 29%).
4. **The six weak t's (|t| < 1: W39, W50, W59, W63, W64, R53) are halved by drops of a single
   market in five** (not R53: its two halving pairs both drop the US) and by 20-42% of triples
   (R53 9%). Their FWL shares go far past 100% with offsetting signs (W39 NOR +209%, W50 AT +199%,
   W59 SE +175%): there is no slope to carry, so "rests on few markets" says little there (card:
   "weak t").
5. **The true slopes rest much less than the placebo bands on the bands' carriers**
   (panel-lomo-2): W53 band IE 54% vs true b IE 21% (still W53's largest true-b share); W55 band HK 96% vs true b HK **-20%**; W56 band NO + JP vs
   true b FI, NZ, IT (NO -9%, JP -4%). W54 is the exception: Ireland carries both (band 17%, true
   b 67%). The halving share falls steeply with |t_true| (3-drops: 0-3% at |t| >= 2.2, 0.5-12% at
   1.2-1.9, 20-42% below 1 except R53), as expected: the rule's absolute margin is |t_true| / 2.

Nothing here changes a verdict: W53 stays killed by R53; all the others stay failed; counts
unchanged.

## Summary table

| Gate | markets | true t | 1-drops halving | 2-drops halving | 3-drops halving | FWL top two (share of b) | summary (card's line) |
|---|---:|---:|---:|---:|---:|---|---|
| W53 `hh-credit` | 21 | -2.71 | 0 of 21 | 0 of 210 | 0 of 1,330 | IE 21%, SG 20% | not halved by any 1- or 2-drop; 0.0% of triples |
| W56 `house-value` | 18 | -2.24 | 0 of 18 | 0 of 153 | 25 of 816 (3.1%) | FI 28%, NZ 28% | not halved by any 1- or 2-drop; 3.1% |
| W57 `deficit-premium` | 21 | +1.91 | 0 of 21 | 0 of 210 | 6 of 1,330 (0.5%) | MY 33%, IE 24% | not halved by any 1- or 2-drop; 0.5% |
| W38 `consumption-cycle` | 14 | -1.88 | 0 of 14 | 8 of 91 (8.8%) | 44 of 364 (12.1%) | SWE 51%, NOR 29% | rests on <= 2 markets (SWE + any of 8) |
| W41 `cabinet-collapse` | 18 | -1.74 | 0 of 18 | 1 of 153 (0.7%) | 27 of 816 (3.3%) | JPN 34%, NZL 32% | rests on <= 2 markets (JPN + NZL) |
| W55 `house-price` | 21 | -1.37 | 0 of 21 | 7 of 210 (3.3%) | 112 of 1,330 (8.4%) | NZ 39%, SE 30% | rests on <= 2 markets (NZ + SE, ...) |
| W41n (W41's negative side) | 13 | -1.27 | 0 of 13 | 4 of 78 (5.1%) | 32 of 286 (11.2%) | SWE 34%, FRA 29% | rests on <= 2 markets (FRA + SWE, ...) |
| W54 `corp-credit` | 21 | -1.20 | 1 of 21 (IE) | 14 of 210 (6.7%) | 123 of 1,330 (9.2%) | IE 67%, SG 23% | rests on <= 2 markets (IE alone) |
| R53 (replication, shown) | 13 | +0.73 | 0 of 13 | 2 of 78 (2.6%) | 26 of 286 (9.1%) | USA 42%, ITA 26% | rests on <= 2 markets (USA + ITA or ESP); weak t |
| W63 `inflation-memory` (xc) | 7 | -0.70 | 1 of 7 (JP) | 7 of 21 | 14 of 35 (40%) | JP 66%, DE 47% | rests on <= 2 markets; weak t |
| W64 `country-reversal` | 16 | -0.54 | 1 of 16 (GBR) | 16 of 120 | 113 of 560 (20%) | GBR 57%, ESP 47% | rests on <= 2 markets; weak t |
| W50 `patent-surge` | 20 | +0.39 | 5 of 20 | 61 of 190 | 413 of 1,140 (36%) | AT 199%, IE 126% | rests on <= 2 markets; weak t |
| W59 `income-growth` | 18 | -0.23 | 4 of 18 | 57 of 153 | 339 of 816 (42%) | SE 175%, NZ 171% | rests on <= 2 markets; weak t |
| W39 `bank-capital-premium` | 16 | +0.17 | 4 of 16 | 41 of 120 | 209 of 560 (37%) | NOR 209%, NLD 148% | rests on <= 2 markets; weak t |

No drop's fit was undefined (all computable). Market codes are each lib's own (ISO2 on the
French/BIS panels, ISO3 on JST and W41).

## Post hoc: W66 (merged after the card)

W66 `inflation-uncertainty` (wide-39, #291) was merged into main during this lane, after the
card (which skipped it as unmerged) and after the card's run. Run afterwards with the same code
and rule (`paneltdrop1.py W66`, loader added post hoc; results
[`results/panel-tdrop-1-w66.md`](results/panel-tdrop-1-w66.md)); not part of the card's run.
Reproduced (t -1.59, 2,461 rows, 7 markets of W63's bond panel). Halved by 0 of 7 single drops,
3 of 21 pairs (CH + DE -0.55, DE + JP -0.75, DE + SE -0.77; Germany in all three; drop DE alone
-1.04 against the line -0.80) and 10 of 35 triples (28.6%); FWL DE 38%, CH 36%, SE 22%, CA -28%.
Line: **true t rests on <= 2 markets** (Germany with one other), like the other mid-t failures.

## Selected cells

| Gate | the drop nearest zero, by size (t) | the drop furthest from zero (t) |
|---|---|---|
| W53 | SG -2.36; SG + US -2.03; FI + NZ + SG -1.68 | DK + IE + JP -3.79 |
| W56 | IT -1.72; FI + NZ -1.15; FI + IT + NZ -0.45 | ES + IE + JP -4.69 |
| W57 | IE +1.41; IE + NZ +1.11; FI + IE + MY +0.68 | MY + NO + SG +2.72 |
| W38 | SWE -0.97; NOR + SWE -0.33; GBR + NOR + SWE +0.04 | ESP + ITA + USA -4.59 |
| W41 | JPN -1.17; JPN + NZL -0.69; GBR + JPN + NZL -0.34 | ESP + FIN + FRA -2.76 |
| W54 | IE -0.52; IE + SG -0.15; DK + IE + SG +0.18 | AT + ES + NO -1.72 |
| W55 | NZ -0.85; NZ + SE -0.43; IT + NZ + SE -0.06 | CA + JP + SG -3.08 |

Dropping a few markets moves the true t both ways by similar amounts: the furthest drops deepen
W53, W56 and W55 to -3.8 / -4.7 / -3.1 (as panel-lomo-2 saw for single band carriers). The drop
distribution is the spread of a slope estimated from about 13-21 unequal clusters, not a
one-sided fragility.

## Reading

- **W53**: its in-sample true t is not halved by any 1/2/3-market drop (it also has the largest
  |t|; no null). This neither explains nor softens its kill: W53 stays dead by R53 (JST annual,
  other years and markets).
- **The mid-t failures concentrate on few markets, different per gate**: only W54 is halved by
  one market (IE); in W38 and W55 one market is in all or most halving pairs (SWE 8 of 8, NZ 6 of
  7; neither halves alone); W41 needs JPN + NZL together; in W41n FRA is in 3 of 4 pairs (SWE has
  the larger FWL share). For W54, Ireland carries both the true slope (67%) and part of the
  placebo band (17%, w54-lomo-1); irish-dose-1 (#289, merged) found W54's Ireland share depends
  on the denominator (17% -> 13/10/19%; W53 not an artefact).
- **Whether "rests on <= 2 markets" is unusual is not measured here.** The card fixed no null;
  with |t| near 1.2-1.9 and 13-21 markets of unequal weight, a halving pair may be ordinary. A
  null (the same count for the gate's surrogate or shifted doses with matched |t|) is the obvious
  DEEPER follow-up (below).
- Method suggestion (not adopted; the lead decides): beside a panel gate's true t, show (a) the
  FWL market split of b and (b) the 1/2/3-market drop table of the true t with the card's
  halving rule. Cost: about one minute for all 14 gates on cached files.

## Guess against result

The card guessed: |t| >= 2 (W53, W56): no single halves (75%; **yes**), no pair halves (55%;
**yes**), triples under 5% (60%; **yes**: 0.0% and 3.1%). Middle t (W38, W41, W41n, W54, W55,
W57): a pair halves in 4 of 6 or more (60%; **yes**, 5 of 6, not W57); triples 5-25% (**4 of 6**;
W41 3.3%, W57 0.5%). Weak t: a single drop halves in all six (70%; **no**, 5 of 6: not R53);
triples 20-50% (**5 of 6**; R53 9.1%). FWL top two above half of b in 8 of 14 or more (55%;
**yes**, 13 of 14; not W53, 41%).

## Limits

- One drop rule (panel-lomo-2's): drops remove outcome rows only; the dose stays demeaned with
  the dropped market and the others' relative outcomes keep it in their benchmark. Rebuilding each
  panel without the market would be a different (also descriptive) cell.
- The halving rule scales with |t_true|: for weak t's it needs a move of less than 0.5 in t, so
  their "rests on <= 2 markets" lines say little (labelled "weak t").
- No null for the halving shares (see Reading); the shares describe these 14 fits, not a test.
- The DK t can be oversized on slow panel doses (panel-cycle-1, panel-dk-size-1 #284 open): the
  drop t's are read as relative moves of the same statistic, not as significance.
- FWL shares split b, not t; with offsetting markets (weak t's) single shares exceed 100%.
- Gates skipped (card): W66 (#291 not merged at card time; run post hoc, see above), W40 and W18 (daily event panels on
  25 index markets, 120-170k rows), W62 and W65 (one world series), and the single-series gates.
  W41 and W50 are French-return panels (the brief grouped them with JST).

## Size and data

No download (0 bytes). Run time about one minute for all 14 gates (exhaustive: 13,233 drops plus
14 bases); one process.

## Rows in `tries.md`

Fourteen `note` rows (one per gate, the card's run) and one post hoc row (W66), none counted as
a try of a strategy or a gate.

## Next

1. **Do not redo**: the exhaustive 1/2/3-market drop table of the true t and the FWL market
   split of the true b on W38, W39, W41, W41n, W50, W53-W57, W59, W63, W64 and R53 (this lane).
2. **DEEPER**: a null for "rests on <= 2 markets" (the share of a gate's own shifted-dose or
   surrogate fits with |t| near |t_true| that some pair drop halves): being built by lane
   lomo-null-1; do not start it twice.
3. **WIDER**: the same table, with a fixed-seed triple sample, on the daily event panels W40 and
   W18 (25 markets).
