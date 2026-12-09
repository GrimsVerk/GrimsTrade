# Card invest-rate-xc-1: does a high investment rate come before lower equity returns across 16 countries, 1880-2020? Re-test of W48's mechanism (Cochrane 1991) on the JST panel, under the lead's power guard

Lane `invest-rate-xc-1`, 2026-12-09 UTC, branch `invest-rate-xc-1` (from `main` bcb0a229).
Source: `research/ideas-triage-3.md`, rank 1 (`invest-rate-xc`). Gate label **IX1**; gate id
"W-new (lead assigns)". Written and pushed **before any outcome number**: no return, no control
value and no dose-outcome statistic was computed or read. What was computed before this card,
from the dose and the presence of cells only (`research/lib/investratexc1.py power`, which reads
no outcome value): the country list, the gate-row count by presence of every cell, the outcome
years those rows span, and the dose's own lag-1 autocorrelation. They feed the power section,
which the guard needs before any number.

## Rulings this card follows (recorded as given)

**Lead's rulings (2026-12-09):**

1. Triage-3's changed condition 3 is accepted with a guard: a dead mechanism may be re-tested
   only if the card shows, before any number, analytic power at IR 0.30 >= 0.70 AND at least
   twice the best earlier gate of that mechanism at the same IR (from gate-power-2 or the same
   analytic method). It then counts as +1 gate under the old mechanism, no new mechanism.
2. W101's do-not-redo note covers the US investment-rate design; a cross-country JST panel is a
   different test and is allowed if the card says why it is not a redo (new countries and era,
   as-known caveat). See "Why this is not a redo of W101".
3. Counting: under W48's mechanism.

**CoS conditions (03:38 UTC, via the lead):**

1. The power figures (IR 0.15 / 0.30 / 0.50) and the guard comparison with the mechanism's best
   earlier gate are on this card, and this card is pushed **before any outcome number**; the
   commit order shows it (this card's commit precedes the run's results commit). If the guard
   failed, the lane would stop with a short record and no outcome statistic.
2. **This re-test counts as +1 gate in N whatever it finds.** If it passes, it is only a
   kill-only pass, and it needs its own replication on data this test did not touch.

## The claim and its sign

- **Claim (Cochrane 1991, *JF* 46(1), "Production-based asset pricing and the link between stock
  returns and economic fluctuations" `[memory]`):** by the producer's first-order condition,
  firms invest more when the cost of capital (the expected return) is low, so a high investment
  rate comes before **lower** later returns. Lamont (2000, *JF* 55(1), investment plans) finds
  the same sign on US data `[memory]`. Both are US postwar evidence.
- **Predicted sign: b < 0.**
- **Prior: low.** The mechanism's two US gates failed: W48 (inventory build, wrong sign, t
  +0.58) and W101 (the as-known business investment rate, t -0.54, halves +1.88 / -2.84).
  Guess before any number: t between -2 and +1; P(kill-only pass) about 5%.

## Why this is not a redo of W101

