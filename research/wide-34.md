# Wide 34: W59 `income-growth` fails (t -0.23); W60 dealer repo strain scores 2, not gated

Research run wide-34, 2026-12-02 (WIDER lane, from about 17:45 UTC). Branch `wide-34` (from
`main` 6c20f95), PR into `main`. Research only: fake money, keyless public data, no change to the
gym, the daily runner or the live strategies. Train only: no return after 2025-10 and no data
release dated after 2025-11-30 is used.

Task (run lead): Lane queue 14(a), a real disposable-income growth dose across the IHPD panel
(W59), and 15(b), dealer repo financing relative to positions as a balance-sheet strain meter
(W60), the latter scored first and gated only if it scores.

**Count carried in**: `main` after #268 = 122 / 29 / 56. **Count after**: **122 mechanisms, 29
tested by a strategy, none passed; 57 gates, four kill-only passes (W32, W36, W45, W53), each
killed by its replication; family bar p < 0.10 / 122 = 0.00082.** W59 is counted under W38's
mechanism (a gate, not a mechanism); W60 was not gated, so the id W60 is unused (as W52).

## W59 `income-growth`

### Earlier income gates (searched first)

`research/tries.md`, `ideas.md`, `gate-null.md` grepped for income, disposable, wage,
consumption, PDI: **no income gate.** The nearest is W38 `consumption-cycle` (jst-gates-1: JST
real consumption's Hamilton cycle, absolute equity excess, 14 countries, outcome years
1904-1947; fails t -1.88). W59 differs in dose (one-year real disposable-income growth, IHPD
`RPDI`), panel and years (18 markets, decision quarters 1978-2024), outcome (relative USD
returns, so the world market cancels) and dating (the IHPD release known at d). Same
mechanism (a consumption-based premium), so counted under W38.

### Data

- No new download, so no new host: house-value-1's IHPD archive (59 releases hp1102 .. hp2504,
  26 MB, local cache `house-value-1/raw/`) was reused; sheet `RPDI`. W56's as-known rule
  (release label <= d - 2 and file date by the end of d; as-known from 2013Q4; hp1102 with
  L = d - 3 before; no dose 2012Q2-2013Q3). Vintage lag d - L: 2 quarters in 846
  market-quarters, 3 in 18.
- **Smoothing screen (queue 13(b)) before the rule**: `smoothscreen1` on RPDI levels flags
  BE, CH, DK, ES, IE, IT, NL, NZ as `smoothed` in hp1102 (lag-1 acf of quarterly changes +0.36
  to +0.55: annual national accounts interpolated to quarters `[memory]`); in hp2502 CH, ES, IE,
  JP, NZ smoothed and AU, BE, DK mild. Treatment on the card: IAAFT surrogates (AR-preserving)
  gate as always, and a dose with **one more year of lag, D_s** (the eight flagged markets at
  L = d - 7 instead of d - 3 on the fallback rows; the card called it "smoothing-safe") had to
  pass too (condition 4). It meets the card's purpose only in part: L = d - 7 guarantees that
  quarter L's own annual total was public, but a two-sided interpolator also uses the next
  year's total for L in Q1-Q3, which may not have been.
- JST R6 has no disposable income; R59 was fixed on JST real wage growth (`wage` / `cpi`).

Card [`cards/wide-34.md`](cards/wide-34.md), pushed before any value or return was read
(15e39ff); code `lib/wide34.py` and tests `tests/test_wide34.py` (5, offline) pushed before the
first run (38a0b39). Result: [`results/income-growth.md`](results/income-growth.md).

### Dry run (counts only)

3,030 market-quarters, d 1978Q1 .. 2024Q3 (792 as-known, 2,238 from the lagged hp1102); 14
markets from 1978-79, DK, FI, IE, NZ from 1990-93 (their French returns start later). SD of D
2.09 pp; pooled acf lag 1 +0.72, lag 4 +0.04 (a one-year growth: overlapping quarters only);
corr with W55's house-price growth dose +0.17.

