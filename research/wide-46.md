# Wide 46: W75 `rule-intensity` (bursts of final federal rules as a regulatory-risk premium on the US market)

Research run wide-46, 2026-12-03 (WIDER lane, from about 03:00 UTC). Branch `wide-46` (from
`main` ecd019d), PR #314 into `main`. Research only: fake money, keyless Federal Register API
data (38 KB in the local cache `wide-46/fedreg/2026-12-03/`, nothing raw in git), no change to
the gym, the daily runner or the live strategies.

Card [`cards/wide-46.md`](cards/wide-46.md) pushed before any number (d3c44e1, committed
2026-12-03 03:12:42 UTC; the card's own "about 03:15 UTC" is a slip, git's time stands). Code
`research/lib/wide46.py` and five offline tests `tests/test_wide46.py` pushed before the first
run (aeef2fd).

Card corrections (the card stays frozen; read it with these):
- Its coverage line on the `significant` flag is garbled ("1 in 96 (1995) to 486 (2016) a
  year, 0 on 332-1,644"). It should read: RULE documents with `significant` = 1 numbered 96
  (1995) to 486 (2016) a year; with `significant` = 0, 332 (1995) to 1,644 (1998); the rest
  have the flag null.
- Its "No earlier gate uses regulatory output" overstates the case: W27 `congress-workload`
  defined its own dose as how much law moves through the floor, "taxes, spending, regulation",
  so regulation was already in W27's channel. See the count below.
- Its pick table left out `news-novelty` (wide-23 C5, score 4 with Not killed 0), which wide-44's
  table had listed: set aside because the narrative-news channel died in W34 on the same corpus
  and years.
- Why the market and not sectors: wide-15's X9 named sector funds (XLF, XLV, XLE). The card
  gated the aggregate count on the market in the house single-series form (W45 / W61 / W72), the
  only design that needs no agency-to-industry mapping (a mapping would add choices before any
  count is read) and that the cached French data cover from 1926. The sector cross-section is
  untested and stays open (follow-up below).

## Dry run (before the real run; no b or t)

- Counts 1995-01 .. 2026-11 (383 months, contiguous); significant-flag counts 1996-01 .. 2026-11.
- Dose 1996-03 .. 2026-11 (369, contiguous); **gate rows 249 (2004-10 .. 2025-06)**; all 40
  shifts defined.
- D: mean -0.017, SD 0.117 (gate rows -0.019, 0.109); **lag-1 acf 0.718** (below 0.8: the
  surrogates are shown only, not gating); |end - start| / SD 2.29, so the surrogate family is
  IAAFT (phase shown).
- rho_k on the gate rows: between -0.28 and +0.29 (largest k 83-85 -0.27/-0.28, k 93-97
  +0.21..+0.29; k 25-33 within +-0.07).
- **Era lines** (`gatenull6.regime_flag`, descriptive): cut 2009-01-01: dose +0.09 SD, outcome
  +0.77 SD, r_break +0.012, favours b > 0, **no flag** (dose shift below 0.25 SD; the outcome's
  shift is the 2008 crash in the early rows); cut 2017-01-01: dose -0.21 SD, outcome +0.16 SD,
  favours b < 0, **no flag**.
- Smoothing screen (monthly ln N): 1995-2009 acf1 -0.53, 2010-2025 -0.51: raw (a noisy count).

## Result (one real run, 2026-12-03 03:15 UTC)

| | b, % over 3 months per unit of D | t | rank of t | Rows |
|---|---:|---:|---:|---:|
| **W75 gate** | **-1.16** (-0.14 per SD of 0.117) | **-0.26** | **30 / 41 shifted (gating); 31 / 41 IAAFT (shown, acf1 0.72)** | 249 |

**FAIL on the sign** (predicted b > 0; t -0.26). Phase surrogates (shown): rank 23 of 41.

Nulls: shifted SD 0.91, 5% past |2|, median +0.17 (5/95% -1.49/+1.32; extremes k 95 -2.34,
k 83 +2.43): centred. IAAFT SD 1.25, 12% past |2|; phase SD 1.01, 3%.

Shown cells (not gating), b and t: horizon 1 month -1.89 (t -0.78), 6 months +5.48 (+0.58),
12 months +13.62 (+1.13); no controls +0.22 (+0.04); significant final rules only (not as-known)
-0.98 (-0.62); 2004-10..2014-12 -11.87 (-1.02), 2015-01..2025-06 +2.77 (+0.55); without the
transition-window rows (214 rows) -3.22 (-0.68); without 2019-10..2020-12 -5.10 (-1.15);
twelve-month window D12 +10.04 (+1.03). No cell reaches |t| 1.2; the signs disagree across
horizons, halves and windows. Table: [`results/rule-intensity.md`](results/rule-intensity.md).

Post hoc reading (not a test): the only positive leanings are the slow ones (12-month horizon
t +1.13, 12-month window t +1.03), the reading a slow regulatory-burden premium would give, but
neither was the gate and **no null was computed for these cells** (the gate's shifted null,
5/95% -1.49/+1.32, is for the 3-month cell only; slower cells have wider nulls); with about 20
years of one country's data a slow dose has few independent swings. Not a lead.

## Verdict and count

W75 `rule-intensity` is dead on 2004-2025: a burst of final federal rules (year-on-year growth of
three months of Federal Register RULE documents) is not followed by a higher US market excess
return over the next three months (t -0.26, wrong sign, rank 30 of 41), nor at 1, 6 or 12
months, in either half, without the midnight-rule windows, without the pandemic, or for the
significant-rule subset. One gate row, **counted under W27's mechanism (policy-risk premium; a second dose: executive final rules instead of roll calls)**: the lead's call at review (2026-12-03), reversible by the owner, by the
same standard as W72 under W22. The card argued a new mechanism (binding executive rules already
adopted, not legislative deliberation), but W27 defined its own dose as law moving through the
floor, "taxes, spending, regulation", so the card's "no earlier gate uses regulatory output" is
overstated (the card stays frozen; see the corrections above). Count on `main` after W73
(#311): **127 mechanisms, 29 tested by a strategy, none passed; 73 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; family bar p < 0.10 / 127 = 0.00079**. (The first version of this record wrote 128 mechanisms and 69 gates for `main`
after W71 alone, with W72-W74 then in review.)

Limits, said plainly: one country, about 21 years of rows (the API is complete only from 1995),
power 1 at best; the dose counts every RULE document, most of them routine (safety directives,
local designations), so it measures the volume of rule-making, not its cost; the
significant-flag cell is not as-known and covers a minority of rules; no replication sample
exists. A cost-weighted dose (pages, or OIRA's economically significant rules) is a different
dose and was not tried.

**Do not redo:** aggregate Federal Register final-rule counts (3- or 12-month year-on-year
growth, all or significant-flagged rules) as a US market premium dose at 1-12 months.

## Follow-ups (not run)

- WIDER: the cross-section the idea first named (wide-15: "sector funds"): agency-level final
  rules mapped to the industries they regulate (SEC/Fed/FDIC/OCC/CFPB to finance, FDA/CMS to
  health, FCC to telecom, FERC/NRC to utilities), industry return minus the market, month
  effects absorbing the aggregate channel; Kenneth French industry portfolios (keyless). Counted
  under W27's mechanism (as W75); the agency mapping must be fixed on the card before any count is read.
- DEEPER (data): a longer dose from the Federal Register's annual page counts (1936 on, a
  published statistics table) against JST/Shiller annual US returns, as a pre-1995 replication
  sample for any future pass of this family (annual, so a different design; low power).

## Data and files

Federal Register API (US government, public domain), `/api/v1/documents/facets/monthly`, fetched
2026-12-03 03:11 UTC with curl's default user agent, 2-3 s apart, robots.txt read first (it
disallows only site search and account paths); cache `wide-46/fedreg/2026-12-03/` (38 KB):
`rule_monthly.json` (sha256 2de3e44a...), `rule_sig1_monthly.json` (8af01e73...). Four earlier
probes (one notice-day structure probe; yearly facets for all, significant = 1 and = 0 RULE
documents; monthly RULE counts to 1996-03) were coverage checks, disclosed on the card, not
cached. Ken French factors (monthly and daily, cached 2026-11-12). Code `research/lib/wide46.py`,
tests `tests/test_wide46.py`, result `results/rule-intensity.md`, tries rows 2026-12-03 03:13
(note), 03:15 (screen) and 03:45 (count note after review).
