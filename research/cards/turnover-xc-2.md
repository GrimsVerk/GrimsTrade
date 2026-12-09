# Card turnover-xc-2: when a market's shares turn over more than usual, is its next-year equity premium lower? 84 markets, first-published World Bank turnover, 1996-2022

Lane `turnover-xc-2`, 2026-12-09 UTC, branch `turnover-xc-2` (from `main` 88a3a629, merged with
`turnover-xc-1` and later `main` eb20e07c). Written and pushed **before any statistic of this test
was computed or read**: no return value was parsed, no dose-outcome number, no control value.
Read before this card: `research/turnover-xc-1-step1.md` (#523) and its code, the cached World
Bank files (dose side only), and from the JKP country file only `location`, `date`, `freq`,
`n_stocks` and whether `ret` is present (coverage). The design figures below come from
`research/lib/turnoverxc2.py design` (output `research/results/turnover-xc-2-design.md`), which
never parses a return. Gate label **TX1** (gate id: "W-new (lead assigns)").

## Lead's rulings (2026-12-09, from the brief; carried here as given)

1. **Counting: a NEW mechanism, "market-wide liquidity premium"** (Amihud and Mendelson 1986;
   Jones 2002): high market turnover (cheap trading) is followed by a lower later equity premium,
   b < 0. Not W9's (Grossman-Miller order-imbalance reversal) and not W114's (survey sentiment,
   contrarian). The card takes the premium reading only (F1: a premium for bearing aggregate
   illiquidity; the Baker-Stein sentiment reading is not the channel tested). **+1 mechanism,
   +1 gate, whatever it finds.**
2. **Source: WDI `CM.MKT.TRNR`** (CC BY 4.0), already cached by turnover-xc-1; no new fetch.
   Year-level dating suffices (the 107 intra-year vintages are not fetched).
3. **As-known:** first-published vintage values only; a value enters the dose only from the year
   after its first publication year; data years before 1996 are excluded (first seen in 1998).
4. **Dose exactly as the step-1 outline:** log turnover minus its own trailing 5-year mean inside
   one vintage, the same-year cross-market mean removed; control for the market's own volatility
   in year t (wide-1 Q3's objection).
5. **Assumed N_eff 169** (measured on the dose alone in step 1: 5.3 effective markets x 32
   years); power **0.080 / 0.656 / 0.998 at IR 0.15 / 0.30 / 0.50**, stated before any outcome.
   **Stated plainly: this gate is under-powered at a realistic effect size (IR 0.15: about 8%).**
   It can see a paper-size effect, not a realistic live one; a fail says "no paper-size
   effect", not "no effect".
6. **Outcome:** next-year JKP USD excess return per market (fields below), country and year
   effects, Driscoll-Kraay t; shifted calendars; #284 shared-phase joint null; rule (b) out of
   scope (annual). Kill-only conditions as house standard.

## The claim and its sign

- **Claim:** when a market's turnover ratio is high relative to its own recent past (and to the
  other markets in the same year), trading there is cheap and investors accept a lower premium:
  its equity excess return of the year after the figure is published is **lower**.
- **Predicted sign: b < 0.** Sources `[memory; not re-read in full text in this lane]`: Amihud
  and Mendelson (1986, JFE 17(2), "Asset pricing and the bid-ask spread"): expected returns rise
  with trading costs; Amihud (2002, JFM 5(1)): aggregate illiquidity predicts higher US excess
  returns; Jones (2002, "A century of stock market liquidity and trading costs", working paper):
  high NYSE turnover and low spreads predict lower US excess returns a year ahead, 1900-2000.
- **Contrary evidence:** Bekaert, Harvey and Lundblad (2007, RFS 20(6)) find, in emerging
  markets to about 2003, that a zero-return liquidity measure predicts returns and turnover does
  not `[memory; ideas-hunt-4's snippet]`.
- **Seen data:** the papers saw the US (all years) and BHL's emerging markets to about 2003. This
  panel holds 84 markets 1999-2022; the US and BHL's markets 1999-2003 overlap what they saw.
  Shown cell 7 splits developed and emerging; no row is dropped for having been seen.
- **Prior: low.** Guess before any number: P(kill-only pass) about 5% (low power at realistic
  size, BHL's negative turnover result, turnover's link to volatility and past gains).

## Data

- **Dose source (open):** "The World Bank: World Development Indicators (and WDI Database
  Archives): Stocks traded, turnover ratio of domestic shares (%): World Federation of
  Exchanges" (`CM.MKT.TRNR`; WDI source 2 and WDI Database Archives source 57). Series metadata:
  `License_Type: CC BY-4.0`. World Bank "Terms of Use for Datasets", quoted in step 1: "Unless
  specifically labeled otherwise, these Datasets are provided to you under a Creative Commons
  Attribution 4.0 International License (CC BY 4.0), with the additional terms below." Cached by
  turnover-xc-1 under `<cache>/turnover-xc-1/2026-12-09/api/` with a sha256 manifest; the last
  archive vintage of each calendar year (1998-2025 hold the series) and the current release.
  Never committed. Methodology (metadata): domestic shares traded on the electronic order book
  over month-end domestic market capitalisation, monthly average x 12; S&P data until the
  December 2015 replacement by WFE data.
