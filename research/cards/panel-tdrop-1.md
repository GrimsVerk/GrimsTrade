# Card panel-tdrop-1: how often do random 1/2/3-market drops halve a past panel gate's TRUE t?

Lane `panel-tdrop-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; the open
follow-up (i2) of panel-lomo-2, #285, next-steps item 14(i)). No strategy, no backtest, no gate,
no new verdict, no count change, no adoption decision. **Card written and pushed before any
number of this lane is computed.** (The gates' published records, quoted below, were read to
write it.)

## Question

panel-lomo-2 and w54-lomo-1 asked which markets carry the *placebo band* of W53-W56. Beside it
(post hoc) panel-lomo-2 saw that dropping a band carrier leaves the *true* t as strong or
stronger. Not asked so far: **on how few markets does each past panel gate's true t rest?** For
every past panel gate: how often do drops of 1, 2 and 3 markets halve the true t, and which
named markets do it? A robustness column, not a re-gate.

## Gates (fixed now)

Rebuilt from cached files with each gate's own loader and fit (imported, not edited). A gate is
**reproduced** when the full-sample true t is within 0.006 of the record and the row count is
exact; otherwise its cells are not run and the record says so.

| Gate | lib (loader, fit) | panel | markets | record: true t, rows |
|---|---|---|---:|---|
| W38 `consumption-cycle` | `jstgates1` (`gates`, `stat`) | JST annual 1904-1947 | 14 | -1.88, 355 |
| W39 `bank-capital-premium` | `jstgates1` | JST annual 1925-2020 | 16 | +0.17, 1,285 |
| W41 `cabinet-collapse` | `wide25` (`fit`) | French USD monthly 1976-2022 | 18 | -1.74, 9,300 |
| W41n (W41's negative side) | `w41neg1` (`fit`) | JST annual 1921-1959 | as built | -1.27, 305 |
| W50 `patent-surge` | `patentgate1` (`fit`) | French USD annual 1993-2020 | 20 | +0.39, 534 |
| W53 `hh-credit` | `gatenull5.load_real`, `hhcredit1.fit` | BIS/French quarterly | 21 | -2.71, 3,114 |
| W54 `corp-credit` | `gatenull5.load_w54`, `hhcredit1.fit` | same | 21 | -1.20, 3,077 |
| W55 `house-price` | `panelepisodes1.load_w55`, `hhcredit1.fit` | same | 21 | -1.37, 2,500 |
| W56 `house-value` | `houseval1` as `panelcycle1.load_gates` | same, IHPD | 18 | -2.24, 2,615 |
| W57 `deficit-premium` | `wide33` (`patentgate1.fit`) | French USD annual 1977-2023 | 21 | +1.91, 710 |
| W59 `income-growth` | `wide34` as `panelcycle1.load_gates` | IHPD quarterly | 18 | -0.23, 3,030 |
| W63 `inflation-memory` (xc) | `inflmemxc1` (`fit`) | 7-country bond panel, monthly 1991-2024 | 7 | -0.70, 2,461 |
| W64 `country-reversal` | `wide37` (`build`, `fit`) | JST annual 1884-1977 | 16 | -0.54, 1,056 |
| R53 (W53's replication, shown) | `hhcredit1_r53` (`fit`) | JST annual 1880-1977 | 13 | +0.73, 415 |

**Skipped, and why** (fixed now): W66 (wide-39, #291) is not merged when this card is written
(the brief: "if merged"); W40 `quake-drift` and W18 `elimination-mood` are daily event panels
on 25 index markets with 120-170k rows (an event-study design outside the brief's list; a
possible follow-up); W62 and W65 regress one equal-weight world series (no markets to drop);
W27-W37, W43-W49, W51, W58, W60, W61 and the replications R32, R36, R45 are single-series
designs. W41 and W50 are French-return panels, not JST (the brief grouped them with JST).

## Drop rule (as panel-lomo-2)

Dropping a market drops its **outcome rows only**: the dose (demeaned across the gate's markets
as on the record) and the other markets' relative outcomes (which still include the dropped
market in their benchmark) stay as built. The true fit is recomputed on the kept rows with the
gate's own fit function (its controls, dummies and Driscoll-Kraay lags).

## Statistics (fixed now)

- **Halving rule.** With s = sign(t_true), a drop **halves** the true t when
  s x t_drop <= |t_true| / 2: |t| falls to half or less, or t crosses zero (both in one
  inequality). A drop whose fit is undefined (fewer than 10 rows, or the dose column empty) is
  counted as "not computable", not as halving.
- **Enumeration.** Every 1-, 2- and 3-market drop of the gate's markets (exact, no seed: at most
  21 + 210 + 1,330 = 1,561 fits per gate). Fallback only if a gate's 3-drops would take more than
  15 minutes: a fixed-seed sample (seed 2861) of 300 triples, said on the results and the record.
- **Per size:** number of drops, share that halve, share that cross zero, t 5/50/95% and min/max
  (with the set), the halving singles and pairs by name (all, or the ten with the smallest
  s x t when more), and for triples each market's share of the halving triples it is in
  (base rate 3/n).
- **FWL split of the true b** (Frisch-Waugh-Lovell, full sample): the dose column residualised
  on every other column of the gate's own design; b = sum x~ y~ / sum x~^2 split exactly by
  market (shares sum to 100% of b). Shown: every market's share, the largest single share and
  the top-two share. Checked: the split's sum equals the gate's b (|diff| < 1e-8).
- **Summary line per gate:** "**true t rests on <= 2 markets**" if any single or pair drop
  halves it (named); otherwise "**not halved by any 1- or 2-market drop**; X% of 3-drops halve
  it". Gates with |t_true| < 1 carry the label "**weak t**" (halving then needs a move of less
  than 0.5 in t, so the line says little).

None of this changes a verdict: every gate keeps its record (W53 killed by R53; the others
failed). Counts unchanged. No method is adopted; a "k-market drop" column may be suggested.

## Guess (before any number)

- |t_true| >= 2 (W53, W56): no single drop halves (75%), no pair halves (55%); 3-drops halve
  under 5% (60%).
- |t_true| 1.2-1.9 (W38, W41, W41n, W54, W55, W57): at least one pair halves in most (4 of 6 or
  more: 60%); 3-drops halve 5-25%.
- Weak t (W39, W50, W59, W63, W64, R53): a single drop halves in all (70%); 3-drops halve
  20-50%.
- FWL: in most gates (8 of 14 or more, 55%) the top two markets carry more than half of b.

## Data and code

No download (0 bytes): cached files through the gates' own loaders. Code
`research/lib/paneltdrop1.py` (pushed before its first run), tests `tests/test_paneltdrop1.py`
(offline: the halving rule, the enumeration counts, the FWL split summing to the OLS slope).
One process. Results `research/results/panel-tdrop-1.md`, record `research/panel-tdrop-1.md`,
`tries.md` note rows, next-steps item 14 note.
