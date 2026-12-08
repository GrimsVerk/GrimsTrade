# Wide 55: twelve mechanisms on the book's non-US-stock assets (long Treasuries, gold, bitcoin) from rheology, semiconductor physics, metallurgy, gemmology, chemical engineering, navigation, marketing science, haematology, ergonomics, petroleum engineering, palaeontology and virology, scored before any number; two gated, both fail (W90 `hoard-cost`, real yield to gold, wrong sign, t -0.61; W91 `duration-sink`, the Fed's long Treasuries to TLT, t -1.88, shifted rank 10 of 41)

Lane `wide-55` (WIDER, desktop lead), 2026-12-07 (UTC, about 14:10-15:00). Branch `wide-55` (from
`main` 71b2d48), PR #365 into `main`. Research only: fake money, keyless public data, no change
to the gym, the daily runner or the live strategies. Train only: nothing after 2025-10-31 read.

- Card [`cards/wide-55.md`](cards/wide-55.md), pushed before any number (ce09b18, 14:40:04 UTC;
  its first time stamp was a slip, fixed in 3ad80d4 before any number).
- Code `research/lib/wide55.py` (both gates), offline tests `tests/test_wide55.py` (4), pushed
  with the dry run before the real run (93cd31c, 14:44 UTC).
- Output [`results/hoard-cost.md`](results/hoard-cost.md) and
  [`results/duration-sink.md`](results/duration-sink.md) (dry run:
  [`results/wide-55-dry.md`](results/wide-55-dry.md)).
- One dry run, one real run (14:44 UTC); no code changed between them.
- **Data.** Desktop cache: datahub monthly gold (2026-11-18), P8 `H.15 RIFLGFCY10_N.B`, P8 vintage `BLS CUSR0000SA0`
  vintages, the H.4.1 file (2026-11-19), Yahoo daily TLT, IEF, GLD, BTC-USD (cached 2026-11-12;
  **no new Yahoo request**). **One new download**: MSPD table 1 from fiscaldata.treasury.gov
  (robots.txt allows all; five pages, 0.7 MB, 2001-01 .. 2026-11, months after 2025-10 not read),
  saved under `<cache>/fiscaldata/wide-55/`.

**Count carried in** (launch brief, `main` 71b2d48): 131 mechanisms, 29 tested by a strategy, none
passed; 87 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication;
bar 0.10 / 131 = 0.00076. Main moved during the lane: #364 (wide-54) merged W88 under W9's
mechanism, so main before this PR has 131 mechanisms and 88 gates (merged into this branch at
review).

## Disclosures (before the dry run)

- The MSPD format probe printed its first two rows (2001-01-31: bills and notes outstanding).
- Reading the H.4.1 file to find the series printed the first few values of the Fed's holdings
  over 10 years (2002-12 .. 2003-03, about USD 80 bn, flat). Dose values, no outcome; nothing
  about TLT was seen before the dry run.
- **Deviation found in the dry run (data, not a choice):** the card fixed W90's dose series as
  1966-06 .. 2025-08. Through `lib/macro.py`'s as-known rule the cached CPI vintages give an
  inflation rate only from 1972-01 (P8's vintage first CPI vintage, 1972-07-21, holds no
  observations before about 1971; the older ones appear first in a 1994 vintage). The gate rows
  (1975-01 ..) all have a dose; for the earlier-dose calendars, k months back of the first rows
  reach before 1972, so 67 of 608 rows miss some shifted doses and each shifted fit runs on the
  rows it has (541 rows have all 40). The surrogates run on 1972-01 .. 2025-08. Nothing was
  changed to recover the carded span.

## Step 1. Twelve mechanisms, scored before any number

The brief's angle: outcomes in the book's non-US-stock assets, slow as-known keyless doses with
long history. Scores by wide-11's filters and wide-10's six points plus the brief's filter (a
mechanism already tested in other words is filtered).

