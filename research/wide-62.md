# Wide 62: professional forecasters' surveys as risk-premium states, screened on data and look-ahead before any number; both gated, both dead (W103 `profit-disagreement`: forecasters' disagreement about corporate-profit growth does not forecast the US market's next month, t -0.13 against a predicted b > 0; W104 `anxious-index`: their probability of a fall in real output next quarter does not either, t +0.20)

Lane `wide-62` (WIDER, desktop lead), 2026-12-07 (UTC, about 20:50-21:15 by the machine clock).
Branch `wide-62` (from `main` b639ed6, merged with `main` 8710f47 after #387 before the card),
PR #394 into `main`. Research only: fake money, keyless public data, no change to the gym, the
daily runner or the live strategies. Train only: no dose month after 2025-08 (surveys through
2025Q2), French data read to 2025-10. **Downloads 0.82 MB** to `<cache>/wide-62/spf/2026-12-07/`
(not committed; `research/lib/wide62_fetch.py`): SPF `prob.xlsx` (181 KB, W104's dose),
`meanLevel.xlsx` (602 KB, not used: no RECESS sheet), `anxious_index_chart.xlsx` (31 KB, not used
for a number), `spf-release-dates.txt` (8 KB, the entry rule). W103's dose is wide-12's cache copy
of `Dispersion_2.xlsx` (`philly-spf/2026-11-19/`, no new download; survey values are never revised).
Scratch probes (SPF pages, `spf-documentation.pdf`) about 1.1 MB in the lead's scratch dir.
robots.txt read for `www.philadelphiafed.org` (disallows `/404`, `/502`, `/api/`, `/error` and
search pages only); generic User-Agent, no contact e-mail. Cached: French factors. **No Yahoo file
and no request to any Yahoo host.**

- Card [`cards/wide-62.md`](cards/wide-62.md), pushed before any number (a6c436f, 20:56:57 UTC by
  the commit stamp; the card's own "about 20:50-21:15" is the planned window). Before the card
  only dates, counts, labels and the documentation were read, plus three rows of RGDP, NGDP and
  INDPROD dispersion values (1968Q4 .. 1969Q2) printed by accident while reading a header (listed
  on the card; RGDP is a shown cell, not a gate dose).
- Code `research/lib/wide62.py` (wide-28's monthly design through `wide55.Gate` / `run_gate`, as
  W97/W98), offline tests `tests/test_wide62.py` (5: entry rule, step dose never uses a survey
  before its entry, the 1990Q2 delay, detrending, parsers).
- Output [`results/profit-disagreement.md`](results/profit-disagreement.md),
  [`results/anxious-index.md`](results/anxious-index.md) (dry run
  [`results/wide-62-dry.md`](results/wide-62-dry.md), pushed 5853c51 before the real run). One
  dry run (rerun once for a cosmetic survey-label fix before it was pushed; the gate code did not
  change), one real run; no code changed between the pushed dry run and the real run.
- Review 2026-12-08: the dispersion path now reads `snaps.PHILLY_SPF_PIN` (the same folder,
  eng-pins-2's pin test); dry and real run re-run from the cache, results files byte-identical.

**Count carried in** (`gate-null.md` on `main` 8710f47, recounted): **135 mechanisms, 29 tested by
a strategy, none passed; 96 gates, five kill-only passes (W32, W36, W45, W53, W73), each killed by
its replication; bar 0.10 / 135 = 0.00074.**

## Step 1. Screen on data and look-ahead (before any number)

Surveys in the record: SPF **inflation** disagreement on **bonds** (W24, and W66, W70, W74 under
its mechanism), consumer sentiment (filtered, wide-20 P10; strategy `gap` dead), Livingston stock
forecasts (filtered, wide-50). No gate had read forecasters' disagreement about real activity or
profits, an equity outcome on a survey dispersion, or a survey probability of recession. Grepped
terms and the full table are on the card.

| # | Candidate | Data | Look-ahead | Decision |
|---|---|---|---|---|
| S1 | `profit-disagreement` (Anderson, Ghysels and Juergens 2009; Bali and Zhou 2016) | SPF dispersion, quarterly 1968Q4-, none missing | **as known** (surveys are not revised) | **W103** |
| S2 | `anxious-index` (counter-cyclical premium; RECESS2) | SPF probabilities, quarterly 1968Q4-, none missing | **as known** | **W104** |
| S3 | SPF inflation disagreement | as S1 | none | spent (W24, W66, W70, W74) |
| S4 | Livingston expected growth (Campbell and Diebold 2009) | semiannual | none | not gated: S2's reading at half the frequency |
| S5 | Livingston stock forecasts | semiannual 1952- | none | filtered (wide-50) |
| S6 | publisher G sentiment | P8 | none | filtered (wide-20 P10) |
| S7 | household-minus-professional inflation-expectation gap | P8 US household one-year inflation expectation (P18) 1978-, SPF | none | not gated: inflation illusion (F1) or W24's premium |
| S8 | SPF STOCK10 (expected 10-year stock return) | annual from 1992, 34 values | none | not gated: short |
| S9 | SPF forecast revisions | as S1 | none | not gated: news, no premium reading |
| S10 | AAII / Investors Intelligence | membership / not keyless | - | not gated: data, F1 |
| S11 | yield-curve recession probability | keyless | none | not gated: a term-spread transform (F2) |

**Entry rule (both gates).** A survey of quarter Q enters one month after its last month
(E(Q) = q3 + 1), except 1990Q2 (released 1990-08-31: E = 1990-08). Every release from 1990Q3 is
inside the survey quarter (the latest, shutdown-delayed 2019Q1, on 22 March), so the rule leaves at
least five weeks, usually about 2.5 months; before 1990Q2 release dates are not known (the
documentation thinks them before the end of the quarter's second month). D(m) = the latest survey
with E(Q) <= m+1, a monthly step of a quarterly survey.

## Step 2. W103 `profit-disagreement`

French Mkt-RF of month m+2 (row m enters at the end of m+1) on D(m) = ln CPROF_D2(T+1), the log
interquartile range of the forecasters' growth forecasts for corporate profits in the quarter after
the survey quarter; controls c12, c1, rv; NW 2; 578 rows 1977-07 .. 2025-08; predicted b > 0 (an
uncertainty premium).

- Dry run: D 1968-12 .. 2025-08 (681 months, a quarterly step), acf1 0.834 (gating), end gap 0.19,
  so phase surrogates gate (IAAFT shown; the card guessed IAAFT); rho_k +0.27 (k 25) .. +0.12
  (k 103), never below +0.09; corr(D, c12) -0.12, corr(D, rv) +0.02; corr with W104's dose +0.41;
  regime lines at 2001-07-01 and 2009-01-01 no flag (the dose fell 0.6-0.7 SD after each cut, which
  favours b < 0, the other side); smoothing screen `stale` (the quarterly step, as designed).
- **Gate: b -0.042 % a month per unit of ln IQR (-0.022 % per SD 0.529), NW t -0.13; rank of t 33
  of 41 earlier-dose calendars (most positive = 1; shifted median +0.39, SD 0.93, 5-95% -1.55 ..
  +1.68) and 24 of 41 phase surrogates (gating; IAAFT 19 shown). FAIL on the sign, the t and both
  ranks.**
- Shown cells: 12 months t -0.56; real-output disagreement ln RGDP_D2(T+1) -0.58; mean of three
  horizons -0.28; no controls -0.14; ASA/NBER rows 1977-07 .. 1990-06 **+0.99** (156 rows),
  Philadelphia Fed rows 1990-07 .. 2025-08 -0.41; without 2008-09 .. 2009-06 -0.18; detrended
  (minus the previous 40 surveys) -0.22; with W104's dose as a control -0.25. Only the pre-1990
  rows have the predicted sign, and they are short; the profits form and the output form agree in
  showing nothing.
- The shifted null is wide and leans positive (median +0.39; k 65 +1.75, k 93 +1.70; k 77 -2.56):
  a noisy dispersion with a weak business-cycle wave in it. The true dose sits in its lower half.

## Step 3. W104 `anxious-index`

French Mkt-RF of month m+2 on D(m) = RECESS2 (percentage points), the forecasters' mean probability
of negative real-output growth in the quarter after the survey quarter; controls c12, c1, rv; NW 2;
578 rows 1977-07 .. 2025-08; predicted b > 0 (a counter-cyclical premium).

- Dry run: D 1968-12 .. 2025-08 (681 months), acf1 0.926 (gating), end gap 1.18, so IAAFT
  surrogates gate (phase shown; the card guessed phase); rho_k -0.01 (k 25) falling to -0.26
  (k 43), back near 0 by k 59, -0.14 at k 103; corr(D, c12) -0.36 (forecasters turn anxious after
  falls, as guessed), corr(D, rv) +0.28; regime lines no flag; smoothing screen `stale`.
- **Gate: b +0.0028 % a month per point (+0.041 % per SD 14.9), NW t +0.20; rank of t 29 of 41
  earlier-dose calendars (shifted median +0.61, SD 0.94, 5-95% -0.70 .. +2.25) and 19 of 41 IAAFT
  surrogates (gating; phase 19 shown). FAIL on the t and both ranks** (the sign is the predicted
  one, at a tenth of a standard error).
- Shown cells: 12 months t +0.45; RECESS1 (the survey quarter) -0.50; mean of RECESS2 .. RECESS4
  +0.59; no controls +0.38; ASA/NBER rows -0.21, Philadelphia Fed rows +0.69; **without 2008-09 ..
  2009-06 -0.10** (the little positive lean is the rebound after the anxious surveys of late 2008
  and early 2009); detrended -0.13; logit +0.30. No cell reaches abs t 0.7.
- The shifted null leans positive at k 45 .. 61 months (t +1.1 .. +2.6): anxiety four to five years
  earlier "forecasts" the next month because the survey's recession cycle has a period near eight
  to nine years (rho_k is most negative near k 43), so an earlier calendar is close to the opposite
  phase of the current one, the calm late-expansion surveys. Slow-dose width again, not a lead,
  and the true dose does not reach even the null's median.

## Verdicts

- **W103 `profit-disagreement`: dead.** Professional forecasters' disagreement about corporate
  profit growth (or real output growth) carries no forecast of the US market's next month or year
  in 1977-2025; the sign is the wrong one in the full rows and in the Philadelphia Fed era, and the
  recession probability does not hide it.
- **W104 `anxious-index`: dead.** The forecasters' probability of a fall in real output next
  quarter, as known, does not forecast the US market's next month beyond any series with its
  spectrum; the small positive lean is the 2009 rebound.
- Neither was replicated (none fixed: no other country's survey cached). Both are kill-only gates;
  with both failing, nothing changes in the book.

## Limits

- **The entry rule is conservative.** Post-1990 a survey is used about 2.5 months after its
  release (five weeks at the least), and it then serves three rows; a premium that decays within
  weeks would be missed. The rule was fixed on the card for the unknown pre-1990 release dates and
  is not changed after the result (a release-month entry would be a new dose, not a shown cell).
- **Pre-1990 release dates are not known** (ASA/NBER surveys); the one-month margin rests on the
  documentation's belief that results came out before the end of the survey quarter's second
  month. The 156 pre-1990 rows are a shown cell for both gates.
- **CPROF changes definition in 2006Q1** (from then it includes the inventory valuation and capital
  consumption adjustments, the documentation): the growth-forecast dispersion may step there. The
  detrended cell (-0.22) and the era split do not suggest a step drives anything.
- **Real output is GNP before 1992**; RGDP before 1981Q3 is computed from the nominal and price
  forecasts (W103's cell 2 only). The panel is small in some years (1990Q2 especially, a
  catch-up survey by the documentation), which makes the dispersion noisy there.
- **step-dose-1 studied a daily step dose**; carrying "the full rule keeps its size" to a quarterly
  step in monthly rows is an extension (W97 made the same extension for an annual step).
- The dose files are two downloads apart (wide-12's 2026-11-19 copy for dispersion, 2026-12-07 for
  probabilities); surveys are not revised, and the gate rows end with survey 2025Q2.

## Counting

- Card's proposal: **W103 new** (an uncertainty / ambiguity premium on equity measured by
  forecaster disagreement about cash flows; reviewer options W24's mechanism, forecaster
  disagreement as uncertainty on inflation and bonds, or W44's data-uncertainty premium);
  **W104 under W36's mechanism** (the counter-cyclical / output-gap premium through a survey
  probability of a downturn; reviewer option new).
- Main moved while the lane ran: #390 (wide-61, W101 under W48's mechanism, W102 new) took
  `main` to 136 mechanisms and 98 gates (merged into this branch before the PR was marked ready;
  the card's carried-in count, 135 / 96, was right at launch). As proposed, on that main:
  **137 mechanisms, 29 tested by a strategy, none passed; 100 gates (main's 98 plus W103 and
  W104), five kill-only passes (W32, W36, W45, W53, W73), each killed by its replication; bar
  0.10 / 137 = 0.00073.** If W103 goes under W24's or W44's mechanism: 136 mechanisms, 100
  gates, bar 0.00074. The lead decides.
- **Lead's call after review (Desktop lead 2026-12-07, reversible by the owner): W103 counted
  under W24's mechanism** (forecaster disagreement as a priced state; disagreement about profit
  growth rather than inflation is a different variable, the same mechanism): +1 gate, no
  mechanism. **W104 counted under W36's mechanism** (the counter-cyclical / output-gap premium):
  +1 gate, no mechanism. wide-62 adds 0 mechanisms, +2 gates.
- On `main` after W99 and W100 (wide-60, #391, merged after #390; unchanged by #385, #393 and
  #400): 137 mechanisms, 100 gates. After this lane: **137 mechanisms, 29 tested by a strategy,
  none passed; 102 gates (main's 100 plus W103 and W104), six kill-only passes (W32, W36, W45, W53, W73 killed by their replications; W99 pending R99); bar 0.10 / 137 = 0.00073.**

## Follow-ups (not done here)

- WIDER: S4 Livingston expected growth (Campbell and Diebold 2009) **not recommended**: it is
  W104's reading at half the frequency, and W104 shows no lead. Survey dispersion outside the US
  (Consensus Economics) is not keyless. The professional-survey direction looks spent for
  next-month equity timing.
- DEEPER: none. Both doses are spent: do not redo with other horizons, entry lags, survey
  variables (other dispersion sheets, RECESS horizons), transforms or windows.
