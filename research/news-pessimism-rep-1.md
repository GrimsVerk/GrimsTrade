# news-pessimism-rep-1: R123, W123's daily newspaper-pessimism gate on 1936-05 .. 1963, the years its floor left out

Lane `news-pessimism-rep-1` (DEEPER, required replication), 2026-12-09 (UTC), branch
`news-pessimism-rep-1`, PR #504 into `main`. Research only: no strategy, no pick, no change to
the runner or any live book; every day read is before 1965. Card
[`cards/news-pessimism-rep-1.md`](cards/news-pessimism-rep-1.md) pushed 239b583c (03:00 UTC)
before any number; code `lib/newspessrep1.py` (W123's `newspess1` code path; pure functions
`lib/newspessrep1_events.py`; offline tests `tests/test_newspessrep1.py`, 4) pushed f4afe3e4
before its first run; dry run [`results/news-pessimism-rep-dry.md`](results/news-pessimism-rep-dry.md)
pushed 0994dcca before the one real run (03:02 UTC); result
[`results/news-pessimism-rep.md`](results/news-pessimism-rep.md) (all 40 placebo t's). **Word
counts only: no language model read the texts**; the agent saw counts and statistics, never
article text.

**Verdict: killed. R123 fails, so W123 is dead. On 7,238 sessions from 1936-05 to 1963 that
W123 never used, the day's negative-word share of US newspaper financial articles (P20, a
published general-purpose negative-word dictionary) did not predict the next session's US
market: b +0.07 bp per SD of the score (W123 -8.15), Newey-West t +0.07 (predicted below -2),
rank 24 of 41 earlier-dose calendars (needed 2 or better). It misses all three conditions. By
the card's rule one missed condition kills W123.**

Counting: +1 gate (R123) under W123's mechanism (daily news-tone price pressure), no new
mechanism. That mechanism has no live gate after R123. `gate-null.md` has the R123 row only, no
count section; the summary lane recounts.

## The test (the card's, unchanged)

- **Data (a) of the brief, chosen because the cache holds it:** American Stories (Dell et al.
  2023, CC BY 4.0), the same 39 year files as W123, read through **W123's daily counts** in the
  cache (`newspess1.py count` output, sha256 of the 39 files, first 16 hex: b2a210e1406319a4).
  No recount, no new download. No other daily-dated newspaper text is held (option (b): none).
- **Frozen to W123:** W123's keyword filter for financial articles; the P20 list (read only via
  W123's counts; the code path loads it through `privdata` exactly as W123's); x(t) = financial
  negative tokens / financial tokens per session (publication days folded into the first session
  on or after them); z over the previous 250 sessions' valid x, at least 200 valid; outcome
  R(t+1), French Mkt-RF + RF; controls R(t)..R(t-4), vol60, weekday of t+1, January; OLS,
  Newey-West t with 5 session lags; 40 earlier-dose calendars k = 25..103 sessions; W123's three
  kill-only conditions. Rule (b), #272: out of scope (no row after 2009). #284: not a panel.
