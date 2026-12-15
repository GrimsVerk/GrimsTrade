# hook-replay-1: recorded numbers since 2026-12-08 22:00 UTC, replayed under the open-audit hook

Lane hook-replay-1, 2026-12-09 (REVIEW, custody). Card [`cards/hook-replay-1.md`](cards/hook-replay-1.md),
pushed before any replay (101e1396). Runner and comparison: `research/lib/hookreplay1.py`. No
research code changed, no new statistic, no gate, **counts unchanged**. One process at a time,
`GRIMSTRADE_P8_REPRODUCE` unset except where section 3 says. Hook: `main`'s `p8audit.py` (P8 paths;
#558, the widened hook for P0 and P2, is not merged and was not used). No network.

## 1. Result in short

- **The open-audit hook refused one open, in one item: h8-cell-1 (#454).** `h8cell1.py`'s main
  lists and reads private dataset P8's H.8 vintage folder (`(root / w.P8V).glob("*.csv")`, then
  `read_text`, `research/lib/h8cell1.py` lines 350-351) without `snaps.p8_guard`; with the flag
  unset the hook stopped it (exit 3). Its record's P8 comparison numbers (section 2 of
  `research/h8-cell-1.md`) were therefore not replayed. Item stopped, code not touched: a custody
  finding for the CoS (section 4, item 0).
- In every other run the hook refused nothing (0 refusals). Each P8 read attempted with the flag
  unset was stopped one step earlier, by the reader's own `snaps.p8_guard` (a
  `P8QuarantineError` in the script), as designed.
- **Every number that could be re-run without the flag reproduced exactly.** All 14 Tier A items
  and 15 Tier B items pass on what they can run (4 more Tier B step-1 scripts ran clean but print
  only to the screen and were spot-checked): results files byte-identical to `main`'s or different only in the
  run time stamp in the title line; every re-captured gate-power fit equal bit for bit (t gap 0).
- **Some things cannot be replayed without the flag** (the reader's guard stops them; listed for
  the lead, section 4): tally-r114's `checkx` and `report` and the tally-7 / 8 / 9 reports (they
  read W50's P8-built draws); p8-resource-2's check; 12 of the
  65 kept gate-power-2 rows (W33, W56, W58, W59, W74, W91, W95, W98-W101, W108); and the P8 sides
  of gate-power-cure-1 and bond-resource-1 (re-run with the flag the record names; both reproduce).
