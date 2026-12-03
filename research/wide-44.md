# Wide 44: W72 `storage-premium` (crude inventories against their five-year norm as a futures risk-premium dose) fails

Research run wide-44, 2026-12-03 (WIDER lane, from about 02:40 UTC). Branch `wide-44` (from
`main` b4fc9fc), PR #310 into `main`. Research only: fake money, keyless EIA data (new downloads
2.0 MB in the local cache `wide-44/eia/2026-12-03/`, nothing raw in git), no change to the gym,
the daily runner or the live strategies.

Task (run lead): card and gate one new mechanism not yet in the family, the highest-scored
untested `ideas.md` candidate that is new and testable on keyless data. Gate id **W72**
(`main`'s family ended at W71; W42, W52, W67 unused).

Card [`cards/wide-44.md`](cards/wide-44.md) pushed before any value of the dose or the outcome
(f313bb3, committed 02:52:40 UTC; before it only sheet names, headers, first and last dates, row
counts and blank-cell dates of the EIA files were read). Code `research/lib/wide44.py` and six
offline tests `tests/test_wide44.py` pushed before the first run (0cdc69e, 02:55:32 UTC). Result:
[`results/storage-premium.md`](results/storage-premium.md).

## Step 1. The pick (on the card, before any number)

- Score 6: `patent-surge` (W50) and `deficit-premium` (W57) are done; `quake-supply-spillover`
  is parked on power 0 and non-keyless input-output weights.
- Score 5, untested: `lending-standards` (wide-32 V2) was set aside: as scored ("tightening
  predicts lower returns", Chava, Gallmeyer and Park, JME 2015, a cash-flow channel) it is an
  under-reaction to a public quarterly survey and fails F1 on a strict reading; its premium
  reading (tightening, then higher returns) is the intermediary / bad-times premium of W39 and
  W38/W59/W71, not new; its power point needed euro-area BLS data whose host disallows scripts
  and AI agents (and BoE IADB disallows `/boeapps/iadb`). `river-freight` fails its own size
  check; `crackdown-shock`, `fraud-revelation`, `jackpot-substitution` lack keyless dated data.
- **Picked `storage-premium`** (wide-22 E2, score 5 kept: cause 1, dose 2, post-sample 1,
  power 0, unseen 1, not killed 1, F2 -1). Argued on the card as a new mechanism (counted under
  W22's at review, see "Verdict and count"): the theory of storage (Kaldor, Working,
  Brennan; Gorton, Hayashi and Rouwenhorst 2013: thin stocks, a higher futures risk premium).
  Nearest family members, each different on the card: `ts-carry` (carry is a price; W72's dose is
  a physical quantity), the `oil` rule and screens (price paths), W48 `inventory-build` (macro
  business inventories, equity premium), W36 `grid-load-premium` (energy demand, equity
  premium), W32/W19 (weather to commodity prices). F1 (b) as a premium; F2 with controls (storage
  answers the curve), the basis left out of the gate and shown.
- Data longer than the row assumed: EIA publishes NYMEX contract-1 and contract-2 daily prices
  (WTI 1983/1985-2024-04, Henry Hub gas 1994-2024-04) and inventories (crude stocks ex SPR weekly
  from 1982-08; working gas monthly from 1973, complete from 1975-09), so the outcome is a
  futures excess return r(n) = ln F1(n) - ln F2(n-1), not UNG.

## Step 2. Design (frozen on the card)

Single-series monthly gate in the house form of W48 / W60 / W61: D(m) = ln S(m) - mean_j ln
S(m - 12 j), j = 1..5, S = crude stocks ex SPR of the last week ending in m (released the next
Wednesday); entry at the end of m+1; outcome WTI futures excess return over m+2..m+4 (%); controls
the future's own c12, c1 and 12-month realised variance; NW 3; rows 1996-03..2023-11 (all 40
shifts defined). Predicted **b < 0**. Placebos: earlier-dose calendars k = 25..103 (odd: never a
whole number of years, so the seasonal norm cannot echo at 12-month multiples; the smallest
placebo lag, 27-29 months, never touches the real 2-4 month window), and 40 surrogates of D
(phase or IAAFT by the end-gap rule; gating if acf1 >= 0.8). Pass: b < 0, t <= -2, rank of -t
<= 2 of 41 in every gating family, kill-only. R72: the same rule on natural gas (N5020US2, used one
month later than crude because it is monthly and published about two months on), rows
1994-02..2023-11, run only on a pass.

## Step 3. Dry run (before the real run; no b or t)

- Returns 1985-02..2024-04 (471 months); D 1987-08..2026-11 (472, contiguous); gate rows 333
  (1996-03..2023-11); all 40 shifts defined. Contract-1 month ends fall on or after the 25th in
  99.8% of months (the roll identity of the card holds by calendar; gas 99.7%).
- D: mean +0.024, SD 0.096, **lag-1 acf 0.962** (surrogates gate), |end - start| / SD 0.10, so
  the phase family gates (IAAFT shown).
- rho_k = corr(D(m), D(m - k)) on the gate rows: +0.14..+0.26 for k 25-51, about 0 for k 57-79
  (minimum -0.08), +0.06..+0.19 for k 83-103.
- **Era lines** (`gatenull6.regime_flag`, descriptive): cut 2009-01-01: dose +0.82 SD, outcome
  -0.12 SD, r_break -0.026, **FLAG (easy side)**; cut 2014-07-01 (shale glut, chosen from general
  knowledge on the card): dose +0.68 SD, outcome -0.17 SD, r_break -0.026, **FLAG (easy side)**.
  Stocks sit higher and futures returns lower in the later years, so a step alone favours the
  predicted b < 0; the card fixed cells 4-5 as the check for a negative t.
- Smoothing screen (monthly ln stock levels): crude 1982-1995 raw, 1996-2009 raw, 2010-2026 mild
  (3a); gas smoothed in all three periods (acf1 +0.70..+0.77: monthly storage is a seasonal
  stock, not a smoothed index; relevant only to R72, which did not run).

## Step 4. Result (one real run)

| | b, % over 3 months per unit of D | t | rank of -t | Rows |
|---|---:|---:|---:|---:|
| **W72 gate** | **-4.19** (-0.40 per SD) | **-0.28** | **25 / 41 shifted; 13 / 41 phase (gating)** | 333 |

**FAIL** (t > -2; both ranks far from 2). IAAFT surrogates (shown): rank 21 of 41.

Shown cells (not gating): horizon 1 month t -0.18, 6 months -0.14, 12 months -0.07; no controls
-0.21; **with the basis at entry -0.56** (review fix, 2026-12-03: first published +0.07, from a
basis read one month early, `lag(q, 1)` instead of `lag(q, -1)`); 1996-2009 -0.06, 2010-2023 +0.17; without 2014-06..2017-12
-0.11; without 2019-10..2020-12 +0.02; dose minus its own 60-month mean +0.75 (wrong sign).
Channel check: corr(D(m), basis at the end of m+1) **+0.46** (review fix; first published +0.57): high stocks do go with contango, as
storage theory's first link says, but the stock level adds nothing to the future's return over
the next three months here, with or without the curve.

Nulls: shifted SD 1.00, 5% past |2|, **median -0.71** (5/95% -1.95/+1.01; k 25-45 at -1.3 to -2.2
with rho_k +0.14..+0.26, partly echoes of a persistent dose; k 39 -2.22, k 41 -2.14): the
earlier-dose calendar leaned toward the predicted sign, as the era lines warned; the true t did
not use the lean. Phase surrogates SD 1.30, 17% past |2|, median +0.08; IAAFT SD 1.37, 15%.

R72 (natural gas) not run; no gas b or t was computed.

## Verdict and count

W72 `storage-premium` is dead on 1996-2023 WTI: the theory-of-storage premium, measured by
physical crude stocks against their seasonal five-year norm, does not show in the next three
months of the front futures' excess return (t -0.28), at any horizon from 1 to 12 months, in
either half, or outside the two glut episodes.

**Count (lead's decision at review, 2026-12-03; the owner may reverse it):** W72 is counted under
**W22's mechanism** (`hedging-pressure`, wide-11: Keynes-Hicks normal backwardation, hedgers pay
speculators a premium). The card's channel sentence ("hedgers' price risk that speculators must
absorb is larger when stocks are thin") and its Keynes / Hicks citation are that mechanism with a
new dose, physical stocks. The card (frozen) and the first version of this record called it a new
mechanism and said no earlier gate used physical inventories or a commodity futures premium; that
sentence was wrong: W48 used goods inventories and W22 tested a futures premium. An argument for a
separate mechanism (Gorton, Hayashi and Rouwenhorst 2013 find inventories, not hedgers'
positions, carry the premium: storage vs positions) was considered at review but was not written
down on the card, so it does not count. One gate row: **127 mechanisms (unchanged), 29 tested by a
strategy, none passed; 70 gates (on `main` after W71 and W74, #309; main's count + 1 if W73 #311
lands first), four kill-only passes (W32, W36, W45, W53), each killed by its replication; family
bar p < 0.10 / 127 = 0.00079.** W42, W52, W67 unused.

Limits, said plainly: one commodity and power 0 (the card's score); GHR's strongest evidence is
cross-sectional across 31 commodities, which this gate does not test; the EIA futures series end
in April 2024; the weekly stocks are the latest vintage (EIA revises weekly estimates little, but
the first prints are not used).

Review disclosures (2026-12-03):
- **Month ends.** The code takes each series' own last quote of the month; the card says the last
  day on which both contracts are quoted. They differ in 8 months (1996-03, 1997-07, 1997-11,
  2000-02, 2000-06, 2002-09, 2006-06, 2011-05; 14 monthly returns change). With the card's rule
  (`wide44.py review`, a post-review check; the gate is not re-run or re-scored): b -5.069,
  t -0.345, 333 rows, ranks 25 and 13 of 41: the same verdict.
- **Partial month.** The 6- and 12-month cells reach outcome month 2024-04, which ends at the last
  EIA quote (2024-04-05); the gate's 3-month outcomes end 2024-03.
- **Dry-run output** was not committed before the real run (it was saved to a scratch file and
  its lines are reprinted at the head of the result); the surrogate role (gating at acf1 >= 0.8)
  and family (end-gap rule) are mechanical in the code, so no choice was made after seeing them.

**Do not redo:** crude inventories vs their five-year norm as a WTI futures premium dose at 1-12
months (levels, own-60-month-demeaned, with or without the basis).

## Follow-ups (not run)

- WIDER: the cross-sectional form GHR actually report (sort storable commodities by normalised
  inventories, long thin / short ample), on keyless inventory series for several commodities;
  needs futures returns for metals and grains that no keyless source here holds, and shorts
  (B7): parked unless such data appear. Counted under W22's mechanism (as W72).
- DEEPER (methods): W72's earlier-dose null leaned toward the predicted sign (median -0.71) on a
  dose with acf1 0.96 and two flagged era cuts, the configuration gate-null-4/6 describe for
  single-series gates; how often the current rule passes the favoured sign on such a dose (its own
  phase surrogates against the real futures outcome, clean rotations only), descriptive.
- Data note for later lanes: EIA's `/dnav/` hist_xls files (futures contracts 1-4 for WTI, Henry
  Hub, heating oil, RBOB; weekly and monthly stocks) answer scripts under robots.txt; the futures
  series stop in 2024-04; `ir.eia.gov/ngs/ngshistory.xls` is access-restricted.

## Data and files

EIA (US government, public domain), downloaded 2026-12-03 02:50 UTC with curl's default user
agent, 2 s apart, cache `wide-44/eia/2026-12-03/` (2.0 MB): RCLC1d.xls (sha256 a5a4bb8f...),
RCLC2d.xls (749032e4...), RNGC1d.xls (69b144f8...), RNGC2d.xls (4429b579...), WCESTUS1w.xls
(34c18c92...), N5020US2m.xls (a7e812b2...), MCESTUS1m.xls (0021437d..., not used). Code
`research/lib/wide44.py`, tests `tests/test_wide44.py`, result `results/storage-premium.md`,
tries rows 2026-12-03 02:52 (note) and 02:56 (screen), plus two review note rows at 03:12 (basis
correction and month-end check; count under W22's mechanism).
