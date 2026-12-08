# partisan-xc-1: the side in power does not predict country stock returns (PX1 fails, t +0.52)

**Verdict: PX1 FAILS. Across 18 developed markets in 1976-2022, a larger left share of cabinet
seats was not followed by higher dollar returns over the next 12 months (b +0.69% a year for an
all-left against an all-right cabinet, DK t +0.52, rank 14 of 41 calendars, 30th percentile of
the joint null from the top). Dead; no re-run.**

Lane `partisan-xc-1`, 2026-12-08 UTC, branch `partisan-xc-1`, PR #493. Card
`research/cards/partisan-xc-1.md` (pushed at 2076ed95 before any number). Code
`research/lib/partisanxc1.py`, tests `tests/test_partisanxc1.py`, output
`research/results/partisan-xc-1.md`. Source: `ideas-triage-2` rank 1 (`partisan-xc`).

## In plain words

- Pastor and Veronesi (2020) explain the US "presidential puzzle" (stocks did better under
  Democrats) by voters choosing the left when they are afraid, so expected returns are high under
  the left. If that holds generally, countries with more left cabinets should out-earn the others
  in the same months.
- They do not, here. Net of what all markets did in the month, of each country's own average and
  of past returns and the dividend yield, the left share predicts almost nothing: +0.06% a month,
  t +0.52. Only 7 of the 17 countries with any variation show the predicted sign on their own.
- The first half (1976-1999) leans the predicted way (t +1.81), the second half the other
  (t -1.20). This matches the published reading: no reliable partisan gap outside the US.
- The test had limited power from the start: cabinets last years, and the side holding most
  cabinet seats switched only 83 times in 18 countries over 47 years.

## Data and fetch

- ParlGov development version (Döring and Manow; 4 Nov 2023), wide-25's cached
  `view_cabinet.csv` (sha256 bd39f733..., 1,783,351 bytes). Licence: the project's 2024
  Dataverse release is CC0 1.0 (CoS browser copy of the Terms tab; CoS ruling: open). Only our
  statistics are committed. Cite: Döring, Holger, and Philip Manow, ParlGov, Harvard Dataverse,
  doi 10.7910/DVN/2VZ5ZC.
- **Robots and fetch:** robots.txt requests only. `www.parlgov.org` and `parlgov.org`
  closed the TLS handshake (no file; the robots request was retried with TLS 1.2 / HTTP 1.1 and
  Python urllib, then dropped); `dataverse.harvard.edu` returned HTTP 202 with an empty body
  and `x-amzn-waf-action: challenge` (a bot check: **Tier 2, no lane access**). No real robots
  file exists, so none is saved as one; the attempt log and the one empty response are kept
  under `<cache>/partisan-xc-1/2026-12-08/robots/` with a sha256 manifest. **No data file was
  fetched**, and nothing was tried past the refusals (one Dataverse request; no browser).
- Ken French international country files (`data-long-4/french/2026-11-24/`, with and without
  dividends), value-weighted `Mkt`, dollar block (local block for a shown cell). Open; files never
  committed.
- No Yahoo, no P0-P19, no FRED-origin file. Download this lane: 0 bytes.

## Results (gate PX1, card's design)

| | value |
|---|---|
| rows | 9,225 country-months, 564 dose months 1976-01..2022-12, 18 countries |
| b | +0.057% a month per unit left share (+0.69% a year), predicted > 0 |
| DK t (12 lags) | **+0.52** (condition 2 needs >= 2: no) |
| earlier-dose calendars (40, s = 25..103) | rank **14 of 41** (needs <= 2: no); calendar t median -1.18, range -2.23..+1.44 |
| shared-phase joint null (1,000, seed 2612) | 30.1% of draws at or above the true t; 95% quantile +1.86, 95% \|t\| 2.34 (no); null median -0.06, SD 1.19, P(\|t\| >= 2) 0.097 |
| rule (b) | out of scope (panel with month effects; card) |
| participation ratio of the two-way-demeaned outcome | 7.77 of 18 |

