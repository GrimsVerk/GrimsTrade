# ci-health-1: why main's CI runs show "cancelled" (2026-12-09)

A read-only audit, written 2026-12-09 at about 07:00 UTC. There is no test, no gate and no card,
because nothing here is a strategy statistic. No workflow was dispatched or re-run. Sources:
`gh run list --workflow ci.yml --branch main -L 400` (391 runs, 2026-11-11 to 2026-12-09),
`gh run view` for the job and step timings, and `git log --first-parent origin/main`.

Update, 08:30 UTC: main is RED again (section 5). #532 and #523 each added a dated path that
`test_pinned_snapshots_are_named_once` refuses. This lane found it with a local run on 88a3a629
and 3fcb3e16 before any CI run on them had finished.

The short answer: the cancels are the concurrency group doing what it was set up to do. As of
05:02 UTC, no merged content was untested in total: main HEAD e6af11a3 passed (run 48229537976). But
three things have changed since the workflow was written. A run now takes about as long as the
30-minute job limit allows. Merges arrive minutes apart. So with `cancel-in-progress: true`, main can
go hours without a finished run. The 2026-12-08 failure was found about 25 minutes after
the bad merge and fixed about 4.5 hours later. The PR changes two lines in `ci.yml`
(runner-adjacent; see section 4).

## 1. Why the runs are cancelled

`ci.yml` has `concurrency: {group: ci-${{ github.ref }}, cancel-in-progress: true}`. Every push
to main starts a run and cancels the run in progress. Of the 264 cancelled runs since 2026-11-11,
all 264 ended within 2 minutes of the next push to main being created. None was cut off by the
job timeout or by anything else.

The cancels pile up now because the runs got long:

| Period | Finished runs (push to main) | Run time (min) |
|---|---:|---|
| 2026-11-11 to 11-12 | 7 | 0.3-0.6 |
| 2026-11-24 to 11-26 | 75 | 0.2-7.4 |
| 2026-12-02 to 12-03 | 23 | 5.9-13.0 |
| 2026-12-07 | 12 | 10.4-29.0 (one outlier at 29.0, the rest 10.4-17.1) |
| 2026-12-08 to 12-09 | 7 | 16.0-27.3 |

The last green run (e6af11a3) took 27.0 minutes as a job, and pytest alone took 26.4 of them.
mypy took 22 s and the other steps took seconds. The 2026-12-08 17:32 run reported
`1 failed, 2574 passed ... in 1246.23s`. The job limit is `timeout-minutes: 30`, and the workflow's own
comment still says that green runs take 8.8-13.2 minutes. On a night of merges every 1-10 minutes,
each run is cancelled before it finishes:

- 2026-12-08 21:53 to 23:02 UTC: 21 runs cancelled in a row, then 2bd41a9f passed (23:24).
- 2026-12-09 02:53 to 04:24 UTC: 16 runs cancelled in a row, then e6af11a3 passed (05:02).
  No run finished between 23:24 and 05:02, which is 5.6 hours.

## 2. Merged commits without their own finished run

Since 2026-11-11 there are 450 first-parent commits on main. 124 have their own finished run
(100 success, 24 failure). 326 do not:

- 264 runs were cancelled by a newer push.
- 61 commits had no run at all. Most likely each arrived in the same push as a later commit,
  since a push starts one run, for its head commit. 39 of the 61 are from 2026-11-11 to 11-26,
  when commits were still pushed straight to main; 22 are from 2026-12-02 onward.
- 1 run is stuck as "queued" with no jobs: 47899662146, b012f530, created 2026-12-07 19:13 and
  never started. This looks like a GitHub glitch, and it is harmless.

Each of the 326 is an ancestor of a later commit whose run finished. The latest of those is
e6af11a3, which passed (main HEAD at 05:02 UTC; see section 5 for what merged after it). So every merged change has been tested as part of main's combined
tree, but not on its own. Below are the stretches of 5 or more first-parent commits, up to and
including the next finished run, with no finished run on any of them (times as in git, mixed
offsets):

| Commits | First commit time | Last commit time | Ended by | Result |
|---:|---|---|---|---|
| 19 | 2026-12-02T23:08 | 2026-12-03T00:40 | b4fc9fcc | success |
| 10 | 2026-12-03T04:19 | 2026-12-03T05:07 | 2bc93a31 | success |
| 17 | 2026-12-03T08:44 | 2026-12-03T09:47 | a9779f17 | success |
| 9 | 2026-12-07T07:54 | 2026-12-07T07:54 | 3bbcc80b | success |
| 10 | 2026-12-07T09:07 | 2026-12-07T09:07 | 478a6f2a | success |
| 8 | 2026-12-07T11:34 | 2026-12-07T11:58 | 71b2d487 | success |
| 18 | 2026-12-07T15:37 | 2026-12-07T16:43 | cc4c1870 | success |
| 5 | 2026-12-07T20:12 | 2026-12-07T21:05 | fb2c5709 | success |
| 9 | 2026-12-07T21:36 | 2026-12-07T22:12 | 238c6512 | success |
| 13 | 2026-12-08T01:23 | 2026-12-08T02:12 | 883a8d27 | success |
| 14 | 2026-12-08T06:23 | 2026-12-08T07:05 | 35f7b7e5 | success |
| 14 | 2026-12-08T11:21 | 2026-12-08T12:29 | 9bfb9258 | success |
| 22 | 2026-12-08T17:55 | 2026-12-08T18:28 | 7733302c | failure |
| 21 | 2026-12-08T22:53 | 2026-12-08T23:55 | 2bd41a9f | success |
| 16 | 2026-12-09T03:53 | 2026-12-09T05:24 | e6af11a3 | success |

