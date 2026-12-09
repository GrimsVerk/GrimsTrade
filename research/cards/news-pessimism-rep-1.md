# Card news-pessimism-rep-1: R123, the required replication of W123 (daily newspaper pessimism vs the next US session) on 1936-05 .. 1963, the years W123's floor left out

Lane `news-pessimism-rep-1` (DEEPER, required replication), 2026-12-09 UTC, branch
`news-pessimism-rep-1` from `main` 5ccd26e7. Written and pushed **before any dose value, return
statistic or dose-outcome number of this test was computed or read**. Gate id **R123** (a
replication; no new W number). W123 is gate `news-pessimism-day` of `news-pessimism-day-1` (PR
#495; card `cards/news-pessimism-day-1.md`, record `news-pessimism-day-1.md`, code
`lib/newspess1.py` and `lib/newspess1_events.py`): kill-only pass, unreplicated, b -8.15 bp of
next-session return per SD of the pessimism score, Newey-West t -2.11, rank 2 of 41 earlier-dose
calendars, 2,525 sessions 1927-05-03 .. 1936-05-18 only, because its card's validity floor (at
least 20 financial articles and 2,000 financial tokens a session) fails after 1936.

## Which out-of-sample data (decided from what the cache holds)

- **(a) American Stories 1936-05 .. 1963, the same cache (chosen).** Dell et al. (2023), CC BY
  4.0; the 39 year files 1925-1963 of panic-words-1 (31.5 GB, sha256 in its manifest) and
  W123's daily counts of them (`<cache>/news-pessimism-day-1/counts/`, one JSON per year, made
  by W123's `newspess1.py count` with the P20 list) are already on disk. **No new download, no
  recount**: R123 reads W123's daily counts as they are. Every session t after W123's last gate
  row (1936-05-18) is new: no outcome R123 uses entered any W123 statistic (W123's shown cell
  "second half 1946-1963" had no rows; its all-article cell used the gate rows only).
- **(b) Another daily-dated newspaper text with a daily US index: none held.** The cache's
  other text sets are FOMC and Beige Book texts (not daily newspapers) and GDELT event files
  (no article text, modern years). Older American Stories years (1880-1922, W123's planned
  replication) are not on disk (about 230 GB) and no daily US index for them is held.
- P20 (a published general-purpose negative-word dictionary, 2,005 words) is read through
  `privdata` exactly as W123's code does; it is used here only through W123's existing counts.
  Ken French's daily market file (pinned `french/2026-11-12`), Mkt-RF + RF, as W123.

## What was printed or read before this card

- W123's card, record, result file (all its numbers, 1927-1936 only), code and yearly counts
  CSV; panic-words-1's (W34) monthly result on the same corpus and years (a different dose:
  the monthly share of articles with the word "panic", next month; t +1.19, dead).
