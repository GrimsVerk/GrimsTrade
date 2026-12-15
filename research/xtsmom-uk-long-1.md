# xtsmom-uk-long-1 (step 1; STOPPED): the full-span guard passes, but the untouched 1755-1799 leg has power 0.0555 (0.06 rounded), so no gate runs: dose-only power 0.93 at pooled IR 0.30 on 1755-2017 against the earlier best 0.27; the unseen part has 0.88 (1755-1979) but only 0.06 before 1800

Lane `xtsmom-uk-long-1`, 2026-12-09 (UTC). Branch `xtsmom-uk-long-1` from `main` 4ddf76ab. **Step 1
only:** card, dose properties, dose-only power. **No share or consol return was read against the
dose**: no regression, correlation, plot or summary of a later return beside the dose; the outcome
month was used only as a coverage mask. Card
[`cards/xtsmom-uk-long-1.md`](cards/xtsmom-uk-long-1.md): pushed b17a1727 (23:16:33 UTC) and
amendment 1 pushed 790ecc48 (23:21:29 UTC), both before any number of this lane (the
amendment's heading says "about 23:50 UTC": a slip; the commit time is the record). Code
`research/lib/xtsmomuklong1.py` (`dose`, `power`, `report`; run under `p8audit.py`); tables
`results/xtsmom-uk-long-1.md`; 2 worker processes; tests `tests/test_xtsmomuklong1.py` (synthetic series only).

Counting (the lead's rulings): a **re-test of `xtsmom`** (+1 gate in N if step 2 runs, no new
mechanism), F1 read as risk appetite (accepted), gate id **W130** reserved for step 2. Counts on
`main` at the branch point: 150 mechanisms, 30 tested, 132 gates, ten kill-only passes; bar
p < 0.10 / 150 = 0.000667, z 3.209. **This step adds no gate and changes no count.**

## In plain words

- **Stopped at step 1 (lead's decision, 2026-12-09).** The CoS rules that a gate runs only if the
  guard holds on the untouched leg alone, with "seen" decided generously: the 1800-2014 multi-asset
  momentum sample counts as seen, so the untouched leg is 1755-1799, with power 0.0555 (0.06
  rounded) at pooled IR 0.30. No outcome was read, no gate ran, W130 is released, counts are unchanged.
- **The dose is usable.** UK shares and consols give one unbroken monthly design: 3,139 dose
  months (August 1755 to February 2017, outcomes to April 2017), two legs, 6,277 rows, no gap, no
  month on an interpolated source. The 12-month dose is persistent as expected (lag-1
  autocorrelation 0.93 and 0.96, lag-12 0.16 and 0.20); the two legs' controls explain 20% of each
  dose.
- **Power passes the re-test guard on the card's primary cell.** At a pooled IR of 0.30 (the
  annualised Sharpe of the position the pooled slope implies), the lower of the two readings gives
  **0.926** against the design's own simulated null critical value **3.313** (100,000 draws;
  z 3.209). The earlier best on the same yardstick, simulated on a 64-year stand-in of the earlier
  test's span and read the way most generous to it, is **0.268**; the guard needs 0.70 and
  2 x 0.268 = 0.536. Both hold.
