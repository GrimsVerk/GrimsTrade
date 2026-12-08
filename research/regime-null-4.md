# regime-null-4: on slow monthly doses with a 2009 step the step-gated regime flag (b) holds size (max 6.8%) at 3.2-4.4 power points and is proposed under the card; K (a) holds size but costs 5.1-7.6 points on five of six designs

Lane `regime-null-4` (2026-12-07, UTC; DEEPER methods lane, desktop lead; follow-up of
regime-null-3, #378). Methods study: no strategy, no backtest, no new gate, no re-score, no
count change, **no change to gate code or `docs/DECISIONS.md`; adoption is the lead's call**.
Card: [`cards/regime-null-4.md`](cards/regime-null-4.md) (pushed before any number, 893cb70).
Code: `research/lib/regimenull4.py` (reuses `regimenull2.py` / `regimenull3.py`), offline tests
`tests/test_regimenull4.py` (5). Numbers: [`results/regime-null-4-sim.md`](results/regime-null-4-sim.md),
[`results/regime-null-4-past.md`](results/regime-null-4-past.md). **No download**: Ritter IPO,
Shiller, FRED, FDIC, Philadelphia Fed, French factors and the TLT / zero-curve inputs as the gate
lanes cached them; the research price cache copied from another lane's worktree; **no request to
any Yahoo host**. CPU only, BLAS threads 1, six processes of about 0.3 GB RSS, about 25 minutes
of wall time.

**Question** (regime-null-3's post hoc finding, queued by the lead): the status-quo full rule
SQ-both (s t >= 2, shifted rank <= 2, gating surrogate leg at acf1 >= 0.8) passed 10.2% / 9.4% of
nulls on D46's 2009 step / dip. Which kill-only fix holds size on the class where this lives at a
power cost under 5 points: **(a) K** (SQ-both and the within-regime t-null TN, regime-null-3's
implementation) or **(b)** SQ-both and not (STEP and FLAG), where FLAG is #272's regime line
unchanged and STEP ("the dose has a 2009 step") is a dose-only rule fixed on the card: at least
24 rows each side of 2009-01, |Delta_x| >= 0.5, and the dose's least-squares single mean break
(15% trimming) within 24 months of 2009-01.

Designs (card section 2): the slow monthly single-series gates (dose acf1 >= 0.9, >= 24 rows a
side of 2009) with a shared loader: **D46** (W46's rows, phi 0.98), **D46f** (its no-break
twin), and the real rows of **W44** (M44, phi 0.969, 3-month outcome), **W47** (M47, 0.990),
**W48** (M48, 0.983), **W49** (M49, 0.991). Cells G, S (-1 SD step from 2009-01), D (-1 SD
2009-01..2013-12), R (the gate's real dose IAAFT-resampled): 3,000 sims each (1 SE at 7.5% =
0.48); P-/P+ and PS-/PS+ 1,000 each; seed 7401. Panel DK designs out of scope (card).

## Answer in six lines

1. **Verdict under the card: 2, "(b) proposed".** (b) is size-safe (max **6.8%**, M44 S b < 0,
   SE 0.46; all others <= 6.0%) and costs **3.2-4.4 power points** (largest M49 -4.4) against
   SQ-both: both lines met, though neither by a wide margin.
2. **(a) K holds size** (max 5.1%, M47 R b < 0) but **fails the power line on five of six
   designs**: D46 -5.2, M44 -5.1, M47 -7.0, M48 -5.9, M49 -7.6 (D46f -3.3).
3. **The oversize is general in the class, not a D46 quirk**: SQ-both is over 7.5% on every
   real-row design's step (10.5-13.6%, b < 0) and dip (8.8-10.7%, b < 0); largest M44 S 13.6%.
   The no-break twin D46f is within the line (S 2.4%, D 5.6%), and every R cell is within it
   (max 6.1%, M47 R): the oversize needs a dose step meeting the outcome's post-2009 shift.
4. **(b) acts rarely when there is no step**: STEP fires on 11-17% of G doses (S and FLAG
   together 6-9%), on 33-39% of S doses and 18-26% of D doses; that small, targeted kill brings
   the step cells from 10.5-13.6% to 4.2-6.8% and the dips from 8.8-10.7% to 4.3-5.4%.
5. **Shown variants**: the flag gating without STEP (b-flag) is size-safe (max 5.6%) but costs
   10.3-15.6 points: STEP is what makes (b) cheap. K applied only under STEP (K-step) costs
   at most 2.7 points but leaves M44 S at 8.7%.
6. **Past passes** (descriptive): (b) changes none of W32, W36, W45 or W79's JP leg (STEP holds
   for none; W45 n/a, 5 rows before 2009). (a) would pass W32, W36, W45 (TN p 0.002-0.028) and
   kill W79's JP leg (p 0.054 against 0.049, borderline; W79 failed on its US leg anyway). W53,
   W73: panels, both fixes undefined.

## Lead's calls (Desktop lead 2026-12-07, after review)

- **(b) is not adopted yet.** Both of its margins are narrow (largest size 6.8%, 1.5 SE under
  the 7.5% line; largest power cost 4.4 points, 0.6 under the 5-point line) and the card's
  class was only partly sized. The gate stays as it is; no `docs/DECISIONS.md` entry.
- **Adoption waits for lane `regime-null-5`** (DEEPER, card first): a second seed on W44's and
  W49's rows (M44, M49), and (b) sized on the weekly designs (D86, D88, D86f) and on W43, W72,
  W77 and W79's US and JP legs, with W80-W104 screened for the class. (b) is adopted then only
  if both lines (size 7.5%, power 5 points) hold on the pooled seeds.
- K (a) is not adopted (fails the power line here and in regime-null-3).
- Panel DK designs (W39, W55, W56) out of scope: accepted.
- Counts unchanged (main after #391: 137 mechanisms, 100 gates, bar 0.10 / 137 = 0.00073).

## Size (false passes in %, b < 0 / b > 0; 3,000 sims a cell, SE 0.2-0.6)

| Design | Cell | SQ-both (gate now) | **(a) K** | **(b)** | b-flag (shown) | K-step (shown) |
|---|---|---|---|---|---|---|
| D46 | G | 4.0 / 3.6 | 2.1 / 1.4 | 3.2 / 2.4 | 1.3 / 0.8 | 3.4 / 2.7 |
| | S | **11.5** / 0.6 | 2.8 / 0.5 | 4.9 / 0.6 | 0.5 / 0.4 | 6.1 / 0.6 |
| | D | **8.8** / 0.7 | 3.9 / 0.3 | 4.4 / 0.5 | 2.0 / 0.4 | 5.8 / 0.6 |
| | R | 3.0 / 4.5 | 2.4 / 3.9 | 2.3 / 3.4 | 1.2 / 1.9 | 2.8 / 4.2 |
| D46f | G | 3.5 / 3.0 | 2.7 / 2.2 | 3.5 / 3.0 | 3.5 / 3.0 | 3.5 / 2.9 |
| | S | 2.4 / 2.4 | 1.8 / 1.7 | 2.4 / 2.4 | 2.4 / 2.4 | 2.3 / 2.4 |
| | D | 5.6 / 1.2 | 4.2 / 0.6 | 5.6 / 1.2 | 5.6 / 1.2 | 5.5 / 1.2 |
| | R | 3.1 / 3.8 | 3.0 / 3.5 | 3.1 / 3.8 | 3.1 / 3.8 | 3.1 / 3.8 |
| M44 | G | 3.8 / 3.0 | 1.7 / 1.6 | 3.1 / 2.3 | 1.1 / 0.8 | 3.3 / 2.6 |
| | S | **13.6** / 0.2 | 4.5 / 0.1 | *6.8* / 0.2 | 0.8 / 0.2 | **8.7** / 0.2 |
| | D | **9.0** / 0.4 | 4.2 / 0.2 | 5.4 / 0.3 | 2.3 / 0.1 | 6.5 / 0.4 |
| | R | 3.0 / 4.6 | 2.0 / 3.2 | 2.8 / 4.3 | 1.0 / 2.0 | 2.9 / 4.5 |
| M47 | G | 3.3 / 2.7 | 1.0 / 1.1 | 2.3 / 2.0 | 0.9 / 0.9 | 2.5 / 2.1 |
| | S | **11.2** / 0.5 | 2.2 / 0.1 | 4.2 / 0.4 | 0.9 / 0.2 | 5.4 / 0.4 |
| | D | **10.0** / 0.3 | 3.6 / 0.1 | 4.3 / 0.3 | 1.6 / 0.1 | 5.8 / 0.3 |
| | R | 6.1 / 3.4 | 5.1 / 3.3 | 6.0 / 3.4 | 3.3 / 3.3 | 6.1 / 3.4 |
| M48 | G | 3.7 / 3.6 | 1.3 / 1.5 | 2.4 / 2.8 | 0.8 / 1.0 | 2.7 / 3.0 |
| | S | **10.5** / 0.7 | 2.2 / 0.3 | 4.3 / 0.6 | 0.6 / 0.3 | 5.2 / 0.6 |
| | D | **9.9** / 0.5 | 4.0 / 0.2 | 4.3 / 0.5 | 1.6 / 0.3 | 5.7 / 0.5 |
| | R | 3.3 / 4.2 | 2.4 / 3.4 | 3.3 / 4.2 | 2.8 / 3.5 | 3.3 / 4.2 |
| M49 | G | 3.2 / 3.1 | 1.0 / 0.9 | 1.9 / 2.3 | 0.8 / 0.8 | 2.1 / 2.4 |
| | S | **11.4** / 0.3 | 2.0 / 0.0 | 4.4 / 0.2 | 0.8 / 0.1 | 5.4 / 0.2 |
| | D | **10.7** / 0.3 | 3.5 / 0.1 | 4.4 / 0.3 | 1.3 / 0.0 | 6.0 / 0.3 |
| | R | 4.8 / 2.3 | 3.4 / 0.9 | 4.0 / 1.9 | 3.4 / 0.6 | 4.2 / 2.0 |

Bold: over 7.5%. Italic: the largest rate of a candidate (6.8%, 1.5 SE under the line). On
D46f's null cells the outcome has no regime shift (Delta_y = 0), so FLAG never fires and (b)
equals SQ-both there.

## Power (pass rate on the planted sign, mean of the two signs, %)

| Design | SQ-both | **(a) K** | **(b)** | b-flag | K-step | K - SQ-both | **(b) - SQ-both** | PS: SQ-both / K / (b) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| D46 (R2 5%) | 25.9 | 20.6 | 22.1 | 12.1 | 24.2 | **-5.2** | -3.8 | 27.1 / 15.6 / 17.2 |
| D46f (5%) | 24.6 | 21.3 | 21.3 | 9.2 | 24.1 | -3.3 | -3.3 | 20.6 / 16.8 / 14.5 |
| M44 (2%) | 29.9 | 24.8 | 26.7 | 14.3 | 28.8 | **-5.1** | -3.2 | 28.8 / 18.9 / 18.6 |
| M47 (5%) | 22.8 | 15.8 | 19.0 | 9.9 | 20.4 | **-7.0** | -3.8 | 26.3 / 12.5 / 14.6 |
| M48 (5%) | 25.5 | 19.6 | 21.4 | 11.8 | 23.5 | **-5.9** | -4.1 | 28.1 / 15.6 / 16.4 |
| M49 (5%) | 25.8 | 18.1 | 21.3 | 10.7 | 23.1 | **-7.6** | -4.4 | 25.7 / 11.9 / 14.1 |

1,000 sims per sign (SE of a two-sign mean about 1.0 point; the differences are paired, so smaller).
PS (effect planted on a stepped dose) is shown, not in the rule: SQ-both's PS figure carries the
break bias (PS- 45.5-50.5% on the favoured side against PS+ 4.3-8.8%); under (b) PS- drops to
23.8-30.1%, about the level of the no-step P- cells (19.9-25.3%).

## Adoption rule (card, section 4), applied

- (a) K: size met (max 5.1%); power **failed** (D46 -5.2, M44 -5.1, M47 -7.0, M48 -5.9,
  M49 -7.6).
- (b): size met (max 6.8%); power met (largest cost 4.4).
- **Verdict 2: exactly one fix meets its lines: (b) proposed.**
- Status quo (SQ-both) over the line: S b < 0 on D46, M44, M47, M48, M49 (10.5-13.6%) and D
  b < 0 on the same five (8.8-10.7%).

## Reading (beyond the card: post hoc)

- **(b) works because it targets**: a slow monthly dose's Delta_x clears 0.25 often by chance
  (FLAG alone fires on 35-44% of G doses against these outcomes, whose post-2009 shift is
  +0.35 to +0.55 SD), so a flag kill without STEP costs 10-16 points. The break-location
  condition is what keeps (b)'s kill to 6-9% of no-step doses.
- **(b)'s cost is not only false alarms**: on D46f, whose outcome has no regime shift, FLAG
  fires on 64-69% of P doses because a real effect of a dose that drifts post-2009 makes the
  outcome drift with it. (b) cannot tell a true effect carried by a 2009 step from a
  coincident outcome break; it gives up the evidence of the step itself and keeps the evidence
  inside the regimes. That is the intended trade, and it is what the PS column prices.
- **Replication on fresh draws**: D46 SQ-both S 11.5 / D 8.8% (regime-null-3: 10.2 / 9.4); K's
  D46 cost -5.2 (regime-null-3: -6.9). K fails its line in both runs.
- **Both of (b)'s margins are narrow**: the largest size 6.8% (1.5 SE under) and the largest
  power cost 4.4 points (0.6 under the line, paired SE about 1). A different seed could move
  either across; the card decides on these point estimates.
- K-step (shown) is the other cheap candidate; it fails the size line on M44 S (8.7%) only.

## Guess against result

- SQ-both over the line on the step cells (8-14%): right (10.5-13.6); M44 smaller (4-7%):
  **wrong**, M44 is the largest (13.6%). Dips 6-10%: right (8.8-10.7).
- (a): size met: right; cost 4-8 points: right (3.3-7.6); P(a meets) 30%: it did not.
- (b): step cells fixed: right (4.2-6.8); dips near or above the line: **wrong** (4.3-5.4);
  STEP on 50-70% of S doses: **wrong** (33-39%); 10-30% of D: right (18-26); under 15% of G:
  about right (11-17); P cost 0-3: **a little more** (3.2-4.4). P(b meets) 35%: it did.
- P(verdict 3) 45%: verdict 2.
- Past passes: (b) changes none: right. (a) kills W36 (40%) or W45 (30%): neither; it would
  kill W79's JP leg, which the card had not guessed.

## Limits

- Synthetic Gaussian AR(1) doses with a fixed -1 SD step / dip at 2009-01; real outcomes and
  controls. The step size, the dip length and the 2009 date are the design's, not estimates
  of any real gate's.
- **The class is only partly sized**: W43, W72, W77 and W79's two legs are in it by the card's
  rule but have no shared loader; gates W80-W96 were not screened. Weekly gates (D86, D88,
  where regime-null-3 found SQ-both at 6.3 / 7.0% on the step) were not sized for (b): STEP
  is defined for them (104 weeks) but untested.
- **Panel DK designs (W39, W55, W56) not sized** (card: neither fix exists for panels).
- STEP's thresholds (|Delta_x| 0.5, 24 months, 15% trim) were fixed on the card, not tuned and
  not sensitivity-tested: other thresholds give other numbers.
- A break at another date than 2009-01 (or a second break) is outside (b) by construction.
- The 399 null draws are shared by the 100 sims of a group (K's rates' errors are a little
  larger than the binomial SE).
- Before the run, one 100-sim group of D46 G on a throwaway seed was timed (output discarded).
  The past-pass report was run twice: the second run only prints n/a for W45's Delta_x /
  Delta_y (5 rows before 2009; the first run printed numbers the flag rule does not use).

## Proposals (for the lead; nothing adopted)

- **Under the card: (b) proposed** for single-series gates with a monthly dose: a gate fails
  if its dose has a 2009 step (STEP, dose-only, card section 1) **and** #272's regime line
  flags the predicted side. It is one dose-only rule plus the line every gate already prints;
  no resampling. Adopting it would be a `docs/DECISIONS.md` entry made before the card of any
  gate that uses it.
- Before extending (b) to weekly gates or the unsized monthly members: size it on D86 / D88 and
  on W43, W72, W77, W79 (follow-ups below).
- Do not adopt K (fails the power line in both regime-null-3 and here).

## Follow-ups

- **DEEPER**: (b) on the weekly designs (D86, D88, D86f) and on the remaining slow monthly
  members (W43, W72, W77, W79 US / JP), and a screen of W80-W96 for the class; card first.
- **DEEPER**: a second seed of (b) on M44 and M49 (the two narrow margins), if the lead wants
  them settled before adoption.
- **DEEPER (low)**: panel analogues (per-market TN within regime; a pooled flag) on W39, W55,
  W56; shift-wave-2 found the panel rule already within size there.
- **Do not redo**: SQ-both / K / (b) / b-flag / K-step on D46, D46f, M44, M47, M48, M49 with
  cells G, S, D, R, P, PS (seed 7401).

Rows logged in `tries.md`: 1 `note`.