### Result: fails

**b -0.056% over twelve months per pp of D (-0.12% per SD), DK t -0.23; -t rank 23 of 41
earlier-dose calendars and 14 of 41 IAAFT surrogates; D_s t -0.38. Dead; R59 not run.**

| Cell (% over twelve months per pp of D) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.056** | **-0.23** | **3,030** |
| One more year of lag, D_s (condition 4; ranks 17/41, 14/41) | -0.098 | -0.38 | 3,062 |
| Raw-only markets (10) | -0.129 | -0.45 | 1,751 |
| As-known rows only (d 2013Q4-2024Q3) | -0.287 | -0.99 | 792 |
| Latest release dated by the cut (hp2502), L = d - 2 | -0.208 | -0.82 | 3,139 |
| Two-year growth | +0.099 | +0.60 | 3,030 |
| Growth minus own past five-year mean growth | -0.086 | -0.35 | 2,827 |
| With W55's house-price growth as a control: income | -0.274 | -1.16 | 2,103 |
| same regression: W55 growth | -0.053 | -0.85 | 2,103 |
| d 1978Q1-2000Q4 | -0.254 | -0.54 | 1,429 |
| d 2001Q1-2024Q3 | +0.027 | +0.16 | 1,601 |
| Local-currency returns | +0.047 | +0.22 | 3,030 |
| USD excess over the US bill (not relative) | -0.122 | -0.47 | 3,030 |
| No controls | -0.140 | -0.55 | 3,030 |
| No market dummies | -0.095 | -0.38 | 3,030 |
| Fama-MacBeth (181 quarters, NW 4) | -0.103 | -0.37 | - |

D_s has 32 more rows than the gate: the extra year of lag lets the flagged markets' fallback
reach into the 2012Q2-2013Q3 gap (d 2012Q2-2013Q1, 4 quarters x 8 markets). In those quarters
D_s is demeaned across only the 8 flagged markets, since the other 10 have no dose there.

- **Nothing anywhere.** Every cell has |t| < 1.2; the sign flips with the window (two-year
  growth), the half and the currency. One-year income growth across these markets carries no
  information about the next year's relative return at this size: a 1 SD (2.1 pp) income
  surprise moves the next year's relative return by -0.1%.
- **The nulls.** Earlier-dose calendars: SD 1.07, 10% past |2|, median -0.44, but the tail is
  on the *positive* side (95% +2.21, max +2.66): shifts k 24-27 (six to seven years earlier) give
  t +2.21 .. +2.66 with rho_k pooled +0.00 .. +0.05 and within -0.03 .. +0.01, so not echoes;
  W53-W56's extreme shifts sat on the predicted (negative) side instead. corr(t_k, rho_k) +0.40 pooled,
  +0.37 within (both rho columns are within +-0.09 everywhere). IAAFT surrogates: SD 1.09, 5%,
  median +0.34, extremes -2.18 / +1.98.
- **Panel diagnostics (descriptive, lead 2 convention).** Drop Japan 1990-98: t -0.22, shifted
  median -0.16 (from -0.44), rank 19. Without 2008-2010: t -0.46 (change -0.23); 200
  pseudo-episodes of the same shape move t by a median -0.01 (5/95% -0.30 / +0.63), so the real
  change sits at percentile 15: ordinary.

My guess (b slightly negative or zero, t between -1.5 and +1.0, middle ranks; pass 2%) held.

## W60 `dealer-repo-strain`: scored 2, not gated

Lane queue 15(b), from wide-33: primary dealers' repo financing relative to their positions as
a balance-sheet strain meter for long Treasuries (strained dealers demand a premium to hold
Treasuries, so TLT earns more after strain: b > 0; Adrian, Moench and Shin 2010, NY Fed SR 422,
broker-dealer repo and balance-sheet growth predicting risk premia; Du, Hebert and Li, JFE 2023,
dealer balance sheets and the Treasury curve `[memory]`).

