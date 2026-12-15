# Card longdata-shorthold-1: dose-only R1 power for short-hold doses on the long untouched legs (planning; no re-test carded)

Lane `longdata-shorthold-1` (WIDER, lead 4), 2026-12-15 (UTC). Branch `longdata-shorthold-1`
from `main` 0372c15d, PR #612. **Written and pushed before any number of this lane is computed.**
Planning only: dose definitions, dose properties (acf1) and dose-only power by simulation with
synthetic outcomes. **No outcome (share return, consol return, short rate, commodity price change)
is read or computed; the Bank of England workbook is not opened; no gate, no gate id, no card for
a re-test** (the lead decides whether any candidate gets one). Counts unchanged (150 mechanisms,
30 tested, 132 gates, ten kill-only passes; bar 0.10 / 150 = 0.000667, z 3.209).

## Question

#586, #604 and #607 stopped at step 1 because their positions are persistent (acf1 0.83-0.94):
with slow noise, R1's direct-Sharpe reading (sqrt(12)-annualised Sharpe of the implied position)
falls to 38-47% at pooled IR 0.30 on about 200 untouched years. Is the long-data route open for
designs whose natural position is short-hold (position lag-1 autocorrelation below about 0.5)?

## Candidates (existing mechanisms only; no new mechanism)

Source: `longdata-hunt-1` (#596) and the earlier long-data records. Legs as ruled there (years our
own gates have seen are seen, whatever the sign tested).

| Id | Mechanism (gate) | Dose and position | Outcome (not read) | Leg (outcome months / years) |
|---|---|---|---|---|
| A1 | `cabinet-collapse` (W41) | #607's event months (same rule, same list, `cabinetuklong1.event_months`); position = 1 in month m+2 only (one-month skip, one-month hold) | UK share excess return, month m+2 | #607's leg: 1721-01..1920-12 and 1960-01..1975-12 (216 years, stale 1721-1825 index in) |
| A1s | same | same | same | shown: from 1825-04 (stale years out) |
| A2, A3 | same | hold 2 months (m+2..m+3), hold 3 months (m+2..m+4): the persistence map | same | #607's leg |
| B1 | `drought-inflation` (W32, wet sign as #604's card) | standardised one-month England and Wales rainfall (HadEWP, `droughtuklong1` with window 1, same climatology 1767-01..1961-10); position = D1(m) in month m+2 only | consol excess return over bills, month m+2 | #604's leg: 1767-05..1961-12 (194.7 years) |
| B2 | same | harvest-season dose: standardised June-August rainfall total (window 3 at August); position = that value in October of the same year only, zero in other months (one position month a year) | consol excess return, October | #604's leg |
| B3 | same | hold 2 months: mean of D1(m-2), D1(m-3) (the map) | consol excess return | #604's leg |
| C1 | `enso-commodity` (W19), annual | lagged annual ENSO index from a non-price reconstruction, one value per year common to all series; **not on disk** (NOAA /pub, terms not read; no fetch in this lane): stand-in = a synthetic common AR(1) dose at annual acf1 0.0, 0.2 and 0.4 | annual real price change, four-century commodity panel (CC0; only its coverage mask is used, as #584) | #596 rank 5: 1675-1949, non-grain series only (grain carve-out is a lead call); also shown: all series |

## Power (fixed now)

- Engine: `shortrateuklong1.guard_power` (through `powercalib1.design_power`), unchanged: pooled
  per-year IRs 0.15 / 0.30 / 0.50, reading (i) mean t and reading (ii) direct annualised Sharpe,
  power at the design's own null critical value at 0.10 / 150.
- Monthly designs (A, B): four cells, the ones #607 used: Gaussian, t(4), slow20 (w_slow 0.2,
  phi_slow 0.5), stale (unit-variance AR(1) 0.5 on outcome rows before 1825-04, `cabinetuklong1`'s
  cell; for the consol designs B it is a stress cell, since consols were quoted daily). Newey-West
  12 lags, effects "market", ppy 12. Annual design (C): the three cells of `shortrateuklong1`
  (no stale cell), ppy 1, 2 lags.
- Guard-style figure per candidate: the lowest power at pooled IR 0.30 over its cells and both
  readings. Guard cells (A1, B1, B2, C1 non-grain at acf1 0.2): 100,000 null draws, 2,000 power
  draws; map and shown rows: 20,000 null draws.
- Seed sensitivity: the guard rows run with the engine's default seed (1313) and with seed 9071
  (the review of #607); both reported; the lower counts. The parallel lane r1-persistence-map-1
  is building a seed-stable ratio probe; this lane uses the current engine and says so.
- Mark 0.70 at pooled IR 0.30. A clear is a planning reading only: any re-test still needs its own
  card, its own guard cells and the twice-the-earlier-best half (W41 10.5%, W32 0.6%, W19 from
  `power-floor-1`).

## Not candidates (why, fixed before any number)

`xtsmom` (#585: untouched 45 years), `fed-hiking` (#586: 111.5 years), `inflation-memory` (W60:
a 120-month rolling dose, persistent by construction), `ts-carry` Norway (yield dose, persistent;
F2), the eight-century rate panel (no tradable return), commodity trend (#584, leg challenged by
#596), `lunar` (W3) and `geomagnetic-storm` (W16) (sub-monthly doses; no long open daily outcome),
`temperature-premium` (W29: local temperature not its channel, #579), `policy-surprise` via Bank
Rate changes (no expectation series; changes rare before 1839; 1876-1913 seen by Stuart 2022 under
the short-rate claim, so the leg would be under 155 years).
