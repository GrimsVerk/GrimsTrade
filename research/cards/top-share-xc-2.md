# Card top-share-xc-2: does a rising top 1% income share come before lower equity returns on the country-years the 2017 paper did not use? New mechanism "wealth-share heterogeneity premium"

Lane `top-share-xc-2`, 2026-12-09 UTC, branch `top-share-xc-2` (from `main` eb20e07c). Source:
`research/top-share-xc-1-step1.md` (#532) and its "Lead's ruling, 2026-12-09". Gate label
**TS1**; gate id **"W-new (lead assigns)"**. Written and pushed **before any outcome number**: no
return, control or dose-outcome statistic was computed or read. Computed before this card, from
the dose and the presence of cells only (`research/lib/topsharexc2_stepa.py`, output
`research/results/top-share-xc-2-stepa.md`): the untouched rows, their dose persistence and
cross-market correlation, N_eff and the analytic power below, and the rows each shifted calendar
keeps.

## Rulings this card follows

**Lead's rulings on #532 (2026-12-09):**

1. **Counting: NEW mechanism**, "wealth-share heterogeneity premium" (the cross-sectional wealth
   distribution across investors who differ in risk aversion or beliefs), not W38's aggregate
   consumption cycle. No re-test guard applies. **+1 mechanism, +1 gate**, whatever it finds.
2. The gate goes on data the paper did not use; which leg gates and which replicates is decided
   here, with its power, before any outcome number.
3. **Dose look-ahead:** only tax-based (fiscal) series, or pre-tax dose years with WID data quality
   >= 4, enter. Interpolated and held-constant survey years never enter.
4. **Lead's rule for this lane:** a card only if the gate leg's power at IR 0.30 is at least
   **0.60**. Step A gives **0.826** (below), so the card runs.

## The claim and its sign

- **Claim** (Toda, Walsh and Van Nieuwerburgh, "The Equity Premium and the One Percent", *Review
  of Financial Studies* 33(8), 2020, 3583-3623; earlier as Toda and Walsh's 2017 working paper,
  AEA 2017 annual meeting): in general equilibrium with investors who differ in risk aversion or
  beliefs, shifting wealth towards those who hold more stocks lowers the equity premium. A rise in
  the top 1% income share (a proxy of the wealth share of the stock-heavy rich) comes before
  **lower** returns over the next year.
- **Predicted sign: b < 0.** Horizon: **one year** (the return of a single calendar year).
- **The paper's international panel (2017 working paper, section 5 and appendix D; typed in from
  the paper with this citation):** 29 countries, 1969-2013, annual; dose the top 1% pre-tax
  income share excluding capital gains (World Top Incomes Database, Alvaredo et al. 2015, WID's
  forerunner); outcome the next-year (t to t+1) real local-currency MSCI total return (CPI-
  deflated); country effects and a linear time trend; standard errors clustered by country.
  Headline b: all countries **-1.99** (5% level, 790 observations), advanced **-1.41** (15% level,
  699). With excess returns over a deposit rate the all-country b is -1.49 and **not significant**
  (p 0.16) with country clustering.
- **Prior: low to moderate.** The published US result is in-sample and the paper's own excess-
  return panel is not significant. Guess before any number: t between -2 and +1; P(kill-only
  pass) about 8%.

## Untouched sample (step A; fixed before any number)

A country-year is **touched** when its outcome year lies in the paper's outcome span for that
country, first + 1 .. last + 1 (first and last = the paper's first and last year with a top-share
value; gaps inside the span count as touched). Paper coverage (first-last): ARG 1998-2005, AUS
1970-2011, CAN 1970-2011, CHN 1993-2004, COL 1994-2011, DNK 1971-2011, FIN 1988-2010, FRA
1970-2010, DEU 1972-2009, IND 1993-2000, IDN 1988-2005, IRL 1988-2010, ITA 1975-2010, JPN
1970-2011, KOR 1996-2013, MYS 1989-2013, MUS 2003-2012, NLD 1971-2013, NZL 1988-2012, NOR
1970-2012, PRT 1990-2006, ZAF 1993-2012, SGP 1970-2013, ESP 1982-2013, SWE 1970-2013, CHE
1970-2011, TWN 1988-2014, GBR 1970-2013, USA 1970-2013.

