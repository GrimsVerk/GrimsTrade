# aqr-century-bar-1: no AQR century style premium beats AQR's own trend after publication; 16 of 43 are cleaner negatives, the rest too short to say; trend plus the styles adds only before costs

Lane `aqr-century-bar-1`, 2026-12-08 (UTC). Branch `aqr-century-bar-1` from `main` 97935fd1,
PR #421. Research only, CPU, no network: two cached AQR workbooks, 0 bytes downloaded, no Yahoo
or FRED request. Licensed data (AQR data library: local research use, no redistribution): code
read the files; this record and the results show statistics only; no raw row was printed,
logged or committed.

- Card [`cards/aqr-century-bar-1.md`](cards/aqr-century-bar-1.md), pushed before any number
  (08f58f17, not amended).
- Code `research/lib/aqrcentury1.py` and offline tests `tests/test_aqrcentury1.py` (11), pushed
  before the run (10dc72f3). One run: `uv run python -I research/lib/aqrcentury1.py --log`
  (about 1 s).
- Tables: [`results/aqr-century-bar-1.md`](results/aqr-century-bar-1.md); every number in
  `results/aqr-century-bar-1.json`.
- Data: AQR, "Century of Factor Premia, monthly" (an updated and extended version of the
  portfolios of Ilmanen, Israel, Lee, Moskowitz and Thapar 2021, "How Do Factor Premia Vary
  Over Time? A Century of Evidence", Journal of Investment Management 19(4)), pin
  `snaps.DW3_AQR_PIN` (data-wide-3, #401); AQR, "Time Series Momentum: Factors, Monthly"
  (Moskowitz, Ooi and Pedersen 2012, JFE 104(2), updated by AQR), survey-5's cached copy.
  Source: AQR Capital Management, www.aqr.com.
- Terms: AQR's terms forbid reproduction and redistribution; the CoS ruled the AQR data sets
  free and open for this project's non-commercial, no-republication use (2026-12-08 05:42 UTC),
  so they are named here. Their files are never committed; only statistics computed here are.

## In plain words

AQR publishes a century of long-short "style" returns (value, momentum, carry and defensive
in US and international stocks, stock indices, government bonds, currencies and commodities,
and their mixes). Each was scored only on the years **after** its style was first published,
against AQR's own trend-following series on the same kind of market, after costs. None comes
close to the bar for a new pick (z 4.72); none even reaches the easier "real effect" bar
(3.18). For 16 of the 43 candidates the data are precise enough to rule out an edge of the size
a pick needs; most others have post-publication windows of 7-12 years, too short to say
anything. Mixing all styles with trend helps before costs (z +2.76) and nearly not at all after
them (z +1.20); a style book alone does no better than trend after costs. The same picture as
the BSV lane (1800-2016) and `xs-century-1`, now on AQR's own published series and the years
after publication.

## Question and method (the card's, as run)

43 candidates: the 40 non-market columns of AQR's Century sheet (Value 9, Momentum 9, Carry 6,
Defensive 7, Multi-style 9) and 3 fixed inverse-volatility combinations (`C1 styles-iv`: the
20 class-level single styles, each entering after its publication; `C2 aggregates-iv`: the 4
"All asset classes" styles; `C3 trend-plus-styles`: half the risk in `TSMOM`, half in C1).
Comparator: AQR's TSMOM of the same class (stock selection and equity indices against
`TSMOM^EQ`; `^FI`, `^FX`, `^CM`; aggregates and combinations against `TSMOM`). Window P (decides):
from January after the style's first journal publication (card table; 1985-01 at the earliest,
the yardstick's start) to 2025-10. Costs: macro classes T x c / s (bsv-bar-1's priors), stock
selection Sharpe drags 0.05 / 0.50 / 0.20 (value / momentum / defensive; xs-century-1's
Novy-Marx-Velikov basis), composites by bsv-bar-1's MA rule. Statistic: d = SR(cand) - SR(comp)
on common months, SE the larger of a paired stationary bootstrap (block 12, 2,000 draws) and
Jobson-Korkie/Memmel; pick bar z >= 4.72, mechanism bar 3.18; cleaner negative d + 1.645 SE <
+0.31, strong below 0.

## Results (window P, 1x costs)

