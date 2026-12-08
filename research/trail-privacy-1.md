# trail-privacy-1: one-off privacy migration of the research record (2026-12-08)

Engineering change to the live daily runner, done by the agents under the owner's 2026-12-07 rule and
the CoS ruling of 2026-12-08 17:40 UTC. No strategy or gate tested, no try row, counts unchanged.
Decision: `docs/DECISIONS.md` (2026-12-08, "one sanctioned non-append on `paper-trail`").

## What

8 keys in `ledger/research_tries.jsonl` on `paper-trail` are replaced by opaque ids (owner privacy
rule). Main's tree was cleaned earlier; the record branch's current tree is cleaned the same way
now. Its history is left as it is. Nothing else on the branch changes.

- **Rule (public, computable):** a recorded research variant that matches the generic link-host
  pattern `ledger.VIDEO_LINK` becomes `src-` + the first 12 hex digits of the SHA-256 of the
  variant as recorded (UTF-8). Only the variant's JSON string changes; idea, Sharpe, time and
  every other line keep every byte.
- **Why not main's ids:** main keeps these tries under cleaned keys of its own, numbered from a
  private list, so the public code cannot compute them. Reusing them would also merge each old key
  into main's (N would fall by 8). The sha ids keep each try a distinct key.
- **The map** old key -> id is private (chief-of-staff, `private/grimstrade/`), not in this repo.

## How it is delivered (only the runner writes `paper-trail`)

1. `run_daily.run` calls `privacy_migration` right after `check_record`, before anything else is
   written. It rewrites the 8 variants (`ledger.migrate_research_floor`) and appends one line to
   `ledger/corrections.jsonl`: `kind` `privacy-ids`, time, file, count 8, the rule, the code
   commit (`GITHUB_SHA`); the record commit is the daily-run commit that adds that line. The run's
   log says `research tries: 8 keys replaced by opaque ids (privacy migration)`.
2. The run commits and pushes as on every day. No person pushes `paper-trail`, no force-push.
3. Idempotent: an id holds no link, so the next run finds 0 to replace and writes nothing.
4. `ledger.check_append_only` accepts, for `ledger/research_tries.jsonl` only, a child that starts
   with exactly that redaction of its parent (computed from the parent's bytes). Every other change
   is still refused (tests: a wrong id, a plain variant hidden, another field changed on a migrated
   line, a dropped line; the same redaction in another record file).
5. Research rows read from branches are keyed by the same id (`_visible_research`), and so are
   recorded rows (`_recorded_research`): a branch that still shows an old text adds no second key,
   and the runner never writes the old text back.

**Rollback caveat.** Once a run has applied it, the record holds a commit that only this code
accepts: code without the `check_append_only` exception refuses the record (checked: main's code
on the migrated copy says "earlier lines were changed or removed"). A revert of this PR after
that run must keep the exception (`REDACTED`, `opaque_floor`, `grew`).

No admin action is needed.

## Before and after (scratch copy, never pushed)

Scratch clone of `paper-trail` at tip "Daily run 2026-12-08T07:50Z" (afa9f9a2); research refs from a
frozen snapshot of all 388 remote refs; every run inside `unshare -rn` (no network); fixed clocks.

| Count | Before (main code) | Before (this branch) | After migration (this branch) | After (main code) |
|---|---|---|---|---|
| Research tries N (record + branches) | 5,898 | 5,898 | 5,898 | 5,898 |
| Scoreboard N (all tries) | 5,910 | 5,910 | 5,910 | 5,910 |
| Research Sharpes (count; digest) | 678; 09b5f3e4 | 678; 09b5f3e4 | 678; 09b5f3e4 | 678; 09b5f3e4 |
| Register N for a new pick | 1,761 | 1,761 | 1,761 | 1,761 |
| N_eff (headline, measured rho 0.55) | 798.104 | 798.104 | 798.104 | 798.104 |
| Pick bar z | 4.8353 | 4.8353 | 4.8353 | 4.8353 |
| Live strategies | 12 | 12 | 12 | 12 |
| Linked variants in the record | 8 | 8 | 0 | n/a |

(The register numbers are those of the frozen snapshot, which holds lane branches not yet merged,
so they are above main's BAR.md; what matters is that they are identical. The register reads only
`ledger/tries.jsonl` from `paper-trail`, which the migration does not touch.)

Migration alone: 6,021 lines before and after, 8 changed, only the variant field, all new values
`src-` + 12 hex, 6,020 distinct keys before and after; a second application replaced 0.

**Daily dry run** (clock 2026-12-09T04:00Z, every request refused locally): main (A) and this
branch (B) from the same copy: stderr, problem lines (11, all refused fetches; no reconcile
problem) and the request list (20) identical; stdout identical but for the one migration line;
every record file identical except `ledger/research_tries.jsonl` (B = the redaction of A, byte for
byte, both with the run's 66 new rows) and `ledger/corrections.jsonl` (B = A + the one line).
B committed as the runner would; then `check_record` passes on it with this code (11 commits
changed the file, the migration commit accepted), a second migration replaces 0, and a second
daily dry run (clock 2026-12-10T04:00Z) writes no migration line, no new correction and no change
to `ledger/research_tries.jsonl` (17 problem lines: the 11 refused fetches plus 6 "no new bar",
expected after a second day without network).

Full suite: 2,531 passed, 4 xfailed, 1 skipped; 2 failed in `tests/test_cache_picks.py`, pre-existing on main (research/lib files this change does not touch).

## Other ledgers (counts only)

Lines matching the link-host pattern, `paper-trail` tip afa9f9a2: `ledger/research_tries.jsonl` 8;
every other file (`ledger/decisions.jsonl`, `tries.jsonl`, `corrections.jsonl`, `data/*`,
`reports/*`, `state/*`) 0. Main's current tree: 0 files.