**Untouched** = (i) the 29 after their span (T >= last + 2), (ii) countries outside the 29 (every
year), (iii) years before the span (T <= first). Two disjoint parts, one row per market and year:

- **JST part** (iii for the JST countries): JST countries, outcome years T <= the paper's first
  year, dose = WID fiscal-income top 1% share (tax-based), returns from JST. Rows: **243**, 11
  countries, outcome years 1882-1972 (72 distinct): JPN 44, DEU 33, DNK 32, USA 32, AUS 23, FIN
  21, FRA 20, NOR 17, SWE 11, GBR 9, NLD 1.
- **JKP part** (i, ii, and iii for markets outside JST): every JKP market with an untouched
  outcome year, outcome years 1989-2025; JST countries before their span belong to the JST part
  only. Dose = **one** WID series per market, chosen on presence only (more untouched rows wins,
  ties pre-tax): the pre-tax national income share (`sptinc992j`) on dose years with quality >= 4,
  or the fiscal share. Rows: **558**, 51 markets (outside the 29: 295 rows in 22 markets; the 29
  outside their span: 263 rows in 29). Series per market and rows per market are in
  `results/top-share-xc-2-stepa.md`.
- **Look-ahead filters** (both parts): the dose year's share must be a data point: not held
  constant (equal to the year before) and not on the straight line between its neighbours
  (|second difference| < 1e-7); this drops 87 candidate JKP dose years. Pre-tax dose years need
  WID quality >= 4. When the dose year t is a data point, the trailing mean's values (t-15..t-1)
  are data points or interpolations between points at or before t, so the dose holds nothing
  after t.
- **What has been seen.** No outcome of these rows has been read with this dose. The JST and JKP
  returns themselves were used by earlier gates with other doses (W38, W39, W125, W126, R111,
  ...). The WID values were read for step 1 and step A (dose statistics only).
- **Not settled:** the RFS 2020 version's panel may run later than 2013 (not read). Shown cell 8
  drops the first three post-span years of the 29 (the JKP part falls to 488 rows).

## Data (cached; no fetch)