- **Deviations, forced by the data:**
  1. **Floor 2 financial articles and 200 tokens a session** (W123: 20 and 2,000). Fixed on the
     card from article and token counts only (no return, no negative-word count printed): the
     highest floor in a = 20, 15, ..., 2 (W123's 100 tokens an article) with at least 80% of
     sessions valid in every year 1936-1963 (80% = W123's own 200-of-250 ratio). After 1947 a
     session holds a median 4-8 financial articles; W123's floor leaves 0-4% of them valid.
  2. **Rows:** sessions after W123's last gate row (1936-05-19 .. 1963-12-30).
- Daily rather than weekly pooling was chosen on the card for power (a daily channel; weekly
  pooling has a fifth of the rows and a dose only about 0.5 correlated with day t's tone);
  weekly pooling with W123's floor is shown cell 9.

## Dry run (counts only, before the real run)

7,238 gate rows (card guess about 7,500), 685 Saturday sessions in the span, z SD 1.028, acf1
+0.117 (far below the 0.8 surrogate trigger). Placebo rows 7,028-7,097. Two consequences of the
frozen rules, not amended: the 1958 coverage dip (81% of sessions valid at the floor) empties the
200-of-250 standardisation windows, so 1959 has only 42 valid sessions; and shown cell 8 (W123's
floor on this span) has no rows, because at that floor no window reaches 200 valid sessions.

## Result

| Condition (all needed; kill-only) | Value | Met |
|---|---|---|
| 1. b < 0 | **+0.07 bp per SD** (W123 -8.15) | no |
| 2. Newey-West t <= -2 | **+0.07** | no |
| 3. rank <= 2 of 41 earlier-dose calendars | **24 of 41** (calendars: SD 1.12, median -0.19, 5% -1.61, 95% +1.44; 8% with abs t >= 2) | no |

**Precision and the power plan.** The standard error of b is about 1.0 bp per SD, as the card
planned; the 95% interval is about -1.9 to +2.0 bp. That excludes W123's -8.15 bp and the
card's haircut size (-4 bp, attenuated to -2.2 to -3.4 bp by the noisier dose) by 2 to 4
standard errors. It does not exclude the card's "effect scales with volatility" case (-0.9 to
-1.4 bp, t -0.8 to -1.3 expected). So this is a real negative for a W123-sized effect in calmer
years, and a weak one for a small volatility-scaled effect.

## Shown cells (not gating; each its own Newey-West t, 5 lags)

| Cell | b (bp per SD) | t | rows |
|---|---:|---:|---:|
| 1 no controls | -1.87 | -1.93 | 7,238 |
| 2 reversal R(t+2..t+5) (Tetlock: positive) | -1.78 | -0.74 | 7,238 |
| 3 dose from all articles | +1.73 | +1.59 | 7,238 |
| 4 1936-05-19 .. 1945-12-31 | -1.20 | -0.67 | 2,872 |
| 4 1946-01-01 .. 1963-12-30 | +1.07 | +1.05 | 4,366 |
| 5 z x recession month (Garcia's split) | -0.99 | -0.36 | 7,238 |
| 5 z x other months | +0.34 | +0.36 | 7,238 |
| 7 same session R(t) on z(t), no controls | -12.57 | -11.81 | 7,238 |
| 8 W123's floor (20 / 2,000) on this span | no rows | | 0 |
| 9 weekly pools, W123's floor, NW 5 weeks | +2.14 | +0.85 (rank 17 of 21 weekly calendars) | 1,372 |
| 10 bridge: W123's span at the R123 floor (2 / 200) | -8.67 | -2.38 | 2,689 |
| 10 check: W123's span at W123's floor | -8.15 | -2.11 | 2,525 |

6 Feedback: z(t) on R(t) .. R(t-4): -0.162 (t -11.8), -0.118 (t -8.9), -0.054, -0.044, -0.049
(t -3.3 to -3.9): as in W123, the score follows the market's recent moves.

**Reading.**
- **The years, not the floor, make the gap.** The bridge (cell 10) runs W123's own 1927-1936
  sessions through the R123 floor: -8.67 bp, t -2.38, slightly stronger than W123's gate, and
  the check cell reproduces W123's -8.15 / -2.11 exactly. So the low floor does not wash out the
  1927-1936 result; the result itself does not carry over to 1936-1963.
- Without controls (cell 1) the slope is -1.9 bp (t -1.93); the gate's controls (mainly the last
  five returns, which the score tracks, cell 6) take it to zero. That fits W123's own warning
  that the dose is largely an echo of past returns. Post hoc reading, not tested.
- No recession concentration (cell 5) and no reversal (cell 2). Weekly pooling with W123's
  unchanged floor (cell 9) points the wrong way (t +0.85).
- W123's pass rested on 1927-1936, a span dominated by 1929-1933; the replication suggests it
  was a feature of those years (or of chance; rank 2 of 41 was borderline), not a lasting daily
  channel in this corpus.

**Rule (b) and #272's regime line:** out of scope (no row after 2009). **#284:** not a panel.

## Limits

- Same corpus, filter and dictionary as W123, later years: not independent of American
  Stories' OCR and title mix; the 250-session standardisation removes slow drift only.
- After 1947 the daily dose rests on 4-8 financial articles a session (mostly wire copy in local
  papers): a noisy measure of "the market's news". The power section above says what that does
  and does not exclude.
- No volume control (none held for these years); no Dow series (French total market), as W123.

## Tests and checks

`tests/test_newspessrep1.py` (4, offline): the card's floor on articles and tokens, ISO-week
grouping and pooling, the weekly standardisation matches W123's `standardise` exactly, and the
window's valid-count rule. Repo checks (ruff, ruff format, mypy, pytest) at the end of the lane:
see the PR.

## Downloads and data

None. Read: W123's count files (cache, `news-pessimism-day-1/counts/`), the pinned French daily
file. Nothing from P20 or the corpus is committed; the result file holds our statistics only.

## Follow-ups

- None required: W123 is dead and its mechanism has no live gate. W123's DEEPER items
  (non-linear past-return control, the all-article dose on 1927-1963) lose their purpose; the
  1880-1922 replication is moot.
