# held-rows-p8look-1: W97's P8 copies are BEA's current vintage at a finer precision (the interactive table rounds to 0.1 billion); W102's investment copy is the same, but its government capital stock is stale in 2021-2024 (consistent with the Fixed Assets release before the 2026 update). Neither gap is aggregation or scale

**Verdict, plainly:**
- **W97 `shelter-share`: rounding, not stale.** Both P8 copies (PCE housing, annual, and total
  PCE, annual) carry three decimals in billions of dollars (to the million); BEA's interactive
  table (bea-fetch-1's cache, NIPA 2.4.5, revised 2026-11-25) carries one (to 0.1 billion). On all
  80 years that feed the gate's 944 rows (1945-2024), and on all 97 years of the copies
  (1929-2025), the copy rounded to one decimal **equals** BEA's value. Every point differs, every
  difference is at most half of BEA's 0.1 unit (largest 0.05 billion). The largest gap in the ln
  housing share, 0.0031 (year 1946, where housing is small), is the largest dose gap
  held-rows-rebuild-3 found (0.0031). Ratio copy / BEA has median 1.00 and no constant offset:
  no scale or aggregation. The 2026 annual update revised recent years by far more than 0.05
  billion `[memory]`, so a pre-update copy would not round to today's table: the copy is the
  gate's own vintage, the 2026-11-25 release, at finer precision.
- **W102 `public-capital`: rounding on investment, stale on the stock.**
  - Government gross investment, quarterly: the same as W97. Three decimals in the copy, one in
    BEA (NIPA 3.9.5 line 3); all 139 quarters feeding the gate (1955Q4-2024Q4) round to BEA's
    value (318 of 319 over the whole copy; the one other sits exactly on a 0.05 tie, outside the
    gate's sample). Copy runs to 2026Q3: the 2026-11-25 vintage.
  - Government net capital stock, yearend (Fixed Assets 7.1 line 1): the copy is in whole
    millions, BEA in billions with one decimal. **1925-2020: every year rounds to BEA's value
    (96 of 96). 2021-2024: all four years differ beyond rounding**, by up to 1.57% (relative);
    three of them (2021-2023) feed the gate's rows. The copy ends at data year 2024, which is
    where the Fixed Assets release of **2025-09-26** ended (bea-histdatacore-1 section 6); BEA's
    2026-09-30 update (what the interactive table shows) added 2025 and revised recent years. A
    revised block of the latest years with everything earlier equal up to rounding is the card's
    "stale" pattern. ln(1 / (1 - 0.0157)) = 0.0158 is the largest dose gap held-rows-rebuild-3
    found (0.016), so the stale stock carries W102's largest gaps; rounding of both inputs
    carries the rest (the dose differs on every row).
  - Not aggregation, not scale: the copy matches line 1 of each table better than any other line
    (best-line check), and the copy / BEA ratio of the stock has median 1.00 once BEA's billions
    are x 1,000 (the unit change held-rows-rebuild-3 already applied).
- **Is a cure lane now possible?** Only with BEA values **to the million**. The interactive tables
  round to 0.1 billion, so no copy on disk can reach the 1e-10 bar (W48's rounding-level miss,
  8.6e-10 on the dose, already gave a 1.28e-10 t gap). A cure needs, for W97, the 2026-11-25
  NIPA section 2 at million precision; for W102, the 2026-11-25 NIPA section 3 at million
  precision and the 2025-09-26 Fixed Assets section 7 in millions. Three files of #592's deferred
  list fit (section "What a cure lane needs"), all robots-closed (Tier 2: a CoS browser item).
  Whether the archive's xlsx files carry values to the million is not known: if they show 0.1
  billion like the interactive table, they cannot cure either row.
- **Nothing computed beyond the inputs.** No gate statistic, no fit, no t, no rank. Nothing cured;
  mechanisms, gates and bar unchanged. The cure bar (t gap < 1e-10) is unchanged. W48 was not
  looked at (stays not cured by the lead's ruling).

Diagnosis lane `held-rows-p8look-1`, lead 4, 2026-12-15 (UTC, about 15:15-15:50). Brief:
held-rows-rebuild-3's WIDER item ("flagged P8 look"), put first by bea-histdatacore-1 (#592,
sections 5-6). Card [`cards/held-rows-p8look-1.md`](cards/held-rows-p8look-1.md), pushed before
any P8 value was read (f206c43c). Code: `research/lib/heldp8look1.py`; offline tests
`tests/test_heldp8look1.py` (made-up numbers). Statistics: `results/held-rows-p8look-1.json`.

**P8 rule.** Three flagged runs under `research/lib/p8audit.py`, each naming only its own gate:
W97 twice with `GRIMSTRADE_P8_REPRODUCE=W97` (the second after a code edit that added the
"rounds to BEA" count; copies read with wide-59's reader, `p8sub.read_copy`) and W102 once with
`GRIMSTRADE_P8_REPRODUCE=W102` (copies read with wide-61's path, `p8_guard(reader="wide61")`).
Exit 0 each time, no refusal. The copies are the P8 graph CSVs wide-59 and wide-61 fetched on
2026-12-07. Only summary statistics left the script (counts, largest differences, ratio median
and extremes, decimal places, first and last differing dates, counts by decade), and every stored
float is rounded to 3 significant figures in the script's output step (`sig3`; lead's call on
#603), so no single P8 point can be rebuilt from a stored extreme. The stored results were
re-rendered through that step without reading any P8 copy (`heldp8look1.py render`, flag unset);
no diagnosis changed. No P8 value was printed, stored or committed.

**Data.** No download. BEA side: bea-fetch-1's cache (NIPA tables revised 2026-11-25, Fixed
Assets 2026-09-30), read with `beafetch1` as in held-rows-rebuild-3. Cite: U.S. Bureau of
Economic Analysis, "Table 2.4.5. Personal Consumption Expenditures by Type of Product", "Table
3.9.5. Government Consumption Expenditures and Gross Investment", Fixed Assets "Table 7.1.
Current-Cost Net Stock of Government Fixed Assets", https://apps.bea.gov/iTable/ (accessed
2026-12-09). BEA has not reviewed or endorsed this work.

## 1. The comparison (card: per series, over the periods that feed the gate's rows)

Sample = the periods the gate's own dose rule reads for its rows (W97: year Y of each of the 944
rows, lag month 6; W102: quarter q* of each of the 832 rows and the stock of year(q*) - 1).
"Rounds to BEA" = the copy rounded to BEA's decimals (in BEA's units) equals BEA's value.

