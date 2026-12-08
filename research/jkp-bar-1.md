# jkp-bar-1: no JKP global factor, theme or fixed combination beats the trend bar after publication, in the US or outside it; killed at the pick bar and the mechanism bar, even before costs

**Verdict: killed. 0 of 140 factors (US), 0 of 140 (world ex US), 0 of 26 themes and 0 of 6 fixed
combinations reach the mechanism bar (z 3.19), let alone the pick bar (z 4.78), net of costs;
gross of any cost the best is trend plus all factors outside the US at z +3.00, still below 3.19.
Kill-only, as the card's power plan expected. The lane's tries move the pick bar (lead's call,
register re-run): N 1,448 -> 1,761, N_eff 656 -> 798, z 4.78 -> 4.84.**

Lane `jkp-bar-1`, 2026-12-08 (UTC). Branch `jkp-bar-1` from `main` e1ba0e5a, PR #458. Research
only, CPU, one process, no network: 0 bytes downloaded, no new host, no Yahoo or P8 request.

- Card [`cards/jkp-bar-1.md`](cards/jkp-bar-1.md), pushed before any number (950b764b, not
  amended).
- Code `research/lib/jkpbar1.py` (Table 9 parser, cost class, Li-Ji effective N, trend plus) and
  `research/lib/jkpbar1_run.py` (scoring reuses `osapbar1`), tests `tests/test_jkpbar1.py` (5,
  offline), pushed before the run (1cd070e9). One logged run (16:56 UTC; a first attempt stopped
  at the cache-root check before reading any file): `GRIMSTRADE_DATA=<cache root> uv run python
  -I research/lib/jkpbar1_run.py` (about 1 minute; needs `pdftotext`).
- Tables: [`results/jkp-bar-1.md`](results/jkp-bar-1.md); every number in
  `results/jkp-bar-1.json`. 28 rows in `research/tries.md`.
- Data: Jensen, Kelly and Pedersen (2023), "Is There a Replication Crisis in Finance?", Journal
  of Finance 78(5); global factor data from jkpfactors.com, cached by data-wide-3 (#401, pin
  `DW3_JKP_PIN`), licence **CC BY-NC 4.0** (non-commercial; CoS ruling 2026-12-08 05:42 UTC: free
  and open for our use). Code read the files; this record and the results show statistics only;
  no return row was printed, logged or committed. Publication years and clusters from Table 9
  of the cached JKP documentation. Ken French monthly factors for the yardstick.

## In plain words

JKP publish 153 stock "factors" (long the stocks a published paper says should do well, short
the others), rebuilt the same way in the US and in other countries. Each was scored only on the
years after its paper appeared, against the project's trend rule, after trading costs. None
comes close: the best US factor ties trend (z -0.02), the best outside the US is z +0.72. Mixing
all of them, by theme, or half-and-half with trend does not help either: after costs every mix
is worse than trend alone. Even with no costs at all, nothing reaches the easier "real effect"
bar. Same answer as the OSAP, AQR and BSV lanes, now on the 1986-2025 non-US sample as well.

## Results (difference form vs `tsmom12`'s rule on the US market above bills; z = d / SE)

| Candidates (post-publication) | Scored | Net: z >= 1.645 / 3.19 / 4.78 | Net max z | Gross: z >= 1.645 / 3.19 / 4.78 | Cleaner negatives (upper 95% d < +0.31) | Verdict |
|---|---:|---|---:|---|---:|---|
| S-US single factors | 140 | 0 / 0 / 0 | -0.02 | 0 / 0 / 0 | 129 (105 strong, < 0) | killed |
| S-XUS single factors (world ex US, 1986-) | 140 | 0 / 0 / 0 | +0.72 | 5 / 0 / 0 | 117 (88 strong) | killed |
| Themes (13 clusters x 2) | 26 | 0 / 0 / 0 | -0.58 | not run | 26 (20 strong) | killed |

Fixed combinations (net, 1x; gross beside):