**Scoring rule** (wide-10's six points plus wide-11's filters and the F2 cost, as used by
wide-15/17/21-26/32; written before the score): gate only at a score of **5 or more**, the
lowest score any gated candidate has had (W27, W28, W58 at 5).

**Seen before the score (dose side only, no return)**: wide-33's cached NY Fed CSV
(`/api/pd/get/all/timeseries.csv`, 2026-12-02, local cache `wide-33/nyfed/`; nothing fetched
again). Key coverage: financing 1998-01 .. 2001-06 only for all collateral together (PDFRPOC,
PDFRPTA: repo overnight/continuing and term), Treasury collateral separately from 2001-07
(PDFSOUST*/PDFSIUST*: securities out/in), then new report forms 2013-04, 2015, 2022, 2024
(PDSORA-UTSETTOT etc.). **The sign of the dealers' net outright Treasury position (PDPUSGTNOP,
2001-07 .. 2013-03) was counted: negative in 425 of 613 weeks, every week of 2002-2007.**

| Point | Score | Why |
|---|:-:|---|
| F1 not announced | pass (b) | a premium on a public state, not a scheduled flow |
| F2 not price-driven | with controls | dealers expand repo and positions in rallies and with issuance |
| 1 structural cause | 0 | repo funding is a business choice; the leverage rule that binds (SLR) dates from about 2014-2018 `[memory]` |
| 2 dose (0-2) | 1 | public weekly, but "relative to positions" is not defined: dealers were **net short** Treasuries in every week of 2002-2007 (the denominator crosses zero), and before 2001-07 Treasury financing is not separated from other collateral |
| 3 post-sample | 1 | AMS 2010 ends 2009 (Du-Hebert-Li ends about 2021, under 8 years) |
| 4 power | 0 | as-known weeks are few: the 52-week own baseline restarts at each of five report-form breaks (2001, 2013, 2015, 2022, 2024), leaving about 1,100 dose weeks, about 275 non-overlapping four-week outcomes (< 300); the first public date of weekly financing data is not established |
| 5 unseen | 1 | no lane computed it |
| 6 not killed in other words | 0 | net repo financing of Treasuries is the cash side of the dealers' net position, ruled the term spread with a minus sign (survey-8 `dealer-treasury-position`, dead: overlap); quarterly dealer leverage (`dealer-leverage`) dead on power; W39 bank leverage dead |
| F2 cost | -1 | |
| **Total** | **2** | below 5: **not gated** |

Gross repo (securities out) over gross financing would avoid the zero-crossing denominator but
is a matched-book activity measure, not a strain meter, and would be a new dose invented after
seeing the position signs: not tried. **W60 is unused.**

## What is closed

- W59 `income-growth` (one-year real disposable-income growth relative to peers as a
  consumption-based premium on the 18-market IHPD panel) dead, together with W38: the
  consumption-based premium has failed on JST 1904-1947 and on the modern panel.
- `dealer-repo-strain` scored 2 (not gated): do not reopen without a dose that is defined
  through the net-short years and is not the net position.

## Ideas for next lanes

1. WIDER: the IHPD's RHPI and RPDI together give a **real housing affordability** state
   (mortgage payment on the price-to-income ratio needs a rate: JST/FRED long rates by country),
   but W55/W56 closed house-price levels and growth: low prior, check overlap first.
2. WIDER: the **positive shifted lean at k 24-27 quarters** here and W57's positive sign are both
   post hoc; not a card.
3. DEEPER, method: W59's earlier-dose null has its extreme shifts on the positive side (k
   24-27, t past +2, rho_k ~ 0), while W53-W56 had theirs on the negative side at k 24-41 (W53 k 27-33, W54 k 24-37, W55 k 24-41, W56 k 32-41); a lane
   could check whether the panel's relative returns have a cycle of about six to
   ten years (queue 14(b)) by regressing the outcome on its own 6- and 8-10-year lags.
