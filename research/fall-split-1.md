# fall-split-1: does the re-entry phase gap depend on the fall before the exit, or on the asset's skew?

Lane `fall-split-1` (DEEPER, descriptive; next-steps item 11 (f1) and (f2), from
reentry-lean-1 #276, reentry-placebo-1 #279 and commod-flip-1 #297), 2026-12-07 (UTC). Branch
`fall-split-1`, PR #345. Research only: fake money, cached keyless data (#276's files; no
download, 0 bytes added to the cache), no change to the gym, the daily runner, the scoreboard,
the workflows, the live strategies or the `own_vol_70` paper book. Nothing after 2025-10-31
read; the held-out year untouched. Card (pushed at 09:34 UTC in a87e645, before any number):
[`cards/fall-split-1.md`](cards/fall-split-1.md). Code: `lib/fallsplit1.py` (pushed in 6a828ab
before the run; reuses `commodflip1`'s loaders, episodes, `g_of`, Welch and halfway rules),
post hoc `lib/fallsplit1_posthoc.py`; tests `tests/test_fallsplit1.py`. Tables:
[`results/fall-split-1.md`](results/fall-split-1.md) (+ `.json`, all carded).

**Descriptive only, seen data.** No gate, no kill rule, no book; no verdict of #276, #279 or
#297 changes. Every number below is **[carded]** unless marked **[post hoc]**.

## The answer on one screen

**Neither the size of the fall before the exit nor the asset's skew explains why the re-entry
phase gap flips on COM8 and CCY4. Within a series, re-entries after deeper falls (or with
higher prior skew) do not pay differently in the phase. COM8 and CCY4 do not exit after
smaller or larger falls than REST21, and re-weighting to REST21's fall mix leaves their gaps
where they are. Their skews differ from REST21 in opposite directions (COM8 right-skewed, CCY4
left-skewed), as the card expected, and controlling for skew moves neither gap. The flip shows
in every bin except COM8's middle skew bin (carried by one series, see below) and is weak in
CCY4's bottom fall bin (-0.13, t -0.60).** By the card's rules the overall label is
"neither" for three of the four cells. The fourth, CCY4 by fall size, gets "flip located at high F" from the location
rule, but the middle bin is the worst one and the label does not hold within frequency, so it
is weak.

| Card label | COM8 | CCY4 |
|---|---|---|
| (f1) F-A: deep vs shallow fall, 33 series | no dependence shown (g_hi - g_lo +0.081, t +0.80) | (same pooled test) |
| (f1) F-B composition | no (within frequency: no) | no (within frequency: no) |
| (f1) F-C location | not located (misses the half rule by 0.002) | flip located at high F (within frequency: not located) |
| (f1) overall | **neither** | **fall-size effect** by the rule; fragile (see below) |
| (f2) K-A: high vs low prior skew, 33 series | no dependence shown (+0.021, t +0.20) | (same pooled test) |
| (f2) K-B composition | no (within frequency: no) | no (within frequency: no) |
| (f2) K-C location | not located | not located |
| (f2) overall | **neither** | **neither** |

### (f1) The fall before the exit

F = ln(peak over the 24 months up to the exit / level at the exit), over the asset's trailing
3-year sd (data before the exit only). Pooled tercile cut points over the 33 series'
re-entries: 0.754 and 1.248 sd.

- **Within series [F-A]:** re-entries after the deeper half of falls earn +0.081 more in the
  phase than those after the shallower half (SE 0.102, t +0.80, 33 series). So, within a
  series, the fall size does not condition the phase gap. #276's "the phase pays only after
  deep falls" is not seen.
- **Composition [F-B]:** mean F is COM8 0.97, CCY4 1.09, REST21 1.10 (t -1.51, -0.06; within
  frequency -1.00, -1.45). Re-weighting each group's bin gaps to REST21's mix: COM8 -0.372 ->
  -0.378, CCY4 -0.302 -> -0.293 (REST21 +0.314). Adding the series mean Fbar to the
  cross-series fit of g_raw: d_COM8 -0.647 -> -0.566, d_CCY4 -0.614 -> -0.612 (beta +0.66,
  t +1.33). With a as outcome, the same.
- **Location [F-C]:** group minus REST21 per tercile bin of F.

| Bin of F | COM8 (diff, t) | CCY4 (diff, t) | REST21 g_b |
|---|---|---|---:|
| bottom (<= 0.754) | -0.416 (t -1.39) | -0.133 (t -0.60) | +0.077 |
| middle | -0.795 (t -3.05) | -1.045 (t -7.40) | +0.409 |
| top (> 1.248) | -0.827 (t -2.52) | -0.592 (t -4.12) | +0.423 |
| bottom, within frequency | -0.601 (t -1.93) | +0.266 (t +0.59) | (monthly REST +0.263; daily FX4 -0.322) |
| top, within frequency | -0.770 (t -2.23) | -0.480 (t -1.55) | (monthly REST +0.366; daily FX4 +0.311) |

  REST21's own phase gap grows with the fall (bottom +0.08, top +0.42), while COM8's stays
  flat (-0.34, -0.39, -0.40). After shallow falls the contrast is small in both groups (COM8
  -0.42, t -1.39; CCY4 -0.13, t -0.60), largely because REST21 itself earns little there
  (+0.08); the flip is clear after medium and deep falls. For COM8 the bottom contrast
  (-0.4156) is just under half of the top one (-0.827 / 2 = -0.4137), so the card's "located"
  rule misses by 0.002. That is a
  knife edge, not a finding. For CCY4 the location rule passes, but the middle bin is the most
  negative (-1.05), so the flip is not concentrated in deep falls. Against the four daily FX
  series (the within-frequency contrast), CCY4's bottom bin is *above* them (+0.27) and the
  top bin is not separated (t -1.55). Daily FX4 itself has a negative bottom-bin gap (-0.32).
  So the "located" label for CCY4 depends on mixing the 14 monthly series (13 bonds and
  FX-EUR) into the reference. Read:
  in no group does the phase gap after shallow falls go clearly to REST21's level, and the
  flip after medium and deep falls is there in both groups.

### (f2) The asset's skew

K = adjusted skewness G1 of the asset's monthly log returns over up to 120 months before the
exit month (>= 60 months needed). Cut points -0.287 and +0.128.

- **The skews differ [K-B (i)]:** COM8 +0.46, CCY4 -0.67, REST21 -0.08 (t +3.10, -4.07;
  within frequency +3.08, -2.44). This is what the card stated beforehand: right-skewed
  commodity spot, left-skewed commodity currencies. So one sign of a skew effect could not
  explain both flips.
- **It explains neither:** within series, high minus low prior skew +0.021 (t +0.20).
  Re-weighting to REST21's skew mix: COM8 -0.112 -> -0.094, CCY4 -0.233 -> -0.309 (REST21
  +0.396). Adding Kbar to the cross-series fit: d_COM8 -0.647 -> -0.552, d_CCY4 -0.614 ->
  -0.719, beta -0.18 (t -0.87). Bins: COM8 is below REST21 in the low-skew bin (-0.99,
  t -2.44) and in the high-skew bin (-0.79, t -3.25), but above it in the middle bin (+0.25,
  t +0.28). The middle bin's mean is carried by PPI-steel (+6.32 on 2 re-entries); without it
  the other seven COM8 series average -0.23, below REST21's +0.338. CCY4 has 66% of its
  re-entries in the low-skew bin (-0.67, t -2.89) and only one series in the top bin. Not
  located for either.
