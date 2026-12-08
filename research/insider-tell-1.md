# insider-tell-1: aggregate net buying by US corporate insiders does not forecast the US market's next month (W107 `insider-tell`: t +0.86 with the predicted sign, rank 17 of 41 earlier-dose calendars, 14 of 41 phase surrogates; dead)

Lane `insider-tell-1` (WIDER, desktop lead 2026-12-07; wide-56's M5, score 4, unparked
2026-12-07 once the project contact was in the private folder), 2026-12-08 (UTC, about
00:40-01:00). Branch `insider-tell-1` (from `main` 1cfb647), PR #412 into `main`. Research only:
fake money, public data, no change to the gym, the daily runner or the live strategies. Train
only: no filing after 2025-08-31 read, French data to 2025-10.

**Data.** SEC insider transactions data sets (Forms 3/4/5, structured from the XML filings),
quarterly zips 2006q1 .. 2025q3, **79 files, 888 MB** (888,221,094 bytes), downloaded 2026-12-08
to `<cache>/sec/insider-tell-1/2026-12-08/` by `research/lib/insidertell1_fetch.py` (manifest:
path, URL, size, SHA-256). Source: U.S. Securities and Exchange Commission ("public information
and may be copied or further distributed", citation asked; raw files not committed). Cached French
factors (`snaps.FRENCH_PIN`). **No Yahoo file and no request to any Yahoo host.**

**Access.** `www.sec.gov/robots.txt` read first (one `User-agent: *` group, no crawl delay, the
data set path not disallowed); SEC's "Accessing EDGAR Data", developer and privacy pages read
and quoted on the card (at most 10 requests per second; a declared User-Agent with a contact; no
"unclassified" bots; efficient scripting). Bulk zips only (79 requests), at most one every 2
seconds, cached files skipped. The User-Agent carried the **project contact read only from
`<private_dir>/contact.toml`** (key `contact_email`; `docs/DECISIONS.md` 2026-12-07); the value
was never printed, logged or stored (the fetch log and the cache manifest were checked: no
address), and `tests/test_insidertell1_fetch.py` checks with a dummy contact that it reaches only
the request header, never stdout, stderr, logging or the cache, and that a missing file or key
fails with a message naming them.

- Card [`cards/insider-tell-1.md`](cards/insider-tell-1.md), pushed before any download or number
  (90bd574, 00:45:41 UTC). Before the card only SEC's pages, robots.txt and the readme (field
  names) were read.
- Code `research/lib/insidertell1.py` (wide-28's monthly design through `wide55.Gate` /
  `run_gate`, as W97-W102), offline tests `tests/test_insidertell1.py` (5) and
  `tests/test_insidertell1_fetch.py` (8), pushed before the dry run.
- Output [`results/insider-tell.md`](results/insider-tell.md) (dry run
  [`results/insider-tell-1-dry.md`](results/insider-tell-1-dry.md), pushed b60f7d7 before the
  real run). One dry run, one real run; no code changed between them. Only statistics were
  printed: no filing, issuer or person.

