# par-carry-1: R76, curve carry on the par-priced countries JP, SE, DE, NO (fails: t +1.25; not confirmed)

Lane `par-carry-1` (DEEPER), 2026-12-03 (UTC, from about 07:26). Next-steps queue 16(h2a), from
wide-47 (#316): W76's carry design on a cross-section whose curves are all priced the same way
(par), with #284's S-null kill condition. Branch `par-carry-1` (from `main` b4d614f). Research
only: fake money, keyless cached data (no download), no change to the gym, the daily runner or the
live strategies. Train only: no curve or return after 2025-09.

- Card [`cards/par-carry-1.md`](cards/par-carry-1.md), pushed before any number (2fcc702,
  07:29:00 UTC, with the next-steps "in flight" line).
- Code `research/lib/parcarry1.py` (reuses `wide47.carry`, `trades`, `rows_gap`, `clean_shift`)
  and offline tests `tests/test_parcarry1.py` (4: par carry equals the par trade's return when
  yields do not move; panel and seeds; grouped relative never mixes groups; winsorise and jump
  count) pushed before the dry run (dc7aba3, 07:30:23 UTC). One dry run, then the one real run
  (8 seconds), no code change in between or after.
- Output [`results/par-carry.md`](results/par-carry.md) (dry run:
  [`results/par-carry-dry.md`](results/par-carry-dry.md)).

## Label: R76, one more gate under `ts-carry`'s mechanism

The card decided **R76**, not a new W number: same mechanism, dose, outcome, controls, fit and
null families as W76, only the sample (four other countries) and the pricing (par for all) change,
as W76's card fixed for "R76" and wide-47's record named it. Unlike R32-R73 it ran after a
**fail** (W76 failed on the S-null condition alone), as a confirmation test on markets W76 did not
use, so it carried W76's full five-condition gate, S kill included. W76's verdict could not flip
either way.

## Data

zc-curve-1's cache (`zccurve1.curve`): JP (MoF par), SE (Riksbank benchmarks), DE (Riksbank
foreign benchmarks), NO (Norges Bank synthetic par to 2018-12, generic from 2019-01); W66's cached
3-month rates (`inflmemxc1.load()`; DE from 1950, JP 1953, NO 1979, SE 1955). 5-year and 10-year
month-end yields; trade months DE 1987-03, JP 1986-08, NO 1985-04, SE 1987-02, all to 2025-09.

