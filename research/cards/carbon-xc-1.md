# Card carbon-xc-1: do markets whose economy became more carbon-intensive (first-published World Bank figures) earn more the next year? New mechanism "carbon-transition premium"; step 1 (dose side) decides whether the gate may run

Lane `carbon-xc-1`, 2026-12-09 UTC, branch `carbon-xc-1` (from `main` 5b2ee51f). Source:
`research/ideas-hunt-7.md` (PR #556, in review), rank 1 (`carbon-xc`). Gate label **CX1**; gate
id **"W-new (lead assigns)"**. Written and pushed **before any number of this test**:
no CO2, GDP or fuel-export value of the new fetch has been read, no dose statistic computed, no
return parsed. Read before this card: ideas-hunt-7's coverage table (counts only), the licence
fields of four cached series metadata files (ideas-hunt-7's cache), the cached WDI Database
Archives version list (turnover-xc-1's cache: 37 year-end vintages 1989-04 .. 2026-11), and the
recorded W29 rows (`gate-null.md`, `results/gate-power.md`, `cards/wide-17.md`).

**This lane runs step 1 only** (dose side; no return is read). The gate run (step 2) needs the
lead's go after a review of this card and of step 1's numbers.

## Lead's counting call (2026-12-09, from the brief as changed by the lead after the #556 review)

- **carbon-xc is a NEW mechanism, "carbon-transition premium"** (+1 mechanism: 150 on `main` ->
  151; +1 gate whatever it finds). The lead's first, conservative call (a re-test under W29) was
  replaced before any number of this test was computed and before this card was first pushed. The
  re-test guard does not apply.
- **The normal power bar applies:** analytic power at IR 0.30 of at least **0.70** on the card's
  central N_eff, with **z = 3.211** (the one-sided z of 0.10 / 151).
- **Neighbours, and why each is a different channel:**
  - **W29 `temperature-premium`** (wide-17, dead: t +1.63, rank 9 of 41): *physical* long-run
    climate risk. Dose: the global temperature anomaly (one world series) against one US market
    series, monthly. Channel: a warm shock raises long-run consumption risk for every investor
    (Bansal, Kiku and Ochoa 2016). carbon-xc's dose is each country's own emissions per unit of
    output, a cross-section of markets; its channel is exposure to *future climate policy*
    (carbon taxes, regulation, stranded assets), which differs across markets in the same year
    and would exist with no change in temperature. The two share at most the world trend, which
    the year effects remove.
  - **`carbon-cost`** (wide-32 V3, filtered on F1): the EU carbon price as a cost shock to firms;
    the price is public and the claim is that prices absorb a known cost slowly (F1 fails).
    carbon-xc claims a risk premium for holding exposure to the policy, not a mispricing of a
    public price; its dose is the quantity of exposure (intensity), not the policy's price.

## The claim and its sign

- **Claim:** a market whose economy has just become more carbon-intensive (more CO2 per unit of
  real output) carries more carbon-transition risk, so investors demand more: its equity return
  in the year after the figure is first published is **higher**.
- **Predicted sign: b > 0.** Bolton and Kacperczyk, "Global pricing of carbon-transition risk",
  JF 78(6), 2023: higher returns for higher emission levels and growth, firms in 77 countries,
  larger after the Paris Agreement `[search snippet, via ideas-hunt-7; not re-read]`.
- **Against:** Zhang, "Carbon returns across the globe", JF 80(1), 2025: once emissions are
  dated by their release, carbon returns are negative in the US and insignificant globally
  `[search snippet, via ideas-hunt-7; not re-read]`. This card's design is the as-known one, so
  a clean negative is the likely outcome.
- **Seen data:** both papers use firm-level emissions (vendor data), about 2005-2018
  (Bolton-Kacperczyk) and to about 2021 (Zhang) `[memory]`. No paper known to me uses a
  country's aggregate first-published carbon intensity; the country-years 2022-2024 are unseen
  by both. Nothing is dropped for being seen; shown cell 9 splits at 2019 / 2022.
- **Prior: low.** Guess before any number: P(kill-only pass) about 4%.

## Data

- **Dose source (open):** the World Bank API, WDI Database Archives (source 57), one request per
  year-end vintage holding these series together: `EN.ATM.CO2E.KT` (CO2 emissions, kt; current
  metadata: Climate Watch, **CC BY-NC 4.0**; older vintages carried other sources, the record
  names what the metadata says), `EN.GHG.CO2.MT.CE.AR5` (CO2 excluding LULUCF, EDGAR, **CC BY
  4.0**; the series that replaces the legacy one in recent vintages), `NY.GDP.MKTP.KD` (GDP,
  constant US$; WDI, CC BY 4.0) and `TX.VAL.FUEL.ZS.UN` (fuel exports, % of merchandise
  exports; WDI, CC BY 4.0). World Bank "Terms of Use for Datasets" (quoted in
  `turnover-xc-1-step1.md`): CC BY 4.0 unless labelled otherwise, API access expressly allowed.
  Non-commercial use without republication passes the owner's source test for the CC BY-NC
  series (as JKP). Robots of `api.worldbank.org` re-checked before the first request.
  Vintages fetched: the last vintage of each calendar year **1989 .. 2026** (37 vintages; the gate
  uses V <= 2023, see Lag; the 2024-2026 vintages back the as-known dates and the publication lag
  of recent data years, which #556 corrected to about 2 years: the 2026-11 release ends with data
  year 2024); about 37-55 requests, one at a time, 2-second gap, a sha256
  manifest line each, cache `<cache>/carbon-xc-1/2026-12-09/api/`. Never committed; agents see
  statistics only. Cite "The World Bank: World Development Indicators (WDI Database Archives):
  CO2 emissions (kt) / CO2 emissions excluding LULUCF / GDP (constant US$) / Fuel exports (% of
  merchandise exports)", with the data source each vintage names.
- **Oil price (open, on disk):** World Bank Commodity Price Data (Pink Sheet), monthly, CC BY 4.0,
  `<cache>/data-long-3/worldbank/2026-12-07/`, series crude oil average (the Pink Sheet's mean
  of Brent, Dubai and WTI). Step 2 only.
- **Outcome (open, on disk, CC BY-NC 4.0):** Jensen, Kelly and Pedersen (JF 2023) country market
  returns, `snaps.DW3_JKP_PIN`, `all_countries_mkt_monthly_vw_cap.zip`, `freq` = monthly; fields
  `location` (ISO3), `date`, `ret` (value-weighted, capped, USD, over the US one-month bill, as
  turnover-xc-2), `n_stocks`. **Step 1 reads only `location`, `date`, `freq`, `n_stocks` and
  whether `ret` is present** (coverage); no return value is parsed.
- No Yahoo, no P0-P19 file, no P8-origin file. All runs under `research/lib/p8audit.py`.

## CX1 design

- **Universe:** the JKP markets (ISO3 `location`) that have the World Bank series; World Bank
  aggregates (regions, income groups) never enter.
- **First publication.** V(m, t) = the calendar year of the first year-end vintage that holds
  **both** CO2 and real GDP for market m in data years t and t - 1. CO2 series inside a vintage:
  `EN.ATM.CO2E.KT` where it holds both years, else `EN.GHG.CO2.MT.CE.AR5`; never mixed across the
  two years of one dose.
- **Dose:** d(m, t) = [ln CO2(m, t) - ln GDP(m, t)] - [ln CO2(m, t - 1) - ln GDP(m, t - 1)],
  all four values from the vintage of V(m, t): the one-year change of log carbon intensity as
  first published. Values <= 0 or missing: no dose.
- **Lag (fixed):** return year **R = V(m, t) + 1** (the value enters from the year after its
  first publication year; year-level dating, the rule only delays). **One row per market and R:**
  when several data years of a market are first published in the same year, the latest t is
  kept. **Staleness cap: R - t <= 7**; older doses drop.
- **Dose cap:** d is winsorised at the 1st and 99th percentiles of the gate rows' doses (a dose
  statistic only), then z-scored once over the gate rows (b per SD; t unchanged).
- **Sample:** return years **R <= 2024** (2025 holds the protocol's held-out months; as
  turnover-xc-2), dose data years t >= 1985. Rows need all 12 JKP months of R with `n_stocks` >=
  10, all 12 months of R - 1 (the own-return control) and the energy-weight control below.
- **Energy-weight control (fixed now):** e(m, t) = fuel exports, % of merchandise exports, of data
  year t from the same vintage V(m, t) (if t is missing there, the latest data year t - 1 or t -
  2 in that vintage; else the row drops). It enters twice: **e** itself, and **e x oil(R)**,
  oil(R) = ln of the Pink Sheet crude oil average for December of R minus that for December of
  R - 1. The interaction is contemporaneous by design: it removes the part of R's return that a
  fuel-heavy market earns from oil's own move (country carbon intensity largely tracks the energy
  and materials weight, ideas-hunt-7); it is a hedge of realised oil exposure, not a predictor.
- **Other controls:** g(m, t) = ln GDP(m, t) - ln GDP(m, t - 1) from the same vintage (growth as
  known; the dose contains -g, so this isolates the emissions side's link to output); r1 = sum of
  the 12 monthly JKP `ret` x 100 of R - 1 (own past return; F2).
- **Fixed effects:** country and return year (exact two-way projection, `policyratexc1.fit` as
  turnover-xc-2).
- **Test:** y(m, R) = sum of the 12 monthly `ret` x 100 of R; pooled OLS of y on z(d), e, e x
  oil(R), g, r1; **Driscoll-Kraay t by return year, 2 Bartlett lags** (house annual setting).

## Nulls (fixed here)

- **Earlier-dose calendars (gating):** d(m, t - k), k = 6, 7, ..., 25 years (20 calendars), the
  shifted dose taken as first published (its own V(m, t - k)) and kept only if V(m, t - k) <= R -
  1; y and controls unchanged. Rank of the true t among the 21, **most positive = 1**. Pass needs
  **rank 1 of 21** (size 0.048, as turnover-xc-2). Backward shifts not used.
- **#284 shared-phase joint null (kill-only):** 1,000 surrogates of the dose from
  `paneldksize1.shared_phase` (one random phase per frequency common to all markets,
  rank-remapped to each market's own values, `demeaned=False`) on the return-year x market grid
  masked to the gate rows, seed **2903**, each refitted exactly like the true dose.
- **Rule (b): out of scope** (annual panel with year effects, as W125 and turnover-xc-2).

## Pass (all; kill-only) and kill wording

1. b > 0;  2. DK t >= +2;  3. rank 1 of 21 among the earlier-dose calendars;  4. #284: t above
the shared-phase null's 95% quantile of t **and** |t| above its 95% |t| quantile.

- **CX1 pass:** "kill-only pass: markets whose first-published carbon intensity had
  just risen earned higher dollar excess returns in the year after the figure was published, net
  of country and year effects, the energy-weight control, growth and the own past return". A pass needs
  its own replication on untouched data (return years 2025 on, as new vintages arrive) before
  anything else; no pick is possible (smallest p 1/21 and 1/1,001, far above 0.10 / 151).
- **CX1 fail (any condition missed):** "carbon-transition risk, as a country's first-published
  carbon-intensity change, shows no paper-size premium": the mechanism is dead. No re-run on
  another dose form, lag, vintage rule, control set or market set.

## Shown cells (fixed here; never gating)

1. No controls (both effects kept). 2. Without e x oil(R). 3. Without e and e x oil(R).
4. Country effects only. 5. Today's values (the 2023 year-end vintage for all years; not as-known).
6. Three-year change of log intensity (same vintage). 7. Developed (PRX1's 24) and emerging
separately. 8. R - t <= 4 only. 9. Return years <= 2019, 2020-2024, and 2022-2024 (unseen by both
papers). 10. DK lags 1 and 4. 11. Each market alone (constant only, NW 2 lags, >= 8 rows): the
count with b > 0.

## Step 1 (this lane): what is computed, and the power bar (fixed before any number)

1. Fetch the vintages; build the as-known dose panel on the exact gate rows above (the outcome's
   coverage from the JKP presence fields only; the own-return and oil controls need no value for
   coverage). Report the publication lag (V - t) by data year, 2015-2024 included.
2. Measure on the dose alone: pooled within-market lag-1 acf rho (time index R), the mean
   pairwise cross-market correlation c (pairs with >= 10 shared return years), M_eff = M / (1 +
   (M - 1) c), distinct return years, rows.
3. **Central N_eff = min(rows x (1 - rho) / (1 + rho), distinct return years x M_eff)**, measured
   on the exact gate rows, **no credit for year effects** (turnover-xc-1's rule). Power P =
   Phi(IR x sqrt(N_eff) / 1.08 - z) at IR 0.15, 0.30, 0.50, **z = 3.211** (0.10 / 151). This
   measured N_eff is the planning number; nothing is assumed.
4. **Power bar.** CX1 may run only if P at IR 0.30 on the central N_eff is **>= 0.70**. If not,
   this card says **NO GATE**, the lane ends, and nothing is counted.
5. For reference only (not a condition): W29's power at IR 0.30 from its recorded design and from
   gate-power-2's grid, the figure the first (re-test) call would have needed twice of.
6. Even if the bar is met, step 1 stops here and hands back; step 2 waits for the lead.

## Counting

- Step 1: no gate row, no count change; one `note` row in `tries.md`.
- Step 2 (if run): +1 mechanism (carbon-transition premium; 151) and +1 gate; the lead gives the
  number.

## Files

Code `research/lib/carbonxc1.py` (fetch, dose, step-1 statistics; prints statistics only), tests
`tests/test_carbonxc1.py` (offline, synthetic), step-1 output `research/results/carbon-xc-1-step1.md`,
record `research/carbon-xc-1.md`.

## Amendment 2026-12-09 (CoS ruling 19:30 UTC; written and pushed before step 1 computed any dose statistic, N_eff or power of this test)

The CoS ruled that carbon-xc counts as a **re-test under W29** unless the lane states in two
sentences why the economic channel differs; in doubt it is a re-test. The World Bank vintage
fetch was running when the ruling arrived; no file of it had been parsed into a statistic.

**Which: NEW mechanism ("carbon-transition premium"), stated in two sentences.** W29 prices
*physical* climate risk: a world temperature shock raises long-run consumption risk for every
investor at once (Bansal, Kiku and Ochoa 2016), so its dose is one world series against one US
market and it needs temperature to move. carbon-xc prices *transition* risk: a market whose
economy has become more carbon-intensive is more exposed to future carbon taxes, regulation and
stranded assets, a cross-section that differs across markets in the same year and would exist
with no change in temperature at all, and the year effects remove whatever it shares with the
world temperature path. (The climate-finance literature treats physical and transition risk as
separate risk factors; Bolton and Kacperczyk title theirs "carbon-transition risk".)

**The re-test guard, written now in case the lead or the CoS overrules the classification.**
W29 is the only gate of `temperature-premium` (no R29; `gate-null.md`). Its recorded power at
IR 0.30, every route in the repo (computed from the recorded W29 rows only, by
`carbonxc1.w29_reference`; no number of this test):

| W29 route at IR 0.30 | power |
|---|---:|
| gate-power-2 rule (b), interpolated at r = (0.30 / 0.37)^2 = 0.66% between r 0.5% (27.0%) and 1% (40.7%) (`results/gate-power.md`; an upper bound, \|t\| >= 2) | 0.313 |
| gate-power-2 t >= 3.19 share, IR 0.37 -> 0.30 (`investratexc1.interp_power` from 26.5% / 74.3%) | 0.192 |
| analytic, 393 months as 32.75 years | 0.053 |
| analytic, gate-power-2's N_eff 22 | 0.028 |

Best (largest, the conservative choice): **0.313**. Guard lines, both required if re-test:
1. analytic power at IR 0.30 on the central N_eff **>= 0.70**;
2. **>= 2 x 0.313 = 0.626**.

Line 1 binds, so **the step-1 bar is the same whichever count applies: power at IR 0.30 >= 0.70**
on the card's central N_eff, computed with the stricter z 3.211 (0.10 / 151; a re-test would
leave 150 mechanisms, z 3.209, a slightly easier bar that is not used). If the bar fails, the
lane stops at step 1 and nothing is counted. Only the count after a gate run differs: NEW gives
+1 mechanism and +1 gate; re-test gives +1 gate under W29 and a pass would be kill-only and need
its own replication (the card already requires both).

## Amendment 2 (2026-12-09, lead's call after step 1; written and pushed before any draw of step 1b)

The lead accepted NEW (gate id W129 reserved) but gave no go: the analytic power of step 1 treats
738 rows as independent, while CX1's DK t rests on 22 year sums. **Step 1b** simulates the gate's
actual statistic on synthetic outcomes. **Still no return value is read** (no JKP `ret`, no oil
price).

- **Rows and dose:** the exact 1,446 gate rows of step 1 (88 markets, return years 2000-2024 with
  22 distinct years, the empty years 2006, 2019 and 2020 kept as empty Bartlett periods), the real
  dose z(d) (winsorised 1/99%, z-scored over the gate rows), and the real dose-side controls e
  (fuel share) and g (growth as known) of each row's own vintage.
- **Statistic, exactly as CX1:** OLS of y on z(d), e, e x oil(R), g, r1 after the exact two-way
  (country and return-year) projection (`policyratexc1.twoway_basis`), DK t by return year with
  2 Bartlett lags over calendar-year distance (`gatepower.dk_fit`, as `policyratexc1.fit`).
  The outcome-side controls are synthetic and independent of y: oil(R) one N(0, 1) per return
  year, r1 one draw of the same noise model as y (its year R - 1 factor). They keep the
  regressor count.
- **Noise (central, used by the guard):** e(i, R) = s_i (beta_i f_R + u(i, R)), with f_R ~ N(0, 1)
  per calendar year (a world factor the year effects remove only in part, because loadings
  differ), beta_i ~ N(1, 0.5^2) and s_i = exp(N(0, 0.4^2)) per market (unequal volatility),
  u ~ Student t with 5 df scaled to unit variance; all redrawn in every draw. **Shown only:**
  i.i.d. N(0, 1) noise.
- **Planted effect (the card's IR, "information ratio per independent unit-year"):**
  y = b z(d) + e with b = IR x SD of the noise after the two-way projection, in that draw. So IR
  is the per-row signal-to-noise ratio of what the gate actually sees. IR 0.30 is a planted
  partial R^2 of about 8%, the card's paper size. Levels: IR 0 (size), 0.15 and 0.30.
- **Draws:** 2,000 per level and noise model, seeds 129001 (central) and 129002 (i.i.d.); one
  process.
- **The guard's number (fixed now):** the share of the 2,000 central draws at IR 0.30 with b > 0
  **and** DK t >= 3.211. CX1 may run only if it is **>= 0.70**; otherwise the lane stops at
  step 1 and nothing is counted. Reported with it: the same share at IR 0.15; the size under the
  null (shares with t >= 3.211, t >= 2, |t| >= 1.96); the share with t >= 2 at each IR; the
  i.i.d. rows; and, shown only, mean t / sqrt(22), the per-year portfolio IR that the planted
  effect amounts to. The calendar-rank and #284 conditions are not simulated: they can only
  lower a pass rate, and they are the gate's own size controls.

## Re-read note (power-scale-recompute-1, 2026-12-09; added after step 1b, post hoc)

The power bar above was met on the per-row scale (1.000). On the pooled per-period scale (CoS
ruling 2026-12-09): 0.088 simulated (the record's reviewer check), 0.036 analytic; not met. No
gate has run; counts unchanged. Lead's ruling (2026-12-09, review of #578): CX1 does not run. `research/power-scale-recompute-1.md`.
