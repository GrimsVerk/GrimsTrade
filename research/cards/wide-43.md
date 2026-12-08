# wide-43 card: W71 `contraction-prevalence`, the share of economies with rising unemployment as a world bad-times dose for world equity over bills (gate 1951-2016, replication 1905-1934)

Lane `wide-43` (WIDER), written 2026-12-02 (UTC) **before any value of the dose or of the
outcome on the gate rows was read** (card pushed first; the commit time is in git). From
wide-35's unpicked candidate K4 (`research/wide-35.md`, Step 2; next-steps item 16(e)).

Gate id **W71**, replication **R71**. `main`'s `gate-null.md` ends at W69; W70 is reserved for
lane zc-curve-1 (PR #303, open, in progress), so this card takes W71 and keeps it whatever order
the PRs land in. W67 is unused.

## What was seen before this card (disclosed)

- **No value of JST `unemp` has been read in this repo before** (grep of `research/`, `src/`,
  `tests/` for `unemp`: only wide-35's K4 row and US `BLS LNS14000000` features in macro-1 / rl-1, which
  are US monthly, not JST). For this card: **presence only** of `unemp` and `eq_tr` by country
  (first and last year, missing years; no value). `unemp`: GBR, NLD 1870; DNK 1874; DEU 1887
  (missing 1940-45); USA 1890; FRA 1895 (missing 1914-20, 1940-49); AUS 1901; NOR 1904
  (1942-45); SWE 1911; CHE 1913; CAN 1916; FIN 1920 (1939-49); BEL 1921 (1940-44); ITA 1919
  (1940-46); JPN 1930 (1939-47); ESP 1933 (1936-38); PRT 1953; IRL 1960; all end 2020.
  `eq_tr`: 16 markets (no CAN, IRL), all from 1900 or earlier, JPN missing 1946-47.
- **Why a post-1950 gate.** Before 1913 at most 8-9 countries have `unemp` (5 before 1895), and
  the pre-war rates are reconstructions from trade-union records for most of them; a gate on
  dose years before 1939 would rest on about 21 rows (dose years 1905-1909 and 1919-1934) of a
  thin, changing set. The brief's fallback applies: the gate is post-war, the pre-war years are
  the replication (fixed below, run only on a pass).
- **The outcome was read before.** The JST world equity-over-bill return on 1950-2020 entered
  W62 (`cycle-sync`, wide-36: one-year outcome Y(t+2), 69 rows, t -0.21) and its 1880-1980 years
  entered W68's cell 4 and forward placebos. No dose built from unemployment has been set
  against it.
- **From general knowledge, before any number (a stated expectation, not a reading):** the share
  of economies with rising unemployment spikes in world recessions (1958, 1974-75, 1980-82,
  1991-93, 2001-03, 2008-09) and is low in the 1950s-60s booms and 1990s/2000s expansions; it is a
  change-based dose, so its lag-1 acf is likely low (below 0.8: IAAFT shown, not gating) and a
  slow era step is less likely than for a level dose. Equity rebounds after world recessions
  often come in the first year after the trough (1975, 1983, 2009), which the gate's one-year
  publication lag skips; the gate may therefore miss the rebound and see the later years only.
- The literature `[memory]`: Fama and French (1989) and Campbell and Cochrane (1999): expected
  returns are high in bad times (countercyclical premium); Cooper and Priestley (2009): the
  output gap predicts returns, also internationally; Rapach, Strauss and Zhou (2013): US returns
  lead international ones. None uses the cross-country **prevalence** of rising unemployment.

## Mechanism and count (decided now)

The channel is the **countercyclical risk premium**: in bad times marginal utility is high and
risk-bearing capacity low, so required equity returns rise (habit, Campbell-Cochrane). This is
**W38's mechanism** (`consumption-cycle`, jst-gates-1: a JST consumption cycle as a bad-times
dose for equity over bills), under which W59 (`income-growth`, wide-34) is already counted. W71
is a new dose for it (the world prevalence of rising unemployment, an epidemiologist's count, not
a mean), not a new channel. Checked against the others named in the brief:

| Record | Channel | Same as W71? |
|---|---|---|
| W38 `consumption-cycle` (jst-gates-1) | bad times (low consumption against trend) raise the equity premium | **yes: W71 counted here** |
| W59 `income-growth` (wide-34, counted under W38) | the same with household income growth on a panel | same mechanism |
| W51 `card-credit`, W53, W68 (credit) | credit expansion foretells lower returns (premium low in booms, or neglected crash risk) | no: a credit stock and a crash sign; W71 is a real-activity bad-times dose with b > 0 |
| W61 `claims-slowing` (wide-35) | persistence (AC1) of US claims shocks as a premium | no: a persistence statistic of one country, not the breadth of rising unemployment |
| W62 `cycle-sync` (wide-36) | synchronised cycles diversify worse | no: phase alignment, not the share in contraction |
| W35 `solar-max-recession` | a sunspot cycle forecasting recessions | no |

