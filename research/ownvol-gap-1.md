# ownvol-gap-1: research own-vol against the replay of the live `own_vol_70` module

Research lane `ownvol-gap-1` (DEEPER, diagnostic), 2026-12-07. Branch `ownvol-gap-1` from `main`
(71b2d48), PR #357. Card [`cards/ownvol-gap-1.md`](cards/ownvol-gap-1.md) pushed (39fffc0, 11:46
UTC) before any number; script [`lib/ownvolgap1.py`](lib/ownvolgap1.py) committed (13ae277)
before its one logged run (11:50-11:57 UTC). Before that commit one plumbing run with `DRY=1`
(last 200 days, nothing logged) checked that the script finishes; its output went to
`/dev/null` and its result file was deleted unread. Data: the research train cache of the six
(Yahoo-derived bar files copied unchanged from an older lane worktree, 33 MB, git-ignored; no
new request to any host). No file in `src/grimstrade/strategies/` or the runner was changed.
Numbers: [`results/ownvol-gap-1.json`](results/ownvol-gap-1.json).

## In plain words

**The live module implements the researched rule. The gap is a replay artifact: on any date
before 2025-11 the live module holds `tsmom12` at a fixed 70%, so hedge-books-1's
`book/own_vol_70` measured a fixed-70% `tsmom12`, not own-vol.** Its daily returns equal those of
a fixed 70% sleeve to the last digit (largest daily difference 0.0). Fed the inputs it would
use once warmed up, the live code gives 1.205-1.212 and 14.9-15.1%, the research form 1.204 and
15.1%. **But the same fixed-70% state is what the live paper book runs today**: the paper
trail's reasons read "share 70% (no sigma yet)", and by `docs/DECISIONS.md` (2026-11-24) it stays
there until the book's own 52-week sigma exists, about 2027-01. Until then the live book is
the 1.05 / 27.7% book on history, not the 1.20 / 15.1% one that was tested.

## Why (code)

`src/grimstrade/strategies/own_vol.py`, `plan()`:

- line 162: `seen = [s for m, s in prior if m <= upto]`: `PRIOR` (research sigmas 1995-03..
  2025-10) feeds only the k solve.
- line 164: the month's own sigma comes only from months *after* the prior's last month
  (`last_prior < m <= upto`).
- line 179: with no such month the function returns `target` ("no sigma yet").

So for every decision dated up to 2025-10 the share is 0.70, whatever the sigma. Live, the
months after 2025-10 get a sigma only once 52 complete weeks of the book's own `tsmom12` lie in
the stored bars (`Sleeve.sigma`, lines 129-130: None while `mon0 < self.start`), and the stored
bars begin 2024-12. This is the documented start-window assumption, not a coding error: the
prior was added so the 24-sigma warm-up would not hold the book at 70% until about 2029, and it
does that, but the month's own sigma still has to come from the live store.

## Decomposition (six assets, 1994-02-01..2025-10-31, protocol costs, cash 0)

