# runner-health-1: health audit of the daily runner before #502 (2026-12-09)

Read-only audit, written 2026-12-09 around 04:20 UTC, ahead of merging #502 (private mode, contains
#467) after the next daily run. No test, no gate, no card (nothing here is a strategy statistic).
Nothing was pushed to `paper-trail`, no workflow was dispatched, no data source was contacted:
every run below sat inside `unshare -rn` (no network) on scratch copies of `paper-trail`.

Short answer: the runner is healthy. 27 of 27 scheduled runs since 2026-11-12 succeeded; the
paper trail's last 7 commits look normal and pass `check_record`; main's code (dcaf7de6) runs
cleanly on the tip and will apply the privacy migration of #485/#501 at the next run (8 keys
replaced, the ninth key arrives already as its id), then 0. The next run is late already
(none had started at 04:21 UTC); middle estimate about 08:00 UTC today, most likely by 11:00 UTC,
possibly as late as the evening.

## 1. Daily run timing (`gh run list --workflow daily.yml -L 40`)

The cron is `30 22 * * *` (unchanged since the workflow was added). GitHub starts scheduled runs
late. Each scheduled run is matched to the latest 22:30 UTC slot at or before its start (cron never
fires early); every slot from 2026-11-11 to 2026-12-07 has exactly one run, so none was dropped.

| Started (UTC) | Event | Slot | Delay (h) | Job time (min) | Result |
|---|---|---|---:|---:|---|
| 2026-11-11 21:58 | manual | - | - | 0.2 | failure |
| 2026-11-11 22:00 | manual | - | - | 0.4 | success |
| 2026-11-12 01:51 | manual | - | - | 0.7 | success |
| 2026-11-12 03:12 | schedule | 11-11 | 4.7 | 0.5 | success |
| 2026-11-13 02:44 | schedule | 11-12 | 4.2 | 0.7 | success |
| 2026-11-14 02:34 | schedule | 11-13 | 4.1 | 0.5 | success |
| 2026-11-15 02:01 | schedule | 11-14 | 3.5 | 0.6 | success |
| 2026-11-16 02:18 | schedule | 11-15 | 3.8 | 0.7 | success |
| 2026-11-17 04:40 | schedule | 11-16 | 6.2 | 0.6 | success |
| 2026-11-18 03:46 | schedule | 11-17 | 5.3 | 0.7 | success |
| 2026-11-19 03:43 | schedule | 11-18 | 5.2 | 0.7 | success |
| 2026-11-20 03:37 | schedule | 11-19 | 5.1 | 0.6 | success |
| 2026-11-21 03:20 | schedule | 11-20 | 4.8 | 0.5 | success |
| 2026-11-22 02:27 | schedule | 11-21 | 4.0 | 0.6 | success |
| 2026-11-23 02:56 | schedule | 11-22 | 4.4 | 0.6 | success |
| 2026-11-24 06:13 | schedule | 11-23 | 7.7 | 0.6 | success |
| 2026-11-25 04:57 | schedule | 11-24 | 6.5 | 1.3 | success |
| 2026-11-26 04:14 | schedule | 11-25 | 5.7 | 1.1 | success |
| 2026-11-27 04:23 | schedule | 11-26 | 5.9 | 1.5 | success |
| 2026-11-28 04:03 | schedule | 11-27 | 5.6 | 1.0 | success |
| 2026-11-29 03:08 | schedule | 11-28 | 4.6 | 1.2 | success |
| 2026-11-30 03:37 | schedule | 11-29 | 5.1 | 1.1 | success |
| 2026-12-01 11:02 | schedule | 11-30 | 12.5 | 1.1 | success |
| 2026-12-02 17:41 | schedule | 12-01 | 19.2 | 1.6 | success |
| 2026-12-03 21:40 | schedule | 12-02 | 23.2 | 1.6 | success |
| 2026-12-04 11:09 | schedule | 12-03 | 12.7 | 1.8 | success |
| 2026-12-05 03:43 | schedule | 12-04 | 5.2 | 1.8 | success |
| 2026-12-06 03:22 | schedule | 12-05 | 4.9 | 2.0 | success |
| 2026-12-07 03:41 | schedule | 12-06 | 5.2 | 1.9 | success |
| 2026-12-08 07:48 | schedule | 12-07 | 9.3 | 2.4 | success |

- **Failures:** 0 of 27 scheduled runs; 1 of 30 runs in all (a manual run on the first day).
- **Delay after 22:30 UTC** (27 scheduled runs): median 5.2 h (03:43 UTC); middle half 4.6-6.5 h
  (03:08-05:00 UTC); 9 in 10 within 12.5 h (11:00 UTC); shortest 3.5 h, longest 23.2 h. The last
  14 runs are later than the first 13 (median 6.1 h against 4.7 h), with four long ones in a row
  (2026-12-01 to 12-04) and 9.3 h on 2026-12-08.