**Count after this gate (on `main` after W69): 127 mechanisms (unchanged), 29 tested by a
strategy, 67 gates** (68 if R71 runs); W70 adds its own row when it lands.

## F1 and F2

**F1:** post-1950 national unemployment rates are public monthly statistics, so the dose is
public at the time. F1 passes only under **(b), a risk premium**: knowing that many economies
are in contraction does not remove the compensation for bearing risk then (it is competed down,
not front-run). A reading where the market under-reacts to published unemployment news (a
forecast from public data) fails F1 and is not what the card tests.

**F2 with controls (-1):** unemployment does not follow the equity price, but both follow the
cycle; falling markets and rising unemployment come together, and low prices alone predict high
returns (dividend-yield / price-reversal channel). Controls fixed now: the world outcome of years
t and t+1 and world real GDP growth of t (the convention of W68 / W69). Shown: the mean JST
dividend-price ratio `eq_dp` of t+1 (if the dose works only through prices, this absorbs it).

## Score (ideas.md convention; carried from wide-35 and re-scored for this design)

| Cause | Dose | Post-sample | Power | Unseen | Not killed | F2 cost | Score | Prior |
|:-:|:-:|:-:|:-:|:-:|:-:|:-:|---:|---:|
| 1 | 2 | 1 | 0 | 1 | 0 | -1 | **4** | 1% |

wide-35 scored K4 5 with Power 1; for this design Power is 0 (66 overlapping annual rows, about
six world recessions: kill-only), so **4**. Not killed 0: W38 and W59, the same mechanism, are
dead. Gated because the lead assigned it (queue 16(e)), not because it beat other ideas.

## Hypothesis and sign (fixed before any number)

When a larger share of the world's economies have rising unemployment in year t (bad times are
widespread, so they cannot be diversified across countries), the required return on world
equity over bills is higher, so realised world equity-over-bill returns over the following years
are higher. **Predicted sign: b > 0** (higher prevalence in year t, higher mean world
equity-over-bill log return over years t+2..t+4). Ranks are taken on t (the most positive t
ranks 1). A wrong-sign t (deepening bad times, momentum) passes nothing.

## Rule (frozen)

- **Countries (dose):** the 16 with `unemp` in 1950 or earlier and through 2020: AUS, BEL, CAN,
  CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, SWE, USA. Fixed set. (PRT from 1953 and
  IRL from 1960 only in shown cell 6.)
- **Flag:** f(i, t) = 1 if `unemp`(i, t) > `unemp`(i, t-1) (strictly rising, percentage points,
  as published in JST R6), 0 if not; undefined if either year is missing. **No bridging.**
- **Dose:** B(t) = mean of f(i, t) over the countries with a defined flag; undefined with fewer
  than 8 (`wide41.breadth`).
- **As known:** unemployment of year t is used from mid t+1 (JST values are today's revised
  series, not vintages; a one-year lag, as W68 / W69). The first full year after that is **t+2**.
- **Outcome:** Y(s) = equal-weight mean over markets of ln(1 + `eq_tr`) - ln(1 + `bill_rate`),
  markets not dropped by `jstgates1.dropped` (war, closure, hyperinflation and interpolated
  years), at least 8 (`wide36.world_mean`). Row for dose year t: **y(t) = mean of Y(t+2), Y(t+3),
  Y(t+4)**, all three required (`wide41.window_mean`).
- **Controls** (known by the start of t+2): Y(t+1), Y(t), gbar(t) = mean over wide-38's 12
  countries of the log growth of `rgdpmad` at t (all 12 required) (`wide41.controls`). Constant.
- **Rows (gate):** dose years t = **1951 .. 2016** with every input defined (outcome years to
  2020). Expected 66 rows; the count is printed.
- **Statistic:** OLS of y on B, Y(t+1), Y(t), gbar, constant; t of b with Newey-West (Bartlett)
  **3 lags** (`wide36.fit`, period = year). b in log points a year per unit of B.

## Placebo nulls (clean offsets only)

- **Shifted family (earlier-dose calendars, gating):** placebo k fits y(t) on B(t - k) for the
  same gate rows, k = **3 .. 42** (40), controls of t (`wide36.fit(..., shift=k)`, the same
  function and code path as the true t, k = 0). B exists from 1905 (the fixed 16, at least 8
  flags), so placebo doses reach back to 1909; rows whose B(t - k) is undefined drop and each
  placebo's row count is printed. Disclosed: placebo doses before 1950 come from fewer countries
  (8-12) and include the two wars and the 1930s.
- **No placebo re-creates the real alignment.** The real pairing is B(s) with outcome years
  s+2..s+4. Placebo k pairs B(s) (s = t - k) with outcome years s+k+2..s+k+4, which for k >= 3
  start after the real window ends: no placebo pairs any dose year with any year of its own real
  outcome window (k = 1, 2 are excluded for that reason; k = 0 is the true fit). Across rows a
  placebo reuses gate outcome years with older doses: that is the earlier-dose design. A dose
  with a business cycle may resemble its own past at some k (an echo through the dose's own
  autocorrelation, not a re-pairing with its outcome): the dry run prints rho_k =
  corr(B(t), B(t - k)) on each placebo's rows (descriptive). For a kill-only gate an echo makes a
  high rank harder, not easier.
