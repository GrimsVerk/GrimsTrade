# carbon-xc-1 step 1: the dose side clears the power bar (P 1.00 at IR 0.30, 0.71 at IR 0.15, N_eff 738); no return read, no gate run; the gate (CX1) waits for the lead's go

Lane `carbon-xc-1`, 2026-12-09 (UTC), branch `carbon-xc-1` from `main` 5b2ee51f. Idea:
`research/ideas-hunt-7.md` rank 1 (`carbon-xc`, #556). Card `research/cards/carbon-xc-1.md`
(pushed 22579efd before any number; amendment 8cd4ce7c, pushed before step 1 computed any
statistic). Output as printed: `research/results/carbon-xc-1-step1.md`. Code
`research/lib/carbonxc1.py`, tests `tests/test_carbonxc1.py` (offline, synthetic).

**Step 1 only. No outcome number: no return value was parsed.** From the JKP country file only
`location`, `date`, `freq`, `n_stocks` and whether `ret` is present were read (coverage). No
gate, no try, no count change: 150 mechanisms, 30 tested by a strategy, 132 gates ("Count after
W128" in `gate-null.md`).

## In plain words

- **Counting.** The lead first called carbon-xc a new mechanism ("carbon-transition premium");
  the CoS then ruled (19:30 UTC) that it is a re-test under W29 unless the lane states in two
  sentences why the channel differs. The card's amendment states them: W29 prices *physical*
  climate risk (one world temperature series, one US market, needs temperature to move);
  carbon-xc prices *transition* risk (exposure to future carbon policy, a cross-section across
  markets in the same year, which would exist with no temperature change; year effects remove
  the shared world path). **The lane classifies it NEW**; the lead may overrule. **The bar is
  the same either way**: W29's best recorded power at IR 0.30 is 0.313 (gate-power-2 rule (b),
  an upper bound), so "twice the best" asks 0.63 and the 0.70 floor binds.
- **Bar met by a wide margin:** analytic power **1.000 at IR 0.30** and **0.713 at IR 0.15**
  (z 3.211, 0.10 / 151) on the central **N_eff 738**, measured on the dose alone with no credit
  for year effects. CX1 may run; step 2 needs the lead's go.
- **Gate rows:** 1,446 market-years, 88 markets, return years 2000-2024 with **22 distinct
  years** (2006, 2019 and 2020 have none, 2001 and 2015 one each: those year-end vintages
  published no new CO2 data year, so the as-known rule gives no new dose).
- **Publication lag is longer than the card assumed for the gate's rows.** The card (after #556)
  said about 2 years. In the vintages that feed the gate (V <= 2023) the dose's first-publication
  lag V - t is 3-5 years (median 3-4); every gate row has R - t of 4 (747 rows) or 5 (699 rows).
  The 2 and 1-year lags appear only in the 2024-2026 vintages (data years 2022-2024, after the
  switch to the EDGAR series), which serve no gate row before R 2025. The staleness cap (7)
  drops 21 rows.
- **Why N_eff is large.** The dose is a one-year change of log intensity: within a market it is
  close to white noise (pooled lag-1 acf -0.073, so the acf cap does not bind) and markets barely
  move together (mean pairwise correlation 0.019 over 2,832 pairs, effective markets 33.6). N_eff
  = 22 years x 33.6 = 738. The house analytic method treats these as independent draws; the gate's
  Driscoll-Kraay t uses only 22 year sums (2 lags), so its own size and power in step 2 are less
  favourable than this number. The shown R - t <= 4 subset has N_eff 134 and power 0.50 at IR 0.30.
- **Dose facts:** SD 0.077 raw, 0.068 winsorised (1/99%); correlation with growth as known
  -0.108 and with the fuel-export share 0.053 (the controls overlap little with the dose).

## Vintages and data

- **37 year-end vintages** of the WDI Database Archives (source 57), 1989-04 .. 2026-11, one
  request each (one page at per_page 100,000), plus the robots request (404: no robots.txt on
  `api.worldbank.org`; the host was ruled allowed) and the earlier probe of the 2023 vintage at
  per_page 50,000 (page 1 of 2, kept, not used). 39 manifest lines, all status 200 except robots,
  sha256 checked after the run; **795 MB** under `<cache>/carbon-xc-1/2026-12-09/api/`; 2-second
  gap; nothing committed. 21 vintages were on disk from the run cut off by the reboot; none was
  partial (each parsed, matched its manifest hash and holds the full 78,524-cell grid), so nothing
  was moved to quarantine.
- **Which vintages carry the series under these codes:** none of the four before 1997 (the 1994
  vintage has GDP only; the 1997 vintage CO2 only); CO2 + GDP + fuel share from the 1999 vintage
  (CO2 data to 1996). `EN.ATM.CO2E.KT` runs to the 2023 vintage (data to 2020; the 2022-2023
  vintages start in 1990, the Climate Watch series); from the 2024 vintage only
  `EN.GHG.CO2.MT.CE.AR5` (EDGAR, data to 2022, then 2024). The two never mix inside one dose.
  Earlier vintages may hold CO2 under other codes; the card fixes these codes, so they are not
  searched (follow-up only if the lead wants a longer sample, which would need a new card).
- **Licences** (as on the card; the archive JSON carries values only, no metadata): CO2
  `EN.ATM.CO2E.KT` CC BY-NC 4.0 in its current metadata, EDGAR series CC BY 4.0, GDP and fuel
  share CC BY 4.0; World Bank dataset terms allow API access. Non-commercial, no republication;
  agents saw statistics only. Cite "The World Bank: World Development Indicators (WDI Database
  Archives)" with the series names on the card.

## Power table (z 3.211; analytic, P = Phi(IR sqrt(N_eff) / 1.08 - z))

| Design | rows | markets | years | rho | c | N_eff | P at IR 0.15 / 0.30 / 0.50 |
|---|---:|---:|---:|---:|---:|---:|---|
| **gate rows (central)** | 1,446 | 88 | 22 | -0.073 | 0.019 | **738** | **0.713 / 1.000 / 1.000** |
| gate rows, R - t <= 4 (shown) | 747 | 86 | 10 | -0.058 | 0.064 | 134 | 0.054 / 0.502 / 0.984 |
| as-known rows before the JKP and fuel filters (shown) | 4,170 | 258 | 25 | -0.078 | 0.014 | 1,394 | 0.976 / 1.000 / 1.000 |
| gate rows, year-demeaned (upper bound, not credited) | 1,446 | 88 | 22 | -0.080 | -0.009 | 1,446 | - |

W29 reference at IR 0.30 (recorded W29 rows only): gate-power-2 rule (b) 0.313, t >= 3.19 share
0.192, analytic on 32.75 years 0.053, analytic on N_eff 22 0.028.

## What step 2 would be (unchanged card, for the lead)

CX1 as on the card: y = the 12-month JKP excess return of R; z(dose), fuel share, fuel share x
oil(R), growth as known, own past return; country and year effects; DK t by year, 2 lags;
gating: rank 1 of 21 earlier-dose calendars (k 6..25) and the #284 shared-phase null (seed 2903).
Count: +1 mechanism (151) and +1 gate if NEW; +1 gate under W29 if the lead rules re-test. The
gate number comes from the lead.

## Follow-ups

- Lead: confirm NEW or re-test (the bar is met either way) and give the gate number and the go.
- Step 2 should report the DK t's size on these 22 years (the #284 null does this) and keep the
  R - t <= 4 cell as shown only.
