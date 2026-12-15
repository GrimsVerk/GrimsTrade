# longpanel-data-2: three long open panels, structure and pooled-IR power (step 1)

Lane `longpanel-data-2`, 2026-12-09 (UTC), PR #584. Step 1 only: **no card, no gate, no return,
price-change or other outcome statistic**. Counts, coverage, dose-only properties and power on
synthetic doses only. Follows `longpanel-data-1` (#573). Code: `research/lib/longpaneldata2.py`
(run under the open-audit hook), tests `tests/test_longpaneldata2.py`; numbers in
`research/results/longpanel-data-2.json` (counts and power only, no data).

**Status after lead 4's finish (2026-12-15).** Lead 3's ruling (below, "Lead 3's ruling") parks
both proposals; the sovereign panel serves cross-check cells only. The power code now imports the
merged `powercalib1` from main. The power figures were already on R1's pooled per-year scale; the
R1 note's second reading (the direct Sharpe of the implied portfolio) was missing and is added
("R1 check"); on the lower of the two readings every figure falls by 0.00-0.19.

**Ids retired.** The CoS ruled the three sources OPEN on 2026-12-09 (23:10 UTC, browser round 7
addendum). The ids P20, P21 and P22 that `longpanel-data-1` proposed are retired; this record names
the sources instead. The files are never committed.

| Was | Source (cite as) | Licence or terms | File used |
|---|---|---|---|
| P20 | Meyer, Reinhart and Trebesch (2022), "Sovereign Bonds since Waterloo", Quarterly Journal of Economics 137(3); replication data, Harvard Dataverse, doi:10.7910/DVN/RTCS2B, V1.1 | CC0 1.0; no custom terms (Dataverse Terms tab, read by the CoS 2026-12-09) | archival-format zip (4,813,422 bytes, 8 files) |
| P22 | Harvey, Kellard, Madsen and Wohar (2010), "The Prebisch-Singer Hypothesis: Four Centuries of Evidence", Review of Economics and Statistics 92(2); replication data, Harvard Dataverse, doi:10.7910/DVN/R3PF2F, V3 | CC0 1.0; no custom terms | zip (48,119 bytes, 6 files) |
| P21 | Jacks, D.S. (2019), "From Boom to Bust: A Typology of Real Commodity Prices in the Long Run", Cliometrica 13(2), 202-220; the author's data page | "These data are freely provided to all comers" (author's page, read 2026-12-09); citation asked | `Real-commodity-prices-1850-2025.xlsx` (122,156 bytes) |

Custody: the CoS downloaded the three files by hand on 2026-12-09. They were read in place,
and nothing was changed. Each zip was unpacked by Python's `zipfile` into its own new folder
`<cache root>/longpanel-data-2/2026-12-09/<name>/`. Member names were checked first: flat names
only, no `..`, no links. The deposits' Stata (`.do`) and Gauss (`.gp`) programs were never run,
and no macro was touched. The `.docx` readme was read as XML text. The sha256 manifest of the
three inputs and the 14 unpacked files is `<cache root>/longpanel-data-2/2026-12-09/MANIFEST.sha256`.
The input hashes match the CoS's (206db96e..., 8d9ef01f..., 565ca692...). The lane folder holds
42 MB. No host was touched.

## The answer in plain words