- **The unseen part.** 1755-1979 (before the paper's sample) has 0.88. If Geczy and Samonov's
  1800-2014 data count as having seen these years, only 1755-1799 is unseen, and 44 years have
  **0.0555** (0.06 rounded): on that reading, no part of a step-2 result could be called out of sample with power.
- **One cell fails.** With a slow-moving noise part (20% of the outcome variance in an AR(1) with
  annual autocorrelation 0.5; power-calib-1's annual-panel stress cell), the 12-lag DK t
  over-rejects (0.60% of null draws past z, null critical value 4.02) and the direct-Sharpe reading
  drops to **0.29** (the yardstick reading 0.76). Monthly return noise that slow is unlikely
  (it would show as a lag-12 autocorrelation near 0.1 in monthly returns), but it is the cell
  where the two readings part, and the lead should see it.
- **At pooled IR 0.15 power is 0.20.** As ideas-hunt-9 said, the guard is a statement about
  paper-sized effects.

## The publisher's terms (read 2026-12-09, quoted)

The data are the Bank of England's "A millennium of macroeconomic data" v3.1 workbook, already on
disk (`<cache_root>/insure-1709-1/boe/millennium.xlsx`, fetched by insure-1709-1; robots copy on
disk beside it: generic `User-agent: *`, disallowing only `/boeapps/...`, `/search`, `/forms` and
similar, nothing for the statistics pages). Nothing was fetched for data by this lane; the terms
pages below were read once each (two pages, `www.bankofengland.co.uk`).

- The workbook's own **Disclaimer** sheet: "All material included herein is intended for general
  informational purposes only. [...] Any dispute arising out of use of this information database
  or the Terms and Conditions found on the Bank of England's website shall be governed by the laws
  of England [...]". No licence line in the workbook.
- The research-datasets page (which lists the workbook): no licence or reuse sentence; footer
  "©2026 Bank of England".
- The Bank's legal page (`/legal`), "Reuse of Resources": "You may (and unless otherwise
  specifically stated, such as in the case of the Rulebook and the Database, [...]) download,
  display or print the Resources for personal use or internal use within an individual
  organisation for non-commercial purposes." "The Bank typically grants permission for
  non-commercial re-use of the Resources, particularly in an academic or education context."
  Third-party material: "the copyright of that material remains with the originating organisation
  and any re-use is subject to the separate approval of the relevant third party." The **Open
  Government Licence** sentence on that page is about the Bank's statistical **Database** only:
  "Reproduction of data in the Database is subject to the terms of the UK Open Government
  Licence, allowing and encouraging free and flexible data reuse."
- **CoS ruling (2026-12-09, labelled 23:40 UTC).** The workbook stays **open in our sense**, but
  the "OGL v3" label earlier lanes gave it is wrong: the Open Government Licence sentence covers
  the Bank's statistical database only. Correct wording: **free to download; the publisher's
  website terms allow personal or internal non-commercial use; reuse or republication needs
  permission; third-party series inside it (the share index from 1962-05) remain their owners'.**
  Only our own statistics go public: no series, per-year tables or charts. This lane's results
  are summary statistics only (dose moments, splice dates, synthetic power); no value of any
  series is committed. The cached monthly CSV (a third-party mirror) was used only as a cross-check: it equals
  the workbook in every common month (shares 3,695, consols 3,162, prime-paper rate 3,583, Bank
  Rate 3,867 months; 0 differ).

## Prior reads and possible priors (disclosed; amendment 1)

- `insure-1709-1` read own-asset trend outcomes on these share (1709-1866) and consol series, and
  `insure-bonds-1` on consols 1867-1926. Neither lined one asset's past return up with the other's
  later return. The card controls for the outcome asset's own past 12-month and month-m return.
- The earlier `xtsmom` test (survey-3; US, 1994-2025 and the index set from 1962) recorded a
  bond-up minus bond-down spread on the S&P 500 index of +21.5 bps a day (t 2.2) in 1980-1993 and
  about zero after 1994; no gate.
- Geczy and Samonov (1800-2014 multi-asset momentum, SSRN 2015, FAJ 2016) used long country equity
  and bond series from 1800. Search summaries describe own-return and across-asset-class momentum
  only, not a bond-to-equity signal; full text not read (SSRN refuses automated reading).
  Unverified, so power is shown on 1755-1799 too.
- Pitkajarvi, Suominen and Vaittinen (JFE 2020): signs and the 20-country, about 1980-2016 sample
  re-confirmed in search summaries; the exact regression form was not read (full text refuses
  automated reading).

## The dose (properties only)

Values from the workbook (amendment 1); returns and the dose as the card fixes them. Numbers in
`results/xtsmom-uk-long-1.md` and `results/xtsmom-uk-long-1-dose.json`.

- **Splices of the share index** (the spliced column's monthly change matched to each source
  column): Neal (three shares) 1709-05 to **1811-02**, then Gayer, Rostow and Schwartz (without
  mines) 1811-03 to 1825-03 (the card expected Neal to 1824: the three-share era ends in 1811),
  Acheson et al. cap-weighted 1825-04 to 1870-12, Smith and Horne 1871-01 to 1914-06, Morgan
  ("around the 20th") and Banker's Magazine 1914-07 to 1921-12 (Banker's Magazine 1914-09 to
  1914-12 has 3 of 4 months with zero change: the exchange was closed), Banker's Magazine variable
  dividend 1922-01 to 1950-10, the Actuaries' index 1950-11 to 1962-04, FTSE All-Share 1962-05 to
  2017-04. Single-month matches to a twin column inside a run are months where both columns were
  flat. **No month follows the interpolated annual column**, and no run of six or more equal
  changes was found, so no row was dropped for interpolation.
