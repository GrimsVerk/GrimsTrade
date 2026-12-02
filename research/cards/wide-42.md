# wide-42 card: W69 `debt-breadth`, the share of countries with public debt high against their own past as a world government-bond-minus-bill dose (gate 1880-1938, replication 1950-2020)

Lane `wide-42` (WIDER), written 2026-12-02 (UTC) **before any value of the dose or of the
outcome was read** (card pushed first; the commit time is in git). From wide-41's WIDER follow-up
(`research/wide-41.md`, #295).

Gate id **W69**, replication **R69**. `main`'s `gate-null.md` ends at W66; W67 is unused (wide-40
ran no gate) and open PR #295 (wide-41) takes W68, so this card takes W69. If the ids land in
another order, the merging lead renumbers; the card keeps W69.

## What was seen before this card (disclosed)

- **No value of `debtgdp` has been read in this repo before** (grep of `research/` for `debtgdp`:
  only wide-41's follow-up line). For this card: presence only (first and last year, missing
  years; no value) of `debtgdp`, `bond_tr`, `bill_rate`, `ltrate`, `stir` by country. `debtgdp`:
  from 1870 without gaps for AUS, CAN, GBR, ITA, PRT, SWE, USA; BEL 1870 (missing 1914-19,
  1940-45, 1980-81), NLD 1870 (1940-45), DEU 1871 (1914-26, 1944-49), JPN 1875 (1945), CHE 1880,
  DNK 1880 (1947-52, 1957-59, 1997), ESP 1880 (1936-39), FRA 1880 (1914-19, 1939-48), NOR 1880
  (1940-46); FIN from 1914, IRL from 1922; all end 2020. `bond_tr`: 16 markets (no CAN, IRL),
  from 1870-1881 except AUS, CHE, ESP (1900). `bill_rate`: 18 countries from 1870-1880 with war
  gaps.
- JST returns were read before: world equity-minus-bond and equity-minus-bill (W62, W65, W68),
  government bond and bill returns (insure-1870-1, insure-jst-bonds-1, jst-autocorr-1/2). **The
  world bond-minus-bill return on 1880-1938 has not been set against any dose in this record**
  (W60, W63, W66 used monthly bond excess returns 1964-2024 with an inflation dose).
- **From general knowledge, before any number (a stated expectation, not a reading):** debt
  ratios fell in most of these countries before 1914 and jumped with WWI, so with an
  expanding-past percentile the dose is likely low before 1914 and high in the interwar, close to
  a step. Bonds beat bills in parts of the deflationary interwar. A step dose alone could make the
  gate's t: see the regime line, shown cells 5, 7a, 7b, and the IAAFT family below.
- The literature: Greenwood and Vayanos (RFS 2014): US government debt supply (maturity-weighted
  debt to GDP) predicts higher excess returns of long Treasuries, 1952-2008 `[memory]`; Laubach
  (JEEA 2009): projected US deficits and debt raise long yields; Krishnamurthy and
  Vissing-Jorgensen (JPE 2012): more Treasury supply, smaller convenience yield. All post-war US.
  The cross-country breadth form against the world bond-minus-bill return on 1880-1938 is not in
  them `[memory]`.

## Prior work, and how this differs

| Record | What it measured | Status | How W69 differs |
|---|---|---|---|
| W57 `deficit-premium` (wide-33) | current-account balance (external, private plus public), country equity in USD minus peers, 1977-2023 | dead (t +1.91, wrong sign) | W69's dose is **public** debt (the state's stock, not the external flow), the asset is **government bonds over bills**, the dose a world breadth, the gate 1880-1938 |
| W60 / W63 / W66 (wide-35, infl-memory-xc-1, wide-39) | inflation persistence or uncertainty as a term-premium dose, monthly 10-year bond excess returns 1964-2024 | dead | same outcome family (bond excess over bills), **different dose and channel** (fiscal supply and sovereign risk, not inflation risk), different century |
| W68 `credit-boom-breadth` (wide-41) | share of countries in a private-credit boom, world equity minus bonds, 1889-1938 | dead (t -1.16) | same breadth form and gate era; **different stock (public debt), asset (bonds over bills) and sign (b > 0, a premium)** |
| `debt-ceiling-attrition` (wide-22 G1) | US debt-ceiling standoffs | filtered (F1: X-dates published) | a political calendar, not the debt stock |
| W39 `lev` (jst-gates-1) | bank leverage | dead | banks, not sovereigns |