**Count carried in** (`gate-null.md` on `main` at launch: 137 mechanisms, 100 gates; on `main`
at the merge, after wide-62's W103 and W104 (#394), R99 (#405), W106 / R106 (#411) and
bsv-bar-1's BAB (#416), recounted): **139 mechanisms, 30 tested by a strategy, none passed; 105
gates, six kill-only passes (W32, W36, W45, W53, W73, W99), all six killed by their replications;
bar 0.10 / 139 = 0.00072.**

## The gate (as frozen on the card)

- **Dose.** Original Form 4 filings (DOCUMENT_TYPE `4`; 4/A and Form 5 excluded), dated by
  **filing date**; P = filings with at least one Table I row coded P (open-market or private
  purchase), S = with at least one row coded S (sale). D(m) = (sum P - sum S) / (sum P + sum S)
  over filing months m-2 .. m (Lakonishok and Lee's net purchase ratio).
- **Design.** Row m enters at the end of m+1 (filings through m); outcome French Mkt-RF of m+2;
  controls c12, c1, rv; NW 2; rows 2010-07 .. 2025-08 (182). Earlier-dose calendars k = 13 .. 52
  months (the data start in 2006; the protocol's k = 25 .. 103 is cell 8). Surrogates by end gap.
  Predicted b > 0 (Seyhun 1988, 1992; Lakonishok and Lee 2001 `[memory]`).

## Dry run (pushed before the real run)

3,785,060 original Form 4 filings filed 2006-01 .. 2025-08 (236 filing months, none missing; 0
malformed lines). Dose 2006-03 .. 2025-08, 234 months, SD 0.18; on the gate rows mean -0.40, SD
0.14 (sales filings outnumber purchase filings throughout). acf1 0.910 (gating); end gap 0.02:
**phase** surrogates gate. corr(D, c12) -0.57, corr(D, rv) +0.51: insiders buy after falls and in
turbulent months, as the card expected. rho_k from -0.18 to +0.28. Regime line at 2018-02: no
flag. Smoothing screen: mild.

## Result

| Statistic | Value |
|---|---|
| b (per unit of the ratio; per SD 0.139) | +2.35 % (+0.33 % per SD) |
| NW t (2 lags), n | **+0.86**, 182 |
| rank among 41 earlier-dose calendars (most positive = 1) | **17** (median -0.18, SD 2.01, 5-95% -1.89 .. +4.81) |
| rank among 41 phase surrogates (gating) | **14** (median +0.09, SD 1.17) |
| rank among 41 IAAFT surrogates (shown) | 9 |
| verdict | **FAIL** |

Shown cells (not gating): 12-month horizon t +0.75; value-weighted ratio **-2.45** (the wrong
sign); one filing month +1.37; minus its trailing 24 months -1.51 (the wrong sign); no controls
+1.82; all dose rows 2006-03 .. 2025-08 (the 2008-2009 burst in sample) **+0.02**; without
2020-02 .. 2020-06 +1.19; the protocol's k 25..103 family on rows 2014-10 .. (131): t +0.45,
rank 16 of 41.

## Reading

- The sign is the predicted one but the t is small and unremarkable in both nulls. Nothing is
  near a pass.
- **The shifted null is wide** (SD 2.01; calendars k 15 .. 17 give t +4.8 .. +5.4). Read
  descriptively, not tested: the dose is a slow, contrarian state (corr with c12 -0.57), and
  shifted copies of it land on 2010-2012's recovery months. With 182 rows and about 15 years, the
  design could only have passed with a t near +5; the gate had little power, as wide-56 noted
  (score 4 with a 0 for sample).
- The cells do not rescue it: the in-sample burst years (cell 6) give t +0.02; the dollar-weighted
  ratio and the detrended ratio have the other sign. The no-controls t (+1.82) is above the gate
  t, consistent with part of any raw association being insiders' contrarian timing that the
  market's own past return already carries (Jiang and Zaman's reading `[memory]`), not a
  separate signal. Post hoc remarks, not tests.
- Scope: the data sets start in 2006, after the published samples (Seyhun's and Lakonishok
  and Lee's end in the 1990s `[memory]`); this is an out-of-sample read of a published effect, and it is
  absent at the one-month horizon in 2010-2025.

## Counting (lead's call)

The card proposed W107 as a new mechanism (reviewer option: W46 `ipo-heat`'s mechanism, insiders'
market timing through issuance). **Lead's call after review (Desktop lead 2026-12-07, reversible
by the owner): W107 counted as a new mechanism** (insiders' private information on corporate cash
flows, read from their own-money trades; distinct from W46's issuance timing): +1 mechanism, +1
gate. Recounted on the merged head (main after #405 R99, #411 W106 / R106 and #416 bsv-bar-1;
#410 W105 not merged): **140 mechanisms, 30 tested by a strategy, none passed; 106 gates, six
kill-only passes, all killed by their replications; bar 0.10 / 140 = 0.00071.** If #410 merges
first, the one merging later recounts.

## Follow-ups

- None proposed as a gate. A wider-horizon or firm-level design (Lakonishok and Lee's 6- or
  12-month aggregate ratio, or officer/director-only filings) would be a redo after the number
  (card's "do not redo") unless carded by a different lane on a different question.
- The cached SEC data sets (888 MB) can serve a non-market question (e.g. 10b5-1 sales after the
  2023 rule, flagged in the 2023-2025 files) without a new download; not pinned in `snaps.py`
  (no other lane reads it yet).

## Do not redo

W107 with other windows, counting rules (rows, dollars, owner types), forms (4/A, 5), horizons,
scalings, delays, calendars or rows; the shown cells are shown, not gates.
