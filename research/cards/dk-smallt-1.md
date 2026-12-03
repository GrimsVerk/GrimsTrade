# Card dk-smallt-1: small-T corrections for the panel gates' Driscoll-Kraay t (fixed-b Bartlett critical values, t with T - 1 or T - k degrees of freedom, a wild bootstrap by period) simulated on W38's and W39's designs, W53's for contrast

Lane `dk-smallt-1` (2026-12-03, UTC; DEEPER methods lane, **descriptive only**; follow-up 2 of
w38-anatomy-2, PR #308). No strategy, no backtest, no gate, no re-scoring, no verdict change, no
count change. Any rule change this lane finds is **proposed, not adopted**. **Card written and
pushed before any number of this lane is computed.**

## Question

w38-anatomy-2 found that on an iid outcome every dose family gives P(|t| >= 2) of 8.7-9.4% with
W38's design (Driscoll-Kraay with 2 Bartlett lags on 30 annual outcome years): the short DK
panel is oversized by itself, before any shared-timing effect. Do the standard small-T
corrections bring that floor back to 5%, what do they cost in power, and does the S-null kill
condition adopted after #284 (`docs/DECISIONS.md`, 2026-12-02: true |t| must exceed the 95% |t|
of a shared-phase null of the gate's own dose) remain needed on top of them?

## Designs (each gate's real rows, controls, dummies and DK lags; no gate is re-run)

| Design | rows | markets | periods with rows T | DK lags L | non-dummy columns | dose |
|---|---:|---:|---:|---:|---:|---|
| W38 `consumption-cycle` (JST annual, `jstgates1.stat`) | 355 | 14 | 30 (outcome years 1904-1947, gaps) | 2 | 4 (dose, 3 controls) | Hamilton consumption cycle, own z-score |
| W39 `bank-capital-premium` (JST annual, `jstgates1.stat` with crisis control) | 1,285 | 16 | 88 (1925-2020, gaps) | 2 | 5 (dose, 4 controls) | bank leverage dose |
| W53 `hh-credit` (BIS quarterly, `gatenull5.dk_t`) | 3,114 | 21 | 187 | 6 | 3 (dose, 2 controls) | household credit gap, demeaned by quarter |

W38 and W39 are loaded through `panelsnull2.load_gate` (imported) and their design captured from
one call of the gate's own fit (`paneltdrop1.capture_design`); the statistic is then
`gatenull5.dk_t` on a `gatenull5.Panel` built from that design (dose column, the other columns
as controls and dummies, periods = outcome years): Frisch-Waugh on the same columns, the same
Bartlett weights over calendar distance, empty years kept as zero scores. W53 through
`paneldksize1.load_gate`. **Stop rule:** before any draw, each design must reproduce its record
(W38 t -1.8753, 355 rows; W39 +0.1734, 1,285; W53 -2.7122, 3,114) within 1e-6, and the first
1,000 S draws regenerated from the earlier lanes' seeds must give the stored t's
(`panel-snull-2/W38-S.npz`, `W39-S.npz`, `panel-dk-size-1/W53-S.npz`) within 1e-8 on the real
outcome. A design that fails gets no cells.

## Cells (2,000 draws each; draw j of a dose column meets outcome draw j)

Doses:
- **S**: shared-phase surrogates of the gate's own dose (`paneldksize1.shared_phase`, imported;
  W38 and W39 not demeaned, W53 demeaned by quarter, as the earlier lanes). Draws 1-1,000 are
  exactly panel-snull-2's (seeds `[1442, 0|1, 1]`) and panel-dk-size-1's (`[7474, 0, 1]`), draws
  1,001-2,000 continue the same streams.
- **I**: an iid N(0, 1) value per row.

