# Wide 58: two non-price state variables, screened on data and look-ahead before any number; both gated, both dead (W95 `vault-flow`: the official sector's past year of gold buying, in ounces, does not forecast gold's next-month return, t -1.05, the wrong sign; W96 `wage-cover`: the share of consumption paid by wages does not forecast the US market's next-month excess return, t -0.00)

Lane `wide-58` (WIDER, desktop lead), 2026-12-07 (UTC, about 19:02-19:20). Branch `wide-58`
(from `main` cc4c187), PR #381 into `main`. Research only: fake money, keyless public data, no
change to the gym, the daily runner or the live strategies. Train only: nothing after
2025-10-31 read. **Downloads 5.6 MB** to `<cache>/wide-58/` (not committed): publisher B International
Liquidity `RGV_REVS` World and countries-only (1.1 MB each) and the IL structure (3.4 MB) from
publisher B's API host (keyless SDMX; its robots.txt answers 502, its data host's robots.txt 404, so no
published rule; one request per file); P8 graph CSVs `BEA A576RC`, `BEA DPCERC monthly`, `PRS85006173` (35 KB;
robots.txt allows, crawl delay kept). Cached: datahub monthly gold, French factors, Yahoo GLD
(**no request to any Yahoo host**).

- Card [`cards/wide-58.md`](cards/wide-58.md), pushed before any number (7be0204, 19:09:29
  UTC; time stamp fixed in 6895692, before any number). Disclosures on the card: a header check
  printed the 1950-12 world gold level (one number, 26 years before the first gate row) and a
  file-head check printed the 1833-01 gold price; no other value was seen before the card.
- Code `research/lib/wide58.py` (W90's gold design and wide-28's monthly design through
  `wide55.Gate` / `run_gate`), offline tests `tests/test_wide58.py` (5).
- Output [`results/vault-flow.md`](results/vault-flow.md),
  [`results/wage-cover.md`](results/wage-cover.md) (dry run
  [`results/wide-58-dry.md`](results/wide-58-dry.md), pushed 49379b7 before the real run). One
  dry run, one real run; no code changed between them (lint and format only before the dry-run
  commit).

**Count carried in** (`gate-null.md` on `main` at launch, recounted): **133 mechanisms, 29
tested by a strategy, none passed; 92 gates, five kill-only passes (W32, W36, W45, W53, W73),
each killed by its replication; bar 0.10 / 133 = 0.00075.**

## Step 1. Screen on data and look-ahead (before any number)

| # | Candidate | Data | Look-ahead | Decision |
|---|---|---|---|---|
| S1 | `vault-flow` (wide-56's M4) | publisher B gold gold volume, World, monthly 1957-01 .. 2026-10, keyless | revised series (IL vintages only from 2026-01); about two months' release lag | **W95** |
| S2 | `wage-cover` (plant physiology's source-sink ratio x the labour-share premium) | P8 wages / PCE, monthly 1959- | revised NIPA; four weeks' release lag | **W96** |
| S3 | wide-48's `goodwin-cycle` | P8 labour share | as S2 | not gated (S2's state in phase form); W96's cell 4 |
| S4 | wide-20's `strike-idleness` | BLS refuses scripts | - | parked: data |
| S5 | wide-56's `insider-tell` | SEC asks for a contact e-mail in the User-Agent | - | excluded by the lane rules |
| S6 | official FX reserve accumulation to TLT | publisher B gold | as S1 | killed in other words (W23) |

## Step 2. W95 `vault-flow`

Gold's next-month return ln(G(m+2) / G(m+1)) (datahub monthly average, W90's outcome) on D(m) =
ln(H(m-3) / H(m-15)), H the world official gold holdings in fine troy ounces (publisher B gold `RGV_REVS`,
G001); controls c1, c12, v12; NW 2; 608 month-end rows 1975-01 .. 2025-08; predicted b > 0.

- Dry run: D 1958-04 .. 2025-08 (809 months), acf1 0.968, end gap 0.78, so phase surrogates
  gate (IAAFT shown); rho_k +0.08 .. +0.56; corr(D, c12) -0.12; regime line at the mid-sample
  cut 2000-01-01 **FLAG (easy side)**, at the 2009 cut no flag; smoothing screen raw.
- **Gate: b -0.173 per unit of D (-0.0019 log points a month per SD 0.0109), NW t -1.05; rank of
  t 36 of 41 earlier-dose calendars (k 25..103 months; shifted median +0.22, SD 1.22, 5-95%
  -1.60 .. +2.44) and 29 of 41 phase surrogates (gating; IAAFT 35 shown). FAIL on the sign, the
  t and both ranks.**
- Shown cells, all negative: 3 months t -0.99; no controls -1.15; countries only (GX010) -1.14;
  3-month change -0.92; 1975-1999 -0.81, 2000-2025 -1.61; GLD 2005-2025 -0.92; one month less
  delay -0.87. The regime flag favoured b > 0 and the estimate still has the other sign.
- The shifted null is wide (SD 1.22) and has a run of t +1.96 .. +2.69 at k 77..89 months:
  a 6-7-year-old official flow lines up with gold's long swings (the 2000s rise after the
  1990s sales). Read as the slow-dose width the shifted null exists to show, not as a lead.

## Step 3. W96 `wage-cover`

French Mkt-RF of month m+2 (row m enters at the end of m+1) on D(m) = ln s(m-1) minus its mean
over m-120 .. m-1, s = wage and salary disbursements (BEA A576RC) over BEA DPCERC monthly; controls c12, c1, rv;
NW 2; 577 rows 1977-08 .. 2025-08; predicted b > 0.