- **IAAFT family (`gatenull2.surrogate_doses`, seed 4371):** 40 IAAFT surrogates of B over the
  contiguous dose years 1951-2016 (asserted contiguous). **By the acf rule** (gate-null-2): if the
  lag-1 acf of B over 1951-2016 is >= 0.8, IAAFT gates too; below 0.8 it is shown only. 40 phase
  surrogates (same seed) are shown. Surrogates keep B's spectrum and randomise its timing; they
  are not shifted copies of B and cannot line up with the outcome except by chance.
- **Pass (kill-only):** b > 0, t >= 2, rank of t <= 2 of 41 in every gating family.
- **Smallest honest p:** 1 / 41 = 0.024 from the ranks, about six world recessions in the gate:
  far above the family bar (0.10 / 127 = 0.0008). **Kill-only.** A fail kills the idea under
  this design; a pass only says "not dead yet" and sends it to R71.
- **Panel convention (#284) does not apply:** this is a single world series with a Newey-West
  t, not a cross-country panel with a Driscoll-Kraay t.

## Replication R71 (fixed now; runs only if W71 passes)

Same rule on dose years **1905 .. 1934** (outcome years to 1938; WWI outcome years drop), with
the flag computed for **all 18 JST countries with `unemp`** (the fixed 16 plus PRT and IRL, which
have no pre-war data, so in effect the countries with data then), at least 8 flags. Expected
about 21 rows (1905-1909, 1919-1934). Placebos: the **outcome-forward** earlier-dose calendar of
W68 / W69 (`wide41.fit_forward`, k = 3 .. 42, B(t) of the same dose years against y(t + k) and
the controls of t + k; outcome years reach 1980; no dose exists far enough before 1905), and 40
IAAFT surrogates of B over 1905-1934 (seed 4371; gating by the acf rule; B asserted contiguous).
Pass: b > 0, t >= 2, ranks <= 2 in the gating families. Disclosed now: about 21 rows, thin
pre-war coverage (8-9 countries before 1913), union-based rates: weak evidence either way. If
W71 fails, R71 is not run and no b or t on 1905-1934 is computed.

## Shown cells (not gating; on the gate rows unless said)

1. With the mean `eq_dp` (over the outcome markets not dropped) of t+1 as a control (does the
   dose add to the price?).
2. No controls.
3. One-year outcome Y(t+2) (NW 2).
4. One-year outcome Y(t+1) (NW 2). **Timing caveat:** the annual mean of year t needs December's
   rate, published in January-February of t+1, so this cell has one to two months of look-ahead
   at the start of t+1; it shows whether the effect sits in the rebound year the gate skips, and
   decides nothing.
5. Dose: the cross-country mean change of `unemp` (pp) over the same 16 (the mean, not the
   prevalence; same rows).
6. Dose: all 18 countries (PRT from 1954, IRL from 1961).
7. Without the gbar control (Y(t+1), Y(t) only).
8. Dose years 1951-1983 and 1984-2016 alone.
9. Without the countries `smoothscreen1` classes `smoothed` in 1950-1984 or 1985-2020
   (unbridged `unemp` levels).
10. Channel check: corr of B(t) with gbar(t) on dose years 1951-2016 (the first link: rising
    unemployment breadth should go with low world growth).

## Diagnostics (descriptive, printed in the dry run before the real run)

- Rows, countries per year in B, B's mean, SD, lag-1 acf over 1951-2016 (decides the IAAFT
  role, written down before the real run), |end - start| / SD, rho_k for k = 3..42, placebo row
  counts.
- `smoothscreen1` on each of the 16 unbridged `unemp` level series in 1871-1913, 1914-1949,
  1950-1984, 1985-2020 (missing years stay NaN). Treatment fixed now: the gate uses all 16; shown
  cell 9 drops the post-1950 `smoothed` ones.
- Regime line `gatenull6.dry_run_line` (cut 2009; expected n/a: about 10 rows from 2009).
- **Era line (descriptive, from lane annual-size-1's warning, #302):** on slow annual outcomes the
  NW t alone means little, and a dose step that matches an outcome era shift gives false passes
  even under both families. The dry run prints the same function with the cut at **1974-01-01**
  (outcome years; the end of the post-war boom) and 12 rows a side, and the dose's and the
  outcome's means on rows before and after. If it FLAGs (the step alone favours b > 0), a
  positive gate t is read against shown cell 8 (each era alone). The line never changes the
  verdict; no kill rule is added beyond the convention.

## Process

Dry run (`DRY=1`: counts, screen, acf, rho_k, regime and era lines only; no b or t), then one
real run. Code `research/lib/wide43.py` and offline tests `tests/test_wide43.py` pushed before
the first run. Statistics only in the repo (JST licence). New downloads: none (JST R6 cached by
data-long-4).
