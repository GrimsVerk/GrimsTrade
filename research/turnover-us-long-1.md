# turnover-us-long-1: stopped at step 1, no statistic: no open source gives a US turnover ratio before 1975; the open share-volume series (1900-1970) has no denominator, the author's own series and the exchange's fact book sit on hosts that refuse scripts, and the unseen years (2001-2025) give 1-3% power at IR 0.30

Lane `turnover-us-long-1`, 2026-12-09 (UTC). Branch `turnover-us-long-1` from `main` e6af11a3.
Source: `research/ideas-hunt-4.md`, rank 4 (`turnover-us-long`), under rank 3's mechanism
(`turnover-xc`, lane `turnover-xc-1` running at the same time; its World Bank fetch is not
repeated here). **Verdict: not run. Step 1 fails on (b) data for 1900-1974 and on (c) power for
the unseen part. No card, no gate, no outcome number. Counts unchanged (148 mechanisms, 129
gates on `main` at the time of writing).**

No return value was read. Script: `research/lib/turnoverusl1_step1.py` (offline, reads the
cache; prints counts, autocorrelations and power only). Output: lane scratch
`turnover-us-long-1-step1.txt`.

## The question

Jones (2002, "A century of stock market liquidity and trading costs", working paper): annual
NYSE turnover (shares traded / shares listed) 1900-2000; high turnover predicts low excess
returns up to three years ahead. **b < 0.** ideas-hunt-4 asked for an open 1900-2025 series,
its as-known dating, and power with N_eff measured on the dose.

## (a) Counting

Under rank 3's mechanism (market liquidity premium): +1 gate, not +1 mechanism, if the lead
registers `turnover-xc`'s mechanism. If `turnover-xc` stops at its own step 1, a US gate would
carry the mechanism alone (+1 mechanism, bar 0.10/149, z 3.207). F1 (b) only on the
liquidity-premium reading, as ideas-hunt-4 says; the sentiment reading (Baker and Stein) fails F1.

## (b) Data: the source fails for 1900-1974

| Piece | Years | What | Host status | Licence / conditions | Ruling |
|---|---|---|---|---|---|
| Historical Statistics of the United States, Colonial Times to 1970 (US Census Bureau, 1975), series X 531 | 1900-1970 | NYSE volume of sales, stocks, millions of shares, annual (round lots, ticker-reported; sources 1900-1909 Board of Governors, *Banking and Monetary Statistics*; 1910-1970 *Commercial and Financial Chronicle*) | www2.census.gov robots: no generic Disallow, no AI agent named (crawl delays for named search engines only); www.census.gov robots 404 | Front matter, quoted: "Except for material specified in source citations as 'copyright,' the tables and text in this volume may be reproduced at will. Appropriate reference to this volume ... would be appreciated." The X 531 source note carries no "copyright" mark (OCR of chapter X checked: the six "copyright" marks in the chapter are on stock-price, bond and other series, not X 517-535) | **open** (US government publication, free, no account). Cite the volume |
| Same volume, series X 517-530 | 1935-1970 | Market value and volume of sales on all registered exchanges and on the NYSE (SEC *Statistical Bulletin*) | as above | as above, no copyright mark | **open**; a numerator for value turnover, not used here |
| World Bank turnover ratio, United States (WDI `CM.MKT.TRNR` 1984-2024; GFDD `GFDD.EM.01` 1975-2019) | 1975-2024 | Value traded / average market capitalisation, %, all US exchanges (WFE source) | `turnover-xc-1`'s cache, read only | CC BY 4.0 (`turnover-xc-1` re-reads the third-party metadata) | open, as ruled there |
| The author's own 1900-2000 turnover (and spread) series | 1900-2000 | Shares traded / shares listed, NYSE | The paper's host and the author's old university page both answer with a bot challenge page (HTTP 403, "Just a moment...", a managed challenge) to a plain script: **Tier 2**, no agent access. Whether a data file is posted at all is unknown | not read; licence silence = private even if obtained | **browser item 1** |
| The exchange's historical fact book (shares listed, volume, turnover rate; the paper's own source) | 1900-2025 | as above, and the years after 2000 | The exchange's site refused scripts in `etf-open-alternatives-1` (robots.txt behind a block page): **Tier 2** | not read | **browser item 2** (terms first; likely restrictive) |

