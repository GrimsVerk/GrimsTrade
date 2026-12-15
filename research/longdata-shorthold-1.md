# longdata-shorthold-1: under R1 as read today, the long-data route is open for short-hold doses; three designs on about 200 untouched years clear 0.70 at pooled IR 0.30 on their lowest cell and reading, a fourth only on a stand-in dose

Planning lane `longdata-shorthold-1` (WIDER, lead 4), 2026-12-15 (UTC). Branch
`longdata-shorthold-1` from `main` 0372c15d, PR #612. Card
[`cards/longdata-shorthold-1.md`](cards/longdata-shorthold-1.md), pushed 54d419f0 (20:14:45 UTC)
before any number. **Dose-only power with synthetic outcomes: no share, consol or commodity
return, no short rate and no statistic involving an outcome was read or computed; the Bank of
England workbook was not opened; the four-century price file was opened for coverage only (which
cells hold a price above zero, as #584), no price value entering any number.** No gate, no gate id, no card for a re-test (the lead decides).
Counts unchanged (150 mechanisms, 30 tested, 132 gates, ten kill-only passes; bar 0.10 / 150 =
0.000667, z 3.209). Code `research/lib/longdatashorthold1.py` (run under `p8audit.py`; reuses
`cabinetuklong1`, `droughtuklong1` and `shortrateuklong1.guard_power` unchanged); tests
`tests/test_longdatashorthold1.py` (6, offline, synthetic); numbers
[`results/longdata-shorthold-1.md`](results/longdata-shorthold-1.md) / `.json`. 3 worker
processes, about 4 minutes of wall time. One new request: the robots file of the Allen-Unger
deposit host (below). Builds on `longdata-hunt-1` (#596), #586, #604, #607 and the CoS's browser
round of 2026-12-15 (two #596 items).

## In plain words

- **The question.** #586, #604 and #607 failed R1's guard at about 200 untouched years because
  their positions are held for months (position lag-1 autocorrelation 0.83-0.94): with slow noise
  the direct-Sharpe reading falls to 38-47%. Does a design whose natural position lasts about a
  month do better on the same years?
- **Yes, on R1 as read today.** On the same legs, with the same engine and the same four noise
  cells, short-hold versions of the same doses keep both readings near the analytic figure:
  - **B1** `drought-inflation` (W32, wet sign as #604's card): one month's standardised England
    and Wales rainfall, held one month after a one-month skip; acf1 0.05; untouched 1767-1961,
    194.7 years: **lowest 80.7%** (both seeds 80.7-81.7%; 80.3% on a third seed, 5557, in the
    review of #612).
  - **B2** same mechanism, harvest-season form: the June-August rainfall total, held in October
    only (one position month a year); acf1 0.00: **lowest 75.9%** (75.9-76.3%). Its acf1 is
    zero by construction (eleven of twelve months are zero); the meaningful persistence figure is
    the year-to-year one, acf12 -0.017.
  - **A1** `cabinet-collapse` (W41): #607's 42 event months, held one month (m+2); acf1 0.01;
    untouched 1721-1920 plus 1960-1975, 216 years: **lowest 74.2%** on this lane's two seeds
    (74.2-76.2%) and **73.5% over three seeds** (seed 5557, slow20, mean-t, review of #612; the
    lower counts), **but only with
    the stale three-share years 1721-1825 in**: from 1825-04 (111.8 years) 20.5%.
  - **C1** `enso-commodity` (W19), annual, non-grain series of the four-century commodity panel,
    1675-1949 (275 years): **about 89-90% on a synthetic stand-in dose** (common AR(1), acf1 0.0 /
    0.2 / 0.4). The real dose (a non-price ENSO reconstruction) is not on disk, so this is not a
    reading of its own dose.
- **Where the line sits (the persistence map, same legs).** acf1 about 0.5: 74.7% (A2, two-month
  event hold) and 67.0% (B3, two-month rainfall hold); 0.66: 71.2% (A3); 0.83: 46.8% (#607);
  0.94: 38.5% (#604). So "below about 0.5" is about right as a working line, and 0.5-0.66 is a
  border zone where the answer depends on the dose and on one seed.
- **What a clear means and does not.** It is a planning reading of the guard's power half only.
  Each of A1, B1 and B2 changes the earlier design's horizon or dose (a one-month hold instead of
  six months or a quarter; one month's or one summer's rainfall instead of a six-month total), so
  each would be a new card. The twice-the-earlier-best half is easy (W41 10.5%, W32 0.6%). Power
  at a pooled IR of 0.30 from a position held one month a year (B2) or 42 months in 216 years
  (A1) means a very large effect in those months; R1 anchors every design at the same pooled IR,
  so the guard credits it, but **whether such an effect is plausible is the long shot**, not the
  power. A clear does not make any of these a good bet.
- **The top one: B1** (highest and most seed-stable figure, open OGL dose on disk, outcome on
  disk, no own gate touched UK data). A1 clears by under 4 points on the mean-t reading, which is
  the seed-sensitive one, and rests on the stale index. C1 needs its real dose first.
- **Lead's decision (2026-12-15, fixed on dose-only power and dose properties, before any
  outcome was read):** W32 gets **B1** (lowest 80.7%, the larger margin, stable over three seeds,
  80.3-81.7%); **B2 and B3 are not to be carded for W32.** W41 gets **A1 only** (not A2 or A3);
  A1 is a border case (lowest 73.5% over three seeds), so it **waits for the seed-stable probe
  of `r1-persistence-map-1` before any card**. Rules:
  - each re-test card counts **+1 gate in N, whatever it finds**;
  - only **ONE design per mechanism** may go to step 2;
  - the choice was made on **2026-12-15 by the lead, before any outcome**.

## Ranked list

Power: lowest at pooled IR 0.30 over the cells and both readings, at the design's own simulated
null critical value (guard rows: 100,000 null draws, 2,000 power draws, seeds 1313 and 9071, the
lower shown). Cells: Gaussian, t(4), slow20 (w_slow 0.2, phi 0.5), stale (AR(1) 0.5 on outcome
rows before 1825-04, `cabinetuklong1`'s cell; for the consol designs a stress cell only); the
annual design has no stale cell.

| Rank | Design (mechanism) | Source tier | Untouched years (seen-years ruling applied) | Dose acf1 | Power (lowest; cell, reading) | Clears 0.70 |
|---:|---|---|---|---:|---|---|
| 1 | B1: `drought-inflation` (W32, wet sign), one-month rainfall, one-month hold, consol excess return | Dose: Met Office HadEWP, Open Government Licence, on disk (#604). Outcome: BoE millennium workbook (open in our sense, not OGL; website terms: personal or internal non-commercial use; no series republished), on disk | 1767-05..1961-12, 194.7 years (W32 2002-2025 and R32 1962-2002 cut, as #604) | 0.046 | **80.7%** (slow20, direct-Sharpe; seed 9071: 81.7%, t(4), mean-t) | **yes** |
| 2 | B2: same, June-August rainfall total held in October only | as rank 1 | as rank 1 | 0.000 | **75.9%** (slow20, mean-t; seed 9071: 76.3%) | **yes** |
| 3 | A1: `cabinet-collapse` (W41), event month held one month (m+2) | Dose: #607's event list (English Wikipedia pages, CC BY-SA 4.0, cached; dates are historical facts). Outcome: BoE workbook share index, on disk | 1721-1920 plus 1960-1975, 216 years (W41 1976-2022 and W41n 1921-1959 cut); of these 1721-1825 rest on the stale three-share index | 0.008 | **74.2%** (slow20, mean-t; seed 9071: 76.2%); from 1825-04, 111.8 years: 20.5% | **yes, only with 1721-1825 in** |
| 4 (provisional) | C1: `enso-commodity` (W19), annual price change on the lagged annual ENSO index, non-grain series | Outcome: four-century commodity panel, CC0, on disk (#584; coverage mask only). Dose: paleo ENSO reconstruction at NOAA NCEI `/pub/` (robots allow `/pub/`, terms NOT read; not fetched) | 1675-1949, 275 years, 23 series (9-10 a year before 1700, 12-13 in 1750-1799, 21-23 after 1900); grain leg seen (European grain and El Nino study, #596 [search]); W19's own years modern | unknown (stand-in 0.0 / 0.2 / 0.4) | **88.8-90.0%** on the stand-in (lowest 88.8%, acf1 0.0, t(4), mean-t) | yes **on the stand-in only** |

Twice the earlier best: W41 10.5% (21.0% needed), W32 0.6% (1.2%), both from `power-floor-1`.
**W19 has no simulated earlier figure:** its outcome rows are held price bars (P0), and the CoS
ruling keeps a power simulation on them out (`gate-power-4`, "not run"). Analytically, W19's
about 12 years give about 1.5% at pooled IR 0.30 (z 3.209), so the twice-the-best half (about
3%) would not bind; the 0.70 floor does.

Shown, not candidates: A2 (two-month event hold, acf1 0.50) 74.7%; A3 (three-month, 0.66) 71.2%;
B3 (two-month rainfall hold, 0.52) 67.0%; C0 (C1 with grain, the seen leg) 91.5%; A1s 20.5%.
The C0 stand-in at target acf1 0.4 measures 0.24 (sampling; its seed is tied to the mask shape);
harmless, since C0's power ran at 0.2 only.

**Seed sensitivity.** `guard_power` sets each reading's plant from a 500-draw ratio probe. Across
the two seeds the lowest figures moved by 1.0 (B1), 0.4 (B2), 2.0 (A1) and 0.5 (C1) points; inside
one cell A1's slow20 mean-t reading moved 3.8 points (74.2 / 78.0), the largest move seen. A1's
margin over 0.70 (4.2 points) is about the size of that move, so A1 is a border case until the
parallel lane `r1-persistence-map-1`'s seed-stable probe is used. B1's margin (10.7 points) is
not at risk from it. Map rows (A2, A3, B3) ran one seed and 20,000 null draws.

**Why short holds keep their power.** With a one-month hold the implied position's monthly returns
are close to independent even when a fifth of the noise is slow, so the sqrt(12)-annualised Sharpe
does not overstate what the t can see: B1's two plant ratios (mean-t and direct-Sharpe) stay
within 0.975-1.017 in every cell and both seeds; #607's six-month event hold had 0.925 and 0.794
in slow20. For the sparse event doses (A1, B2) the
direct-Sharpe reading is the higher one (95% and 90%) and the mean-t reading binds, as #607 found
for independent noise.

## Candidates looked at and dropped (before any number; card)

`xtsmom` (#585: untouched 45 years); `fed-hiking` (#586: 111.5 years); `inflation-memory` (W60:
rolling 120-month dose, persistent by construction); `ts-carry` Norway (yield dose, persistent;
F2); the eight-century rate panel (no tradable return); commodity trend (below); `lunar` (W3) and
`geomagnetic-storm` (W16) (sub-monthly doses, no long open daily outcome); `temperature-premium`
(W29: local temperature is not its channel, #579); `policy-surprise` via Bank Rate changes (no
expectation series; changes rare before 1839; 1876-1913 seen under the short-rate claim, so the
leg is under 155 years). No new mechanism was needed.

## The CoS's browser round of 2026-12-15 (#596 items 1 and 2)

- **Trend book (item 2), CoS ruling:** the Chapter 1 appendix of Greyserman and Kaminski (2014)
  lists 43 commodity markets (among them butter, cheese, coal, hops, malt, rye, oats, wheat, wool,
  wood, tobacco, manufactured iron and French coin mintage) with no start years, and the chapter
  speaks of about 800 years of data. **Commodity trend before 1800 counts as already looked at by
  a published study, not as an untouched leg, unless a design uses markets or places clearly
  outside that list.** Applied here: #584's commodity-trend leg 1675-1799 is seen; no trend design
  is on this list. C1 is an ENSO claim, not a trend claim, so the ruling does not cut its leg.
  Recorded as the follow-up to `longdata-hunt-1` (#596) that its "For the lead" bullet asked for.
- **Allen-Unger commodity prices (item 1):** the DataverseNL deposit (doi:10.34894/IPVXMW, V1
  2026) is CC BY-SA 4.0 with no access terms; CoS ruling: open data, no registry row; because of
  share-alike no file and no table built from it is ever republished (statistics only). 973 CSV
  files, one per place and commodity, no readme. **robots.txt of dataverse.nl** (read once by this
  lane, 2026-12-15, a real robots file of 211 bytes, sha256 `28a6b4f6...c7462b`, copy in the lead's
  scratch folder): `User-agent: *` `Disallow: /` with a note that the installation is closed to
  crawlers. **Tier 2: no scripted access.** Frequency and spans are unknown without opening a
  file, so the item is listed as **span unknown** for the next lead. None of the four designs
  above needs it. If a later design wants an ENSO or weather leg on places clearly outside the
  trend book's list and outside the European grain study (for example the Asian rice and Indian
  wheat files whose names the CoS saw: `Akyab_Rice.csv`, `Allahabad_Wheat.csv`), the CoS browser
  may open at most 15 such files' previews for frequency and first and last dates only. The DANS
  copy (CC0 by its catalogue record) stays untouched behind its bot check.

## Limits

- **C1 is not a reading of its dose.** The stand-in has the right shape (one value a year, common
  to every series) but not the reconstruction's own persistence, which may be higher than 0.4
  (tree-ring series are often red); at annual frequency the sqrt(12) issue is absent, and acf1 0.4
  cost nothing here. The four-century panel's prices are annual averages: a dose of year t-1
  against the average-to-average change to year t overlaps year t-1, so a card would need a
  one-year skip (#584's skip design), costing a year. Cash commodity prices are not a tradable
  position in the sense of the other designs; R1 was applied to this panel before (#584).
- The stale cell models autocorrelation only, not the three-share index's larger and era-varying
  volatility (#607's limit); about half of A1's events sit in those years.
- For B1 and B2 the stale cell is a stress cell (consols were quoted daily); B's slow20 cell is
  the binding one either way.
- The slow20 and stale cells are stress cells; how slow the real noise is was not measured (that
  would read the outcome).
- A1, B1 and B2 change horizon or dose from W41's and W32's own designs; whether each still counts
  under its mechanism is the lead's counting call, as for #604's sign.

## Follow-ups

- LEAD (decided 2026-12-15, before any outcome; see "In plain words"): W32's re-test card, if
  written, uses B1 only (B2 and B3 not to be carded for W32); W41 uses A1 only, and only after
  the seed-stable probe of `r1-persistence-map-1`. Each re-test card counts +1 gate in N,
  whatever it finds; only one design per mechanism may go to step 2. This lane cards none.
- DEEPER (C1): read NOAA NCEI's terms for `/pub/paleo`; if they allow our use, fetch one named
  annual ENSO reconstruction, measure its acf1, and re-run C1 with the real dose and a one-year
  skip.
- DEEPER (engine): re-run A1 with `r1-persistence-map-1`'s seed-stable probe; its margin is about
  one seed move.
- WIDER (longdata-hunt-1): the trend-book ruling above closes #584's commodity-trend leg; the
  Allen-Unger deposit is Tier 2 and span unknown.