- Note on the bin weights: the overlap is poor (CCY4 w_top 0.01; COM8 45% in the top bin), so
  the standardised gaps lean on few series per bin. The cross-series regression does not need
  overlap and says the same.

### Shown (no label)

- **Total fall** (peak to the lowest level before re-entry, the fall including the flat
  spell): COM8's is smaller (1.57 sd against 2.00, t -2.78; within frequency t -1.74). That
  is commod-flip-1's "smaller run-ups" seen from the other side. It does not condition the gap
  either (within-series t +1.02; adding Tbar moves d_COM8 the wrong way, -0.647 -> -0.704).
- Spearman of F with commod-flip-1's run-up u over the episodes: +0.33. Across series Fbar
  and Kbar correlate -0.31.
- Over the 33 series: Fbar with a +0.35, with d66 +0.36, with Q_RND +0.45; Kbar with a -0.24,
  with d66 -0.63, with Q_RND -0.26.
- Missing marks: F 1-5% of re-entries per group, K 5-13% (short histories at series starts).

### Post hoc (uncarded; `lib/fallsplit1_posthoc.py`)

The strongest number in the shown block is Kbar with #279's lean effect d66 (-0.63). It is
mostly the groups (COM8 high skew and negative d66), but not only: within REST21 the
correlation is -0.46, and with group dummies d66 = ... + beta Kbar gives beta -0.053 (t -2.10)
with the CCY4 dummy shrinking from +0.046 to +0.014. Q_RND on dummies + Fbar: beta +0.181
(t +2.12). Several forks (three outcomes, two marks), 33 series with shared calendars, and the
re-entry lean is already dead (#279). So: a description of where the dead lean lost (in
right-skewed series), not a lead for a rule.