| # | Candidate (field x computational object) | Score | Status |
|---|---|---:|---|
| P1 | `hoard-cost` (rheology: Bingham yield stress x as-known real 10-year yield to gold's return; Barsky and Summers 1988, Erb and Harvey 2013) | **6** | **gated as W90: fails, wrong sign** |
| P2 | `duration-sink` (semiconductor physics: the depletion region x the Fed's Treasuries over 10 years / marketable debt to TLT; Greenwood and Vayanos 2014, Li and Wei 2013) | **4** | **gated as W91: fails (t -1.88, shifted rank 10)** |
| D4 | `debt-maturity-supply` (carried from wide-12; maturity-weighted marketable debt to TLT) | 4 | not gated: same mechanism as P2, needs per-security MSPD pages |
| P8 | `bill-share` (haematology: perishable-inventory renewal x the bill share of marketable debt to TLT; Greenwood, Hanson and Stein 2015) | 3 | not gated, under P2's mechanism |
| P3 | `refinery-flow` (metallurgy: assay mass balance x Swiss gold exports to Asia) | 3 | parked: new host, history from 2012 |
| P5 | `warehouse-holdup` (chemical engineering: residence time x COMEX registered gold / OI) | 3 | parked: no keyless history |
| P11 | `extinction-pulse` (palaeontology: Signor-Lipps x clustered crypto venue failures to BTC) | 2 | filtered in other words (W37 `hack-drift`) |
| P6 | `easing-drift` (navigation: a Kalman filter with a sluggish gain x real-time unemployment to bond returns; Cieslak 2018) | - | filtered F1 (a public series read as a forecast error) |
| P7 | `adoption-saturation` (marketing science: Bass diffusion x BTC unique addresses) | - | filtered F1 (public on-chain count; info-1's `tx_growth`) |
| P10 | `depletion-floor` (petroleum engineering: Arps decline x world gold mine output) | - | filtered F1 (an annual public statistic read as news) |
| P4 | `duty-season` (gemmology x Indian import duties and the wedding season) | - | filtered F1 (announced; a calendar; W13) |
| P12 | `token-contagion` (virology: SIR x new crypto tokens per week) | - | filtered F1 (public count read as contrarian) |
| P9 | `holder-fatigue` (ergonomics: Rohmert's endurance curve x TLT's drawdown age) | - | filtered F2 (TLT's own price path) |

Seven of the thirteen fail F1 / F2 or repeat a tested mechanism; three more are parked on data or
counted under P2. All twelve new candidates target a return (TLT 5, gold 5, BTC 3, counting P1's
BTC cell no further).

## Step 2. W90 `hoard-cost`

**Mechanism.** A Bingham fluid does not flow until the stress exceeds its yield stress. Gold pays
nothing; holding it gives up the real yield of the safe alternative. While that yield is high,
only holders who are paid for it keep the hoard, so gold should be priced to earn more afterwards
(required-return parity; Barsky and Summers' reading of Gibson's paradox and Erb and Harvey's level
relation, both `[memory]`). Claim: the higher the as-known real 10-year yield, the higher gold's
return over the next month, beyond its own past returns and volatility (b > 0).

**Rule (frozen).** Month ends 1975-01 .. 2025-08. Dose R(m) = H.15 RIFLGFCY10_N.B at the last observation dated
<= m_end - 1, minus CPI y/y from the P8 vintage current on m_end - 1 (percent). Outcome
ln(G(m+2) / G(m+1)), G the datahub monthly gold figure (a month average, so both months lie after
the decision). Controls c1, c12, v12; NW 2. Pass: b > 0, t >= 2, rank <= 2 of 41 earlier-dose
calendars (k 25..103 months) and of 41 surrogates (gating if acf >= 0.8).

**Dry run.** 608 rows; R SD 2.73 points, lag-1 acf 0.983, end gap 0.45, so **phase** surrogates
gate (IAAFT shown). corr(R, c12) -0.38 (gold had risen over the year when real yields were low),
corr(R, v12) -0.08. rho_k 0.48 at 25 months, falling to about 0.3 at 45-67 months and to zero
near 95. **Regime line (cut 2000-01-01, mid-sample): no flag**; R fell by 1.01 SD after 2000
while gold's return rose by 0.15 SD, which favours b < 0, the side opposite the prediction (also
at the #272 cut 2009-01-01). Smoothing screen on R's monthly changes: class "mild" (acf1 +0.24,
VR(6) 1.39), from the monthly CPI steps, not a smoothed source.

**Result: FAIL, wrong sign.** b -0.00045 per point of R (-0.0012 a month per SD), **NW t -0.61**
against predicted b > 0, n 608. Rank of t **6 of 41** earlier-dose calendars (every shifted t
below zero, the closest -0.02; median -1.88, SD 0.81, 5-95% -2.70 .. -0.22), **34 of 41** phase
surrogates (gating; median +0.05, SD 1.14), IAAFT 28 of 41 shown.

| Shown cell (not gating) | b | t | n |
|---|---:|---:|---:|
| 1. Horizon 3 months (NW 4) | -0.0009 | -0.44 | 606 |
| 2. No controls | -0.0012 | -1.42 | 608 |
| 3. H.15 RIFLGFCY10_N.B alone as the dose | -0.0004 | -0.51 | 608 |
| 4. Inflation alone (predicted b < 0) | -0.0001 | -0.11 | 608 |
| 5a. Rows 1975-1999 | -0.0014 | -1.00 | 300 |
| 5b. Rows 2000-2025 | +0.0023 | +1.98 | 308 |
| 6. Without 1979-01 .. 1982-12 | -0.0003 | -0.49 | 560 |
| 7. GLD month ends 2005-12 .. 2025-09 (NW 1) | +0.0028 | +2.08 | 237 |
| 8. BTC-USD month ends 2015-12 .. 2025-09 (NW 1) | +0.0117 | +1.12 | 117 |
| 9. 12-month change of R as the dose | -0.0004 | -0.43 | 608 |

**Reading.** On fifty years of gold the real yield forecasts nothing of the predicted sign. The
sign flips between the halves: 1975-1999 -1.00, 2000-2025 +1.98, and the GLD cell (+2.08, the
second half on a different price source) is the same half seen again. Read post hoc, the second
half alone looks like the claim; but the earlier-dose calendars, which keep each row's controls
and outcome, sit far below zero in the full sample (median -1.88): the gold bear market of
1980-2001 came with high real yields, so any slow dose that was high in the 1980s "predicts" low
gold returns over these rows. That is the regime the line measured (favours b < 0, no flag on the
easy side), and the shifted family carries it, as W86's did (wide-53). A gate on 2000-2025 alone
would be a new card with its own shifted family; the split is shown, not a finding. Not run: R90
(kill-only, only after a pass).

## Step 3. W91 `duration-sink`

**Mechanism.** A reverse-biased junction sweeps free carriers out of the depletion region. The
Fed's holding of long Treasuries removes duration from private hands; in preferred-habitat models
the term premium scales with the duration private investors must hold. Claim: the larger the Fed's
holding of Treasuries maturing in over 10 years as a share of marketable debt held by the public,
the lower TLT's return over the next four weeks (b < 0).

**Rule (frozen).** H.4.1 Wednesdays 2004-12-22 .. 2025-09-24 (the first Wednesday with every
earlier-dose calendar, 105 weeks back from the series' start 2002-12-18). Dose D(W) = Fed
Treasuries held outright maturing in over 10 years (Wednesday level, released Thursday) /
marketable debt held by the public at the latest month end e with e + 10 days <= W, percent.
Outcome: TLT log return from the first bar >= W+2 to the first bar >= W+30. Controls rv4, rv52,
c4, c52; NW 4. Pass: b < 0, t <= -2, rank <= 2 of 41 earlier-dose calendars (k 27..105 weeks)
and of 41 surrogates (gating if acf >= 0.8).

**Dry run.** 1,084 rows, every shifted dose defined. D 1.8-2.5% before 2008, a peak of 6.3% (2022-08),
5.3% at the end; SD 1.57 points; lag-1 acf 1.000, end gap 1.82, so **IAAFT** gates (phase shown).
corr(D, c52) -0.40, corr(D, rv4) +0.19. **rho_k 0.81-0.98 at every offset**: the shifted doses
are nearly the true dose. **Regime line (cut 2015-01-01, mid-sample): FLAG (easy side)**: D rose
by 1.56 SD after 2015 and TLT's return fell by 0.18 SD, which favours b < 0, the predicted side
(also flagged at 2009-01-01). Smoothing screen on D's weekly changes: class "raw".

**Result: FAIL.** b -0.0029 per point of D (-0.0046 per SD over four weeks), **NW t -1.88**
(predicted side, short of -2), n 1,084. Rank of t **10 of 41** earlier-dose calendars (all 40
negative, median -1.53, SD 0.31, 5-95% -2.06 .. -1.16), **2 of 41** IAAFT surrogates (gating;
median +0.12, SD 1.37), phase 3 of 41 shown. It fails on t and on the shifted rank; the IAAFT
rank alone passes.

| Shown cell (not gating) | b | t | n |
|---|---:|---:|---:|
| 1. Horizon 13 weeks (NW 12) | -0.0092 | -1.94 | 1,075 |
| 2. No controls | -0.0026 | -1.88 | 1,084 |
| 3. All Treasuries held / marketable as the dose | -0.0012 | -1.92 | 1,084 |
| 4. The 5-10-year bucket as the dose | +0.0005 | +0.42 | 1,084 |
| 5a. Rows to 2014-12 | +0.0010 | +0.47 | 523 |
| 5b. Rows from 2015-01 | -0.0255 | -4.13 | 561 |
| 6. Without 2008-09 .. 2009-06 | -0.0032 | -2.18 | 1,040 |
| 7. IEF in place of TLT | -0.0018 | -2.67 | 1,084 |
| 8. 52-week change of D as the dose | -0.0029 | -0.83 | 1,084 |

**Reading.** The t has the predicted sign, but everything says level, not dose: the earlier-dose
calendars, two years older and nearly the same series, give the same answer (median -1.53); the
regime line flags the easy side; the whole slope sits after 2015 (-4.13; before it +0.47, through
QE1-QE3, when the claim should have bitten hardest); the 52-week change, which is what a
duration-supply shock would move, gives -0.83; the 5-10-year bucket gives the wrong sign. What
the gate sees is that TLT earned less in 2015-2025 (the 2022 rate shock inside it) while the Fed
held more long debt. The IAAFT rank 2 is the expected case for a dose with acf 1.000 and a trend
(the surrogates have no trend, so any trending dose beats them; wide-53's W87 and shift-wave-1
saw the same). Dead by the card. No replication was fixed (none available).

## Step 4. What this adds

- Two new mechanisms, both dead: the real yield as gold's opportunity-cost premium, and the
  Fed's long Treasury holdings as a duration-supply premium on TLT. Neither changes the book.
- Both shifted families sit entirely on one side of zero (W90: 39 of 40 below -0.2; W91: all 40
  below -1.1), on a gold outcome over fifty years and on a bond outcome over twenty: the regime
  case of #248 / regime-null-1 again, on non-stock outcomes. Two more designs for regime-null-1.
- **Count (lead's call after review, reversible by the owner): W90 under `ts-carry`'s mechanism
  (wide-1 grouped "the real rate for GLD" with spot carry), not new; W91 a new mechanism
  (duration supply). From main after #364 (131 mechanisms, 88 gates): 132 mechanisms, 29 tested
  by a strategy, none passed; 90 gates, five kill-only passes; bar 0.10 / 132 = 0.00076.** (The
  card's own call, both new, would have given 133 and 0.00075; superseded.)

## Follow-ups

- WIDER: P3 `refinery-flow` (Swiss customs exports of gold to Asia as a hidden demand flow,
  score 3) if a lane checks the host; P8 / D4 stay under W91's mechanism (do not gate as new).
- DEEPER (regime-null-1): W90 and W91 as test designs for a regime-keeping placebo family (both
  shifted families one-sided; W91's rho_k 0.81-0.98 makes the shifted family nearly the true
  dose).
- Do not redo: W90 on 2000-2025 alone or on GLD alone, W91 on 2015-2025 alone or on IEF; all
  were seen here as shown cells.
