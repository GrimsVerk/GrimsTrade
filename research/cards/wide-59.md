# wide-59 card: housing as consumption and as construction, two state variables screened on data and look-ahead before any number; gates W97 `shelter-share` (does the share of consumption spent on housing, Piazzesi, Schneider and Tuzel's composition-risk state, forecast the US market's next-month excess return?) and W98 `starts-gap` (do housing starts as known, against their own past ten years, forecast it?)

Lane `wide-59` (WIDER, desktop lead 2026-12-07), written 2026-12-07 (20:00-20:15 UTC; pushed 67a7806 at 20:15:37 UTC, the first commit of branch `wide-59`), **before
any dose-outcome number was read or computed and before any dose value of either gate was
printed**. Gate ids **W97** and **W98** (held by the lead for this lane).

What had been read before this card (coverage only; dates and counts, no values):

- **P8 graph CSVs** (P8's robots.txt read 2026-12-07: all agents allowed except
  graph images and search pages; crawl delay 1 s kept): annual PCE housing `BEA DHSGRC annual`,
  housing and utilities `BEA DHUTRC annual`, total PCE `BEA DPCERC annual` (1929 .. 2025, 97 years each);
  quarterly housing and utilities `BEA DHUTRC quarterly` (1959Q1 .. 2026Q3), quarterly PCE `BEA DPCERC quarterly`
  (1947Q1 .. 2026Q3); housing starts `Census NRC starts total SAAR` (1959-01 .. 2026-10), permits `Census NRC permits total SAAR` (1960-01 ..
  2026-10). Probes that answered 404 (no monthly housing-only PCE on P8): BEA DHSGRC monthly (P8 copy),
  BEA DHUTRC monthly (P8 copy), BEA DHSGRC quarterly (P8 copy). Probe files went to the lead's scratch dir (prefixed
  `wide-59`), then the fetcher wrote the cache copies; only their first and last dates were
  printed.
- **Philadelphia Fed real-time data set**, housing starts `hstartsMvMd.xlsx`
  (`www.philadelphiafed.org/robots.txt` read: disallows `/api/`, error pages and search only;
  generic User-Agent): 706 monthly vintages 1968-02 .. 2026-11, none missing; each vintage's
  last observation is the month before its label (two months in shutdown vintages 1995-12,
  2013-10, 2019-01, 2025-10 .. 2026-03); the history starts 1947-01 in vintages 1970-04 ..
  1972-01 and 1973-02 .. 2000-03, 1959-01 from 2000-04; vintages 1968-02 .. 1970-03 and
  1972-02 .. 1973-01 hold too short a history for a ten-year window. Printed: vintage labels,
  first and last observed months, lags. No value.
- **Cached, no download**: French factors monthly and daily (`snaps.FRENCH_PIN`, as wide-58).
  No Yahoo file is used; **no request to any Yahoo host**.

Downloads (under `<cache>/wide-59/`, not committed, by `research/lib/wide59_fetch.py`): RTDSM
starts 1.77 MB; seven P8 CSVs 47 KB. **Total 1.8 MB** (plus the same files once more as scratch
probes, about 1.8 MB, not kept in the repo).

## Brief and spent directions

