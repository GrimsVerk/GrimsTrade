# tankan-xc-1: Japan's TANKAN business-conditions DI (as first published) in W117's design: fails

**Verdict: FAIL (kill-only). In Japan in 1981-2025, high large-manufacturer business conditions
were followed by somewhat lower 12-month returns, but not by enough to separate from chance: b
-0.33 % a month per SD, Newey-West t -1.30, the 19th percentile of the phase-surrogate null,
rank 19 of 41 among the earlier-dose calendars. The sign is W117's, but the slope comes from the
years before 2004. In the 2004-2025 years (new survey basis, first-release values) the slope is
zero (t +0.06). W117's claim does not replicate in Japan.**

Lane `tankan-xc-1`, 2026-12-08 (UTC), branch `tankan-xc-1`, PR #492. Research only: no strategy,
no pick, no change to the runner or the live books. Card
[`cards/tankan-xc-1.md`](cards/tankan-xc-1.md) pushed (258e2fa8) before any number; code
`lib/tankanxc1.py` and offline tests `tests/test_tankanxc1.py` (8) pushed (33021441) before the
dry run; dry run [`results/tankan-xc-1-dry.md`](results/tankan-xc-1-dry.md) pushed (88531bbc)
before the one real run; tables [`results/tankan-xc-1.md`](results/tankan-xc-1.md). Gate label
**TK1**, gate id **W122** (card label "W-new"; number given by the lead at review). Source: `ideas-triage-2.md` rank 3 (`tankan-xc`), the
second, independent replication of W117 (EC industry confidence, kill-only pass; since killed by its
own replication R117, #491, merged while this lane ran).

## The test (the card's)

- **Dose:** Bank of Japan TANKAN business-conditions DI, large enterprises, manufacturing, actual
  result (`TK99F1000601GCQ01000`, "favorable" minus "unfavorable"), the value as first published
  (the API keeps first releases at every sample revision; tankan-api-1), **minus its mean over the
  previous min(40, available) surveys** (at least 20). W117 itself subtracts no trailing mean: its
  dose is the level against the country's mean over the whole fit window. That exact analogue (the
  DI level with a constant) is shown beside the primary.
- **Dating:** from the March 2004 survey, the release month in the Bank's archive; before that,
  the end of the month after the survey quarter (conservative, no look-ahead). Each month carries
  the newest survey known by its end; the outcome starts the next month.
