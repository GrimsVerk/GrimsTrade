# news-uncertainty-1: news-based policy uncertainty as a gate, a kill-only pass (W111 `news-uncertainty`: Baker-Bloom-Davis EPU, against its own past five years, before a higher US excess return next month, t +2.41, rank 1 of 41 earlier-dose calendars; the family bar is far away and a replication must be carded first)

Lane `news-uncertainty-1` (WIDER, desktop lead 2026-12-08; a new input class "news counts", the
owner's theme; inputs-map-1's `news-uncertainty-count`, PR #408), 2026-12-08 (UTC, about
05:25-06:00). Branch `news-uncertainty-1` (from `main` 8ef8580), PR #423 into `main`. Research
only: fake money, cached public data, no change to the gym, the daily runner or the live
strategies. Train only: no dose month after 2025-08, French data read to 2025-10.

- **No download, no network.** Inputs cached by data-wide-3 (PR #401): Baker-Bloom-Davis EPU and
  EMV (`snaps.DW3_EPU_PIN`; CC BY 4.0, cite Baker, Bloom and Davis 2016, Baker, Bloom, Davis and
  Kost 2019, and www.PolicyUncertainty.com), SF Fed Daily News Sentiment Index
  (`snaps.DW3_SFFED_PIN`; cite Shapiro, Sudhof and Wilson; Buckman, Shapiro, Sudhof and Wilson
  2020); French factors (`snaps.FRENCH_PIN`). **No Yahoo file and no request to any Yahoo host;
  no FRED or ALFRED file**; no module from fred-exit-1's section 5 list was run or imported (the
  gate code of `wide55` was copied into `research/lib/newsunc1.py` without its top-level `macro`
  and `wide53` imports). Only statistics of the data are reported; no rows.
- Card [`cards/news-uncertainty-1.md`](cards/news-uncertainty-1.md), pushed before any number
  (4d7ce4f, 05:30:21 UTC). Before it only coverage was printed: sheet names, column labels, first
  and last month, counts, the SF Fed `Methodology` sheet's text.
- Code `research/lib/newsunc1.py`, offline tests `tests/test_newsunc1.py` (8). Output
  [`results/news-uncertainty.md`](results/news-uncertainty.md); dry run
  [`results/news-uncertainty-1-dry.md`](results/news-uncertainty-1-dry.md), pushed e0c62f9 before
  the real run. One dry run, one real run.

**Count carried in** (`gate-null.md` on `main` 8ef8580, recounted): **138 mechanisms, 29 tested
by a strategy, none passed; 105 gates, six kill-only passes (W32, W36, W45, W53, W73, W99), all
six killed by their replications; bar 0.10 / 138 = 0.00072.**

## Why this lane (the lead's waiver, the look-ahead rule for text)

