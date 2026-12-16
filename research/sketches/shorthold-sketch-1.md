# shorthold-sketch-1: design sketch for the first short-hold test under the CoS rulings (b) and (c) of 2026-12-15

**Sketch, not a card; no outcome read; a future lead turns it into a card with its own step 1.**

Lane `shorthold-sketch-1` (lead 4), 2026-12-16 (UTC). Branch `shorthold-sketch-1` from `main`
3f2314f7, PR #635. Text only: no data file was opened, no guard was run, no number was computed,
no gate and no gate id were asked for, and no `tries.md` row was added (no rule asks for one for a
sketch; `research/open-shadow-sketch.md` had none either). Counts unchanged: 150 mechanisms, 134
gates, bar 0.10 / 150 = 0.00067, z 3.209 (`gate-null.md`, "Count after W133"). Every figure quoted
below comes from an earlier record and is cited to it.

Rules this sketch follows (all in `docs/DECISIONS.md`, 2026-12-15 entries): one design per
mechanism may reach step 2, and a step 2 counts +1 gate whatever it finds; years our own gates
have seen count as seen, whatever sign; a re-test keeps every condition of the original gate,
placebo ranks included, and R1's bar only adds conditions (the "ruling (a)" of this brief);
ruling (b): for a dose with lag-1 autocorrelation of 0.5 or more the bar is the largest of z, the
own simulated value from a null that keeps slow noise, and the real-null value; ruling (c): the
guard is the lower of the mean-t reading and the HAC Sharpe reading, power is taken against the
size-corrected bar, future cards only, the first PASS under it counts only after it has
replicated on separate data, and the 0.70 floor at pooled IR 0.30 does not move. Code route:
`research/lib/r1guard2.guard_power_v2` (#627), the only public route to the new reading.

## In plain words

- **Recommended candidate: `enso-commodity` (W19, dead), design C1 of #612**: the annual change
  in real prices of the non-grain series of the four-century commodity panel (CC0, on disk, no
  outcome ever read by any lane) on a lagged annual ENSO index from a non-price reconstruction,
  outcome years 1675-1949 (about 275 years, 23 series). It is the only candidate with an
  untouched leg long enough for 0.70 at pooled IR 0.30 that is neither W32's nor W41's route.
- **It is a long shot, and so are the other two.** W19 failed with the wrong sign (t -0.92, rank
  32 of 41, wide-9). Most of the 23 non-grain series (metals, coal, wool, meat, hides) have no
  clear route from tropical weather to price; the channel is plausible only for tropical crops
  (sugar, coffee, tea, cocoa, cotton, tobacco), and pooling dilutes it. This sketch's prior for an
  effect of pooled IR 0.30: under 5%.
- **It cannot reach step 1 today.** C1 is an annual design (ppy 1). `guard_power_v2` refuses any
  ppy other than 12 ("ppy 1 needs a ruling first"): the HAC reading was mapped (#614 section 7)
  and ruled for monthly designs only. A ruling on the annual second reading, then a small code
  change with its own tests, must come before C1's step 1. This is the first open question.
- **The dose is not on disk.** One annual ENSO reconstruction file from NOAA NCEI's paleoclimate
  archive (`/pub/` path, robots allow it; terms not yet read). Not a closed host: a lane reads the
  terms first and fetches one named file; if the terms forbid scripts, it becomes one CoS browser
  item. Nothing needs the owner's hands.
- **A PASS would sit unreplicated.** No separate data with useful power is on disk for the
  replication that ruling (c)(3) requires (below). The card must name the replication before step
  2 and state its power; if that power is low, a PASS stays "not counted" for a long time.

## 1. Candidates (W32 and W41 excluded: their short-hold routes are used, W132 and W133)

| # | Candidate | Untouched leg | Why listed | Why it is a long shot |
|---:|---|---|---|---|
| 1 | **C1: `enso-commodity` (W19)**, annual non-grain commodity price change on a lagged ENSO reconstruction (#612 rank 4, `longdata-hunt-1` rank 5) | 1675-1949 outcome years, about 275 years, 23 series (9-10 a year before 1700, 21-23 after 1900; #612). No gate of ours read this panel's outcomes (#584 and #612 read coverage only); W19's own years are 2006-2025 on a fund series. The grain leg is seen by a published study (European grain prices after El Nino, 1500s-1800s, #596 [search]), so RICE and WHEAT are cut (lead's call, see Q2) | Long, open outcome; a dose set by no trader; #612's stand-in dose gave 88.8-90.0% on the old guard (synthetic common AR(1) dose at acf1 0.0 / 0.2 / 0.4, no skip) | Wrong-sign fail on the original; weak channel for most series; annual design not yet covered by ruling (c)'s code; dose not on disk; the one-year skip costs a year and the annual null is wider (c 3.3-3.45 at 200-330 years, #584); reconstructed dose, not as-known |
| 2 | `inflation-memory` (W60), monthly consol excess return on the DFA exponent of inflation, BoE millennium workbook (`longdata-hunt-1` rank 3) | about 1805-1990 (185 years); W60 and W63 used 1991-2024. From 1846 (the later-reconstruction cut): about 155 years | Monthly, so `guard_power_v2` takes it as it is; outcome on disk | **Not a short-hold design at all**: the dose is a rolling 120-month window, persistent by construction, so a one-month hold leaves the position persistent and ruling (b)'s slow-noise bar applies in full. #612 dropped it for that reason. At 155 years even the analytic figure is 0.70 / 0.63 (`longdata-hunt-1`). It would be the HAC reading's test case, not a short-hold one |
| 3 | `ts-carry` (W76, W79), Norwegian bond excess return on yield minus short rate, Norges Bank series (`longdata-hunt-1` rank 4) | 1820-2005, about 186 years (Norway in the multi-asset carry study not checked) | Monthly, on disk | F2 fails as written (own-yield dose); the yield dose is persistent (not short-hold); a thin pre-1914 market; the UK consol-slope leg covers the same years |

**Recommendation: candidate 1 (C1, W19).** It is the only one that is short-hold in substance
(one position per year, each year's position set afresh by that year's dose) if the
reconstruction's lag-1 autocorrelation is low, and the only one whose leg nobody has read.
Candidates 2 and 3 fail the short-hold premise before any power question. All three are long
shots; C1 is the least bad, not a good bet.

Checked and not listed: `fed-hiking` (#586: 111.5 untouched years), `xtsmom` (#585: 45),
`temperature-premium` (W29: channel), sunspots W35 (re-test guard needs twice 0.69),
`geomagnetic-storm` W16 (daily claim), the eight-century rate panel (no tradable return), the
commodity trend leg 1675-1799 (seen by the trend book, CoS ruling in #612), B2/B3 (never carded
for W32), A2/A3 (never carded for W41).

## 2. C1's forks, each closed

### Mechanism, sign and booking

- Mechanism: W19 `enso-commodity` (wide-9): El Nino cuts tropical crop yields and raises
  commodity prices over the following year. **Sign b > 0** (higher price change after a warmer
  ENSO year), W19's sign unchanged.
- Re-test of W19 with **design C1 only**. No other W19 design is ever carded (one design per
  mechanism). Step 2, if it runs, counts **+1 gate in N under W19** (no new mechanism) whatever it
  finds; the gate id comes from the lead before any outcome is read. A step-1 stop or an abort
  books no gate.
- Ruling (c)(2) is met: W19 is not one of #586, #604, #607, and the leg is one nobody has read.

### Dose

- **Source:** one annual ENSO reconstruction (Nino 3.4 or Nino 3 temperature, or a unified ENSO
  index) from NOAA NCEI's paleoclimate archive, chosen on metadata alone, before the file's values
  are looked at, by these criteria in this order: (i) built only from natural proxies (tree rings,
  corals, ice): **any reconstruction that uses documentary records is out**, because famine and
  drought chronicles can carry price information; (ii) annual values covering at least dose years
  1632-1947 (the leg with the skip, plus the 41-year placebo shift); (iii) a single published
  series or the published ensemble median, never one ensemble member; (iv) open terms. Ties: the
  longer coverage, then the earlier publication. Examples to check against the criteria [memory,
  not verified]: Li et al. (2011 or 2013), Emile-Geay et al. (2013), McGregor et al. (2010), Cook
  et al. (2008). The card names the one file and its sha256.
- **Orientation:** positive = El Nino (warm). An index of the opposite sign is multiplied by -1.
- **Transform:** the value as published, standardised to mean 0 and SD 1 over dose years
  1632-1947 (dose only; no outcome enters).
- **Year label:** as the file labels its ENSO year; if the file uses a season centred on
  December-February, the year of the January. Fixed on the card from the file's readme.

### Outcome, hold, leg and rows

- **Outcome:** y_i(t) = log real price of series i in year t minus that in year t-1, as the panel
  gives it (Harvey, Kellard, Madsen and Wohar 2010, CC0), for the 23 non-grain series (all except
  `RICE` and `WHEAT`, the labels `longdatashorthold1.GRAIN` already uses). No sub-selection (the
  tropical crops are shown only, never deciding).
- **Position and hold:** P(t) = D(t-2): a one-year skip, because the panel's prices are likely
  year averages, so the change to year t overlaps year t-1 (#584's skip design, #612's limit).
  Held one year: each outcome year carries its own position, no overlap.
- **Leg:** outcome years 1675-1949. A row is kept if the series has a price above zero in t and
  t-1 and D(t-2) exists. No volatility scaling (as #612's power run); a scaled cell is shown only.
- **Untouched-years check (written into the card's code as a test):** (1) no gate in
  `gate-null.md` lists any of the panel's series or years 1675-1949 for any mechanism; (2) the
  records that touched the panel (#584, #612) state coverage reads only; (3) W19's own seen years
  (2006-2025, fund series) and the grain series are outside the leg; (4) the card's lane makes a
  literature search for any published ENSO test on non-grain prices before 1950 and records it
  ([search]); a hit on the same years cuts the leg before step 1, never after.

### Statistic, controls and effects

- **t function:** pooled OLS y_i(t) = a_i + b P(t) + e with series fixed effects (`effects =
  "market"` in the engine, the within-series demeaning; **never "two-way"**, which would remove
  the common dose), t of b by Driscoll-Kraay (`powercalib1.dk_bt`), Bartlett, **2 lags** (the
  lags #612's C1 run used; the card may set another number only before step 1, and the guard runs
  with the same number).
- **Controls:** none (W19 had none; F2 passes outright: ENSO does not follow prices).
- Shown at step 2 beside the verdict, never deciding: the six tropical crops alone; the
  volatility-scaled cell (each change divided by its own trailing 20-year SD of changes to t-2);
  the leg split at 1825.

### The bar under ruling (b)

- `dose_acf1` (`r1guard2.dose_acf1`, on the raw dose grid) is measured at step 1. If it is 0.5 or
  more, ruling (b) applies in full and the slow-noise cell is required (it is in the cell list
  anyway).
- **Cells:** `shortrateuklong1.CELLS` (Gaussian, t(4), slow20: w_slow 0.2, phi_slow 0.5), as
  #612's `ANNUAL_CELLS`. No stale cell (no stale index in this panel). The card states slow20 as
  its slow part and notes the averaging risk (year-average prices give the outcome's changes a
  moving-average part; slow20 is the stress cell for it).
- **Draws:** 100,000 null draws, 2,000 power draws, the 50,000-draw probe (`PROBE_DRAWS`), seeds
  1313, 9071, 5557 and 2468 (as #616 and #621), `workers=3`. The lowest over seeds binds.
- **Critical value c = the largest of:** z at the bar on `main` on the day of step 2; the own
  simulated value (`guard_power_v2`'s `bar`, the largest over all cells and seeds); the real-null
  value at step 2 (`real_null`): 100,000 stationary block-bootstrap resamples of outcome years
  (`aqrcentury1.stationary_indices`, mean block 5 years, whole years resampled so the cross-section
  moves together; position fixed; the same t as the gate; the one-sided 1 - 0.10 / mechanisms
  quantile). Step 1 runs without `real_null` (`real_null_used` False) and says so; step 2 judges
  against `size_corrected_bar(...)` with it.

### Placebo and other conditions inherited from W19 (a re-test keeps every one)

W19's gate (wide-9) passed only if all four held. Each carries over, translated to this panel:

1. **Sign and size:** b > 0 and t >= c (R1's bar replaces wide-9's t >= 2; it only adds).
2. **Placebo rank:** the dose calendar moved earlier by k whole years, k = 2 .. 41 (k = 1 left
   out, as wide-9: ENSO events span two calendar years); the true t must rank among the 2 highest
   of 41, strictly above counts, ties in the true calendar's favour; a row whose shifted dose is
   undefined drops from that calendar only (#621 amendment A's form).
3. **Dose shape:** mean y over strong El Nino years exceeds the mean over weak El Nino years.
   wide-9's ONI thresholds (1.0 and 0.5 degrees) are translated by share: the shares of ONI seasons
   at or above 1.0 and in [0.5, 1.0) over 1950-2025 (dose only, from the ONI file wide-9 used)
   become quantiles of the standardised reconstruction over the leg's dose years. See Q4.
4. **The paper's years:** wide-9 asked b > 0 in Cashin, Mohaddes and Raissi's years. Here: b > 0
   (sign only) with the same annual design on the same 23 series over outcome years 1979-2005 (the
   panel's end), the dose from the instrumental ONI (calendar-year mean) because the reconstruction
   may stop earlier. Those years become seen by this gate. See Q3.

No dose surrogates: W19 had none, and a later rule only adds conditions it names. The rank must
be modelled at step 1 (`powercalib1.calendars_bt` with the 40 shifted calendars, as
`cabinetukshort1.rank_power`), and that rank-modelled power must also be at least 0.70.

### Aborts (an abort books no gate)

- Before step 1: no ruling on the annual reading (Q1) or no code for it; the dose file fails a
  criterion, or its terms are not open; the reconstruction does not cover dose years 1673-1947 (the
  true calendar); the literature search finds the leg seen.
- Step 1: the lower reading below 0.70 on any seed, or the rank-modelled power below 0.70: stop,
  no gate, C1 is W19's spent design.
- Step 2: any file's sha256 differs from the card's; kept rows fewer than 98% of step 1's
  coverage count (expected: equal).

### Verdict words (exactly one)

- **"Pass under the HAC reading, not counted until replicated (re-test of W19)"**: t >= c and
  conditions 2, 3 and 4 all met.
- **"Fail: W19 stays dead"**: 0 < t < c, or t >= c with any of conditions 2-4 missed (the record
  names which).
- **"Fail, wrong sign: W19 stays dead"**: t <= 0.

Either way +1 gate in N. Nothing is re-run under another lag, skip, leg, series set or dose.

### Replication under ruling (c)(3)

The first PASS under the new reading counts only after it replicates on separate data. The card
names that data and its design before step 2, with its own dose-only power. Options, best first:

1. **Asian price series outside the panel** (the Allen-Unger deposit, CC BY-SA 4.0, statistics
   only, never republished; #612 saw file names such as rice and wheat prices at south-Asian
   places): separate places, possibly long. Tier 2 host: frequency and spans unknown until the
   CoS browser opens at most 15 file previews (the item #612 already wrote).
2. **The 1850-2025 real commodity panel** (Jacks, on disk, open): only about 1950-1978 is separate
   (1850-1949 overlaps the leg; 1979-2005 is read at step 2 by condition 4 and lies inside the
   paper's years 1979-2013, so it counts as seen; 2006-2025 is W19's seen span); about 29 years, so
   its power at pooled IR 0.30 is very low (analytic Phi(0.30 x sqrt(29) - 3.2), about 6%).
3. Forward data: decades.

If no option reaches a power the lead accepts, the card says a PASS would stay "not counted"
until one exists. A replication run is its own gate (+1 in N).

## 3. What step 1 must show (dose only; synthetic outcomes)

- The dose file's name, sha256, criteria met, coverage, and `dose_acf1` on the raw grid (and
  acf2, acf3 for the record).
- `guard_power_v2(grid, 1, "market", 2, 100_000, shortrateuklong1.CELLS, seed=s, workers=3)` for
  each of the four seeds, **once the annual reading is ruled and coded** (Q1): the lower of the
  two readings at pooled IR 0.30 against the size-corrected bar, **at least 0.70 on every seed**;
  the bar and its terms; `real_null_used` False.
- The rank-modelled power (40 calendars) at least 0.70 on every seed.
- Twice the earlier best: W19 has no simulated figure (its rows are held P0 bars; the CoS ruling
  keeps a power simulation on them out, #612). Analytic about 1.5% at pooled IR 0.30, so the
  half needs about 3% and will not bind (Q5).
- Coverage only from the panel (which cells hold a price above zero, as #584 and #612); no price
  value in any number.

## 4. Data to fetch

| What | Host and tier | Who |
|---|---|---|
| One annual ENSO reconstruction file (the dose) | NOAA NCEI, `/pub/paleo` path; robots allow `/pub/` (`longdata-hunt-1`); terms not read | The card's lane: read the terms page first; if open, fetch the one named file into the cache with a sha256 line. If the terms forbid automated access: one CoS browser item |
| Instrumental ONI (conditions 3 and 4) | NOAA CPC text file wide-9 used (public domain) | Use the held copy if one exists; else the lane re-reads robots and fetches the one file |
| Allen-Unger previews (replication option 1) | dataverse.nl, Tier 2 (`Disallow: /`) | CoS browser only, at most 15 previews, frequency and first and last dates |
| Outcome panel | on disk (#584) | nothing to fetch |

No Tier 1 host and nothing for the owner's hands.

## 5. Open questions (for the lead or the CoS)

- **Q1 (blocking, CoS):** the annual second reading. `guard_power_v2` refuses ppy 1. Options: (a)
  a HAC Sharpe with an annual lag rule fixed now (e.g. the card's 2 lags, or a rule of thumb at
  T about 275); (b) the direct annual Sharpe (no square root of 12, so the reason for ruling (c)
  is absent at ppy 1); (c) the mean-t reading alone. Whichever is ruled, the size-corrected bar of
  ruling (b) and the replication of (c)(3) should apply unchanged, and the code change gets its
  own tests before C1's step 1.
- **Q2 (lead):** cutting RICE and WHEAT carves the sample after reading the literature
  (`longdata-hunt-1` rank 5 says so). Accept the cut, or drop C1.
- **Q3 (lead):** how W19's condition 4 is kept (the sketch's proposal: sign only on 1979-2005 with
  the instrumental ONI). Dropping it is not allowed under the re-test ruling.
- **Q4 (lead):** the threshold translation for condition 3 (share-matching proposed).
- **Q5 (lead):** twice-the-earlier-best on the analytic figure, since W19's rows are P0.
- **Q6 (lead):** which replication option the card names, and the minimum replication power below
  which a PASS is recorded as "not counted, no replication possible yet".
