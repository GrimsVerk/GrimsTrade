# house-value-1: W56 `house-value` fails across 18 markets (t -2.24, ranks 11 and 4 of 41)

Research run house-value-1, 2026-12-02 (WIDER lane, from about 16:26 UTC). Branch
`house-value-1` (from `main` 7257598; `origin/house-price-1` merged in for `houseprice1`, then
`main` after #261), PR #265 into `main`. Research only: fake money, keyless public data, no
change to the gym, the daily runner or the live strategies. Train only: no return after 2025-10
and no data release dated after 2025-11-30 is used.

Task (run lead): house-price-1 (W55, #261) gated house-price *growth* and failed. The untried
variant is a housing valuation *level*: a price-to-rent or price-to-income gap to a one-sided
trend (Borio and Lowe 2002). First establish keyless quarterly data with vintages for at least
12 of the 21 markets; if none, a data-blocked card and stop.

**Outcome: data exist (Dallas Fed International House Price Database, 59 quarterly releases
2011Q2-2025Q4, 18 of the 21 markets). W56 fails its gate. b -0.084% over twelve months per pp
of D (-1.04% per SD of D; SD 12.4 pp), DK t -2.24, 2,615 market-quarters; -t rank 11 of 41
earlier-dose calendars and 4 of 41 IAAFT surrogates. Dead; R56 not run.** The t clears -2 but
neither rank does, and the level adds nothing to W55's growth: with W55's dose in the same
regression the price-to-income slope is -0.003 (t -0.06) while growth keeps t -1.96. The
as-known rows (2013Q4-2024Q3) have the wrong sign (t +0.97).

## Data search (the first question of the task)

- **FRED/ALFRED**: robots.txt of both read 2026-12-02 16:26 UTC (crawl delays 1 s and 2 s;
  `/searchresults` and `/search` disallowed, so FRED's search was not used). The tag page
  `tags/series?t=price-to-rent` does not exist (falls back to popular series); `source?soid=14`
  is not publisher A. **No publisher A price-to-rent or price-to-income series was found on FRED/ALFRED** by
  the allowed pages; FRED's BIS property-price series (W55) carry neither rent nor income. The
  publisher A API was not tried (Cloudflare challenge for scripts, next-steps 9a).
- **Dallas Fed International House Price Database (IHPD)** (Mack and Martinez-Garcia 2011,
  Dallas Fed Globalization WP 99): `www.dallasfed.org/robots.txt` read 16:27 UTC (disallows
  `/api/`, `/Search`, `/forms/`; no crawl delay; 2 s kept). The page
  `research/international/houseprice` links one xlsx per quarterly release (sheets HPI, RHPI,
  PDI, RPDI; 1975Q1 onward), archived from **hp1102 (data to 2011Q2) to hp2504 (data to
  2025Q4)**; the page also lists 2026 releases: the two requested (hp2603, hp2604) answered 404
  on 2026-12-02 (hp2601, hp2602 were not requested). Releases dated after the train cut
  (2025-11-30: hp2503 and hp2504) are never used. The
  release label is the last data quarter. Countries: 19 in 2011, 26 in 2025; of W53/W55's 21
  markets all but **AT, HK, SG** (18 >= 12, so the lane went on).
- **Release dates**: not on the page; each file's `docProps/core.xml` modified date was used
  (the card's rule). From hp1303 on, files are dated 3-4 months after their label quarter
  (e.g. hp1402, data to 2014Q2, dated 2014-10-03); hp1102 .. hp1302 all carry 2013-11-21 (the
  archive's upload), and hp2402 / hp2403 2025-01-11 (a repost). So the first as-known release is
  hp1302 at **d = 2013Q4**; the vintage lag d - L is 2 quarters in 846 market-quarters and 3 in
  18 (2024Q4, when the repost pushed hp2402 out).
- Requests: 1 IHPD page; 62 xlsx requests (59 releases answered 200; hp2603 and hp2604, the latter
  under two path spellings, answered 404), 2 s apart, curl's default User-Agent. Raw files
  in the local cache under `house-value-1/raw/` (26 MB); only statistics are committed. Before
  the card only sheet names, headers and per-country first/last quarters with counts were
  printed.
- Reused (not re-downloaded): French international and US factor returns (data-long-4 / french
  caches), hh-credit-1's and house-price-1's ALFRED vintages for the control cells.

## Card, rule and design

Card [`cards/house-value-1.md`](cards/house-value-1.md), pushed before any value or return was
read (6aa2558, 16:29 UTC; a timestamp fix followed). Code `lib/houseval1.py`, reusing
`hhcredit1`, `hhcredit1_r53`, `corpcredit1`, `houseprice1` and `datawide2.read_xlsx_rows` by
import (none edited); pushed before the first run (fd941a6, 16:32 UTC). Tests
`tests/test_houseval1.py` (5, offline). Results [`results/house-value.md`](results/house-value.md).

- **Dose.** R = HPI / PDI (nominal both); g(i, d) = 100 [ln R(i, L) - mean of ln R(i, L-39 ..
  L)], the gap to the trailing ten-year mean, all from the release known at d (label <= d - 2
  and modified date <= the last day of d); before 2013Q4 hp1102 with L = d - 3 (not as-known).
  hp1102 ends 2011Q2, so that fallback runs out at d = 2012Q1: **decision quarters 2012Q2 ..
  2013Q3 have no dose** (6 quarters x 18 markets = 108 rows missing; the card did not foresee
  the gap, and the rule was kept). D = g minus the cross-market mean at d.
- **Outcome, controls, statistic, nulls**: W53's (French USD relative log returns over the
  twelve months after d, relative to the other 17 gate markets; own 12/36-month relative
  returns; market dummies; DK by quarter, 6 lags; 40 earlier-dose calendars k = 13..52 quarters
  and 40 IAAFT surrogates per market, seed 5656; pass needs b < 0, t <= -2 and -t among the 2
  highest of 41 in both). Rows d 1985Q3 .. 2024Q3 (the ten-year window needs 1975Q1 + 39 + 3).
- **Replication R56 (fixed, not run)**: JST R6 price-to-rent (-ln `housing_rent_yd`) gap to its
  trailing ten-year mean, R53's design, seed 5657.

### Dry run (counts only, 16:32 UTC)

2,615 market-quarters, d 1985Q3 .. 2024Q3 (outcomes 1985-10 .. 2025-09); 792 as-known, 1,823 from
the lagged hp1102 (d up to 2012Q1; none for 2012Q2 .. 2013Q3, 108 market-quarters). 14 markets have rows from 1985Q3; DK from 1991Q4, FI and NZ from 1990Q4, IE
from 1993Q4 (their French returns start later). SD of D 12.36 pp; pooled acf lag 1 +0.970, lag
4 +0.841; **corr with W55's dose +0.72** on 1,964 common rows (my guess was +0.5 to +0.7).

## What came out (one real run, 16:32 UTC, after the 16:32:20 code push)

| Cell (% over twelve months per pp of D; DK by quarter, 6 lags, unless named) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.084** | **-2.24** | **2,615** |
| With W55's growth dose as a control: value D | -0.003 | -0.06 | 1,964 |
| same regression: W55 growth D | -0.109 | -1.96 | 1,964 |
| With W53's household dose as a control: value D | -0.074 | -1.60 | 2,417 |
| same regression: household D | -0.133 | -1.39 | 2,417 |
| One-sided HP gap (lambda 400,000) | -0.032 | -0.69 | 2,615 |
| Real house price (RHPI) gap, no income | -0.065 | -2.02 | 2,616 |
| As-known rows only (d 2013Q4-2024Q3) | +0.090 | +0.97 | 792 |
| Latest release dated by the cut (hp2502), L = d - 2 | -0.122 | -3.92 | 2,726 |
| Without rows whose outcome overlaps 2008-2010 (d 2007Q1-2010Q3) | -0.075 | -1.87 | 2,345 |
| d 1985Q3-2000Q4 | -0.123 | -2.07 | 1,016 |
| d 2001Q1-2024Q3 | -0.068 | -1.37 | 1,599 |
| Local-currency returns | -0.042 | -1.24 | 2,615 |
| USD excess over the US bill (not relative) | -0.095 | -2.67 | 2,615 |
| No controls | -0.087 | -2.28 | 2,615 |
| No market dummies | -0.045 | -1.08 | 2,615 |
| Fama-MacBeth (quarterly slope, NW 4; n = 151 quarters) | -0.037 | -0.96 | - |

Review fix (2026-12-02): the card named hp2504 for the latest-release cell, but hp2504 is dated
2026-04-10, past the 2025-11-30 train cut; the cell now uses the newest release dated on or
before the cut (hp2502, 2025-10-10; computed from the file dates) and was re-run at 16:51 UTC
(t -3.92 against -3.89 with hp2504; the gate and every other cell are unchanged; conclusion
unchanged).

- **The nulls.** Earlier-dose calendars: **off-centre toward the predicted sign** (SD 0.77, 28%
  past 2, 5/50/95% -2.54 / -1.21 / -0.05, extremes -2.60 / +0.06): every shift but k 51-52 gives
  a negative t, and k 32-42 (8-10 years earlier) all lie at or below -2.18; ten (k 32-41) are below
  the true -2.24 (rank 11; k 32's t ties the true t at two decimals and is below it unrounded). The true t is -1.33 shifted SDs from the shifted median. IAAFT
  surrogates: wide (SD 1.53, 20% past 2, median -0.01, extremes -2.53 / +4.05); three below the
  true t, rank 4; -1.45 surrogate SDs from the median.
- **The deep shifted lean is not an echo (size bound).** At k 32-42 rho_k = corr(D(i, d),
  D(i, d - k)) is -0.02 to -0.06, so an echo of the true slope would be about rho_k x b =
  +0.002 to +0.005 per pp, of the *opposite* sign and tiny; the shifted slopes at k 33-40 are -0.13
  to -0.14, larger than the true -0.084. A valuation gap 8-10 years old lines up with low
  relative returns better than today's gap does. At k 13-22 (rho_k +0.55 to +0.21) the bound
  is rho_k x b = -0.046 to -0.018 against observed -0.041 to -0.061: the short shifts are
  partly echoes. (Post hoc, not carded: corr(t_k, rho_k) +0.34.) This is the off-centre
  pattern of slow panel doses that gate-null-5 called ordinary; the rank rule did its job.
- **It is W55's growth, not a level effect.** With both doses in one regression the value slope
  vanishes (-0.003, t -0.06) and growth keeps its slope (-0.109, t -1.96 on these rows). With
  W53's household dose the value slope shrinks a little (-0.074, t -1.60).
- **Fragile to the trend choice and to dating.** The one-sided HP gap (the Basel convention)
  gives t -0.69; the as-known rows have the wrong sign (t +0.97 on 792 rows); the latest release
  with full revised histories (hp2502, the newest dated by the cut) gives t -3.92, the strongest cell, but it is not as-known: today's
  IHPD back-revises and re-bases its series (the release notes list several country revisions
  since 2017), so that cell carries hindsight. Equal-weighted quarterly cross-sections
  (Fama-MacBeth t -0.96), local-currency returns (t -1.24) and no market dummies (t -1.08) are
  all weaker; the USD excess (t -2.67) is stronger, as for W55 (part dollar and global market).
- **Where it is**: the first half (1985-2000, t -2.07), from the lagged first release; not
  2008-2010 (dropping it leaves t -1.87).

My guess (b negative, t between -2.0 and +0.5, middle ranks; pass 7%) was right on sign and
outcome, a little low on |t| (-2.24); the ranks were 11 and 4. "The W55-control cell keeps most
of it only if the level carries its own information": it kept none.

## What this says

- **A housing valuation level (price-to-income gap) does not predict a country's relative
  equity return** at the gate's bar in 18 markets 1985-2024. The pooled t passes -2 but ranks
  11th of 41 among earlier-dose calendars, so a dose of the same persistence from the wrong
  decade does as well; and what slope there is belongs to W55's three-year growth (corr +0.72;
  the level's slope is zero beside it). With W55, the house-price overvaluation mechanism is
  closed on this panel: growth (W55) and level (W56) both fail.
- **The as-known evidence is against it** (t +0.97, 2013Q4-2024Q3). The strong latest-release
  cell (t -3.92) is a warning about revised data, not a reason to re-gate.
- **R56 was not run** (the gate failed). JST `housing_rent_yd` is there if the mechanism is
  re-opened on new years.

## Family count

Same mechanism as W55 (house-price overvaluation), a second dose of it (card's decision; W53
was counted under W51 the same way). **W56 adds a gate, not a mechanism.** Base on `main` after
#261 (8cd67c6): 120 / 29 / 53. **After W56: 120 mechanisms, 29 tested by a strategy, none
passed; 54 gates, four kill-only passes (W32, W36, W45, W53), each killed by its replication;
family bar p < 0.10 / 120 = 0.00083.** Rows in `tries.md`: 1 `screen` (W56), 14 `robustness`.

## Next

1. **Do not redo**: house-price-to-income (or real house-price) gaps as a cross-country return
   predictor (W56), with other windows, trends, lags or the latest IHPD release; with W55 this
   closes house-price overvaluation on the 21-market panel.
2. **WIDER**: the IHPD is a second keyless *vintaged* macro panel (59 quarterly releases from
   2011Q2, release dates in the files). Its PDI sheets give a real disposable-income growth dose
   (consumer demand surprise across countries) that no lane has tried, with the same as-known
   rule; check prior income-growth gates first.
3. **DEEPER (method, descriptive only)**: W53, W55 and W56 all show shifted placebos 8-12 years
   earlier at or past the true t, with near-zero rho_k (not echoes by the size bound). A lane
   could test whether the 21-market outcome panel has a ~10-year relative-return cycle that any
   slow, boom-bust dose aligns with (e.g. regress relative returns on their own 8-10-year lagged
   values), which would say the shifted family is the right null for these doses and why it is
   off-centre.