- Dry run: D 1969-01 .. 2025-08 (680 months), acf1 0.960, end gap 2.02, so IAAFT surrogates gate
  (phase shown); rho_k -0.22 .. +0.55; corr(D, c12) +0.03, corr(D, rv) +0.24; regime line at the
  mid-sample cut 2001-08-01 no flag, at the 2009 cut FLAG (easy side, shown); smoothing screen
  raw.
- **Gate: b -0.013 % per unit of D (-0.0003 % a month per SD 0.0264), NW t -0.00; rank of t 20 of
  41 earlier-dose calendars (shifted median -0.20, SD 0.75) and 24 of 41 IAAFT surrogates
  (gating; phase 17 shown). FAIL on the t and both ranks.**
- Shown cells: 12 months t +0.26; level ln s -0.57; no controls +0.31; BLS labour share
  (40-quarter detrend) -0.61; 1977-2001 -1.57, 2001-2025 +0.94; without 2008-09 .. 2009-06
  +0.07; 60-month detrend +0.03; 12-month change +0.87. No cell reaches abs t 1.6; the halves
  have opposite signs.

## Verdicts

- **W95 `vault-flow`: dead.** Official gold buying, as known, carries no forecast of gold's next
  month in 1975-2025; every cell points the other way, weakly.
- **W96 `wage-cover`: dead.** The wage share of consumption (and the BLS labour share) carries no
  forecast of the US market's next month or year in 1977-2025.
- Neither was replicated (none fixed: no independent sample). Both are kill-only gates; with
  both failing, nothing changes in the book.

## Limits

- **Revised data, not as known.** Both doses use today's vintages. The publisher B gold series is revised
  as late reporters fill in and as reveals are booked (IL vintages exist only from 2026-01), so
  the World total for month m-3 may hold amounts not yet published at the decision; P8's
  BEA A576RC and BEA DPCERC monthly are revised NIPA (annual and comprehensive revisions). A revision is unlikely
  to turn W96's t -0.00 or W95's wrong-sign t -1.05 into a pass, but neither gate is as-known.
  A P8 vintage rerun of W96 is a follow-up below; no publisher B vintage history exists to rerun W95.
- **W95's three-month delay** covers publisher B's usual release lag of about two months for the large
  reporters `[memory]`; whether it covers every country in the World aggregate at every date
  since 1975 was not checked (late reporters and publisher B's own estimates for non-reporters are
  not dated in the file). Shown cell 7 (one month less delay) has the same sign.
- No replication sample for either (see the card).

## Counting

- Card's proposal: W95 under W23's mechanism (reviewer option new); W96 new (reviewer option
  W38's).
- **Lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W95 counted
  under W23's mechanism** (`custody-selling`: official reserve managers' flow pressure on a
  reserve asset; W89 went there too): +1 gate, no mechanism. **W96 counted as a new mechanism**
  (the labour-share / operating-leverage premium): +1 mechanism, +1 gate.
- On `main` after W93 (wide-57, #370): 133 mechanisms, 92 gates. After this lane: **134
  mechanisms, 29 tested by a strategy, none passed; 94 gates (main's 92 plus W95 and W96), five
  kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; bar 0.10 / 134 =
  0.00075.**

## Follow-ups (not done here)

- WIDER: an as-known W96 with P8 vintages of BEA A576RC and BEA DPCERC monthly (the vintage caveat is the gate's
  weakest point, though a revision is unlikely to turn t -0.00 into t 2). A labour-share panel
  (publisher A unit labour cost shares against French country returns) only if a lead appears; none did.
- DEEPER: none. Both doses are spent: do not redo with other windows, aggregates, delays or
  detrending lengths.

## Custody note (2026-12-09, lane custody-notes-1)

W95's three publisher B (P13) files were fetched by script on 2026-12-07, one keyless request per
file, the day before the ruling of 2026-12-08 that publisher B data is hand-download only. They had
no line in the cache root's sha256 manifest. CoS ruling 2026-12-09: keep them in use; no script
requests that host again. Lines now appended to `<cache root>/manifest.jsonl` (same fields as the
cache's other late lines: `fetched_at` = the mtime of the lane's scratch original, the real fetch
time; `url` null; `method` "script, before the hand-only ruling of 8 Dec"; hashes only, no row
read; the cache copies are byte-identical to the scratch originals):

| File (cache folder `wide-58/`, P13 registry key) | Fetched (UTC) | Bytes | sha256 |
|---|---|---:|---|
| world holdings `rgv-G001.csv` (`gold_world`) | 2026-12-07 19:04:16 | 1,147,989 | `58efe5977b2cd1a6c5c8ca85b9d649a328c296bcdb1507aa3811521e4c0515c0` |
| countries-only holdings `rgv-GX010.csv` (`gold_countries`) | 2026-12-07 19:04:14 | 1,148,825 | `2485bf98c02949630a4e2c70a5bf313af102b3fcb17c3cb57243cb5b36950dfb` |
| dataflow structure `il-flow.xml` | 2026-12-07 19:03:56 | 3,407,259 | `17e9a717d8d6a43f11404f06d932f17cf0663df8290676fa69789b7f778f7d6e` |

No fetch function for that host exists in the repo (the 2026-12-07 requests were one-off lane
commands; `wide58.py` only reads the cached files through the private registry), so there was
nothing to make refuse and no test was added. Any future publisher B file comes by hand download.
No tries row: no configuration was run. W95's result and the counts are unchanged.
