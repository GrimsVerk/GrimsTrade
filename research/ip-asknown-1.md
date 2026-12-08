# ip-asknown-1: W83 outside the US on industrial production as known (OECD Main Economic Indicators via the Dallas Fed real-time database, 17 markets, 1986-1999): fails, wrong sign (DK t +0.24)

**Verdict: FAIL (clean, wrong sign). Weak production growth, as people saw it at the time, does not
forecast higher market variance over the next three months in 17 markets outside the US in
1986-1999: b +0.0016 per point, DK t +0.24, earlier-dose calendar rank 32 of 41, phase-surrogate
rank 24 of 41. W83's mechanism (`slow-variance-load`) stays dead.**

Lane `ip-asknown-1` (WIDER follow-up of money-asknown-1, desktop lead 2, 2026-12-08 evening, about
17:00-17:30 UTC). Branch `ip-asknown-1`, PR #475 into `main`. Research only: fake money, open
data, no change to the gym, the daily runner or the live strategies.

- Card [`cards/ip-asknown-1.md`](cards/ip-asknown-1.md), pushed before any number (6151d1d6);
  code and tests pushed before the dry run (26268015); dry-run output appended to the card and
  pushed before the real run (660ffbd1). Before the card only coverage was read (issue dates,
  publication lags, JKP dates, day counts and stock counts). One real run; output
  [`results/ip-asknown-1.md`](results/ip-asknown-1.md).
- Parser reused by import from `research/lib/moneyasknown1.py` (`parse_sheet`, `check_manifest`,
  `mi`). The branch merged `origin/money-asknown-1` while #451 was open; #451 has since merged.
- **Data.** No new request. Industrial production sheets of the Real-Time Historical Database for
  the OECD (Federal Reserve Bank of Dallas; Fernandez, Koenig and Nikolsko-Rzhevskyy 2011),
  underlying data OECD Main Economic Indicators (OECD): both cited. 19 files read (18 candidates
  and the US), each checked against inputs-wide-1's sha256 manifest. Dallas Fed terms:
  reproduction for no private gain, credited to the Bank. Country market returns: Jensen, Kelly
  and Pedersen global factor data, daily, vw_cap (CC BY-NC 4.0, non-commercial; cached by
  data-wide-3, sha256 checked). Files never committed; statistics only. **No Yahoo file or
  request, no P8 file, no private-id source.**

## Design (W83's, with the deviations the data force; all fixed on the card)

