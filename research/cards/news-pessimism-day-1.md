# news-pessimism-day-1 card: does a day of more negative words in US newspaper financial articles go with a lower US market return on the next session, 1927-1963? Gate "W-new (lead assigns)" `news-pessimism-day`

Lane `news-pessimism-day-1` (desktop lead 2, 2026-12-08; `news-pessimism-day`, rank 6 in
`research/ideas-triage-2.md`, listed). Written 2026-12-08 **before any daily count of these
texts, any dose, or any dose-outcome number of this test was computed**. Gate id: none yet;
"W-new (lead assigns)".

## Step 1 (decided before any number)

- **Is this W34's test?** No, by the brief's test. W34 `panic-words` (panic-words-1, PR #193)
  regressed the **next month's** market return on the detrended **monthly** share of articles
  containing the one word "panic" (predicted negative: a fear contagion; result t +1.19, dead).
  It never formed a daily series and never used a negative-word dictionary. This card tests
  Tetlock's (2007) channel: a **day** of pessimistic financial news pushes prices down on the
  **next session** (noise-trader pressure), then a reversal within the week. Same corpus and
  years as W34, so W34's monthly result is seen and stated here; the daily series is not.
  Counting (W34's mechanism, W114's, or new) is the lead's call; a proposal is at the end.
- **Is the data open, cached and dated by publication day?** Yes. American Stories (Dell et al.
  2023, CC BY 4.0), 39 year files 1925-1963 in `<cache>/panic-words-1/americanstories/`
  (31.5 GB, panic-words-1's download, sha256 in its manifest; reused, no new download). Each scan
  carries the Library of Congress publication date (`edition.date`, YYYY-MM-DD; panic-words-1
  falls back to the date that starts the file name). Only the JSON keys of three scans were
  looked at for this card (to confirm the day field); no text was read and nothing was counted.
- **Outcome data:** Ken French's daily US market factors file (pinned `french/2026-11-12`,
  already held; free download, used across the repo), Mkt-RF + RF from 1926-07-01. No Dow
  series is held for these years; the French total market is the outcome. Daily volume for
  1926-1963 is not held in any open source in the repo: no volume control (stated as a limit).

## What had been read before this card

- panic-words-1's card, record, result file and code (monthly counts only; the monthly panic
  share peaks in and just after the 1929-1933 falls).
- ideas-triage-2 row 6 and ideas.md's row: "skip a day" warning (evening papers print the same
  day's close). Handled by the dating rule below (the outcome is the session after the
  publication date) and by same-day and lagged return controls.
- inputs-map-1 (#408): W34 downgraded to "one weak test"; text inputs must use counts fixed on
  the card or a model with an earlier cut-off. **No language model reads the texts**: code
  counts tokens; the agent sees only aggregate counts and statistics.
- Literature (from memory): Tetlock (JF 2007): WSJ "Abreast of the Market" pessimism (the negative and
  weak words of a general-purpose dictionary), 1984-1999, one SD predicts about -8 bp on the Dow next day,
  reversed within a week. Garcia (JF 2013): NYT financial columns 1905-2005, positive and
  negative word fractions predict next-day DJIA returns, concentrated in recessions. Garcia's
  sample covers these years with another newspaper: **seen era**, so kill-only.

## Text, dictionary and counting (frozen)

- **Dictionary: private dataset P20, a published general-purpose negative-word dictionary
  (2,005 words).** Source file: the dictionary's spreadsheet inside a package from the public
  Python package index (package licence MIT; file names and sha256 in the private registry),
  kept under `<cache>/news-pessimism-day-1/` with a sha256 manifest, **never committed**. Words:
  every entry whose negative-category cell is non-empty, lower-cased, the sense suffix `#n`
  removed, unique. Exact token match (no stemming, no inflection added), as the list stands.
  **Licence finding:** the dictionary's own hosts no longer resolve and no licence text could
  be found; the lists were posted publicly without stated terms and are redistributed in MIT-
  and BSD-licensed packages. (Ruled after the result: the list's own licence is unknown, so it
  is private, P20; see the relabel note at the end.) **Loughran-McDonald is not used:** its page states "free for use in academic
  research; for commercial licenses, please contact us", which is not an open licence by the
  owner's test (and fed-text-1 left it out for the same reason).
- **Text of an article:** headline + article (panic-words-1's `clean`: lower case, line-end
  hyphens joined, other line breaks to spaces). Tokens: maximal runs of `[a-z]`.
- **Financial article (frozen filter):** the cleaned text matches
  `\b(stock\s+market|stock\s+exchange|wall\s+street|dow[\s-]+jones|stock\s+prices|bond\s+market|curb\s+exchange)\b`.
  Local papers have no section labels; this is the "financial page" by keyword.
- **Per calendar day** (publication date): financial articles, their tokens, their negative
  tokens; all articles, their tokens, their negative tokens. Scans with no parsable date, or
  dated outside their year file, are dropped (counted).

## Dating (frozen)

- **Sessions** = the dates in the French daily file (Saturday sessions included where present).
- A publication day c belongs to **the first session s >= c** (weekend and holiday papers fold
  into the next session). The dose of session t pools every day c in (previous session, t].
- **Outcome on session t+1** (the next session in the file). Every paper dated on or before t
  was printed before t+1 opened; evening papers carry t's close, which the controls R(t) and
  R(t-1..t-4) take out.

## Design (frozen)

- **Raw dose.** x(t) = financial negative tokens / financial tokens, session t; valid when the
  session has at least 20 financial articles and 2,000 financial tokens.
- **Dose (gating), standardised as in Tetlock (mean and SD), without future data:**
  z(t) = (x(t) - mean) / SD, mean and SD over the **previous 250 sessions'** valid x (at least
  200 valid of the 250 required). This also removes slow drift from the changing mix of titles
  and OCR quality.