| Gate | Input (BEA line) | Sample | Copy / BEA decimals | Differ | Rounds to BEA | Beyond half a BEA unit | Largest relative diff | Ratio copy / BEA, median | Diagnosis |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| W97 | PCE housing, annual (2.4.5 line 50) | 1945-2024, 80 years | 3 / 1 (billions) | 80 | 80 | 0 | 0.31% | 1.00 | rounding (BEA unit 0.1 billion) |
| W97 | PCE total, annual (2.4.5 line 1) | 1945-2024, 80 years | 3 / 1 | 80 | 80 | 0 | 0.0296% | 1.00 | rounding (0.1 billion) |
| W102 | government gross investment, quarterly (3.9.5 line 3) | 1955Q4-2024Q4, 139 quarters | 3 / 1 | 138 | 139 | 0 | 0.14% | 1.00 | rounding (0.1 billion) |
| W102 | government net capital stock, yearend (FA 7.1 line 1) | 1954-2023, 70 years | 0 (millions) / 1 (billions, x 1,000) | 70 | 67 | **3 (2021, 2022, 2023)** | **1.57%** | 1.00 | **stale** in 2021-2023 (2024 too, outside the sample); rounding before |

Over the whole copies (outside the sample as well): W97 housing and total 97 of 97 years round to
BEA (1929-2025); W102 investment 318 of 319 quarters (1947Q1-2026Q3; the other is a 0.05 tie);
W102 stock 96 of 100 years (1925-2024; the four that do not are 2021-2024).