| Combination | Window | SR net | Trend SR | d | z net | z gross | z 2x | Verdict |
|---|---|---:|---:|---:|---:|---:|---:|---|
| C1-US all factors, equal weight | 1995-01..2025-10 | -0.12 | 0.72 | -0.84 | -2.77 | -0.84 | -4.67 | killed (strong negative) |
| C2-US cluster-balanced | 1995-01..2025-10 | -0.47 | 0.72 | -1.19 | -4.10 | -0.19 | -7.86 | killed (strong) |
| C3-US trend plus C1 | 1997-01..2025-10 | 0.33 | 0.66 | -0.33 | -1.55 | +1.30 | -4.37 | killed (upper bound +0.02: clean) |
| C1-XUS | 1997-01..2025-10 | -0.10 | 0.66 | -0.76 | -2.46 | +1.12 | -5.98 | killed (strong) |
| C2-XUS | 1997-01..2025-10 | -0.48 | 0.66 | -1.14 | -3.78 | +1.54 | -8.84 | killed (strong) |
| C3-XUS trend plus C1 | 1999-01..2025-10 | 0.32 | 0.61 | -0.29 | -1.28 | **+3.00** | -5.89 | killed (upper bound +0.08: clean) |

Against the six-asset `tsmom12` (1994-03..2025-10): C1-US z -3.38, C3-US -1.91, C1-XUS -3.12,
C3-XUS -1.73.

What the costs do: post-publication the average US factor earns 0.11% a month gross and -0.09%
net (world ex US 0.15% and -0.05%). Costs move every combination from "fails" to "fails by
more"; they never decide the verdict: gross, the best candidate of the lane (C3-XUS, z +3.00)
is still below the mechanism bar, and no single factor or combination reaches it. The one
gross number worth a sentence: trend plus all factors outside the US adds Sharpe before costs
(d +0.78, positive in both halves), as PR #416 found on BSV's 1880-2016 series; with costs it
turns to d -0.29, the same fate as #416's z +3.80 after bsv-turnover-1's measured turnover.

## Empirical null (question 4) and the two lenses

- The 34 factors whose original paper found no significant effect (Table 9 "Orig. Signif. 0"; 24
  scored post-publication: the 10 of them without a cited paper are dated 2023 and too short;
  the card's "11 of those cite no paper" is off by one, the 11th paperless factor is Orig.
  Signif. 1) reach neither 3.19 nor 4.78 in the difference form, in any window, location or
  cost level; at 1.645 one does, gross, full sample, US. Neither do the 116 "significant" ones
  post-publication: the difference form's false-pass rate at the bars on published-but-weak
  factors is 0 here, as on OSAP's placebos.
- Alpha form (beside, never deciding): post-publication net, 0 of 280 factor tests reach 4.78
  (US 11 reach 1.645; world ex US 7 reach 3.19, max +4.17). Full sample net, US: 9 of 153 reach
  4.78 (5.9%), among them 1 of 34 nulls (2.9%; max alpha z +6.82); world ex US: 0. Same reading
  as osap-bar-1: an alpha-form z on published long-short portfolios over a sample that contains
  the paper's own years is weak evidence; nulls reach the pick bar at about 3%.

## Effective N and counting (lead's call applied)

- Li and Ji (2005) effective number of tests: US 47 of 140 scored factors (648 common months
  from 1971, mean pairwise rho +0.08); world ex US 49 of 140 (238 common months from 2006; the
  full set is complete only from 2006).
- Logged (28 rows): `baseline` 1; `search` 3 stating N (S-US "counts as 140 tries", S-XUS 140,
  themes 26); `variant` 6 (C1-C3 net, US and XUS); `robustness` 16 (gross, 2x, six-asset);
  `control` 1 (the Orig. Signif. 0 null, not counted); `screen` 1 (full sample, descriptive).