- **Outcome (gating).** y(t) = R(t+1) in percent, R = Mkt-RF + RF (simple daily return).
- **Controls.** R(t), R(t-1), R(t-2), R(t-3), R(t-4); vol60(t) = sqrt(mean of R^2 over
  t-59..t); weekday dummies of session t+1; a January dummy (t+1 in January). Rows with any
  missing value dropped.
- **Rows.** Sessions t from the first with a valid z (expected 1927-06) to the session before
  the last session of 1963.
- **Statistic.** OLS y = a + b z + controls; **Newey-West t of b, 5 session lags** (panic-words-1's
  `wide11_events.ols_dk` with the session index as the time unit). **Predicted b < 0.**
- **Placebo family S (gating): earlier-dose calendars.** z(t - k) in place of z(t), k = 25, 27,
  ..., 103 sessions (40 calendars, W34's shift grid read in sessions), outcome and controls at
  their true dates, same code path. The dose always precedes the outcome, so protocol.md's
  2026-12-08 lesson note (outcome windows moved before a dated dose) does not arise.
- **Pass (all).** b < 0; t <= -2; rank of t <= 2 of 41 in family S (1 = most negative).
  **Kill-only** (smallest rank p 1/41, far above the family bar 0.10 / 141 = 0.00071): a pass
  adopts nothing and stands as "kill-only pass, unreplicated".
- **Surrogate rule (protocol).** The dry run prints z's acf1 on the gate rows; if >= 0.8 (not
  expected for a daily standardised share), the gate is reported as not runnable without a
  surrogate family.
- **Rule (b) (regime-step kill) and #272's regime line: out of scope**, no row after 2009-01-01.
  **#284 shared-phase null:** not a panel.
- **Dry run** (printed and pushed before the real run): per year scans, articles, financial
  articles and their share, dropped scans; valid sessions; z's SD and acf1; gate rows and span;
  rows per placebo calendar (min, max); Saturday sessions. No b, no t, no dose-outcome number.

## Effective N (stated now)

About 10,000 session rows 1927-06 .. 1963-12 (six sessions a week to 1952). Next-session
returns are close to white noise, so for the slope the effective N is near the row count as
long as z's autocorrelation is moderate (expected acf1 0.2-0.5); the regime count is small
(the 1929-1933 years carry much of the variance, and shown cell 4 splits them out). Power: at
Tetlock's -8 bp per SD with a daily SD near 1.3%, the standard error is about 1.3 bp, so even a
measure that keeps half of the signal would give t near -3; the prior that local papers'
keyword-filtered financial articles carry Tetlock's signal is weak.

## Shown cells (not gating; each its own Newey-West t, 5 lags, unless said)

1. No controls.
2. Reversal: y = R(t+2) + ... + R(t+5) on z(t), controls as the gate (Tetlock: positive).
3. Dose from all articles (no financial filter), same standardisation.
4. Halves: rows 1927-1945 and 1946-1963.
5. Garcia's split: z interacted with an NBER recession dummy on session t+1 (published
   peak-to-trough months, hard-coded: 1926-10..1927-11, 1929-08..1933-03, 1937-05..1938-06,
   1945-02..1945-10, 1948-11..1949-10, 1953-07..1954-05, 1957-08..1958-04, 1960-04..1961-02):
   b in recession months and b in other months.
6. Feedback: z(t) on R(t), R(t-1), ..., R(t-4) (does pessimism follow returns?).
7. Same session: R(t) on z(t), no controls (descriptive; evening papers print t's close).

## Replication (fixed now)

None tonight. If the gate passes, a replication on American Stories 1880-1922 (same filter and
list, French daily not available: a daily index for those years would have to be found first)
is carded as its own lane before any number.

## Tries

One gate row in `research/tries.md` and a pick note (card pushed). The gate-null row is added
as "W-new (lead assigns)"; no count section (the lead and the summary lane count).

## Guesses (before any number)

- About 1-4% of articles pass the financial filter (40-200 a session); z acf1 about 0.3.
- t between -2.5 and +1.0; P(pass) about 15%.

## Counting (proposal; the lead decides)

A new mechanism or under W34's: W34 is a monthly fear-contagion claim on one word; this is a
daily price-pressure-and-reversal claim on a sentiment dictionary. My proposal: count it under
W34's narrative-text mechanism if the lead reads "newspaper words move prices" as one channel,
otherwise new. Count on `main` at the card (lead's figures, 2026-12-08 evening): **141
mechanisms; bar 0.10 / 141 = 0.00071; register N 1,448, N_eff 656, pick-bar z 4.78**;
recounted at the record.

Do not redo after the fact: no other word lists, filters, standardisation windows, lags,
dating rules or placebo steps once the gate number is seen; shown cells are shown, not gates.

_Relabel note (2026-12-08, after the result; lead 2's ruling under the owner's rule "unsure means
private"): the word list's own licence is unknown (the package's MIT licence covers only the
package code), so it is private dataset P20, "a published general-purpose negative-word
dictionary (2,005 words)". Its names, file names, package name, category name and hash were
replaced by the id and the label in this card; nothing else changed: same list, same rules, same
numbers. The card first pushed at ac30f20d named the list; that history is not rewritten._