W101's note ("do not redo with other windows, detrending lengths, levels, horizons, vintages,
investment aggregates") is about the US design: the US market's monthly return on the US
business investment rate from real-time vintages, 1974-2025. This card tests the claim on
**15 other countries and an earlier era** (annual JST 1880-2020, 125 outcome years, 1,585
country-years), where the mechanism has never been gated, as R106 did for W106. The US is one
of the 16 countries (its annual JST series to 1973 are years W101 never saw; 1974-2020 overlap
W101's era on other data, so shown cell 5 drops the US). **As-known caveat:** JST `iy` is a
modern reconstruction (national-accounts estimates assembled decades later), not what investors
saw; the lead accepted this for W38, W39, W69 and R106, and it holds here too. The timing below
(dose of year t, outcome of t+2) guards only against publication lag, not against revision.

## Data (cached; no fetch)

- Jorda-Schularick-Taylor Macrohistory Database R6 (CC BY-NC-SA 4.0; cite Jorda, Schularick
  and Taylor 2017), `<cache>/data-long-4/jst/JSTdatasetR6.xlsx`, read through `jstgates1`'s
  parser; never committed; statistics only. Variables: `iy` (investment / GDP), `eq_tr`,
  `bill_rate`, `eq_dp`, `cpi`, `bond_tr` (shown cell only).
- Countries: every JST country with `iy`, equity returns, bill rates and `eq_dp`: **AUS BEL CHE
  DEU DNK ESP FIN FRA GBR ITA JPN NLD NOR PRT SWE USA (16)**; R6 has no Canadian or Irish
  returns (as R106 found).
- No P0-P19 file, no P8-origin file, no Yahoo request.

## IX1 design

- **Dose.** d(i, t) = 100 x [iy(i, t) minus the mean of the latest 10 **kept** values iy(i, u),
  u in t-15 .. t-1 (at least 8)], defined for a kept year t; kept = not dropped by
  `jstgates1.dropped` (world wars 1914-1918 and 1939-1945, the country's closures, civil war and
  revolution years, hyperinflation years (CPI up more than 50%), interpolated return years). Unit:
  percentage points of GDP. War years are left out of both the dose and its trailing mean, so a
  post-war year is compared with the last pre-war decade (fixed here, before any number).
- **Demeaning: trailing, not full-window.** Each d(i, t) uses only iy of t and earlier years, so
  the dose holds no later value. A full-window demeaning (each country's mean over 1870-2020)
  would compare a year with a mean that includes later decades: look-ahead in the dose. The
  regression's country effects still demean in-sample, as in every house panel gate; that is an
  estimation device, not information given to the dose. The dose is **not** z-scored per country
  (that would use each country's full-window SD); b is also printed per pooled dose SD, a single
  constant that leaves t unchanged. No clipping (a winsorised dose is shown cell 12).
- **Timing.** Dose year t is used for the outcome of year **T = t + 2**. "Next year" in the
  brief is read as the first full calendar year after the dose is known: `iy` of year t comes
  from national accounts published during t+1, so T = t+1 would hold months of look-ahead
  (R106's rule and ideas-triage-3's condition 5). T = t+1 is shown cell 4 only.
- **Outcome** y(i, T) = ln(1 + eq_tr) - ln(1 + bill_rate) (`jstgates1.excess`). The brief's
  "real total equity return, deflated as the house JST lanes do": the house JST lanes (W39, R106,
  R106b, R53, R54) deflate the total return by the local bill, so that is the primary; the
  CPI-deflated return ln(1 + eq_tr) - ln(cpi(T) / cpi(T-1)) is shown cell 3. With year effects the
  two differ only by each country's real bill rate relative to the year's cross-country mean.
- **Controls (the JST panel gates' set: W39, R106, R106b):** the country's own excess return of
  T-1, its sum over T-3 .. T-1, and `eq_dp` of T-1 (all known before year T starts). No crisis
  control (W39's was for bank leverage).
- **Fixed effects:** country and year (two-way, alternating projections, as partisan-xc-1). Year
  effects absorb the world market, world rates and the common investment cycle; b is identified
  from a country's investment rate relative to the other countries in the same year.
- **Rows:** outcome years 1875-2020 as far as the data go: **1,585 country-years, outcome years
  1880-2020 (125 distinct)**; T kept (not dropped), outcome present, dose of T-2 present,
  controls present. Per country: AUS 114, BEL 94, CHE 71, DEU 101, DNK 114, ESP 88, FIN 83, FRA
  111, GBR 125, ITA 105, JPN 99, NLD 74, NOR 121, PRT 35, SWE 125, USA 125.
- **Fit:** pooled OLS, Driscoll-Kraay t by outcome year, **2 lags** (house JST setting). b in log
  excess return per percentage point of GDP of the dose.

## Nulls (fixed here)

- **Earlier-dose calendars (deciding; the protocol's shifted years, R106's set):** the dose of
  T - 2 - k, k = 5, 6, ..., 44 years (40 calendars), controls and keys unchanged; rows whose
  shifted dose does not exist drop from that calendar only (rows per calendar printed). Rank of
  the true t among the 41, **most negative = 1**. Backward shifts are not used (fed-text-1's
  lesson).
- **#284 shared-phase joint null (kill-only):** 1,000 surrogates of the dose from
  `paneldksize1.shared_phase` (one random phase per frequency common to all 16 countries,
  rank-remapped to each country's own values, `demeaned=False`; the year effects remove period
  means), on the grid of outcome years x countries masked to the gate rows, seed **4801**; each
  draw refitted exactly like the true dose. Printed: the true t's percentile, the null's 5%
  quantile of t and 95% quantile of |t|.
- **Rule (b): out of scope.** It is defined for single-series monthly or weekly gates (its helper
  is not called for panels); here the year effects remove any common step of dose or outcome by
  construction. Stated, nothing printed.

## Pass (all; kill-only)

1. b < 0;
2. DK t <= -2;
3. rank of t <= 2 of 41 among the earlier-dose calendars;
4. #284: t below the shared-phase null's 5% quantile **and** |t| above its 95% |t| quantile;
5. both halves b < 0 (outcome years <= 1950 / >= 1951);
6. b < 0 without the suspect periods (`jstgates1.suspect`: NOR 1881-1920, BEL 1870-1914, DEU
   1890-1913, PRT 1870-1987, ESP 1941-2017).

**IX1 pass:** "kill-only pass: a high investment rate came before lower equity excess returns in
16 countries, 1880-2020, net of year and country effects and past returns". **Only a kill-only
pass:** no pick is possible (the smallest calendar p is 1/41 and the smallest joint-null p
1/1,001, both far above the bar 0.10 / 148 = 0.00068), and it needs **its own replication on
data this test did not touch** (CoS condition 2) before anything else; candidates: as-known
investment from first-print national accounts (the Dallas Fed real-time OECD database, as
R106b), or countries outside JST. **IX1 fail (any condition missed):** dead.

**Do not redo after the fact:** no other windows, demeaning lengths, horizons, deflators, country
sets, war rules or controls once a number is seen; shown cells are shown, not gates.

## Shown cells (fixed here; never gating)

1. No controls (both effects kept).
2. Country effects only (no year effects): the world investment cycle enters.
3. CPI-deflated real total return as outcome.
4. T = t + 1 (dose one year fresher; holds publication look-ahead).
5. Without the US (15 countries; the US 1974-2020 overlaps W101's era).
6. Outcome years >= 1950 only (post-war national accounts).
7. Dose years 1946-1950 left out (post-war reconstruction against a 1930s base).
8. Per-country OLS (constant and the three controls, NW 2 lags): the count of countries with
   b < 0.
9. Cochrane's level form: 100 x iy(i, t) undemeaned, both effects (the country effect demeans in
   sample; not as-known: shown only).
10. DK 4 lags.
11. Bond excess return (ln(1 + bond_tr) - ln(1 + bill_rate)) as outcome.
12. Dose winsorised at the pooled 1st and 99th percentiles of the gate rows.
13. b per pooled dose SD and the halves' b and t (the halves enter condition 5).

## Effective N and power (computed before any outcome number; the guard)

Method: ideas-triage-3's analytic power, P = Phi(IR x sqrt(N_eff) / 1.08 - 3.205) (z 3.205 =
the mechanism bar p 0.10 / 148, one-sided), IR = annual information ratio per independent
unit-year. N_eff = outcome years x effective independent countries, capped by the dose's own
independent observations, sum over countries of T_i (1 - rho) / (1 + rho).

- Dose-only inputs (`investratexc1.py power`): 1,585 rows, 125 outcome years, pooled lag-1 acf of
  the dose on the gate's dose years **rho 0.750** (0.744 after removing country and year means).
- **Cap: 1,585 x 0.25 / 1.75 = 226** (233 with the two-way-demeaned acf). The years x countries
  side, 125 x M_eff, exceeds 226 once M_eff >= 1.8; triage-3 assumed 2.5-3.5 for panels without
  year effects and more with them, so the cap binds. **Central N_eff 226.**
- **Power (central N_eff 226): IR 0.15 0.13; IR 0.30 0.83; IR 0.50 1.00.** Range at IR 0.30:
  0.68 (rho 0.80, N_eff 176) to 0.85 (N_eff 233); 0.73 if M_eff were only 1.5 (N_eff 188).
- Reading: it can see an in-sample paper-size effect (IR 0.3) but has little chance at a realistic
  live size (IR 0.15: 13%). A fail says "no paper-size investment-return link in the long panel",
  not "no effect".

**Guard check (lead's ruling 1):**

| Gate of W48's mechanism | Power at IR 0.30, family-bar t (>= 3.19) | Source |
|---|---:|---|
| W48 `inventory-build` (wide-31) | **18.8%** | gate-power-2 (`results/gate-power.md`): t >= 3.19 at r 4%, which is IR 0.30 on that gate's yardstick (IR 0.15 at r 1%; IR grows with sqrt(r)) |
| W101 `invest-rate` (wide-61) | 12.8% | gate-power-2: t >= 3.19 is 29.7% at r 1% (IR 0.37) and 99.6% at r 4% (IR 0.74); normal fit through both points, read at IR 0.30 (`investratexc1.interp_power`) |
| Same analytic method on the old gates | W48 2.9% (N_eff 22), W101 1.2% (N_eff 12) | P formula above with gate-power-2's N_eff column |
| **IX1 (this card)** | **83%** (range 68-85%) | analytic, above |

Re-check (gate-power-custody, 2026-12-09, added after the run; the card's numbers are unchanged):
W48's gate-power-2 row is held (its run read a P8-origin copy after #406); W101's is untouched
(corrected at review of #550). With W48's row out, the guard uses W101's simulated 12.8% and this
table's analytic 2.9% for W48: condition (a) 0.83 >= 0.70 and condition (b) 0.83 >= 2 x 12.8%
both still hold, so W125 would still have qualified. Its result stands and counts in N.

- Condition (a) IR 0.30 power >= 0.70: **0.83, met** (the low end of the range, 0.68, is just
  below; the central value is the one the guard reads).
- Condition (b) at least twice the best earlier gate at IR 0.30: best is W48's 18.8%, twice is
  37.6%; **0.83, met** (also against the analytic numbers, 2.9%).
- **Guard: passed.** The test may run; it counts as +1 gate under W48's mechanism.
- Caveat: the candidate's number is analytic and the old gates' are simulated (gate-power-2 says
  the analytic numbers run conservative against its simulated analogues; its own note says the DK
  t is oversized on short or persistent designs, so the shared-phase condition matters).

## Tries and counting

- One `note` row in `research/tries.md` for the real run (eleven cells, no vertical bar), with
  the gate id where ledger-consistency-2 reads it once the lead gives the number (until then the
  row says "W-new (lead assigns)"). Shown cells sit in that row and the results file.
- **Counting (lead's rulings 1 and 3; CoS condition 2): +1 gate under W48's mechanism, no new
  mechanism, whatever the result.** One gate row in `gate-null.md`'s verdict table as "W-new
  (lead assigns)"; no count section (the summary lane writes it). Counts on `main` as
  ideas-triage-3 recounted: 148 mechanisms, 128 gates, bar 0.10 / 148 = 0.000676 (the lead
  recounts at merge).

## Files

- Code: `research/lib/investratexc1.py` (dose, rows, power, fit, nulls, verdict),
  `research/lib/investratexc1_run.py` (the run and the results text). Tests:
  `tests/test_investratexc1.py` (offline, synthetic panels).
- Results: `research/results/invest-rate-xc-1.md`. Record: `research/invest-rate-xc-1.md`.
- Run once: `uv run python -I research/lib/investratexc1.py run`.

## Addendum after the run (2026-12-09 03:45 UTC; changes no design, condition or verdict)

The lead asked (message received after the run) that the guard compare against **every** earlier
gate of W48's mechanism in `gate-null.md` and `tries.md`, not only gate-power-2's table, and
compute any missing one with the analytic method. Checked after the run, by searching both files
for W48's mechanism: its gates are **W48** (`inventory-build`, wide-31) and **W101**
(`invest-rate`, wide-61, "under W48's mechanism", lead's call) only. Both are in gate-power-2's
table, and the guard table above (pushed in cee01b48 before any outcome number) lists both, with
the same-method analytic values as well. So no gate needed the analytic fill-in, and the guard
reads as it did: best earlier gate W48, 18.8% at IR 0.30. (W72 counts under W22's mechanism; the
`order-bullwhip` idea, M3, was never gated.) This list was not on the card before the run; the
comparison values were.

## Re-read note (power-scale-recompute-1, 2026-12-09; added after the run, post hoc)

The guard above (0.83) is on the per-row scale; the earlier gates' 18.8% / 12.8% are on the
pooled per-period scale. On the pooled scale (CoS ruling 2026-12-09): 0.558 at IR 0.30
(analytic, 125 years, z 3.209), below 0.70. W125's result and count stand.
`research/power-scale-recompute-1.md`.