Row (i, m) enters at the end of month m+1. Dose G_i(m) = 100 ln(IP(L) / IP(L-4)) inside the newest
MEI issue known at entry (issue month v known from v+1, so v <= m; v >= m-2), L that issue's
newest quarter with L-4 present, L ending at most 8 months before v. Outcome y = ln of the sum of
squared daily USD excess market returns over m+2..m+4; controls rv, rv12, c12, c1 from the same
country series; country dummies; Driscoll-Kraay t by month, 3 lags. Pass (kill-only): b < 0,
t <= -2, rank of -t <= 2 of 41 earlier-dose calendars (k 25..103 odd) and <= 2 of 41 surrogates
(gating, acf >= 0.8), seed 5183 (W83's).

Deviations from W83, forced by the data: (1) quarterly IP printed with a lag, so the dose is 3-11
months old at entry (W83: 1-2); (2) rows 1986-11..1999-01 (non-US daily returns start 1986, the
vintages end 1998-11), so W83's post-sample cell and its 2008/2020 cells have no rows, halves
split at 1993-01; (3) a panel: country dummies and DK by month in place of NW on one series, and
**multivariate** surrogates (shared phase offsets; multivariate IAAFT shown) that keep the
cross-country dose correlation; (4) USD returns, whose variance includes currency variance (the
controls come from the same series); (5) a data rule: a country-month counts only if every day has
at least 10 stocks and the month has at least 10 days (Luxembourg never qualifies). The
earlier-dose calendars exist (as-known doses reach back to the 1970s), so W83's gating rank null is
used unchanged. Rule (b) (DECISIONS 2026-12-08) is out of scope: no rows after 2009, panel outcome.

**Panel, effective N and dependence.** 17 countries (AUS, AUT, BEL, CAN, CHE, DEU, ESP, FRA, GBR,
GRC, IRL, ITA, JPN, NLD, NOR, PRT, SWE), 2,034 rows (45-147 per country), 147 months. Dose SD
4.22 pp on the gate rows, pooled lag-1 acf 0.927 (surrogates gating), median end gap 0.98 (phase
family). Mean pairwise cross-country dose correlation +0.29, so N_eff per month about 3.0; the DK
t clusters by month, so inference rests on about 147 overlapping months, about 49 non-overlapping
quarters (the dose itself changes once a quarter). The nulls keep this dependence: the shifted
calendars move every country together, and the surrogates share phases across countries.

## Result

| | b | t | rows / rank |
|---|---:|---:|---|
| **Gate (as known)** | **+0.0016** | **+0.24** | 2,034; calendar rank 32 of 41, phase rank 24 of 41 |
| W83 (US, P8 vintages, 1940-2025; for comparison) | -0.0058 | -1.54 | 1,020; ranks 1 and 3 |
| Shown: no controls | +0.0085 | +0.88 | 2,034 |
| Shown: month dummies (cross-country slope only) | +0.0038 | +1.12 | 2,034 |
| Shown: last print in the database as the dose (not as known) | -0.0076 | -1.20 | 2,034 |
| Shown: halves (rows to 1992-12 / from 1993-01) | +0.0031 / +0.0032 | +0.28 / +0.34 | 874 / 1,160 |
| Shown: US alone on MEI's as-known IP, same months | -0.0286 | -0.84 | 147 |

Nulls: earlier-dose calendars SD 1.76 (33% past abs 2; median -0.58; k 25-37 give +2.1 to +3.8),
phase surrogates SD 1.93 (35%), IAAFT SD 1.36 (12%; rank 27 shown). Other shown cells: h 1 -0.02,
h 6 -0.02, no rv12 +0.27, without the 1987 crash window +0.37, without 1998-08..10 -0.39, level RV
+0.85, return cell -0.26; 7 of 17 country slopes negative (t from -2.46 to +3.42).

**Plain reading.** Outside the US, in these years, as-known production growth says nothing about
next-quarter market variance once past variance is known; even without any control the slope has
the wrong sign (t +0.88), so Schwert's countercyclical variance is not visible in this short
panel at all. Only the revised last print leans the predicted way (t -1.20, inside the nulls). The
null spreads are wide (SD 1.8-1.9 for a DK t on 147 months), so the design could only ever have
killed: a t of -2 would still have sat inside the calendars' 5% tail (-2.27). Post hoc caution:
the short-shift calendars (k 25-37 months) all sit at t +2 to +4, a sign that the dose's slow
cycle lines up with the 1990s variance path in a way the gate cannot separate from chance.

## Tests

`tests/test_ipasknown1.py` (11, offline, synthetic): as-known dating (newest issue known at entry,
growth inside one issue across a base change, skipped and stale issues dropped), last print, the
JKP data rule, outcome and controls of one row, the panel fit (slope, shift, month dummies),
ranks and the pass rule, grid filling, multivariate phase surrogates (spectra and cross-correlation
kept exactly), multivariate IAAFT (values kept, cross-correlation about kept), the crash-window
filter. Full suite on the branch: ruff, format, mypy clean; pytest 2,531 passed. After merging
`main` the JKP path uses the `snaps` pin `DW3_JKP_PIN` (same string; a re-run gave a byte-identical
results file). `tests/test_cache_picks.py::test_pinned_snapshots_are_named_once` still fails on
`main`'s own `lendstd1.py` (lines 40-41) and `sentimenteu1.py` (line 181), not on this lane's code.

## Count (proposal; the lead decides)

`gate-null.md` on `main` (last table row R106b, #451): 141 mechanisms, 30 tested by a strategy,
113 gates; cfo-survey-1 (#462, W112) was merged with the lead's call "+1 gate, +1 new mechanism"
but has no gate-null row yet. Proposal: **one gate under W83's mechanism, no new mechanism; id
W-new (lead assigns)**: 114 gates (115 with W112), bar unchanged at 0.10 / 141 = 0.00071 (0.10 /
142 = 0.00070 with W112). Only the gate row was added to `gate-null.md`; no count section.

## Follow-ups

- None in this class: W83's macro-variance idea is now dead on US data (W83) and on 17 other
  markets as known (this gate).
- If ever wanted (low value): an as-known non-US test after 1998 needs a later open real-time IP
  source; none is cached.