| Family | N | P starts | z >= 1.645 / 3.18 / 4.72 (1x) | gross | 2x | best (z, d) | strong / cleaner / undecided | d > 0 on 2017-2025 |
|---|---:|---|---|---|---|---|---|---:|
| Value | 9 | 1985-2014 | 0/0/0 | 0/0/0 | 0/0/0 | Commodities (+0.74, +0.38) | 1/2/6 | 5 of 9 |
| Momentum | 9 | 1994-2014 | 0/0/0 | 0/0/0 | 0/0/0 | Intl stocks (-0.26, -0.07) | 1/6/2 | 3 of 9 |
| Carry | 6 | 1985-2019 | 0/0/0 | 0/0/0 | 0/0/0 | Commodities (+0.56, +0.16) | 0/2/4 | 2 of 6 |
| Defensive | 7 | 1985-2015 | 2/0/0 | 2/1/0 | 1/0/0 | Intl stocks (+2.77, +1.06) | 0/1/6 | 5 of 7 |
| Multi-style | 9 | 1994-2019 | 1/0/0 | 2/2/1 | 0/0/0 | Intl stocks (+3.03, +1.14; post hoc reading in 2 below) | 0/2/7 | 5 of 9 |
| Combinations | 3 | 1994-2014 | 0/0/0 | 1/0/0 | 0/0/0 | C3 (+1.20, +0.16) | 0/1/2 | 0 of 3 |

| Combination | Months | SR cand | SR TSMOM | rho | d | z 1x | z gross | z 2x | alpha IR (NW t) | Negative |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| C1 styles-iv | 382 (1994-01..) | 0.69 | 0.74 | +0.28 | -0.05 | -0.23 | +1.37 | -1.75 | +0.50 (+2.66) | cleaner negative |
| C2 aggregates-iv | 142 (2014-01..) | 0.19 | 0.20 | +0.19 | -0.00 | -0.01 | +0.73 | -0.82 | +0.16 (+0.60) | undecided |
| C3 trend-plus-styles | 358 (1996-01..) | 0.91 | 0.75 | +0.74 | +0.16 | +1.20 | +2.76 | -0.42 | +0.53 (+2.98) | undecided |

Comparators 1985-01..2025-10 at 1x: `TSMOM` Sharpe 0.92, `^CM` 0.60, `^EQ` 0.53, `^FI` 0.58,
`^FX` 0.52.

**Verdict by the card: 43 fails, no near, no pass.** Strong cleaner negatives: US stock value
(d -0.48, bound -0.06; 41 years) and US stock momentum (d -0.64, bound -0.27; 32 years).
Cleaner negatives (14): equity-index value, all-stock-selection value, fixed-income, currency,
commodity, all-stock-selection, all-macro and all-asset momentum, fixed-income and currency
carry, fixed-income defensive, US and fixed-income multi-style, and `C1`. Undecided: 27.

Other windows (reported): 2017-2025 (R1) d > 0 for 20 of 40 single series and for none of the
combinations; best R1 z +2.61 (Intl multi-style). 2019-2025 (R2) best z +2.46 (the same). Full
overlap 1985-2025 (R3, partly in-sample): best z +1.53 (Intl multi-style), none at 3.18.

## What it means

1. **Single styles do not beat trend on their own markets after publication.** 28 of 40 single
   series have d < 0. The long windows decide: US value and US momentum are ruled out against
   equity-index trend outright; for 13 more the data rule out an edge of +0.31. The rest have
   7-12 years of post-publication data (carry and every aggregate that contains carry from
   2019, defensive from 2015, macro value from 2014), and at that length a pick needs d of
   about 1.6-2.5: the card's power section expected this.
2. **The best single series is international stock selection** (defensive z +2.77, multi-style
   +3.03 over 2015-01..2025-10, 130 months), short of the mechanism bar at the card's costs and
   above the pick bar only gross (multi-style 4.77). Two things make it weaker than it looks:
   the card charges international stocks US costs (Limits; real costs are higher), and the
   window starts with Frazzini-Pedersen 2014, a date that falls in a decade when trend itself
   was weak (`TSMOM` Sharpe 0.20 over 2014-2025). Read post hoc; it decides nothing.
3. **Diversification is real before costs and small after them.** `C3` (trend plus the
   post-publication style book) has an alpha t of +2.98 against `TSMOM` and a gross z of +2.76,
   but costs take most of it: z +1.20 at 1x, -0.42 at 2x, and negative on 2017-2025. The style
   book alone (`C1`, Sharpe 1.07 gross) loses 0.38 of Sharpe to costs at 1x, because costs add
   up across 20 books at their own notional while risk diversifies. This is bsv-bar-1's
   trend-plus-styles result (z +3.80 over 217 years) on a 30-year post-publication window,
   where the same per-year gain could not reach the bar (card: about z 1.4 expected).
