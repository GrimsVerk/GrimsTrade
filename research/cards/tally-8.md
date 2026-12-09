# Card tally-8: catch-up tally: every panel fail landed since tally-5 and not yet in (R106, R111, R114, R117, W121) put into the equity family by tally-7's rules, the equity readings re-read

Lane `tally-8` (2026-12-09, UTC; WIDER meta lane, descriptive; brief from desktop lead 2, per
tally-7's WIDER follow-up and its lead's note). **Card written and pushed before any number of
this lane is computed.** No strategy, no new gate, **nothing re-scored, no verdict or count
change, no mechanism resurrected, nothing adopted. Post hoc by construction:** every gate
entering is a known result; the tally is a descriptive reading of a run of known fails, never a
test of any mechanism.

Known before the card (records only, no number of this lane): tally-1 to tally-7, tally-joint-1
/ -2, tally-bond-indep-1 and their headlines (tally-7: equity common r without W41 0.61%, J3 x
R106b 0.79%, equity IR 0.256 (eleven + two) / 0.220 (with tally-5's additions + two); bond 1.73%,
IR 0.380 / 0.401); `gate-null.md` up to "Count after summary-30" and the verdict table after it;
the records of R106, R111, R114, R117, W121 (stored verdicts, t and rows only, as listed below).

## Family entry: tally-7's rules, unchanged

The families are tally-1 / tally-3 / tally-5's: **failed panel gates** (pooled over several
markets, Driscoll-Kraay t by period) **with a one-period-return-type outcome whose design loads
into the PS fitter** (`panelpower1.batch_stats` on a `gatenull5.Panel`), split by the asset class
of the outcome (equity: country equity-index returns; bond: bond / curve returns; never pooled).
Single-market gates and day / week / event panels stay out. Passes under the gate's own full rule
are outside the run of fails. Replications enter like gates. Grouping is by outcome and design,
never by dose type (no new family). Joining tally-joint-1's J3 needs a one-year return outcome in
tally-1's sense (a 12-month return sampled at any frequency, as the quarterly five's).

