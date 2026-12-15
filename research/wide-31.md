# Wide 31: seven mechanisms from operations management, population ecology, epidemiology, labour economics, transport, energy economics and labour-market flows, scored before any price, the top two gated

Research run wide-31, 2026-12-02 (WIDER lane, from about 11:52 UTC). Branch `wide-31` (from
`main` 495759b), PR into `main`. Research only: fake money, keyless public data, no change to
the gym, the daily runner or the live strategies. Train only: no bar or event after
2025-10-31 is used.

Fields already mined are left out (the headers of `wide-1` .. `wide-30`; wide-27 lists them
in full, wide-28 .. wide-30 added theirs). The brief named epidemiology (influenza-like
illness), hydrology/energy, transport/logistics, sociology/demography, public-record
linguistics and ecology as candidates; most of these are already in the record, so each was
checked mechanism by mechanism (step 1) and only untested channels were scored.

**New fields tonight**: operations management (inventory investment), population ecology
applied to the bank population; plus re-checks in epidemiology, labour economics, transport,
energy economics and labour-market flows.

**Count carried in** from `main` after wide-30 = **114 / 29 / 45**. Family bar with this
run's two gates: p < 0.10 / 116 = 0.00086. Another lane holds W50; if any gate lands before
this PR, the count paragraph in `gate-null.md` is re-based at merge.

Method as wide-21 .. wide-30 (wide-11 filters F1/F2, wide-10 points, keyless data, a
duplicate check; `research/gate-null.md` gates with gate-null-2's "both families" rule
adopted by each card). `[memory]` marks a literature fact not checked tonight.

## Step 1. What the record already holds near these fields

Searched `research/` and `docs/` on 2026-12-02 for: influenza, flu, ILI, epidemic,
hydrology, river, reservoir, electricity, freight, shipping, Baltic, Cass, demography,
birth, marriage, linguistics, ecology, predator, Lotka, inventory, overtime, labour share,
Tuzel, oil price, energy share, de novo, charter, vehicle, miles travelled, claims, permit,
q-theory, investment rate, capex.

- Influenza: wide-23 C8 `flu-absenteeism` (ILI as an absenteeism shock) scored, parked with
  cause 0 (index reach and size). Not re-scored as new.
- Electricity demand: W36 `grid-load-premium` (kill-only pass, killed by R36). Freight:
  wide-22 T1 `freight-gauge` parked as a duplicate of W36's output-gap premium. River stage:
  wide-21 S3 `river-freight` parked (size). Road deaths (a driving trace): wide-28 P4,
  cause 0. Hydropower and reservoirs: wide-26.
- Demography, sociology, word counts, official-document linguistics: wide-20, wide-22,
  wide-25. Ecology: wide-1, wide-16, wide-17 (critical slowing, patch-leaving, taylor-law and
  others), none on a population of firms or banks.