- **Outcome source (open, CC BY-NC 4.0):** Jensen, Kelly and Pedersen (JF 2023) country market
  returns, `snaps.DW3_JKP_PIN` (`data-wide-3/jkp/2026-12-08`), file
  `all_countries_mkt_monthly_vw_cap.zip`, rows with `freq` = monthly; fields **`location`**
  (ISO3, matched to the World Bank's ISO3 code), **`date`**, **`ret`** (value-weighted, capped,
  USD) and **`n_stocks`**. **Risk-free choice as the other JKP lanes:** `ret` is already an excess
  return over the US one-month T-bill (JKP's construction; r111-1's dry run checked it against
  French Mkt-RF, corr 0.969, mean difference -0.015 % a month; PRX1 used `ret` the same way). No
  local bill is subtracted; the year effects absorb the US bill and the dollar. Statistics only,
  no rows printed or committed. Cite Jensen, Kelly and Pedersen (2023).
- No Yahoo, no P0-P19 file, no FRED-origin file, no new fetch of any kind.

## TX1 design

- **First publication.** V(m, t) = the calendar year of the first annual (year-end) vintage that
  holds market m's value for data year t. The value used is the one in that vintage (it may
  include revisions made within year V; all are public by the end of V).
- **Dose.** d(m, t) = ln TR(m, t) minus the mean of ln TR(m, t-5 .. t-1), all six values from the
  vintage of V(m, t) (`turnoverxc1_step1.as_known_dose`; all six needed). Then the **as-known
  same-year cross-market mean** is removed: dd(m, t) = d(m, t) minus the mean of d(m', t) over
  the JKP markets whose year-t value was first published no later than V(m, t) (m included), so
  no later publication enters the demeaning. dd is z-scored once over the gate rows (one constant
  pair; t unchanged; b is per SD of the dose).
- **Dose years t >= 1996** (ruling 3). The trailing values t-5 .. t-1 may be earlier data years;
  they sit in the same vintage and are public at V.
- **Return year R = V(m, t) + 1** (ruling 3: the value enters from the year after its first
  publication year). **One row per market and R**: when two data years of a market are first
  published in the same year, the later data year (the fresher figure) is kept.
- **Outcome y(m, R)** = sum of the 12 monthly JKP `ret` x 100 of calendar year R (% a year,
  USD, over the US bill). Rows need all 12 months of R with `n_stocks` >= 10 in each.
- **R <= 2024.** November and December 2025 lie in the protocol's held-out year (train ends
  2025-11-09), so return year 2025 is not used. (Data years 2021-2022 are first published in
  2024 and would only have entered R = 2025.)
