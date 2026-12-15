# Card: held-rows-rebuild-3 (cure check for the four held BEA rows W96, W97, W102 and W48)

Meta lane `held-rows-rebuild-3`, 2026-12-15 (UTC). Follows bea-fetch-1 (#583: the BEA interactive
tables for these four rows are in the local cache, today's vintage), held-rows-rebuild-1 (#561:
method for rebuilt rows; the cure bar) and gate-power-cure-1 (#554: how a cure is checked).
Descriptive and post hoc: **no new gate, no new test, no re-score, no verdict change, no change
to mechanisms, gates or the bar**. Committed and pushed **before** any number of this lane (no
dose built, no fit run on the BEA tables before this card).

## What is checked

Each of the four rows is a gate-power row held since gate-power-custody (#550) because the gate
read its BEA input through a P8 copy (p8-slip-2 / -3, p8-resource-1). The open route is now on
disk: BEA's own tables (`<cache>/bea-fetch-1/2026-12-09/tables/`, the table views' JSON answers,
read with `beafetch1.table_of` / `beafetch1.series`). This lane re-runs **each gate's original
design unchanged** (rows, outcome, controls, lags, dose rule, shifts, surrogate family, seed,
predicted side: the gate's own code) with the input series taken from the BEA tables instead of
the P8 copy, and asks whether the recorded numbers come out.

**Vintage.** The BEA tables are today's vintage (NIPA revised 2026-11-25, Fixed Assets
2026-09-30, 1AU2 2023-09-28). The gates also used today's vintage: their P8 copies were fetched
2026-12-02 (W48) and 2026-12-07 (W96, W97, W102), after every one of these revision dates
(bea-fetch-1, section 3). So the open route is the same BEA vintage; any difference would come
from how the P8 copies rounded, scaled or joined the numbers, not from revisions.

## Per row (design, open inputs, line mapping)

| Row | Original design (card; code) | Recorded (gate-power-2 capture, `results/gate-power.json`; gate record) | Open inputs (BEA table view, line, as labelled) | Mapping to the design |
|---|---|---|---|---|
| **W96** `wage-cover` | `cards/wide-58.md`; `wide58.py` (W96 part): D(m) = ln s(m-1) minus the mean of ln s over m-120 .. m-1, s = wages / PCE monthly; French Mkt-RF m+2; controls c12, c1, rv; NW 2; rows 1977-08 .. 2025-08; b > 0 | t = -0.0016578225555174805, n 577 (record: t -0.00, ranks 20 shifted, 24 iaaft (gating), 17 phase; FAIL) | `nipa-2.6-m` line 3 "Wages and salaries" (A576RC) and line 29 "Personal consumption expenditures" (DPCERC monthly), billions SAAR | month `YYYYMmm` -> the gate's month index; values as printed; `wage_dose` etc. unchanged; months after 2025-08 dropped by the gate's own `monthly()` |
| **W97** `shelter-share` | `cards/wide-59.md`; `wide59.py` (W97 part): D(m) = ln s(Y(m)), s = PCE housing / PCE annual, Y(m) the largest year with June of Y+1 <= m; Mkt-RF m+2; c12, c1, rv; NW 2; rows 1947-01 .. 2025-08; b < 0 | t = -1.415555777886991, n 944 (record: t -1.42, ranks 41 shifted, 4 phase (gating), 8 iaaft; FAIL) | `nipa-2.4.5-a` line 50 "Housing" (DHSGRC annual) and line 1 "Personal consumption expenditures" (DPCERC annual), billions | year `YYYY` -> the year key of `annual()`; `shelter_dose` unchanged |
| **W102** `public-capital` | `cards/wide-61.md`; `wide61.py` (W102 part): s(q) = gross government investment (q) / government net stock (year(q) - 1); q usable at m if its last month <= m-1 and m >= October of year(q); D(m) = ln s(latest usable q); Mkt-RF m+2; c12, c1, rv; NW 2; rows 1956-05 .. 2025-08; b > 0 | t = -0.051964389667443996, n 832 (record: t -0.05, ranks 4 shifted, 18 iaaft (gating), 24 phase; FAIL) | `nipa-3.9.5-q` line 3 "Gross investment" (A782RC; bea-fetch-1: footnote 2 "Gross government investment"), billions SAAR; `fa-7.1-a` line 1 "Government fixed assets" (yearend net stock), billions | quarter `YYYYQn` -> `qi(Y, n)`; year -> stock key. **The stock is multiplied by 1,000** (billions -> millions), the unit the P8 copy had (bea-fetch-1, wide-61), so the dose has the record's level; in exact arithmetic this constant does not change b or t |
| **W48** `inventory-build` | `cards/wide-31.md`; `wide31.py w48`: D = yoy log growth of real manufacturing and trade inventories minus its mean over the previous 60 months, re-indexed by 2; Mkt-RF m+4 .. m+15; NW 12; rows (card m) 1991-01 .. 2024-07; b < 0 | t = 0.5810431111825928, n 403 (record: t +0.58, ranks 26 shifted, 29 phase (gating); FAIL) | `underlying-1AU2-m` line 1 "Manufacturing and trade" (SIC, 1967-01 .. 1997-12) and `underlying-1BU-m` line 1 "Manufacturing and trade industries" (NAICS, 1997-01 .. 2026-09), millions of chained 2017 dollars | spliced by the rule below into one monthly level series I(m), 1967-01 .. 2025-10 (the gate's `LAST`); then `w48_dose`, `reindex`, `build`, `fit` unchanged |

**W48 splice rule (fixed here, before any number).** Ratio-link at 1997-01, the first NAICS
month: I(m) = 1BU(m) for m >= 1997-01; I(m) = 1AU2(m) x 1BU(1997-01) / 1AU2(1997-01) for
m <= 1996-12. So every growth rate inside 1967-01 .. 1996-12 is 1AU2's, every one from 1998-01 on
is 1BU's, and the twelve 1997 yoy growths link 1BU's 1997 month to the rescaled 1AU2 month a year
earlier. Only this rule decides W48's verdict. One other join is **shown, not deciding**:
ratio-link at 1997-12 (1BU from 1997-12, 1AU2 rescaled up to 1997-11). How the P8 copy was joined
is unknown and is **not** read off the P8 copy (that would be a use of P8 data beyond checking
the recorded number).

## The pass criterion ("reproduces" = cured)

As gate-power-cure-1 and DECISIONS 2026-12-09 ("a held power row is cured only when its open copy
reproduces the recorded t (gap < 1e-10 on the same rows)"), followed by held-rows-rebuild-1:

- **Cured** if and only if the open run gives **the same row months** as the recorded run and
  **|t_open - t_recorded| < 1e-10**, t_recorded the full-precision capture above.
- Same sign, or t within the record's two decimals, is **not** enough: it is reported, but such a
  row is "not cured" (it would at most be a rebuilt row, outside every aggregate, as W82-rb, W83-rb
  and W90-rb).
- The gate's ranks and pass flag on the open inputs are reported beside the recorded ones (they
  follow from the same design and seed); they do not decide the cure.

**Same rows.** The recorded row months come from one re-run of each gate on its P8 path with
`GRIMSTRADE_P8_REPRODUCE=<gate>` (the reproduction the P8 rule allows; it must give the recorded
t within 1e-10 first). From it only counts, t and the dose comparison below are kept; no P8 value
is printed or stored. All other steps run under the open audit with the flag unset.

If **not cured**, the record gives per row: both t's, both row counts, rows in common, rows only
in one, the number of common rows whose dose differs by more than 1e-12, the largest absolute
dose difference, and t_open on the common rows. The row stays held as #550 left it; no capture,
no draw, no power number.

If **cured**: the row is labelled "open copy, held-rows-rebuild-3"; the gate's loader is switched
to the BEA tables (the P8 path stays behind the flag, as `wide51` after a cure); gate-power-2's
capture and draws are re-run on the open copy (adapter and draws unchanged: main rule as
recorded, rule (d), r 0 / 0.5 / 1 / 2 / 4%, 1,000 draws, seed [4417, crc32(gid)]); and the
gate-power-2 aggregates are recomputed once with the row back in (`gpcustody_recompute.summary`
over #550's kept rows plus the cured rows), before and after stated in the record. If the draws
do not fit in this lane, they go to a named follow-up and the row stays held until they are done.
SUMMARY and BAR are not edited (summary lanes do that). No change to mechanisms, gates or bar in
any case: a cure changes only which power rows the gate-power aggregates count.

## Tries

As held-rows-rebuild-1: **one note row** in `tries.md` (no gate, nothing re-scored), naming every
row's result.

## Not done

No new download (everything is in bea-fetch-1's cache). No new gate. No as-known dose (one
vintage only). No P8-origin file opened outside the four flagged reproduction re-runs. Raw BEA
rows are never printed or committed; only our statistics.