Details of the two Tier-2 hosts are in the private lane file.

- **The gap that fails the source.** No open file found gives the denominator (shares listed or
  market value of listed stocks) before 1975. The 1975 volume has the numerator only. Volume
  without a denominator is not turnover: the number of listed shares grew over the century, and
  share volume also moves with splits and new issues.
- **Open paths not pursued** (a later lane could build an open **value** turnover from 1935):
  value of sales 1935-1970 from X 517-530 above; market value of listed stocks from the SEC's
  *Statistical Bulletin* and annual reports (public domain; sec.gov needs the project contact,
  which exists); the market value of corporate equities in the Board's Z.1 from 1945 (a primary
  source); NYSE shares listed and market value monthly in the Commerce Department's *Survey of
  Current Business* from the 1920s (public domain; the archive host's robots and terms not
  checked). 1971-1974 would need the SEC source. The dose would then be value turnover from 1935,
  not Jones's share turnover from 1900, with a definition break at 1975 (registered exchanges vs
  WFE members) to bridge.
- **OCR quality.** The 1975 volume is a scan without a text layer. The script reads column X 531
  by OCR (two crops of page 40, digits only) and maps rows to years by row order: 71 rows, 71
  values, the OCR year token equals the row-order year on 57 rows. The 14 others are all
  four-digit tokens beginning 18 or 19 (digit confusions such as 3 and 8), with the neighbours'
  tokens in sequence: misread years, not shifted rows. One
  single-year up-and-down spike above 0.7 in log remains (an OCR misread of one digit is the
  likely cause); persistence is also shown with the change winsorised. A card would need a
  checked transcription.
- **Downloads** (2026-12-09, 11 requests, about 12 MB, under
  `<cache>/turnover-us-long-1/2026-12-09/` with a sha256 manifest; never committed): six
  robots.txt requests (two real robots files; two 404 pages, meaning no robots file; one
  rate-limit page from a host that needs the project contact, not used; one reset connection,
  host not used), the Census page of the 1975 volume, chapter X (10.4 MB) and part 1's front
  matter (0.7 MB), and two bot-challenge pages (the Tier-2 test; no retry). Derived OCR text and
  crops under `derived/`.

### As-known dating

- Share volume: ticker-reported daily and summed weekly in the press; the annual total is known
  at the end of the year. Shares listed: the exchange published them monthly. Market value of
  listed stocks: price times shares, known at once; Z.1 appears about ten weeks after the
  quarter. World Bank values: the underlying exchange statistics are near real time; the World
  Bank vintages lag (`turnover-xc-1` measures the lag).
- Timing: dose of year t against the excess return of year t + 2 (R106's, as `turnover-xc`),
  with t + 1 as a shown cell. No vintage issue for exchange counts; Z.1 revisions to equity
  values are small.

## (c) Power: low except for one dose form on a series that is not open

Method as triage-3: P = Phi(IR x sqrt(N_eff) / 1.08 - z), z 3.207 (0.10/149; 3.205 at 148);
one market, so N_eff = rows x (1 - rho) / (1 + rho) with rho the dose's lag-1 acf (rows when
rho <= 0). Rows: outcome years with a dose of t - 2 and five trailing years. **N_eff needed for
0.70: 180 at IR 0.30, 65 at IR 0.50.**

Dose persistence, measured (lag-1 acf):

| Series | Years | log level | one-year change of log | log minus trailing 5-year mean |
|---|---|---:|---:|---:|
| NYSE share volume (X 531; no denominator) | 1900-1970 | +0.82 | -0.25 (-0.14 winsorised at 0.7) | +0.46 (+0.55 winsorised at 1) |
| World Bank US turnover ratio, GFDD | 1975-2019 | +0.89 | +0.01 | +0.63 |
| World Bank US turnover ratio, WDI | 1984-2024 | +0.80 | -0.12 | +0.59 |

Power at IR 0.15 / 0.30 / 0.50 (z 3.207):

