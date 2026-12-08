# news-pessimism-day-1: daily newspaper pessimism vs the next session's US market, 1927-1936 (gate W123 `news-pessimism-day`, card label "W-new")

Lane news-pessimism-day-1, 2026-12-08 (desktop lead 2's evening burst). Branch
`news-pessimism-day-1`, PR #495 into `main`. Research only: cached open data, no change to the
runner or any live strategy; every day read is before 1965. Card:
[`cards/news-pessimism-day-1.md`](cards/news-pessimism-day-1.md), pushed ac30f20d at 22:17:34 UTC
before any daily count or number. Code `research/lib/newspess1.py` (pure functions
`research/lib/newspess1_events.py`, tests `tests/test_newspess1.py`), pushed 81ae701c before its
first run. **Word counts only: no language model read the texts**; the agent saw aggregate counts
and statistics, never article text.

## Step 1 (decided before any number)

- **Not W34's test.** W34 `panic-words` (panic-words-1, #193) put the next **month's** market return
  on the monthly share of articles with the one word "panic" (t +1.19, wrong sign, dead). It never
  built a daily series or used a negative-word dictionary. This lane tests Tetlock's (JF 2007)
  daily channel: a day of pessimistic financial news, a lower return on the next session. Same
  corpus and years as W34, so W34's monthly result was seen; no daily count existed. Counting
  (under W34's mechanism or new) is the lead's call.
- **Data open, cached, dated by publication day: yes.** American Stories (Dell et al. 2023, CC BY
  4.0), 39 year files 1925-1963 already in the cache from panic-words-1 (31.5 GB; no new corpus
  download). Every scan carries its Library of Congress publication date (`edition.date`); 0 scans
  dropped for a missing or out-of-year date in all 39 years.
- **Word list: private dataset P20, a published general-purpose negative-word dictionary**
  (2,005 distinct words after removing sense suffixes), read from the dictionary's spreadsheet
  shipped in an MIT-licensed package from the public Python package index (file names and sha256
  in the private registry), cached under `<cache>/news-pessimism-day-1/2026-12-08/` with a sha256
  manifest, never committed. Licence finding: the dictionary's own hosts no longer resolve; no
  licence text found; posted publicly without terms and redistributed under MIT/BSD. The package
  licence covers only the package code; **the list's own licence is unknown**, so the lead ruled
  it private under "unsure means private" (P20; relabel note at the end).
  **Loughran-McDonald not used**: its page says "free for use in academic research; for
  commercial licenses, please contact us", not an open licence by the owner's test.
- **Outcome:** Ken French's daily market (pinned `french/2026-11-12`), Mkt-RF + RF. No daily
  volume for these years is held in an open source: no volume control.
- Downloads this lane: the P20 package (about 1 MB), one robots.txt and one terms page of the
  Loughran-McDonald host. Two of the dictionary's own hosts did not resolve (no request reached
  them).

## Dry run (counts only, before the real run)

Financial articles (the card's keyword filter) are 0.48-1.04% of articles 1925-1935, then fall
to 0.21-0.41% from 1939 as the corpus shrinks (553,445 articles in 1963 against 1,820,661 in
1925). Per session the median is 34 financial articles (minimum 11).

**Coverage shortfall (found in the dry run, before any number; the card's rules are kept as
frozen).** The card's validity floor (at least 20 financial articles and 2,000 financial tokens
a session) and its standardisation (at least 200 valid of the previous 250 sessions) hold only
until 1936: **2,525 gate rows, sessions 1927-05-03 .. 1936-05-18**, not the about 10,000 rows
(1927-1963) the card expected. The floor was not sized against the counts when the card was
written. It is not amended now: changing it after seeing the counts is a choice the card did not
allow. The gate therefore tests 1927-1936, a span dominated by 1929-1933. The all-article dose
(shown cell 3) has 10,296 valid sessions and covers the whole span. Gate z: SD 1.029, acf1 +0.297
(far below the 0.8 surrogate trigger). Saturday sessions in the span: 434. Placebo rows 2,349-2,391.

Power at the shorter span (stated before the real run): daily market SD near 2% in 1927-1936
gives a standard error near 4 bp per SD of z, so Tetlock's -8 bp would give t near -2 only if the
local-paper measure kept the full signal. The card's P(pass) of about 15% is too high for these
rows; about 5-10%.

## What came out (one real run, 22:26 UTC)

**Verdict: kill-only PASS, unreplicated, on 1927-05 .. 1936-05 only. On days when US local
newspapers' financial articles used more negative words (P20), the US market did worse on
the next session: -8.15 bp per SD of the pessimism score (Newey-West t -2.11, rank 2 of 41
earlier-dose calendars), after controlling for the last five sessions' returns, 60-session
volatility, weekday and January. Borderline on every condition (t just past -2, rank exactly 2),
nowhere near the family bar (smallest rank p 1/41 against 0.10/141 = 0.00071). Adopts nothing.
And two warnings that belong to the verdict: the next four sessions keep falling (-15 bp, t
-1.67; no Tetlock reversal), and the dose itself follows the past five returns (t -5 to -11), so
a non-linear echo of past returns, not a news channel, may carry the result.**

Result file: `results/news-pessimism-day.md` (all 40 placebo t's); yearly counts:
`results/news-pessimism-day-counts.csv` (our statistics of a CC BY 4.0 dataset; cite Dell et al.
2023).

Null (40 earlier-dose calendars, k = 25..103 sessions): placebo t SD 0.97, 2% with |t| >= 2;
5/50/95% -1.74 / -0.12 / +1.25; extremes -2.54 and +1.75. Near N(0, 1): the daily design does
not have the wide nulls of the monthly gates, and one calendar is more negative than the true t.

| Shown cell (not gating) | b (bp per SD) | t | rows |
|---|---:|---:|---:|
| 1 no controls | -10.37 | -2.86 | 2,525 |
| 2 R(t+2..t+5) (Tetlock: a reversal, positive) | -15.15 | -1.67 | 2,525 |
| 3 dose from all articles (no financial filter), gate rows | +1.22 | +0.31 | 2,525 |
| 4 first half (1927-05 .. 1936-05 = all gate rows) | -8.15 | -2.11 | 2,525 |
| 4 second half 1946-1963 | no rows | | 0 |
| 5 z x recession month (Garcia's split) | -12.35 | -1.85 | 2,525 |
| 5 z x other months | -3.78 | -0.97 | 2,525 |
| 7 same session R(t) on z(t), no controls | -38.94 | -10.73 | 2,525 |

6 Feedback: z(t) on R(t) .. R(t-4): -0.120 (t -11.2), -0.116 (t -10.1), -0.057, -0.057, -0.056
(t -5.4 to -5.8) z units per % of return: the score follows the market strongly (evening papers
print the day's close, morning papers the day before's; the next days' coverage still recalls
the move).

**Reading.**
- The sign and size match Tetlock's -8 bp per SD (WSJ, 1984-1999) and Garcia's concentration in
  recessions (cell 5: -12.4 bp in recession months, -3.8 bp otherwise; 1929-1933 dominate the
  rows). The gate number is not independent of the literature: Garcia's NYT sample covers these
  years (seen era).
- **No reversal.** Cell 2 is negative (-15 bp over the next four sessions, t -1.67), where
  Tetlock's noise-trader story predicts a positive rebound. So these rows fit slow diffusion of
  bad news or continuation in the 1929-1933 slide better than temporary price pressure. Post hoc
  reading, not tested.
- **The financial filter carries it.** The same dictionary on all articles gives nothing (cell 3,
  t +0.31 on the same rows): general local-news negativity does not predict; negativity in
  market coverage does.
- **The dose is mostly the market itself.** The score loads on the last five returns at t -5 to
  -11, and the same-session link is t -10.7. The gate controls R(t) .. R(t-4) linearly; a
  non-linear echo of the past moves (for example a large fall followed by more falls in
  1929-1933 that a linear five-lag control misses) could produce the next-session b without
  any news channel. Not tested; a DEEPER cell.
- **Coverage.** The card's frozen floor leaves only 1927-1936 (dry run above): the test does not
  speak to 1937-1963.

**Rule (b) and #272's regime line:** out of scope (no row after 2009). **#284:** not a panel.

## Replication (as fixed on the card, plus what the dry run showed)

**Status (review, 2026-12-08): kill-only pass, UNREPLICATED; no replication commissioned. The
lead decides whether to commission one; both options below are low-power.**

The card fixed a replication on American Stories 1880-1922 if the gate passed, needing a daily
US index for those years (none held; about 230 GB of corpus to download). Not started: the lead
decides. A cheaper out-of-sample check exists in the same cache: **1936-1963**, where the card's
floor fails; a replication card would have to fix a lower floor (or weekly pooling) before any
number, and the thin financial coverage (median well under 20 articles a session after 1938)
makes its power low.

## Counting (lead's call; no count section)

**Gate W123** (card label "W-new"; number given by the lead). **Lead's call: a new mechanism,
"daily news-tone price pressure"** (Tetlock's daily channel), distinct from W34's monthly
single-word panic share; W34's monthly result on the same corpus was already seen before this
card (stated on the card). +1 mechanism, +1 gate, +1 kill-only pass (unreplicated). Count on
`main` at the card (lead's figures): 141 mechanisms; bar 0.10 / 141 = 0.00071; the summary lane
recounts.

## Follow-ups

- DEEPER: replication on 1936-1963 (new card, lower floor or weekly pooling fixed first), and the
  1880-1922 replication if a daily index for those years can be found.
- DEEPER: robustness of the pass to a non-linear past-return control (squared and signed
  returns, 20-session return), carded as a check, not a new gate.
- DEEPER (post hoc): the all-article dose on its full 1927-1963 span (cell 3 used the gate rows
  only, as coded before the run; the dry-run text above says it covers the whole span, which is
  true of the dose but not of the cell as run).

_Relabel note (2026-12-08, after the result; lead 2's ruling under the owner's rule "unsure means
private"): the word list is private dataset P20, "a published general-purpose negative-word
dictionary (2,005 words)". Its names, file names, package name, category name and hash were
replaced by the id and the label in this record, the card, the code, the result file, the tries
rows, ideas.md, next-steps.md and the PR text. The result was re-run offline after the change:
numbers unchanged._
