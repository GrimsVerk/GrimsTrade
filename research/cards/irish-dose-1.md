# Card irish-dose-1: is Ireland's weight in W53's and W54's leaning bands a 2015 GDP dose artefact?

Lane `irish-dose-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps Lane
queue 14, the follow-up named by panel-lomo-2, #285). No strategy, no backtest, no gate, no new
verdict, no count change, no adoption decision. **Card written and pushed before any number of
this lane is computed** (the data check below only reads GDP and the ratio's own vintages, no
outcome, no fit).

## Question

panel-lomo-2 (#285) and w54-lomo-1 (#280) split the leaning shifted bands of the 21-market BIS
panel gates by market (exact FWL split of the band's summed slope): Ireland carries **54%** of
W53 `hh-credit`'s band (k 27-33, all of it in d 2010-2024) and **17%** of W54 `corp-credit`'s
(k 24-37). Both doses are three-year changes of a BIS credit-to-GDP ratio. Ireland's nominal GDP
jumped in 2015 (multinational relocation of balance sheets), which moves any ratio to GDP by
itself. **Does Ireland's band share go when the ratio's denominator has no jump?**

## Outside fact, checked from data (not assumed)

Data read before this card (no fit, no outcome): P8 Eurostat Ireland quarterly nominal GDP, namq_10_gdp Q.CP_MNAC.NSA.B1GQ.IE (Ireland's GDP at
current prices, not seasonally adjusted, EUR million, Eurostat) and CSO PxStat table NA001
(modified GNI, GNI*), both keyless (robots.txt read: <P8V>/<P8> allow with crawl delay 2 s /
1 s; data.cso.ie allows all; ws.cso.ie has no robots.txt). In the latest vintage, GDP grows
+35.8% in 2015 (calendar-year sums; +9.7% in 2014, +1.4% in 2016); 2014 GDP 200,398 matches
NA001. The P8 vintage GDP vintages of 2016-06-06 and 2016-06-30 show 2015Q4 four-quarter growth of
+13.5%; from 2016-09-30 on, +32.4% (the July 2016 revision). Ireland's BIS household ratio
moves the same way between those vintages (2015Q4: 69.7% of GDP in June 2016, 58.5% from
September 2016; 2014Q4 84.1 / 82.4). So the jump enters the as-known ratio in the 2016-09-30
vintage, and same-date GDP vintages track what the ratio's denominator held.

## Fixed here before any number

- **Gates**: W53 exactly as hh-credit-1 (`gatenull5.load_real` logic: BIS household credit to GDP, BIS key Q.<cc>.H.A.M.770.A (P8 copy) P8 vintage
  vintages, as-known from 2016Q2, first vintage at L = d - 3 before) and W54 exactly as
  corp-credit-1 (`w54lomo1.load_x`: BIS non-financial corporate credit to GDP, BIS key Q.<cc>.N.A.M.770.A (P8 copy)). Reproduction checks: W53 t -2.71, median
  -0.91, SD 1.20, rank 1, 3,114 rows; W54 t -1.20, median -1.21, SD 1.34, rank 21, 3,077 rows.
  If one does not reproduce, that gate stops and the lane says so.
- **Bands** (as on the records): W53 k 27-33, W54 k 24-37.
- **Only Ireland's ratio changes.** For every P8 vintage v of Ireland's ratio:
  ratio_alt_v(t) = ratio_v(t) x GDP4_v(t) / DEN_v(t), GDP4_v the four-quarter sum of the GDP
  vintage of the same date (else the latest GDP vintage before it). Quarters after the GDP
  vintage's last quarter take its last factor; quarters before its first (GDP starts 1995Q1,
  GDP4 1995Q4) take its first factor. The dose is then rebuilt exactly as on the record
  (`hhcredit1.dose_asknown`), Ireland's new x re-enters the cross-market demeaning, rows and
  every fit as `hhcredit1.fit`. The other 20 markets are untouched.
- **Denominator variants** (DEN):
  - **V1, primary: GNI* splice.** DEN = GDP4 up to 2014Q4; after, GDP4_v(2014Q4) x
    GNI*4(t) / GNI*4(2014Q4), with GNI*4 the annual NA001 value spread over four-quarter sums
    (quarter q of year Y: ((4 - q) A(Y-1) + q A(Y)) / 4). History up to 2014 is untouched; from
    2015 the denominator grows with the domestic economy. GNI* is the latest release (first
    published 2017): **not as-known** for the 2016 vintages (said so in the record).
  - **V2: GDP 2004-14 trend.** DEN = GDP4 up to 2014Q4; after, grown at the vintage's own
    annual GDP4 growth 2004Q4-2014Q4. **Fully as-known** (one vintage's own history).
  - **V3: GNI* throughout.** DEN = GNI*4 in every quarter (a level change, not only the jump:
    GNI* is about a quarter below GDP already in 2014); latest GNI*, not as-known.
  - V0: the record (BIS as is).
- **Statistics per gate and variant**: rows, true b and t, -t rank among the 41, shifted-family
  median and SD, band median t, band shifts with t_k <= -2, **Ireland's FWL share of the band's
  summed slope** (`w54lomo1.fwl_parts`, by market, summed over the band's k, divided by the sum
  of b_k), the band t_k per variant, and Ireland's raw dose path 2013-2019 per variant.
- **k-market drop entries involving IE** (recomputed under every variant; half-way line from each
  variant's own base band median B0 toward its own family median M0, as on the records):
  W53: IE; IE + NO; IE + NO + US; IE + NO + US + BE; IE + NO + US + BE + ES (panel-lomo-2's
  cumulative order); HK + IE; HK + ES + IE. W54: IE; HK + ES + IE; HK + ES + IE + NL + US
  (w54-lomo-1's). Plus, for V0 and V1 only: the share of all 1-, 2- and 3-market drops (21 /
  210 / 1,330) that cross the half-way line, and that share among the drops that contain IE.

## Reading rule (descriptive, fixed now)

Per gate, on **V1**, with s0 = Ireland's V0 band share and s1 its V1 share:

- **"Artefact"**: s1 < 0.5 s0 (W53: below about 27%; W54: below about 8.5%; the exact s0 is
  the recomputed one).
- **"Partly"**: 0.5 s0 <= s1 < 0.75 s0.
- **"Not an artefact"**: s1 >= 0.75 s0 (including a share that rises).
- V2 and V3 are read the same way and reported as robustness: if V2 (the as-known variant)
  disagrees with V1, the reading is "depends on the denominator" (said which).
- Beside it (not part of the label): the band median, the true t and the drop cells per
  variant. A share can fall while the band stays (others take its place) or the band can fall
  with it: both are reported, neither changes a verdict.

None of this changes a verdict: W53 stays killed by R53, W54 stays failed; counts unchanged. No
cell is proposed for adoption by this card.

## Guess (before any number)

Ireland's band rows are d 2010-2024 with shifted doses from about 2003-2017 (k 27-37 quarters
earlier), so the jump-affected doses (L from 2015Q1 on) enter the band only for rows from
about 2022 on, and through the market-dummy partialling of Ireland's mean dose. Guess: W53
"not an artefact" 60%, "partly" 20%, "artefact" 20%; W54 "not an artefact" 65%. The true t
moves more than the band (the true dose sees the 2015-2018 drop directly): W53's true t
weakens in V1 (55%).

## Limits known now

- The numerator is unchanged: Irish corporate debt itself moved with the same relocations
  (redomiciled firms' borrowing), which a denominator change does not touch; W54's Irish share
  can stay for that reason. Not separable with these series.
- The factor uses Eurostat GDP; BIS's own denominator may differ in timing by a quarter or in
  level (the factor is a ratio, so level differences cancel; timing differences do not).
- GNI* is annual and from the latest release; the quarterly spread is linear.
- One outcome panel; bands chosen after each gate's run (described, not tested); the DK t can
  be oversized on this panel (panel-cycle-1), so medians are relative moves.

## Records

Code `research/lib/irishdose1.py` (pushed with this card, before its first run), tests
`tests/test_irishdose1.py`, results `research/results/irish-dose-1.md`, record
`research/irish-dose-1.md`, `note` rows in `research/tries.md`, next-steps item 14 note.
Downloads: the GDP vintages (4 P8 vintage requests) and NA001, about 0.2 MB.
