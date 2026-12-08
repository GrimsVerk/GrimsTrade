# data-audit-1: taking downloaded data off the tree (proposal)

Lane `data-audit-1`, 2026-12-08 (UTC). Engineering audit, no backtest: no tries row, no gate, counts
unchanged. Rules applied (owner, 2026-12-08): downloaded data never goes on GitHub, on any branch;
our own computed statistics and results may; a source that is not free and open is not named in
public text but referred to by an opaque id from the private registry. History is left alone: this
proposal is about the current trees only. Nothing is deleted anywhere; data that leaves the tree
lives in the local cache or a private store.

Trees audited: `main` at 6f47582d, `paper-trail` at its 2026-12-07 03:43 UTC run, and the head of
each of the 18 open PR branches. Method: `git ls-tree -r -l`, file headers, key names and row
counts (no raw rows read), and a text search for source names. The per-file list, with sources and
the reading of each source's terms, is private (the registry's folder), because it names sources.

## What is on the trees

| Tree | Downloaded rows (category: files, size) | Borderline (own computation close to raw data) |
|---|---|---|
| `main` | test fixtures with real public-domain or openly licensed rows: 3 files, 2.4 KB; one CSV of 74 values transcribed by eye from a scanned paper appendix: 2.7 KB | 4 synthetic vendor-shaped fixtures (1.8 KB) whose file names name their source; about 14 rows of single-instrument buy-and-hold weekly returns inside 3 of the 86 return-store files; one parser test with two literal values that look real |
| `paper-trail` | stored daily bars: 6 files, 0.27 MB; dividends: 1 file, 0.8 KB; daily bill rates: 1 file, 31 KB; bar revisions: 1 file, 2 KB | decision lines that carry the prices used (301 lines, 0.16 MB); portfolio state whose units reveal a single-asset book's last close |
| open lane branches (new files only) | none | 3 synthetic fixtures named after a private source (1.7 KB); one release-date calendar with hashes (82 KB, public-domain metadata); one series manifest of hashes (16 KB); one corrections file that is empty today but would hold a vendor dividend row |

Everything else data-like is our own output: 86 return-store files (4.9 MB, weekly returns of our
strategies and books), about 90 result JSON files of statistics, the tries and moments logs, and the
golden simulator fixture. The largest data file reported for a past zero-curve PR is not on the
tree: that PR committed code and records only.

## How the tree goes forward

### 1. paper-trail: bars, dividends and rates leave the branch