A state variable from a field the repo has not touched, with a plausible risk-premium reading.
Spent and not redone: wide-57 (other sciences on the book's prices), wide-54 (positioning), wide-56
and W95 (foreign holdings, official reserves, gold holdings), W96 (labour share), and every row of
`ideas.md` / `gate-null.md`. Grepped 2026-12-07 for freight, shipping, Baltic, Cass, trade volume,
inventory, crude, petroleum, natural gas, loan officer, SLOOS, housing start, permit, demography,
MY ratio, electricity, industrial production, G.17 IP.B50001.S, capacity utilisation, issuance, new issues,
equity share, consumer and bank credit, M2, vehicle, claims, durable, Piazzesi, housing share,
Yogo, Leamer, residential investment. Housing appears only as house **prices** (W55 `house-price`,
W56 `house-value`: price booms and price-to-income); housing **consumption shares** and housing
**construction** were never read. Nobody cited Piazzesi, Schneider and Tuzel or Yogo.

## Screen (data and look-ahead first; no outcome number)

| # | Candidate | Data (keyless, robots, length) | Look-ahead risk | Decision |
|---|---|---|---|---|
| S1 | `shelter-share`: housing services over total PCE (Piazzesi, Schneider and Tuzel 2007, composition risk) | P8 annual 1929 .. 2024 (housing only); quarterly housing-and-utilities 1959 on; no monthly housing-only series | revised NIPA, today's vintage; annual figures out in the advance Q4 release (late January) and revised each July `[memory]`; pre-1947 years are a later reconstruction | **gated as W97**, year Y used from June of Y+1 |
| S2 | `starts-gap`: housing starts as known, against their own trailing ten years (the housing cycle as the leading output-gap meter) | Philadelphia Fed RTDSM vintages 1968 on, real-time ten-year windows from vintage 1973-02; P8 Census NRC starts total SAAR, Census NRC permits total SAAR today's | **as known** (vintages); starts out about the 17th of the next month | **gated as W98**, dose from the vintage of m+1 |
| S3 | durables share of PCE (Yogo 2006, durable consumption risk) | P8 BEA PCE durable goods, monthly 1959 on | revised NIPA | not gated: a consumption-composition state like S1 with a weaker published predictive claim; a follow-up |
| S4 | world trade volume (CPB World Trade Monitor) | keyless, monthly from 1991 only | heavily revised | not gated: short; the same output-gap channel as S2 (W36's, as wide-22's `freight-gauge` was parked) |
| S5 | freight (Cass index on P8 from 1990, Baltic Dry not keyless) | short or not keyless | - | not gated: data; parked duplicate of W36 (wide-22 T1) |
| S6 | loan-officer survey (SLOOS) | quarterly from 1990 | low | not gated: parked by wide-32 / wide-44 (F1 strict, W38/W39's premium) |
| S7 | corporate equity issuance (Baker-Wurgler equity share; Z.1 net issues) | annual equity share not keyless at a stable host; Z.1 quarterly | revised | not gated: firm market timing is W46 `ipo-heat`'s mechanism |
| S8 | energy production / inventories (EIA) | keyless, 1973 on | low | not gated: crude stocks gated as W72; electricity output W36 |
| S9 | demographics (MY ratio) | annual | none (known decades ahead) | not gated: filtered F1 by wide-20 |

Both gated doses are non-price: S1 is a ratio of two expenditure flows of the same year; S2 counts
housing units begun. Neither is a transform of the market's price (wide-11's F2); both are
cyclical, so the market's own past return and volatility are controls.

## Mechanisms

- **W97 `shelter-share`.** With non-separable utility over housing services and other goods, a
  household fears not only low consumption but a shift in its composition; the housing
  expenditure share moves slowly and is low in bad times, when composition risk makes the
  marginal utility of other goods high, so a low housing share marks a high equity premium and
  predicts high excess returns (Piazzesi, Schneider and Tuzel, JFE 83, 2007, annual US data
  1936-2001; the sign as recalled and supported by a 2026-12-07 web search of the abstract and a
  citing paper `[memory]`). **Claim: the lower the housing share of consumption (as published),
  the higher the US market's excess return in the month after it is known (b < 0).** The share is
  the paper's level, not a detrended form (the detrended form is a shown cell).
- **W98 `starts-gap`.** Residential construction is the most interest-sensitive and the most
  leading part of US output (Leamer 2007 `[memory]`); a deep slump in starts marks the bottom of
  the cycle, when the output gap is negative and the counter-cyclical risk premium is high (the
  output-gap premium, Cooper and Priestley 2009 `[memory]`, W36's and W81's channel). **Claim: the
  lower housing starts as known (three-month mean, log) against their own previous ten years, the
  higher the US market's excess return in the month after they are known (b < 0).**

## Common design (both gates; wide-28's monthly timing as W96)

- Row m enters at the **end of month m+1**. **Outcome** y(m) = French Mkt-RF (%) of month m+2
  (h = 1). **Controls** (wide-28's): c12 = sum of Mkt-RF over m-10 .. m+1; c1 = Mkt-RF of m+1;
  rv = ln of the summed squared daily Mkt-RF over m-1 .. m+1; constant. **NW t, 2 lags.**
- **Placebos.** (1) Earlier-dose calendars D(m - k), **k = 25, 27, ..., 103 months (40, odd)**,
  controls at m. (2) 40 surrogates (`gatenull2.surrogate_doses`) of D on its full monthly series,
  IAAFT if |end - start| / SD > 1, else phase (the end-gap rule); **gating if the dry run's lag-1
  acf of D >= 0.8**; the other family shown.
- **Pass (all).** b < 0; NW t <= -2; rank of t <= 2 of 41 earlier-dose calendars (most negative =
  1); rank <= 2 of 41 surrogates when gating. Kill-only against the family bar (smallest rank p
  1/41). Single-series gates: #284's S-null kill does not apply.
- **Dry run** (printed and pushed before the real run): rows, D's coverage, SD, acf1, end gap,
  family, rho_k for every k, corr(D, c12), corr(D, rv), the regime line (`gatenull6`, predicted
  sign -1) at the mid-sample cut and at the #272 cut 2009-01-01 (shown), the smoothing screen.
- Machinery: `wide55.Gate` / `run_gate` / `dose_head` and `wide28.build` / `fit`, unchanged.
- Data read to 2025-10 (French), no dose month after 2025-08 (train only).

## W97 `shelter-share` (frozen)

- **Share.** s(Y) = BEA DHSGRC annual(Y) / BEA DPCERC annual(Y), year Y (P8, today's vintage).
- **Dose.** D(m) = ln s(Y(m)), Y(m) = the largest Y with mi(Y+1, 6) <= m: year Y is used from row
  June of Y+1 (entry at the end of July, after the annual NIPA revision `[memory]`). A step
  series: it changes once a year. Defined from 1930-06. step-dose-1 (#379) found the full
  single-series rule keeps its size on step doses; the surrogates are drawn on the monthly step
  series, as there.
- **Rows.** m from **1947-01** (NIPA published as data from 1947; every earlier-dose calendar
  defined) to **2025-08**. Seed **5697**. Mid-sample regime cut **1986-05-01**.
- **Shown cells (not gating).** 1. Horizon 12 months (Mkt-RF of m+2 .. m+13), NW 12. 2. Detrended
  dose: ln s(Y(m)) minus the mean of ln s over the ten years Y(m)-10 .. Y(m)-1. 3. No controls.
  4. Quarterly housing-and-utilities share BEA DHUTRC quarterly / BEA DPCERC quarterly, ln, latest quarter whose last
  month is <= m-2, on the gate rows where defined. 5. Rows 1947-01 .. 2001-12 (to the end of the
  paper's sample) / 2002-01 .. 2025-08 (after it). 6. Annual housing-and-utilities share
  BEA DHUTRC annual / BEA DPCERC annual as s. 7. Without rows 2008-09 .. 2009-06.
- **No replication fixed** (no cached housing-share series for another market). A pass stands as
  "kill-only pass, unreplicated"; its post-2001 cell is the only out-of-paper sample.

## W98 `starts-gap` (frozen)

- **Starts.** S(j) = housing starts (thousands, SAAR) in a vintage of the RTDSM file.
- **Dose.** In the vintage labelled **m+1** (as of the middle of m+1, before the row's entry):
  L = the last observed month, at most m, used only if L >= m-2. D(m) = ln of the mean of S over
  L-2 .. L, minus the mean of ln S(j) over j = L-122 .. L-3 (the 120 months before the
  three-month window). All 123 months must be present in that vintage. Real time from row
  **1973-01** (vintage 1973-02); the dose series is 1973-01 .. 2025-08 (no earlier rows: the
  1970-1972 vintages are not contiguous with it).
- **Rows.** m from **1981-08** (the first m whose D(m - 103) is defined) to **2025-08**. Seed
  **5698**. Mid-sample regime cut **2003-08-01**.
- **Shown cells (not gating).** 1. Horizon 12 months, NW 12. 2. Today's P8 Census NRC starts total SAAR, the same
  dose. 3. Today's P8 Census NRC permits total SAAR (permits), the same dose. 4. No controls. 5. Rows 1981-08 ..
  2003-07 / 2003-08 .. 2025-08. 6. Without rows 2008-09 .. 2009-06. 7. As-known 12-month change
  ln(mean S(L-2..L) / mean S(L-14..L-12)) as the dose. 8. Today's Census NRC starts total SAAR on the long rows
  1977-10 .. 2025-08 (the first m whose D(m-103) exists from 1959).
- **No replication fixed** (no cached starts series for another market). A pass stands as
  "kill-only pass, unreplicated".

## Tries

Each gate is one row in `research/tries.md` (kind `note`, as wide-55 to wide-58). Shown cells are
reported in the gate row and the results file, not as separate tries.

## Guesses (before any number)

- W97: acf1 about 0.99 (an annual step), end gap above 1 (the share rose from the war years), so
  IAAFT gating; t between -1.5 and +1; P(pass) 4%.
- W98: acf1 about 0.97, gating; corr(D, c12) positive (starts and stocks rise together); the 2009
  cut probably flags; t between -1.5 and +1; P(pass) 3%.

## Counting (proposal; the lead decides)

- **W97: proposed new** (housing-composition risk in the SDF: no gate read a consumption
  composition between goods; W96 read the share of consumption paid by wages, an
  operating-leverage state, and W55/W56 house prices, a credit-boom state). Reviewer options:
  W96's mechanism (both "a share of consumption", Santos-Veronesi's composition family) or W38's
  (`consumption-cycle`).
- **W98: proposed under W36's mechanism** (the output-gap / counter-cyclical premium, read through
  another activity meter; W81 went there). Reviewer option: new (the housing cycle).
- Count carried in (`gate-null.md` on `main` at launch, recounted): **134 mechanisms, 29 tested
  by a strategy, none passed; 94 gates, five kill-only passes (W32, W36, W45, W53, W73), each
  killed by its replication; bar 0.10 / 134 = 0.00075.** As proposed: +1 mechanism (W97), +2
  gates: 135 mechanisms, 96 gates, bar 0.10 / 135 = 0.00074.
- Do not redo after the fact: no other windows, horizons, doses, scalings, delays or vintages once
  a gate number is seen; shown cells are shown, not gates.