**Dry run.** 1,616 gate rows 1991-01 .. 2024-08 (404 per country; W70's smaller DE/NO counts came
from its dose, as the card expected). Pooled within-country lag-1 acf of D 0.833: **IAAFT gates**.
D SD 0.392 pp a year (W76's zero carry: 0.893); outcome SD 1.93% (W76: 2.66%). Par carry and the
5y-10y par slope correlate **-0.05** (W76's zero carry and slope: -0.52); par carry is about the
slope minus (h - 1) x (y5 - r), so the cash leg dominates its cross-country variation. Monthly
trade returns beyond 5 SD: DE 1, JP 1, NO 0, SE 0 (benchmark switches are not a large part of the
returns). Clean shifts k 25..103: all clean.

## R76: fails (t +1.25 < 2; "not confirmed" by the card's reading rule)

**R76: b +0.396% over twelve months per pp a year of relative carry (+0.155% per SD of 0.392), DK
t +1.25, 1,616 rows; rank of t 12 of 41 clean shifted calendars and 9 of 41 IAAFT surrogates (both
gating); shared-phase S null (1,000 draws, seed 7679): percentile 82.4, P(|t| >= 2) 14.1%, 95% |t|
2.69. FAIL** on conditions 2 (t >= 2), 3 and 4 (ranks) and 5 (S); condition 1 (b > 0) holds.
Kill-only in any case (1/41 = 0.024 > 0.00079).

Nulls: shifted SD 0.91, median +0.52, 15% past |2| (t_k +2.3 to +2.6 at k 25-29 and +2.0 to +3.0
at k 59-65, rho_k +0.04 to +0.08 and -0.10 to -0.15: the same wave in k that W76's shifted family
showed); IAAFT SD 1.27, median +0.02, 12% past |2|; S null 14.1% past |2| (95% |t| 2.69; W76:
18.7%, 2.99): **the four-country DK t is oversized again**, by a factor of about 2.8 at |t| = 2.

| Cell (% over twelve months per pp a year of carry) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +0.396 | **+1.25** | 1616 |
| 1. No controls | +0.169 | +0.51 | 1616 |
| 2. No country dummies (constant) | +0.628 | +1.98 | 1616 |
| 3. No skip: outcome m+1 .. m+12 | +0.573 | +1.81 | 1616 |
| 4a. Rows 1991-01 .. 2007-12 | +0.577 | +1.32 | 816 |
| 4b. Rows 2008-01 .. 2024-08 | +0.161 | +0.40 | 800 |
| 5. Without rows 2020-01 .. 2023-12 | +0.547 | +1.81 | 1424 |
| 6. Value dose: relative 5y-10y par slope | +3.948 | +4.48 | 1616 |
| 7. Carry own-detrended (60 months), demeaned | -0.062 | -0.17 | 1573 |
| 8. Without DE / JP / NO / SE | +0.393 / +0.890 / +0.217 / +0.347 | +0.94 / +1.96 / +0.37 / +0.78 | 1212 each |
| 9. Fama-MacBeth (monthly slopes, 4 countries, NW 12; 404 months) | +0.246 | +0.56 | - |
| 11. Data faults: trade returns winsorised 1/99% per country | +0.287 | +0.91 | 1616 |
| 12. Pooled 8 (par 4 + W76's zero 4, relative and demeaned within each group) | +0.737 | +3.02 | 3230 |

Per country (local trade on own carry, NW 18; time-series, uncalibrated): DE +0.35, **JP +2.50**,
NO -1.34, SE -1.35. Diagnostic block (`panelnull.diagnostic_block`): dropping Japan 1990-98 t
+1.34, dropping the 2008-09 outcome months t +1.21 (shifted median +0.52 -> +0.21).

**Reading (card's rule: "FAIL with t < 2 and b > 0").** Not confirmed. On a second, pricing-
consistent four-country panel the carry slope keeps W76's sign but is half its size per unit
of carry (b +0.40 vs +0.75), well inside every null (shifted rank 12, IAAFT rank 9, S percentile
82), weaker after 2008 (+0.40), absent without controls (+0.51), gone when carry is measured
against its own past (-0.17), and two of four countries go the other way country by country.
By the card, W76's slope is read as a **zero-curve-sample result (or W76-sample chance)**, and
**curve carry as a dose is closed on these keyless panels** (the four zero curves and the four par
curves). W76 stays FAIL.

Shown cells with larger t are not passes (forking paths), and two need saying:
- **Cell 12, pooled 8, t +3.02**: it adds W76's own rows (t +2.67 there), so it is not independent
  evidence, and it has no S null (with eight countries in two groups of four the DK size is
  unknown; the four-country S nulls give 95% |t| 2.69-2.99). Not a lead.
- **Cell 6, value dose (relative 5y-10y par slope), t +4.48**; W76's same cell gave +2.89 on the
  zero curves. Two shown cells on two panels with the same sign is the only pattern here worth a
  card, but it was looked at after the fact both times, has no S null (the slope is slower than
  carry; the oversize is likely larger), and slope level with country dummies is close to
  "the trade's own past mean-reversion" (a high relative slope today tends to be followed by
  flattening; the controls hold only past returns). Follow-up below, not a lead.

## Guess against result

The card guessed t between -1.0 and +2.5 (**right**: +1.25), shifted rank middle-to-upper (**right**:
12), S 95% |t| 2.5-3.2 (**right**: 2.69), pass 4% (no pass, right).

## Caveats

- Par legs: no roll-down, constant-maturity par bonds repriced at the next month's yield; carry is
  coupon accrual minus cash, so carry differences across countries are mostly short-rate
  differences (corr with the slope -0.05); W76's zero carry was a different signal in that sense
  (corr -0.52 with the slope). "Not confirmed" is therefore partly "a different carry measure";
  the card fixed this measure in advance (W76's card did too).
- Riksbank benchmark switches (SE, DE) are not checked switch by switch; the 5-SD jump count (DE 1,
  JP 1) and the winsorised cell (t +0.91) say they do not drive the result.
- DE's Riksbank series are third-party (Refinitiv) data with unchecked reuse terms (zc-curve-1);
  statistics only are published here, no levels.
- With four countries the relative outcome of one country is minus a third of the others' sum: the
  same thin cross-section as W76 (S null 14.1% past |2|).

## Count

R76 counts as **one more gate under `ts-carry`'s mechanism** (as R32, R36, R45, R53 and R73 were
counted under their gates' mechanisms): **127 mechanisms (unchanged), 29 tested by a strategy,
none passed; 75 gates (on `main` after W76, #316/#318: main's 74 plus R76), five kill-only
passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 / 127 =
0.00079.** One row in `research/tries.md`. (`ledger/tries.jsonl` lives on the paper-trail branch
for strategies; research gates are registered through `research/tries.md`, from which summary
lanes regenerate `research/register/`.)

## Follow-ups

- **DEEPER (method, existing 16(h2b))**: the four-country DK size, now with two doses on two
  four-country panels (S null 18.7% and 14.1% past |2|): a cross-section-size grid before any
  more four-country panel gates.
- **DEEPER**: curve **value** (relative 5y-10y slope, W76 cell 6 t +2.89, R76 cell 6 t +4.48, both
  shown, post hoc) as its own carded gate with the S null, written knowing both cells: one panel
  as the gate, the other as its replication fixed in advance, plus the own-past-return control
  that separates "slope predicts" from "the trade mean-reverts"; check whether a sign of the same
  kind exists in Brooks and Moskowitz (value = slope against its own history) before calling it
  value. Low prior after the two carry tests; it is the only pattern left in this design.
- **WIDER (existing)**: further keyless zero curves (ECB AAA, Norges Bank's zero from 2015,
  bootstrapped JGB) to widen the cross-section beyond four per pricing group.