- **Counts only, this lane** (scratch script; the French file was read for its session dates;
  no return and no negative-word count printed): per year 1935-1963, sessions, the 10th / 25th
  / 50th percentile of financial articles a session, the 10th / 50th percentile of financial
  tokens a session, and the share of sessions valid at floors (a articles and 100 a tokens,
  W123's ratio) for a = 20, 15, 12, 10, 8, 6, 5, 4, 3, 2; and the number of financial articles a
  week (ISO weeks). Summary:

  | Years | median financial articles a session | median financial tokens a session | share of sessions valid at W123's floor (20 / 2,000) |
  |---|---:|---:|---:|
  | 1936-1938 | 18-20 | 4,100-4,600 | 0.43-0.53 |
  | 1939-1941 | 14-16 | 2,900-3,300 | 0.21-0.30 |
  | 1942-1947 | 8-11 | 2,000-2,300 | 0.03-0.15 |
  | 1948-1963 | 4-8 | 750-1,350 | 0.00-0.04 |

  Share valid at a = 3 (300 tokens): 0.73 (1958) to 1.00; at a = 2 (200 tokens): 0.81 (1958),
  0.90 (1959), 0.93-1.00 in every other year 1936-1963. Weekly: median 86 financial articles a
  week 1936-1945 (10th percentile 57) and 34 in 1946-1963 (10th percentile 25); 97% of the
  1946-1963 weeks have at least 20.

## The floor (fixed from the counts above only)

W123's floor makes about 80% of the new span invalid, and its standardisation needs at least
200 valid of the previous 250 sessions (80%), so W123's floor cannot be kept.

**Rule: the highest floor in the grid a = 20, 15, 12, 10, 8, 6, 5, 4, 3, 2 (a financial articles
and 100 a financial tokens a session, W123's tokens-per-article ratio) at which at least 80% of
the sessions are valid in every calendar year 1936-1963** (80% = W123's own 200-of-250
standardisation ratio). From the table: a = 3 fails in 1958 (0.73); **a = 2: at least 2
financial articles and 200 financial tokens a session.**

Why daily with a low floor rather than weekly pooling (decided on power, before any number):
W123's claim is a daily channel (day t's news, session t+1). A weekly dose keeps W123's floor
but has about one fifth of the rows, and with day-to-day autocorrelation near 0.3 (W123's z acf1
+0.30) a weekly mean correlates only about 0.5 with day t's tone; under any measurement-noise
share from 20% to 80% the daily design's expected |t| is 3-4 times the weekly one's. A rolling
multi-day pool keeps daily rows but its acf1 would pass 0.8, the protocol's surrogate trigger.
The cost of the daily choice: a typical 1948-1963 session holds 4-8 financial articles, so the
daily share is far noisier than W123's (median 34 articles); this lowers power (below), it does
not bias the sign. Weekly pooling with W123's unchanged floor is shown cell 9.

## R123 design (W123's, frozen; the only change is the floor)

Every rule below is W123's card and code, unchanged, except the floor (deviation 1) and the
row span (deviation 2).

- **Text and counting:** W123's daily counts (headline + article, panic-words-1's `clean`,
  tokens = runs of `[a-z]`, exact token match to P20's 2,005 words, no stemming); financial
  article = W123's frozen keyword filter (stock market, stock exchange, Wall Street, Dow Jones,
  stock prices, bond market, curb exchange). Scans with no parsable date or dated outside their
  year file dropped (W123: 0 dropped).
- **Dating:** sessions = dates of the French daily file (Saturdays included where present); a
  publication day c goes to the first session s >= c; the outcome is the next session t+1.
- **Raw dose:** x(t) = financial negative tokens / financial tokens; valid when the session
  has **at least 2 financial articles and 200 financial tokens (deviation 1, the floor above;
  W123: 20 and 2,000)**.
- **Dose (gating):** z(t) = (x(t) - mean) / SD over the previous 250 sessions' valid x, at
  least 200 valid of the 250 (W123's `standardise`, unchanged). The window of the first R123
  rows reaches back into 1935-1936 doses (doses only; no W123 outcome).
- **Outcome:** y(t) = R(t+1) in percent, R = Mkt-RF + RF.
- **Controls:** R(t), R(t-1), ..., R(t-4); vol60(t) = sqrt(mean R^2 over t-59..t); weekday
  dummies of t+1 (Monday base); January dummy (t+1 in January). Rows with any missing value
  dropped.
- **Rows (deviation 2):** sessions t from **1936-05-19** (the first session after W123's last
  gate row) to the session before the last session of 1963, with a valid z. Expected about
  7,500.
- **Statistic:** OLS y = a + b z + controls; Newey-West t of b with 5 session lags (W123's
  `fit`, through `wide11_events.ols_dk`, session index as the time unit). **Predicted b < 0.**
- **Placebo family S (gating): earlier-dose calendars** z(t - k), k = 25, 27, ..., 103 sessions
  (40), outcome and controls at their true dates, each on the rows where its shifted dose
  exists, same code path. For the first rows the shifted doses come from 1935-1936 (doses only).
- **Surrogate rule:** if z's acf1 on the gate rows is >= 0.8, the gate is reported as not
  runnable without a surrogate family (not expected).
- **Rule (b) and #272's regime line: out of scope** (no row after 2009-01-01). **#284 joint
  null: not a panel** (one series), as W123.

## Pass (all; kill-only; W123's three conditions unchanged)

1. b < 0;
2. Newey-West t <= -2;
3. rank of t <= 2 of 41 in family S (1 = most negative).

## Verdict rule (fixed)

- **R123 pass:** W123 stays alive, still kill-only: "kill-only pass, replicated once on
  1936-1963". No pick follows (the smallest rank p, 1/41, is far above the family bar).
- **R123 fail (any condition missed): W123 is dead**, as W32, W36, W45, W53, W73, W99, W111,
  W114 and W117 were killed by their replications. No re-run on another floor, pooling, span,
  word list, filter, standardisation, control set or horizon.

## Shown cells (fixed here; never gating; each its own Newey-West t, 5 lags, gate rows unless said)

1. No controls.
2. Reversal: y = R(t+2) + ... + R(t+5) on z(t), gate controls (Tetlock: positive; W123: -15 bp,
   t -1.67).
3. Dose from all articles (no financial filter), same standardisation, gate rows.
4. Halves: rows 1936-05-19 .. 1945-12-31 and 1946-01-01 .. 1963.
5. Garcia's split: z x NBER recession month of t+1 (W123's hard-coded months), recession and
   other months.