- **Lead's call: the search rows count at their stated N** (the register's rule since #434):
  140 + 140 + 26, plus the 6 variants and the `baseline` row (the register counts every
  `baseline` row of period `train` as selectable): **N + 313**. `research/register/BAR.md`,
  regenerated by the register on this branch (rows through 2026-12-08 17:10): N 1,448 -> 1,761
  (1,195 selectable, nine `search` rows at N 554, 12 live), N_eff 656 -> 798 at the measured
  rho 0.55, **pick bar z 4.78 -> 4.84** (independent: 5.00 -> 5.06). The run's own estimate
  (N + 312, A.3 simple form, `bar_after` in the results: N_eff 793, z 4.83) left out the
  baseline row and the register's form; BAR.md decides. Nothing of this lane lands near
  either bar; verdicts unchanged (they use the card's 4.78).
- Considered and not taken: counting S-US as a re-test of osap-bar-1's family (the same papers
  in another construction), and counting the searches at their Li-Ji N (47 + 49); either would
  have lowered the addition. No new mechanism, no gate; counts of mechanisms (141) and gates
  unchanged.

## Tests

- `tests/test_jkpbar1.py` (5, offline, synthetic): Table 9 parsing (year on a continuation
  line, name on the line above, factor with no paper, name run into its citation, a short name
  inside a description ignored, missing factor raises), post-publication start and cost classes,
  Li-Ji effective N at its extremes, trend-plus weights.
- On the real file: all 153 factor names found once in Table 9, cluster counts as in JKP (22 / 18
  / 18 / 17 / 12 / 12 / 11 / 11 / 8 / 7 / 6 / 6 / 5). Table 9's sign is swapped against the
  data's `direction` for `seas_16_20na` and `seas_16_20an`; the returns are signed by the data's
  `direction`, so the table's sign was not used.
- `tests/test_no_downloaded_data.py` passes; ruff, ruff format and mypy clean.
- Review re-run (offline, `JKP_NOLOG=1`, from the cached files): every statistic equal; the
  results files differ only in the `generated` time and in the last digits of the Li-Ji float
  (46.99999999999995 against 46.999999999999936; eigenvalue rounding), i.e. 47 and 49 again.

## Limits

- **Costs are class haircuts, not measured** (the JKP files carry no turnover; the stock-level
  data need a commercial database). The cluster-to-class map was fixed on the card; JKP's
  "Seasonality" cluster also holds slow accounting factors (net debt issuance, the KZ index,
  taxable income), which the 0.60% a month haircut treats harshly: that theme's net numbers
  (z -9.60 US, -14.76 XUS) overstate its cost. It changes no verdict: the gross counts bound
  every question and nothing reaches 3.19 gross.
- No netting across factors in C1-C3 (harsh to the combinations); world ex US uses the US
  haircuts (kind to it). The converse of the Seasonality point: JKP put `seas_16_20na` (a
  monthly-changing seasonality signal) in the Accruals cluster, so it carries the low 0.10%
  haircut (kind to it; no verdict depends on it).
- The list of 153 is JKP's 2023 list; post-publication months are out of sample per paper, the
  list is not (bias favours the factors: it strengthens the negative). Publication by the
  citation's year (working papers circulate earlier, so the windows start late: kind to the
  factors).
- 13 factors have fewer than 60 post-publication months (11 without a cited paper, dated to JKP
  2023; `corr_1260d` and `rmax5_rvol_21d`, published 2020) and are not scored.
- JKP rebuild every series from today's data; the world-ex-US region is JKP's aggregation across
  countries whose number grows over time (not checked here).
- Yardstick: a US long-or-cash proxy of `tsmom12`; the six-asset robustness agrees.
- B7: long-short portfolios cannot be held by the paper broker; even a pass would not have been
  a pick.

## Follow-ups (not run)

- None recommended on this evidence. The trend-plus-factors question is now negative after
  costs on three sources (BSV after measured turnover, AQR, JKP US and ex US).
- DEEPER (methods, already queued by osap-bar-1): the alpha-form calibration against bootstrapped
  nulls; this lane adds a second placebo set (JKP Orig. Signif. 0) with full-sample alpha-form
  false passes of about 3% at 4.78.