Earlier stretches (2026-11-11 to 11-25: 9, 16, 5 and 5 commits) date from before PR merges.

## 3. The 2026-12-08 failure on main

Run 48119548701 on 7733302c (#471) failed in
`tests/test_cache_picks.py::test_pinned_snapshots_are_named_once`. The test lists dated paths to
pinned sources that should use the snaps pin instead: `research/lib/lendstd1.py:40-41` and
`research/lib/sentimenteu1.py:181`. This was a clash between PRs merged minutes apart. The test was
tightened in 9397fe7b (17:20 UTC). The sentiment code came in with f54c916d (17:20), and the
lending-standards code with d2805aac (#476, 17:27). Each PR was presumably green on its own
branch. On a pull request, CI runs only the 5-minute strategy-fingerprint warning, not pytest, and
agents run the suite by hand before merging. So nothing re-tests a branch against the main it is
merged into. Main was red from about 17:27 UTC until #486 (fix-cache-picks-2, e538ff35, 21:55).
The first run that confirmed the fix passed on 2bd41a9f at 23:24. The 21 merges in between went
onto a red main.

## 4. The fix in this PR (runner-adjacent: `.github/workflows/ci.yml` only)

- `cancel-in-progress: ${{ github.event_name == 'pull_request' }}`. On main, a run in progress
  now finishes. GitHub keeps at most one pending run per concurrency group, and a newer push
  replaces it, so the queue cannot grow. During a burst of merges, a run now finishes about every
  27 minutes instead of none until the burst ends. Each failure then points at a small range of
  merges. Runs on hosted runners in a public repo cost nothing. Pull requests keep cancelling
  stale runs, because their only job is the 5-minute warning.
- `timeout-minutes: 30 -> 45` for the check job. The last green job took 27.0 minutes. The next
  merges that add tests would hit the limit, and every run on main would then fail on time
  rather than on a test. The comment is updated with the new durations.

Not changed: `daily.yml`, the runner and the paper trail. The change touches none of them, so the
daily dry run does not apply. Under the runner merge rule, merge this only while no daily run is
queued or in progress (`gh run list --workflow daily.yml --limit 1`). After merging, check that
the next push to main finishes a run and is not cancelled.

## 5. Local run of the CI suite on main HEAD (offline)

All runs were offline (`unshare -rn`), single process (pytest without `-n`), with no `local.toml`, as on CI.

| Tree | ruff | format | mypy | pytest |
|---|---|---|---|---|
| e6af11a3 (CI green) | pass | pass | pass | 2768 passed, 1 failed, 17:38 min |
| 88a3a629 (7 merges past e6af11a3, no finished CI run) | pass | pass | pass | 2787 passed, 1 failed, 15:22 min |
| 3fcb3e16 (main at 08:25 UTC, `tests/test_cache_picks.py` only) | - | - | - | 4 passed, 1 failed |

- e6af11a3: the one failure, `tests/test_marketdata.py::test_credentials_are_not_carried_onto_a_redirect`,
  comes from the sandbox: `unshare -rn` leaves loopback down, and the test runs a local HTTP
  server. With `ip link set lo up` inside the same namespace (still no outside network) the file
  passes, 18 of 18. All later runs bring loopback up.
- 88a3a629: REAL FAILURE. `tests/test_cache_picks.py::test_pinned_snapshots_are_named_once` flags
  `research/lib/topsharexc1_step1.py:47`, a dated path to a pinned source. It came with #532
  (top-share-xc-1, 215284d3, merged 08:08 UTC). The test has not changed since 2026-12-08, so the
  PR went in without passing the full suite against main.
- 3fcb3e16: the same test also flags `research/lib/turnoverxc1_step1.py:27`, which came with #523
  (turnover-xc-1, 5b845f59, 08:11 UTC). #502 (private-publish-4, a runner change) merged on top of
  this red main at 08:25 UTC. Its CI run was still in progress when this was written.
- Two merged commits are untested as of this record: 215284d3 (#532) and 5b845f59 (#523). They
  carry this failure, and main has been red since 08:08 UTC. A separate worktree, `fix-cache-pins`,
  had uncommitted edits to exactly these two files. This lane left that work alone and did not
  fix the failure itself.
- Durations: the five slowest tests are all in `tests/test_audit_data.py` (236, 168, 157, 131 and
  76 s; together about 13 of the 17.6 minutes on e6af11a3). Next come `test_audit_ledger.py`
  (44 and 23 s) and `test_audit_stats.py` (25 and 21 s). Everything else is under 13 s each.

## Follow-ups (not done here)

- WIDER: pytest takes 26 minutes on CI and grows about 1-2 minutes a day. About 13 minutes of it
  is five tests in `tests/test_audit_data.py` (section 5). Speeding those up, or running them in
  a parallel job, would bring the run back near 10 minutes. Another route is pytest with 2-4
  workers on the 4-core hosted runner (`pytest-xdist`; locally the CPU cap still holds).
- DEEPER: nothing tests a PR against the current main. Two options for the lead: (a) GitHub's
  merge queue, or "require branches to be up to date" with a pytest job on pull requests (both are
  admin settings, so they go to the owner's list); (b) a lane rule to `git merge origin/main` and
  re-run the full suite right before marking a PR ready. Most briefs already require this, but
  #471/#476 show it can be missed when merges land minutes apart.
- The stuck queued run 47899662146 can be cancelled by anyone with write access
  (`gh run cancel 47899662146`). It was left alone here, under the no-dispatch/no-re-run rule.
