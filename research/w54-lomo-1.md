# w54-lomo-1: W54's leaning shifted band is "spread" by the card's rule (its rank rule never fired); on the t rule alone, a few markets (HK, ES, IE) in d 2000-2024

Lane `w54-lomo-1` (2026-12-02, UTC; DEEPER methods lane, **descriptive only**; next-steps Lane
queue 14(c)). No strategy, no backtest, no gate, no new verdict, no count change, no adoption
decision. Card: [`cards/w54-lomo-1.md`](cards/w54-lomo-1.md) (pushed before any number,
d44df84, 20:03 UTC). Code: `research/lib/w54lomo1.py` (pushed before the first run, 5fd65dc),
tests `tests/test_w54lomo1.py` (4, offline; the FWL split sums to `hhcredit1.fit`'s slope).
Results: [`results/w54-lomo-1.md`](results/w54-lomo-1.md) (the card's run, 20:05 UTC) and
[`results/w54-lomo-1-posthoc.md`](results/w54-lomo-1-posthoc.md) (shown after it). No download
(0 bytes): W54's cached P8 vintage files and French returns through `gatenull5` / `hhcredit1` /
`panelepisodes1` / `panelnull` (imported, not edited). W54 reproduces exactly (t -1.20, shifted
median -1.21, SD 1.34, rank 21 of 41, 3,077 rows).

**Question.** W54 `corp-credit` (#258, fails) has earlier-dose placebos at t <= -2 for every
k = 24..37 quarters (6-9 years earlier). The band survived the five literature episode drops
(panel-episodes-1, #262) and the outcome's own 5-10-year past returns as controls
(panel-cycle-1, #277). Does one market or one decade carry it?

## Answer in six lines

1. **By the card's two-rule reading the verdict is "spread"**: no single market, no single
   decade and no cumulative set of up to five markets meets both the t rule and the rank rule,
   because the rank rule did not fire in any cell (point 5). The "a few markets" reading below
   rests on the t rule alone, a relaxation chosen after the run, not the card's rule.
2. **No single market carries it.** Dropping each of the 21 markets moves the band median
   (base -3.07) by 0.00 in the median case; the largest moves toward the full family's centre
   (-1.21) are Hong Kong +0.68, Spain +0.38, Ireland +0.27, against +0.93 needed for half-way.
   Finland's drop deepens it most (-0.43).
3. **No single decade carries it either, but the band sits in d 2000-2024.** Dropping the d
   2000-2009 or the 2010-2024 rows meets the card's t rule (band median -1.92 / -2.06, half-way
   line -2.14); dropping 1990-1999 deepens it (-4.00); 1978-1989 barely moves it (-2.90). The
   exact split of the band's slopes gives d 2000-2009 45% and 2010-2024 44%. By the card's
   labels, d 2000-2009 and d 2010-2024 each partly carry it (t rule only).
4. **On the t rule alone, three markets together remove it.** Hong Kong + Spain cross half-way (-1.89); adding
   Ireland leaves a band median of -1.39, no band shift at t <= -2, and a full shifted median of
   -0.16 (the whole lean gone). Post hoc, among all 210 pairs and 1,330 triples of markets only
   1.0% / 3.5% cross half-way, and these two sets are the most extreme of their size (they were
   picked as the top single movers, so that is partly by construction). The split of the band's
   slopes: HK 29%, ES 18%, IE 17%, JP 16%, AU 8%, all others <= 6%.
5. **The card's rank rule did not fire** (0 of the card's cells, 0.1% of all 1,330 triple
   drops): the band stays at or near the 14 lowest shifts (mean rank 7.5-9.3 in every cell; 9.3
   with FI dropped, 8.3 without the d 1990s, 7.9 without the d 2000s), even when the band median
   shrinks to -1.05 (five markets dropped). The card asked for both a t rule and that rank rule
   (band mean rank among the cell's own 40 shifted t moving half-way from 7.5 to 20.5). t_k is
   a smooth wave in k, so the rank tracks where the trough sits more than how deep it is; it was
   a poor design for this question. On the t rule alone (not the card's two-rule reading), the
   answer is **"a few markets (HK, ES, IE), in d 2000-2024"**.
6. **Where in those markets (post hoc, market x decade split):** Ireland 2010s 17%, Hong Kong
   2010s 15%, Hong Kong 2000s 13%, Finland 2000s 13%, Japan 1990s 11%, Spain 2010s 10%;
   Finland 1990s -11% (against). Splitting the band's slope by whether a row falls in any of
   panel-episodes-1's five windows (computed in the lead's review with its scratch script and
   recomputed in this lane, not in the committed code): Hong Kong +28.6% outside, none inside;
   Ireland +17.1% outside, +0.1% inside; Spain +13.8% outside, +4.5% inside; all markets 15.7%
   inside, mostly Japan (+12.3%). That is consistent with the episode drops leaving the band
   standing: its three main markets carry it through rows outside those windows.

Nothing here changes a verdict: W54 stays failed, W53 stays killed by R53. gate-null-5 (lean
ordinary, size kept), panel-episodes-1 (Japan 1990-98 carries a third to a half of the
medians' lean, not W54's band) and panel-cycle-1 (no slow outcome cycle behind the leans) stand.

## The card's cells

| Cell | rows | b | true t | rank of 41 | shifted median (SD) | band median | band t<=-2 | band mean rank |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| Base | 3,077 | -0.048 | -1.20 | 21 | -1.21 (1.34) | -3.07 | 14/14 | 7.5 |
| Drop HK | 2,956 | -0.045 | -1.06 | 17 | -0.77 (1.11) | -2.40 | 10/14 | 7.5 |
| Drop ES | 2,916 | -0.055 | -1.34 | 18 | -1.10 (1.31) | -2.69 | 12/14 | 7.5 |
| Drop IE | 3,001 | -0.026 | -0.52 | 23 | -0.76 (1.20) | -2.80 | 12/14 | 7.5 |
| Drop JP | 2,890 | -0.055 | -1.32 | 17 | -0.76 (1.52) | -2.95 | 12/14 | 7.5 |
| Drop FI | 2,941 | -0.043 | -1.18 | 27 | -2.23 (1.55) | -3.50 | 14/14 | 9.3 |
| Drop d 1978-1989 | 2,624 | -0.027 | -0.66 | 25 | -0.98 (1.18) | -2.90 | 13/14 | 7.6 |
| Drop d 1990-1999 | 2,487 | -0.031 | -0.86 | 27 | -2.40 (2.13) | -4.00 | 14/14 | 8.3 |
| Drop d 2000-2009 | 2,282 | -0.026 | -0.57 | 31 | -1.05 (0.85) | -1.92 | 6/14 | 7.9 |
| Drop d 2010-2024 | 1,838 | -0.127 | -1.27 | 14 | -0.28 (1.16) | -2.06 | 7/14 | 7.6 |
| Drop HK + ES | 2,795 | -0.053 | -1.19 | 14 | -0.59 (1.05) | -1.89 | 5/14 | 7.5 |
| Drop HK + ES + IE | 2,719 | -0.027 | -0.43 | 17 | -0.16 (0.83) | -1.39 | 0/14 | 7.5 |
| Drop HK + ES + IE + NL + US | 2,411 | -0.037 | -0.52 | 14 | -0.15 (0.70) | -1.05 | 0/14 | 7.6 |

All 21 single-market drops, the band t_k per drop and the remaining cells are in the results
file. Re-demeaning the dose without Hong Kong (cell 5) changes nothing beyond dropping its rows
(band median -2.37 against -2.40): Hong Kong works through its own rows, not through the other
markets' demeaned dose. The adopted diagnostic block (drop Japan 1990-98: true t -0.90, shifted
median -0.84, rank 20; within-market rho_k +0.06 to -0.15 over the band) is in the results file.

Beside the question (descriptive): the true t leans on Ireland (drop: -0.52) as
panel-episodes-1 found for the euro periphery, and without the 2010-2024 rows the true slope is
-0.127% per pp (t -1.27, rank 14), the early-years slope corp-credit-1 already showed.

## Reading

- The band is not a single country's story and not one decade's. On the t rule alone (not the
  card's two-rule reading, which says "spread"), it is about three markets with
  large, swinging corporate-credit-to-GDP ratios (two financial centres, Hong Kong and Ireland,
  and Spain) whose relative returns in the 2000s and 2010s were weak 6-9 years after their
  dose was high relative to the cross-section. Whether that is a credit-cycle lag or an
  accounting artefact of where multinational and mainland-linked corporate debt is booked
  (corp-credit-1 noted that financial-centre bookings move this dose) is not tested here.
- This fits gate-null-5's reading (a few slow country moves line up with any slow dose 6-9
  years earlier) and sharpens panel-episodes-1's (the alignment is not in the named crisis
  windows for W54). It is still a placebo: rho_k over the band is -0.15 to +0.06, so the band
  says nothing about the true dose's fit.
- Method note for future panel lanes (suggestion, not adopted): a rank of a band among its own
  shifted family barely sees the family shrink; a t-scale-free reading needs an outside reference
  (the surrogate family, or the share of random k-market drops, as in the post hoc table).

## Guess against result

The card guessed: no single market carries the band (55%; **right**); if one did, Japan
outside 1990-98, a Nordic market or a financial centre (IE, NL, HK, SG) (**the movers are HK and
IE with ES**, no single carrier); one decade carries it (35%; **not by the card's rule**, the
2000s and 2010s drops meet the t rule only), most likely the 1990s or 2000s (**the 2000s and
2010s; the 1990s go the other way**).

## Limits

- The post hoc ran twice: the second run (ea3fc01) only relabelled one column of the benchmark
  table (the percentile column's header and unit); the numbers are the same.

- One outcome panel and one dose; the band was chosen after corp-credit-1's run (that is the
  question, not a test).
- The rank rule was a poor design (above); the card's verdict is "spread". The "a few markets"
  reading is a relaxation chosen after the run: it rests on the t rule alone and on the post hoc
  k-market benchmark, and the DK t can be oversized on this panel
  (panel-cycle-1): the medians and drops are read as relative moves, not as significance.
- The cumulative order picks the largest single movers, so the cumulative cell moves the band
  more than a random set by construction; the post hoc benchmark shows how much more.
- The FWL split partials controls and dummies on each shift's full sample; shares are exact for
  the band's summed slope, not for the t's.

## Size and data

No download (0 bytes). Runtime: the card's run about 3 s, the post hoc benchmark about 90 s, on
cached files; one process.

## Rows in `tries.md`

Two `note` rows (the card's run, the post hoc check), none counted as a try of a strategy or a
gate.

## Next

1. **Do not redo**: leave-one-market/decade-out on W54's band (this lane).
2. **DEEPER**: the same leave-one-market-out and k-market benchmark on W53's and W56's leaning
   bands (k 27-33, 32-41), to see whether the same financial centres (HK, IE) carry every BIS
   panel lean; if so, a panel-gate drop-financial-centres cell would be the shown diagnostic.
3. **WIDER**: none from this lane.
