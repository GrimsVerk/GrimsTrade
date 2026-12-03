# era-screen-1: the era-dummy screen as a curve over break years 1960-2005

Lane `era-screen-1` (2026-12-03, UTC; DEEPER methods lane, simulation; the era-break-1
follow-up "DEEPER (era-break-1): the era-dummy screen as a curve (step-cell false passes against
|era-dummy t| over break years 1960-2005), to replace the post hoc 1.5"). Methodology study: no
strategy, no backtest, no new gate, **no verdict changes, no count change, nothing adopted**; the
proposal below is proposed only (open decision 7 stays open). Card
[`cards/era-screen-1.md`](cards/era-screen-1.md) pushed before any number (79bbc4f); code
`research/lib/erascreen1.py` (imports `erabreak1`, `sizepost1950`, `annualsize1`; adds only a
NONE-only draw loop, the outcome-only predictors and the scoring) and four offline tests
`tests/test_erascreen1.py` pushed before the first run (6163236). Numbers:
[`results/era-screen-1.md`](results/era-screen-1.md) and `results/era-screen-1.json` (one run,
2026-12-03 about 08:13-08:21 UTC, 2 workers). No download: cached JST R6 only (0 bytes new).

**Synthetic AR(1) doses only.** The outcomes, controls and rows are the gates' real ones
(size-post1950-1's five designs, rebuilt: 69 / 66 / 66 / 66 / 66 rows); every dose is a synthetic
AR(1) path, independent of the outcome, with a +1.5 AR-SD step on dose years >= Y.

## Design (from the card)

- Five designs (O62 = W62, O65 = W65, O71 = W71, auxiliary X71eb equity minus bonds, X71bb bonds
  minus bills) x break years Y = 1960, 1965, ..., 2005 = **50 design-years**; phi 0.30-0.95:
  **300 null cells x 2,000 draws** (MC SE 0.6 points at 7.3%). NONE only (no dummy fitted).
- Seeds: era-break-1's step-cell seeds. **Code check passed: at Y = 1980 every T, E, I, B, SQ
  rate (both signs) and |t| >= 2 equals era-break-1's NONE row exactly.**
- Label per design-year (era-break-1's rule): **dangerous** if B or SQ is over 7.3% in at least
  two of the six phi cells, favoured side (sign of the era-dummy t at Y) or other side.
- Predictors, outcome-only: **P1 |era-dummy t|** (primary), P2 |raw outcome shift| (SD), P3
  standardized step (|dummy coefficient| / residual SD), P4 calendar margin (favoured-signed
  era-dummy t minus the second-largest favoured-signed era-dummy t of the 40 earlier-dose
  calendars: > 0 iff a pure step would pass the earlier-dose rank), P5 joint screen P1 >= 1.5
  and P4 > 0. AUC with a cluster bootstrap over the five designs (2,000 resamples, 0 skipped).
  Implementation detail not on the card: in P4 a calendar with fewer than 2 rows on one side of
  Y gets era-dummy t 0 (the dummy is constant or one row there).

## Result

**18 of 50 design-years are dangerous**, all on the favoured side (the other side never exceeds
3.8% for B or SQ anywhere: the era-dummy t's sign names the broken side in 50 of 50). Three
labels are borderline (second-worst cell within one MC SE of 7.3%: X71bb 1975 not dangerous,
X71eb 1995 and O71 1965 dangerous).

| Predictor | AUC | cluster SE | minus P1 (SE) | card reading |
|---|---:|---:|---:|---|
| **P1 abs era-dummy t** | **0.969** | 0.018 | - | - |
| P2 abs raw shift | 0.795 | 0.061 | -0.174 (0.068) | worse |
| P3 standardized step | 0.950 | 0.021 | -0.019 (0.014) | ties |
| P4 calendar margin | 0.859 | 0.035 | -0.109 (0.039) | worse |

P1 threshold table (design-years; 18 dangerous, 32 not):

| abs era t >= | flagged | caught | missed | false alarms |
|---:|---:|---:|---:|---:|
| 0.75 | 32 | 18 | 0 | 14 |
| **1.00 (t\*)** | 25 | 18 | **0** | 7 |
| 1.25 | 20 | 17 | 1 (O71 1965, -1.13, borderline) | 3 |
| 1.50 | 15 | 14 | 4 | 1 |
| 2.00 | 11 | 10 | 8 | 1 |
| 2.50 | 5 | 5 | 13 | 0 |

Share dangerous by |era-dummy t|: below 1.0 **0 of 25**; 1.0-1.5 **4 of 10**; 1.5-2.0 4 of 4;
2.0-3.0 8 of 9; 3.0 and up 2 of 2. The cell level (300 cells, 89 with favoured-side
max(B, SQ) > 7.3%) gives the same picture: AUC 0.961, no cell over the line below |t| 1.0, 2 of
89 missed at 1.25, 13 at 1.5.

- **The 1.5 screen misses 4 dangerous design-years** just under it: O71 1970 (-1.48; severity
  11.8%), X71eb 2005 (-1.48; 9.2%), X71eb 1995 (-1.41; 8.1%, borderline) and O71 1965 (-1.13;
  8.3%, borderline). It has one false alarm in the grid: X71bb 1975 (+2.35; worst cell 7.3%,
  borderline), the same pattern as era-break-1's two 1973 false alarms (X71bb +2.57, X71eb
  -1.51). 45 of 50 right.
- **t\* = 1.0**: no dangerous design-year below |era-dummy t| 1.0 in 25 tries; 7 false alarms
  (X71bb 1970 / 1975, X71eb 1965 / 1980 / 1990 / 2000, O65 2005; their worst cells 2.6-7.3%,
  four of them elevated over 4.9%).
- P5 (P1 >= 1.5 and P4 > 0): 40 of 50, **10 missed**, 0 false alarms. Not proposed (the card
  proposes no joint screen that misses one).
- The size of t does order the damage on this grid: Spearman of P1 against severity 0.85 over
  the 50 design-years and 0.85 within the 18 dangerous ones (post hoc, descriptive; X71bb's
  1980-1995 years drive the top). era-break-1's "1.58 dangerous, 2.57 not" is the exception
  (the bond-minus-bill outcome around 1970-1975), not the rule.

**Verdict (card rule 2): screen holds, threshold moves to 1.0** (in-sample: t\* is picked on the
same 50 design-years it is scored on; AUC 0.969 >= 0.85; t\* = 1.0 outside 1.25-1.75; not yet
checked out of sample). P3 ties P1; P2 and P4 are worse.

## Reading (descriptive)

1. **|era-dummy t| is a good screen for an aligned dose step on these designs, and 1.5 is too
   high.** Below 1.0 no break year in 1960-2005 broke any design (25 of 25 safe, max severity
   6.3%); from 1.0 to 1.5 four of ten did; above 1.5 all but one did (the one at 7.3%). A gate
   that wants no missed danger needs 1.0, at the price of about one false alarm per three flags.
2. **Where the screen errs, the earlier-dose calendars are the reason.** Every false alarm at
   >= 1.0 except O65 2005 has a calendar rank of 5-40 (the outcome shifts as much at nearby later
   years, so the earlier-dose calendars produce comparable t and hold the rank). P4 captures that
   but misses dangerous design-years whose rank is 3-11 (the AR noise lets a mid-ranked step
   through), so it is worse as a screen on its own. Post hoc, not on the card: "P1 >= 1.0 and
   calendar rank of the pure step <= 12" flags 21, catches 18 of 18, 3 false alarms; untested
   out of sample.
3. **The raw outcome shift is a poor screen** (AUC 0.80), consistent with #312 (it misnamed O65's
   side at 1984); the standardized step (P3) is as good as the t and adds nothing.
4. **The other side never breaks under an aligned step on these grids**: all 18 dangerous design-
   years are on the side the era-dummy t names (O65 at 1984 in #312 broke rule E on its "other"
   side, not B / SQ).
5. **No verdict changes.** No real dose was fitted; W62, W65 and W71 stay FAIL. The count is
   unchanged.

Earlier evidence, not scored (card rule 4): era-break-1's 1973 rows (X71eb -1.51 and X71bb +2.57
not dangerous, both elevated) fit the same picture: false alarms on the bond-minus-bill outcome
around the early 1970s; at 1.0 the three other 1973 design-years (|t| 0.17-0.58) are correctly
"no". #312's 1984 rows: O62 +1.87 and X71eb -1.89 and X71bb +3.08 broke (B or SQ), O71 -0.58 did
not, O65 +1.47 broke E only: all consistent with 1.0 (O65 would be a false alarm for B / SQ).