| Gate (PR) | Design (from its record) | Result | Family by the rules |
|---|---|---|---|
| **R106** (#411) | JST, 15 countries other than the US, one-year excess return, DK by year; 40 earlier-dose calendars k = 5..44 (gating) | FAIL (clean kill, t -1.09, 1,095 rows) | **equity**, rule (d); joins J3 (one-year) |
| **R111** (#428) | 19 non-US countries, JKP next-month excess return, DK 2 by month; 40 earlier-dose calendars k = 25..103 (gating) | FAIL (t +1.47, rank 4, 5,791 rows) | **equity**, rule (d); not J3 (one-month outcome) |
| **R114** (#480) | 16 EC survey countries, JKP 12-month USD return, four controls, DK 12 by month; calendars s = 25..103 (gating) | FAIL (t -2.10, rank 1; misses the #284 kill) | **equity**, rule (d); joins J3 |
| **R117** (#491) | R114's countries and design, industry dose | FAIL (t -2.02, rank 15, 2,873 rows) | **equity**, rule (d); joins J3 |
| **W121** (#493) | 18 countries, 12-month USD return, controls r12 r1 dp, country and month effects, DK 12 by month; calendars s = 25..103 (gating) | FAIL (t +0.52, rank 14, 9,225 rows) | **equity**, rule (d); joins J3 |
| W99-W104, W106, W107, W108, W111 | US only, monthly | (W99, W111 kill-only passes, killed; rest FAIL) | **none** (single market) |
| W105, W109, W110 | US only, FOMC event windows | FAIL | **none** (single market, event) |
| R99 | Canada only | FAIL | **none** (single market) |
| W114, W117 | 11-market panels | kill-only passes, both killed (R114, R117) | **dropped from the pass sensitivity**; not entered (passes under their own rule); their replications enter |
| W112, W113, W116, W119 (pending), W120, W124 | US only (W120, W124 event days) | FAIL | **none** (single market) |
| W118 | 17 markets, log realised variance | FAIL | **none** (variance outcome) |
| W122 | Japan only | FAIL | **none** (single market) |
| W123 (#495) / R123 | US only, daily | kill-only pass; R123 not merged at the card | **none** (single market, day); sensitivity only if R123 merges, and as single-market it would not enter anyway |

So: **five new equity fails (R106, R111, R114, R117, W121); the bond family takes no new gate**
(printed unchanged from the stored draws). With W114 and W117 dropped, **no pass remains in the
equity family**, so tally-7's passes sensitivity (Result 3) has nothing to count and is not
re-computed (stated; tally-7's Result 3 shows what counting the two did).

## Adapters and reproduction (before any power number; tally-3 / tally-7 checks)

Each gate's own code builds its rows and dose; the design goes into a `gatenull5.Panel` (market,
dose period, outcome, controls, DK lags, dose mask) and is fitted by `panelpower1`, unchanged.

- **R106:** `moneygrowth1.main` up to the rows (JST broad money, `jst_money_dose`, `lag_neg`,
  `jstgates1.base_rows`, years 1925-2020 without 1939-1946); design captured from its own
  `jstgates1.stat` -> `gatepower.dk_fit`; cell (country, t1 - 1) as R106b. Dose fed negated, so
  the fitter's negative side is the predicted side: **no flip**. Shifts k = 5..44 (its 40, need 2
  of 41). S draw not demeaned by period (JST gates).
- **R111:** `r111.main` up to the panel and doses; design captured from `r111.pooled_fit` ->
  `dk_fit` (dose z-scored per country over its whole series, so a shifted calendar is a pure
  shift); predicted b > 0: **y flip -1**. Shifts k = 25..103 (its 40). S not demeaned.
- **R114 / R117:** `sentimenteurep1` / `ecindustryrep1` rows (`gate_rows` / `rows_of`, k = 12),
  design captured from `sentimenteu1.fit` -> `dk_fit` (DK 12); predicted b < 0: **no flip**.
  Calendars s = 25..103. S not demeaned (their own S nulls use `demeaned=False`). **Stated
  deviation (as W115 in tally-7):** their design z-scores the dose within country on each
  calendar's own rows; the PS fitter shifts the k = 0-scaled dose. Check 3 is run against the
  gates' own fit on the k = 0-scaled shifted dose; the gap to their own re-scaled calendars is
  printed, and the real t's calendar rank under both must fall on the same side of rule (d)'s
  rank line (at most 2, or above 2), else the gate is dropped.
- **W121:** `partisanxc1` rows (`make_rows`), its fit demeans y, dose and controls by country and
  month (alternating projections) before `dk_fit`. The adapter keeps raw y, dose and controls and
  replaces each Panel subset's QR basis by the **exact two-way projection** (country and month
  effects solved directly, then the controls by Frisch-Waugh), same statistic. Predicted b > 0:
  **y flip -1**. Calendars s = 25..103. S not demeaned (its own surrogates `demeaned=False`).

Checks per gate: (1) the adapter's dose column equals the gate's dose column; (2) adapter t at k =
0 equals the gate's own fit to 1e-8 (W121: 1e-6, its own demeaning stops at tolerance 1e-11) and
the record to its rounding, rows equal the record; (3) every shifted calendar to the same
tolerance with equal rows; **side check:** adapter t on the fitter's side equals -(predicted sign
x record t). A gate failing a check is dropped with the reason in the record.

## Draws (same method and grid as tally-7; new seeds for the new gates)

PS cell (shared-phase surrogates of the gate's own dose, rank-remapped per market, real outcome
as noise, planted lag-0 slope of partial R^2 r on the predicted side), r grid {0, 0.25, 0.5,
0.75, 1, 1.25, 1.5, 2, 3, 4}%, **1,000 draws per new gate**, nested S 1,000, IAAFT 40 x 30, batches
of 25, cache `tally-8/`. **SEED 3628**; gate index 22 R106, 23 R111, 24 R114, 25 R117, 26 W121
(outer [3628, i, 1], IAAFT [3628, i, batch, 1], nested S [3628, i, batch, 2]). **Every existing
gate keeps its cached draws exactly** (tally-1 / tally-2 / panel-power-1, tally-6's corrected
tally-3 draws, tally-5's additions, tally-joint-1's J3, **tally-7's W115 and R106b**). IR map: per-
draw V on tally-4's own-lag map (per year: R106 1, R111 / R114 / R117 / W121 12). At most 4
worker processes, BLAS threads 1 (day mode).

## Dependence (check E, before any rate)

Real pooled dose correlation on common (market, period) cells (`tally3.dict_corr`, markets matched
by ISO3 code), same calendar only: **R106** with W38, W39, W41n, R53, W64, R64, R106b (annual);
**R111, R114, R117, W121** pairwise and each with W41 (monthly). |rho| >= 0.20 on >= 30 cells
binds a pair. Bound gates are combined by the **Frechet bound**: each group linked by bound pairs
enters as min(product of the old factors in it, fail curve of each new gate in it); everything
else stays an independent factor (tally-3's rule). A pattern the code does not handle stops the
report until it is written (stated). Cross-calendar pairs (monthly new gates against the
quarterly five or annual gates) are not checked (stated limit, as tally-7).

## Readings (old = tally-7's value by the same code; new = with the five)

Baseline first: this lane's code with no new gate must reproduce tally-7's "new" values
(`results/tally-7.json`) exactly, else nothing is reported until explained.

Equity, common r (tally-3's code, tally-6 side, as tally-7): **without W41 (the headline)**; as
carded (with W41); calibrated; E-S2 bounds (R106 joins the JST min group; R111, R114, R117, W121
form one bounded group, shared country-return outcomes, whose min multiplies the rest).
J3 main and S1 (tally-2's eight) x R106b x the one-year new gates (R106, R114, R117, W121);
tally-2's calibrated eight the same way.
Equity, IR (tally-5's code on tally-4's map): eleven + tally-7's two + the five; **with tally-5's
additions + the two + the five (the IR headline)**; without W41; E-S2 (bounded as above).
**Leave one out** (25% line) on both IR readings. **Monte Carlo error:** 2,000 resamples of the
five new gates' draws (others fixed), 5% / median / 95%. Bond: printed unchanged.

Per new gate: power at r 0 / 0.5 / 1 / 2 / 4%, r50, single-gate r95, IR at r 1%, size at r 0 (a
gate above 6% at r 0 is named). **"A headline moves"** = the new value differs from tally-7's by
more than 10%, or crosses the rounding SUMMARY quotes (0.61% -> different first two digits; IR
0.26 / 0.22 -> a different second decimal); both reported.

## Guesses (before any number)

- All five adapters reproduce; R114 / R117 re-scale gaps under 0.1 in t, rank side unchanged.
- Check E: R114-R117 bound (|rho| above 0.5); R106-R106b bound (0.2-0.5); every other pair
  independent.
- Power at r 1%: R106 25-40%; R111 60-90% (one-month outcome, many rows); R114 / R117 20-40%;
  W121 40-60%. All sizes at r 0 at most 5%.
- Equity common r without W41 0.61% -> 0.40-0.50%; J3 x R106b 0.79% -> 0.55-0.70%; IR with
  additions 0.220 -> 0.17-0.20; at least one headline moves by more than 10%. R111 carries the IR
  readings in leave-one-out (removal raises them by more than 25%).
- Bond: nothing moves.

## Tests (offline)

`tests/test_tally8.py`: the family table (who enters, pending / single-market never in a
headline, W114 / W117 not counted as passes); the two-way FE projector equals a dense dummy
regression on a toy unbalanced panel (b and DK t to 1e-10); the z-within-country dose dict gives
the design's dose column exactly; the Frechet grouping (union of bound pairs; min of the old
product and each new curve) on toy curves; ISO3 matching of the code lists.

## Record

`research/tally-8.md` (plain verdict line, proposed SUMMARY wording), `results/tally-8-check.md`,
`results/tally-8.md` / `.json`, one `note` row in `tries.md` (eleven cells), no gate row, no count
change. Cache `tally-8/` (computed per-draw summaries only; no download).