EPU had been scored once and parked ("heavily studied, fails unseen", data-wide-1). The lead
waived F1 for information-class lanes and kept F2, the placebo gate and the family bar. The card
states the channel (a policy-uncertainty risk premium, Pastor and Veronesi; slow diffusion; limits
to arbitrage) and the sign b > 0. F2 passes with the controls c12, c1, rv (newspapers write more
about uncertainty after falls; corr(D, c12) -0.25, corr(D, rv) +0.39 on the gate rows). The text
rule: only dictionary or count measures fixed by their authors, no language model. EPU is a
three-term-set article count; its term sets were chosen by the authors with a human audit
(2012-2013), after most of the sample, to match human readings, not returns (a mild look-ahead in
the dictionary's choice, shown by the 2013- cell). The SF Fed sentiment lexicon was built around
2016-2017 and the index is re-estimated on the whole sample at each update: look-ahead before
2017, so shown only. EMV fails F2 (built to track market volatility): shown only.

## W111 `news-uncertainty`

Dose D(m) = ln E(m) minus the mean of ln E over m-60 .. m-1, E = `Main News Index` (BBD
news-based EPU, 1900-01 .. 2025-08 used; the historical index spliced to the modern one; from
1985 identical to the legacy sheet's news index, the dry run's source check: corr 1.0000, max
|log ratio| 0.0000). Outcome French Mkt-RF of month m+2 (row m enters at the end of m+1);
controls c12, c1, rv; NW 2; 1,180 rows 1927-05 .. 2025-08.

| Item | Value |
|---|---|
| Dose | 1,448 months 1905-01 .. 2025-08, no gap; SD on gate rows 0.316 (log points); lag-1 acf 0.674 (below 0.8: surrogates shown, not gating); end gap 2.20 (IAAFT family) |
| corr with controls | c12 -0.25, rv +0.39 |
| **b, t** | **+1.295 % a month per log point (+0.41 % a month per SD), NW t +2.41** (predicted b > 0) |
| Rank, 41 earlier-dose calendars (k 25..103) | **1** (shifted median -0.30, SD 0.89, 5-95% -1.88 .. +0.82) |
| Rank, 41 IAAFT surrogates (shown) | 1 (median -0.08, SD 1.08) |
| Rank, 41 phase surrogates (shown) | 2 (median -0.40, SD 1.06) |
| Regime lines | mid-sample cut 1976-07 no flag (pre-window gap -0.45 SD, shifted median -0.30, rotation median -0.37); 1985-01 (splice) no flag; **2009-01 FLAG (easy side)**, shown, dose +0.34 SD, outcome +0.12 SD, r_break +0.006 |
| **Verdict** | **PASS (kill-only)**: b > 0, t >= +2, shifted rank 1 <= 2; surrogates not gating (acf1 < 0.8), and both families rank it 1 and 2 anyway |

Shown cells (not gating): 12-month horizon t +1.23; no controls +1.89; rows 1927-05 .. 1984-12
(the historical index; outside Brogaard-Detzel) **+1.04** (692 rows), 1985-01 .. 2012-12
(Brogaard-Detzel's years) **+2.70** (336), 2013-01 .. 2025-08 (after the dictionary was fixed)
**+1.53** (152); ln level not demeaned +2.11; without 2020-03 .. 2021-12 +2.24, without 2008-09 ..
2009-06 +2.41, without 1929-10 .. 1932-12 +1.84; rows 1990-2025 legacy source +2.64 = main source
+2.64 (identical series); EMV (fails F2) rows 1990-2025 +1.67; SF Fed sentiment (predicted b < 0)
rows 1985-2025 +0.49, rows 2017-2025 -1.27 (104 rows).

## Reading

- **The gate's conditions are met, on the kill-only side.** The true t (+2.41) is above every
  one of the 40 earlier-dose calendars (their 95th percentile is +0.82) and above all 40 IAAFT
  surrogates. A rank of 1 of 41 is a p of about 0.024, far from the family bar of 0.10 / N
  (about 0.0007): **nothing changes in the book**, and by the repo's rule a kill-only pass needs a
  replication carded before any number (all six earlier kill-only passes died there).
- **Where it comes from.** The sign is positive in all three eras, but only Brogaard and Detzel's
  own years (1985-2012, t +2.70) are significant alone. The years the literature had not used
  give +1.04 over 58 years (1927-1984) and +1.53 over 12 years (2013-2025): consistent with the
  sign, not proof of it. The 1929-1932 fall carries part of the full-sample t (+1.84 without it);
  2020 and 2008-09 do not.
- **Short-lived.** The 12-month horizon t (+1.23) is lower than the 1-month t: if real, the
  premium is paid in the month or two after a spike, which fits a premium on short uncertainty
  episodes more than a slow state.
- **Controls matter a little.** Without the controls t is +1.89: high EPU comes with high
  realised volatility and recent falls; holding those fixed sharpens the dose's link.
- **The 2009 flag** says the post-2008 years have both higher EPU (relative to its past five
  years) and higher returns on average, the easy side for b > 0; the 1976 and 1985 cuts show no
  such step, and the 2013- cell alone is +1.53.
- **Sentiment (the other hypothesis) shows nothing**: +0.49 on 1985-2025 (against the predicted
  b < 0), -1.27 on the 104 clean months after 2017. EMV, which tracks market volatility, is weaker
  than EPU (+1.67).
- Seen before (card): W34's wrong-sign t (+1.19) on news fear words leaned the same way in
  1927-1963; Brogaard and Detzel's result covers 1985-2012. The card's guess was P(pass) 4%.

## Verdict

- **W111: PASS (kill-only), unreplicated.** News-based policy uncertainty, against its own past
  five years, is followed by a higher US excess return next month (t +2.41; rank 1 of 41 shifted,
  1 of 41 IAAFT shown). The smallest rank p (0.024) does not reach the family bar; no strategy
  follows. A replication on data this test did not use is required next (Follow-ups).

## Limits

- **No vintages.** EPU is re-normalised and its newspaper sets changed (the historical index uses
  fewer papers; the modern one has been re-sourced) `[memory]`; a common re-scaling cancels in the
  dose, a change of newspaper mix does not. The splice method at 1985 is not in the file; the
  splice regime line shows no step.
- **Dictionary chosen late.** The E, P, U term sets were fixed in 2012-2013 with a human audit
  over the sample `[memory]`. They were not fitted to returns, but the 1927-2012 rows use words
  picked with hindsight about what "policy uncertainty" meant; the 2013- cell (+1.53, 152 rows)
  is the only fully clean one and is short.
- **Release.** The month-m value is assumed known by the end of m+1 (BBD update early in the next
  month `[memory]`); the historical part is a retroactive count of text that was public then.
- **Power.** acf1 0.674 over 1,180 rows is about 230 effective observations; the gate is
  kill-only by construction.
- **Sources.** CC BY 4.0 (EPU, EMV) and the SF Fed's site policy (credit, no private gain);
  statistics only, raw files never committed. Literature priors from memory, marked; no paper was
  re-read in this lane.

## Counting

- Card's proposal: **W111 new** (policy uncertainty as a priced state, Pastor-Veronesi, read from
  newspaper counts). Reviewer options: W34's mechanism (fear words in the news; same input class,
  opposite predicted side) or the uncertainty premium of W24 / W66 / W103 (forecaster and
  inflation uncertainty, on bonds).