- **On the pooled-IR scale (CoS R1, #575) one source passes the 0.70 line: the four-century
  commodity panel.** All of its years (1674-2005) give 0.98 at pooled IR 0.30 (0.94 on the lower
  of R1's two readings). Its years before 1877 alone give **0.77** (lower reading 0.71-0.77),
  simulated on the design against the design's own null critical value. The futures-era trend
  and commodity-style samples (from about 1877) never covered those years, but one published
  multi-asset momentum sample did from 1800: Geczy and Samonov's, with commodities 1800-2014
  (`survey-9` row 5). So only 1675-1799 is untouched, and that leg gives only **0.46** (lower
  reading): see lead 3's ruling.
- **The 1850-2025 commodity file misses: 0.65-0.68 at its own critical value, 0.55-0.59 on the
  lower reading** (174 annual periods, own null critical value 3.45 against the bar's 3.21). Its years after about 1877
  overlap the published commodity trend and style samples. It also covers the same commodities as
  the four-century panel from 1850 on, so it is a cross-check, not extra power.
- **The sovereign-bond panel fails on its own.** All of it (1822-1980, monthly, 54 borrowers)
  gives 0.68 (lower reading **0.50**). The part outside the years P1's source covers (1822-1868
  and 1930-1980) gives only 0.33 (lower reading 0.25). So the independent re-test of p1-bonds-1's credit-slide timing that `longpanel-data-1`
  planned fails the pooled guard, whatever its cluster count. The deposit has **no prices after
  1980**. Its readme says the vendor part was deleted, and the 1981-1994 rows are empty.
- **Step-1 proposals (both PARKED by lead 3's ruling)**: (1) commodity time-series trend on
  the four-century panel before 1877; (2) commodity long-horizon reversal on the same years.
  Nothing on the sovereign panel alone. Details at the end.

## Readme statements (the sovereign deposit's `_Readme.docx`, read 2026-12-09)

- On the modern prices: "For proprietary reasons, the data on bond prices and returns 1995-2016
  had to be deleted from the final files, as we took them from [a licensed index vendor's]
  dataset. Similarly, we had to drop the observations on [index] inclusion." The readme gives
  1995 as the start of the deleted part, while the paper's source list has the vendor part from
  about 1989/90. The file has **no priced row after 1980** in any case.
- On the auxiliary file of other asset classes: the authors "had to delete the data entries of 7
  series" taken from a commercial data vendor. Four non-proprietary series stay: domestic bonds
  and equities, nominal and real, monthly, 1871-2015, 1,740 rows each.
- On the licence, the readme says nothing. The CC0 1.0 dedication comes from the Dataverse
  record and its Terms tab (CoS, browser round 7).
- The four-century readme says: "Each series is a relative commodity price index (unlogged) ...
  The data are listed annually from 1650 (some series begin with zeros as the data is not
  available until later)." It says nothing about a licence beyond the deposit's CC0.

## Structure and coverage (counts only)

### Sovereign bonds (Meyer, Reinhart and Trebesch)

The archival price file (the version without a paid sovereign-bond index's series) has 36 columns and 235,382 bond-months.
Of these, 209,890 have a price. There are 911 bonds of 54 borrowers, in sterling and dollars,
priced from 1822 to 1980. Every year from 1822 to 1980 has prices. The return columns
(`return_nom`, `return_real`) are empty in the archival file: a user computes returns from the
prices. The vendor-source columns are empty too. The default flags (country in default, bond in
default, coupon share paid, conversion factors) are filled. The eras match the paper's Table 2:

| Era | Borrowers | Bond-months priced | Bonds | Sterling / dollar bond-months |
|---|---:|---:|---:|---|
| 1815-1869 | 30 | 12,070 | 140 | 12,070 / 0 |
| 1870-1913 | 45 | 74,884 | 437 | 74,330 / 554 |
| 1914-1945 | 52 | 78,257 | 507 | 53,208 / 25,049 |
| 1946-1980 | 43 | 44,679 | 312 | 15,124 / 29,555 |
| 1981-2016 | 0 | 0 | 0 | deleted or not collected |

Country-months by window (a country-month counts when the borrower has at least one priced bond
that month). This replaces `longpanel-data-1`'s assumed counts:

| Window | Country-months, >= 1 priced bond | >= 3 priced bonds | Borrowers | Months | Median borrowers per month | `longpanel-data-1` assumed |
|---|---:|---:|---:|---:|---:|---|
| 1815-1868 | 7,323 | 665 | 24 | 559 (47 years) | 13 | 4,000-8,000 |
| 1870-1926 (P1's years) | 23,383 | 11,811 | 53 | 683 | 33 | (P1 pool: 10,795 with >= 3) |
| 1927-1980 | 22,486 | 11,242 | 52 | 648 | 34 | - |
| 1930-1980 | 20,662 | 10,118 | 50 | 612 | 33 | 15,000-25,000 |

Default dose (flags only, no price): there are 117 starts of country default spells from 1823
to 1980. That is 22 in 1815-1868, 43 in 1870-1926 and 52 in 1927-1980. The haircut file's 313
final restructurings fall by agreement year into 26, 58, 61, 113 (1981-1994) and the rest after
1994. As a dose, the world count of default starts in the trailing 12 months, monthly
1823-1980 (1,896 months), is nonzero in 39% of months, at most 10, with autocorrelation 0.95 at
one month and 0.34 at twelve.

### Four-century commodities (Harvey, Kellard, Madsen and Wohar)

`data2.txt` holds 25 annual series of relative (real) prices, 1650-2005 (356 rows), with zeros
for missing years. No series has an interior gap. Start years:

| Start | Series |
|---|---|
| 1650 | beef, cocoa, jute, rice, silver, wool, nickel, gold |
| 1670-1709 | hide 1670, zinc 1673, tobacco 1687, wheat 1687, copper 1709 |
| 1741-1808 | coal 1741, tin 1782, coffee 1800, cotton 1800, lamb 1800, pig iron 1808 |
| 1840-1900 | sugar 1840, aluminium 1850, oil 1853, tea 1859, banana 1900, lead 1900 |

Years with at least 10 series run from 1673 (333 years), with at least 15 from 1782 (224) and
with at least 20 from 1840 (166). Two series each have one year equal to the year before (jute,
silver). That is a tie count only. **Caution for a card:** several series start in 1650 for goods
with no world market then (nickel, cocoa, jute). Before any card, the paper's data appendix must
say how the early years were built (proxies, splices, interpolation). Interpolated stretches
would fake trend persistence.

### 1850-2025 commodities (Jacks)

Sheet "Commodities" has 42 annual real-price series, 1850-2025 (176 rows), in seven groups
(animal products, energy, grains, metals, minerals, precious metals, softs). Of these, 27 start
in 1850 and 9 in 1900; the others start between 1860 and 1890 (petroleum 1860, sulphur and
peanuts 1870, cottonseed 1874, phosphate 1880, rubber 1890). There are no interior gaps. Years
with at least 30 series run from 1870. Sheets "Indices" (three: value-of-production weights of
1975 and 2019, equal weights) and "Sub-indices" (grown, in the ground, in the ground without
energy) run 1900-2025. Tie counts: 42 in all, 12 of them in gold. 21 commodities overlap the four-century set by name,
plus oil and pig iron against petroleum and steel, so from 1850 the two sets are largely the same
prices.

## Power on the pooled scale (CoS R1), before any outcome

Method:
- `powercalib1.design_power` (PR #575, merged on main; the first run loaded a copy of the
  branch blob f6abdcf5, byte-identical to main's module, which the code now imports) is run on each design's **real coverage mask** with a **synthetic dose**. The dose
  persistence and common share are ASSUMED: 0 and 0.3 for one-year doses, 0.8 and 0.3 for
  five-year look-backs, 0.92 and 0.3 for monthly twelve-month doses. These doses are past price
  changes, whose persistence and co-movement are outcome statistics, so step 1 does not
  measure them.
- Market effects are taken out. DK lags are 2 (annual) and 12 (monthly). Outcomes are one period
  long and do not overlap, so no overlap adjustment is needed.
- The pooled IR is planted as in `powercalib1.pooled_check`: a probe gives the pooled-to-per-market
  ratio, then the per-market IR = pooled IR / ratio.
- The design's own null critical value at the bar (z 3.209, 150 mechanisms) comes from 100,000
  null draws for annual designs and 20,000 for monthly ones (the R1 minimum of 100,000 is for a
  card's guard; a card re-runs it). Power draws: 1,000.
- The analytic column is Phi(IR x sqrt(years) - z), at z 3.209 and at the design's own value.

| Design | Years | Markets | Rows | Own null crit | Analytic (z / own) at 0.30 | **Simulated, own crit, at 0.30** | Simulated at 0.15 |
|---|---:|---:|---:|---:|---|---:|---:|
| Four-century, 1674-2005, 1-year dose | 332 | 25 | 6,379 | 3.32 | 0.99 / 0.98 | **0.98** | 0.28 |
| Four-century, 1678-2005, 5-year look-back | 328 | 25 | 6,279 | 3.38 | 0.99 / 0.98 | **0.96** | 0.25 |
| Four-century, 1674-1876, 1-year dose | 203 | 23 | 3,202 | 3.32 | 0.86 / 0.83 | **0.77** | 0.13 |
| Four-century, 1675-1876, dose skips a year | 202 | 23 | 3,179 | 3.38 | 0.85 / 0.81 | **0.77** | 0.12 |
| Four-century, 1678-1876, 5-year look-back | 199 | 23 | 3,110 | 3.29 | 0.85 / 0.83 | **0.78** | 0.15 |
| 1850-2025 file, 1851-2024, 1-year dose | 174 | 42 | 6,714 | 3.45 | 0.77 / 0.70 | **0.65** | 0.07 |
| 1850-2025 file, 1855-2024, 5-year look-back | 170 | 42 | 6,546 | 3.35 | 0.76 / 0.71 | **0.68** | 0.11 |
| Sovereign, 1822-1980, monthly | 158 | 54 | 52,667 | 3.24 | 0.71 / 0.71 | **0.68** | 0.09 |
| Sovereign, outside P1's source years (1822-1868 + 1930-1980) | 98 | 51 | 27,336 | 3.32 | 0.40 / 0.36 | **0.33** | 0.03 |
| Sovereign, 1822-1868 | 47 | 24 | 6,874 | 3.44 | 0.12 / 0.08 | **0.10** | 0.01 |
| Sovereign, 1930-1980 | 51 | 50 | 20,462 | 3.39 | 0.14 / 0.11 | **0.13** | 0.02 |

What the table says:
- The span of years sets the power on this scale, as `ideas-hunt-9` found, and the number of
  markets does not. The sovereign panel has sixteen times the rows of the four-century pre-1877
  design and less than half its power.
- Even at 174 annual periods the DK t's null is wider than normal (3.45 against 3.21). That
  pushes the 1850-2025 file under the line.
- The analytic and simulated figures agree within 0.08 in every row. At pooled IR 0.15 (the "realistic live" anchor) every design is at or under 0.28.
- The 1850-2025 file stopped at 2024, because a 2025 annual outcome overlaps the held-out year.
  The four-century file ends in 2005.

### R1 check: scale, and the lower of the mean-t and direct-Sharpe readings (lead 4, 2026-12-15)

**Scale.** The table above is on R1's pooled per-year scale, not per row: each design plants
per-market IR = pooled IR / ratio, where the ratio comes from `design_power`'s `yardstick_ir`
(mean t shift / sqrt(years), the per-year scale for annual and monthly designs alike), and the
power is simulated against the design's own null critical value. So no figure needed a per-row
recompute. What the first run lacked was the R1 note's second reading (`docs/DECISIONS.md`, the
dated note under R1): the per-year Sharpe of the portfolio the statistic implies, with the guard
on the lower of the two powers. These panels are uneven (the sovereign panel has a median of 13 borrowers a
month before 1869 and about 33 later; the four-century panel 10 to 25 series a year), which is
where the readings part.

**Method** (`longpaneldata2.both_scales`, code pushed before its numbers, 58086fa3): the same
real coverage masks and the same assumed synthetic doses as above; `powercalib1`'s own noise,
plant and DK t (merged module); 1,000 draws per design on a plant grid of per-market IR 0 to
0.44 in steps of 0.01 (a first run on a 0.02 grid gave every lower figure within 0.01 of these;
its files are kept in the lane folder). On the
same draws: (1) mean-t IR = mean t shift / sqrt(years); (2) direct IR = mean over draws of
Sharpe(plant) - Sharpe(0), where the Sharpe is annualised and the portfolio is, per period,
sum x~ y / sum |x~| (x~ the dose after market effects), equal weight per period, as
power-scale-recompute-1 defines it. Power at a target IR is interpolated along each scale;
the guard reads the lower. Critical value = the larger of the bar 3.209 and the design's own
null value in the table above. Synthetic only: no price, return or outcome enters.

| Design | Years | Recorded (table above) at 0.30 | Mean-t, this run, at 0.30 | Direct Sharpe at 0.30 | **Lower at 0.30** | Lower at 0.15 |
|---|---:|---:|---:|---:|---:|---:|
| Four-century, 1674-2005, 1-year dose | 332 | 0.98 | 0.97 | 0.94 | **0.94** | 0.22 |
| Four-century, 1678-2005, 5-year look-back | 328 | 0.96 | 0.97 | 0.93 | **0.93** | 0.20 |
| Four-century, 1674-1876, 1-year dose | 203 | 0.77 | 0.81 | 0.77 | **0.77** | 0.13 |
| Four-century, 1675-1876, dose skips a year | 202 | 0.77 | 0.78 | 0.71 | **0.71** | 0.11 |
| Four-century, 1678-1876, 5-year look-back | 199 | 0.78 | 0.79 | 0.75 | **0.75** | 0.12 |
| Four-century, 1675-1799, dose skips a year (new row: lead 3's untouched leg) | 125 | 0.48 | 0.49 | 0.46 | **0.46** | 0.06 |
| 1850-2025 file, 1851-2024, 1-year dose | 174 | 0.65 | 0.67 | 0.55 | **0.55** | 0.06 |
| 1850-2025 file, 1855-2024, 5-year look-back | 170 | 0.68 | 0.68 | 0.59 | **0.59** | 0.08 |
| Sovereign, 1822-1980, monthly | 158 | 0.68 | 0.69 | 0.50 | **0.50** | 0.06 |
| Sovereign, outside P1's source years | 98 | 0.33 | 0.37 | 0.25 | **0.25** | 0.03 |
| Sovereign, 1822-1868 | 47 | 0.10 | 0.11 | 0.09 | **0.09** | 0.02 |
| Sovereign, 1930-1980 | 51 | 0.13 | 0.12 | 0.09 | **0.09** | 0.01 |

(The 1675-1799 row's "recorded" figure is `design_power` run the same way as the others on
2026-12-15, 100,000 null draws, own null critical value 3.39, 15 series; it is in the results
file's `power` list. The monthly sovereign designs' own null critical values come from 20,000
null draws, fewer than the 100,000 R1 asks for a guard; a card re-runs them at 100,000.) The direct reading is the lower one in every row. It costs the even
four-century designs 0.03-0.07 and the uneven ones more: the 1850-2025 file 0.09-0.12 and the
whole sovereign panel 0.19 (0.69 to 0.50). The mean-t figures of this run sit within 0.04 of
the recorded ones (different draws, interpolated plants). Size at IR 0 is at most 0.002 in every
design (the critical value is the design's own).

**What it means for using these panels.** On the guard's reading only the four-century panel
reaches 0.70 at pooled IR 0.30, and only over spans that a published trend sample has partly
seen (1674-1876: 0.71-0.77; Geczy and Samonov's commodities from 1800, `survey-9` row 5). Its untouched leg, 1675-1799, has 0.46: no stand-alone gate on it
can pass the R1 guard, which a gate on long data must meet on the untouched leg. The 1850-2025
file (0.55-0.59) and the sovereign panel (0.50 whole, 0.25 outside P1's years) cannot carry a
gate alone. At the realistic live anchor 0.15 every design is at or under 0.22. Restated power
figures only: no test, no gate, no outcome read, counts unchanged.

## Candidate doses and outcomes, by source

| Source | Outcome | Dose | Mechanism it would test (nearest in the register) | Pooled power at 0.30 | Guard |
|---|---|---|---|---:|---|
| Four-century, before 1877 | next year's change in the log real price, per commodity, pooled as one position | sign (or size) of the change two years back to last year (one-year skip, because annual figures are likely year averages and averaging fakes lag-1 persistence) | commodity time-series trend (the trend line: `tsmom12`'s premise, `insure-*` crash insurance, bsv-bar-1's commodity Trend comparator; not a dead mechanism) | 0.77 | passes the 0.70 line; no re-test guard unless the lead counts it under a dead mechanism |
| Four-century, before 1877 | as above | minus the log real price change over the last five years (long-horizon reversal, "value") | commodity value (bsv-bar-1: dead at the pick bar; aqr-century-bar-1 commodity value) | 0.78 | 0.70 line passes; the re-test guard needs twice the earlier best. bsv-bar-1's commodity block (about 1877-2016 monthly, about 140 years) is about 0.62 on this scale (analytic estimate), so the guard needs about 1.2: **fails** if bsv-bar-1 counts as the earlier test |
| Four-century, all years | either dose | as above | as above | 0.96-0.98 | the years after about 1877 were seen by the commodity trend and style samples; use them only as the card's second cell |
| 1850-2025 file | either dose | as above | as above | 0.65-0.68 | fails the 0.70 line; it can serve as a cross-check cell on the four-century design's 1850-1876 years |
| Sovereign, all years | next month's bond-month return, pooled by borrower | own 12-month return (trend), the world count of default starts (contagion), or current yield (carry) | p1-bonds-1's credit-slide timing (insure line); sovereign carry is the paper's own claim, on its own years | 0.68 | fails narrowly; the 1870-1929 London prices are P1's source again |
| Sovereign, outside P1's source years | as above | as above | as above | 0.33 | fails |

(Guard column superseded 2026-12-15: lead 3 ruled that the trend row counts as a re-test of
time-series momentum, and the R1 check above gives lower readings; see lead 3's ruling.)

F1 and F2 for the two commodity rows: the dose is the commodity's own past real price. F2
(the dose answers the outcome) is not at issue, because the dose ends before the outcome year
starts. F1 is the trend line's own channel (slow-moving supply and storage, or hedging demand)
for trend, and a premium or over-reaction reading for reversal. The card fixes the sign in
advance: trend b > 0, reversal b < 0 on the past change.

What these prices are not: they are annual real spot prices deflated by a manufactures price
index, not investable returns (no carry, no storage cost, no roll). A pass would say real
commodity prices were predictable at annual frequency in 1674-1876. It would not say a futures
book earned money.

## Ranked step-1 proposals (as written 2026-12-09; both PARKED, see lead 3's ruling below)

1. **`commodity-trend-1674`**: commodity time-series trend on the four-century panel,
   1675-1876, with a one-year skip dose. Simulated power 0.77 at pooled IR 0.30 against its
   own null critical value 3.38. These years are unseen by the trend and commodity-style
   literature (futures-era samples start about 1877-1880). [Note 2026-12-15: true of the
   futures-era samples only; Geczy and Samonov's multi-asset momentum sample covers commodities
   from 1800 (`survey-9` row 5), so 1800-1876 counts as seen. See lead 3's ruling.] Harvey et al. saw them, but they
   tested a secular trend, not timing. Before a card, three checks: (a) read the paper's data
   appendix on how the early years were built, and drop series that are proxies or interpolated
   before their first real quote (if dropping them leaves fewer than about 10 series before 1782,
   recompute the power, because coverage shrinks); (b) confirm whether the figures are year
   averages, which sets the skip; (c) the lead rules the count (trend line, not a dead
   mechanism, so no re-test guard; if the lead files it under a dead mechanism, the guard is
   twice that mechanism's best on this scale).
2. **`commodity-reversal-1678`**: five-year reversal on the same panel and years. Power 0.78.
   It passes the 0.70 line, but **probably fails the re-test guard** if bsv-bar-1's commodity
   value leg is its earlier test (about 0.62 on this scale, so the guard needs about 1.2). It is
   only a proposal if the lead rules bsv-bar-1 (a pick-bar strategy test, not a gate) does not
   count as the earlier gate.
3. Nothing on the sovereign panel. The whole panel is at 0.68 and the part independent of P1 at
   0.33. Its natural use is as a **cross-check cell** inside a card that is powered elsewhere,
   or in a test whose question is not a pooled IR (p1-bonds-1's cluster design). The R1 guard
   would not admit a stand-alone gate.

No card is written here. A card for proposal 1 (step 2) waits for the lead's go and the three
checks above.

## Lead 3's ruling (recorded by lead 4, 2026-12-15)

- **Proposal 1 (commodity trend on the four-century panel, 1675-1876) counts as a re-test of
  time-series momentum and is PARKED.** Its untouched leg is only 1675-1799 (the later years
  were seen by a published trend sample: Geczy and Samonov's multi-asset momentum, commodities
  1800-2014, `survey-9` row 5), and a gate on long data needs the guard met on the
  untouched leg. On R1's scale that leg has 0.46 at pooled IR 0.30 (lower reading, R1 check
  above), well under the 0.70 line, before the re-test guard's "twice the earlier best".
- **Proposal 2 (five-year reversal) is PARKED too.**
- **The sovereign panel is for cross-check cells only**, inside a card powered elsewhere; never
  a stand-alone gate.
- So this lane ends at step 1: no step-2 card is queued from it. The three pre-card checks of
  proposal 1 stay written above in case a later source (a monthly pre-1800 commodity series, or
  more untouched years) changes the power.

## What this lane did not do

There was no outcome statistic: no return, price change, correlation or autocorrelation of any
price. The tie counts look only at equal consecutive values, and the default-dose properties
use flags only. There was no card, no gate, no new host and no download. The .do and .gp
programs were not run. Counts are unchanged: 150 mechanisms, 30 tested, 132 gates, ten kill-only
passes (`ledgerconsistency1.py` on main 159bdf9b; the same after merging main 88607ba2, 2026-12-15). Lead 4's finish adds
restated power figures only (synthetic doses, no outcome).

## Follow-ups

- DEEPER (only if proposal 1 is ever unparked): the four-century paper's data appendix (sources per
  series and year; averages or year-end), and the step-1 checks above. The paper is a published
  article; reading it needs the journal page, so the browser route is the CoS's call.
- WIDER: no open monthly commodity price source before 1960 is known yet (as `longpanel-data-1`
  found). A monthly pre-1877 commodity source would give the same years, keep the null near
  normal, and avoid the averaging problem.
- Sovereign: if p1-bonds-1's line gets a card, use this panel's 1822-1868 and 1930-1980 windows
  as out-of-sample cells, with 7,323 and 20,662 counted country-months (one or more priced
  bonds). Do not use them as a stand-alone gate.