- **Outcome:** mean French Japan local value-weighted `Mkt` over m+1..m+12 (W117's outcome).
- **Controls:** the three of W117's five that exist for Japan in open cached data: trailing
  dividend yield (French), JGB 10-year (9-year before 1986-07) minus 1-year, and the 1-year yield
  minus its previous 6-month mean (Ministry of Finance). Inflation and production growth are
  missing (no open monthly Japanese series over these years in the cache; FRED-origin copies not
  used).
- **Fit and nulls:** OLS with a constant, Newey-West t with 12 lags; 1,000 phase surrogates of the
  quarterly dose (seed 8112); 40 earlier-dose calendars (s = 25..103 months); rule (b). Kill-only;
  predicted b < 0.
- **Data forced one change in the rows, inside the card's rule.** The card estimated rows from
  1979-07 (about 546). The 1-year JGB yield is missing for 1978-06..1980-07 in the Ministry's file,
  so the detrended-rate control (which needs months m-6..m) starts in 1981-02: **527 rows,
  1981-02..2024-12.** The card's row rule (all three controls present) was applied unchanged.

## Result

| Condition (all needed; kill-only) | Value | Met |
|---|---|---|
| 1. b < 0 | **-0.33 % a month per SD** (-0.65 per 2 SD) | yes |
| 2. NW t <= -2 | **-1.30** | no |
| 3. calendar rank <= 2 of 41 | 19 of 41 on the 443 calendar rows from 1988-02 (true t there -0.91; calendars median -0.72, 5% -1.78, 95% +2.63) | no |
| 4. phase-surrogate null | t at the 19.2nd percentile; 5% quantile -2.62, 95% abs t 3.10, SD 1.56, P(abs t >= 2) 0.197 | no |
| 5. rule (b) | in scope (acf1 0.978); STEP no (Delta_x -0.11 SD, break 1992-01); FLAG no (Delta_y +0.31 SD); does not act | yes |

- **Effective N.** 527 monthly rows, 43.9 non-overlapping 12-month windows, one market. The
  quarterly dose is slow: `n_eff` 24 of the 177 surveys behind the rows. **Effective N about 44
  years** (fewer if the dose's persistence is counted). The NW t is oversized here too (|t| >= 2
  in 20% of surrogates), so the percentile is the evidence.
- **Release dating.** 91 surveys dated by the archive (2004 Q1 on, none missing), 119 by the
  conservative rule.

## Shown cells (not gating)

| Cell | b per 2 SD | t | rows |
|---|---:|---:|---:|
| k = 1 / 6 / 24 | -0.65 / -0.86 / -0.32 | -1.19 / -1.83 / -0.80 | 538 / 533 / 515 |
| No controls | -0.70 | -1.63 | 527 |
| Dividend yield only | -0.65 | -1.57 | 527 |
| W117's exact analogue: DI level, constant | -0.69 | -1.51 | 557 |
| Old basis (surveys to 2003 Q4): trailing / level | -0.88 / -0.98 | -1.43 / -1.61 | 278 / 308 |
| New basis (surveys from 2004 Q1): trailing / level | +0.03 / -0.03 | +0.06 / -0.05 | 249 / 249 |
| Without dose months 1986-1991 | -0.52 | -1.04 | 455 |
| Without 2008-09 / without 2020-21 | -0.66 / -0.66 | -1.35 / -1.23 | 503 / 503 |
| Dollar returns | -1.33 | -2.63 | 527 |
| F2: past 12-month and 1-month return added | -0.67 | -1.34 | 527 |
| W117's years, rows 2006-2024 | -0.44 | -1.07 | 228 |

## Reading

- **Weak, and not where it would matter.** Every cell has W117's sign except the new-basis years,
  where the slope is zero with either dose. The negative slope comes from the old-basis years
  1981-2003, which also hold the 1986-1991 bubble and bust; without those six years t falls to
  -1.04. The 2004-2025 part is also the part dated by the real release and free of the 2004 break,
  so the cleanest part of the test shows nothing.
- **Size.** The slope per 2 SD (-0.65) is about half of W117's (-1.31) and similar to W114's
  consumer slope (-0.88), but Japan gives one market, not eleven, and its t stays near -1.3.
- **The dollar cell (t -2.63) is not evidence for the claim.** It is shown, not gating; dollar
  returns add the yen, and the slope there likely reflects the yen's moves over the cycle, not the
  equity premium. Read as post hoc.
- **Family.** With W113 (US factory managers' expectations, wrong sign) and now TK1 (Japan,
  flat in 2004-2025), the business-confidence reading has failed outside Europe twice. R117
  (#491, W117's frozen design on 16 other EC countries) failed too and killed W117, so TK1 is a
  third failure of the claim, not the decisive one.

## Counting

**One gate, W122, under W114's mechanism: the lead's call at review**, as the card proposed
(as W117: survey business confidence as a contrarian predictor of country returns; TK1 is
W117's design and claim on another survey; W113 had been counted under W36's mechanism). +1 gate,
no new mechanism. The mechanism has no live gate: W114 was killed by R114 (#480), W117 by R117
(#491). One design row in `gate-null.md`; two `note` rows in
`tries.md` (pick, gate). No count section.

## Data and requests

- **No new request.** Cached files only: TANKAN via the BOJ Time-Series Data Search API (cached by
  tankan-api-1; sha256 of the data file checked against its manifest: match) and its release-date
  file; Ministry of Finance JGB yields (cached by zc-curve-1); Ken French's international country
  files (data-long-4). Credit, as the Bank asks: "This service uses the API provided by the "Bank
  of Japan Time-Series Data Search." The Bank of Japan does not guarantee the content of the
  service." Source: Bank of Japan. Non-commercial research; no data file is committed or
  republished; every committed file holds statistics only.
- No Yahoo file or request, no P8 file, no private-id source, no ECB API call. CPU: one process,
  BLAS threads capped at 4.

## Follow-ups (not done here)

- DEEPER (cheap, if a TANKAN test is ever re-opened, as a new card): the pre-2004 survey months
  and real release dates (tankan-api-1's DEEPER item); the sample-revision level steps sized.
- WIDER: the BOJ API passes the source test, so Japanese CPI and production growth could be
  fetched to complete W117's control set; it would not change a verdict made under this card (no
  re-run).
