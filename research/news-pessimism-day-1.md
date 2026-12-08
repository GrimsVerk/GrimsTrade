# news-pessimism-day-1: daily newspaper pessimism vs the next session's US market, 1927-1936 (gate "W-new (lead assigns)" `news-pessimism-day`)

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
- **Word list: Harvard IV-4 "Negativ"** (General Inquirer; 2,005 distinct words after removing
  sense suffixes), read from the `HIV-4.csv` shipped in the MIT-licensed PyPI sdist
  pysentiment2 0.1.1 (sha256 ec1a3c5b...e1185), cached under
  `<cache>/news-pessimism-day-1/2026-12-08/` with a sha256 manifest, never committed. Licence
  finding: the General Inquirer's own hosts no longer resolve; no licence text found; posted
  publicly without terms and redistributed under MIT/BSD: open by the Goyal-Welch precedent.
  **Loughran-McDonald not used**: its page says "free for use in academic research; for
  commercial licenses, please contact us", not an open licence by the owner's test.
- **Outcome:** Ken French's daily market (pinned `french/2026-11-12`), Mkt-RF + RF. No daily
  volume for these years is held in an open source: no volume control.
- Downloads this lane: the pysentiment2 sdist (about 1 MB), one robots.txt and one terms page
  of the Loughran-McDonald host. Two General Inquirer hosts did not resolve (no request reached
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

## What came out

(to be filled after the one real run)
