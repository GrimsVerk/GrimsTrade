# gate-power-5: with the cured rows W97 and W102 on R1's scale, the 75 kept gates had a median power of 2.2% at a pooled IR of 0.30 (0.7% at 0.15) and about 4.8 expected passes; still no row at 50%

Methods lane `gate-power-5`, 2026-12-15 (UTC), lead 4. A short follow-up to held-rows-cure-4
(#613). Branch from `main` 634f5f69, PR #615. Card [`cards/gate-power-5.md`](cards/gate-power-5.md),
a design note pushed before any number (e18d8433). **Post hoc by construction**: no gate,
nothing re-scored, no verdict, **no count change**, no download.

- Code: `research/lib/gatepower5.py` (power-floor-1's W96 steps, pointed at held-rows-cure-4's
  open-copy designs); tests `tests/test_gatepower5.py` (5, offline, made-up numbers).
- Numbers: [`results/gate-power-5.md`](results/gate-power-5.md) / `.json`. Per-design draws
  and c_syn in `<cache>/gate-power-5/` (not committed).

## Verdict, plainly

1. **R1 column (power-floor-1's aggregate), 73 to 75 rows.** On the lower reading against R1's
   value max(c_own, c_syn):

   | | rows | median at IR 0.30 | median at IR 0.15 | expected passes at 0.30 | at 0.15 | rows >= 50% |
   |---|---:|---:|---:|---:|---:|---:|
   | before (power-floor-1, #591) | 73 | 2.0% | 0.6% | 4.22 | 0.71 | 0 |
   | **after (W97, W102 in)** | **75** | **2.2%** | **0.7%** | **4.78** | **0.82** | 0 |

   Both new rows are above the old median, so the median moves up one place. The "before"
   aggregate recomputed from power-floor-1's recorded rows equals its recorded aggregate in every
   figure.
2. **The two rows** at IR 0.30 (0.15): **W97 31.6% (8.3%)**, **W102 24.2% (2.8%)**. W97 is
   third of the 75 (after W111 33.8% and W35 32.0%). Both are on the **mean-t reading alone**:
   the direct-Sharpe reading of their implied position never reaches IR 0.30 on the grid (it
   levels off at 0.17 for W97 and 0.08 for W102 at r 16%). power-floor-1's rule takes the reading
   that is present when the other does not reach the IR, as it did for six of the 73 rows (W62,
   W65, W68, W69, W71, W87). Without the two rows nothing changes from #591.
3. **gate-power-4's per-row aggregate line (#570), 91 to 93 rows:** median main-rule power at
   r 1% **42.3% to 43.1%**; expected passes at r 1% 43.3 to 44.6; realistic / moderate / large
   only 38 / 17 / 36 to 40 / 17 / 36. Per-row r scale: it overstates power on the pooled scale
   (R1). The "before" line equals the recorded one.
4. **SUMMARY moved** at its printed precision (2.0% / 0.6% / about 4.2 to 2.2% / 0.7% / about
   4.8). The power bullet of "What we know now" is updated with the date and the old figures
   (section 4).

## 1. Rows and method (as the card)

- **Designs:** held-rows-cure-4's pickles (`<cache>/held-rows-cure-4/designs/W97.pkl`,
  `W102.pkl`), built from BEA's release-archive files; no archive file, no P8 copy and no
  gate-power-2 file of these ids was opened.
- **Pooled draws:** `powerfloor1.draws_row` unchanged, coarse grid (r 0 .. 16%), 20,000
  shared-phase draws with each design's own seed; true-position t and the implied portfolio's
  annual Sharpe. Years from the design's period span: W97 78.7 (944 months), W102 69.3 (832).
- **Reproduction:** the count of the first 1,000 draws with t >= 3.19 at r 1% and 4% equals the
  recorded `bar_family` of `results/gate-power.json` exactly: W97 526 and 997, W102 420 and 1000.
- **c_syn:** `powerfloor1.syn_row` (100,000 synthetic null draws, own dose grid, own DK lags,
  market effects: one series, an intercept).
- **Fine grid:** not needed. IR 0.30 lies above the first coarse step on both readings for both
  rows (mean-t IR at r 0.25%: 0.185 and 0.182; direct 0.11 and 0.08).

| Gate | rows | years | c_own | c_syn | R1 value | IR at r 1%: mean-t / direct | (a) bar 0.15 / 0.30 | (b) c_own 0.15 / 0.30 | **(c) R1 0.15 / 0.30** |
|---|---:|---:|---:|---:|---:|---|---|---|---|
| W97 | 944 | 78.7 | 3.44 | 3.41 | 3.44 | 0.37 / 0.14 | 11.3 / 37.0 | 8.3 / 31.6 | **8.3 / 31.6** |
| W102 | 832 | 69.3 | 2.83 | 3.23 | 3.23 | 0.37 / 0.08 | 2.9 / 24.6 | 6.6 / 37.0 | **2.8 / 24.2** |

Power in %, lower of the two readings. W102's real-null value (2.83) is below the bar; the floor
binds and lifts it to 3.23, above the bar. So the floor now binds in **29 of 75** rows (28 of
73), and **8** rows whose real-null value was at or below the bar have R1's value above it (7).
W97's real-null value is above its synthetic one, so the floor does not bind. For W97 at IR 0.15
the direct reading is higher (61.1%) than the mean-t one, so the mean-t one counts there too.

## 2. R1 aggregate, every rule (lower reading)

| pooled IR | rule | rows | >= 50% before / after | median before / after | expected before / after |
|---:|---|---:|---|---|---|
| 0.15 | (a) bar 3.209 | 73 / 75 | 0 / 0 | 3.9 / 3.9 | 3.93 / 4.07 |
| 0.15 | (b) c_own | 73 / 75 | 0 / 0 | 0.7 / 0.7 | 1.11 / 1.26 |
| 0.15 | **(c) R1 value** | 73 / 75 | 0 / 0 | **0.6 / 0.7** | **0.71 / 0.82** |
| 0.30 | (a) bar 3.209 | 73 / 75 | 2 / 2 | 12.9 / 13.2 | 11.16 / 11.78 |
| 0.30 | (b) c_own | 73 / 75 | 1 / 1 | 3.0 / 3.5 | 5.68 / 6.37 |
| 0.30 | **(c) R1 value** | 73 / 75 | 0 / 0 | **2.0 / 2.2** | **4.22 / 4.78** |

Classes on rule (c): all 75 "large only"; no row reaches 70% at IR 0.30 under any rule. Median
R1 critical value 4.01 to 4.00.

## 3. gate-power-4's per-row aggregate line

`gatepower4.aggregate` over `kept_prev()` and gate-power-4's six recorded rows (91, equal to
the recorded `aggregate_with_gate_power_4`), then with held-rows-cure-4's two open-copy rows
(which equal the recorded rows in every figure):

| | rows | median at r 0 / 0.5 / 1 / 2 / 4% | expected passes at r 0 / 0.5 / 1 / 2 / 4% | realistic / moderate / large only | size > 6% |
|---|---:|---|---|---|---:|
| before | 91 | 4.2 / 28.4 / 42.3 / 65.8 / 89.6 | 5.0 / 31.3 / 43.3 / 57.5 / 70.4 | 38 / 17 / 36 | 27 |
| after | 93 | 4.1 / 28.4 / **43.1** / 66.1 / 89.6 | 5.0 / 32.1 / 44.6 / 59.1 / 72.3 | 40 / 17 / 36 | 27 |

## 4. SUMMARY

The power bullet of "What we know now" printed 73 rows, 2.0% at IR 0.30, 0.6% at 0.15, about
4.2 expected passes (0.7 at 0.15), the best rows and 12.9% at the bar. At that precision the
figures move to 75 rows, 2.2%, 0.7%, about 4.8 (0.8), W97 among the best rows, 13.2%. The bullet
now carries these, with "figures updated 2026-12-15 by gate-power-5" and the old figures. The
reading does not change: no row at 50%, the record still nearly silent on paper-size effects.
Other SUMMARY lines were not edited: "median power 2%" (still 2% at that precision) and the
gate-power paragraph's "28 of the 73 rows ... all 7" and per-row "91 rows, 42.3%", which quote
power-floor-1 and gate-power-4 as recorded (summary lanes: 29 of 75, 8; 93 rows, 43.1%). The
layman guide (section 4: "73 past gates", "about 2%", "under 1%", "only about 4") was not edited
either; at its precision only "73" (75) and "about 4" (about 5) move.

Dated note 2026-12-15 (lead's request before review): the places listed above are now updated
too, each dated: the gate-power paragraph (29 of 75, 8; 93 rows, 43.1%) and the layman guide
(75 past gates, about 4 to 5). The power bullet also carries the low bound beside the rule's
figure (R2): if W97 and W102 count as 0, median 1.9% and about 4.2 passes (section "Limits").

## P8 rule and CPU

Every run (draws and c_syn, report) was under the open audit
(`uv run --with openpyxl python -I research/lib/p8audit.py research/lib/gatepower5.py ...`)
with `GRIMSTRADE_P8_REPRODUCE` unset: exit 0, no refusal. Files read: the two open-copy pickles,
this lane's own cache outputs, and committed result files. Three worker processes at most, one
BLAS thread each, no GPU; the draws and c_syn took about 5 seconds.

## Limits

power-floor-1's limits carry over (c_syn a floor with synthetic noise, dose only; t only, no
rank or #284 condition; a lag-0 linear plant; power interpolated linearly in IR). For these two
rows the direct-Sharpe reading never reaches IR 0.30, so their figures rest on the mean-t
reading alone. The R1 rule takes that reading. Among the 67 of power-floor-1's rows where both
readings reach 0.30 (rule (c)), the mean-t one is the higher in 30 and the lower in 37. So no
direction of error is claimed for the two figures. A reading that never reaches the IR could
also be read as power near zero. Under that reading (both rows at 0) the 75 rows would have
median 1.9% at IR 0.30 (0.6% at 0.15) and 4.2 (0.7) expected passes. That is not the method
the card fixed, so it is given only as a bound.

## Rows in `tries.md`

One note row (no gate, nothing re-scored), as #589, #613 and power-floor-1 each added for new
post hoc power figures. The card said none was planned; the precedent the brief names (#589,
#613) has one note row each, so one is added.