- **As proposed: 139 mechanisms, 29 tested by a strategy, none passed; 106 gates (main's 105 plus
  W111), seven kill-only passes (W32, W36, W45, W53, W73, W99, W111), six killed by their
  replications, W111 pending its replication; family bar p < 0.10 / 139 = 0.00072.** Under W34's
  or W24's mechanism: 138 / 106 / 0.00072. Pending on other branches and not in this count:
  W105, W107-W109. The lead decides.
- **Lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W111 under
  W27's mechanism.** The register already holds the policy-risk / political-uncertainty premium
  of Pastor and Veronesi (JFE 2013): W27 `congress-workload` (wide-15) named it, W75
  `rule-intensity` (wide-46) was counted under it as a second dose (executive rules instead of
  roll calls), and W41 `cabinet-collapse` (wide-25) cites it too. W111's channel 1 is the same
  premium; a newspaper count is a third dose, not a new mechanism (the standard of W75 under W27
  and W103 under W24). W27, W41 and W75 (all dead, b > 0 predicted) belonged on the card's
  "seen before" list. **On main after #410, #412, #413, #418, #420 (141 / 30 / 110): 141 mechanisms, 30
  tested by a strategy, none passed; 111 gates, seven kill-only passes (W32, W36, W45, W53, W73, W99,
  W111), six killed by their replications, W111 pending R111; family bar p < 0.10 / 141 =
  0.00071.**
- **Review re-run from cache** (no new cell, not a try): t +2.45 / +2.41 / +2.40 / +2.41 /
  +2.21 with NW 0 / 2 / 6 / 12 / 24 lags, rank 1 of 41 shifted calendars at every lag (NW 2 does
  not flatter); IAAFT 1 and phase 2 of 41 reproduced. Dose rho2/rho1 0.81, rho_12 0.31, one-year
  root phi_12 0.91: acf-rule-1's proposed (not adopted) "persistent beneath jitter" flag would
  fire, and a "both families" rule would still pass (ranks 1 and 2). Rows 1933-01 .. 2025-08
  alone: t +1.84 (the carded cell without 1929-10 .. 1932-12 agrees); 1927-05 .. 2012-12: +2.06.

## Follow-ups (not done here)

- **R111, a replication carded before any number (DEEPER, needed).** The same dose (ln EPU minus
  its past 60 months), outcome, controls and placebos on a non-US market the gate did not use:
  BBD's country news indices (for example the UK, Canada, Germany, Japan; CC BY 4.0 on the same
  site, not cached; the site's robots.txt returned 404 in data-wide-3) against the country's
  market excess return (French international files or JKP country returns, `snaps.DW3_JKP_PIN`).
  Pooled with country dummies or per country, fixed on its card. Not the American Stories count:
  it overlaps W111's 1927-1963 rows and is not independent.
- Do not redo W111 with other windows, horizons, transforms, EPU categories, EMV trackers or
  sentiment measures; the shown cells stay shown.
