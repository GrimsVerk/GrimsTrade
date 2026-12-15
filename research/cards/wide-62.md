# wide-62 card: professional forecasters' surveys as risk-premium states, screened on data and look-ahead before any number; gates W103 `profit-disagreement` (does the forecasters' disagreement about corporate-profit growth, an uncertainty premium, forecast the US market's next-month excess return?) and W104 `anxious-index` (does their average probability of a fall in real output next quarter, a counter-cyclical premium, forecast it?)

Lane `wide-62` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (about 20:50-21:15 UTC),
**before any dose-outcome number was read or computed**. Gate ids **W103** and **W104** (held
by the lead for this lane).

What had been read before this card (coverage only; dates, counts and labels):

- **Philadelphia Fed Survey of Professional Forecasters** (keyless;
  `www.philadelphiafed.org/robots.txt` read 2026-12-07: disallows `/404`, `/502`, `/api/`,
  `/error` and search pages only; generic User-Agent, no contact e-mail; pauses of 2 s).
  - `Dispersion_2.xlsx` (wide-12's cache copy `philly-spf/2026-11-19/`, no new download):
    sheets CPROF and RGDP, columns `*_D2(T)` .. `*_D2(T+4)` (interquartile range of the
    forecasters' quarter-on-quarter growth forecasts, annualised points); survey dates 1968Q4 ..
    2026Q4, 233 surveys, none missing for horizons T .. T+3; T+4 missing in 1969Q1, 1969Q2,
    1969Q3, 1970Q1, 1974Q3. **Disclosure:** while reading the header of `Dispersion_2.xlsx` the
    first three data rows (1968Q4 .. 1969Q2) of sheets RGDP, NGDP and INDPROD were printed,
    values included (RGDP is a shown cell of W103, not its dose; no CPROF value and no outcome
    was printed).
  - `prob.xlsx` (downloaded, 181 KB): sheet RECESS, columns RECESS1 .. RECESS5 (mean probability
    of negative real-output growth in the survey quarter and the next four), 233 surveys 1968Q4
    .. 2026Q4; RECESS1 .. RECESS4 none missing, RECESS5 missing in 1969Q1, 1969Q3, 1970Q1,
    1974Q3. Only coverage printed.
  - `anxious_index_chart.xlsx` (31 KB; the same RECESS2 dated by the quarter of the decline, not
    by the survey; documentation sheet read; not used for any number), `meanLevel.xlsx` (602 KB;
    no RECESS sheet; not used), `spf-release-dates.txt` (8 KB, read in full: deadline and
    release dates 1990Q2 .. 2026Q4), `spf-documentation.pdf` (scratch, 0.9 MB, timing and
    variable sections read).
- **Cached, no download**: French factors monthly and daily (`snaps.FRENCH_PIN`, as wide-59).
  **No Yahoo file, no request to any Yahoo host.**

Downloads: `<cache>/wide-62/spf/2026-12-07/` 0.82 MB (`research/lib/wide62_fetch.py`); scratch
probes (SPF pages and the documentation pdf) about 1.1 MB in the lead's scratch dir, prefixed
`wide-62`. Total under 2 MB.

## Brief and spent directions

Surveys and expectations as state variables with a risk-premium reading, keyless, at least 25
years, as known. Grepped 2026-12-07 (`gate-null.md`, `ideas.md`, `research/wide-*.md`,
`research/cards/wide-*.md`) for SPF, Survey of Professional Forecasters, Livingston, dispersion,
disagree, forecaster, sentiment, publisher G, US consumer sentiment survey index (P18, P8 copy), expectation, inflation expectation,
recession probability, anxious, illusion, uncertainty. Found and **not redone**:

- **W24 `inflation-disagreement`** (wide-12): SPF 10-year CPI forecast dispersion on TLT/IEF
  next quarter, dead; its mechanism (the inflation-uncertainty term premium) also holds W66, W70
  and W74, all dead. Only **inflation** disagreement on **bonds** was read; no gate read
  forecasters' disagreement about **real activity or profits**, or any equity outcome on a
  survey dispersion.
- `consumer-sentiment` (wide-20 P10, filtered F1: a published survey read as a contrarian
  mispricing) and the strategy `gap` (US consumer sentiment survey index (P18, P8 copy), dead); `forecaster-switching` (Livingston stock
  forecasts, wide-49 M8, filtered by wide-50 on F1 and F2).
- `approval-mood` parked (its only source disallows AI agents).
- Near mechanisms: W36 (output-gap / counter-cyclical premium; W81, W98 under it), W44
  (`revision-noise`, data-uncertainty premium from payroll revisions), W80 (`output-variability`,
  realised macro volatility, wrong sign). No gate read a survey **probability** of recession.

## Screen (data and look-ahead first; no outcome number)

| # | Candidate | Data (keyless, robots, length) | Look-ahead risk | Decision |
|---|---|---|---|---|
| S1 | `profit-disagreement`: interquartile range of SPF forecasts of next-quarter corporate-profit growth (Anderson, Ghysels and Juergens 2009; Bali and Zhou 2016) | Philadelphia Fed, 1968Q4 on, quarterly, none missing | **none in the values** (a survey is not revised); release dates known from 1990Q2 | **gated as W103** |
| S2 | `anxious-index`: SPF mean probability of a fall in real output next quarter (RECESS2) | Philadelphia Fed, 1968Q4 on, quarterly, none missing | as S1 | **gated as W104** |
| S3 | SPF inflation disagreement | as S1 | none | spent (W24, W66, W70, W74) |
| S4 | Livingston expected real growth (Campbell and Diebold 2009) | Philadelphia Fed, semiannual; real GNP forecasts from 1971 `[memory]` | none | not gated: S2's counter-cyclical reading at half the frequency; a follow-up only if S2 shows a lead |
| S5 | Livingston stock-price forecasts | semiannual 1952- | none | filtered (wide-50, F1 and F2) |
| S6 | publisher G sentiment / expectations | P8 US consumer sentiment survey index (P18, P8 copy) 1952- (gaps before 1978) | none | filtered (wide-20 P10: contrarian, not a premium) |
| S7 | household-minus-professional inflation-expectation gap (publisher G US household one-year inflation expectation (P18, P8 copy) 1978- minus SPF CPI) | P8, SPF | none | not gated: the reading is inflation illusion (a mispricing, F1) or the inflation-risk premium (W24's, spent) |
| S8 | SPF 10-year expected stock return (STOCK10) | annual Q1 survey from 1992, 34 values | none | not gated: too short for a monthly or quarterly design |
| S9 | SPF forecast revisions (change in the mean forecast of a fixed quarter) | as S1 | none | not gated: news, not a state; no premium reading |
| S10 | AAII / Investors Intelligence sentiment | AAII history behind membership `[memory]`; II not keyless | - | not gated: data, and contrarian (F1) |
| S11 | yield-curve recession probability (NY Fed) | keyless | none | not gated: a transform of the term spread (macro-1's yield curve; F2) |

Both gated doses are surveys of about 30-40 professional forecasters, published once and never
revised; neither is a transform of a market price (F2), but forecasters see the market, so the
market's own past return and volatility are controls (c12, c1, rv).

## Mechanisms

- **W103 `profit-disagreement`.** When forecasters disagree more about aggregate cash flows,
  investors face more model uncertainty (ambiguity) about the mean of those cash flows;
  ambiguity-averse investors demand compensation, so the equity premium is high when
  disagreement is high (Anderson, Ghysels and Juergens, JFE 94, 2009: an uncertainty-return
  trade-off in the time series measured by SPF forecaster disagreement, stronger than the
  risk-return trade-off; Bali and Zhou, JFQA 2016: uncertainty as the dispersion of
  market-return predictions built from SPF corporate-profit forecasts; both as recalled and
  supported by a 2026-12-07 web search of abstracts `[memory]`). The competing reading (Miller
  1977; Yu 2011: disagreement with short-sale limits means overpricing, low future returns)
  predicts the other sign; the brief asks for the premium reading, so the card takes it.
  **Claim: the higher the dispersion of SPF next-quarter corporate-profit growth forecasts (as
  published), the higher the US market's excess return in the months after it is known
  (b > 0).**
- **W104 `anxious-index`.** Marginal utility is high when a recession is expected; a
  counter-cyclical price of risk (Campbell and Cochrane 1999 `[memory]`) makes the equity premium
  high when the perceived chance of a downturn is high. The SPF's probability is a direct,
  as-known reading of that perceived chance (Campbell and Diebold 2009 found Livingston's
  expected business conditions forecast excess returns with the counter-cyclical sign
  `[memory]`). **Claim: the higher the forecasters' mean probability of negative real-output
  growth next quarter (RECESS2), the higher the US market's excess return in the months after it
  is known (b > 0).**

## Common design (both gates; wide-28's monthly timing as W97/W98, a quarterly step dose)

- **When a survey is known.** Survey quarter Q with last month q3. From 1990Q3 the results are
  released in the second month of the quarter (two shutdown surveys, 1996Q1 and 2019Q1, on 11
  and 22 March, still inside q3); 1990Q2 was released 1990-08-31; before 1990Q2 the dates are not
  known (the documentation: thought to be before the second NIPA report, the end of the second
  month). **Entry month E(Q) = q3 + 1 for every survey (one month after the latest known release
  inside the quarter; about 2.5 months after the usual release), except E(1990Q2) = 1990-08.**
- **Dose.** D(m) = the transform of the latest survey Q with E(Q) <= m + 1 (row m enters at the
  end of m+1). A step series: it changes once a quarter. Defined from row 1968-12 (survey 1968Q4,
  E = 1969-01) to 2025-08 (survey 2025Q2). step-dose-1 (#379) found the full single-series rule
  keeps its size on step doses (a daily dose; W97 carried it to an annual step); surrogates are
  drawn on the monthly step series, as W97.
- Row m enters at the **end of month m+1**. **Outcome** y(m) = French Mkt-RF (%) of month m+2
  (h = 1). **Controls** (wide-28's): c12 = sum of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1;
  rv = ln of the summed squared daily Mkt-RF over m-1 .. m+1; constant. **NW t, 2 lags.**
- **Rows.** m from **1977-07** (the first m whose D(m - 103) is defined) to **2025-08**: 578
  rows. Mid-sample regime cut **2001-07-01**; #272 cut 2009-01-01 shown.
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`) of D on its full monthly
  series, IAAFT if |end - start| / SD > 1, else phase (the end-gap rule); **gating if the dry
  run's lag-1 acf of D >= 0.8**; the other family shown.
- **Pass (all).** b > 0; NW t >= +2; rank of t <= 2 of 41 earlier-dose calendars (most positive
  = 1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar (smallest rank p
  1/41). Single-series gates: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): D's coverage, SD, acf1, end gap, family,
  rho_k for every k, corr(D, c12), corr(D, rv), the regime line (`gatenull6`, predicted sign +1)
  at 2001-07-01 and at 2009-01-01 (shown), the smoothing screen.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` / `cell` and `wide28.build` / `fit`,
  unchanged. French data read to 2025-10; no dose month after 2025-08 (train only).

## W103 `profit-disagreement` (frozen)

- **Dose.** D(m) = ln CPROF_D2(T+1) of the latest entered survey: the log interquartile range
  of the forecasters' growth forecasts for corporate profits in the quarter after the survey
  quarter (the first full quarter ahead, the horizon of W104). Seed **5703**.
- **Shown cells (not gating).** 1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12. 2. Real
  output disagreement: ln RGDP_D2(T+1) (before 1981Q3 RGDP is NGDP / PGDP, the documentation).
  3. ln of the mean of CPROF_D2 over T+1 .. T+3. 4. No controls. 5. Rows 1977-07 .. 1990-06
  (ASA/NBER surveys) / 1990-07 .. 2025-08 (Philadelphia Fed surveys). 6. Without rows 2008-09 ..
  2009-06. 7. Detrended: D minus the mean of ln CPROF_D2(T+1) over the 40 surveys before the one
  in use. 8. W104's dose added as a fourth control (does disagreement carry anything beyond the
  recession probability?).
- **No replication fixed** (no other country's survey cached). A pass stands as "kill-only
  pass, unreplicated".

## W104 `anxious-index` (frozen)

- **Dose.** D(m) = RECESS2 (percentage points) of the latest entered survey. Seed **5704**.
- **Shown cells (not gating).** 1. Horizon 12 months, NW 12. 2. RECESS1 (the survey quarter).
  3. Mean of RECESS2 .. RECESS4. 4. No controls. 5. Rows 1977-07 .. 1990-06 / 1990-07 ..
  2025-08. 6. Without rows 2008-09 .. 2009-06. 7. Detrended: D minus the mean of RECESS2 over the
  40 surveys before the one in use. 8. Logit of RECESS2 / 100.
- **No replication fixed.** A pass stands as "kill-only pass, unreplicated".

## Tries

Each gate is one row in `research/tries.md` (kind `note`, as wide-55 to wide-59). Shown cells
are reported in the gate row and the results file, not as separate tries.

## Guesses (before any number)

- W103: acf1 about 0.85-0.9 (a quarterly step of a noisy dispersion), so gating; end gap above 1
  (dispersion was higher in the 1970s-80s), so IAAFT; t between -1 and +1.5; P(pass) 4%.
- W104: acf1 about 0.9, gating; end gap below 1, phase; corr(D, c12) negative (forecasters turn
  anxious after falls); t between 0 and +2 (the post-2008 and 2020 rebounds sit after anxious
  surveys), the 2009 cut may flag; P(pass) 6%.

## Counting (proposal; the lead decides)

- **W103: proposed new** (an uncertainty / ambiguity premium on equity measured by forecaster
  disagreement about cash flows; no gate read disagreement about activity or profits, or
  disagreement on an equity outcome). Reviewer options: W24's mechanism (forecaster disagreement
  as uncertainty, there on inflation and bonds) or W44's (`revision-noise`, a data-uncertainty
  premium).
- **W104: proposed under W36's mechanism** (the counter-cyclical / output-gap premium read
  through a survey probability of a downturn, as W81 and W98 through activity meters). Reviewer
  option: new (a subjective downturn-probability state).
- Count carried in (`gate-null.md` on `main` 8710f47, after #387 wide-59, recounted): **135
  mechanisms, 29 tested by a strategy, none passed; 96 gates, five kill-only passes (W32, W36,
  W45, W53, W73), each killed by its replication; bar 0.10 / 135 = 0.00074.** As proposed: +1
  mechanism (W103), +2 gates: 136 mechanisms, 98 gates, bar 0.10 / 136 = 0.00074.
- Do not redo after the fact: no other horizons, lags, entry rules, transforms or survey
  variables once a gate number is seen; shown cells are shown, not gates.