| Design | Rows | Level (rho 0.80) | Trailing form (rho 0.46-0.59) | One-year change (rho <= 0) |
|---|---:|---|---|---|
| A: one 1900-2024 share-turnover series (not open) | 119 | 0.003 / 0.014 / 0.063 | 0.007-0.011 / **0.049-0.086** / 0.27-0.45 | 0.045 / **0.43** / 0.97 |
| B early: open share volume 1900-1970 (no denominator) | 66 | 0.002 / 0.007 / 0.025 | 0.004-0.006 / 0.020-0.033 / 0.10-0.18 | 0.019 / 0.17 / 0.71 |
| B late: open WB ratio 1975-2024 | 44 | - | 0.003-0.004 / 0.012-0.018 / 0.05-0.09 | 0.011 / 0.086 / 0.45 |
| C: unseen years only (dose 2001-2023) | 23 | - | 0.002-0.003 / 0.006-0.008 / 0.02-0.03 | 0.006 / **0.030** / 0.16 |
| D: the paper's seen years (dose 1900-2000) | 96 | - | 0.006-0.009 / 0.035-0.060 / 0.19-0.33 | 0.032 / 0.31 / 0.91 |
| Open value turnover 1935-2024 (not built; rows assumed) | 84 | - | - | 0.027 / 0.25 / 0.85 |

Reading:

- **The paper's own dose is the level** (turnover predicting returns up to three years ahead).
  With acf 0.8-0.9 a 125-year single series has N_eff about 13: power 1% at IR 0.30.
- **Only the one-year change reaches 0.43** at IR 0.30, and only on design A, which needs the
  series that is not open. Switching to the change is a different dose from the paper's (a
  liquidity surprise, not the liquidity level); a card would have to argue the sign for it.
- **Seen and unseen.** 96 of design A's 119 rows are the paper's own sample. The unseen part
  (2001-2025, all in the electronic and high-frequency era, ideas-hunt-4's level break) has 23
  rows: power 3% at IR 0.30 even at rho 0. A pass on A would mostly re-find a published result;
  a fail on C would say nothing.
- Rule (b) (DECISIONS 2026-12-08) does not apply: annual rows are outside its scope (monthly or
  weekly only).

## What would change the verdict

1. Browser item 1 yields the author's annual series, and its conditions of use pass the owner's
   source test (else it stays a private id): design A becomes possible, the one-year change
   form only, with the seen/unseen problem above.
2. A lane builds the open value-turnover series from 1935 (follow-up WIDER below): about 84 rows,
   0.25 at IR 0.30 on the change form, below the 0.70 target.

Neither reaches 0.70 at IR 0.30. The better use of this mechanism is `turnover-xc`'s panel.

## Browser and hand items for the CoS

| Item | Host status | Why |
|---|---|---|
| 1. The paper's PDF: does an appendix tabulate annual turnover 1900-2000? And the host's copyright / fair-use page | Tier 2 (bot challenge); details in the private lane file | the only source of the paper's dose |
| 2. The exchange's historical fact book tables (shares listed, volume, 1900-2025) and its terms | Tier 2 (as `etf-open-alternatives-1`) | the denominator and the years after 2000 |

Low value unless the lead wants design A; not urgent.

## Follow-ups

- WIDER (low value): open value turnover 1935-2024 from the 1975 volume (X 517-530), the SEC
  bulletins (contact from the project file), Z.1 and the World Bank ratio; check the *Survey of
  Current Business* archive host's robots and terms first.
- DEEPER: none; the mechanism's power lies in `turnover-xc`'s panel.

## Inputs read

`research/ideas-hunt-4.md` (ranks 3-4), `research/demography-xc-1.md` (step-1 form),
`docs/DECISIONS.md` (rule (b) scope), `research/gate-null.md` (counts), `turnover-xc-1`'s
step-1 script (readers and power formula, to stay comparable; its World Bank cache read for the
US rows' years and persistence only). Web: two searches (the paper's data; the 1975 volume's
series), one on Statistical Abstract copyright notes (its prefaces say private-source tables
may be marked copyright, permission from the holder; its exchange tables were not checked table
by table, so not used), one on the 1943 *Banking and Monetary Statistics* tables.
