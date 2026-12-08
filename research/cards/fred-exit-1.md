# fred-exit-1: stop FRED / ALFRED downloads; decide the cached FRED inputs

Design note (data compliance; decided by the agents under the owner's rule of 2026-12-07: "FRED:
stop downloads its terms forbid; use primary sources (Treasury, Fed, BLS, BEA) or an allowed
route. Your call how to treat existing cached FRED inputs; record it."). No new mechanism and no
new gate: counts unchanged. A reproduction check (step 5) is logged as a try row if it is run.

## Why

- The FRED Services Terms of Use (they cover FRED, ALFRED, the FRED API and the graph CSVs:
  https://fred.stlouisfed.org/legal/, read 2026-12-08) forbid, without the Bank's prior written
  consent, to "Store, cache, or archive any portion of the FRED Services or FRED Content ... or
  incorporate any FRED Content in any database, compilation, archive, cache, or other medium"
  (Prohibitions (p); the API terms repeat it as (l)). Our research cache does exactly that.
- robots.txt of all three hosts allows the CSV paths we used (crawl-delay 1 s / 2 s); the
  conflict is with the terms, not robots.txt.
- yahoo-alt-1 (`docs/yahoo-alternatives.md`) flagged it; summary-24 put it on the open list;
  the lead queued this lane (decided by the agents, 2026-12-07).

## Plan (fixed before any number)

1. Terms: quote the clauses that decide scripted CSV vs API, caching, research use, publishing
   derived statistics and third-party series (`docs/data-sources.md`, "FRED and ALFRED").
2. Inventory: every FRED/ALFRED use in code and every FRED-origin folder in the cache: series id,
   original publisher, records and gates that read it, runner use, allowed or not
   (`research/fred-exit-1.md`).
3. Code: no code path may request a FRED Services host any more. Live runner: none uses FRED
   (checked; the bill-rate move to Treasury + H.15 is eng-runner-1's PR #395, not duplicated
   here). Research fetchers and `scripts/backfill/fred.py` refuse to fetch; a test fails if new
   code names a FRED Services URL outside the guard.
4. Decision (DECISIONS, dated): treatment of the cached FRED inputs and of the records whose
   verdicts read them.
5. Reproduction, only where cheap: one or two small gates re-run from the primary publisher's
   own file; the original statistic is the reference (no new pass mark: the check is "same
   number to the printed precision" or "verdict unchanged").
6. Rule for future lanes: a Limits line template and the data-sources section; next-steps lines.

Downloads: robots.txt and terms of every new host read before the first fetch; < 2 GB.

## Result (added after the build, 2026-12-08)

- Terms: no allowed FRED route for a caching project (Prohibitions (p), API (l)); robots.txt
  allows the CSVs. Quoted in `research/fred-exit-1.md` section 1.
- Inventory: runner none; about 1,000 FRED-origin cache files, 76 MB, 25 folders; table in the
  record, section 2.
- Code: guard in every old fetcher, FRED backfill removed, test-locked.
- Step 5: data-level check only (no gate re-run): the 22 cached FRED copies of H.15 series equal
  the Board's release file on every day. Gate re-runs are follow-ups.
- Decision: DECISIONS 2026-12-08 (no new use; deleted by 2026-12-31; verdicts stand; third-party
  inputs flagged). Replaced at review: kept, not used (quarantined on disk from merge, nothing
  deleted, owner's rule 2026-12-08), W99 re-run dropped (R99 failed); see the record, section 5.