## Reading

- **What this does not show.** #276 suggested the phase might pay only after deep falls, in
  assets that rebound. The within-series test shows no dependence (t +0.80; REST21 alone
  similar), though REST21's bin means rise with the fall (+0.08 / +0.41 / +0.42); and the
  commodity groups do not fall differently before the exit. The flip is not explained by how
  far the asset had fallen when the rule stepped out, nor by the asset's skew. Together with
  commod-flip-1 (not vol, not V-shaped rebounds, not jumps, not carry), the episode-level
  marks tried so far all fail to explain it.
- **What is left.** The flip is an asset-class difference in the mean return in the first
  half year after the 12-month return turns positive, present across fall sizes and skews
  (except COM8's middle skew bin, carried by PPI-steel, and weak in CCY4's bottom fall bin),
  run-ups and jumps. commod-flip-1's untested candidate (mean reversion in commodity prices
  at 1-2 year horizons, follow-up (f3)) is still open, and it needs data not used here.
- **Nothing here argues for a rule** or for changing `own_vol_70`.

## Card against run (deviations and disclosures)

- None in data, groups, marks, bins or statistics. One run (09:37 UTC, code 6a828ab, about
  2 s); output in 8f598a2. A dry run before it loaded the data and computed the marks; it
  printed only counts (38 series, 1,174 re-entries).
- The card's "flip located" rule tests only the bottom and top bins. For CCY4 (F) it passes
  although the middle bin is the most negative. The record reads that label as weak; the label
  itself stands as carded.
- For K's CCY4 top bin only one series has re-entries (Welch t nan); the location rule then
  treats the top bin as not significant, which gives "not located".
- Within frequency: the card's composition-within-frequency check reuses the 33-series
  standardisation and regression conditions with the within-frequency (i) contrast, as the
  card says ("the same conditions with these contrasts").
- The post hoc check ran right after the run (about 09:37 UTC).
- Review of #345 (text fixes): the reproduction guard's bare `assert` became a `RuntimeError`
  and the run was repeated; the results files came out byte for byte the same. The (f1)
  `tries.md` row's knife-edge margin was corrected from 0.003 to 0.002 before the row reached
  main (the lead allowed this one edit).

## Counts

3 `note` rows in `tries.md`: 2 carded ((f1) and (f2), both groups' labels in each), 1 post
hoc (lean effect against Kbar / Fbar). No strategy, no try that counts toward the bar;
`register/BAR.md` not edited.

## Caveats

- Series as units; Welch SEs ignore shared calendars, and COM8 / CCY4 re-entries cluster in
  time (#297: 60-63% within 45 days of another member's). With 4 and 8 series, t >= 2 is a low
  bar, and per-bin values rest on typically 5-15 re-entries a series for F; K bins often fewer.
- PPI commodity series are partly smoothed (smooth-screen-1), which shrinks measured falls and
  can bias skew; gold (not smoothed) behaves like the group.
- Daily months need >= 15 steps; monthly and daily skews are both on monthly returns, so the
  skew mark is frequency-comparable. The fall mark uses each series' own step frequency for
  the trailing sd.
- The exit is the rule's own exit before each re-entry (the first flat step of the flat run).
  Re-entries without an earlier held step in their segment have no exit (16 of 1,174 over 38
  series) and are left out of the splits.

## Do not redo

On #276's 38 series with #276's phases and commod-flip-1's g form: the phase gap split by the
asset's pre-exit fall (peak over 24 months to exit, over the trailing 3-year sd) and by its
prior 120-month monthly skew, within series (median split), by pooled terciles (composition
and location against REST21) and cross-series (dummies + series mean), with a within-frequency
check and the total fall shown: neither explains the COM8 / CCY4 flip (CCY4 by fall size
"located at high F" by the rule, weak, not within frequency).

## Follow-ups (not run)

- DEEPER (f3, unchanged and now the main open candidate): mean reversion after a trend turn
  in commodities, carded on new data (futures excess returns or a long-run commodity index),
  split into spot and roll yield; is the asset's return over the 6-18 months after its
  12-month return turns positive lower for supply-driven assets than for bonds?
- WIDER: the same fall / skew split on equity sectors (Ken French 10-industry daily file, in
  the cache): energy against the other nine, to see whether a commodity-linked equity series
  shows the flip and whether fall size matters there. One commodity-linked series only, so
  weak.
- DEEPER (low priority, post hoc lead): whether own-vol's timing value (#279's random-date
  override cost) depends on the asset's skew across a wider set of series not used here
  (e.g. data-long-3's other markets). The post hoc d66 ~ Kbar slope here is seen-data and
  forked.
