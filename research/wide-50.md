# Wide 50: one carried candidate gated (W81 `capacity-drop`, a kink in the utilisation premium on real-time data: fails, wrong sign), the other filtered (M8); eleven mechanisms from infrastructure engineering, scheduling theory, coding theory, sedimentology, geomorphology, bibliometrics, ethology, anaesthesiology, naval architecture, pharmacodynamics and the thermodynamics of computation scored before any price

Lane `wide-50` (WIDER, cloud lead), 2026-12-07 (UTC, about 07:50-08:35). Branch `wide-50` (from
`main` 3bbcc80; `main` 478a6f2, shift-wave-1, merged in before the record), PR into `main`.
Research only: fake money, keyless public data, no change to the gym, the daily runner or the
live strategies. Train only: no return after 2025-10. Inputs fetched in the cloud container on
2026-12-07 (1.5 MB under `wide-50/`; the French files are wide-49's fetch of the same day;
nothing raw in git). Hosts outside the cloud's allowed list are refused by its proxy and were
not worked around.

- Card [`cards/wide-50.md`](cards/wide-50.md): part A (the choice and gate W81) pushed
  b58d951 at 08:00:48 UTC, part B (eleven scored mechanisms) pushed 40639e6 at 08:12:18, both
  before any return was read.
- Code `research/lib/wide50.py` (gate), `research/lib/wide50_fetch.py` (Philadelphia Fed, P8),
  offline tests `tests/test_wide50.py` (11), pushed before the dry run (d5aad07).
- Output [`results/capacity-drop.md`](results/capacity-drop.md) (dry run:
  [`results/capacity-drop-dry.md`](results/capacity-drop-dry.md), pushed before the real run,
  28ea778).
- One dry run, one real run; no code changed between them.

**Count carried in** (`gate-null.md`, "Count after W80"): 128 mechanisms (127 if the lead counts
W80 under W38's or W44's), 29 tested by a strategy, none passed; 79 gates, five kill-only passes
(W32, W36, W45, W53, W73), each killed by its replication; bar 0.10 / 128 = 0.00078.

## Part A, step 1. Which of wide-49's two carried candidates

Full reasoning on the card. In short:

- **M8 `forecaster-switching` is filtered, not gated.** Its dose is a published survey and its
  claim a contrarian mispricing: that fails F1 (no flow, no compensation for risk), the ground
  on which wide-20 filtered P10 `consumer-sentiment`; and F2 fails as a story (extrapolators
  follow past returns). Read as a "low-premium state" it passes F1 but is then the appetite /
  fear premium of W45 and W34 in other words and scores 3. The data add to it: the surveyed
  index changed four times, the base level on the questionnaire is weeks older than the
  answers, and the Philadelphia Fed does not support the 1952-1990 series.
- **M6 `capacity-drop` is picked (score 5), with its threshold moved before any outcome.**
  wide-49's hinge "above the own past 90th percentile" of total capacity utilisation is active
  in 10 of 658 months in one spell (1973) if the past is everything since 1967, in 30 of 598
  months in five spells with a ten-year past (dose-only counts): no test. The knot is put at
  the series' own ten-year norm instead (the critical density of the fundamental diagram sits
  mid-range; the utilisation rate at which price pressure was found to start was about the
  long-run mean). The series is manufacturing utilisation (monthly from 1948) and the dose is
  read as known from the Philadelphia Fed's real-time vintages (1979-08 on; P8 vintage has no
  `G.17 CAPUTL.B50001.S` vintage at 1990-12-31, one at 1996-12-31).
- **A precedent wide-49 did not cite**: wide-22's Q1 `kingman-bottleneck` is the same
  nonlinearity near the ceiling, filtered there as a duplicate of W36's channel, with the class
  "parked with W36". W81 is therefore a test inside a dead class, run because the carried
  follow-up asked for one of the two, the kink was never put to a number, and real-time
  utilisation was never used. It counts under W36's mechanism.

## Part A, step 2. Reproduction before the gate (the cloud's data rule)

