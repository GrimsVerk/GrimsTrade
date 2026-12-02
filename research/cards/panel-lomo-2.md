# Card panel-lomo-2: do the same markets carry every BIS panel lean (W53, W56, W55)?

Lane `panel-lomo-2` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps
Lane queue 14(c), the follow-up named by w54-lomo-1). No strategy, no backtest, no gate, no new
verdict, no count change, no adoption decision. **Card written and pushed before any number of
this lane is computed.** (The gates' published records, quoted below, were read to write it.)

## Question

w54-lomo-1 (PR #280) found that W54 `corp-credit`'s leaning shifted band (k 24-37) rests on a
few markets, Hong Kong, Spain and Ireland, in decision quarters 2000-2024 (drop HK + ES + IE:
band median -3.07 to -1.39; FWL split HK 29%, ES 18%, IE 17%, JP 16%), outside the five
crisis-episode windows. Its rank rule could not fire (a band's rank among its own shifts is
scale-invariant). **Do the same markets carry the leaning bands of W53 `hh-credit` and W56
`house-value` (and W55 `house-price`)?** If yes, a "drop financial centres" shown cell for panel
gates would be the natural diagnostic (proposed, not adopted).

## Fixed here before any number

**Gates**, rebuilt from cached files with the existing loaders (imported, not edited). If a
gate does not reproduce its record (|diff| < 0.006 on t, median and SD; rank and rows exact),
that gate's cells are not run and the record says so.

| Gate | loader | markets | record: true t, shifted median, SD, rank of 41, rows | band B |
|---|---|---:|---|---|
| W53 `hh-credit` | `gatenull5.load_real` | 21 | -2.71, -0.91, 1.20, 1, 3,114 | k 27-33 (7 shifts, t_k <= -2) |
| W56 `house-value` | `houseval1` as `panelcycle1.load_gates` (P18, `Spec(d0=ROW_FIRST)`) | 18 (no AT, HK, SG) | -2.24, -1.21, 0.77, 11, 2,615 | k 32-41 (10 shifts, t_k <= -2.24) |
| W55 `house-price` (cheap extra) | `panelepisodes1.load_w55` | 21 | -1.37, -0.74, 0.55, 5, 2,500 | k 24-41 (18 shifts; none <= -2) |

Statistics per cell (the true fit and all 40 shifted fits recomputed on the kept rows, exactly
as `hhcredit1.fit`): rows, true b and t, -t rank of 41, full-family median and SD, **band
median t**, band mean t, number of band shifts with t_k <= -2.

**Reference points** per gate: B0 = base band median, M0 = base full-family median.

- **Primary t rule (W53, W56)**: a drop moves the band median at least half-way from B0 toward
  M0: B_drop - B0 >= 0.5 (M0 - B0). (W54's rule; the rank rule is dropped.)
- **Primary t rule (W55)**: half-way from B0 toward **0** (W55's band is not apart from its
  family: B0 and M0 are about 0.1 apart on the record, so half-way to M0 is no test).
- **Secondary "lean gone" rule (all gates, shown)**: half-way from B0 toward 0.

**Cells per gate**

1. Base (reproduction).
2. Leave one market out (each market of the gate's panel; the dose stays demeaned as on the
   record).
3. Leave one decade out by decision quarter d: 1978-1989, 1990-1999, 2000-2009, 2010-2024Q3.
4. Cumulative drops of the gate's own top single movers (by band-median move toward the
   primary reference), up to five markets.
5. **Named sets fixed from W54 now**: FC = the financial centres among W54's carriers,
   {HK, IE}; T3 = W54's trio {HK, ES, IE}. Each restricted to the gate's markets (W56 has no
   HK: FC = {IE}, T3 = {ES, IE}).
6. **k-market drop benchmark** (replaces the random-drop draws by the exact full enumeration,
   so no seed): every 1-, 2- and 3-market drop of the gate's panel (21 / 210 / 1,330 for
   21 markets; 18 / 153 / 816 for W56). Shown per size: band median 5/50/95%, the **share of
   drops that meet the primary t rule**, the share meeting the secondary rule, and for the named
   set of that size its band median and the share of same-size drops that move the band median
   at least as far toward the primary reference (its "percentile"; itself counted).
7. Exact FWL split of the band's summed slope (w54-lomo-1's method): shares by market, by decade
   of d, and the top ten market x decade cells.

## Reading rule (descriptive, fixed now)

Per gate G (W53 and W56 decide; W55 shown beside them):

- **"W54's markets carry G"**: dropping T3 (as restricted) meets the primary t rule **and** its
  percentile among same-size drops is <= 5%. One of the two: **"partly"**. Neither: **"no"**.
  The same reading for FC (size 2, or size 1 for W56) is shown beside it.
- **"One market carries G"**: some single drop meets the primary t rule. **"A few markets"**:
  no single drop does, but the gate's own cumulative drop meets it within 2-5 markets (number
  shown); read beside the benchmark: if more than 25% of all random 3-market drops meet the rule,
  the band is called **"fragile"** (any few markets remove it), and the named or cumulative set is
  not special. **"Spread"**: five cumulative drops do not meet it.
- Decades as w54-lomo-1: a decade drop meeting the primary rule is shown as "the band sits
  there"; FWL shares >= 50% are "the main contributor".
- **Answer to the question**: "yes, the same markets carry every BIS lean" only if W54's
  markets carry both W53 and W56 by the rule above. Then the lane **proposes** (does not adopt)
  a shown "drop HK, IE, ES" cell for panel gates, beside the existing "drop Japan 1990-98" cell.
  Otherwise: "no"; the lane names each gate's own carriers and proposes no fixed-market cell
  (it may describe the k-market benchmark as a general shown diagnostic, as a suggestion only).

None of this changes a verdict: W53 stays killed by R53, W54/W55/W56 stay failed. Counts
unchanged.

## Guess (before any number)

W54's trio carries W53 (30%) and W56 (25%; HK is not in its panel); both, so "yes": 15%. Most
likely W53's band is carried by different markets (Japan or the Nordics outside the episode
windows, or the euro periphery) and W56's by the euro periphery (IE, ES) plus others. One single
market carries a band: W53 35%, W56 35%. Bands sit in d 2000-2024 for all gates (50%).

## Data and code

No download (0 bytes). Cached inputs only, through `gatenull5`, `houseval1`, `panelepisodes1`,
`hhcredit1` (imported, not edited); w54-lomo-1's statistics re-implemented in
`research/lib/panellomo2.py` (not stacked on #280). Tests `tests/test_panellomo2.py` (offline:
the FWL split sums to the fitted slope, the half-way rule, named-set restriction). At most one
process. Results `research/results/panel-lomo-2.md`, record `research/panel-lomo-2.md`,
`tries.md` note rows, next-steps item 14 note.
