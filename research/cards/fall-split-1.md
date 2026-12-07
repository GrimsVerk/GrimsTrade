# fall-split-1: does the re-entry phase gap depend on the size of the fall before the exit, or on the asset's skew?

Lane `fall-split-1` (DEEPER, descriptive; next-steps item 11, the still-open (f1) and (f2)
from reentry-lean-1 #276, reentry-placebo-1 #279 and commod-flip-1 #297). Card written
2026-12-07 (UTC) and pushed **before any number of this lane is computed**. Research only: fake
money, cached keyless data (#276's files, no download), no change to the gym, the daily runner,
the scoreboard, the workflows, the live strategies or the `own_vol_70` paper book. Nothing
after 2025-10-31 is read; the held-out year stays untouched.

**Descriptive only.** No gate, no kill rule, no book, no verdict of #276, #279 or #297
changes. Every number in the record is labelled *carded* (fixed here) or *post hoc*. Rows in
`tries.md` are `note` rows. The data are seen (all 38 series were used by #276, #279 and
#297); nothing here can make a rule, and this card's rules propose no book.

## The question

#276's follow-up: "to see whether the phase pays only after deep falls in assets that rebound
(bonds, stocks) and not in assets whose falls persist (commodities)". commod-flip-1 split
re-entries by the run-up from the trough (big run-ups pay more, the reverse of a V story) and
by jumps, but not by the fall before the exit and not by the asset's skew. Two questions:

- **(f1)** Does the phase gap depend on how far the asset fell before the rule exited, and
  does that explain why the gap is negative on COM8 and CCY4 (by different fall sizes, or by
  the flip sitting only after falls of one size)?
- **(f2)** The same for the asset's return skew, measured from data before each episode only.

## What is known (seen) and expected (stated now)

- #276 g_raw (phase mean minus other invested mean, over invested sd): REST21 positive, COM8
  and CCY4 negative. #276's depth-binned control (drawdown at each step, four bins) left the
  J25 gap nearly unchanged (+0.229 against +0.252); it matched the drawdown during the phase,
  not the fall before the exit.
- commod-flip-1: the flip is in the mean; it is in the first 6 months after re-entry; COM8
  re-entries come after smaller run-ups; big run-ups and jumps pay more; it holds within
  frequency (post hoc); COM8 / CCY4 re-entries cluster in time.
- **Expectation for skew (stated before any number):** commodity spot returns are usually
  right-skewed, the commodity currencies (long the currency against USD) usually left-skewed,
  bonds near symmetric. If so, one sign of a skew effect cannot explain both groups' flips; a
  skew label that "explains" one group and goes the other way for the other is the expected
  outcome under that prior, not a finding.

## Data, sleeve, phases (fixed: #276 / #297 code unchanged)

The 38 series and episode objects of commod-flip-1: `commodflip1.load_eps()` (#276's test-A
sleeves; P4 / N5 segments concatenated, episodes do not cross segments), `levels_before`,
`g_of`, `welch`, `one_sample`, `halfway`. Groups as #297: **COM8** (7 PPI commodity indices +
spot gold), **CCY4** (FX-CAD, AUD, NZD, NOK), **REST21** (P4 + the other 17 B21 series); N5 in
the per-series table only. Re-entries, phase masks, `bh` (the asset's per-step excess return)
and the sleeve return `x` exactly as #276. Guard: g_of with all re-entries kept must equal
#276's g_raw on every series to 1e-9, or the run stops.

## Episode marks (fixed now; only data up to the exit)

For each re-entry i (phase start step t_i, as #276):

- **Exit step e_i**: the first flat step of the flat run before the re-entry, i.e. one step
  after the last held step before the re-entry's first held step, in the same segment. A
  re-entry with no held step before it in its segment has no exit and is left out of every
  split below (its phase steps are dropped from the phase side; "other" invested steps are
  unchanged, as in commod-flip-1's `g_of` with a keep mask).
- **Exit level** L_x = asset level at the start of step e_i (`levels_before`).
- **Peak** L_P = the highest level over the steps from e_i - 730 days (24 monthly steps) to
  e_i, within the segment.
- **Trailing asset sd** s_i = sd of `bh` over the steps in the 1,095 days (36 monthly steps)
  before e_i, within the segment, x sqrt(ann); needs at least 252 daily / 12 monthly steps,
  else F_i is missing.
- **Pre-exit fall (primary)** F_i = ln(L_P / L_x) / s_i (>= 0). F_raw_i = ln(L_P / L_x) shown.
- **Total fall (secondary, shown)** T_i = ln(L_P / L_min) / s_i, L_min = the lowest level from
  e_i to t_i (the fall including the flat spell).
- **Prior skew** K_i = adjusted sample skewness G1 = sqrt(n(n-1)) / (n-2) x m3 / m2^1.5 of the
  asset's monthly log returns over the (up to) 120 calendar months strictly before the
  calendar month of e_i, within the segment. Monthly series: ln(1 + bh) per step. Daily
  series: the sum of ln(1 + bh) over the steps of a calendar month; a month counts only with
  >= 15 steps. Needs >= 60 months, else K_i is missing.

A re-entry with a missing mark is left out of that mark's splits only.

## Outcome

The phase gap in commod-flip-1's g form: for a set S of re-entries of a series,
g(S) = (mean sleeve return on invested phase steps of the re-entries in S - mean on other
invested steps) / invested sd x sqrt(ann) (`commodflip1.g_of`). The lean effect (B) is per
series only (#279's d66 and Q_RND from `results/reentry-placebo-1.json`); it is shown as
cross-series correlations, no label.

Statistics: series as units. Cross-series mean of a per-series quantity, SE = sd / sqrt(n)
(one-sample) or Welch SE for a group minus REST21. Shared calendars and the time clustering of
COM8 / CCY4 re-entries (#297) make every t optimistic; t >= 2 with 4 or 8 series is a low bar.

## Tests (one set per mark M in {F (f1), K (f2)}; the same rules for both)

**M-A (does M condition the gap at all, 33 series).** Within each series, split its re-entries
at the series' median M (ties to the low half): g_hi - g_lo. Mean over the 33 non-N5 series,
one-sample t. *Reading*: "high M pays more in the phase" if t >= 2, "less" if t <= -2, else
"no dependence shown". For F: high = deep fall.

**M-B (composition: do COM8 / CCY4 re-enter after different M, and does that explain the
flip?).**

- (i) Per series, the mean of M over its re-entries; group minus REST21, Welch t.
- (ii) Standardised gap. Cut points c1, c2 = the pooled terciles of M over all re-entries of
  the 33 series (outcome-blind; printed). Per series and bin b, g_b = g(re-entries in b) (nan
  if none). Per group G: G_b = mean of g_b over G's series with a finite g_b; w_b(G) = G's
  share of its (pooled) re-entries in bin b. Own-weighted gap O_G = sum_b w_b(G) G_b;
  standardised gap Z_G = sum_b w_b(REST21) G_b; reference O_R = REST21's own-weighted gap.
  If G_b is nan for a bin with w_b(REST21) > 0, Z_G is "not computable (no overlap)".
- (iii) Cross-series OLS over the 33 series: g_raw_i = c + d_COM8 + d_CCY4 + beta x Mbar_i
  (Mbar_i = (i)'s series mean), against the same fit without Mbar (whose dummies are the group
  minus REST21 means). Classic OLS SE. Shown beside: the same with #276's a as outcome.
- *Label "M composition"* for group G if (i) has |t| >= 2 AND either (ii) moves the gap
  halfway (`halfway(Z_G, O_G, O_R)`: Z_G - O_G >= (O_R - O_G) / 2) or (iii) shrinks G's dummy
  to at most half its size (|d_G with Mbar| <= |d_G without| / 2) with |t(beta)| >= 2.

**M-C (location: does the flip sit only at one end of M?).** For the bottom and top tercile
bins of M-B (ii): the group-minus-REST21 contrast of g_b (Welch over series with a finite
g_b). *Label "flip located at high M"* if the top-bin contrast has t <= -2 and the bottom-bin
contrast is less than half as negative (diff_bottom > diff_top / 2); *"flip located at low M"*
the mirror; otherwise *"not located"* (the flip is at both ends, or at neither with t <= -2).
The middle bin is shown.

**Overall label per group and mark** (fixed): "the flip is a fall-size effect" (M = F) or "a
skew effect" (M = K) for group G if G gets "M composition" or "flip located at ...";
otherwise **"neither"**. A group can get both marks' labels. None of these labels is
evidence for a rule.

**Within frequency (carded secondary, shown; does not change a label).** COM8 is all monthly
and CCY4 all daily (#297, post hoc there). M-B (i) and M-C are repeated with COM8 against the
14 monthly REST21 series (P4, 9 foreign bonds, FX-EUR) and CCY4 against daily FX4 (FX-JPY,
GBP, CHF, SEK). Each label above is reported with "holds within frequency: yes / no" (yes if
the same conditions hold with these contrasts, using the 33-series cut points).

**Shown (no label):** the total fall T split as M-A (g_hi - g_lo, 33 series) and the bottom /
top bin contrasts as M-C; cross-series correlations over the 33 series of Fbar and Kbar with
#276's a, #279's d66 and Q_RND; the share of re-entries with a missing mark per group; the
correlation of F_i with commod-flip-1's run-up u_i (pooled over episodes, Spearman), to see
whether F says anything T3 did not.

## Not done (scope)

No new data, no change to phase definitions, no book, no lean variant, no bootstrap. N5 in no
group. Roll yield and the futures follow-up (f3) not here.

## Output

`research/lib/fallsplit1.py` (pushed before its run), `research/results/fall-split-1.md`
(+ `.json`), record `research/fall-split-1.md`, `note` rows in `tries.md` (one per mark with
both groups' labels, plus any post hoc row marked post hoc), next-steps item 11 note and a
"Desktop lead 2026-12-07" DONE line.