- WID per-country bulk files (wid.world; ruled open in `top-share-xc-1-step1.md` section (b);
  cite WID and each series' own sources), `<cache>/top-share-xc-1/2026-12-09/wid/`, sha256
  manifest beside them. Never committed.
- JST Macrohistory Database R6 (CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017): `eq_tr`,
  `bill_rate`, `eq_dp`, `cpi` (the drop rule and shown cell 3).
- JKP global factor data, country market returns, monthly, value-weighted, capped (CC BY-NC;
  Jensen, Kelly and Pedersen 2023), `<cache>/data-wide-3/jkp/2026-12-08/`: the USD market return
  `ret`. Never committed; statistics only.
- No P0-P19 file, no FRED-origin file, no Yahoo request. MPRA not touched.

## TS1 design

- **Dose.** d(i, t) = 100 x [share(i, t) minus the mean of its latest 10 kept values in
  t-15 .. t-1 (at least 8)], in percentage points of total income (`investratexc1.dose`; JST
  part with the house drop rule of wars, closures, hyperinflation and interpolated years). Trailing
  only; not z-scored. The paper's level with a linear trend is not as-known; the trend enters only
  shown cell 1.
- **Timing.** Dose of year t, outcome of year **T = t + 3** (tax statistics and distributional
  accounts for income year t appear one to three years later; step 1's rule). The paper's t+1
  holds look-ahead and is shown cell 4.
- **Outcome: house convention, the log equity EXCESS return** (picked before any number).
  - JST part: ln(1 + eq_tr) - ln(1 + bill_rate) of year T (`jstgates1.excess`), as every JST lane.
  - JKP part: ln of the compounded 12 monthly USD market returns of year T. The US bill (and US
    CPI) of a year is the same for every JKP row of that year, so the year effects remove it: the
    JKP rows are the same under the excess and the real convention. No JST row shares an outcome
    year with a JKP row (1882-1972 against 1989-2025), so each year effect sits in one part.
  - **Why excess, not the paper's real local-currency return:** it is the house convention of the
    JST lanes and the measure the published abstract states ("1-year excess market returns"),
    the paper's own excess version is the weaker one (-1.49, p 0.16), so excess is the stricter
    test of the published claim, and for the JKP part the choice is empty (above). The real
    local-currency return (JST part CPI-deflated, ln(1 + eq_tr) - ln(cpi(T) / cpi(T-1))) is
    shown cell 3.
  - **Caveat:** JKP holds USD returns only, and no local CPI is held for those markets, so the
    JKP part is in USD, not the paper's local currency, under either convention.
- **Controls** (known before T starts; each part its own slopes, zero on the other part's rows):
  JST part: own excess return of T-1, its sum over T-3 .. T-1, `eq_dp` of T-1 (the JST panel
  gates' set). JKP part: own log USD return of T-1 and its sum over T-3 .. T-1 (JKP has no
  dividend yield). Rows need T-3 .. T-1 present.
- **Fixed effects: country and year.** **Why year effects, not the paper's linear trend:** a
  common trend leaves every world shock in the residual and lets the common component of the dose
  (mean pairwise correlation 0.17 across markets) pick up world return years, for instance a
  worldwide rise of top shares meeting a worldwide return path; year effects remove the world
  market, world rates and the common top-share cycle, so b is identified from a country's top-
  share deviation relative to other countries in the same year. They are the house panel setting
  (W125, W126) and what the DK t by year needs. Cost: the common time-series part of the claim is
  not tested; shown cells 1 and 2 show it.
- **Fit:** pooled OLS on the two-way demeaned data (alternating projections), Driscoll-Kraay t by
  outcome year, **2 Bartlett lags** (house annual setting). b in log return per percentage point
  of the dose.

## Power and assumed N_eff (stated before any outcome)

Analytic (ideas-triage-3): P = Phi(IR x sqrt(N_eff) / 1.08 - z), z = 3.207 = the one-sided z of
0.10 / 149 (148 mechanisms on main plus this one). N_eff = min(cap, distinct years x M_eff), cap =
rows x (1 - rho) / (1 + rho), rho the pooled within-market lag-1 acf of the dose, M_eff = M / (1 +
(M - 1) x mean pairwise dose correlation). All from the dose alone.

| Leg | Rows | N_eff | Power IR 0.15 / 0.30 / 0.50 |
|---|---:|---:|---|
| **Gate: whole untouched set (JST part + JKP part)** | 801 | **223** | **0.128 / 0.826 / 1.000** |
| JST part (before the span) | 243 | 51 | 0.013 / 0.110 / 0.538 |
| JST part, strict T <= 1969 | 230 | 48 | 0.012 / 0.101 / 0.503 |
| JKP part | 558 | 173 | 0.084 / 0.671 / 0.998 |
| JKP, outside the 29 | 295 | 76 | 0.023 / 0.217 / 0.798 |
| JKP, the 29 outside their span | 263 | 132 | 0.054 / 0.495 / 0.983 |
| Gate with the span end + 3 years | 731 | 194 | 0.101 / 0.746 / 0.999 |

- **Assumed N_eff: 223.** Chosen as the smaller of (a) the two parts' N_eff summed (51 + 173 =
  224; the parts share no outcome year, so with year effects they are independent blocks) and
  (b) the formula on the union directly (cap 223 with the pooled acf 0.56; years x M_eff 585).
  Range: 194 (span end + 3 years) to 267 (cap with the two-way-demeaned acf 0.50); power at IR
  0.30 0.75 to 0.91.
- **Choice: the whole untouched set is the gate; no separate replication leg.** The lead's rule
  (>= 0.60 at IR 0.30) is met by the gate (0.826). No split can serve as a replication: the JST
  part alone has 0.11, and the JKP part alone 0.67 only by taking almost all of the gate's power.
  The parts enter the pass conditions as sign checks (condition 5) and are shown.
- At a realistic live size (IR 0.15) the gate is blind (0.13): a fail says "no paper-size
  effect on untouched data", not "no effect".

## Nulls (fixed here)

- **Earlier-dose calendars (deciding):** the dose of T - 3 - k, k = 5, 6, ..., 44 years (40
  calendars), taken from the same market's chosen series on every year (no quality or data-point
  filter on the shifted dose: it is a null, and the filtered series would keep fewer rows); keys
  and controls unchanged; rows whose shifted dose does not exist drop from that calendar only.
  Rows kept fall from 670 (k 5) to 189 (k 44) (step A), so late calendars are mostly JST-part rows;
  the rank uses DK t, whose null scale does not depend on N. Rank of the true t among the 41,
  **most negative = 1**. No later-dose calendars.
- **#284 shared-phase joint null:** 1,000 surrogates of the dose from `paneldksize1.shared_phase`
  (one random phase per frequency common to all markets, rank-remapped to each market's own
  values, `demeaned=False`) on the grid of outcome years x markets masked to the gate rows, seed
  **9121**; each refitted exactly like the true dose. Printed: the true t's percentile, the null's
  5% quantile of t and 95% quantile of |t|.
- **Rule (b): out of scope** (annual panel with year effects, as W125). Stated, nothing printed.

## Pass (all; kill-only)

1. b < 0;
2. DK t <= -2;
3. calendar rank of t <= 2 of 41;
4. #284: t below the shared-phase null's 5% quantile **and** |t| above its 95% |t| quantile;
5. b < 0 in both parts (JST part; JKP part), each fitted alone with the same design;
6. b < 0 without the JST suspect periods (`jstgates1.suspect`).

**TS1 pass:** "kill-only pass: a rising top 1% income share came before lower equity excess
returns on country-years the 2017 paper did not use". **Kill-only:** the smallest calendar p is
1/41 and the smallest joint-null p 1/1,001, far above the bar 0.10 / 149 = 0.00067; a pass needs
its own replication on new data (the published version's appendix panel, read first, and later
WID years). **TS1 fail:** dead for this lane; no re-run with other doses, lags, windows, country
sets, filters or controls.

## Shown cells (fixed here; never gating)

1. The paper's specification on these rows: country effects and a linear trend, no year effects
   (DK t by year).
2. Country effects only.
3. Real local-currency outcome for the JST part (CPI-deflated; JKP rows unchanged).
4. T = t + 1 (the paper's timing; holds publication look-ahead).
5. JST part alone (t printed). 6. JKP part alone (t printed).
7. JKP outside the 29 alone; the 29 outside their span alone.
8. Span end + 3 years (a later published panel).
9. JST part strict T <= 1969.
10. No controls (both effects kept).
11. Without the data-point filter (held and interpolated dose years back in).
12. T = t + 2.

## Counting and logging

+1 mechanism ("wealth-share heterogeneity premium"), +1 gate (TS1, "W-new (lead assigns)"),
whatever it finds: 149 mechanisms, 131 gates, bar 0.10 / 149 = 0.000671 after it. One try row in
`research/tries.md` (eleven cells). Record: `research/top-share-xc-2.md`.

_Mapping note (review, after the result; the card above is unchanged): the lead gave the gate id W128 for "W-new" and counted it as a NEW mechanism, "wealth-share heterogeneity premium" (+1 mechanism, +1 gate), as the card said; after W127 (#534) the counts are 150 mechanisms / 132 gates, bar 0.10 / 150 = 0.000667._