6. Feedback: z(t) on R(t), ..., R(t-4).
7. Same session: R(t) on z(t), no controls.
8. W123's floor unchanged (20 articles, 2,000 tokens) on the R123 span: rows where that z exists
   (from the counts, mostly 1936-1941).
9. Weekly pooling with W123's floor: per ISO week, the pooled counts of the week's sessions
   (valid at >= 20 financial articles and 2,000 tokens), z over the previous 50 weeks (>= 40
   valid; W123's 250 sessions and 80% in weeks), outcome = the next session after the week's
   last session, the gate controls at that last session (weekday dummies that are zero on every
   row dropped by the fit), Newey-West 5 week lags; earlier-dose calendars k = 5, 7, ..., 43
   weeks (20) shown with the rank.
10. Bridge: W123's own span (sessions 1927-05-03 .. 1936-05-18) with the R123 floor (2 / 200):
    how much the floor change alone moves W123's number.

## Effective N and power (before any number)

- Rows about 7,500 sessions (six a week to 1952, five after). Next-session returns are close to
  white noise and z's acf1 is expected near 0.2-0.4, so the effective N for the slope is near
  the row count; the regime count is small (1937-1938, the war years, 1946-1963's calm).
- **Replication haircut** (data-value-1, lead's call: plan replications at 0.5 x the claimed
  size; sizes power only, never a pass line): -4 bp per SD of a W123-quality dose.
- **Measurement:** at 4-8 financial articles a session (1948-1963) the sampling noise of the
  daily share is about 2-3 times W123's; guessing that noise is 30-70% of z's variance (W123's
  span perhaps 10-30%), the slope on the noisier z is attenuated by about 0.55-0.85.
- **Scale:** daily market SD (memory, not computed) about 1.5-2% in 1937-1938, about 1% in the
  war years, about 0.7-0.9% in 1946-1963; SE of b about 1.0-1.2 bp per SD of z on 7,500 rows.
  If the effect in bp is the same as W123's (Tetlock's -8 bp came at a daily SD near 1%): at the
  haircut b about -2.2 to -3.4 bp, **t about -2 to -3**. If the effect scales with volatility
  (W123's -8 bp is about 4% of a 2% daily SD): b about -0.9 to -1.4 bp, **t about -0.8 to -1.3**.
- **P(pass) about 20-35%** at the haircut (wide: the scale and the noise share are unknown),
  about 2% if there is no effect. A fail is a weak negative on its own; by the verdict rule it
  still kills W123 (as R36's and R114's power did not save W36 and W114).
- Guesses: z acf1 about 0.3; t between -3 and +1.

## Limits named in advance

- **Same corpus, same filter, same dictionary, later years**: not independent of OCR and title
  mix changes in American Stories; the 250-session standardisation removes slow drift only.
- The daily share is noisy (thin financial coverage after 1946); a dose built from 2-8 articles
  measures a few local papers' wire stories more than "the market's news".
- No volume control (none held for these years), as W123.
- W123's warning carries over: the dose follows the last five returns; a linear five-lag
  control may leave a non-linear echo. Not addressed here (W123's follow-up, carded separately
  if wanted).
- The French file has no Dow series; it is W123's outcome.

## Counting

R123 is one more gate under W123's mechanism (daily news-tone price pressure), no new
mechanism (as R32, R36, R45, R53, R73, R99, R111, R114, R117). One `note` row in
`research/tries.md` for the gate and a pick note. `gate-null.md`: the R123 row only, no count
section. Counts on `main` 5ccd26e7 as I read them: the last count section (summary-30) reads
**147 mechanisms, 30 tested by a strategy, 126 gates**; W123 (#495, new mechanism by the lead's
call) merged after it, so **148 mechanisms / 127 gates**, bar 0.10 / 148 = 0.00068; R123 would
make 128 gates. The summary lane recounts.

Do not redo after the fact: no other floor, pooling, span, word list, filter, standardisation,
lag or placebo step once the gate number is seen; shown cells are shown, not gates.
