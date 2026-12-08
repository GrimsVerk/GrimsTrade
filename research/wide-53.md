# Wide 53: twelve mechanisms on when to hold or reduce risk in the trend book, from hydraulics, nephrology, fisheries science, dendrochronology, fire science, volcanology, toxicology, entomology, aerodynamics and electrochemistry plus wide-52's two carried candidates, scored before any number; two gated, both dead on the sign (W86 `vol-seller-load`: speculators' net short in US equity implied-volatility index (P10 a) futures does not forecast lower SPY returns, t -0.78; W87 `basis-load`: leveraged funds' Treasury net short does not forecast TLT variance, t -0.77)

Lane `wide-53` (WIDER, desktop lead), 2026-12-07 (UTC, about 10:25-10:55). Branch `wide-53`
(from `main` 4f0cb57), PR #353 into `main`. Research only: fake money, keyless public data, no
change to the gym, the daily runner or the live strategies. Train only: nothing after 2025-10-31
read. **No download**: every input came from the desktop cache (CFTC TFF futures-only zips; the
Yahoo daily files of SPY, TLT and QQQ cached 2026-11-12, read as cached: **no new request to any
Yahoo host**, by the lead's rule of 2026-12-07; US equity implied-volatility index (P10 a) history cached 2026-11-12).

- Card [`cards/wide-53.md`](cards/wide-53.md), pushed before any number (ab19a7b, 10:34:06 UTC;
  time stamp fixed in d78ba96 before any number).
- Code `research/lib/wide53.py` (both gates; price and window helpers follow wide-52's code, PR
  #349, copied so the file runs from `main`), offline tests `tests/test_wide53.py` (5), pushed
  before the dry run (f792dd8).
- Output [`results/vol-seller-load.md`](results/vol-seller-load.md) and
  [`results/basis-load.md`](results/basis-load.md) (dry run:
  [`results/wide-53-dry.md`](results/wide-53-dry.md), pushed 299290b at 10:37:31 UTC, before the
  real run at 10:37:36).
- One dry run, one real run; no code changed between them.

**Count carried in** (`gate-null.md` on `main` after #341 wide-50, #349 wide-52 and #350
reversal-3rd-1, all merged during this lane: W81 under W36's, W84 new, W85 under W22's, R64 under
W64's): **131 mechanisms, 29 tested by a strategy, none passed; 85 gates, five kill-only passes
(W32, W36, W45, W53, W73), each killed by its replication; bar 0.10 / 131 = 0.00076.** (The card,
written while #341 and #349 were open, carried 84 gates; R64 was not in it.)

## Step 1. Twelve mechanisms, scored before any number

The brief: new hypotheses for when to hold or reduce risk in the live book, from fields no wide
lane used, at least half on the **return** of a held asset (ten of twelve here), with wide-52's
unpicked M3 and M7 allowed if they survive the same filters. Scores by wide-11's filters and
wide-10's six points plus the brief's filter (a mechanism already tested in other words is
filtered). Full table and reasons on the card.

| # | Candidate (field x computational object) | Outcome | Score | Status |
|---|---|---|---:|---|
| N1 | `vol-seller-load` (hydraulics: water hammer, Joukowsky surge x TFF leveraged funds' net in US equity implied-volatility index (P10 a) futures) | SPY return | **4** | **gated as W86: fails, wrong sign** |
| N2 | `basis-load` (wide-52's M3; geotechnical: liquefaction x TFF leveraged funds' Treasury net short) | TLT variance | **4** | **gated as W87: fails, wrong sign** |
| N4 | `dealer-cushion` (nephrology: renal clearance, Michaelis-Menten saturation x TFF dealers' net in E-mini S&P; intermediary premium) | SPY return | 4 | not gated (tie broken by prior); cached, unseen |
| N3 | `position-concentration` (wide-52's M7; fracture mechanics x top-4 share) | GLD, TLT variance | 3 | parked, unseen |
| N8 | `accelerating-build` (volcanology: failure-forecast inverse rate x implied-volatility-futures open interest) | SPY return | 2 | not gated; same load as N1, E4's class |
| N9 | `therapeutic-margin` (toxicology: therapeutic index x coin variance risk premium, DVOL) | BTC return | 2 | seen (info-1 `dvol_rv`) |
| N5 | `miner-capitulation` (fisheries: catch per unit effort x miners' revenue per hash) | BTC return | 1 | filtered in other words (wide-15's issuance argument) |
| N6 | `dormant-supply` (dendrochronology: Leslie age matrix x dormant coin supply) | BTC return | - | filtered F1 (public on-chain movement read as coming sales) |
| N10 | `swarm-phase` (entomology: locust phase change, threshold AR x speculator trader counts) | SPY return | - | filtered F1 (contrarian reading of a public count) |
| N12 | `battery-depth` (electrochemistry: state of charge x overnight reverse-repo balance) | SPY, BTC return | - | filtered F1; `liquidity`, `tax-drain` |
| N7 | `fuel-dryness` (fire science: Keetch-Byram accumulator x asset managers' net long times calm) | SPY return | - | filtered F2 (calm is SPY's own variance) |
| N11 | `stall-hysteresis` (aerodynamics: Preisach operator x vol-target funds' implied exposure) | SPY return | - | filtered F2 (SPY's own volatility); own-vol lines |

Five of the twelve fail F1 / F2, one repeats a tested argument, two score 2. N1, N2 and N4 tied
at 4, all cached; priors 5%, 4% and 2% picked N1 and N2: one return gate on a held asset (SPY)
and one variance gate (TLT).

## Step 2. W86 `vol-seller-load`

**Mechanism.** Water hammer: when a valve closes, the pressure surge scales with the velocity
of the flow that must stop. Speculators selling US equity implied-volatility index (P10 a) futures are a flow of volatility insurance;
when volatility rises they must buy back (margin, stop-outs, daily rebalancing of inverse and
leveraged US equity implied-volatility index (P10 a) products), and their dealers hedge by selling index futures. As a premium: crowded
insurance supply means crash risk is cheaply insured and the equity premium earned next is low.
Claim: the larger leveraged funds' net short in US equity implied-volatility index (P10 a) futures as a share of open interest, the
lower SPY's return over the next four weeks beyond its own past returns and variance (b > 0 on
the signed net / OI).

**Rule (frozen).** TFF report dates T 2008-09-02 .. 2025-09-23 (shutdown windows dropped).
Dose V(T) = (leveraged funds long - short) / OI, US equity implied-volatility index (P10 a) futures (1170E1). Outcome: SPY log return
from the first bar >= T+7 (after the Friday release) to the first bar >= T+35. Controls rv4,
rv52, c4, c52; NW 4. Earlier-dose calendars k 27..105 weeks (odd); 40 surrogates (seed 5386).

**Dry run.** 848 rows; 557 with every one of the 40 shifted doses defined (shifts into the 2013
and 2018-2019 shutdown windows drop rows from those placebo fits, as in W85). Leveraged funds net
short in 92% of rows. V: SD 0.115 on the gate rows, lag-1 acf 0.966 (surrogates gate), end gap
2.25, so **IAAFT** gates (phase shown). corr(V, c52) -0.12 (more short after rallies), corr(V,
rv4) +0.25 (more short after calm months). rho_k 0.11-0.21 at 27-53 weeks, near 0 beyond.
Smoothing screen: class "raw". Regime line (mid-sample cut 2017-01-01): no flag; at the #272 cut
2009-01-01 n/a (13 rows before it).

### Gate W86: fails (wrong sign)

**W86: b -0.0255 log return per unit of V (-0.0029 per SD of 0.115, about -0.3% over four weeks
per SD), NW t -0.78 against predicted b > 0, 848 rows; rank of t 6 of 41 earlier-dose calendars
and 29 of 41 IAAFT surrogates (both gating); phase 34 of 41 shown. FAIL on the sign, the t and
both ranks. Dead by the gate.** R86 not run (only after a pass).

Nulls: shifted SD 0.52, **every one of the 40 shifted t negative** (median -1.28, range -2.29 ..
-0.69); IAAFT SD 1.37, median -0.18; phase SD 1.10.

| Cell (log return per unit of V unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -0.0255 | **-0.78** | 848 |
| 1. Horizon 1 week (NW 0) | -0.0032 | -0.45 | 848 |
| 2. Horizon 13 weeks (NW 12) | -0.0556 | -0.89 | 839 |
| 3. No rv52 | -0.0391 | -1.31 | 848 |
| 4. No controls | -0.0347 | -1.13 | 848 |
| 5. Dealers' net / OI as the dose (predicted b < 0) | +0.0063 | +0.18 | 848 |
| 6a. Rows 2008-09 .. 2017-03 | -0.0335 | -0.75 | 416 |
| 6b. Rows 2017-04 .. 2025-09 | +0.0197 | +0.50 | 432 |
| 7a. Without rows 2017-12 .. 2018-03 (inverse-implied-volatility collapse) | -0.0255 | -0.78 | 831 |
| 7b. Without rows 2020-01 .. 2020-04 | -0.0256 | -0.79 | 831 |
| 8. ln US equity implied-volatility index (P10 a) added as a control | -0.0254 | -0.78 | 848 |
| 9. Variance cell: ln RV of SPY (predicted b < 0; ln-variance units) | +0.9045 | +1.87 | 848 |
| 10. QQQ return in place of SPY | -0.0342 | -0.82 | 848 |

**Reading.**

- **A crowded short in US equity implied-volatility index (P10 a) futures is not followed by weaker stock returns.** The slope is small
  and on the wrong side in the gate and in nine of ten cells (only 2017-2025 is positive, t
  +0.50); neither episode the story leans on (February 2018, March 2020) moves it, and the US equity implied-volatility index (P10 a)
  level as a control changes nothing. For the live book: no volatility-positioning input for
  the stock dial.
- **The shifted null sits entirely below zero** (all 40 earlier-dose calendars negative, median
  -1.28), though the true dose barely correlates with its own past at those offsets (rho_k at
  most 0.21). A US equity implied-volatility index (P10 a) short held one to two years earlier "predicts" lower four-week SPY returns
  now: a slow common pattern in the 2008-2025 rows (post hoc, descriptive). It would have made a
  rank pass easy for a negative claim and hard for this one; with the true t negative it does
  not bear on the verdict. Noted for the shifted-null work (Follow-ups).
- **The variance cell has the opposite sign of the card's guess** (t +1.87: the less short, the
  more variance next month beyond past variance): speculators cover or go long before or during
  turbulent spells. One shown cell, a variance outcome whose null sizing is unverified, seen
  after the fact: **noted only, post hoc**; not a lead without its own card and new data.

## Step 3. W87 `basis-load` (wide-52's M3)

**Mechanism.** Under cyclic load, pore pressure builds until a saturated sand liquefies. The
leveraged funds' net short in Treasury futures is mostly the cash-futures basis trade financed in
repo; a margin or haircut rise forces the cash bonds out at once (March 2020). Claim: a larger
net short as a share of open interest forecasts higher TLT variance over the next four weeks
beyond past variance (b > 0). **A variance outcome: its null sizing is unverified on this
design** (variance-null-1 (#351) sized W83's monthly design (full rule 2.1-3.5%, NW t oversized) but not W87's weekly design with dose acf 0.995).

**Rule (frozen).** TFF report dates 2008-06-17 .. 2025-09-23. Dose B(T) = -(leveraged funds long
- short) / OI summed over the 2-, 5-, 10-year, bond, ultra-bond (from 2010-03) and ultra-10-year
(from 2016-03) futures, in contracts. Outcome: ln RV of daily TLT log returns from the first bar
>= T+7 to the first bar >= T+35. Controls rv4, rv52, c4, c52; NW 4. Shifts k 27..105; seed 5387.

**Dry run.** 886 rows (714 with all shifts defined). Net short in 70% of rows. B: SD 0.144,
**lag-1 acf 0.995**, end gap 2.63 (IAAFT gates). **rho_k 0.89 at 27 weeks, still 0.56 at 105**:
the shifted doses share most of the true dose. Regime line: the dose rose +1.53 SD after 2017
(the basis trade's growth) while TLT variance fell -0.23 SD; favours b < 0: no flag (2009 cut
shown: no flag). Smoothing screen: class "raw".

### Gate W87: fails (wrong sign)

**W87: b -0.180 ln-variance units per unit of B (-0.026 per SD of 0.144, about 3% less
variance per SD), NW t -0.77 against predicted b > 0, 886 rows; rank of t 23 of 41 earlier-dose
calendars and 27 of 41 IAAFT surrogates (both gating); phase 27 of 41 shown. FAIL on the sign,
the t and both ranks. Dead by the gate.** R87 not run (only after a pass).

Nulls: shifted SD 0.59 (all 40 negative, median -0.68); IAAFT SD 1.93 (35% of draws past abs 2);
phase SD 1.74 (20%).

| Cell (ln-variance units per unit of B unless stated) | b | t | rows |
|---|---:|---:|---:|
| **Gate** | -0.180 | **-0.77** | 886 |
| 1. Horizon 1 week (NW 0) | -0.287 | -1.45 | 886 |
| 2. Horizon 13 weeks (NW 12) | -0.160 | -0.45 | 877 |
| 3. No rv52 | -0.157 | -0.69 | 886 |
| 4. No controls | -0.229 | -0.81 | 886 |
| 5. 10-year note only as the dose | +0.025 | +0.14 | 886 |
| 6a. Rows 2008-06 .. 2017-01 | -0.394 | -0.67 | 446 |
| 6b. Rows 2017-02 .. 2025-09 | -0.011 | -0.03 | 440 |
| 7. Without rows 2020-01 .. 2020-04 | -0.285 | -1.35 | 869 |
| 8. Level outcome RV | +0.0001 | +0.07 | 886 |
| 9. Downside cell | -0.187 | -0.64 | 886 |
| 10. Return cell: ln(exit / entry), controls c4, c52, rv4 (log return) | -0.0115 | -0.74 | 886 |

**Reading.**

- **The size of the basis trade does not tell how volatile long bonds will be next month.**
  Every cell is within abs t 1.5, most on the wrong side; without the March 2020 unwind the
  slope is more negative, so the one episode the story was built on does not hide a general
  link. No return effect either (cell 10). For the live book: no Treasury-positioning input for
  the bond dial.
- **The design is the hard case for the nulls**: a dose with acf 0.995 against a persistent
  variance outcome. The IAAFT family is wide (SD 1.93; 35% of placebo t past abs 2), the shifted
  family narrow (SD 0.59), because shifted doses up to two years back still correlate 0.56-0.89
  with the true one. The true t sits mid-pack in both, so the verdict does not depend on which
  width is right; the sizing is unverified on this design: variance-null-1 (#351) sized W83's monthly design (full rule 2.1-3.5%, NW t oversized) but not W87's weekly design with dose acf 0.995.

**Guesses against results.** W86: t between -1.5 and +2.0 (**right**, -0.78); leveraged funds
net short in most rows (**right**, 92%); the dose's correlations, written for the signed V as
"positive with c52, negative with rv4", were **wrong in sign** (-0.12 and +0.25), while the
stories in the card's words (more short after rallies and after calm) are what the signed
numbers show; the variance cell negative (**wrong**: +1.87); pass 5% (no pass). W87: t between
-1.0 and +2.0 (**right**, -0.77); the cell without 2020 weaker than the gate (**moot**: the gate is on the wrong side; without
2020 the slope is more negative, -1.35); the return cell near zero (**right**, -0.74); pass 4% (no pass).

## Caveats

- Both gates use cached Yahoo adjusted closes (SPY, TLT, QQQ), not the gym's bars; the four-week
  windows start at T+7, three to four trading days after the Friday release (wide-11's timing).
- TFF categories are the CFTC's classification of reporting traders; inverse and leveraged US equity implied-volatility index (P10 a)
  products may sit in other categories than leveraged funds (cell 5 shows the dealers' side:
  flat). W87's dose counts contracts without duration weights and adds the ultra contracts when
  they list (2010, 2016): a level step the regime line partly reflects.
- Shifted fits lose rows where a shift falls into the 2013 or 2018-2019 shutdown windows (W86:
  557 of 848 rows have all 40 shifts; W87 714 of 886), as in W85.
- W87's null sizing is unverified (variance outcome, dose acf 0.995). W86's return outcome has a
  shifted family entirely on one side; descriptive.

## Count

W86 and W87 counted under W22's mechanism (lead's call after review, reversible by the owner;
the card proposed both as new): speculators' or leveraged funds' net position in one COT market,
as W85. **After this lane: 131 mechanisms, 29 tested by a strategy, none passed; 87 gates (main's
85 plus W86 and W87), five kill-only passes (W32, W36, W45, W53, W73), each killed by its
replication; family bar p < 0.10 / 131 = 0.00076.**

## Follow-ups

- **Do not redo** W86 or W87 with other windows, horizons, doses, contracts or categories (the
  cells were seen). Do not gate the opposite sign of W86's variance cell on these rows.
- **WIDER**: N4 `dealer-cushion` (TFF dealers' net in E-mini S&P futures to SPY's return, an
  intermediary-inventory premium; score 4, cached, unseen: W86's cell 5 used dealers in US equity implied-volatility index (P10 a)
  futures, a different market) and N3 `position-concentration` (still parked, unseen). The
  TFF family has now been gated on US equity implied-volatility index (P10 a) and Treasury futures; equity-index dealers are its last
  unseen corner with a stated premium.
- **DEEPER (method, for variance-null-1 / the shift-wave work)**: (i) W87's design, a dose with
  acf 0.995 on a persistent variance outcome, gives an IAAFT family three times as wide as the
  shifted one (1.93 against 0.59); which width is the right size is the open question. (ii)
  W86's shifted family lies entirely below zero on a weekly four-week return outcome with low
  rho_k (at most 0.21): a lean of the shifted null not explained by echoes of the dose; worth a
  check whether it is the post-2009 SPY break seen through a slow dose (#248's case).
- Parked with the reason: N8 (same load as N1, E4's class), N9 (seen), N5 (wide-15's argument);
  filtered: N6, N10, N12 (F1), N7, N11 (F2).

Rows logged in `tries.md`: 2 `screen` (W86 and W87 with their cells), 4 `note` (the pick, the
count, a corrected count after #341, #349 and #350 merged during the lane, the count after the
lead's calls).
