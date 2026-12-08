# sentiment-joint-null-1: calibrated nulls for the two-dose regression of W114 and W117

Lane `sentiment-joint-null-1`, 2026-12-08 (UTC), branch `sentiment-joint-null-1`, PR #487. This is
research only: no strategy, no pick, no gate, and no change to the runner or the live books. The
card [`cards/sentiment-joint-null-1.md`](cards/sentiment-joint-null-1.md) was pushed (a116af96)
before any number. Code: `lib/sentimentjoint1.py` (reuses `lib/sentimenteu1.py`,
`lib/ecindustry1.py` and `paneldksize1.shared_phase`). Offline tests:
`tests/test_sentimentjoint1.py` (7). Tables:
[`results/sentiment-joint-null-1.md`](results/sentiment-joint-null-1.md). This is W117's DEEPER
follow-up (`ec-industry-1.md`).

**Verdict: consumer confidence adds nothing calibrated beyond industry confidence (conditional p
0.21; 21st percentile of the joint null). Industry's part beyond consumer is borderline: p 0.020
under the purpose-built conditional null, but only at the 5.1st percentile of the joint null, so by
the card's rule (when the two nulls disagree, the weaker reading) it is not established. W114 and
W117 are one survey-confidence signal; W114's pass is not a separate consumer-sentiment result.
No count changes.**

**Lead's note (review, 2026-12-08, after this record was written):** R114 (#480) killed W114 and
R117 (#491) killed W117 in their replications (both PRs in review, not yet merged). The joint
null above stands as a description of the 2006-2025 sample, but both gates are now killed, so
the SUMMARY wording proposed below is replaced by: **"W114 and W117 were one survey-confidence
signal; both were killed by their replications (R114, R117)."** The longer wording below is kept
as this lane's original proposal, for the record only.

## What was run (the card's, unchanged)

- **The regression:** W117's cell 4. On the 2,486 rows where both doses exist (11 countries, dose
  months 2006-01..2024-12, outcome the mean French local value-weighted `Mkt` over m+1..m+12),
  pooled OLS on z industry, z consumer, W114's five z controls and country dummies, DK t with 12
  lags. The re-run reproduces W117's cell exactly (below).
- **Null 1 (joint, both slopes zero):** 10,000 shared-phase surrogates of a 22-column grid (11
  industry and 11 consumer doses), with one random phase per frequency common to all 22 columns,
  rank-remapped to each column's own values. This keeps each dose's autocorrelation, the
  cross-country correlation and the industry-consumer correlation at every lag. Outcomes,
  controls and rows stay fixed. Seed 8118.
- **Null 2 (conditional, "adds beyond"):** per country, industry = a_i + c_i consumer + u. The
  residual u is redrawn by shared phase across the 11 countries, and the real consumer dose is
  kept, so the consumer-outcome link stays intact. Statistic: the two-dose industry t (seed
  8119). The same with the roles swapped for consumer beyond industry (seed 8120). 10,000 draws
  each.
- Draws ran in 20 chunks of 500 per null (chunk seeds `SeedSequence(seed).spawn(20)`), on 8
  worker processes with BLAS threads 1. The whole run took about a minute. Our own t values are
  checkpointed under `<cache>/sentiment-joint-null-1/2026-12-08/chunks/` and are not committed.

## Result

| Same 2,486 rows | b per SD | DK t | Null 1 percentile (joint) | Null 2 p (adds beyond) |
|---|---:|---:|---:|---:|
| Industry alone | -0.66 | -4.94 | 0.12% | - |
| Consumer alone | -0.44 | -4.67 | 0.28% | - |
| **Both: industry** | **-0.55** | **-2.93** | **5.06%** (null 5% quantile -2.93) | **0.020** (null 5% -2.50) |
| **Both: consumer** | **-0.17** | **-1.31** | **21.3%** (null 5% quantile -2.41) | **0.208** (null 5% -2.22) |

- **Null 1, joint:** the industry t lies exactly at the null's 5% quantile (5.06%, Monte Carlo SE
  about 0.22 points, so it cannot be told apart from 5%). The consumer t is ordinary (21%). In
  the two-dose model the nulls are narrower than in one-dose models (95% |t| 3.31 for industry and
  2.81 for consumer, against 3.50 and 3.37 alone), but still wide: |t| >= 2 happens in 32% and 20%
  of the draws. The single-dose percentiles on the same draws (0.12% and 0.28%) agree with W117's
  0.1% and W114's 0.4%, which were based on 1,000 draws each. 0.82% of the draws have both t values
  at or below the real pair.
- **Null 2, conditional:** with the real consumer dose kept, industry's own part gives t -2.93
  against a null centred at -0.11 (SD 1.57), so **p 0.020: "adds beyond the other"** by the card's
  threshold (p <= 0.05). With the real industry dose kept, consumer's own part gives t -1.31
  against a null centred at -0.07 (SD 1.39), so **p 0.208: "does not add beyond the other"**
  (p > 0.10). Taken alone, the purpose-built test gives the card's **outcome A**.