- **Splices of the consol yield** (matched by level): Neal 1753-08 to 1822-12 (end month), Odlyzko
  1823-01 to 1849-12 (last week of month), Klovland (last Friday, corrected for Goschen) 1850-01 to
  1914-07 with single months from the other columns, **1914-08 to 1914-12 unmatched and flat** (the
  exchange closure), Capie and Webber (mixture of end month and averages) 1915-01 to 1982-12, the
  2.5% consols (monthly average) 1983-01 to 2015-06, then **2015-07 to 2017-03 unmatched** (after
  the consols' redemption; 21 months whose source the notes do not name). Averaged months cannot
  leak into the outcome because of the one-month skip (the card's reasoning).
- **Cash:** the spliced prime-paper rate covers every month the design uses (to 2017-02); Bank Rate
  fills only months after 2017-02.
- **Dose per leg:**

| leg | rows | dose months | SD (vol units) | acf1 | acf12 | acf1 entering | acf12 entering | R2 on controls |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| E: shares outcome, dose = consol past 12 months | 3,139 | 1755-08..2017-02 | 1.11 | 0.93 | 0.16 | 0.91 | 0.18 | 0.20 |
| B: consols outcome, dose = minus share past 12 months | 3,138 | 1755-08..2017-01 | 1.43 | 0.96 | 0.20 | 0.95 | 0.22 | 0.20 |

  The two legs' signed doses correlate -0.44 in the same month (so the past 12-month returns of
  shares and consols correlate +0.44); after the controls, +0.44. This is a dose-side property
  (both are past returns as known at m); no later return enters it.
- **Spans** (dose months; outcome two months later): full 261.6 years; 1755-1979 224.2; 1755-1799
  44.2; from 1826 190.2; without war months 228.8.

## Dose-only power

`powercalib1.design_power` on the entering dose (residualised on the controls within each leg,
leg intercepts, DK t by month with 12 Bartlett lags), synthetic outcomes only. Plants scaled per
span and cell so that reading Y (mean t / sqrt(years)) or reading S (the direct annualised Sharpe
of the implied portfolio, sum over legs of the entering dose times the outcome) equals the pooled
IR. Power = share of 2,000 draws with t at or above max(z, the design's own null critical value).
Power in %.

| span | cell | years | null crit (draws) | Y 0.15 | S 0.15 | Y 0.30 | S 0.30 | **lower at 0.30** |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| full | **primary** (t5, eg 0.40) | 261.6 | 3.313 (100,000) | 20.2 | 21.9 | 92.6 | 94.4 | **92.6** |
| full | Gaussian, eg 0.40 | 261.6 | 3.338 (100,000) | 18.1 | 18.9 | 93.3 | 94.2 | 93.3 |
| full | t5, eg 0 | 261.6 | 3.299 (20,000) | 19.8 | 21.1 | 93.1 | 94.5 | 93.1 |
| full | t5, negative co-movement | 261.6 | 3.215 (20,000) | 22.6 | 24.1 | 94.7 | 95.5 | 94.7 |
| full | t5, slow noise 0.2 | 261.6 | 4.020 (20,000) | 10.5 | 3.1 | 76.1 | 28.8 | **28.8** |
| 1755-1979 | primary | 224.2 | 3.312 (100,000) | 13.0 | 14.5 | 88.0 | 90.0 | 88.0 |
| 1755-1799 | primary | 44.2 | 3.816 (100,000) | 0.7 | 0.9 | 5.5 | 8.1 | 5.5 |
| from 1826 | primary | 190.2 | 3.292 (100,000) | 12.0 | 12.7 | 79.8 | 81.4 | 79.8 |
| without war months | primary | 228.8 | 3.334 (100,000) | 14.2 | 16.0 | 87.0 | 89.2 | 87.0 |

Earlier best (stand-ins for the survey-3 strategy test's span, the same dose construction, at
z only and the higher reading: the reading most generous to the earlier test):

| stand-in | years | legs | at z only, higher reading at 0.30 | guard-style (lower, with null) |
|---|---:|---:|---:|---:|
| 1953-2016, equity leg alone | 64.0 | 1 | **26.8** | 18.1 |
| 1953-2016, both legs | 64.0 | 2 | 24.8 | 16.4 |
| 1985-2016, both legs | 32.0 | 2 | 9.6 | 5.5 |

The simulated null critical value is above z in every cell (3.29-3.34 on the long spans, 3.8 on
44 years, 4.0 with slow noise): the 12-lag DK t on monthly rows with a persistent dose is a little
wide even with serially independent noise (size at z 0.05-0.10% against 0.067% nominal).

## Decision rule check (card)

1. Power at pooled IR 0.30, primary cell, lower reading, against max(z, own null critical
   value), full span: **0.926 >= 0.70**: holds.
2. At least twice the earlier best: 2 x 0.268 = 0.536 <= 0.926: **holds**.
3. The lead's go: **not given.** CoS rule (2026-12-09): a gate runs only if the guard is met on
   the untouched leg alone, with "seen" decided generously; Geczy and Samonov's 1800-2014 sample
   counts as seen, so the untouched leg is 1755-1799, with power **0.0555** (0.06 rounded) at pooled IR 0.30 (needs
   0.70). **Lead's decision: STOP at step 1; no replication run; W130 released.**

Beside the guard, for the lead's decision (not part of the card's rule): the unseen-part power is
0.88 on 1755-1979 and 0.0555 (0.06 rounded) on 1755-1799; the slow-noise cell's lower reading is 0.29.

## Next

- **Stopped at step 1** (lead's decision after the CoS's untouched-leg rule). No outcome was read,
  no gate run, W130 released; counts unchanged. The dose code and power tables stay for any later
  lane that finds an untouched long leg (another country's open monthly shares and government
  bonds before 1800, or a source the 1800-2014 multi-asset studies did not use).
- Earlier lanes' records that call this workbook "OGL v3" (data-wide-2, insure-1709-1, ideas-hunt-9,
  and others) carry the wrong label; a naming pass can correct them to the CoS wording (taken up
  by #587, boe-workbook-sweep-1).