**Count (argued now).** No earlier record gates a fiscal dose. W57's external-financing premium is
a currency and country-equity premium for funding a current-account deficit (private and public
borrowing from abroad); W60/W63/W66 price inflation risk in the term premium; W68 is private
credit and a crash sign. W69's channel is the **supply of government duration and sovereign
risk** that investors must hold (preferred-habitat supply, Vayanos and Vila; Greenwood and
Vayanos): **a new mechanism**, one gate row (R69 a second row if it runs). 127 mechanisms after
this card on top of W68's count.

## F1 and F2 (the questions of the brief)

**F1: is the dose public and well known at the time?** Partly. Governments published their debt
in budget and accounts in every one of these countries in 1880-1938, and the size of national
debts was a public subject (war debts, the 1920s reparations and debt conferences). The **ratio
to GDP** was not: most of these countries had no official national accounts before the
1930s-1950s; contemporaries scaled debt by revenue or population, and the JST GDP denominators
are later reconstructions. So the stock was public, its exact ratio was not, and its meaning
(a supply or sovereign-risk premium) was argued but not measured. **F1 passes under (b), a risk
premium:** the mechanism is compensation for holding more duration and sovereign risk when more
must be held; knowing the dose does not remove a premium (it is competed down, not front-run).
A forecast from a published statistic that the market under-reacts to (mispricing) would fail
F1; the card does not need that reading.

**Does the payoff need a price, not a level?** The payoff is a price: the realised return of
government bonds over bills (capital gain plus carry), not a macro level. The dose is a level
(debt over GDP), not a function of the bond price, so F2 does not fail outright. But a premium
the market sets should show in a price at the time: a higher required return on bonds is a
steeper yield curve (long rate minus short rate). If the dose works only through that price, the
term spread absorbs it (premium priced, nothing beyond the curve); if it predicts beyond the
spread, the debt level carries information the price did not. As wide-41 left the dividend yield
out of its gate, **the gate here has no term-spread control** (the spread would absorb the
premium reading), and the cell **with** the spread is shown: it is the cell that says whether the
level adds anything to the price, and it decides nothing.

**F2 with controls (-1).** Debt over GDP rises when GDP falls (recessions, deflation: bonds then
rally against bills, bills fall with policy rates) and with deficits that follow bad years; it
falls with inflation (nominal GDP up), which also hurts bonds. Controls fixed now: the world
outcome of years t and t+1, world real GDP growth of t. Shown: world inflation of t+1.

## Score (ideas.md convention: wide-10 columns, wide-11 filters; before any number)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 1 | 2 | 1 | 0 | 1 | 1 | -1 | **5** | 2% |

- **Cause 1:** the outstanding debt must be held by someone (a stock fixed by budgets and law, not
  a mood); the channel is signed (more supply, a higher required return on duration and default
  risk). **Dose 2:** graded share, known at a fixed date. **Post-sample 1:** Greenwood and
  Vayanos end in 2008; JST runs to 2020 (12 years; inside R69 only). **Power 0:** about 46 annual
  overlapping rows, a few fiscal episodes (1890s, WWI aftermath, 1930s): kill-only. **Unseen 1:**
  no run here computed it. **Not killed 1:** no fiscal gate before (above).
- **Competing sign, said now.** High debt has also been resolved by inflation and financial
  repression (Reinhart and Sbrancia 2011; Hall and Sargent): long bonds then lose against bills,
  b < 0. Under the premium reading b > 0. The gate tests b > 0 only (kill-only); a wrong-sign t
  is reported as such and passes nothing.

## Hypothesis and sign (fixed before any number)

