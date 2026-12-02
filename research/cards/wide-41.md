# wide-41 card: W68 `credit-boom-breadth`, the share of countries in a credit boom as a world equity-minus-bond crash dose (gate 1889-1938, replication 1950-2016)

Lane `wide-41` (WIDER), written 2026-12-02 (UTC) **before any value of the dose or of the
outcome on the gate rows was read** (card pushed first; the commit time is in git). From wide-38's
follow-up (`research/wide-38.md`, #286) and survey-8's parked row `credit-boom-leverage`.

Gate id **W68**, replication **R68**. `main`'s `gate-null.md` ends at W65; open PR #291 (wide-39)
uses W66 and wide-40 may take W67 (lead's brief), so this card takes W68. If the ids land in
another order, the merging lead renumbers; the card keeps W68.

## What was seen before this card (disclosed)

- **The pointer (post hoc).** wide-38's channel check: on dose years 1910-2015, the alignment of
  credit cycles *at the boom phase* (Re of the Kuramoto order parameter) correlated +0.30 with the
  number of the 12 countries with a JST systemic crisis starting in t+1..t+3; its shown return
  cell (Re as a dose, world equity minus bonds of t+2, dose years **1952-2017**) had t -1.66, the
  crash sign. That pointer is why this card exists. Its return cell used **1952-2017**; its crisis
  correlation spanned 1910-2015 (crisis counts, not returns). So **the gate is put on 1889-1938**,
  where no world credit dose has been set against world returns in this record, and the replication
  on 1950-2016, where the pointer was seen (the replication is therefore weaker evidence, said
  now).
- Other reads of JST R6 (CC BY-NC-SA 4.0, cached by data-long-4): equity, bond and bill returns
  (insure-1870-1, jst-autocorr-1/2, jst-gates-1 W38 1904-1947 consumption and W39 `lev`, W64
  country reversal 1880-1977); R53 (household credit `thh`/`gdp`, **demeaned by year**, local
  relative returns, outcome years 1880-1977): the world component this card uses was removed
  there. W65 (wide-38): credit-cycle synchronisation 1952-2017; its world credit-level control
  `cbar` was never reported on its own. jst-credit-smooth-1 (#287, open): JST `tloans` is not
  benchmark-interpolated; screen the **unbridged** series and count bridged years separately.
- For this card: presence counts only (first and last year, missing years; no value) of `tloans`
  and `gdp` by country and of markets per year with `eq_tr`, `bond_tr` and `bill_rate` after the
  jst-gates-1 drop list. Results: `tloans`/`gdp` from 1870-1880 without gaps for CAN, CHE, DNK,
  FIN, ITA, SWE (1871), GBR and USA (1880); AUS (missing 1946-47), DEU (1921-23, 1941-45), JPN
  (from 1875, missing 1945, ends 2017), NOR (1940-45). Equity-and-bond markets: 7-12 a year
  1871-1899, 16 in 1900-1913, **none 1914-1918** (all dropped as war years), 14-16 in 1919-1938,
  none 1939-1945, 10-16 from 1946.
- The literature saw these years with a country-level dose: Davis and Taylor (binned table
  1870-1913), Baron and Xiong (bank equity 1920-2012). The world-breadth series against the world
  equity-minus-bond return is not in either `[memory]`.

## The F1 dispute, and how this card avoids it

**The dispute (survey-8, row 3; `ideas.md` `credit-boom-leverage`).** Low equity returns after
credit booms have two readings. (i) **Premium** (Davis and Taylor; Krishnamurthy and Muir;
Lopez-Salido, Stein and Zakrajsek): booms happen when risk appetite is high, so the required
premium is low; F1 (b) passes, because an aggregate premium is earned on public information and
the world market must be held by someone (it is competed down, not front-run away). (ii)
**Neglected crash risk** (Baron and Xiong 2017): investors under-price the crash risk a published
credit statistic reveals; that is a forecast of a fall from public data, which fails F1 (wide-21
S11 `paris-law-credit`; wide-35/36 did not gate their crash readings). The literature does not
settle which, and survey-8 left F1 contested.

**How this card avoids it (decided before any number).**

1. **Both readings predict the same sign on the gate.** High breadth, lower world equity-minus-bond
   return (b < 0). The gate is **kill-only** (below), and a kill-only gate can only kill. A fail
   closes the idea under **both** readings, so the dispute does not need settling for a fail.
2. **The gate sample is one where F1's worry cannot operate.** F1 exists because a market prices a
   dose once the dose is published. In 1889-1938 this dose was not public in any form: most of
   these countries had no official national accounts (GDP) before the 1930s-1950s (the JST
   GDP series are later reconstructions), cross-country credit-to-GDP series were assembled by
   Jorda, Schularick and Taylor in the 2010s, and the meaning of a credit gap (Borio and Lowe
   2002; Basel III 2010; Schularick and Taylor 2012) was not known. So even the mispricing
   reading could not have been arbitraged away there; the gate tests whether the effect existed
   at all.
3. **To avoid gating a valuation proxy, the gate has no dividend-yield control.** Under the
   premium reading the dividend yield would absorb the effect; under the neglect reading it would
   not. Only the specification without a valuation control predicts b < 0 under both readings,
   so that is the gate. The cell **with** the mean dividend yield is shown (it is the cell that
   separates the readings) and decides nothing.
4. **What a pass would not mean.** A pass says "not dead yet" only. It does **not** lift F1 for a
   strategy: the dose is public today (BIS credit gaps, quarterly) and its meaning is known, so a
   strategy card would need the premium reading. R68 (1950-2016) is also mostly before the
   publicity (before 2002), so it cannot settle F1 either; a strategy card would have to argue it
   on post-2002 data, which has too few independent booms (survey-8: dead on power). Said now: **the
   best case of this card is a closed question, not a strategy.**

If the lead or a reviewer rejects point 2 (a pre-publicity sample does not excuse an F1 failure),
this card is a written negative on F1 and its number is descriptive only.

## Prior work, and how this differs

| Record | What it measured | Status | How W68 differs |
|---|---|---|---|
| W51 `card-credit` (wide-32) | US revolving consumer-credit growth, US market | dead (t -0.42) | one country, household consumer credit, 12-month horizon |
| W53 `hh-credit`, R53 | own three-year household credit change, **demeaned across markets** | W53 kill-only pass, killed by R53 (JST 1880-1977, t +0.73) | W68 is the **world common component** that W53/R53 removed: the share of countries booming at once |
| W54 `corp-credit` | own business credit change, demeaned | dead (t -1.20) | as above |
| W65 `fincycle-sync` (wide-38) | phase-agnostic alignment of credit cycles, premium sign b > 0 | dead (t +1.13) | W68 counts **booms** (a level state, top tercile of own history), not phase alignment, and its sign is the crash sign; gate years 1889-1938, not 1952-2017 |
| `credit-boom-leverage` (survey-8) | country credit boom, country returns | parked, F1 contested | world breadth, world returns; F1 handled above |

**Count (argued now).** The mechanism is W51's (W53's): credit expansion foretells lower equity
returns (bank losses, crises). Total bank loans are the sum of W53's household and W54's business
credit, and the world breadth is a new dose of the same mechanism, as W65 was a second dose of
W62's and W63 of W60's. So W68 counts **under W51's mechanism**: no new mechanism, one gate row
(and R68 a second row if it runs).

## Score (ideas.md convention: wide-10 columns, wide-11 filters; before any number)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 1 | 2 | 1 | 0 | 0 | 0 | -1 | **3** | 1% |

- **F1**: see above (kill-only on a pre-publicity sample; contested for any strategy).
- **F2** with controls: credit to GDP grows after asset-price rises (collateral) and the GDP
  denominator falls in recessions; controls: the world outcome of years t and t+1, world real GDP
  growth of t.
- **Cause 1**: one signed channel (many booms at once, many banking crises at once, equities fall
  against government bonds; Schularick and Taylor 2012; Jorda, Schularick and Taylor 2011).
  **Dose 2**: graded share, known at a fixed date. **Post-sample 1**: Greenwood, Hanson, Shleifer
  and Sorensen (JF 2022) report the credit-crisis link out of sample `[memory]`. **Power 0**: 37
  annual rows with about four crisis clusters (1890-93, 1907-08, 1920-21, 1929-31): kill-only.
  **Unseen 0**: the sources used these years with a country dose. **Not killed 0**: the
  mechanism died twice on the relative panel (W53/R53, W54). Score 3, below the pick line; gated
  because the run lead asked.

## Hypothesis and sign (fixed before any number)

When many countries are in a credit boom at once, banking crises come together and cannot be
diversified across countries; world equities then do worse than government bonds over the next
years. **Predicted sign: b < 0** (higher breadth in year t, lower mean world equity-minus-bond log
return over years t+2..t+4). Ranks are taken on t (the most negative t ranks 1).

## Rule (frozen)

- **Countries (dose):** AUS, CAN, CHE, DEU, DNK, FIN, GBR, ITA, JPN, NOR, SWE, USA (wide-38's 12,
  credit to GDP from 1880 or earlier). Fixed set.
- **Level:** L(i, t) = ln(tloans(i, t) / gdp(i, t)). **No bridging**: a missing year stays missing.
- **Gap (one-sided, as-known):** at each year t, run the Hodrick-Prescott filter with
  lambda = 400,000 / 4^4 = 1,562.5 (Basel's quarterly 400,000 scaled to annual data by Ravn and
  Uhlig) on L(i, s) over the **contiguous run of observed years ending at t**, and take
  gap(i, t) = L(i, t) - trend(i, t) at the last point. The run must hold at least 10 years, so
  the gap restarts 10 years after any missing year (DEU after 1923 and 1945, NOR after 1945, AUS
  after 1947, JPN after 1945).
- **Boom flag:** f(i, t) = 1 if gap(i, t) >= the 2/3 quantile (numpy default, linear) of the
  country's own earlier gaps gap(i, s), s < t (each computed as of its own year s), with at least
  10 earlier gaps; else 0; undefined if gap(i, t) is undefined or fewer than 10 earlier gaps.
- **Dose:** B(t) = mean of f(i, t) over the countries with a defined flag; undefined with fewer
  than 8.
- **As known:** credit and GDP of year t are used from mid t+1 (JST values are today's
  reconstructions, not vintages; stated limitation). The first full year after that is **t+2**.
- **Outcome:** Y(s) = equal-weight mean over markets of ln(1 + eq_tr) - ln(1 + bond_tr), markets
  not dropped by `jstgates1.dropped`, at least 8 (wide-38's `world_mean`). Row for dose year t:
  **y(t) = mean of Y(t+2), Y(t+3), Y(t+4)**, all three required.
- **Controls** (known by the start of t+2): Y(t+1), Y(t), gbar(t) = mean over the 12 of the log
  growth of `rgdpmad` at t (all 12 required). Constant. No valuation control (F1 point 3).
- **Rows (gate):** dose years t = **1889 .. 1934** with every input defined. Expected: 1889-1909
  and 1919-1934 (outcome windows inside 1891-1913 and 1921-1938; WWI years have no outcome), about
  37 rows.
- **Statistic:** OLS of y on B, Y(t+1), Y(t), gbar, constant; t of b with Newey-West (Bartlett)
  **3 lags** (three-year overlapping outcome; `gatepower.dk_fit`, period = year). b in log points
  a year per unit of B.

## Placebo nulls

- **Shifted family (gating):** earlier-dose calendars, k = 3 .. 42 years (40). B is defined only
  from about 1889, so no dose exists before the gate; the earlier-dose calendar is formed
  outcome-forward instead: placebo k pairs B(t) for the same gate dose years with the outcome
  y(t+k) and controls of t+k (`wide36.fit` on years t+k with `shift=k`, the same function and
  code path as the true t). The placebo dose always ends k+2 years before its outcome starts
  (gate-null step 1: earlier doses only, credit can answer prices). Placebo outcomes run to 1980;
  rows that fall on war years drop (W29/W32 convention), and each placebo's row count is printed.
- **IAAFT family (`gatenull2.surrogate_doses`, seed 4168):** 40 IAAFT surrogates of B over the
  contiguous dose years 1889-1934. **By the acf rule** (gate-null-2, adopted practice): if the
  lag-1 acf of B over 1889-1934 is >= 0.8, IAAFT gates too; below 0.8 it is shown only. 40 phase
  surrogates are shown.
- **Pass (kill-only):** b < 0, t <= -2, rank of t <= 2 of 41 in every gating family.
- **Smallest honest p:** 1 / 41 = 0.024 from the ranks, and about four independent crisis clusters
  in the gate: far above the family bar (0.10 / 126 = 0.0008). **Kill-only.** A fail kills the
  idea; a pass only says "not dead yet".

## Replication R68 (runs only if W68 passes)

Same rule on dose years **1950 .. 2016** (outcome years to 2020; JPN's flag ends 2017). Placebos:
earlier-dose calendars in the ordinary form, D(t-k), k = 3 .. 42 (B exists from about 1889), and
40 IAAFT surrogates of B over 1950-2016 (gating by the acf rule as above). Pass: b < 0, t <= -2,
ranks <= 2 in the gating families. Disclosed: the pointer was seen on these years (weaker
evidence). If W68 fails, R68 is not run and no number on 1950-2016 is computed.

## Shown cells (not gating; all on the gate rows unless said)

1. With the mean dividend yield `eq_dp` of t+1 as a control (separates the readings: the premium
   reading predicts b shrinks toward 0, the neglect reading does not).
2. No controls.
3. One-year outcome Y(t+2) (NW 2 lags).
4. Outcome: world equity over bills (ln(1 + eq_tr) - ln(1 + bill_rate)).
5. Dose form of Schularick and Taylor: breadth of the 5-year change of L in its own top tercile
   (same flag rule on d(i, t) = L(t) - L(t-5)).
6. All JST countries with a flag (up to 17; same rules, at least 8).
7. Pre-war rows (1889-1909) and interwar rows (1919-1934) alone.
8. Without rows whose outcome window touches 1929-1932.
9. Without the countries `smoothscreen1` classes `smoothed` in 1881-1913 or 1914-1949 (unbridged
   series).
10. Channel check: corr of B(t) with the number of the 12 with a JST crisis start (`crisisJST`) in
    t+1..t+3, dose years 1889-1935.

## Diagnostics (descriptive, printed in the dry run before the real run)

- Rows, countries per year in B, years lost to restarts (bridged years used: **0**), B's mean,
  SD, lag-1 acf (decides the IAAFT role, written down before the real run), |end - start| / SD.
- `smoothscreen1` on each of the 12 unbridged ln(tloans/gdp) series in 1871-1913, 1914-1949,
  1950-1984, 1985-2017 (missing years stay NaN). Treatment fixed now: the gate uses all 12; shown
  cell 9 drops the pre-1950 `smoothed` ones.
- Regime line `gatenull6.dry_run_line` (cut 2009; n/a expected: no gate row after 1938). Also
  printed, descriptive: the same function with the cut at 1914-01-01 and 12 rows a side.

## Process

Dry run (`DRY=1`: counts, screen, acf, regime lines only; no b or t), then one real run. Code
`research/lib/wide41.py` and offline tests `tests/test_wide41.py` pushed before the first run.
Statistics only in the repo (JST licence). New downloads: none.
