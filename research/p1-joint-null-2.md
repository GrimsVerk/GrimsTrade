# p1-joint-null-2: does the timing on the stale-filtered P1 equity index survive drawing groups jointly?

Lane `p1-joint-null-2` (briefed as `p1-joint-null-1`, the name of #456), 2026-12-15 (UTC), PR
#599. Research only: fake money, data already in the local cache (no download), no change to the
gym, the daily runner, the scoreboard, the workflows or the live strategies. DEEPER follow-up of
p1-stale-ownvol-1 (#571), listed in lead 3's hand-over. Card:
[`cards/p1-joint-null-2.md`](cards/p1-joint-null-2.md) (commit adfd7ca2, pushed before any number
of this lane). Code and rule tests: commit 9804d865, before the logged run. Tables:
[`results/p1-joint-null-2.md`](results/p1-joint-null-2.md). Code: `lib/p1jointnull2.py` (reuses
`p1jointnull1`, `p1staleownvol1`, `p1bonds1`, `p1stocks1`, `insure1709` unchanged), tests
`tests/test_p1jointnull2.py`. World statistics (our own numbers, not data) cached under the cache
root, `p1-joint-null-2/worlds.json` (1.0 MB, sha256 in `MANIFEST.sha256` beside it). Every run
under the open-audit hook (`p8audit.py`), 0 refusals; 3 worker processes.

**Data: private dataset P1**, "London equities 1869-1926 (private dataset P1)": not named here;
file paths from the private registry; raw rows never printed, committed or redistributed; only
statistics leave the cache.

## The answer

**The filtered index's timing survives #456's joint nulls, but the card's validity check fails,
so no wording changes.** Final verdict unchanged: "Holds, timing beyond autocorrelation" (#571's).

- **Robust index (both ends traded), d 20%, deciding:** 44 falls in 13 linked clusters,
  G +0.277, **p_J 0.001** (JAR1 0.000 / JBB 0.001); G_cl +0.269, **p_J_cl 0.001** (0.000 /
  0.001); p_boot_cl 0.000. The joint verdict by p1-stocks-1's rule is "Holds, timing beyond
  autocorrelation"; the weaker of it and the record's is the same. By the p rule alone the wording
  outcome would be (A).
- **Validity check failed (card: then no wording changes).** JBB worlds do not cluster more than
  the record's BB worlds on this index: median falls a linked cluster 3.40 (JBB) against 3.63
  (BB); JAR1 3.77 against AR1 4.45; observed 3.38. Unlike the unfiltered index in #456 (observed
  2.70, BB 1.83), the per-segment worlds here already put as many falls in a cluster as the real
  data, so the joint nulls have nothing to add on that measure. The one clustering feature no
  null reproduces is the size of the largest cluster: observed 0.34 of the falls, 0.24-0.28 in
  every null (joint or not). Same-month co-movement therefore does not explain the timing, but
  the check is not the test it was meant to be, and the card's rule leaves the SUMMARY line as
  it is.
- **Plumbing:** the record's AR1 and BB worlds (seeds 0 / 1), drawn through the same code,
  reproduce #571 exactly (G +0.277, G_cl +0.269, p G 0.000 / 0.000, p G_cl 0.001 / 0.001,
  p_boot_cl 0.000).

| Run | Falls / clusters | G | p_J G (JAR1 / JBB) | G_cl | p_J G_cl (JAR1 / JBB) | p_boot_cl |
|---|---|---:|---|---:|---|---:|
| **robust, d 20% (deciding)** | 44 / 13 | +0.277 | **0.001** (0.000 / 0.001) | +0.269 | **0.001** (0.000 / 0.001) | 0.000 |
| robust, d 25% (description) | 30 / 9 | +0.289 | 0.006 (0.002 / 0.006) | +0.270 | 0.010 (0.006 / 0.010) | 0.000 |
| base-A4z (unfiltered), d 20% (description) | 34 / 9 | +0.278 | 0.002 (0.001 / 0.002) | +0.225 | 0.012 (0.008 / 0.012) | 0.002 |

(1,000 worlds per null. p_J = the larger of JAR1 and JBB. JBB drew 80% of segment-months jointly,
81% on base-A4z; #456: 81% on the unfiltered stocks pool.)

| Null (robust, d 20%) | Median G_cl (5-95%) | Median falls / clusters | Falls a cluster | Largest-cluster share |
|---|---|---|---:|---:|
| Observed | +0.269 | 44 / 13 | 3.38 | 0.34 |
| AR1, per segment (record) | +0.066 (-0.048 to +0.162) | 51 / 11 | 4.45 | 0.28 |
| BB, per segment (record) | +0.073 (-0.043 to +0.176) | 41 / 11 | 3.63 | 0.27 |
| JAR1, joint | +0.047 (-0.056 to +0.143) | 50 / 13 | 3.77 | 0.24 |
| JBB, joint | +0.061 (-0.065 to +0.169) | 40 / 12 | 3.40 | 0.26 |

## Reading

- **Why the joint nulls change nothing here.** The joint worlds' G and G_cl distributions are
  about the same as the per-segment worlds' (G_cl medians +0.047 / +0.061 against +0.066 /
  +0.073; 95th percentiles +0.143 / +0.169 against +0.162 / +0.176), as #456 found on the
  unfiltered index. The observed G_cl +0.269 lies above the 95th percentile of every null.
- **Description rows.** At d 25% on the filtered index (#571's post hoc rung) the joint p stay
  below 0.05 (0.006 / 0.010), so the card's added fragility clause does not apply. The unfiltered
  index at d 20% gives 0.002 / 0.012 against #456's check 6a 0.002 / 0.013, the same index and
  rung on `p1stocks1`'s own levels: the A4z fill moves the joint G_cl p by 0.001, a second
  plumbing check that passes as description (#571 found the same for the record's nulls).
- **What this does not touch.** #571's fragility is about the real data's cluster layout: the
  filter splits the same fall windows into more, shorter clusters (13 against 9 or 10), and the
  timing reading rests on that layout as much as on the rule's behaviour in a fall. A null world,
  joint or not, measures the observed G_cl against chance; it cannot say whether 13 clusters or
  9 is the right way to count the real episodes. The SUMMARY's "fragile, threshold- and
  construction-dependent" stands as written.

## How sure

- **Card before numbers; one configuration, run once.** The card (adfd7ca2) fixed the index
  (#571's, d 20% asserted from the ladder), the nulls and seeds (#456's), the rules, the validity
  check and its consequence, and the description rows. Before the logged run one timing run of
  2 worlds per null (code path and run time only; nothing printed, nothing kept).
- **One reporting change after the run, no number changed.** The first version of the code
  printed the validity check as True/False but its verdict line and `tries.md` row named the
  wording outcome by the p rule only ("(A)") without the card's consequence of a failed check.
  The code now states it ("validity check failed: no wording change"); the report was
  re-rendered from the cached worlds (same numbers) and a `note` row appended that says the
  15:17 row's (A) is the p rule only and that by the card no wording changes.
- **Limits carried over from #456.** 3-month joint blocks and same-month correlation keep the
  co-movement of single months, not of multi-month slides; about a fifth of segment-months are
  wrapped, not joint; JAR1 is Gaussian. P1 equities have now been scored about 16 ways (#571's
  tally) plus these re-scorings: one data set, not independent evidence.

## SUMMARY wording (for the summary lane)

**No change.** The card's (A) addition ("also with groups drawn jointly") is withheld because the
validity check failed.

## Rows and counts

`tries.md` (idea `p1-joint-null-2`): one `note` row for the joint reading (15:17 UTC) and one
appended `note` row on its wording clause (validity check failed). Null worlds are re-scorings:
no rows. Not a re-test (no dead mechanism re-tested in a gate) and not a gate; R1 does not bind
(no gate id, no power guard). **Counts unchanged:** 150 mechanisms / 30 tested by a strategy /
132 gates / ten kill-only passes (`ledgerconsistency1.py` at branch start), bar 0.10 / 150 =
0.000667.

## Follow-ups

- None new. #571's own DEEPER items keep their order: the stale filter on the sovereign and
  corporate bond pools; a smoothness-free timing test (signal skipping the latest month) on the
  robust index, carded first. #456's crisis-calendar null (keeps the observed multi-month
  episodes, with a trend-absorption control) remains the only null that could reproduce the
  largest cluster; still not queued.

## Tests

`tests/test_p1jointnull2.py` (3 tests, no data): the final verdict is the weaker of record and
joint and ignores the "(not exposure only)" tail; wording outcomes and joint verdicts follow the
card's thresholds; the plumbing check needs every recorded value.
