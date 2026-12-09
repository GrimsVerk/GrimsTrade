# Wide 33: W57 `deficit-premium` and W58 `settlement-fails`, both fail on the sign

Research run wide-33, 2026-12-02 (WIDER lane, from about 16:40 UTC). Branch `wide-33` (from
`main` 8cd67c6, `main` merged in at feaa33a after #262-#266), PR #268 into `main`. Research
only: fake money, keyless public data, no change to the gym, the daily runner or the live
strategies. Train only: no bar or return after 2025-11-10 (TLT) or 2025-10 (French) is used.

**Count carried in**: `main` after #265 (W56 counted under W55's mechanism) = 120 / 29 / 54.
**Count after**: **122 mechanisms, 29 tested by a strategy, none passed; 56 gates, four
kill-only passes (W32, W36, W45, W53), each killed by its replication; family bar p < 0.10 / 122
= 0.00082** (`research/gate-null.md`, "Count after W57 and W58").

## How the two were picked

From `research/ideas.md`, the best-scored untried rows whose data are keyless and fetchable
here, in fields not covered this week (household and corporate credit, house prices,
inventories, bank births, patents and card credit were):

| Candidate | Score | Field | Data here | Picked |
|---|---:|---|---|---|
| V1 `deficit-premium` (wide-32) | 6 | international macroeconomics | World Bank API answers scripts (robots.txt 404); WDI current account % of GDP for all 21 French markets, 1960-2025 at best, 2005 at worst | **W57** |
| Q2 `quake-supply-spillover` (wide-24) | 6 | supply networks | a handful of hub quakes: power 0 | no |
| X11 `settlement-fails` (wide-15) | 5 | settlement logistics | NY Fed Markets API (robots.txt 404): weekly fails 1998-2026 in one CSV | **W58** |
| V2 `lending-standards` (wide-32) | 5 | bank credit supply | ECB disallows scripts; US SLOOS alone is a slow US dose (and credit is this week's field) | no |
| E2 `storage-premium` (wide-22) | 5 | energy systems | about five deficit episodes: power 0 | no |
| C2 `crackdown-shock`, Q8 `fraud-revelation`, P2 `jackpot-substitution` | 5 | law, criminology, gambling | no hindsight-free dated list / SEC asks for an e-mail / no jackpot history | no |
| S3 `river-freight` | 5 | hydrology | fails its own size check | no |

Cards: [`cards/wide-33.md`](cards/wide-33.md) (W57) and [`cards/wide-33b.md`](cards/wide-33b.md)
(W58), pushed together before any dose or return (bc5b678, about 17:00 UTC). Code:
`research/lib/wide33.py` (W57, reuses patent-gate-1's annual panel design) and
`research/lib/wide33b.py` (W58, reuses wide-11/12's weekly helpers); pure functions tested
offline in `tests/test_wide33.py` and `tests/test_wide33b.py`. Results:
`research/results/deficit-premium.md`, `research/results/settlement-fails.md`.

## Data notes

- Card times: both card headers give write times (about 17:05 and 17:10 UTC) later than
  the push; the git push time, 17:01:01 UTC, is the record. W58's fails values are as in today's
  NY Fed file; weekly revisions were not checked.

- **World Bank API** (`api.worldbank.org/v2`, indicator `BN.CAB.XOKA.GD.ZS`, `lastupdated`
  2026-11-11): one request per market, 3 s apart; a multi-country request and about a third of
  single requests answered **502** at first (retried after 10 s; all 21 came through). No
  vintages: values are today's. Coverage is thin for some euro markets (Austria and Ireland from
  2005, Belgium 2002, Japan 1996, Australia 1989). `data.worldbank.org` (not used) serves a
  Cloudflare challenge.
- **publisher B's outlook database**: the April 2004, 2005 and 2006 full-database `.xls` files answer at
  publisher B's yearly April outlook file; every other year tried
  (1999-2003, 2008-2025) is 404 there, and the newer download pages 404 too. Only 2005 was
  fetched (3 MB), for the revision check. A lane wanting as-known WEO vintages would need the
  new publisher B data portal (its API host answered 502 to robots.txt today).
- **NY Fed Markets API** (`markets.newyorkfed.org`, no robots.txt): `/api/pd/get/all/timeseries.csv`
  gives every primary-dealer series in one 27 MB CSV (1998-01-28 .. 2026-11-18); the current
  series list only names today's keys (old keys such as `PDFASUFDA` appear only in the data).
  **Fails were first made public on 2004-03-25** (with history from 1990; the 1990-1997 weekly
  file was not found at a script-readable address), so the gate starts there.
- Downloads: 30 MB in the local cache `wide-33/`.

## W57 `deficit-premium`: fails on the sign

Dose: current-account balance minus its own past five-year mean, demeaned across markets by
year, usable from 1 July t+1 (the run lead's fixed-lag convention). Dry run: 710 rows, 21
markets (Malaysia only 1996-1999: its returns end 2001), signal years 1977-2023, SD of D 3.01 pp,
pooled acf 0.54 (lag 1) and 0.16 (lag 2); rows per shift 685 (k 2) to 353 (k 21).

**Revision check** (before the run): the WEO April 2005 vintage against today's values,
country-years up to 2004: CA median absolute difference **0.21 pp**, largest 6.79 pp, corr
0.987 (390 pairs); the dose before demeaning: median 0.18 pp, largest 4.26 pp, corr 0.975. The
fixed-lag dose is close to what was known, not equal to it.

**Result: b +0.385% over twelve months per pp of D (+1.16% per SD), DK t +1.91 against a
predicted b < 0; -t rank 21 of 21 earlier-dose calendars and 40 of 41 IAAFT surrogates. Fail.**

| Cell (b in % over twelve months per pp of D) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **+0.385** | **+1.91** | **710** |
| Usable from 1 January t+2 | +0.249 | +1.33 | 693 |
| Level (CA demeaned by year) | +0.316 | +1.38 | 759 |
| Three-year change | +0.145 | +1.10 | 732 |
| No controls | +0.326 | +1.66 | 710 |
| No country dummies | +0.170 | +1.13 | 710 |
| Signal years 1977-1999 | +0.862 | +1.48 | 266 |
| Signal years 2000-2023 | +0.215 | +1.96 | 444 |
| Local-currency returns | +0.214 | +1.29 | 710 |
| Fama-MacBeth (47 years) | +0.389 | +0.88 | 47 |

- Every cell has the wrong sign: markets whose balance fell (a widening deficit) did a little
  **worse** afterwards, not better. That is the direction of the adjustment channel the card
  named (Gourinchas and Rey 2007: imbalances close partly through expected depreciation) and
  did not test. **Noted only, post hoc**: +1.91 would rank 1 of 21 shifted calendars (their
  maximum is +1.78) but 2 of 41 surrogates (one at +2.93), t < 2, and the Fama-MacBeth t is
  +0.88; the local-currency slope is about half the USD one (+0.214 against +0.385), so part of
  it is the currency. A
  later lane could card the positive sign with a replication fixed first (JST `ca`/`gdp`, as R57
  was written); prior low.
- The nulls: shifted SD 1.01, centred (median +0.17, extremes -1.79 / +1.78); IAAFT SD 1.00
  (median +0.12, extremes -1.77 / +2.93).
- My guess (b near 0, t -1.5 .. +1.5) was wrong on the side: t +1.91.

## W58 `settlement-fails`: fails on the sign

Dose: ln of weekly Treasury fails to deliver minus its mean over the past 52 weeks of the same
series segment (six NY Fed series breaks; at least 26 weeks). Dry run: 1,504 fails weeks, 1,348
dose weeks; **1,021 gate weeks 2004-03-17 .. 2025-10-01**, all with outcome and controls; lag-1
acf of the dose **0.68**, so the surrogate family is **shown only** (the card's 0.8 rule);
skewness +0.59.

**Result: b +0.372% over four weeks per unit of x (+0.27% per SD of 0.72), NW t +1.16 against a
predicted b < 0; -t rank 41 of 41 earlier-dose calendars, 34 of 41 IAAFT surrogates (shown).
Fail.**

| Cell (b in % per unit of x) | b | t | Rows |
|---|---:|---:|---:|
| **Gate (TLT, 4 weeks)** | **+0.372** | **+1.16** | **1021** |
| 1 week, NW 1 | +0.175 | +1.87 | 1021 |
| 13 weeks, NW 13 | +0.953 | +1.69 | 1012 |
| No controls | +0.321 | +0.99 | 1021 |
| Entry a week later | +0.274 | +0.72 | 1020 |
| Fails to receive | +0.474 | +1.30 | 1021 |
| IEF | +0.171 | +1.01 | 1021 |
| Par 10-year proxy (P8 H.15 RIFLGFCY10_N.B) | +0.215 | +1.06 | 1021 |
| From 2009-05-01 (fails charge) | +0.279 | +0.92 | 753 |
| Without 2008-09 .. 2009-04 | -0.010 | -0.05 | 986 |
| Without 2020-03 .. 2020-06 | +0.373 | +1.15 | 1004 |
| 2004-2014 | +0.570 | +1.69 | 538 |
| 2015-2025 | -0.421 | -0.64 | 483 |

- Long Treasuries did not cheapen after fails spikes. The positive sign is the 2008 crisis
  (fails peaked in the autumn, then long bonds rallied into December); without 2008-09 ..
  2009-04 the slope is zero. 2015-2025 leans the predicted way (t -0.64), far from anything.
- The nulls: the shifted calendars leaned toward the predicted sign (median -0.30, 12% past
  |2|; five of the six shifts k 95-105, about two years earlier, past -2); the first weekly
  dose with that lean. It does not matter for a
  wrong-sign result. IAAFT surrogates wider: SD 1.45, 18% past |2|, extremes -3.19 / +3.22.
- My guess (t -1.5 .. +1.5, middle ranks) held on t, not on the ranks.

## What is closed

- W57 `deficit-premium` (current-account deficit as an external-financing premium for a
  country's equities) dead in its carded sign; the positive sign is noted only.
- W58 `settlement-fails` (fails spikes as a Treasury convenience premium on TLT) dead.

## Ideas for next lanes

1. WIDER: `current-account-adjustment` (card the positive sign W57 shows, the Gourinchas-Rey
   adjustment channel on country equity in USD, with R57's JST replication fixed first and a
   currency/local split as a gating cell); post hoc origin must be stated, prior low.
2. WIDER: the NY Fed CSV also holds dealers' net Treasury positions by maturity and their repo
   financing from 1998 (weekly); survey-8's `dealer-treasury-position` was ruled an overlap of
   the term spread, but dealer **financing** (repo volume relative to positions, a balance-sheet
   strain meter) is not in the record; it would need its own scoring first.
3. DEEPER, method: W58's earlier-dose null leaned toward the predicted sign on a weekly, not
   slow, dose (five of k 95-105 past -2). A check of how often weekly doses with acf 0.6-0.7 show such a lean
   (gate-null-5's simulation on a weekly outcome) would tell whether the "both" rule's 0.8
   threshold should drop for crisis-dominated doses.
