# bis-vintage-1: dated open snapshots of the BIS bulk files

Design note (data tooling; follows p8-resource-2 section 8). No new mechanism, no gate, no
re-score of any reading: **counts unchanged**.

## Why

W53-W55 stay reproduction-only because their as-known doses come from P8's dated vintages and
the open BIS bulk file holds only current values (p8-resource-2 sections 3-4). Nobody can go
back and download a past BIS vintage, so the only way to give future gates open, as-known BIS
inputs is to start taking dated copies now.

## Plan (fixed before any comparison number)

1. Tool `research/lib/bisvintage.py`: fetch a small named list of BIS bulk files (total credit
   `WS_TC`, selected residential property prices `WS_SPP`, long consumer prices `WS_LONG_CPI`,
   central-bank policy rates `WS_CBPOL`, debt service ratios `WS_DSR`, credit-to-GDP gaps
   `WS_CREDIT_GAP`; `_csv_flat.zip` from `data.bis.org/static/bulk/`) into
   `<cache root>/bis-vintage/<YYYY-MM-DD>/` (UTC date) with a sha256 manifest. Before any data
   request each run: re-read robots.txt (refuse if any path is disallowed for our agent or for
   a named Claude/AI agent; honour a crawl delay, minimum 4 s) and save it plus the two BIS
   terms pages with the snapshot; refuse if the pages no longer carry the terms sentences the
   record quotes. Idempotent: a complete folder is only re-verified (sha256), a partial one is
   filled; a file that fails its hash stops the run; nothing is deleted or overwritten. Nothing
   raw is committed.
2. Run it once on 2026-12-09: the first open vintage.
3. Reader: given an as-of date, the newest complete snapshot dated on or before it (and the
   file of one dataflow in it). No snapshot, an incomplete newest snapshot, a missing file or a
   hash mismatch raises; never a silent fall-back to an older folder. Tests on synthetic
   snapshot folders.
4. Comparison, statistics only (no raw row printed, no single country named beyond what
   p8-resource-2 already named): today's files against data-wide-3's 2026-12-08 copies
   (`WS_TC`, `WS_DSR`, `WS_CREDIT_GAP`) and p8-resource-2's 2026-12-09 copy (`WS_SPP`). Per
   file: observations (series key, period) in both, only in the old copy, only in the new
   copy, values that differ (absolute gap > 1e-9, NaN and empty counted as missing), series
   keys with any difference. Expected: few or none, since the copies are one day apart.
5. A proposal for a monthly snapshot (scheduled workflow or manual habit), written in the
   record; no workflow added (the scheduling choice is handed back as a question).
