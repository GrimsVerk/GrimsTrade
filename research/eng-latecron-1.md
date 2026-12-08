# eng-latecron-1: what a late daily run does to the record (2026-12-08)

Engineering audit of the live daily runner, done by the agents under the owner's 2026-12-07 rule. No
strategy or gate tested, no try row, counts unchanged. No card: this measures the record that is already
there, and the replay numbers below were worked out before this note was written. The runner and the
workflow are **not changed** (reasons in section 4). Replay script: `research/lib/latecron1.py`
(offline, run on a copy of the `paper-trail` branch made with `git archive`, no network).

## 1. The starts

`daily.yml` is scheduled for `30 22 * * *`. `gh run list --workflow daily.yml` (all scheduled runs
since 2026-11-12, 26 slots, one run per UTC day, none dropped, all successful): 22 started between
02:01 and 06:13 UTC the next day. The four late ones were 2026-12-01 11:02, 12-02 17:41, 12-03 21:40
and 12-04 11:09 UTC. For every run `createdAt == startedAt`: GitHub's delay comes **before the run
exists**. A late slot is never "queued", so `gh run list` shows nothing while a slot is overdue.

## 2. Does the record price and date a late run correctly? Yes

- **Decision time = the real start.** `run_daily.run` stamps each line with `now`.
  `ledger.in_force` counts it from the later of that stamp and its commit (seconds apart in every
  run, so the late runs add nothing to the `late` count, which uses a 30-minute limit). The run
  sees only bars closed by `now` (`data.visible_history`) and stores only bars settled 15 min
  after their close (`data.settled`). The gym fills each asset at its **first open after the
  decision** (`gym.Replay`). A late run can see more but never fill earlier (no look-ahead), as
  the 2026-11-24 entry in DECISIONS already says. Today's strategy code, run at each late line's
  own time on the stored bars, gives back exactly the recorded weights: 0 of 48 lines differ
  (`reconcile.check_lines` makes the same check on every run).
- **Which bars, which fills, by start time on day D+1 (the slot due at D 22:30):**

  | start (UTC, day D+1) | crypto bar seen | ETF bar seen | crypto fill | ETF fill |
  |---|---|---|---|---|
  | before 00:15 (on time, or a dispatch at D 22:30) | D-1 | D | 00:00 D+1 | 13:30 D+1 |
  | 00:15 to 13:30 (the usual window) | D | D | 00:00 D+2 | 13:30 D+1 |
  | 13:30 to 21:15 | D | D | 00:00 D+2 | **13:30 D+2** (one session late) |
  | 21:15 to 24:00 | D | **D+1** | 00:00 D+2 | 13:30 D+2 |
  | after 00:15 D+2 (over 25.75 h late) | D+1 | D+1 | 00:00 D+3 | 13:30 D+2 |

  The gym uses fixed UTC session times (`data.ETF_OPEN_UTC` 13:30, `ETF_CLOSE_UTC` 21:00), which
  are on the safe side in both summer and winter. Weekends and holidays move the ETF columns to
  the next session.
- **Crypto is unaffected unless a run is over 25.5 h late.** Any start from 00:15 D+1 to 00:00
  D+2 sees the same crypto bar (D) and fills at the same open (00:00 D+2). So a run 12-23 h late
  does *not* use a later crypto bar than a run in the usual window. It differs only from a
  truly on-time 22:30 run, which has not happened since 2026-11-11.
- **ETFs are where a late start costs something.** A start after the 13:30 UTC open pushes the
  ETF fills one session later. A start after about 21:15 sees the next session's ETF close as
  well, paired with the previous day's crypto bar.
- **Cash rate.** In the record a rate counts from the later of its session's close and the time
  it was stored (`rates.steps(live=True)`), and the gym applies it from the next UTC day. A late
  run can therefore shift one day's rate by a day. Day-to-day changes are about 0.01 points a
  year, so on the books' cash this is far below a cent. The replay below keeps the recorded rate
  timing.
- **Bars stored soon after the close.** The 21:40 run stored the ETF bars for 12-03 40 minutes
  after the close. The next run's revision check found the closes unchanged and highs/opens off by
  0.07-0.45 bp (`data/revisions.jsonl`, 3 lines). That is under the 1 bp problem threshold.

### The four late runs against a run at 03:30 UTC the same day (stored bars)

| run (UTC) | its window | sees crypto / ETF | fills crypto / ETF | a 03:30 run would |
|---|---|---|---|---|
| 12-01 11:02 | in | 11-30 / 11-30 | 12-02 00:00 / 12-01 13:30 | do the same |
| 12-02 17:41 | out (after the open) | 12-01 / 12-01 | 12-03 00:00 / **12-03** 13:30 | fill ETFs 12-02 13:30 |
| 12-03 21:40 | out (after the close) | 12-02 / **12-03** | 12-04 00:00 / 12-04 13:30 | see ETF 12-02, fill ETFs 12-03 13:30 |
| 12-04 11:09 | in | 12-03 / 12-03 | 12-05 00:00 / 12-04 13:30 | do the same |