4. **Same verdict as xs-century-1 (#170) with no construction choices of ours.** Stock momentum
   dies on costs again (US momentum gross z -0.76, 1x -2.80); what survives costs is small.

## Counting (lead's call after review, Desktop lead 2026-12-07, reversible by the owner)

- 19 rows in `tries.md`: 5 `baseline` (TSMOM series), 5 `search` (one per family, "counts as N
  tries": 9 + 9 + 6 + 7 + 9 = 40), 3 `variant` (C1-C3) and 6 `robustness` (gross and 2x of the
  combinations). **Accepted as proposed: N + 43** (the 5 family `search` rows, 40, plus the 3
  `variant` rows). Duplicate: "All Macro Carry" and "All asset classes Carry" are the same
  series in the file (maximum absolute difference 0; carry exists only in the macro classes), so
  39 distinct single series; the carded 40 stay in N, the duplicate is noted only.
- **No new mechanism, no gate.** Value, momentum and carry are counted mechanisms; defensive
  (low beta) counts under the BAB mechanism, counted new by bsv-bar-1 (#416, merged); not
  counted twice. Counts on main after #416 (recounted on the merged head): **139 mechanisms, 30
  tested by a strategy, none passed; 105 gates; bar 0.10 / 139 = 0.00072** (mechanism-bar z
  3.19; the card's 3.18 changes no verdict, the best z is +3.03). Count note in `tries.md`.

## Review (2026-12-08)

Independent review: push order checked (card 01:19 UTC, code 05:25:24, results 05:25:50; the
module unchanged since). A re-run from the cache reproduces `C3` (z +1.195 at 1x, +2.762 gross),
US stock momentum (z -2.803, gross -0.758), Intl multi-style (z +3.026) and currency carry
(z -0.554) exactly; an independent plain-numpy Sharpe difference for `C3` matches (d +0.161).
The duplicate carry series is confirmed (maximum absolute difference 0, same months).
Publication years spot-checked: OSAP's SignalDoc gives Stattman 1980, Jegadeesh-Titman 1993,
Frazzini-Pedersen 2014; Rouwenhorst 1998, Capaul-Rowley-Sharpe 1993, Asness-Liew-Stevens 1997,
Okunev-White 2003, Erb-Harvey 2006, Fama 1984 and KMPV 2018 match the journals. Judgement
left open: earlier international low-risk papers (Blitz and van Vliet 2007) would move Intl
defensive's start to 2008 and lengthen its window (its z could move either way; not re-run,
post hoc); the two strong cleaner negatives (US value, US momentum) rest on dates that are not
in doubt. Merged main (tries.md and ideas.md: both sides
kept, main's rows first).

## Limits

- **AQR constructs and revises these series.** AQR "reconstructs the full history each time
  the portfolios are updated"; this is the 2026-12-08 vintage. The post-publication months were
  built later with today's methods and data, not as they would have been published at the time;
  a true out-of-sample record would use vintages.
- **Backfill**: the Century series before the original paper's sample are reconstructed from
  historical sources; post-1985 data are mostly modern, so window P is the cleaner part.
- **Survivorship**: the instruments are the futures, countries and currencies with data today.
- **Comparator**: AQR's long-short, vol-scaled 12-month TSMOM, not the repo's long-or-cash
  `tsmom12` on six ETFs; stock-selection premia have no same-instrument trend (equity-index
  trend used).
- **Costs are priors**: no turnover is published. Stock momentum's 0.50 drag decides its
  verdict; international stocks carry US costs; TSMOM's per-instrument vol scaling probably
  trades more than T = 3.
- **Publication dates** are this lane's reading of the literature, offline (OSAP's SignalDoc
  confirms three of them); a later date shortens the window and widens the SE.
- **Short windows**: 27 of 43 candidates are undecided by width alone.
- AQR's other cached sets (VME, HML Devil, BAB daily, momentum indices) overlap the Century
  series and were not scored.

## Follow-ups (lead's calls, Desktop lead 2026-12-07)

- WIDER: international stock selection (defensive, multi-style) with international cost
  estimates and the JKP country factors (`jkp-bar-1`) as an independent copy. The idea is post
  hoc: it needs its own card later; low priority.
- DEEPER: measured turnover for a trend-plus-styles book (the cost multiple, not the premium,
  decides it): covered by `bsv-turnover-1` (bsv-bar-1's follow-up, running); no new lane.
- DEEPER: an AQR vintage comparison (an older Century download, if one exists in an archive
  that allows it) to measure how much revision moves post-publication Sharpe ratios: noted
  only, not queued.