When many sovereigns carry debt that is high against their own past, investors must hold more
government duration and default risk at once and cannot diversify it across countries, so the
required return on government bonds over bills rises. **Predicted sign: b > 0** (higher breadth
in year t, higher mean world bond-minus-bill log return over years t+2..t+4). Ranks are taken on
t (the most positive t ranks 1).

## Rule (frozen)

- **Countries (dose):** the 16 with `debtgdp` from 1880 or earlier: AUS, BEL, CAN, CHE, DEU, DNK,
  ESP, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE, USA. Fixed set. (FIN and IRL start 1914 and 1922.)
- **Level:** x(i, t) = `debtgdp`(i, t) as published in JST R6. **No bridging**: a missing year
  stays missing (no flag that year); the history behind later flags holds the observed years
  only.
- **Flag (as-known, past-only percentile):** f(i, t) = 1 if x(i, t) >= the 2/3 quantile (numpy
  default, linear) of the country's own earlier observed values x(i, s), s < t, with at least 10
  of them; else 0; undefined if x(i, t) is missing or fewer than 10 earlier values
  (`wide41.boom_flags` applied to the level).
- **Dose:** B(t) = mean of f(i, t) over the countries with a defined flag; undefined with fewer
  than 8. First flags 1880 (the nine with data from 1870), DEU 1881, JPN 1885, the rest 1890.
- **As known:** debt and GDP of year t are used from mid t+1 (JST values are today's
  reconstructions, not vintages; stated limitation). The first full year after that is **t+2**.
- **Outcome:** Y(s) = equal-weight mean over markets of ln(1 + bond_tr) - ln(1 + bill_rate),
  markets not dropped by `jstgates1.dropped` (war, closure, hyperinflation and interpolated
  years), at least 8 (`wide36.world_mean`). Row for dose year t: **y(t) = mean of Y(t+2), Y(t+3),
  Y(t+4)**, all three required.