- Oil: `oil` rule (yt-1) dead; info-1 and slow-1 screened `oil_13w`; wide-15 X5.
- Credit expansion: W39 (JST leverage minus its trailing mean) dead. Firm births on the
  exchange: W46 `ipo-heat` dead. Household credit: wide-30 Q2 `card-credit` parked (P8 was
  not reachable from that lane's script; it is reachable today).
- **Not found**: any inventory or q-theory investment variable, any count of new banks,
  manufacturing overtime, vehicle miles, the energy share of consumer spending, JOLTS quits.

## Step 2. Seven mechanisms, scored (2026-12-02, about 11:55-11:58 UTC, before any price was read)

**Timing and disclosure.** This table was drafted before the cards and pushed with them
(the commit time is in git). Before the table: robots.txt of P8's host,
P8's host, www.eia.gov (read), gis.cdc.gov and api.fdic.gov (404), census.gov
(200, not read further: not used) and bls.gov (403); P8 Census total business inventories-to-sales ratio header and first two
rows; the coverage of `BEA real manufacturing and trade inventories (P8 copy)` and of the FDIC institutions file (see the cards). No
return, dose or statistic was computed.

| # | Mechanism (field) | F1 | F2 | Cause | Dose | Post | Power | Unseen | Not killed | F2 cost | Score | Prior |
|---:|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| S1 `inventory-build` | fast real inventory growth marks a low cost of capital, so lower later returns (operations management; q-theory; Jones and Tuzel 2013 `[memory]`) | pass (b) | with controls (involuntary build-ups when sales fall) | 1 | 2 | 0 (published; 2010-2024 post-sample) | 1 (monthly 1967-2025; 1973-1989 for a replication) | 1 | 1 (no investment-based predictor in the record) | -1 | **5** | 5% |
| S2 `bank-births` | waves of new commercial banks overshoot the bank population; the die-off follows (population ecology) | pass (b) | with controls (entry follows bank profits) | 1 | 2 | 1 (no aggregate-return paper known `[memory]`) | 1 (monthly 1940-2025; 1950-1989 for a replication) | 1 | 0 (close to W46 entry timing and W39 credit expansion, both dead) | -1 | **5** | 3% |
| S3 `flu-season` | severe influenza seasons (ILINet weighted %ILI above baseline) as an activity shock (epidemiology) | pass (a) | pass | 0 (wide-23 C8: absenteeism too small for the index) | 1 | 1 | 0 (ILINet from 1997, back-filled after release) | 0 | - | 0 | - | filtered (duplicate of wide-23 C8; dating) |
| S4 `overtime-hours` | manufacturing overtime hours as the first margin firms adjust: a tight-capacity meter (labour economics) | pass (b) | with controls | 1 | 2 | 0 (the output-gap premium is published) | 1 | 1 | **0** (same output-gap premium as W36, killed by R36; freight-gauge parked as its duplicate) | -1 | 4 | filtered (duplicate channel of W36) |
| S5 `vehicle-miles` | FHWA vehicle miles as real-time consumption (transport) | pass (b) | pass | 0 (a late trace of activity; wide-28 P4 scored the same channel 0) | 1 | 0 | 1 | 1 | 0 (W36 class) | 0 | - | filtered (duplicate) |
| S6 `energy-burden` | energy's share of consumer spending as a household squeeze (energy economics) | pass (b) | with controls (oil and stocks move together in demand shocks) | **0** (no single signed channel: a squeeze raises the premium (b > 0), slow reaction to oil shocks lowers returns (b < 0)) | 2 | 1 | 1 | 1 | 0 (oil rule dead) | -1 | 4 (3 in the first draft: an addition slip, corrected at review; still below 5) | 1% |
| S7 `quits-confidence` | JOLTS quits rate as workers' confidence (labour-market flows) | pass (b) | with controls | 1 | 2 | 1 | **0** (JOLTS from 2000-12: no earlier years for a replication) | 1 | 0 (W36 class) | -1 | - | filtered (power) |

**Picked by the rule.** S1 and S2 tie at 5; both have keyless data that the market could date
(S1: BEA releases eight weeks after the month, entry at the end of m+3; S2: openings public
on the day, quarterly FDIC counts within about four months, entry at the end of m+4). **Gated:
S1 as W48 `inventory-build`** ([card](cards/wide-31.md), replication R48) **and S2 as W49
`bank-births`** ([card](cards/wide-31b.md), replication R49). Both cards were pushed before
any number.

## Step 3. W48 `inventory-build` gate

Rule, data, both placebo families, gate, R48, shown cells, power and guess:
[`cards/wide-31.md`](cards/wide-31.md), pushed before any number (d11c0b0, 11:59:24 UTC; card
header time then corrected to the commit clock, no rule text changed). Code:
`research/lib/wide31.py w48` (pure functions tested offline in `tests/test_wide31.py`; it reuses
wide-28's row builder by re-indexing the dose to m' = m + 2, so every window matches the card).
Results: `research/results/inventory-build.md`.

### Dry run (counts only, 2026-12-02 12:01 UTC)

Inventories 1967-01 .. 2025-10 (706 months, after the train cut); dose defined 1973-01 ..
2025-10, no gaps. **Gate rows 403 (1991-01 .. 2024-07)**, every shift defined. **Lag-1 acf
0.983**: the surrogate family gates. |end - start| **0.94 SD**: **phase** surrogates, as the
card says.

### What came out (one real run, 2026-12-02 12:01 UTC)

**W48 fails on the sign (t +0.58; -t ranks 26 and 29 of 41). Dead.** After fast inventory
growth the US market earned slightly *more*, not less: b +32.6% over twelve months per unit of
the dose (+0.98% per SD, SD 0.030), t +0.58, 403 months 1991-2024. R48 not run.

| Cell (US Mkt-RF, % over months m+4 .. m+15, per unit of H; controls c12, c1, rv; NW 12, unless named) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+32.551** | **+0.58** | **403** |
| Horizon 3 months (NW 3) | +9.923 | +0.53 | 403 |
| Horizon 6 months (NW 6) | +19.060 | +0.57 | 403 |
| No controls | +28.435 | +0.46 | 403 |
| Without rv | +27.957 | +0.48 | 403 |
| Quarterly-growth dose, detrended | +86.674 | +0.47 | 403 |
| Rows 1991-01 .. 2007-12 | +74.127 | +0.87 | 204 |
| Rows 2008-01 .. 2024-07 | -12.401 | -0.31 | 199 |
| Rows 2010-01 .. 2024-07 (post-publication) | -19.899 | -0.29 | 175 |
| Without rows 2008-01 .. 2009-12 | +84.498 | +1.45 | 379 |

- **No cell is near the predicted side.** The post-publication rows lean the predicted way
  (t -0.29), far from any signal; the first half and the cell without the 2008-09 build-up
  lean the other way.
- **The nulls.** Earlier-dose calendars: SD 1.13, 12% past |t| 2, 5/50/95% -2.21 / +0.06 /
  +0.99, a wave across k (k 29-37 near -2.2; post hoc, about one inventory cycle). Phase surrogates:
  SD 1.29, 20% past 2, 5/50/95% -2.20 / -0.05 / +2.03. The true t sits in the middle.
- **Dating.** Latest vintage of a revised series (chained dollars re-based); not material to a
  wrong-sign fail.
- My guess (b negative, t -2.0 .. +0.5, middle ranks; pass 5%): the sign was wrong, t just
  outside the range.

Label: **fail** (gate-null: b > 0 against a predicted b < 0).

## Step 4. W49 `bank-births` gate

Card [`cards/wide-31b.md`](cards/wide-31b.md), pushed with W48's (d11c0b0). Code:
`research/lib/wide31.py w49` (dose re-indexed to m' = m + 3, as wide-30). Results:
`research/results/bank-births.md`.

### Dry run (counts only, 2026-12-02 12:01 UTC)

FDIC file 13,431 institutions established 1940-2025; de novo commercial-bank births
1940-01 .. 2025-10: **10,281** (11,516 with savings institutions). Dose defined 1945-12 ..
2025-10, no gaps. **Gate rows 402 (1991-01 .. 2024-06)**, every shift defined. **Lag-1 acf
0.991**: the surrogate family gates. |end - start| **1.63 SD** (births ran far higher in
the 1940s than in the 2020s): **IAAFT** surrogates, as the card says.

### What came out (one real run, 2026-12-02 12:01 UTC)

**W49 fails (t -1.20; -t ranks 14 and 6 of 41). Dead.** After a wave of new banks the US
market earned a little less, not clearly: b -2.04% over twelve months per unit of the dose
(-1.50% per SD, SD 0.733), t -1.20, 402 months 1991-2024. R49 not run.

| Cell (US Mkt-RF, % over months m+5 .. m+16, per unit of H; controls c12, c1, rv; NW 12, unless named) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-2.044** | **-1.20** | **402** |
| Horizon 3 months (NW 3) | -0.574 | -1.20 | 402 |
| Horizon 6 months (NW 6) | -1.028 | -1.21 | 402 |
| No controls | -1.982 | -1.06 | 402 |
| Without rv | -1.959 | -1.06 | 402 |
| All classes (savings institutions included) | -2.639 | -1.58 | 402 |
| Rows 1991-01 .. 2007-12 | -0.326 | -0.06 | 204 |
| Rows 2008-01 .. 2024-06 | -1.357 | -0.76 | 198 |
| Without rows 2009-01 .. 2013-12 | +2.088 | +0.84 | 342 |

- **What sign there is comes from one stretch**, as the card feared: dropping 2009-2013 (births
  collapsing to almost none while the market rallied) turns b positive (t +0.84). 1991-2007,
  with the late-1990s and 2005-07 entry waves, gives t -0.06.
- **The nulls.** Earlier-dose calendars: SD 0.69, none past |t| 2, but **off-centre** (median
  -0.80, 5/95% -1.92 / +0.10; k 35-43 near -1.9): any slow dose that was low in 2010-2020 lines
  up with the rally. IAAFT surrogates: SD 1.31, 10% past 2, 5/50/95% -2.29 / +0.37 / +1.91.
  The true t sits inside both.
- **Dating.** Today's FDIC file; BKCLASS is the latest class. Not material to a fail.
  The de novo filter (insured within 365 days, not ended within 180 days) can use events after
  the m+4 entry: 60 of 10,282 births were insured after entry and 11 records were excluded for
  an end after entry (about 0.7%, mostly before 1990; counted at review). Immaterial.
- My guess (b negative, t -2.5 .. 0, middle-to-high ranks; pass 7%) matched.

Label: **fail** (gate-null: b < 0 holds, t > -2, ranks 14 and 6).

## Family count and status

Two mechanisms added and closed (W48 `inventory-build`, wrong sign; W49 `bank-births`, fails).
The five others are filtered and **not counted**; each has a `note` row in `tries.md` and a
line in `ideas.md`.

**Count:** carried in from `main` = 114 / 29 / 45; **after W48 and W49 = 116 mechanisms, 29
tested by a strategy, none passed, 47 gates, three kill-only passes (W32, W36, W45), each
killed by its replication.** Gate ids W48, W49 (R48, R49 not run). Family bar p < 0.10 / 116
= 0.00086. If another lane's gate (W50) lands on `main` first, the count paragraph in
`gate-null.md` is re-based at merge. Published effects tested after publication: one more
(Jones and Tuzel's aggregate inventory growth; wrong sign on 1991-2024, t -0.29 on 2010-2024).

**Data terms.** P8 `BEA real manufacturing and trade inventories (P8 copy)` (BEA data, public domain; P8's graph CSV, 16 KB,
2026-12-02); FDIC BankFind institutions API (US government data, keyless, 1.9 MB,
2026-12-02); Ken French Data Library factors (cached 2026-11-12). Raw files are in the local
cache under `wide-31/` (about 2 MB); only statistics are committed.

Rows logged in `tries.md`: 2 `screen` (W48, W49), 17 `robustness` (shown cells), 5 `note`
(one per candidate scored but not gated).

## Next

1. **Do not redo W48 or W49** with other windows, doses or horizons: W48 has the wrong sign;
   W49's sign is the 2009-2013 de novo drought alone.
2. **P8 answers scripts again** (P8's graph CSV, curl's default User-Agent, 2026-12-02):
   wide-30 Q2 `card-credit` and wide-29 Q3 `margin-leverage` (P8 has no FINRA series; still
   blocked) were parked for data; `card-credit` can be reopened by a lane, with P8 vintage
   vintages for the revisions.
3. The shifted null for W49 is off-centre (median -0.80): slow US doses that fell after 2008
   all line up with the 2009-2020 rally; a gate on any such dose should expect this.