Shown cells (never gating; t is DK unless stated):

| cell | b (% a year per unit dose) | t |
|---|---:|---:|
| 1 no controls | +0.66 | +0.51 |
| 2 local-currency returns | +0.48 | +0.38 |
| 3 continuous position (10 - lr) / 10 | +3.08 | +0.94 |
| 4 prime minister's party left (1/0) | +0.29 | +0.22 |
| 5 k = 1 / 6 / 24 | +1.58 / +1.03 / -0.31 | +1.05 / +0.75 / -0.27 |
| 6 halves 1976-1999 / 2000-2022 | +3.91 / -1.52 | +1.81 / -1.20 |
| 8 month effects only | +1.39 | +1.30 |
| 9 dose months from 1983 | +0.49 | +0.39 |
| 10 without 2008-2009 | +0.61 | +0.44 |
| 7 each country alone (NW, no controls) | b > 0 in 7 of 17 (Canada: no variation); largest t: JPN -2.33, AUT -2.30, IRL +1.45 | |

No shown cell reaches |t| 2. The continuous position (cell 3) has a larger point estimate in a
different unit (a full 0-10 swing in seat-weighted position), still t +0.94.

## Tests and checks

- `tests/test_partisanxc1.py` (offline, synthetic): left share, position, PM side and the
  missing-position rule; the cabinet in office at month end without look-ahead (two starts in one
  month: the later one counts); regime counts; the two-way FE fit recovers a planted slope and
  `fit_many` gives the same t; outcome window and shifted-dose rows.
- `tests/test_no_downloaded_data.py` passes; `ruff` clean.
- Review (2026-12-08, after merging main): offline re-run from the cache reproduces
  `research/results/partisan-xc-1.md` line for line (t +0.52, rank 14/41, joint null 30.1%);
  cached `view_cabinet.csv` sha256 matches; the dose uses only cabinets started in or before the
  month (`monthly`); card 2076ed95 unchanged since its push, before the run commit 71662d37.
- Dry run before the real run printed rows, coverage and the participation ratio only; the real
  run is the one logged in `research/tries.md` (22:07 UTC).

## Effective N (from the card)

422 cabinets started in 1976-2022 in the 18 countries; the left share changed 192 times and the
majority side switched 83 times (PM side 82). Canada never changes (its governing parties all
score 5 or more on ParlGov's scale), Ireland and Japan never reach a left majority. Honest
effective N: about 80-100 regime changes, below the triage's assumed 120.

## Limits

- Look-ahead in the dose: ParlGov's party positions are fixed means of expert surveys, the first
  in 1983, so the left/right side of a 1976-1982 cabinet uses a later judgement. Cell 9 keeps only
  dose months from 1983-01 (8,174 rows, 480 months): b +0.49% a year, t +0.39, the same answer.
- Development version, not the 2024 release. The US, where the published effect is, is not in
  the panel.
- The 1976-1999 half's lean (t +1.81) is post hoc reading of a shown cell, not evidence.

## Gate row

`research/gate-null.md` design table: one row, "partisan-xc-1, W121; fail". The card's label
was "W-new". **Lead's call (review, 2026-12-08): gate W121, a NEW mechanism, the partisan
risk-aversion premium (which side is in power)**: +1 mechanism, +1 gate. It is not W27's mechanism
(policy uncertainty; W27/W75/W111) and not W41's (cabinet-change events; W41/W41n): no earlier gate
tested the side in power. No count section added (the summary lane counts).

## Browser item for the CoS (not needed for this verdict)

ParlGov 2024 release, `view_cabinet` and `view_party` (two files), Harvard Dataverse doi
10.7910/DVN/2VZ5ZC (CC0). Only useful for a later re-check on the release or a 1919-1975 era.

## Follow-ups

- WIDER (low value): the same design on ParlGov's 1919-1975 cabinets against an annual long-run
  panel, as a new card. Given this fail and the published null, not recommended before better
  candidates.
- Nothing DEEPER: the gate failed on every condition and no shown cell reaches |t| 2.