- **Projection diagnostics:** per country the two doses correlate +0.42 (SE) to +0.77 (ES). The
  slope of industry on consumer ranges from 0.34 (IE) to 1.30 (FI). The residual acf1 is
  0.75-0.97, so the redrawn residuals are persistent, as the card expected.

## Reading (the card's rules applied)

- **Consumer beyond industry: does not add.** Both nulls agree: the consumer slope in the
  two-dose model is ordinary under the joint null (21%) and under its own conditional null
  (p 0.21). **This weakens W114 as a separate result.** W114's pass stands as a pass of the claim
  it tested: consumer confidence alone predicted lower 12-month returns in 2006-2025. But what it
  carries is calibrated as nothing beyond what it shares with industry confidence. It is not
  evidence for consumer sentiment as such.
- **Industry beyond consumer: borderline, not established.** The conditional null gives p 0.020,
  but the joint null puts the same t at its 5.06th percentile, inside the 90% central band by a
  hair. The card fixed in advance that when the two nulls disagree for a dose, the record reports
  both and proposes the weaker reading. So W117's record line "the industry series carries more
  of it" goes to the summary only as **borderline**: the point estimates and the conditional test
  favour industry, and the joint null does not confirm it. A fair plain reading is that, if
  either series carries the signal on its own, it is industry and not consumer, at a significance
  that this sample cannot settle.
- **Applying the card's outcome table** with the weaker reading for industry: consumer "does
  not add" and industry is "not shown to add". That gives outcome **C/E**: the two indicators are
  **one shared survey-confidence signal**, consumer is clearly not separable from industry, and
  industry's separate part is borderline. Outcome A, from the purpose-built test alone, would have
  said the same about consumer and more about industry. The difference is only in how strongly
  industry's separate part may be stated.
- **Power, as the card warned:** with the doses correlated +0.65 and an effective N of about 27
  country-years, a failure to separate is a weak negative. The joint null's industry 5% quantile
  sits exactly at the real t, so a few more years of data could move it either way.

## Counting and the SUMMARY wording (proposed to the summary lane)

- **No change to any count:** no gate, no gate row, no mechanism, and no gate verdict changed.
  W114 and W117 remain one mechanism (survey confidence as a contrarian predictor of country
  returns), with two gates, both kill-only passes, not independent. The count carried in
  (`gate-null.md` on `main`) is unchanged.
- **Proposed SUMMARY wording** (superseded by the Lead's note above; kept for the record): "W114 (consumer) and W117 (industry) are
  one survey-confidence signal. In one regression with calibrated nulls, consumer confidence adds
  nothing beyond industry confidence (p 0.21). Industry's part beyond consumer is borderline
  (p 0.020 conditional, 5th percentile joint). So W114 is not a separate consumer-sentiment
  result, and the pattern reads as a business-cycle survey signal in a short sample (2006-2025;
  weak or reversed for industry in 1985-2005)." Do not cite the two passes as two results, and do
  not cite "industry carries more of it" without "borderline".

## Review checks (2026-12-08, after merging main)

- Card a116af96 unchanged since its push, before the code (aa87db1d) and results (f6ceb7a9)
  commits.
- Reduced re-run: three of the twenty chunks per null (0, 7, 13; 1,500 draws each) recomputed
  from their seeds are identical to the saved chunks; on those 1,500 draws (with the rounded real
  t) the joint percentiles are 5.33% (industry) and 21.1% (consumer), the conditional p 0.019
  and 0.212, against 5.06%, 21.3%, 0.020 and 0.208 on all 10,000. The report rebuilt from the
  saved chunks matches `results/sentiment-joint-null-1.md` line for line.
- The run used 8 worker processes, above the evening burst's 3-4 worker cap (about a minute of
  CPU); noted, no effect on the numbers.

## Limits

- The conditional nulls project one dose on the other at the same month only. Lead-lag links
  between the two doses are broken in the surrogates. With doses this persistent the effect
  should be small, but it is untested.
- Both nulls keep outcomes and controls fixed and redraw only the doses, as W114's joint null
  did. Any common shock that moves both the survey and later returns through a channel other
  than the dose is kept in y and broken in the doses. That is the intended null.
- Same vintage limits as W114 and W117: today's seasonally adjusted series with back-cast
  corrections.

## Data

- No new request. Only cached files W114 and W117 read: DG ECFIN Business and Consumer Surveys
  (European Commission, CC BY 4.0), Eurostat controls (CC BY 4.0) and Ken French's international
  country files. Nothing downloaded is committed. No Yahoo request, no P8 file, no private-id
  source, no ECB API call. CPU: 8 worker processes for about a minute, BLAS threads 1.

## Follow-ups

- DEEPER (already listed under W117): W114's planned replication on the EC countries the paper
  did not use, run with **both** doses and this lane's two-dose nulls, so that the separation
  question gets out-of-sample data.
- DEEPER (optional, cheap): conditional nulls with a lead-lag projection (e.g. +-6 months) as a
  check on the contemporaneous-only limit.
