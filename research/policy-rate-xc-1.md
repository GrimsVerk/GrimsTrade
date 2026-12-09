# policy-rate-xc-1: PRX1 fails, narrowly: markets did earn less in the month after their central bank had been hiking (57 markets, 1996-2025, b -0.345 % a month, DK t -2.07, calendar rank 2 of 41), but the shared-phase joint null's 95% |t| is 2.14, so the #284 condition is missed; `fed-hiking`'s mechanism stays dead

Lane `policy-rate-xc-1`, 2026-12-09 (UTC). Branch `policy-rate-xc-1` from `main` 85dd8759
(#513), PR #515. Rank 4 of `ideas-triage-3.md` (`policy-rate-xc`) with its "needs a fetch" note
(the full BIS policy-rate set). Research only: fake money, open data, no change to the runner.

**Verdict: FAIL (kill-only gate, one condition missed). +1 gate under `fed-hiking`'s mechanism
(gate **W126**, card label "W-new"; number given by the lead at review), no new mechanism.
Dead, no re-run.**

## Step 1

- **(a) Host and terms: open.** `data.bis.org/robots.txt` (real file, saved, sha256 db683336...):
  `User-agent: *` `Allow: /`, only query-parameter paths disallowed, no AI agent named; not Tier 1
  or 2. Terms (`data.bis.org/help/legal`, saved): "The use of the statistics is unrestricted,
  provided that: if the statistics are reproduced, the BIS must be cited ... as the source";
  site terms: "Users may download, display, print out, photocopy or redistribute any BIS Material
  for non-commercial purposes." Passes the source test. Cite BIS. No CoS browser item needed.
- **(b) Fetch:** one request, `WS_CBPOL_csv_flat.zip` (4.2 MB, sha256 780aa015...) into
  `<cache>/policy-rate-xc-1/2026-12-09/` with a manifest (robots and terms copies included).
  Never committed. 49 areas with a monthly end-of-period series; 57 JKP markets get a rate (euro
  members from the euro-area rate after joining). 53 cells hold the string "NaN" (AR 2001, HR
  2017-2022): skipped as missing (see "Runs").
- **(c) Power guard: passes, on the design with month effects** (card, pushed 133d953c before
  any outcome number; figures after the NaN fix in brackets). At IR 0.30: month-demeaned dose,
  participation ratio 6.64 [6.65] of 57, N_eff 197 [198]: **0.758 [0.759]**; mean-correlation
  formula on the demeaned dose 1.00. Raw dose (no month effects): 0.236 [0.234] (formula, 2.7
  effective markets) or 0.533 [0.536] (participation ratio): would fail. Every earlier test of
  `fed-hiking`'s mechanism (a strategy-tested mechanism, no W gate), same method, US dose:
  0.006-0.162, best deep-1 `hike-and@idx` 1962-2025 (0.162). 0.759 >= 0.70 and >= 0.32.
  Full tables: the card and `results/policy-rate-xc-1-step1.md`.
- **Finding for the queue:** cross-country rate cycles are so common (mean pairwise correlation
  of the raw hike flag 0.36) that more markets do not add power for a time-series reading; only
  the month effects (a country-relative claim) do. Triage-3's "0.36 -> 0.75" holds only in that
  form.

## Results (`results/policy-rate-xc-1.md`)

| Item | Value |
|---|---|
| Rows | 17,445 market-months, 357 months (dose months 1996-01 .. 2025-09), 57 markets; hiking months 19.6% |
| **b, DK t** | **-0.345 % a month in a hiking month, DK t -2.07** (predicted b < 0) |
| Calendars (40 earlier-dose, s 25..103) | **rank 2 of 41** (median +0.14, 5/95% -1.54/+2.12, extremes -3.28/+3.88) |
| Shared-phase joint null (#284, 1,000, seed 1209) | median -0.02, SD 1.07, 5% -1.75, **95% abs t 2.14**; true t at percentile 2.8 |
| Conditions | 1 yes, 2 yes, 3 yes, **4 NO** (t below the 5% quantile, but abs t 2.07 < 2.14) |
| **Verdict** | **FAIL** |

Shown cells (never gating): no controls -1.71; without the rate level -1.59; country effects only
(no month effects) -2.00 (b -0.73); three-state dose -1.10; Jensen-Mercer-Johnson's "last change
a cut" +0.53 (predicted > 0, b +0.065); developed -2.17, emerging -1.92; dose months 1986-1995
(seen) +0.97, wrong sign; without rates above 20% -1.31; one euro-area dose (other euro members
dropped) -2.55; DK lags 2 -1.89, 24 -2.02; each market alone, b < 0 in 40 of 57.

## Reading

- **A near miss, not a find.** The sign is the predicted one and t clears -2 with a top-2
  calendar rank, but a binary, persistent dose shared in phase across markets has a wide null
  (95% abs t 2.14, P(abs t >= 2) 6.7% under the null), and the true t is inside it. A kill-only
  gate needs all four conditions; it misses one.
- **The pieces do not agree.** The paper's own dose (last change a cut) gives nothing (t +0.53),
  the three-state dose is weaker (-1.10), and the seen years 1986-1995 have the wrong sign. The
  hike flag's result rests on the controls (without the rate-level control t -1.59; with none
  -1.71) and on the threshold rule from `fed-hiking`.
- **Most negative where the euro area is counted once** (-2.55): the 20 euro members sharing one
  dose add rows, not information. Post hoc, decides nothing.
- **Effect size:** -0.35 % a month (about -4 % a year) in hiking months relative to the other
  markets: large for a relative premium, which also says it is noisy.

## Runs (stated in full)

1. **Launch 1** (04:05 UTC): stopped by its own PID after about 4 minutes, before any output.
   `partisanxc1.demean_fe`'s alternating projections converge too slowly on this unbalanced
   panel. Replaced by the exact projection on the country and month dummies (QR;
   `tests/test_policyratexc1.py` checks it equals the converged alternating projections).
2. **Launch 2** (04:10 UTC): complete, but the 53 BIS "NaN" cells made the rate-level control
   NaN on those rows, so the primary, the calendars, the joint null and cells 4, 5, 6b, 9, 11 came
   out NaN. **Cells 1, 2, 3, 6a, 7, 8 were valid and seen** (t -1.69, -1.57, -1.87, -2.17, +0.97,
   -1.32). Output kept as printed: `results/policy-rate-xc-1-nan-run.md`.
3. **Launch 3** (04:12 UTC), after the loader skips NaN cells (the card's "every variable
   present"; committed a6116c4e before the run): the result above. The fix is mechanical; no
   design choice was changed after the seen cells.

## Checks

- Card 133d953c pushed before any outcome number; dry run 8185d37a (coverage only); projection
  fix f7009540 and NaN fix a6116c4e committed before launches 2 and 3.
- **Source of the policy rates: Bank for International Settlements (BIS), central bank policy
  rates (WS_CBPOL), data.bis.org, retrieved 2026-12-09** (cited as the BIS terms require; no
  endorsement by or affiliation with the BIS implied; nothing here is investment advice).
- Data: BIS WS_CBPOL, JKP country returns (CC BY-NC 4.0; cite Jensen, Kelly and
  Pedersen, JF 2023; statistics only, no rows printed or committed). No Yahoo, P0-P19 (P8 included)
  or ECB data API file. Download 4.2 MB.
- `tests/test_no_downloaded_data.py` passes; `tests/test_policyratexc1.py` (4) passes.
- Full suite: 2,774 passed, 1 failed: `test_ledgerconsistency1.py::test_every_parsed_id_is_a_gate_and_every_gate_has_a_row`,
  which failed until the lead put the gate number in the "W-new (lead assigns)" rows (expected, coordinator's note; tests not changed).
  Review (gate id W126 applied in the tries and gate-null rows, W126 added to
  `test_label_rows_are_no_longer_missed`, count note "Count after W126" in `gate-null.md`):
  `test_ledgerconsistency1.py` passes. The reviewer re-ran the gate offline from the cache:
  output identical to `results/policy-rate-xc-1.md` but for the run time.

## Counting

+1 gate under `fed-hiking`'s mechanism, whatever it found (re-test rule, DECISIONS 2026-12-09);
no new mechanism. Gate row W126 in `gate-null.md` (card label W-new, number given by the lead),
label PRX1. Count (section "Count after W126" in `gate-null.md`, at the lead's request): **148
mechanisms, 30 tested by a strategy, 130 gates** (W125 and W126 since summary-31), bar 0.10 / 148
= 0.00068.

## For the lead

1. The guard passed only on the month-effects design (0.759); on the raw dose it would fail.
   If the lead reads the rule as measured on the raw dose, this gate should not have run; it
   counts anyway (+1 gate).
2. Under W106's mapping (triage-3's alternative) the guard would have failed (R106 0.89).
3. Do not redo with another threshold, the last-change dose, local-currency returns, other
   country sets or horizons. `fed-hiking`'s mechanism has now had its best-powered test.

## Re-read note (power-scale-recompute-1, 2026-12-09; post hoc, nothing re-scored)

The guard's 0.759 was read on the **per-row** scale: the analytic formula with N_eff 197
unit-years treats the IR as per market-year. On the **pooled per-period portfolio scale** of the
CoS ruling of 2026-12-09 (power-calib-1, #575), the same analytic form gives P = Phi(0.30 x
sqrt(29.75 years) - 3.209) = **0.058** at IR 0.30 (0.008 at IR 0.15), before any small-sample
correction of the DK t; on that scale the guard would not have passed. **The result stands and
counts as it was counted** (W126, +1 gate, failed); no count changes.
R1 (`docs/DECISIONS.md`, #575) would state this guard by simulating the card's design
(`powercalib1.design_power`, at least 100,000 null draws for the critical value, a floor under the
real-null value); not done here, and the analytic figure above is before that correction, so if
anything high. Lead's ruling (2026-12-09, review of #578): this dated re-read note only, no re-statement of the
guard; results and counts stand. Details: `research/power-scale-recompute-1.md`.