Differing points by decade are spread evenly over the sample in every series (every point
differs at the copy's finer precision); points beyond rounding occur only in the 2020s and only
in the stock.

## 2. Aggregation and scale checks (card)

- **Another line.** For each copy, every line of the same BEA table was tried; the best match (most
  points within half a unit) is the line used: 2.4.5 lines 50 and 1 (80 of 80), 3.9.5 line 3 (139
  of 139), Fixed Assets 7.1 line 1 (67 of 70; no line does better).
- **An average of a higher frequency (W97).** The copy against the mean of BEA's four quarterly
  values (2.4.5 quarterly, 1959 on): also within rounding (housing 66 years, total 78), as it must
  be when the annual figure is the mean of the quarters; the annual line itself matches as well,
  so nothing points to another aggregation.
- **Scale.** No constant ratio: the median ratio is 1.00 in every series (the stock after the x
  1,000 unit change), and the spread is the rounding spread (largest 0.31% in the 1940s housing
  values, where 0.05 billion is a larger share).

## 3. What a cure lane needs

The cure bar stays: same rows and t gap below 1e-10 against the recorded t. Today's interactive
tables cannot meet it for either row, since they round each input to 0.1 billion while the copies
carry it to the million. Of bea-histdatacore-1's deferred list (section 6), at most these three
files would matter, in this order:

| # in #592's list | Row | File | Why |
|---|---|---|---|
| 1 | W102 | FA `2024/AnnualUpdate_September-26-2025/Section7all_xls.xlsx` | the stock before the 2026 update: the copy's 2021-2024 values look like this release (ends at data year 2024) |
| 4 | W97 | NIPA `2026/Q3/Second_November-25-2026/Section2all_xls.xlsx` | the gate's own vintage of 2.4.5 (the copy matches it up to rounding); useful only at million precision |
| 5 | W102 | NIPA `2026/Q3/Second_November-25-2026/Section3all_xls.xlsx` | the gate's own vintage of 3.9.5 quarterly; same condition |

The other eight files (older NIPA releases) are not needed: the NIPA copies are the current
vintage. All three sit under `/HistData/Files/...`, closed to scripts by robots (Tier 2), so they
are a CoS browser item (3 named files, within the 15-file rule). **First check on arrival: do the
files give values to the million** (NIPA tables are published in billions; whether the section
files carry more decimals is not known here). If they show one decimal in billions, the archive
cannot cure W97 or W102, and the only route to the copies' precision is a BEA source that gives
millions (BEA's API needs a key, an owner's-hands item; other BEA bulk files sit on robots-closed
paths `[memory]`; neither checked here). If they do carry millions, a cure lane (card first, the
three files and their order fixed on the card) re-runs `heldrebuild3`'s open design with them; a
match is then expected but not certain (another rounding step in the copy would still miss).

## 4. Limits

- The stale reading for the stock rests on the pattern (a block of the latest years revised,
  everything earlier equal up to rounding, the copy ending where the 2025 release ended), not on
  the 2025 release's own numbers, which are not on disk. That release is the candidate, not a
  confirmed match.
- "The 2026 annual update moved recent NIPA years by more than 0.05 billion" is from memory
  `[memory]`; it is not needed for the rounding diagnosis (all 97 years round to today's table,
  which a revised copy would not do by chance), only for calling the NIPA copies "not stale" in
  words.
- W48 not looked at (lead's ruling). No gate statistic computed.

## Follow-ups

- CoS BROWSER ITEM (Tier 2, 3 named files, only if a cure is wanted): #592's files 1, 4 and 5
  (section 3), into `<cache root>/manual-<date>/bea-histdata/` with a sha256 manifest. First
  check: million precision. If not, close the archive route for W97 and W102.
- WIDER (after that, only if the files carry millions): cure lane for W97 and W102, card first.
- The other eight files of #592's deferred list are not needed (NIPA copies are current vintage).

## Rows in `tries.md`

One note row (no gate, nothing re-scored), following held-rows-rebuild-3's precedent.