Outcomes (on the gate's rows; controls stay the real ones):
- **O1** iid N(0, 1) per row.
- **O2** AR(1) with rho 0.5 per market on the period grid, independent across markets,
  stationary start.
- **O0** the real outcome (shown; the cell where #284's and panel-snull-2's oversizing lives).
  **No real dose at the real alignment**: only S and I doses meet the real outcome. Alignment
  check (shown before the rates): the pooled within-market correlation of each S draw with the
  real dose (`panelsnull2.pooled_corr`); draws with |corr| >= 0.95 would be dropped and
  counted.

So six cells per design: S x O1, S x O2, S x O0, I x O1, I x O2, I x O0.

## Tests (all on the same DK t; two-sided, nominal 5%)

- **t2**: |t| >= 2 (what the gates use; their one-sided "t past 2 on the predicted side" is half
  of this rate under a symmetric null).
- **z**: |t| >= 1.96 (shown).
- **(a) FB**: fixed-b Bartlett critical value from `grimstrade.forward._ref` (imported: Kiefer
  and Vogelsang 2005 with bandwidth M = L + 1 and b = M / T, T = periods with rows; c = 1 - b +
  b^2 / 3, nu = 1.5 / b; reject when |t| sqrt(c) >= t_nu(0.975), `forward.t_ppf`). Shown beside
  it, **FBs**: the fixed-b asymptotic critical value by simulation (iid N(0, 1) scores of length
  1,000, mean removed, Bartlett with M = round(b x 1,000), 100,000 paths, 97.5% of |t|), as a
  check on the Student-t approximation.
- **(b1) T1**: |t| >= t_{T-1}(0.975). **(b2) Tk**: |t| >= t_{T-k}(0.975) with k = the non-dummy
  columns + 1 (W38 T - k = 25, W39 82, W53 183).
- **(c) WB**: wild bootstrap clustered by period, restricted (null b = 0 imposed: residuals of
  the outcome on controls and dummies only), Rademacher weights per period, B = 399, bootstrap-t
  on |DK t|: reject when |t| exceeds the 95% quantile of the 399 |t*| (computed exactly by
  Frisch-Waugh: b* = g'w / x'x with g the per-period score sums; the controls' projection is
  applied to each w). Seeds below.

## Power (planted effect, carded)

Per cell, y = y0 + beta x with **beta = 2.8 x the SD of b over that cell's 2,000 null draws**
(so a test that knew the true SD of b would have 80% two-sided power at 5%; adding beta x leaves
the DK residuals unchanged, so the t moves by beta / se; WB is re-run on the new restricted
residuals). Reported per test: power, and **size-adjusted power** (|t| above the cell's own null
95% |t|: the best this t can do at an exact 5%).

## The S-null kill condition on top (nested, 500 draws per S cell)

For the first 500 draws of each S cell (null and planted), 399 S surrogates **of that draw's own
dose** (shared-phase of the draw's grid, same `paneldksize1.shared_phase`) are fitted against
that draw's outcome; the kill threshold is their 95% |t| (DECISIONS 2026-12-02, here two-sided).
Reported: the rejection rate of **SK** alone (|t| above it), of **best correction AND SK**, and
the power of each at the carded effect. On O0 the outcome is the real one plus beta x: still no
real dose at the real alignment.

## Reading rules (fixed now)

- **Size line**: nominal 5%, Monte Carlo SE 0.49 points at 2,000 draws. A test **keeps size** in
  a cell at <= 6.0% (two SE); **at the edge** 6.1-7.2%; **mis-sized** at >= 7.3%;
  **conservative** at <= 3.5%. (Nested cells, 500 draws: SE 1.0; keeps <= 7.0, mis-sized >= 8.0.)
- **Power-cost line**: a correction **costs power** in a cell if it keeps size there and its
  power is more than 5 points below the size-adjusted power; its power change against t2 is
  shown in every cell.
- **Best correction per design**: among FB, T1, Tk, WB, the one that keeps size in the most of
  the four synthetic cells (S x O1, S x O2, I x O1, I x O2); ties broken by the higher mean
  power over those cells.
- **Is the S-null kill condition still needed on top?** Per design: **yes** if the best
  correction is mis-sized in S x O0 or in S x O2; **no** if it keeps size in all three S cells
  (then SK could be replaced by the correction for that design); otherwise **partly**. Power cost
  of keeping SK on top: power of "best AND SK" against "best" alone in the nested S cells, read
  with the power-cost line (5 points).
- **What a pass means here**: nothing is adopted. If a correction keeps size in all four
  synthetic cells of W38 and W39 at a power cost under the line, the record **proposes** it as a
  replacement for the bare |t| >= 2 in new panel gates (beside, not instead of, SK unless the
  rule above says "no"). The lead or the owner decides.

## Guesses (before any number)

- FB brings W38's synthetic-outcome cells from about 9% to 5.0-6.5% (65%); T1 and Tk barely move
  them (still >= 7.3% for W38; 75%); WB keeps size on the iid cells (60%) but not on S x O2.
- W53 (T 187): every correction within 1 point of t2 (80%); W39 (T 88) in between.
- S x O0 for W38 stays mis-sized under every correction (85%): the S-null kill condition is still
  needed for W38 ("yes"; 80%). W39: "no" or "partly" (60%, its S rate was 6.1%). W53: "yes" (90%,
  its S rate 33%).
- FB's power cost against size-adjusted power is under 5 points (70%).

## Seeds

Lane seed 3811. S: the earlier lanes' streams (above). I dose `[3811, design, 1]`, O1
`[3811, design, 2]`, O2 `[3811, design, 3]`, wild weights `[3811, design, cell, 4]`, nested S
`[3811, design, cell, 5]`, FBs `[3811, 9]`; design index 0 W38, 1 W39, 2 W53.

## Records

`research/dk-smallt-1.md`; results `research/results/dk-smallt-1.md`; `note` rows in
`research/tries.md` (append only; not tries of a strategy or gate). Code
`research/lib/dksmallt1.py` (imports `paneldksize1`, `panelsnull2`, `gatenull5`, `paneltdrop1`,
`grimstrade.forward`; copies nothing), offline tests `tests/test_dksmallt1.py`. No download;
per-draw arrays in the local cache (`dk-smallt-1/`), not in git.