- **One custody question for the CoS (not a hook refusal):** W59's kept gate-power-2 row comes from
  a capture of `wide34`, whose run opens raw P8 copies before its first fit; gate-power-custody's
  audit list (#550) does not name W59. Section 4, item 2.

## 2. Tier A (the brief's list)

| # | Record | Command under the hook | Refusals | Reproduced | Gap |
|---|---|---|---:|---|---|
| A1 | gate-power-2 | re-capture of all 98 stored captures (`gatepower2_capture.run`, output to the lane's folder) | 0 | 70 stored captures hold fit calls: 48 re-capture with every call equal (8,309 calls; t gap 0); 3 are equal up to where their run reaches a P8 read (parkedgates1 50 of 140 calls, strike1 129 of 130, wide33b 87 of 93); 19 stop at the reader's P8 guard before any fit. The other 28 hold no fit call (own statistics, early stops) and still hold none | 0 |
| A1b | gate-power-2 | `gatepower2.check` on the re-captures | 0 | 53 of the 65 kept rows (held, withdrawn and P8-slip-3 rows excluded as `gpcustody_recompute` does): t, N, T, M, lags, K and N_eff equal to the stored check; 12 not re-run (section 4) | 0 |
| A2 | gate-power-3 | re-capture of all 18 stored captures | 0 | yes, 17 of 18 (3,732 calls; t gap 0); `wide22_r36` (R36, withdrawn) stops at the P8 guard | 0 |
| A2b | gate-power-3 | `gatepower3.check` on the re-captures | 0 | 19 of 19 kept rows equal | 0 |
| A3 | tally-11-open | `tally11open.py check`, `trace`, `checkE`, `report` | 0 | yes: `tally-11-open.json` byte-identical, `.md` differs only in the title's run time; `-check.md`: the check part identical, the trace and check E tables (appended to that file by the lane) re-printed line for line by `trace` and `checkE` (23 of 23 and 70 of 71 lines; the missing line is a sentence without a number) | non-numeric |
| A4 | tally-r114 | `tallyr114.py check` | 0 | yes (check part of `tally-r114-check.md` identical) | 0 |
| A4b | tally-r114 | `tallyr114.py checkx`, `report` | 0 | **not re-runnable unflagged**: both stop at `p8_guard` on W50 (raw P8 copies / W50-built draws) | stop |
| A5 | tally-calendar-adapters | `tallycaladapt.py check`, `report` | 0 | yes: check file identical, results `.json` identical, `.md` differs only in the run time | non-numeric |
| A6 | invest-rate-xc-1 (W125) | `investratexc1.py run` | 0 | yes, results file byte-identical (DK t -1.31, rank 5 of 41) | 0 |
| A7 | policy-rate-xc-1 (W126) | `policyratexc1.py` | 0 | yes, only the run time differs (DK t -2.07) | non-numeric |
| A8 | turnover-xc-2 (W127) | `turnoverxc2.py run` | 0 | yes, only the run time differs (DK t -1.40) | non-numeric |
| A9 | top-share-xc-2 (W128) | `topsharexc2.py` | 0 | yes, byte-identical (DK t +0.19) | 0 |
| A10 | partisan-xc-1 (W121) | `partisanxc1.py` | 0 | yes, only the run time differs (DK t +0.52) | non-numeric |
| A11 | news-pessimism-rep-1 (R123) | `newspessrep1.py` (`GRIMSTRADE_DATA` = cache root) | 0 | yes, byte-identical (Newey-West t +0.07, rank 24 of 41) | 0 |
| A12 | bis-vintage-1 | `bisvintage.py verify`; `compare 2026-12-09` | 0 | yes: snapshot 2026-12-09 verifies (every hash); 0 differing values against the earlier copies, as recorded | 0 |
| A13 | gate-power-cure-1 | `gpcure1.py --aggregates` | 0 | yes: 65 / 46.3% / 30.7 and 84 / 41.5% / 38.6, before = after (record section 4) | 0 |
| A13b | gate-power-cure-1 | `gpcure1.py` (P8 side), unset then `W82` | 0 | unset: stops at `p8_guard` (by design, the record names the flag); with `W82`: `results/gate-power-cure-1.json` byte-identical (P8 re-run t 0.4254, 176 rows; open copy 0.5146, 105 rows; not reproduced, as recorded) | 0 |
| A14 | bond-resource-1 | `bondres1_check.py` (sets the flag per gate itself) | 0 | yes, `results/bond-resource-1.md` byte-identical (W63 -0.697463387871, W66 -1.592055148678, W74 +0.543913475919, W76 +2.674230902731, W78 as recorded; W70 / R76 blocked by the quarantined Tier 1 files, as recorded) | 0 |

Tier B: section 5.

## 3. How the items were run

- Every item: `uv run python -I research/lib/hookreplay1.py run <item> -- <script> [args]`, which
  runs `p8audit.py <script>` with the flag removed from the environment (one thread), saves stdout,
  stderr and `git diff` of `research/results/` under `<cache root>/hook-replay-1/logs/`, and
  restores the results files from git. The run list is `<cache root>/hook-replay-1/runs.jsonl`.
- Re-captures: `hookreplay1.py capture gp2|gp3` runs each stored capture's module and argv again
  under the hook, writes the new capture to `<cache root>/hook-replay-1/gp2|gp3/capture/` (the
  stored ones are not touched) and compares every call (x, y, period, lags, dose column, b, t).
  `hookreplay1.py check gp2|gp3` runs the lanes' own `check` on the re-captures and compares the
  per-row result with the stored `check.json`. `gatepower2.check` stops at the first P8-built gate
  when the flag is unset (`load` calls `p8_guard` by gate name); the lane's wrapper turns that
  refusal into the row's "not re-run" reason instead of stopping the whole check (research code
  untouched).
- Lane set-up needed for the old gate modules (gitignored, never committed): `research/macro.local.json`
  (cache root), the `[p0]` section of `local.toml`, and a link to an older lane's `research/data/`.
  Without them 28 + 20 modules fail on a missing config before reading anything.
- The P8 flag was set only in A13b (`W82`, as its record says); A14 sets it per gate itself.
- Slip: in A3 the cache JSONs rewritten by `check`, `trace` and `checkE` were copied before each
  command, not once before the first, so the pre-replay copies of `check-ok.json`, `trace.json`
  and `check-E-open.json` are the replay's own (all recomputable; the comparison rests on the
  results files and stdout). Fixed for later items. The first runs also missed rewritten results
  files (this machine's git prints `i/`/`w/` diff prefixes); the comparison above was redone from
  `git diff` before restoring, and the runner now lists changed files by name.

## 4. For the lead (custody; no research code touched)

0. **Hook refusal, h8-cell-1** (`research/lib/h8cell1.py`, `main`, lines 350-351): the P8 vintage
   folder is listed and its files read with no `p8_guard` call. Under the CoS ruling of
   2026-12-09 08:55 those reads are allowed only to re-run W100 and check its recorded number,
   with the flag set; the reader should refuse them otherwise. Its open-route numbers (the
   archive's cell 2 b +5.1275, t +2.02, n 74; cell 2c) come from the same run, so they were not
   replayed either. Lead's call: a small guard fix in a later lane (add `p8_guard` with gate W100
   on that read; then replay with and without the flag), or a CoS ruling that the comparison is a
   W100 reproduction.
1. **Not replayable with the flag unset, by the readers' own guard** (expected under p8-slip-2 /
   p8-exit-1; a reproduction needs the flag naming the gate):
   - tally-r114 `checkx` and `report` (W50). Its record's family readings (tally-8 / tally-9 move
     by exactly 0) therefore rest on W50 draws; tally-11-open (#545) re-tallied without W50, and
     tally-calendar-adapters withheld its family readings for the same reason.
   - gate-power-2 kept rows W56, W58, W74, W91, W95, W98, W99, W100, W101, W108 (named as
     P8-built in `snaps`, refused by `gatepower2.load` before its capture is read), W33
     (`parkedgates1` reaches a P8 read before W33's fit; #550 lists W33 "untouched") and W59.
     #550 rebuilt W95 and W98-W101 alone with every P8 open blocked; this lane did not repeat that.
2. **W59** (wide-34, kept in gate-power-2's aggregates and in all 84 kept rows): the stored capture
   of `wide34` exists, but re-running `wide34` stops at `p8_guard` on raw P8 copies before its first
   fit, and #550's audit list of 32 rows does not include W59 (tally-11-open rebuilt W59's tally
   draws on open inputs; the gate-power row was not rebuilt). Whether W59's power row is P8-built is
   a question for the CoS / a gate-power-custody follow-up; nothing here changes it.
3. tally-r114's `check` rewrites `results/tally-r114-check.md` without the `checkx` part, and
   tally-11-open's `check` rewrites its check file without the trace and check E parts: re-running
   a lane's documented commands in order does not rebuild the committed file. Harmless for the
   numbers; worth a note in those records.

## 5. Tier B (other records since the cut-off)

| # | Record | Command under the hook | Refusals | Reproduced | Gap |
|---|---|---|---:|---|---|
| B1-B3 | tally-7, tally-8, tally-9 | `tally7.py report`, `tally8.py report`, `tally9.py report` | 0 | **not re-runnable unflagged**: each stops at `p8_guard` on W50-built draws (their family readings include W50; tally-11-open re-tallied without it) | stop |
| B4 | turnover-xc-1 step 1 | `turnoverxc1_step1.py` | 0 | ran clean; stdout only, numbers spot-checked (record prose mixes this run with literature values and arithmetic; not compared digit by digit) | spot check |
| B5 | top-share-xc-1 step 1 | `topsharexc1_step1.py` | 0 | yes: all 48 numeric lines equal `results/top-share-xc-1-step1.md` | 0 |
| B6 | top-share-xc-2 step A | `topsharexc2_stepa.py` | 0 | yes: 22 of 22 lines equal `results/top-share-xc-2-stepa.md` | 0 |
| B7 | policy-rate-xc-1 step 1 | `policyratexc1_step1.py` | 0 | yes: 27 of 27 lines equal `results/policy-rate-xc-1-step1.md` | 0 |
| B8 | per-market-ir-1 | - | - | not replayable: its code and results were withdrawn by p8-slip-2 (a94a5118); nothing left on `main` to replay | - |
| B9 | demography-xc-1 | `demographyxc1_step1.py` | 0 | ran clean; stdout only, spot-checked | spot check |
| B10 | trilemma-shock-xc-1 | `trilemmashock1_step1.py` | 0 | ran clean; stdout only, spot-checked | spot check |
| B11 | turnover-us-long-1 | `turnoverusl1_step1.py` | 0 | ran clean; stdout only, spot-checked | spot check |
| B12 | news-pessimism-day-1 (W123) | `newspess1.py` | 0 | yes: results file byte-identical (stdout equals it) | 0 |
| B13 | beige-book-tone-1 (W124) | `beigebook1.py real` | 0 | yes, byte-identical (t +0.42, n 334, rank 13 of 41) | 0 |
| B14 | fed-record-tone-1 (W120) | `fedrecord1.py real` | 0 | yes, byte-identical | 0 |
| B15 | tankan-xc-1 | `tankanxc1.py` | 0 | yes, byte-identical | 0 |
| B16 | sentiment-eu-rep-1 | `sentimenteurep1.py` | 0 | yes, results files unchanged; 70 of 70 numeric lines in the record's results | 0 |
| B17 | sentiment-joint-null-1 | `sentimentjoint1.py 1` (one worker; reads its stored draws) | 0 | yes, results file unchanged; 31 of 31 lines | 0 |
| B18 | sentiment-eu-vintage-1 | `sentimentvint1.py` | 0 | yes, results file unchanged; 75 of 75 lines | 0 |
| B19 | ec-industry-rep-1 | `ecindustryrep1.py` | 0 | yes, results files unchanged; 97 of 97 lines | 0 |
| B20 | h8-cell-1 | `h8cell1.py` | **1** | **STOPPED: hook refusal** (section 4, item 0) | stop |
| B21 | p8-resource-2 | `p8resource2_check.py` | 0 | not re-runnable unflagged: stops at `p8_guard` (it re-runs P8 gates by design; the card allowed the flag only for A13 / A14) | stop |
| B22 | gate-power-custody-2 | `gpcustody_recompute.py` | 0 | yes: stdout equals `results/gate-power-custody.json` | 0 |
| B23 | ledger-consistency | `ledgerconsistency1.py` | 0 | yes: recount 150 mechanisms / 30 tested / 132 gates / 10 kill-only, difference to the stated counts 0 | 0 |

## 6. Files

- `research/cards/hook-replay-1.md` (card), `research/lib/hookreplay1.py` (runner, capture
  comparison, check on re-captures), this record. Logs, re-captures and the run list stay in the
  cache (`<cache root>/hook-replay-1/`), never committed.

## Note added 2026-12-09 (p8-gap-3, lead's review of #572)

Three corrections; no number in this record moves (details in `research/p8-gap-3.md` section 7):
1. B20 / section 4 item 0: the h8-cell-1 refusal exited **1** (the hook's `P8AuditError` was not
   caught, so the script failed), not 3; one refusal, as the run log shows. The read is now
   guarded (W100) by p8-gap-3.
2. A3: the tally-11-open replay also rewrote `doses-pair.json` and `manifest-read.jsonl` in its
   cache folder (deterministic); the three files named in section 3 are byte-identical to the
   #545 reviewer's pre-replay copies.
3. A1: of the 28 stored gate-power-2 captures with no fit call, `wide10_mint`, `wide8_catclaims`
   and `wide8_geomag` failed on missing lane data files, and `parcarry1`, `wide47` and
   `zccurve1gate` now stop at `p8_guard`; none has fit calls.
Also: W33's stop at call 50 (section 4 item 1) was a labels-3 key mismatch in
`parkedgates1._read`, fixed by p8-gap-3; W33's as-run capture read no P8 file. W59 (item 2) is
untouched and its cached draws are refused (p8-gap-3).