W80's result file was rebuilt with wide-49's code from the cloud cache
(`uv run python -I research/lib/wide49.py`): **byte for byte the same** as the published
`results/output-variability.md` (b -3.356, t -1.20, 1,011 rows, ranks 41/41 and 39/41). The
French pipeline W81 runs on is the one W80 and W51's reproduction ran on. (Logged as a note
row.)

## Part A, step 3. W81 `capacity-drop`

**Mechanism.** On a road, flow rises with density up to a critical density and falls beyond it.
Translated: up to its norm, more utilisation of capacity is more output; above it bottlenecks
bind and the expansion is at risk of the jam. As a premium: the required return falls with
utilisation (W36's output-gap premium) and falls faster above the norm. Predicted: a negative
coefficient on the positive part of the gap, beside the gap itself (b_H < 0).

**Data.** Philadelphia Fed real-time data set, capacity utilisation in manufacturing: 568
monthly vintages 1979-08 .. 2026-11, each read as published in its month (the vintage labelled
m+1 holds months up to m). French Mkt-RF monthly and daily, months to 2025-10.

**Rule (the card's, frozen).** G(m) = utilisation in month m minus its mean over the 120 months
before, inside the vintage labelled m+1; H(m) = max(G(m), 0). Entry at the end of m+1; outcome
Mkt-RF over m+2 .. m+13; regression on H, G, c12, c1, rv; NW 12; rows 1979-07 .. 2024-09. Pass:
b_H < 0, t <= -2, -t rank <= 2 of 41 earlier-dose calendars (k 25..103, controls at m), rank
<= 2 of 41 surrogates if the acf of H >= 0.8.

**Dry run** (08:15 UTC). 543 rows, none dropped, every dose from the vintage of its own month
(lag 0 in all). G on the gate rows: mean -0.42, SD 3.82, -13.5 .. +5.7 points. **H > 0 in 61% of
the rows, in six separate spells.** H: SD 1.37, **lag-1 acf 0.958 (the surrogates gate)**, both
ends zero, so the gating family is **phase** by the card's end-gap rule (IAAFT shown).
corr(H, G) +0.73, corr(H, rv) -0.22. The as-known gap and the gap from today's revised series
differ by 1.14 points on average. **Regime line (#272, cut 2009): no flag**; cut 1995 (shown): no
flag.

### Gate W81: fails (wrong sign)

**W81: b_H +1.69% over twelve months per point of utilisation above the norm (+2.31% per SD),
NW t +1.00, 543 rows 1979-07 .. 2024-09; rank of -t 28 of 41 shifted calendars and 27 of 41
phase surrogates (both gating); IAAFT 30 of 41 and pair-shifted 17 of 41 (shown). FAIL on the
sign, the t and both ranks. Dead by the gate.** (Kill-only in any case: smallest rank p 1/41 =
0.024 against the bar.) No replication was run (R81 was fixed to run only after a pass).

Nulls: shifted SD 0.51, median +0.80, none past abs 2, range -0.01 .. +1.77; phase SD 1.45, 20%
past abs 2; IAAFT SD 1.37, 12%; pair-shifted (H and G both at m - k) SD 1.35, median +1.43, 15%.

| Cell (% over twelve months per point of H unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | +1.686 | **+1.00** | 543 |
| 1. Horizon 3 months (NW 3) | +0.924 | +1.58 | 543 |
| 2. Horizon 6 months (NW 6) | +1.986 | +1.77 | 543 |
| **3. Linear gap alone (b_G per point of G; predicted < 0)** | -0.270 | -0.55 | 543 |
| 4. Hinge without the linear gap | +0.217 | +0.19 | 543 |
| 5. No market controls (H and G only) | +2.250 | +1.43 | 543 |
| 6a. Rows 1979-07 .. 2001-12 | +1.214 | +0.55 | 270 |
| 6b. Rows 2002-01 .. 2024-09 | +0.598 | +0.26 | 273 |
| 7. Post-sample rows 2009-01 .. 2024-09 | -3.116 | -1.53 | 189 |
| 8. Long sample 1966-08 .. 2024-09 (early rows from the 1985-07 vintage) | +1.929 | +1.77 | 698 |
| 9. Current-vintage dose (P8 `G.17 CAPUTL.B00004.S` 2026-12-07, L = m) | +0.083 | +0.06 | 543 |
| 10. Total industry (P8 `G.17 CAPUTL.B50001.S`, current vintage) | +0.333 | +0.22 | 543 |
| 11. wide-49's threshold: hinge above the past 90th percentile of G, beside G (42 active rows, 7 spells) | +0.742 | +0.21 | 526 |
| 12. Knot at the past median of G | +1.169 | +0.81 | 526 |
| 13. 60-month norm | +2.571 | +1.79 | 543 |
| 14a. Without rows 2008-01 .. 2009-12 | +0.813 | +0.47 | 519 |
| 14b. Without rows 2019-10 .. 2021-12 | +1.584 | +0.92 | 516 |
| 15. Twelve-month change of utilisation added as a control | +1.519 | +0.88 | 543 |
| 16. Crash cell (pp of a 20% fall within a year, per point of H; predicted > 0) | -5.197 | -1.74 | 543 |

**Reading.**

- **No kink of the predicted kind.** Above its norm the relation between utilisation and the
  next year's excess return does not turn more negative; the estimate leans the other way
  (t +1.00), on the gate and on fifteen of the sixteen shown return cells with the hinge. Only
  the post-sample rows (cell 7, 189 rows, t -1.53) have the predicted sign: **noted only**.
- **The positive lean is what the design gives without any link.** Both placebo families that
  keep the calendar lean positive: the plain shifted family (median +0.80, every one of the 40
  at or above -0.01) and the pair-shifted one (median +1.43). The gate's +1.00 sits inside
  both. It is not a lead for the opposite claim.
- **No linear utilisation premium on real-time data either.** The gap alone (cell 3) has the
  sign of W36's and Cooper and Priestley's output-gap premium and a t of -0.55 on 45 years.
  W36's class stays dead in the linear form and now in the kink form.
- **The traffic claim itself (cell 16) has the wrong sign**: a 20% fall within the year was
  rarer, not more frequent, after utilisation above the norm (t -1.74, not significant).
- **The t statistic of this slow hinge is oversized**: the surrogate families have SD 1.37 to
  1.45 and 12-20% past abs 2, so cells with abs t up to 1.8 (cells 1, 2, 8, 13, 16) are inside
  the noise, whichever sign they have.
- **Vintage effect.** Today's revised series gives +0.06 against the as-known +1.00, and the
  two gaps differ by 1.14 points on average: benchmark revisions of capacity move the gap by
  about a third of its SD. Neither series shows anything; the as-known one is the honest one.
- **wide-49's own threshold (cell 11)**, on the ten-year-detrended gap: 42 active rows in seven
  spells, t +0.21.

**Guess against result.** The card guessed t between -1.5 and +1.5 (**right**, +1.00), a rank
in the middle third (**right** on the phase family, 27; just outside on the shifted, 28), the
linear gap alone negative with abs t under 2 (**right**, -0.55), pass 3% (no pass).

## Caveats

- Six spells above the norm in 45 years are the real sample; kill-only by design.
- Phase surrogates do not keep the hinge's shape (61% positive, the rest exactly zero); the
  card's end-gap rule chose them because both ends of H are zero. The IAAFT family, which keeps
  the shape, gives rank 30 of 41: the same verdict.
- The plain shifted family is tight and off-centre (SD 0.51, all at or above -0.01): a shifted
  hinge beside the current gap is not the gate's design, where the hinge sits beside its own
  gap. shift-wave-1 (merged the same morning) found that a tight family is the worse-sized
  kind. The pair-shifted family (shown) is the closer placebo and is also off-centre. Moot
  here; a point for the next kink or interaction gate (follow-ups).
- The gate rows start with the first real-time vintage (1979-07). The long sample (cell 8)
  reads months before that from the 1985-07 vintage: look-ahead through revisions, and a
  monthly series the market did not have before 1977.
- A vintage "labelled m+1" is the Philadelphia Fed's record of the release of that month
  (about mid-month); the release days were not checked one by one against month-ends.
- The norm is taken inside each vintage, so a benchmark revision changes G through both terms.
- One market, one dose series.

## Count

W81 counted **under W36's mechanism** (the card's call: a kink is a shape of the output-gap
premium, not a new cause): **128 mechanisms** (127 if the lead counts W80 under W38's or
W44's), **29 tested by a strategy, none passed; 80 gates** (main's 79 plus W81), five kill-only
passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 / 128 =
**0.00078**.

Updated after merging main (desktop lead, 2026-12-07, on takeover): main had moved to 130
mechanisms and 81 gates (W82 and W83, wide-51, #344). W81 stays under W36's mechanism, so **130
mechanisms (129 if W82 is counted under W38's), 29 tested by a strategy, none passed; 82 gates**
(main's 81 plus W81), five kill-only passes, each killed by its replication; family bar p < 0.10 /
130 = **0.00077** (pending: #349 wide-52 (W84, W85) and #350 reversal-3rd-1 (R64), open).

## Part B. Eleven mechanisms from unused fields, scored before any price

Claims, doses, sources, dating and outcomes are on the card, one paragraph each; scores by
wide-11's filters and wide-10's six points. None is gated in this lane. The literature facts
behind them are from memory (marked `[memory]` on the card), not checked today.

| # | Candidate (field) | Score | Counts under | Status after this lane |
|---|---|---:|---|---|
| P1 | `public-capital` (infrastructure engineering: public works as a shared input; Belo and Yu 2013; a high government investment rate, a higher premium) | **5** | new | **WIDER follow-up, ready to card** (data facts below) |
| P2 | `maturity-wall` (scheduling theory: bunched deadlines; the short-term share of corporate debt as rollover risk) | 4 | new; W38's if the cycle carries it | not gated; data reachable, today's vintage only |
| P4 | `coin-resuspension` (sedimentology: old coins moving again as long-term holders' selling) | 4 | new for coins | **parked: data** (no active-supply metric in Coin Metrics' community tier) |
| P3 | `liquidity-redundancy` (coding theory: liquid buffers as redundancy) | 3 | W46 `ipo-heat` (corporate choices as timing) | parked |
| P7 | `sentinel-calls` (ethology: central-bank speech counts as alarm calls) | 3 | W27 `congress-workload` | parked |
| P8 | `duration-half-time` (anaesthesiology: mean duration of unemployment) | 3 | W73 | parked |
| P9 | `free-surface` (naval architecture: runnable liabilities) | 3 | W68 `credit-boom-breadth` | parked |
| P11 | `difficulty-drop` (thermodynamics of computation: miners' exit) | 3 | wide-1's C4 (killed) | parked: a killed idea in other words |
| P6 | `capital-age` (bibliometrics: obsolescence of the capital stock) | 2 | W48 `inventory-build` | parked |
| P5 | `tightening-threshold` (geomorphology: intensity-duration threshold of rate rises) | filtered | `fed-hiking` | F1: announced decisions, a mispricing story |
| P10 | `stimulus-tolerance` (pharmacodynamics: weaker response to repeated stimulus) | filtered | W20 | F1: announced doses, the response is the day's price move |

Eight of the eleven are a tested mechanism in other words or fail a filter, as in wide-49
(twelve of thirteen). Fields looked at and dropped because a lane had used them: sleep science
(wide-20), conflict studies and military spending (W25, wide-12's D3).

**Data reality in the cloud for the top two (2026-12-07; coverage only, no value read).**

- **P1 `public-capital`.** P8 `BEA A782RC quarterly` (title checked: gross government investment),
  quarterly 1947-01 .. 2026-07, 319 rows, none missing; P8 `BEA government net capital stock annual` (current-cost net
  stock of government fixed assets), annual 1925 .. 2024, 100 rows. **P8 vintage has vintages of the
  investment series only from 2012 or 2013** (none at the six dates tried from 1975-12-31 to
  2011-12-31, present at 2013-12-31), so an as-known dose covers about twelve years; `GCEC1`
  (real government consumption and gross investment together, a wider quantity) has vintages
  at 1992-12-31 and 2000-12-31. The Philadelphia Fed's real-time data set is said to carry
  government purchases from 1965; **not opened today**. A gate would run on today's vintage
  1947-2024 (about 290 quarterly rows after a five-year norm: kill-only) with the as-known cell
  on the short span, or on the wider real-time quantity. robots.txt of both hosts allows it.
- **P2 `maturity-wall`.** P8 `BOGZ1FL104140006Q` (title checked: non-financial corporate
  business, short-term debt as a percentage of total debt), quarterly 1945-10 .. 2026-04, 323
  rows of which 18 are missing (consistent with year-end values only before 1952; not looked
  at row by row); an annual twin from 1945. **P8 vintages from 2019 only** (none at
  2018-12-31): a gate has to use today's vintage, with the look-ahead-through-revisions caveat
  W77 carried.
- **P4 availability probe.** The community tier of the Coin Metrics API lists 31 metrics for
  BTC (active addresses, exchange flows and supply, hash rate, issuance, supply, transfers
  among them); none is an active-supply, coin-age or difficulty metric. P4 is parked on data,
  and P11's difficulty would have to be rebuilt from the hash rate, which info-1 screened.
  `community-api.coinmetrics.io` has no robots.txt (404).

**Hosts.** Blocked in the cloud: `coinmetrics.io` (proxy 403; only its robots.txt was asked
for). Reached and allowed by robots.txt: `www.philadelphiafed.org`, P8's host,
P8's host, `community-api.coinmetrics.io`. No other host was tried.

## Assumptions (nobody to ask; defaults taken)

- Dose-only counts (how often a hinge is active) were read before the card to choose between
  the candidates and to place the knot. No return was read before the card was pushed.
- W81 is counted under W36's mechanism; the lead may see it otherwise.
- The gate uses real-time rows only (1979 on) and shows the longer revised sample as a cell,
  because the brief asks for doses dated as the market could know them.
- Part B was written onto the same card and pushed before any return was read, so its scores
  are clean of W81's result.

## Follow-ups

- **Do not redo W81** with other knots, norms, horizons or utilisation series: cells 1, 2 and
  10-13 were seen. The output-gap class is closed on US data in the linear form (W36 / R36) and
  the kink form (W81); only a test across countries would be new (wide-22's item, low prior).
- **Do not gate M8** as a contrarian sentiment dose (filtered on F1 and F2). A different
  candidate would be the survey's expected change read as a required return (predicted b > 0,
  F1 (b)): dose ln(12-month forecast / 6-month forecast) to avoid the stale base, 77 surveys
  1952-1990 plus the S&P 500 series after 1990 (in `medians.xlsx`, not opened); power 0,
  parked.
- **WIDER**: P1 `public-capital` (score 5, new): card it with the data facts above; Belo and
  Yu's sign (b > 0), the cycle control in the gate cell, today's vintage as the gate dose with
  the as-known cell from 2013, and a look at the Philadelphia Fed's real-time government
  purchases before the card is frozen.
- **WIDER**: P2 `maturity-wall` (score 4): today's vintage only; cycle control in the gate cell.
- **DEEPER (method)**: for a gate whose dose is a transform of a variable that stays in the
  regression (a kink, an interaction), the plain shifted family is tight and off-centre (here
  SD 0.51, all 40 at or above -0.01) and the pair-shifted one is wider and off-centre too
  (SD 1.35, median +1.43): a planted-null size study with shift-wave-1's machinery, and the
  pair shift as the carded family for such gates.
- Parked from part B, with the reason: P4 (data), P3, P7, P8, P9 (a tested mechanism in other
  words, score 3), P11 (a killed idea in other words), P6 (score 2); filtered: P5, P10 (F1).

Rows logged in `tries.md`: 1 `screen` (W81 with its cells), 4 `note` (the pick, part B's scores,
the reproduction check, the count).