So no decision was ever made on the ETF close of 2026-12-02. The ETF fills those decisions set off
landed one session late, on 12-03 instead of 12-02.

**Replay of the whole record**, as recorded, against the same record with the four late runs'
decisions moved to 03:30 UTC that day (weights recomputed on the stored bars). Equity at the end of
2026-12-07, difference as record / 03:30 - 1:

| book | diff (bp) | fills record / 03:30 |
|---|---|---|
| equal_weight | +16.4 | 20 / 23 |
| sixty_forty | -2.3 | 4 / 7 |
| preset_middle | -0.3 | 4 / 4 |
| risk_parity | +0.1 | 13 / 13 |
| the other eight | 0.0 | unchanged |

The median is 0.0 bp and the mean absolute difference 1.6 bp. The late starts cost the record
nothing in honesty and very little in outcome: three fewer rebalancing fills in each of the two
books that trade ETFs back to fixed weights. The sign of those differences is luck.

### Collisions and `concurrency`

- `daily.yml` already has `concurrency: {group: daily, cancel-in-progress: false}`: a second run
  waits until the first one finishes, and the run in progress is never cancelled. GitHub keeps at
  most one *pending* run per group, though, so a third arrival would cancel the pending one. With
  runs of about 2 minutes, that needs three slots inside one two-minute stretch.
- A run late enough to meet the next slot does no harm. The runner skips a strategy whose newest
  data (`data_through`) equals that of its last decision ("no new data since the last decision,
  skipped"). This has already happened: the dispatched run of 2026-11-12 01:51 decided, and the
  scheduled one at 03:12 the same morning wrote no decision (paper-trail `e7c43e01`). If slot D
  starts after 00:15 D+2, it decides on slot D+1's bars and the D+1 run skips. One decision day is
  lost; nothing is decided twice.
- Each scheduled run checks out the commit main had **when GitHub created the run**
  (`GITHUB_SHA`). A merge during a run does not change that run's code. A merge while a slot is
  overdue but not yet created goes into that slot's run, so the merge rule waits in the usual
  window (section 5).

## 3. What would make late starts harmless

A start after 13:30 UTC can never fill ETFs at that morning's open, because the decision does not
exist yet. Only an earlier start helps with that.

- **Second cron entry inside the window** (for example `47 7 * * *` next to `30 22 * * *`). The
  first run in the 00:15-13:30 window decides. A later run in the same window skips every
  strategy through the `data_through` check (no new code needed). It still makes a "Daily run"
  commit (research tries, reports) and fetches every source a second time. Moving the one cron
  into the window instead would be worse: the two 12.5-12.7 h delays (12-01, 12-04) would then
  have landed after 13:30.
- **A fixed information cut**: decide on the bars closed by 00:15 UTC of the run's UTC day, not
  by `now`. Every start from 00:15 D+1 to 00:15 D+2 then sees the same bars, which removes the
  21:15-24:00 row of the table. It needs the same cut in `reconcile.check_lines` (which re-runs a
  line at its own time) and an on-time 22:30 run would then see one ETF bar fewer. So it comes
  with a cron move or the second entry.
- **`concurrency`**: already in place (section 2).

## 4. Decision: no change now

- The measured cost is small (mean 1.6 bp, 2 of 26 slots outside the window), and the record stays
  honest in every case.
- The cheap safeguard, a second cron, would double the runner's requests. Today those still
  include Yahoo for the ETF bars and dividends (`sources.SOURCES`, `sources.yahoo_dividends`), and
  Yahoo's robots.txt disallows all agents (lead ruling 2026-12-07). Doubling a disallowed use is
  not acceptable. The fixed cut changes the live decision rule and the reconcile check. That is
  more than "clearly safe and small" for a gain of 1.6 bp.
- **Recommended once the runner no longer asks Yahoo (the yahoo-exit work):** add the second cron
  entry (inside 00:15-13:30 UTC, off the hour) and, in the same PR, the fixed information cut in
  `run_daily` and `reconcile`, with tests for starts in each row of the table and a DECISIONS
  entry. Together they make every start before 13:30 UTC identical, and every later start a skip
  whenever an earlier run already decided. Written into `docs/BACKLOG.md`.

## 5. Merge rule for runner, scoreboard, workflow and gate-tooling PRs (CoS 2026-12-08)

This replaces every fixed clock window (the earlier "no merge 03:50-05:00 UTC" and "21:30-22:30
UTC" holds). It is in `next-steps.md`, "Rules since 2026-11-24":

1. A passing dry run and a fresh review.
2. Never merge while a daily run is queued or in progress (`gh run list --workflow daily.yml
   --limit 1`).
3. Prefer merging soon after a scheduled run has finished. If today's run has not started and it
   is 02:30-04:30 UTC, wait for it (an overdue slot is invisible to step 2; section 1). Today's run
   has happened once the newest `schedule` run's `createdAt` is after 22:30 UTC yesterday.
4. After any such merge, check that the next scheduled run succeeds and that the new rows on
   paper-trail look sane. Revert at once if not.