- **Controls (own market, known before R starts):** r0 = summed JKP `ret` x 100 of year t, r1 =
  the same of t-1 (turnover rises after gains), **rv = ln of the sum of squared monthly `ret` x
  100 of year t** (the market's own volatility in the dose year; wide-1 Q3). Rows need full JKP
  years t and t-1.
- **Fixed effects:** country and return year (exact two-way projection, `policyratexc1.fit`).
- **Fit:** pooled OLS, **Driscoll-Kraay t by return year, 2 Bartlett lags** (house annual
  setting).
- **Gate rows (dose and coverage only, before any return):** 1,170 market-years, 84 markets,
  return years 1999-2022 (23 distinct; none in 2015, 2023, 2024: no data year was first published
  in 2014, 2022 or 2023), dose years 1996-2020; R - t = 2 for 913 rows, 3 for 254, 7 or 9 for 3.
  Rows per return year 18-79 (1999-2002 about 20; 2003-2014 41-79; 2016-2022 39-48, after the
  WFE switch). The dose SD on these rows is 0.532 log points.

## Nulls (fixed here)

- **Earlier-dose calendars (gating):** dd(m, t - k), **k = 6, 7, ..., 25 years (20 calendars)**,
  y and controls unchanged, on the gate rows; a row drops from a calendar if the shifted dose does
  not exist **or was first published after R - 1** (the same as-known rule as the true dose).
  Rank of the true t among the 21, **most negative = 1**. Why not the house's 40 calendars of
  k >= 25 years: the as-known dose exists only from data year 1991, so k is capped near 25 (k =
  25 keeps 128 rows over 12 return years; k = 6: 846 rows over 22; k = 15: 409 over 17). k >= 6
  so the shifted dose shares none of its six input years with the true dose. **Pass needs rank
  1 of 21** (size 1/21 = 0.048, the house's 2/41 = 0.049). Backward shifts are not used
  (fed-text-1's lesson).
- **#284 shared-phase joint null (kill-only):** 1,000 surrogates of the dose from
  `paneldksize1.shared_phase` (one random phase per frequency common to all markets,
  rank-remapped to each market's own values, `demeaned=False`), on the grid of return years x
  markets masked to the gate rows, seed **2302**; each draw refitted exactly like the true dose.
  Printed: the true t's percentile, the null's 5% quantile of t and 95% quantile of |t|.
- **Rule (b): out of scope** (an annual panel with year effects; DECISIONS 2026-12-08 sizes it
  for single monthly or weekly series). Stated, nothing printed.

## Pass (all; kill-only)

1. b < 0;
2. DK t <= -2;
3. rank of t = 1 of 21 among the earlier-dose calendars;
4. #284: t below the shared-phase null's 5% quantile **and** |t| above its 95% |t| quantile.

**TX1 pass:** "kill-only pass: markets whose turnover had risen above its own past (and above
other markets' in the same year) earned lower dollar excess returns in the year after the figure
was published, 84 markets 1999-2022, net of country and year effects, past returns and
volatility". No pick is possible (smallest attainable p 1/21 and 1/1,001, both far above 0.10 /
149 = 0.00067). A pass needs **its own replication on untouched data** before anything else; this
panel uses every market with a first-published value, so the replication waits for new return
years (2025 on, as the 2021+ data years are first published) or for a long single-market series
(US exchange turnover before 1996 is the papers' own data: seen). **TX1 fail (any condition
missed):** dead; no re-run on another demeaning length, horizon, market set, controls, vintage
rule or dose form.

## Shown cells (fixed here; never gating)

1. No controls (both effects kept).
2. Without the volatility control.
3. Country effects only (no year effects: the world turnover wave enters).
4. Dose not year-demeaned (the year effects in the fit only).
5. Today's WDI values (current release, not as-known; same rows where a dose exists; plain
   same-year demeaning).
6. Level form: ln TR first-published, as-known same-year demeaned, no own-past demeaning (the
   country effects demean in sample: not as-known; shown only).
7. Developed (PRX1's list of 24) and emerging separately.
8. Dose years <= 2014 (S&P-era first prints) and >= 2015 (WFE-era).
9. Own return of R - 1 added as a control.
10. DK lags 1 and 4.
11. Outcome R + 1 (one year later; R + 1 <= 2024).
12. Dose winsorised at the 1st and 99th percentiles of the gate rows.
13. Halves by return year (split at the median return year).
14. Each market alone (constant only, NW 2 lags, markets with >= 8 rows): the count with b < 0.

Also printed: b per log point; the dose's correlation with r0 and rv on the gate rows.

## Effective N and power (computed before any outcome number)

Method: triage-2/3's analytic power, P = Phi(IR x sqrt(N_eff) / 1.08 - z), **z = 3.207** (0.10 /
149 mechanisms, one-sided), N_eff = years x effective markets (M / (1 + (M - 1) x mean pairwise
dose correlation)), capped by rows x (1 - acf1) / (1 + acf1); measured on the dose only.

| N_eff | Source | P at IR 0.15 | **IR 0.30** | IR 0.50 |
|---:|---|---:|---:|---:|
| **169 (assumed; the lead's ruling 5)** | step 1, dose years 1991-2022, 5.28 effective markets | **0.081** | **0.657** | **0.998** |
| 141 (measured on this card's exact rows) | 1,170 rows, 25 dose years, mean pair corr 0.168, 5.63 effective markets, acf1 0.39 (cap 510) | 0.060 | 0.536 | 0.989 |

- The card's exact rows give less than the assumed figure: dose years before 1996 are out, return
  year 2025 is out (held-out year), the controls need full JKP years t and t-1, and one row per
  market and return year. **The planning number is the assumed 169** (ruling 5); the measured 141
  is shown so the reader can discount.
- **Under-powered at IR 0.15 (6-8%)**: a fail cannot rule out a realistic live effect. At IR 0.30
  it is a coin flip to two-in-three. As in step 1, the year effects would make the formula count
  every market as independent (not credited).
- This is a new mechanism (ruling 1), so the re-test guard (DECISIONS 2026-12-09) does not apply.

## Limits named in advance

- Dollar returns: currency moves are part of the outcome; the year effects remove the common
  dollar move only.
- Year-level dating: a value is placed in the year of the first year-end vintage holding it; an
  earlier intra-year vintage could have carried it (and a slightly different value) months
  earlier; the rule only delays.
- The S&P-to-WFE switch (December 2015) changes the definition between eras; the dose is built
  inside one vintage, and shown cell 8 splits the eras.
- Turnover moves with volatility and past gains (r0, r1, rv control for the dose year only).
- Published signs `[memory]`, not re-read in full.

## Tries and counting

- One `note` row in `research/tries.md` for the real run (eleven cells, no vertical bar), with
  the gate as "TX1 (card label W-new; ...)": the lead gives the number at review. Shown cells sit
  in that row and the results file.
- **Counting (ruling 1): +1 mechanism (market-wide liquidity premium), +1 gate, whatever it
  finds.** One gate row in `gate-null.md`'s verdict table as "W-new (lead assigns)"; no count
  section (the summary lane writes it). Counts on `main` (`gate-null.md` "Count after
  summary-32"): 148 mechanisms, 30 tested by a strategy, 130 gates, ten kill-only passes; after
  this gate 149 / 131, bar 0.10 / 149 = 0.000671 (the lead recounts at merge).

## Files

- Code: `research/lib/turnoverxc2.py` (dose, rows, fit, nulls, verdict, design and run).
  Tests: `tests/test_turnoverxc2.py` (offline, synthetic panels).
- Results: `research/results/turnover-xc-2.md` (run), `research/results/turnover-xc-2-design.md`
  (dose and coverage only, before the card). Record: `research/turnover-xc-2.md`.
- Run once: `uv run python -I research/lib/turnoverxc2.py run`.