- **Job time** (start to finish): median 1.0 min, 0.5-2.4 min. It grows: about 0.6 min in
  mid-November, 1-1.5 min late November, 1.6-2.4 min in December (the research-tries count and
  reports grow with the register). Far inside the 20-minute timeout. Locally, main's run step
  took 74 s offline (fetches fail at once).

**When the next run starts.** The 2026-12-08 22:30 slot had not started at 04:21 UTC (5.9 h late
already). Of the 27 past runs, 9 were at least that late; read as start times they give 04:23,
04:40, 05:00, 06:10, 07:50, 11:00, 11:10, 17:40 and 21:40 UTC. Plainly: middle estimate about
08:00 UTC today; 7 of the 9 started by about 11:00 UTC; 2 of 9 came in the evening, so a start
up to about 22:00 UTC is possible. The run after it (the 2026-12-09 22:30 slot) most likely starts around 03:45 UTC on 2026-12-10 (middle
half 03:10-05:00 UTC), with a one-in-ten chance of after 11:00 UTC. Check before any runner
merge: `gh run list -R GrimsVerk/GrimsTrade --workflow daily.yml -L 1`.

## 2. Paper-trail sanity (scratch clone at afa9f9a2, "Daily run 2026-12-08T07:50Z")

Files written by the last 7 runs (lines added / removed):

| Commit | Run | Bars | Other data | Ledger | Reports + state |
|---|---|---|---|---|---|
| afa9f9a2 | 12-08 07:50 | 6 symbols +1 | dividends +1, rates +1, sources +7 | decisions +12, research_tries +455, corrections +1 | rewritten as usual, witness |
| 6cef9cbe | 12-07 03:43 | BTC, ETH +1 | sources +2 | decisions +12 | as usual |
| a6c018f6 | 12-06 03:24 | BTC, ETH +1 | sources +2 | decisions +12 | as usual |
| 628dc377 | 12-05 03:45 | 6 symbols +1 | rates +1, sources +7 | decisions +12 | as usual |
| 08e72112 | 12-04 11:11 | BTC, ETH +1 | revisions +3, sources +2 | decisions +12 | as usual |
| f955b3b3 | 12-03 21:41 | ETFs +2, coins +1 | rates +2, sources +7 | decisions +12, research_tries +257 | as usual |
| c19a54c5 | 12-02 17:42 | 6 symbols +1 | rates +1, sources +7 | decisions +12, research_tries +586 | as usual |

- **Bar dates** (dates only were read): ETFs and the rate end on the last US session before each
  run (12-01, 12-03, 12-03, 12-04, 12-04, 12-04, 12-07: Friday 12-04 then Monday 12-07, no hole);
  coins one bar a day, 12-01 to 12-07, no hole. The two weekend runs added coins only, as they
  should; the Thursday-evening run (21:41 UTC) added that day's ETF bar after the close.
- **Problem lines** (Actions logs of the 7 runs): no `FAILED`, no `REFUSING`, no `##[error]`;
  every run ends `reconcile: 12 books, 12 new lines, 0 problems`. Expected notes only: on the
  runs where no new ETF bar was due, the fallback price source (private id P9) answered with a web
  page instead of data (4 lines a run, 12-04, 12-06, 12-07; the 12-08 run had no such lines);
  12-04 logged three revisions of the 12-03 bars (0.0007%, 0.0045%, 0.0029%; `revisions.jsonl`
  +3); 12-08 stored one hand dividend correction (`corrections.jsonl` +1, kind `dividend`).
- **Append-only checks:** main's `run_daily.check_record` (dcaf7de6, offline) passes on the tip
  and on each of the 7 commits before it, both at the commit's own time and at a clock of
  2026-12-10T04:00Z. Negative control: one changed old line of `research_tries.jsonl`, committed
  in a scratch copy, is refused ("earlier lines were changed or removed").