Engines: L = the strategy called once a day at 22:30 UTC on the bars closed by then
(`lagcost1.scheduled`, as hedge-books-1); R = the research harness (`common.weekly` plus
combo-3's monthly `overlay`). All rows logged as `robustness` of idea `ownvol-gap-1` (10 rows;
`research-tsmom12` is a `log=False` re-score of hedge-books-1's logged `book/tsmom12`).

| # | Configuration | Engine | Sharpe | Worst loss | Growth/yr | Mean share | Corr with 8 |
|---|---|---|---:|---:|---:|---:|---:|
| 1 | `live-replay`: `LIVE["own_vol_70"]` as the runner calls it (hedge-books-1) | L | 1.053 | 27.7% | 12.7% | 0.700 | 0.905 |
| 2 | `fixed70`: the module's own sleeve at a fixed 70% | L | 1.053 | 27.7% | 12.7% | 0.700 | 0.905 |
| 3 | `research-engine-fixed70` | R | 1.053 | 27.7% | 12.7% | 0.700 | 0.905 |
| 4 | `live-prioraware`: the module's `plan`, month's sigma from `PRIOR` | L | 1.205 | 15.1% | 10.8% | 0.660 | 1.000 |
| 5 | `live-noprior`: the module with `prior=()` (own sigmas, own expanding k) | L | 1.212 | 14.9% | 10.9% | 0.660 | 1.000 |
| 6 | `live-engine-research-shares`: research shares, live engine | L | 1.204 | 15.1% | 10.8% | 0.660 | 1.000 |
| 7 | `research-engine-noprior-shares` / `-prioraware-shares` | R | 1.212 / 1.205 | 14.9 / 15.1% | 10.9 / 10.8% | 0.660 | 1.000 |
| 8 | `research-ov`: combo-3's `ov-tsmom12` on this window | R | 1.204 | 15.1% | 10.8% | 0.660 | 1.000 |
| - | `tsmom12` at full size (L sleeve / R) | L / R | 1.052 / 1.052 | 37.0% | 17.9% | 1.00 | 0.905 |
| - | combo-3's own figure re-scored (gym default costs, to 2025-11-09) | R | 1.192 | 15.1% | 10.7% | - | - |

Checks: rows 1 and 2 have identical daily returns (largest difference 0.0), and the live
replay's monthly share table is 0.70 in all 381 months. Each share table was rebuilt from one
full-window sleeve and checked against the daily decisions: no mismatch for 1 and 2; 65 of
10,417 days for the varying tables, all of them decisions on a weekend or holiday 1st (to
2012-01-01, before coins entered) whose latest close still lies in the previous month, so the
month's new share starts on the next trading day. Both engines date months this way
(`View.today`); rows 6 and 8 agree to 0.0000.

### Attribution of the gap (1.053 / 27.7% -> 1.192 / 15.1%)

| Step | Sharpe | Worst loss | Source |
|---|---:|---:|---|
| Replay artifact: share stuck at the target, `plan()` lines 162-179 (1 -> 4) | +0.152 | -12.6 pt | the whole gap |
| Engine (live daily Friday rule vs research weekly harness; 6 vs 8, 5 vs 7, 2 vs 3) | 0.000 | 0.0 pt | none |
| Sigma input: live uncosted close-to-close vs research costed gym returns (5 vs 8) | +0.008 | -0.2 pt | shares differ by 0.27 pt on average, at most 2.2 pt, never > 5 pt |
| k source: `PRIOR` (risk-menu-3's sleeve over bills) vs own sigmas (4 vs 5) | -0.007 | +0.2 pt | shares differ by 0.27 pt on average |
| Window and costs: to 2025-10-31 at protocol costs vs combo-3's to 2025-11-09 at gym costs | -0.012 | 0.0 pt | `tsmom12` moves by the same (1.052 vs 1.045) |

Candidate causes from the card that do not contribute: k fitted in sample (both forms use the
expanding k; no rule C anywhere), sigma window and definition (both 52 Monday-Sunday weekly
sums, sample std, x sqrt 52; flat days count as 0 in both), warm-up (24 sigmas, sigma unknown
until 52 weeks after the first invested Friday, in both), rebalancing and the 1% band (the
same `gym.simulate`), the asset set and data (the same cache), look-ahead (both use only
returns dated before the month's 1st; rows 6 and 8 identical).

## Verdict (by the card)

**"The gap is a replay artifact."** H1 holds (rows 1 and 2 equal to 0.0) and the module's own
logic with its inputs present lands within 0.008 Sharpe and 0.2 points of worst loss of the
research form (rows 4 and 5 against 8). **The live module matches the researched rule.** The
card's other outcome ("does not implement the researched rule") is not met: the only
difference beyond the documented small ones is when the rule can start.

## What this means for the owner (report, no code change)

1. **The live paper book is not running own-vol yet, and will not until about 2027-01.** Until
   then `own_vol_70` is `tsmom12` at 70%, the book that on 1994-2025 has Sharpe 1.05 and worst
   loss 27.7%, the same Sharpe as `tsmom12` itself. Its forward record (the scoreboard, from
   2026-11-25, the book's first decision) up to 2026-12 is a record of the fixed-70% book, and
   so is the paper-trail's hindsight backtest of `own_vol_70` on the stored bars (from 2024-12);
   both should be read that way. This was written down
   (DECISIONS 2026-11-24, "Until 2027-01 the book holds `tsmom12` at 70%"), but the C2 choice was
   made on the research form's numbers (1.20 / 15%).
2. Options, for the owner to choose (none done here): (a) keep it, and label the book's
   record to 2026-12 (its first five weeks) "fixed 70%, own-vol not yet active"; (b) bridge the gap: give
   the month's sigma for 2025-11 onward from the same research sleeve that made `PRIOR`
   (extending it month by month needs the research price cache, which can no longer be
   refreshed from Yahoo), or from the stored bars with a shorter window until 52 weeks exist
   (a rule change: needs its own card and tests); (c) count this book's forward Sharpe only
   from the first month its share is not "no sigma yet".
3. **hedge-books-1's pair and its 16-book mix held a fixed-70% `tsmom12`, not own-vol.** Its
   `hedge-pair` finding ("a scale dial", Hedge stays at 50/50) is literally true of that pair;
   the verdicts (kill) are unlikely to move, since own-vol is one book of 16 and the pair was
   killed against `tsmom12` at the bar, but the record's `own_vol_70` row should be read as
   "fixed 70%". No other row in `tries.md` replays the live module (`lagcost1`, `reconcile1`
   can, but have no `own_vol_70` row); every other own-vol figure in the records comes from a
   research rebuild and is not affected.
4. Any future research replay of `LIVE["own_vol_70"]` before 2025-11 measures the fixed-70%
   book. A replay that wants the rule should take the share from `plan()` with the month's
   sigma supplied (this lane's `prioraware_share`) or call `own_vol(TARGET, ())`.

## Follow-ups

1. (Owner decision) Item 2 above: keep the fixed-70% start, bridge it, or relabel the forward
   record.
2. (Engineering, cheap) A comment or test in `own_vol.py` that states the replay behaviour
   (`plan()` returns the target for every month inside `PRIOR`), so a later replay does not
   mistake it for the rule. Not done here: the brief forbids edits to the strategies.
3. (DEEPER, low priority) hedge-books-1 re-run with the research-form own-vol as book 12; the
   verdicts are not expected to change.