`data-exit-1` (#398) designs the record split for the day the licensed feed is switched on. What it
covers:

- New vendor lines (bars, dividends, revisions) go to a private Actions cache store; the branch gets
  one HMAC-SHA-256 digest per line (`data/digests/*.sha256`), the key only in the store.
- `overlay` refuses a store that does not match the digests, `split` moves the lines out before the
  commit, `guard` blocks a commit that still carries private lines.
- Decision lines stop carrying `prices`.

What else is needed (proposed follow-ups, in this order):

1. **The existing rows.** The split only stops the files from growing. The current files (6 bar
   files, dividends, revisions: 0.31 MB) stay on the tree. One documented correction commit on
   `paper-trail` (the runner's correction path, not a history rewrite) should move them into the
   store, leave digests in their place, and record the move. The daily run must then read only
   the store plus digests.
2. **Bill rates.** `data/rates.csv` (499 rows, mostly a one-off backfill from a vendor) is not in
   the split's file list. Rates from a public-domain publisher may stay as our input record, but
   the vendor-backfilled rows should go to the store like the bars, or be refetched from the
   public-domain publisher and replaced in the same correction commit.
3. **Old decision prices.** Lines written before the switch keep `prices`. Option: a new
   append-only ledger file from the switch day, the old file frozen and moved to the store with a
   digest, so no ledger line is ever rewritten in place.
4. **Single-asset books.** `state/portfolio.json` units times equity reveal a last close (the
   lane's own open point). Round units, or publish book state with a delay.
5. **Store durability.** An Actions cache is evicted after 7 days without use and is capped per
   repo. The store needs a second home (a private repo or a release asset on a private repo) and
   the rebuild path the lane lists as not built (refetch the days, keep lines whose digests match).
6. **Exchange bars.** The two crypto bar files come from public exchange endpoints whose terms
   forbid republishing raw data, so they go private too (the lane already says so); the split must
   run for them even before the licensed equity feed is switched on.

### 2. Snapshots and fixtures

- **Pins hold hashes, not data.** Pinned snapshots already live in the cache with a sha256 in the
  code (`research/lib/snaps.py` pattern). Keep that: a pin is a path, a date and a hash; a missing
  cache file stops the run with a rebuild hint.
- **Synthetic fixtures.** The 3 real-row fixtures and the transcription CSV are replaced by made-up
  numbers in the same shape (parsers only need the shape); the transcription is rebuilt from the
  cached scan by the existing OCR script plus a correction list kept in the cache. Vendor-named
  fixture files get neutral names (`bars_daily_shape_a.json`, ...). The same holds for the 3 new
  fixtures on the open branch.
- **Return store.** The weekly returns of our own strategies and diversified books stay. Rows that
  are a single instrument held (buy-and-hold of one ETF, one coin or one index) are lightly
  processed prices: drop them from the store (or replace them by their statistics) and recompute
  them from the cache where a test needs them.

### 3. Guard test (added in this PR)

`tests/test_no_downloaded_data.py` fails when a tracked file:

1. has a data-like extension (CSV, spreadsheet, archive, parquet, pickle, database, JSON, XML,
   PDF, ...) outside the areas that hold our own results (`research/results/*.json`, the return
   store's `.csv.gz`, register and forward JSON/JSONL, and four named own-result paths);
2. is larger than 1 MB (except the two append-only tries logs);
3. is a CSV anywhere whose header looks like price bars (three or more of open, high, low, close,
   volume, adjusted close, vwap).

The 8 data-like files already on `main` outside those areas pass through a content-hash
allow-list (so the test names no source), each tagged with its category and listed privately for
removal; a changed file gets a new hash and fails. The test passes on the current tree. It will
flag, when merged with `main`, four open branches: the 3 synthetic fixtures named after a private
source (they need neutral names and hash entries), the release-date calendar and the series
manifest (hash-only metadata: add them to the own-result paths in their PRs), and the dividend
corrections file (a correction row is vendor data; keep it in the private store instead).
`paper-trail` is not covered by CI: there the split's `guard` step is the check.

Update after merging `main` (2026-12-08, fresh review). Those branches have merged, and the test
now passes on `main` as follows: the series manifest, the release-date calendar, the sources log
and the state-digest file are allowed by path as metadata (each justified in the test; a metadata
CSV must carry a sha256 column, and the price-bar header check still applies); the 3 synthetic
feed fixtures (now named by id) and the one-row dividend correction are allowed by content hash.
The correction row is a real value read by hand from an issuer page: allowed only so the test
passes; whether it moves to the private store is the lead's call. A fourth check was added: no
tracked text line names a private source. The names are read from the private registry's `[guard]`
table (plus every URL host in that registry), so the test names none; without `local.toml` (CI) it
skips and says why. Rows of the two append-only tries logs written before the guard are exempt;
later rows are checked. On the pre-review copy of one record it flags the private host in its
requests line. A name in a commit message is out of a tree test's reach.

### 4. Follow-up lane `names-to-ids-1`

Replaces the names of non-open sources on `main` with their registry ids (current files only, no
history rewrite). Scope today, from the private list:

- the two private ids already ruled: 29 files (one id) and 14 files (the other); overlaps aside,
  **43 files**, including one script whose file name is a source name and the code paths that
  read those sources' cache folders (paths move to the private registry or local config);
- **32 more files** that name paid or account-only vendors we never used (surveys, exclusion
  lists, papers' data descriptions): generic wording ("a paid vendor"), no ids, unless the CoS
  allows a paper's own data description as a citation;
- three more sources are awaiting a ruling; if they are ruled private, the lane grows by up to
  about 250 files each (they are named across code and records), and should be split by area
  (code first, then records).

The lane also renames the vendor-named fixtures (section 2) and checks the open PR branches'
new text before they merge.

## Decisions wanted (technical; the lead's)

1. Accept the guard test as is, or tighten the size cap below 1 MB (largest own file today:
   0.9 MB).
2. Order: guard now; names-to-ids-1 after the pending source rulings; paper-trail correction
   commit after data-exit-1 merges.