- **Privacy migration (#485/#501, merged 02:53/02:54 UTC today):** not run yet. The tip has 0
  `privacy-ids` lines in `ledger/corrections.jsonl` (its one line is the dividend correction) and
  0 `src-` ids in `ledger/research_tries.jsonl` (6,020 lines). The last run (07:48 UTC on 12-08)
  predates both merges.

## 3. Dry run of main's runner on the tip (offline)

Fresh copy of `paper-trail` at afa9f9a2; main's code at dcaf7de6 (this branch adds only text);
`run_daily.run(root, now, repo=<this worktree>)` in public mode (no secret), inside `unshare -rn`
so every request fails; research refs as the local clone had them at 04:13 UTC. Harness: call
`run` with a fixed clock, capture stdout, stderr and the returned problems, never push.

- **Day 1, clock 2026-12-09T08:00Z: passes.** `check_record` passes, then
  `research tries: 8 keys replaced by opaque ids (privacy migration)`; 11 problems, all refused
  fetches (6 price symbols, 4 dividend feeds, 1 rate), the 20 stderr lines are the same
  failures; all 12 books "no new data since the last decision, skipped"; `reconcile: 12 books,
  0 new lines, 0 problems`. Changed files: `corrections.jsonl` +1 (`kind` `privacy-ids`,
  `count` 8, keys time, file, count, rule, which, reason, outcome; no old text),
  `research_tries.jsonl` +111 / -8 (the 8 redacted lines, plus 103 new research rows; the key
  #501 lists arrives already as its id `src-e5cc396fdfef`, so 9 `src-` lines in all), reports
  (strategies tried 5,847 -> 5,945 here, from the refs the local clone holds; plus a problems note
  that only appears because the fetches were refused), new `problems.jsonl` (same reason).
- **Day 2, clock 2026-12-10T08:00Z, after committing day 1 locally: passes.** `check_record`
  accepts the migrated record; no migration line, no new `corrections.jsonl` line; the 6 extra
  problems are "no new bar for 2 days/sessions", expected with no network.

This matches the dry runs in the PRs (#485, #501: 11 problems, 20 refused requests, 8 replaced,
then 0). So the next real run should print the migration line with 8, not 9: the ninth key (the
one #501 lists) is not in the record yet and is written straight as its id. Brief's "8+1" is
correct in that sense: 8 replaced plus 1 new line already as an id.

## 4. Checklist for the lead after the next run

### 4a. Right after the next run (main's code, #485 + #501), before merging #502

1. `gh run list -R GrimsVerk/GrimsTrade --workflow daily.yml -L 1`: `completed`, `success`.
2. `gh run view <id> -R GrimsVerk/GrimsTrade --log | grep -E "privacy migration|reconcile:|FAILED|REFUSING"`:
   exactly one line `research tries: 8 keys replaced by opaque ids (privacy migration)`;
   `reconcile: 12 books, 12 new lines, 0 problems` (or `0 new lines` if no new data); no
   `REFUSING`; any `FAILED` line is a source problem to read, not a migration problem.
3. In a scratch clone of `paper-trail` (never push):
   - `git show --stat HEAD`: the usual files plus `ledger/corrections.jsonl` and
     `ledger/research_tries.jsonl`; no new kind of file.
   - `tail -1 ledger/corrections.jsonl`: `kind` `privacy-ids`, `count` 8, no link text.
   - `grep -c '"src-' ledger/research_tries.jsonl` is 9 if the run added the listed key's row
     (it did in the dry run), else 8; `grep -c 'src-e5cc396fdfef' ledger/research_tries.jsonl`
     at most 1.
   - `git diff HEAD~1 HEAD -- ledger/research_tries.jsonl | grep -c '^-[^-]'` is 8 (only the
     redacted lines removed, each replaced in place).
   - Offline check with main's code: in a main checkout,
     `unshare -rn uv run --offline --no-dev python -c "from datetime import datetime, UTC; from pathlib import Path; from grimstrade import run_daily; run_daily.check_record(Path('<clone>'), datetime.now(UTC)); print('pass')"`.
4. Anything off (no migration line, a count other than 8, `check_record` refusing, a run
   `REFUSING TO RUN`): do NOT merge #502; see 4c.
5. All fine: merge #502 under the CoS runner rule (no daily run queued or in progress).

### 4b. After #502's first run

Private mode must still be off (secrets `MARKETDATA_API_KEY` and `PRIVATE_SALT_KEY` not set;
setting them is the owner's step). Then a public run of #502 must write exactly what main's code
before #502 would have written.

1. Run log: `success`; no migration line (0 replaced); the steps "Put the downloaded record
   files back as the branch has them" shown as skipped; `reconcile: ... 0 problems`.
2. Commit file list (`git show --stat HEAD` on `paper-trail`): the same kinds of file as 4a, no
   `digests/` or other new path, no `commitment`/`commitment-only` lines in
   `ledger/decisions.jsonl` (`grep -c commitment` of the added lines is 0), decision lines keep
   their usual keys (`prices` included).
3. Replay A/B (offline, scratch only): let R1 = the run before #502's first run, R2 = #502's
   first run, M = #502's merge commit.
   - Two fresh copies of `paper-trail` at R1. In both, overlay R2's downloaded inputs:
     `git checkout R2 -- data/` (bars, dividends, rates, sources, revisions).
   - Copy A: code at `M^1` (main just before #502); copy B: code at `M`. Each:
     `unshare -rn` the harness above (`run_daily.run(root, now, repo=...)`), clock = the `time`
     field of R2's last `ledger/decisions.jsonl` line, same repo refs for both.
   - Expect: A and B byte-identical in every file (`diff -r` excluding `.git`) and in stdout,
     stderr and problems. Every request is refused in both, so each also gets the same
     fetch-failure problems; that is expected.
   - Expect: A's new `ledger/decisions.jsonl` lines equal R2's on `strategy`, `weights`,
     `data_through`, `prices` and `fingerprint` (time and the problems note may differ;
     research counts depend on the refs at run time).
4. `check_record` on R2 passes with code `M^1` and with code `M` (so a revert of #502 stays
   possible without a record break).
5. Anything off: revert #502 at once (4c), then report.

### 4c. Revert commands (written out, not run)

**#502** (after it is merged; private mode never switched on):

```
M=$(gh pr view 502 -R GrimsVerk/GrimsTrade --json mergeCommit --jq .mergeCommit.oid)
git fetch origin && git switch -c revert-502 origin/main
git revert -m 1 "$M"          # also reverts #467 (it is inside #502)
uv lock --check               # #502 adds scipy to the dev group only; the lock must match
uv run pytest tests/test_private_record.py tests/test_publish.py tests/test_marketdata.py
# daily dry run of the reverted tree on a fresh paper-trail copy (section 3 harness), then:
git push -u origin revert-502 && gh pr create -R GrimsVerk/GrimsTrade --base main --title "Revert #502" --body "..."
```

Safe after #502's first public run only if 4b.4 passed (main's old code accepts the record). If
private mode was ever switched on, a revert is a record break (docs/data-sources.md) and needs its
own design note first.

**#485 + #501**, before the first run that migrates (record has no `privacy-ids` line):

```
git fetch origin && git switch -c revert-485-501 origin/main
git revert -m 1 5ccd26e7282b259145b5a57dc7a7d8a827086e13   # #501 first (built on #485)
git revert -m 1 2fe7ab125ff2589c0fa9de06c28d6857ca1d2108   # then #485
# 92+ commits on main since: expect conflicts in next-steps.md, docs/DECISIONS.md and
# research/register/; keep main's text and remove only these PRs' lines.
```

Warning: reverting #501 puts the private key's text back into main's register
(`research/register/tries.jsonl`); `tests/test_no_downloaded_data.py` with the private registry
then fails, and the guard hook should block the push. So even before the first run, revert #485
alone at most, and keep #501's register redaction.

**#485 + #501 after the migrating run** (the expected case): do NOT revert plainly. Main's old code
refuses the migrated record (`earlier lines were changed or removed`), so the next run would stop
with `REFUSING TO RUN`. Both records say a revert must keep the staged exception
(`research/trail-privacy-1.md`, `research/register-redact-1.md`). Partial revert that keeps it:

```
git fetch origin && git switch -c revert-485-501-keep origin/main
git revert -m 1 --no-commit 5ccd26e7282b259145b5a57dc7a7d8a827086e13
git revert -m 1 --no-commit 2fe7ab125ff2589c0fa9de06c28d6857ca1d2108
# keep the exception, the key mapping and the register redaction:
git checkout origin/main -- src/grimstrade/ledger.py src/grimstrade/register.py \
    research/register/ tests/test_trail_privacy1.py tests/test_register_redact1.py
# what is left is the migration call in run_daily.py (idempotent: writes nothing once applied)
git commit -m "Partial revert of #485/#501: keep the staged append-only exception"
```

After the migrating run there is little to gain from this: the migration writes nothing again.
Prefer a forward fix. Either way, before pushing: full suite without `-n`, then the section-3 dry
run on a fresh `paper-trail` copy must pass `check_record` and write no `privacy-ids` line.

## Problems found

None blocking. Notes:

- Start delays have grown (four runs 12-23 h late in early December, 9.3 h on 12-08). The
  "prefer merging soon after a scheduled run" rule works, but plan for a run arriving any time
  of day.
- The run logs of 12-04, 12-06 and 12-07 name the fallback price source in the public Actions log
  (P9; runner output, history; already retired from the runner by the 12-08 run, which had no
  such lines). Nothing to do here; listed for the naming pass.
- Job time has quadrupled since mid-November (0.6 to 2.4 min). Not a risk against the 20-minute
  timeout, but worth a look if it keeps climbing.

Scratch (not committed): the lead's scratch dir, prefix `runner-health-1-` (run list JSON, the
7 logs, trail clones, harness scripts).