- **Controls** (known by the start of t+2): Y(t+1), Y(t), gbar(t) = mean over wide-38's 12
  countries of the log growth of `rgdpmad` at t (all 12 required; wide-41's control). Constant.
  No term-spread control (F1/F2 above).
- **Rows (gate):** dose years t = **1880 .. 1934** with every input defined. Expected: about
  1880-1909 and 1919-1934 (WWI years have no outcome), about 46 rows; the count is printed.
- **Statistic:** OLS of y on B, Y(t+1), Y(t), gbar, constant; t of b with Newey-West (Bartlett)
  **3 lags** (`wide36.fit`, `gatepower.dk_fit`, period = year). b in log points a year per unit
  of B.

## Placebo nulls

- **Why the outcome-forward calendar.** B starts in 1880 with the gate itself (no `debtgdp`
  before 1870, ten years of history per flag), so the ordinary earlier-dose calendar D(t-k) has
  no dose for the gate rows. As in W68, the earlier-dose calendar is formed **outcome-forward**:
  placebo k pairs B(t) for the same gate dose years with the outcome y(t+k) and the controls of
  t+k (`wide41.fit_forward`, the same function and code path as the true t, k = 0). Written
  down: its size on JST-like nulls has not been simulated (wide-41's DEEPER follow-up, not run),
  and W68's forward null was wide (SD 1.50) and off-centre; so the IAAFT family is computed in
  every case and gates by the acf rule.
- **No placebo recreates the real alignment or overlaps a row's own outcome window.** For k >= 3
  the placebo outcome of dose year t (years t+k+2..t+k+4) starts after the real window
  (t+2..t+4) ends, and the placebo dose is always k+2 >= 5 years older than its outcome (k = 0,
  the real lag, is never a placebo; k = 1, 2 are excluded because their windows overlap the real
  one). Across rows a placebo reuses gate outcome years with older doses: that is the
  earlier-dose design. A persistent dose makes B(t) close to B(t+k) for small k, so a small-k
  placebo partly echoes the real pairing: the dry run prints rho_k = corr(B(t), B(t+k)) on each
  placebo's rows (descriptive); the acf rule (below) is the fixed answer to persistence.
- **Shifted family:** k = 3 .. 42 (40). Placebo outcomes run to 1980; rows that fall on missing
  outcome years drop, and each placebo's row count is printed.
- **IAAFT family (`gatenull2.surrogate_doses`, seed 4269):** 40 IAAFT surrogates of B over the
  contiguous dose years 1880-1934 (B is expected defined in every year; checked by an assert).
  **By the acf rule** (gate-null-2, adopted practice): if the lag-1 acf of B over 1880-1934 is
  >= 0.8, IAAFT gates too; below 0.8 it is shown only. 40 phase surrogates are shown.
- **Pass (kill-only):** b > 0, t >= 2, rank of t <= 2 of 41 in every gating family.
- **Smallest honest p:** 1 / 41 = 0.024 from the ranks, and a handful of fiscal episodes in the
  gate: far above the family bar (0.10 / 127 = 0.0008). **Kill-only.** A fail kills the idea; a
  pass only says "not dead yet".

## Replication R69 (fixed now; runs only if W69 passes)

Same rule on dose years **1950 .. 2016** (outcome years to 2020). Placebos: earlier-dose
calendars in the ordinary form, D(t-k), k = 3 .. 42 (B exists from 1880), and 40 IAAFT surrogates
of B over 1950-2016 (seed 4269; gating by the acf rule). Pass: b > 0, t >= 2, ranks <= 2 in the
gating families. Disclosed: Greenwood and Vayanos's US sample (1952-2008) lies inside these years
(one country of 16, a different dose), so R69 is weaker evidence than a fresh sample. If W69
fails, R69 is not run and no number on 1950-2020 is computed.

## Shown cells (not gating; all on the gate rows unless said)

1. With the mean term spread (`ltrate` - `stir`, mean over the outcome markets not dropped) of
   t+1 as a control (does the level add to the price?).
2. No controls.
3. One-year outcome Y(t+2) (NW 2).
4. Dose: breadth of the 5-year change of x in its own top tercile (fiscal expansion, not level;
   same flag rule on x(t) - x(t-5)).
5. Dose: flag against the past 30 observed years only (rolling, at least 10), not the expanding
   past (takes out most of a pre-war / interwar step).
6. Dose: the 9 countries with `debtgdp` from 1870 only (no entries into B; at least 7).
7. Pre-war dose years 1880-1909 and interwar dose years 1919-1934 alone.
8. With world inflation (mean over the outcome markets of the log change of `cpi`) of t+1 as a
   control.
9. Without the countries `smoothscreen1` classes `smoothed` in 1871-1913 or 1914-1949 (unbridged
   series).
10. Channel check: corr of B(t) with the mean term spread of t+1, dose years 1880-1934 (the
    supply story's first link: a stretched sovereign set should go with steeper curves).

## Diagnostics (descriptive, printed in the dry run before the real run)

- Rows, countries per year in B, B's mean, SD, lag-1 acf (decides the IAAFT role, written down
  before the real run), |end - start| / SD, rho_k for k = 3..42, placebo row counts.
- `smoothscreen1` on each of the 16 unbridged `debtgdp` series in 1871-1913, 1914-1949,
  1950-1984, 1985-2020 (missing years stay NaN). Treatment fixed now: the gate uses all 16; shown
  cell 9 drops the pre-1950 `smoothed` ones.
- Regime line `gatenull6.dry_run_line` (cut 2009; n/a expected: no gate row after 1938). Also
  printed, descriptive: the same function with the cut at 1914-01-01 and 12 rows a side. If it
  FLAGs (the step alone favours b > 0), a positive gate t is read against cells 5, 7a and 7b.

## Process

Dry run (`DRY=1`: counts, screen, acf, rho_k, regime lines only; no b or t), then one real run.
Code `research/lib/wide42.py` and offline tests `tests/test_wide42.py` pushed before the first
run. Statistics only in the repo (JST licence). New downloads: none (JST R6 cached by
data-long-4).