Guess on the card, scored: AUC 0.80-0.90: higher (0.969); t\* about 1.25-1.5: lower (1.0); P2
weaker (AUC < 0.75): weaker yes, 0.795 (not below 0.75); P3 about equal: yes; P4 beats or ties
P1 with fewer false alarms: wrong (worse, AUC 0.859; fewer false alarms only by missing
dangerous ones); 10-20 dangerous, most on X71bb: 18 yes, but X71bb has 6, X71eb 5, O71 3, O62
3, O65 1 (not "most").

## Proposed (for the lead; nothing adopted, decision 7 stays open)

- Replace the post hoc 1.5 in era-break-1's / size-post1950-1's proposal by **1.0**: for a
  post-1950 annual world gate, if the dry run shows the dose stepping at Y and |era-dummy t at Y|
  >= 1.0 on the same sign, read a kill-only pass on that side as at risk (8-31% false passes at
  the dangerous design-years here) and show the Y dummy cell (era-break-1). Below 1.0, no
  design-year in this grid was dangerous.
- The sign of the era-dummy t names the side (50 of 50 here); the raw shift should not be used.

## Limits

- Five outcome histories, ten years each: the 50 design-years are strongly dependent (adjacent
  years share most rows); the cluster bootstrap over five designs is a crude SE (five clusters)
  and does not cover MC noise in the labels (three borderline labels).
- One step shape (permanent +1.5 AR SDs) and one grid; a smaller step would need a different
  threshold (the false-pass rate scales with the step), and a ramp or a step at a year near Y
  was not run (era-break-1's tolerance follow-up).
- t\* is chosen on the same grid it is scored on (in-sample); the 0.25 grid makes 1.0 the largest
  safe value; on these labels the cut could sit anywhere in 1.0-1.13 (one borderline design-year
  sets 1.13).
- Gaussian AR(1) doses; post-1950 world designs only (no panel / DK t designs).

## Follow-ups (not run)

- DEEPER (era-screen-1): out-of-sample check of the 1.0 threshold (and the post hoc
  "calendar rank <= 12" refinement) on other step sizes (+0.75, +1.0 AR SDs) and on the
  pre-1939 annual designs of era-fix-1 (1900-1930 break years); card first.
- WIDER (era-screen-1): the same curve on the post-1950 panel designs with DK t (W38 / W59),
  joined with era-break-1's WIDER panel follow-up.
