# Wide 52: thirteen mechanisms on outcomes beyond US stocks (coins, gold, bonds, currencies) from structural engineering, avalanche science, geotechnical engineering, electrical circuits, levee engineering, hydrogeology, fracture mechanics, horology, endocrinology, quantum information, apiculture, crowd dynamics and ornithology, scored before any price; two gated on the quantity of risk (W84 `leverage-load` fails on the shifted rank, 4 of 41, with t +2.46 and surrogate rank 2; W85 `crowding-load` fails, wrong sign)

Lane `wide-52` (WIDER, desktop lead), 2026-12-07 (UTC, about 09:50-10:40). Branch `wide-52` (from
`main` f33a2f1; `main` eca34cc, with wide-51 #344, merged in before the record), PR #349 into
`main`. Research only: fake money, keyless public data, no change to the gym, the daily runner
or the live strategies. Train only: nothing after 2025-10-31 read. **No download**: every input
came from the desktop cache (Yahoo daily `BTC-USD` and `GLD` cached 2026-11-12, Binance USD-M
monthly funding files of BTCUSDT, CFTC legacy COT zips).

- Card [`cards/wide-52.md`](cards/wide-52.md), pushed before any number (bb80cfb, 10:00:33 UTC;
  its first time stamp was a slip, fixed in f22931e before any number).
- Code `research/lib/wide52.py` (both gates), offline tests `tests/test_wide52.py` (6), pushed
  with the dry run before the real run (0846d0f, 10:04:57 UTC).
- Output [`results/leverage-load.md`](results/leverage-load.md) and
  [`results/crowding-load.md`](results/crowding-load.md) (dry run:
  [`results/wide-52-dry.md`](results/wide-52-dry.md)).
- One dry run, one real run (10:05 UTC); no code changed between them.

**Count carried in** (`gate-null.md`, "Count after W82 and W83", `main` after #344, which merged
during this lane): 130 mechanisms, 29 tested by a strategy, none passed; 81 gates, five kill-only
passes (W32, W36, W45, W53, W73), each killed by its replication; bar 0.10 / 130 = 0.00077.
wide-50 (#341, open) adds W81 under W36's mechanism. (The card, written while #344 was open,
carried 128 / 79 from `main` and listed #344 as pending; the arithmetic is the same.)

## Step 1. Thirteen mechanisms, scored before any price

The brief's new angle: outcomes beyond US stock returns that the book holds or could hold, and
non-macro doses (microstructure, institutional rhythms, cross-asset or information measures).
After wide-51 the US macro-premium class is exhausted and the one variance gate (W83) failed
narrowly, so the two picks forecast the **quantity of risk** of two assets the book holds (BTC,
GLD) from **leverage and positioning doses**: the input a risk dial (own-vol, the coin cap)
would use. Scores by wide-11's filters and wide-10's six points plus the brief's filter (a
mechanism already tested in other words is filtered); a variance forecast passes F1 (b), as
wide-51 read it.

| # | Candidate (field x computational object) | Score | Status |
|---|---|---:|---|
| M1 | `leverage-load` (structural engineering: Euler buckling, amplification 1 / (1 - P / P_cr) x BTC perpetual funding to BTC variance) | **4** | **gated as W84: fails (shifted rank 4)** |
| M2 | `crowding-load` (avalanche science: slab load on a weak layer x speculators' absolute net in gold futures to GLD variance; Brunnermeier, Nagel and Pedersen 2008) | **4** | **gated as W85: fails, wrong sign** |
| M3 | `basis-load` (geotechnical engineering: liquefaction x TFF leveraged funds' Treasury net short to TLT variance) | 4 | not gated (tie broken by prior); cached, open |
| M5 | `peg-seepage` (levee engineering: seepage before a breach x stablecoin discount to BTC variance) | 4 | parked: data, power |
| M13 | `migration-count` (ornithology x Japanese weekly foreign-bond purchases to USD/JPY) | 4 | parked: an outcome the book does not hold, two fetches |
| M11 | `reserve-bid` (apiculture x official gold purchases to GLD) | 4 | parked: data (new host, revised series) |
| M7 | `position-concentration` (fracture mechanics: stress concentration x top-4 traders' share of a futures market to variance) | 3 | parked, unseen (kept out of W85's cells on purpose) |
| M4 | `venue-gradient` (electrical circuits x Coinbase minus Bitstamp premium to BTC return) | - | filtered F1 (a public spread read as news) |
| M6 | `fiscal-cash-swing` (hydrogeology x Treasury cash account to risk returns) | - | filtered F1 (announced cash targets); `tax-drain` / `liquidity` |
| M8 | `expiry-pin` (horology x quarterly coin-derivative expiries) | - | filtered F1 (calendar, public open interest) |
| M9 | `rebalance-pressure` (endocrinology x pension quarter-end rebalancing) | - | filtered F2 (the book's own prices) |
| M10 | `diversification-entropy` (quantum information x entropy of the book's correlation spectrum) | - | filtered F2; `absorption-ratio` |
| M12 | `taker-flow` (crowd dynamics x perpetual taker buy share) | - | filtered F2; info-1's screen |

Six of the thirteen fail F1 / F2 or repeat a tested mechanism; three more are parked on data.
M1, M2 and M3 tied at 4 (all cached); priors 10%, 6% and 4% picked M1 and M2.

## Step 2. W84 `leverage-load`

**Mechanism.** A column near its critical load loses stiffness, so a small push gives a large
deflection. Perpetual-futures leverage is the load and the funding rate its price; liquidation
engines close positions by contract once margin is spent, so a crowded book turns a small move
into a cascade. Claim: the higher BTC perpetual funding over the past four weeks, the higher
bitcoin's realised variance over the next four weeks beyond its own past variance (b > 0).

**Rule (frozen).** Friday rows 2021-01-01 .. 2025-10-03. Dose F(f): mean Binance BTCUSDT funding
over the card's interval (f - 28 d, f + 1 d) UTC, annualised (86 payments a window; 87 in 126 of 297
windows, where the f-28 00:00 payment's calc_time is a few ms late and so falls inside the open
interval: the interval as written runs 28 days and 16 hours, two payments more than "four
weeks"; kept as frozen). Outcome: ln of the summed squared daily BTC log returns over days f+1 .. f+28 (Yahoo
`BTC-USD`). Controls rv4, rv52 (ln RV of the past 28 and 364 days), c4, c52; NW 4. Pass: b > 0, t
>= 2, rank of t <= 2 of 41 earlier-dose calendars (k 9..48 weeks, shorter than usual because the
funding files start 2020-01) and of 41 surrogates (gating if acf >= 0.8).

**Dry run.** 249 rows, every shifted dose defined. F: SD 0.165 (annual rate), lag-1 acf 0.953
(surrogates gate), end gap 1.08, so **IAAFT** gates (phase shown). corr(F, c52) +0.58,
corr(F, rv4) +0.39. rho_k 0.47 at 9 weeks, 0.26 at 13, near 0 at 17-25 weeks, +0.09..+0.18 at 26-39, near 0
from 40. 38% of payments sit at
the 0.01% default rate, 13% are negative; the smoothing screen's class "stale" is that default
rate (29% of 8-hourly changes zero), not smoothing. **Regime line (cut 2023-01-01, mid-sample;
the #272 cut 2009 lies before every row): FLAG (easy side)**: dose and outcome both fell after
2023 (-0.56 and -1.10 SD), which favours b > 0.

### Gate W84: fails (shifted rank 4 of 41)

**W84: b +1.22 ln-variance units per unit of annual funding (+0.20 per SD of 0.164, about 22%
more variance per SD), NW t +2.46, 249 rows; rank of t 4 of 41 earlier-dose calendars and 2 of
41 IAAFT surrogates (both gating); phase 2 of 41 shown. FAIL on the shifted rank; b, t and the
surrogate rank pass. Dead by the gate.** No replication was run (R84 only after a pass).

Nulls: shifted SD 1.36, median -0.73, range -1.56 .. +2.93; IAAFT SD 1.27 (10% past abs 2); phase
SD 1.47. The three shifted calendars above the true t are k 12, 13, 14 weeks (t +2.73, +2.93,
+2.77; k 11 and 15 give +2.15 and +2.34).

| Cell (ln-variance units per unit of annual funding unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +1.215 | **+2.46** | 249 |
| 1. Horizon 1 week (NW 0) | +0.992 | +2.68 | 249 |
| 2. Horizon 13 weeks (NW 12) | +0.899 | +2.83 | 240 |
| 3. No rv52 | +1.592 | +2.88 | 249 |
| 4. No controls | +1.998 | +4.28 | 249 |
| 5. Mean absolute funding as the dose | +1.257 | +2.29 | 249 |
| 6a. Rows 2021-01 .. 2023-06 | +1.093 | +2.30 | 131 |
| 6b. Rows 2023-07 .. 2025-10 | +1.542 | +1.80 | 118 |
| 7. Without rows 2022-04 .. 2022-12 (Terra, FTX) | +1.083 | +2.31 | 209 |
| 8. Level outcome RV | +0.048 | +2.45 | 249 |
| 9. Downside cell (squared negative returns only) | +1.249 | +1.54 | 249 |
| 10. Return cell: ln(close f+28 / close f), controls c4, c52, rv4 | -0.098 | -0.51 | 249 |

**Reading.**

- **Funding and the next month's bitcoin variance move together beyond past variance, but the
  gate's earlier-dose calendars say a funding level from three months earlier does as well.**
  The true t (+2.46) is second among the IAAFT and phase surrogates but fourth among the shifted
  calendars, behind k 12-14 weeks. Those are not plain echoes of the true dose (rho_k at 12-14
  weeks is 0.19-0.32, lower than at 9-10 weeks, whose t is smaller); a slow common state, such as
  the 2021 bull market's high leverage and high variance followed by a calmer, lower-funding
  2023-2025, gives a link at any lag of a few months. The regime line flags exactly that lean
  (easy side). By the frozen rule this is a fail, and it is read as one: the shifted family is
  the placebo that keeps the dose's calendar, and it does not put the true alignment first.
- **The cells agree in sign and size** (every variance cell +1.5 to +2.9 with controls), so the
  number is stable; the question the gate answers is whether it is the funding at f rather than
  the funding regime, and the answer is "not shown". 249 weekly rows are 4.75 years and one
  leverage cycle; kill-only in any case (smallest rank p 1/41).
- **The cascade claim itself is not sharper than variance in general**: the downside cell (t
  +1.54) is weaker than the gate, while a liquidation cascade is forced selling.
- **No return cost or gain**: the return cell is flat (t -0.51). If the variance link were real,
  a cut on high funding would remove risk without removing return (unlike #172 / #269's
  price-variance spikes); not shown.
- For the live book: no funding input for the coin dial on this evidence.

## Step 3. W85 `crowding-load`

**Mechanism.** Avalanche danger is forecast from the load accumulated on a weak layer, not from
recent slides. Speculators' one-sided futures position is the load; when it must be unwound the
same traders sell together (Brunnermeier, Nagel and Pedersen 2008). Claim: the larger the
absolute net position of non-commercials in COMEX gold futures as a share of open interest, the
higher GLD's realised variance over the next four weeks beyond its own past variance (b > 0).

**Rule (frozen).** Report dates T 2005-11-22 .. 2025-09-23 (shutdown windows dropped). Dose
C(T) = abs(NC long - NC short) / OI (CFTC legacy, code 088691). Outcome: ln RV of daily GLD
returns from the first bar >= T+7 to the first bar >= T+35. Controls rv4, rv52, c4, c52; NW 4.
Earlier-dose calendars k 27..105 weeks (odd); 40 surrogates of the full series 1986-2025.

**Dry run.** 1,020 rows (848 with all 40 shifted doses defined: shifts into the 2013 and
2018-2019 shutdown windows drop rows from those placebo fits). Non-commercials were net long in
99% of gate rows, so C is the speculative long. C: SD 0.116 on the gate rows, lag-1 acf 0.941,
end gap 3.09, so **IAAFT** gates (phase shown). corr(C, c52) +0.63. The full dose series has 165
gaps of more than a week (twice-monthly reports before 1992, shutdowns), treated as evenly spaced
by the surrogates as carded. Smoothing screen on C: class "raw". Regime line (cut 2009): no flag.

### Gate W85: fails (wrong sign)

**W85: b -0.72 ln-variance units per unit of C (-0.083 per SD of 0.116, about 8% less variance
per SD), NW t -2.13 against predicted b > 0, 1,020 rows; rank of t 41 of 41 earlier-dose
calendars and 41 of 41 IAAFT surrogates (both gating); phase 36 of 41 shown. FAIL on the sign,
the t and both ranks. Dead by the gate.** No replication was run (R85 only after a pass).

Nulls: shifted SD 1.00, median -0.71 (min -2.08); IAAFT SD 1.23, median +0.38 (min -1.80); phase
SD 1.36.

| Cell (ln-variance units per unit of C unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -0.715 | **-2.13** | 1,020 |
| 1. Horizon 1 week (NW 0) | -0.663 | -2.17 | 1,020 |
| 2. Horizon 13 weeks (NW 12) | -0.902 | -2.04 | 1,011 |
| 3. No rv52 | -0.556 | -1.65 | 1,020 |
| 4. No controls | +0.823 | +2.26 | 1,020 |
| 5. Signed net / OI as the dose | -0.683 | -2.07 | 1,020 |
| 6a. Rows 2005-11 .. 2015-09 | -0.519 | -1.03 | 510 |
| 6b. Rows 2015-10 .. 2025-09 | -0.083 | -0.17 | 510 |
| 7a. Without rows 2008-07 .. 2009-03 | -0.669 | -2.03 | 980 |
| 7b. Without rows 2013-03 .. 2013-07 | -0.724 | -2.14 | 998 |
| 8. Level outcome RV | -0.0036 | -2.57 | 1,020 |
| 9. Downside cell | -0.220 | -0.48 | 1,020 |
| 10. Return cell: ln(exit / entry), controls c4, c52, rv4 | -0.003 | -0.12 | 1,020 |
| 11. Skewness cell (13 weeks, signed net; predicted b < 0; controls c4, c52, past skew; NW 12) | -1.167 | -2.69 | 1,011 |

**Reading.**

- **Crowded speculative longs in gold are not followed by more variance.** Without controls they
  are (cell 4, t +2.26), but crowding is high in gold's up-trends (corr with c52 +0.63) and
  those carry their own variance; with past returns and past variance in the regression the
  slope turns negative.
- **The negative t sits below every placebo of both gating families** (rank 41 of 41). That is
  the opposite of the claim, seen after the fact: **noted only, post hoc**. It leans on the first
  decade (2005-2015 t -1.03, 2015-2025 -0.17, neither alone near 2), and a sign the card did not
  predict is not a lead without its own card and new data.
- **BNP's own statistic has their sign** (cell 11: crowded longs, more negative skew over the
  next 13 weeks, t -2.69): noted only, one shown cell of a gate that failed, overlapping
  13-week skewness with NW 12.
- No return effect (cell 10, t -0.12). For the live book: no positioning input for the gold
  dial.

**Guesses against results.** W84: the card guessed t between -1.0 and +2.5 (**right**, +2.46),
the downside cell more positive than the gate (**wrong**: +1.54 against +2.46), the return cell
negative (**right in sign**, -0.51, not significant), pass 10% (no pass). W85: t between -1.5 and
+1.5 (**wrong**: -2.13), rank in the middle (**wrong**: 41 of 41), the skewness cell negative but
small (**negative**, not small: -2.69), pass 6% (no pass).

## Caveats

- W84 rests on 249 weekly rows, 2021-2025: one leverage cycle; its shifted family uses k 9..48
  weeks (the funding files start 2020-01), shorter than the monthly gates' offsets, and the card
  said in advance that this makes rank 1-2 harder. The funding interval as written runs 28 days
  and 16 hours (86 payments; 87 in 126 of 297 windows, where the f-28 00:00 payment's calc_time
  is a few ms late and so falls inside the open interval), not exactly four weeks; frozen and
  kept.
- W84's prices are Yahoo's `BTC-USD` UTC-day closes, not the gym's exchange bars; one venue's
  funding (Binance), the largest perpetual venue in the sample.
- W85's surrogate series treats 165 irregular gaps (pre-1992 twice-monthly reports, shutdowns)
  as evenly spaced, as carded; the shifted placebos reach back to 2003 only, where reports are
  weekly. GLD's adjusted close, not gold futures.
- Both outcomes are ln realised variance with overlapping four-week windows; the card states
  why the placebo families are valid for it (they keep the outcome's persistence and replace
  only the dose); the families' SD (1.0-1.5) shows the NW t is oversized, as for W83.
- Two departures from the card's non-gating lines, set in the code before the run: W84 cell 5
  uses the mean of the absolute payment rates, not abs(F) as carded (abs(F), computed after the
  run by review: b +1.200, t +2.40; 8 gate rows have F < 0); W85's dry run printed corr(C, rv4)
  +0.128 instead of the carded corr(C, rv52) (+0.137, computed after the run by review). Neither
  changes a verdict.
- The card's tally "four fail F1 / F2 outright" should read six (M4, M6, M8 on F1; M9, M10, M12
  on F2); the table on the card is right, the sentence under it is not.
- Data terms: Binance files are used for derived statistics only (`docs/data-sources.md` 1.1);
  CFTC COT reports are US government work, public domain (entry added to
  `docs/data-sources.md`); Yahoo daily files as the repo's standing cache.

## Count

**Lead's call after review (reversible by the owner):** W84 is a **new mechanism**, as the card
proposed; W85 is counted **under W22's mechanism** (speculators' net position is the mirror of
hedgers' net position, W22's hedging pressure; the same COT family, as W72 was counted under
W22's). **On `main` after #344: 131 mechanisms, 29 tested by a strategy, none passed; 83 gates
(main's 81 plus W84 and W85; 84 with wide-50's W81, #341, open), five kill-only passes (W32, W36,
W45, W53, W73), each killed by its replication; family bar p < 0.10 / 131 = 0.00076.** (The
card and this lane's first count notes carried both as new: 132; superseded.)

## Follow-ups

- **Do not redo** W84 or W85 with other windows, horizons, venues, shifts or doses (the cells
  were seen). Do not gate the opposite sign of W85 or BNP's skewness on these gold rows.
- **Parked (W84, lead's call)**: no test of W84 on BitMEX XBTUSD funding 2016-2020 or any other
  window chosen after the fail; that would be a rescue. W84 is dead as it stands.
- **DEEPER (method)**: size of a short earlier-dose family (k 9..48 weeks) on a slow weekly dose
  with a persistent variance outcome (W84's design), with shift-wave-1's machinery; joins
  wide-51's open item on variance outcomes (W83).
- **WIDER**: M3 `basis-load` (TFF leveraged funds' Treasury net short to TLT variance), score 4,
  cached, never computed; and M7 `position-concentration` (top-4 traders' share, cached, unseen).
- Parked with the reason: M5 (data, power), M13 (outcome not held, fetches), M11 (data);
  filtered: M4, M6, M8 (F1), M9, M10, M12 (F2).

Rows logged in `tries.md`: 2 `screen` (W84 and W85 with their cells), 4 `note` (the pick, the
count, a corrected count after #344 merged during the lane, and the count after the lead's
calls: W84 new, W85 under W22's).
