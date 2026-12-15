# irish-dose-1: Ireland's weight in W53's band is not a 2015 GDP artefact; in W54's it depends on the denominator (share 17% to 13% or 10%)

Lane `irish-dose-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps Lane
queue 14, the follow-up named by panel-lomo-2, #285). No strategy, no backtest, no gate, no new
verdict, no count change, no adoption decision. Card:
[`cards/irish-dose-1.md`](cards/irish-dose-1.md) (pushed before any number with the code and
tests, 6839732, 21:48 UTC). Code: `research/lib/irishdose1.py`, tests `tests/test_irishdose1.py`
(6, offline). Results: [`results/irish-dose-1.md`](results/irish-dose-1.md) (the card's one run,
21:49 UTC). Reuses `hhcredit1` (dose, rows, fit), `w54lomo1` (stats, FWL split, half-way rule)
and, through them, `panelnull` and `panelepisodes1` (imported, not edited). Both gates reproduce
their records exactly (W53 t -2.71, median -0.91, SD 1.20, rank 1, 3,114 rows; W54 -1.20,
-1.21, 1.34, 21, 3,077).

**Question.** Ireland carries 54% of W53 `hh-credit`'s leaning shifted band (k 27-33) and 17%
of W54 `corp-credit`'s (k 24-37) (exact FWL split; panel-lomo-2, w54-lomo-1). Both doses are
three-year changes of a BIS credit-to-GDP ratio, and Ireland's GDP jumped in 2015. Does
Ireland's share go when the ratio's denominator has no jump?

## The outside fact, from data

Ireland's nominal GDP (Eurostat namq_10_gdp Q.CP_MEUR.NSA.B1GQ.IE, P8 copy) grows +35.7% in 2015 (Q4
four-quarter sums, latest vintage; +9.7% in 2014, +1.3% in 2016); modified GNI (GNI*, CSO
PxStat NA001) grows +11.5%. (The card's +35.8% is the calendar-year sum of the latest P8 CSV
fetched on 2026-12-02; +35.7% is the Q4 four-quarter sum in the 2025-11-30 P8 vintage the
run reads.) As known at the time: the P8 vintage GDP vintages of June 2016 show
+13.5% for 2015, those from 2016-09-30 on +32.4% (the July 2016 revision), and Ireland's BIS
household ratio for 2015Q4 drops from 69.7% to 58.5% of GDP between the same two vintages. So
the jump is real, it enters the as-known dose from the 2016-09-30 vintage, and the lane's
same-date GDP vintages track it.

## Answer in five lines

1. **W53: not an artefact.** With the GNI* splice (V1, primary) Ireland's band share is 53%
   (record 54%; 0.97 of it); with the as-known GDP-trend denominator (V2) 51% (0.94); with GNI*
   in every year (V3) 61%. The band barely moves (median -2.39 to -2.26 / -2.16 / -2.67) and
   every drop cell involving Ireland is unchanged within 0.08 (drop IE: -1.37 to -1.35).
   Reading (not tested here): W53's Irish weight comes from its 2003-2012 household boom and
   bust (the band's shifted doses for most of the 2010s rows); no time split was run, and the
   band's late rows (d 2022-2024 at k 27-33) do see 2014-2016 doses.
2. **W54: depends on the denominator** (card: V2 disagrees with V1). V1: share 13% (0.76 of
   17%, just above the 0.75 "partly" line), "not an artefact"; V2: 10% (0.56), "partly"; V3:
   19%. The band weakens with V1/V2 (median -3.07 to -2.70 / -2.39; t_k <= -2 at 13 / 12 of 14
   shifts), all of it at the short end (k 24-32: t_k up by 0.2-0.6 in V1 and 0.4-1.0 in V2; k
   33-37 unchanged), the shifts whose late rows (d from about 2022) see the 2015-2018 Irish doses.
3. **No variant meets the card's "artefact" line (share below half the record) for either
   gate.** The drop cells involving Ireland keep their half-way readings in every variant
   (W53: all seven cross; W54: drop IE does not, HK + ES + IE and the five-market drop do).
4. **Reading (post hoc, not tested): W54's Irish dose swings are not mainly from the
   denominator.** Ireland's corporate-credit dose swings +63 pp (d 2016Q4) and -132 pp (2018Q4)
   on the record; with the jump taken out of the denominator the +63 pp swing grows (V1 +109,
   V2 +139) and the -132 pp swing shrinks but stays large (V1 -102, V2 -73). A reading, not
   tested: corporate debt itself moved with the 2015-2018 relocations, which a denominator
   change cannot remove (card limit). Ireland's corporate dose is an outlier on the panel
   whatever the GDP measure.
5. **The true t is not weakened.** W53: -2.71 to -2.98 (V1), -2.80 (V2), -2.60 (V3, rank 5 of
   41); W54: -1.20 to -1.43 (V1), -1.07 (V2), -1.20 (V3). The card's guess (W53's true t
   weakens in V1, 55%) was wrong.

Nothing here changes a verdict: W53 stays killed by R53, W54 stays failed; counts unchanged.
For W53, panel-lomo-2's reading stands (Ireland's share is not a GDP-jump artefact by the
card's line). W54's Irish share depends on the denominator (V2: partly); no variant reaches the
card's "artefact" line.

## Summary table

| Gate | variant | true t (rank) | family median (SD) | band median | band t<=-2 | IE band share (/ record) | reading |
|---|---|---|---|---:|---:|---|---|
| W53 k 27-33 | V0 record | -2.71 (1) | -0.91 (1.20) | -2.39 | 7/7 | 54% | |
| | V1 GNI* splice | -2.98 (1) | -0.80 (1.18) | -2.26 | 6/7 | 53% (0.97) | not an artefact |
| | V2 GDP trend | -2.80 (1) | -0.76 (1.15) | -2.16 | 6/7 | 51% (0.94) | not an artefact |
| | V3 GNI* throughout | -2.60 (5) | -0.95 (1.37) | -2.67 | 7/7 | 61% (1.13) | not an artefact |
| W54 k 24-37 | V0 record | -1.20 (21) | -1.21 (1.34) | -3.07 | 14/14 | 17% | |
| | V1 GNI* splice | -1.43 (16) | -1.09 (1.24) | -2.70 | 13/14 | 13% (0.76) | not an artefact |
| | V2 GDP trend | -1.07 (19) | -0.88 (1.16) | -2.39 | 12/14 | 10% (0.56) | partly |
| | V3 GNI* throughout | -1.20 (20) | -1.20 (1.34) | -2.78 | 12/14 | 19% (1.10) | not an artefact |

Share of all random market drops crossing the half-way line, record (V0) vs V1 (each variant's
own reference): W53 4.8 / 11.4 / 17.3% vs 4.8 / 11.0 / 16.1% (1 / 2 / 3 markets); W54
0.0 / 1.0 / 3.5% vs 0.0 / 3.3 / 6.2%. Among the drops that contain Ireland: W53 3-market
82.6% vs 75.8%; W54 10.0% vs 4.2%. With V1, W54's band leans a little less on Ireland and is a
little easier to remove with random drops.

## Reading

- Reading (not tested here): W53's Irish weight (panel-lomo-2's "one market carries it") is about
  Ireland's household credit boom (2003-2008) and deleveraging (2009-2014) lining up with Irish
  relative returns in the 2010s 7-8 years later, not about the 2015 GDP level. If it is an artefact
  of anything, it is not of the denominator.
- W54's Irish weight is smaller and partly sensitive to the post-2014 denominator, but the
  larger issue in Ireland's corporate dose looks like its numerator (a reading, post hoc, not
  tested: relocated corporate debt). A
  sharper test would need Irish corporate credit without multinational-related borrowing, which
  the BIS series do not split; not attempted.
- The method answer for panel gates: one market's dose can carry a placebo band, but here the
  carrier's weight survives a clean denominator for W53; for W54 it survives V1 and V3 but falls to
  0.56 of the record under V2 (band median -3.07 to -2.39). gate-null-5's reading (an off-centre
  shifted family is ordinary for slow panel doses) stays the general one.

## Guess against result

The card guessed: W53 "not an artefact" 60% (**right**), W54 "not an artefact" 65% (**by V1
yes, but V2 says "partly", so "depends on the denominator"**), W53's true t weakens in V1 55%
(**wrong**: -2.71 to -2.98).

## Limits

- The numerator is unchanged (relocated corporate debt; card). W54's V1/V2 split is close to
  the card's 0.75 line (V1 0.76), so its label is fragile; the share numbers are the result.
- V1 and V3 use the latest GNI* release (first published 2017): not as-known for the 2016 vintages.
  V2 uses as-known data, but its 2014Q4 splice was chosen with hindsight; it assumes ten more years
  of 2004-2014 growth (about 2.5% a year in the latest vintage); by 2024Q4 its denominator is EUR
  258 bn against 429 bn for the GNI* splice and 563 bn of GDP, so V2 leaves the largest post-2014
  ratios.
- The factor uses Eurostat GDP vintages of the same date; BIS's own denominator may differ by a
  quarter in timing. GNI* is annual, spread linearly over four-quarter sums.
- One outcome panel; the bands were chosen after each gate's run (described, not tested); the
  DK t can be oversized on this panel (panel-cycle-1): medians are read as relative moves.
- The FWL split partials controls and dummies on each shift's full sample; shares are exact for
  the band's summed slope, not for the t's.

## Size and data

Downloads 0.2 MB in `~/data/grimstrade/irish-dose-1/2026-12-02/` (cache, not git): four P8 vintage
requests for the 40 GDP vintages, the latest P8 GDP CSV, the P8 vintage series page, CSO NA001
(robots.txt read first: p8v and p8 allow with crawl delays, data.cso.ie allows all,
ws.cso.ie has none). Runtime about 5 minutes (2 gates x 4 variants, plus 1,561 drops x 2
variants per gate); one process.

## Rows in `tries.md`

Two `note` rows (W53 and W54 under the card's run), none counted as a try of a strategy or a
gate.

## Next

1. **Do not redo**: Ireland's GDP-denominator variants on W53/W54 (this lane).
2. **DEEPER**: W54's numerator: rebuild Ireland's corporate dose from bank-only credit (a BIS
   bank-credit series for Ireland, if one is keyless on P8; not checked here) and see
   whether the 2016-2018 swings and the 10-17% band share go.
3. **WIDER**: none from this lane.
