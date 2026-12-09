# data-paths-2: research libs read data through the loaders, not from `research/data/`

Lane data-paths-2, 2026-12-09. Engineering, not a test: no statistic, no card, no tries row;
`gate-null.md` and the counts are unchanged. Follow-ups of p0-held-copy-1 (`research/p0-held-copy-1.md`).

## Verdict

- **Every reader of the gitignored `research/data/` under `research/lib` and `scripts` was
  found** (`src/grimstrade` has none: the runner is untouched). Thirteen libs read the P0 bars
  directly (the record's eight plus five it missed: `fastcap1`, `cash_interest`, `eu8`,
  `idea_month_end_liquidity`, `wide1`, which read through `grimstrade.data.load(RESEARCH, ...)`);
  six read older downloads (not P0) kept in old lane folders. All nineteen now read through the
  harness. The rest only write there (builders, the barred rebuild, own outputs under `runs/`,
  `rl/`, `fm/`) or audit old copies: left as they are, listed below, and frozen by a test.
- **Results unchanged.** Each moved loader returns byte-identical output before and after
  (sha256 of its pickled return, 15 loaders), and every module that can run offline re-ran
  byte-identical: same stdout, and every result file it rewrote identical to the committed one
  (table below).
- **P0 held manifest:** the eleven in-place P0 folders (232 files, 146 MB) now have their sha256
  lines in `<cache root>/p0-held/manifest.jsonl` (243 -> 475 lines, the first 243 untouched),
  marked "held in place (not copied)". Nothing was copied, moved or deleted.
- **Guard test:** `tests/test_no_research_data_reads.py` fails when a file under `research/lib` or
  `scripts` gains code that reads `research/data/` directly.
- **For the lead:** 86 downloaded files (29 MB; kp, HURDAT2, ONI, NY Fed operations, stablecoin
  supply, Wikipedia page views) exist only in five old lane worktrees' `research/data/`. They are
  listed below with size and sha256; copy them to a held folder and set `[research_data]
  held_dir` (or leave the lanes' worktrees in place).

## The loaders

`research/lib/harness.py` gains:

| Function | Reads |
|---|---|
| `find_bar(sym, sub)` / `bar_path(sym, sub)` | the file of `sym` in `bars/` (raw) or `adj/` (dividend-adjusted) of the first held folder that has it (`bar_dirs()`: `[p0] held_dir`, else the old folder); `bar_path` fails with the P0 message when none has it |
| `load_raw(sym)` | raw bars, checked as `grimstrade.data.load` checks them; `[]` for a missing file, as `data.load` gives |
| `held_data(rel)` | older downloads (not P0): `rel` in the first folder of the new `[research_data] held_dir` (local.toml, relative to the cache root) that has it, else `research/data/<rel>`; never fails at import time, so module constants can use it |

`local.toml.example` documents `[research_data] held_dir` with a placeholder.

## Modules moved

P0 bars (now `harness.bar_path` / `find_bar` / `load_raw`):

| Module | Was |
|---|---|
| `eu1_check` | `research/data/{adj,bars}` (own `DATA`) |
| `eu2_data` (`check` only; `build` still writes) | `eu1_data.DATA / "adj"` |
| `fastcap_stocks1.load_etf` | `RESEARCH / "data" / "adj"` |
| `lstrend2_run.gspc_prices` | `RESEARCH / "data" / "bars" / "GSPC.csv"` |
| `pooled1.load_etfs` | `RESEARCH / "data" / "adj"` |
| `rulecspeed1.load_close` | `RESEARCH / "data" / "adj"` |
| `wide8_turn.series` (forward scoring) | `harness.DATA / "adj"` |
| `idea_survey4_carry` | `data.load(harness.RESEARCH, ...)` and `harness.DATA / "adj"` |
| `fastcap1.six` (not in the record's list) | `parents[1] / "data" / {adj,bars}` |
| `cash_interest.bill_yield`, `eu8._irx` (not in the list) | `data.load(harness.RESEARCH, "IRX", ...)` |
| `idea_month_end_liquidity.calendar`, `wide1.calendar` (not in the list) | `data.load(harness.RESEARCH, sym, ...)` |

Older downloads, not P0 (now `harness.held_data`): `wide8_geomag` (kp), `wide8_catclaims`
(HURDAT2), `wide9_enso` (ONI; also read by `gatenull6_rows` and `gatepower_run` through
`wide9_enso.ONI`), `wide10_fedflow` (NY Fed operations; also `gatenull2_rescore_a`,
`gatenull6_rows`), `wide10_mint` (stablecoin supply; also `gatenull2_rescore_a`), and
`idea_wide3_attention_peak` (page views; the downloader `wide3_pageviews` still writes to
`research/data/pageviews/`).

## Left as they are (frozen in the guard test)

| Kind | Files |
|---|---|
| Writers and builders of the old folder (P0, reproduction only) | `bbook1` (`prep`), `diversifier1`, `eu1_data`, `eu2_data` (`build`), `fetch` (barred before any request or write), `wide3_pageviews` (downloader) |
| Own outputs: `runs/` (equity curves re-scored without a new row), `rl/`, `fm/` | `deep1_combo`, `deflation`, `eu1`..`eu8c`, `gsy`, `insure1`, `risk_map`, `seasonal1`, `shortsleeve1`, `trend_1926`, `trend_tune_anatomy`, `trend_tune_b`, `trend_where_1926`, `rl*`, `fm1_*`, and `harness` itself (the fallbacks and `runs/`) |
| Audit tools that look at a lane's old copy on purpose | `replicateold1` (hashes the wide-15 lane copy for its record), `gatenull2_rescore_a` (points `harness.DATA` at a lane folder; with `[p0] held_dir` set the held copy wins for the bars) |

Docstrings that still say "research/data" for the bars were not reworded (no behaviour).

## Results unchanged (offline re-runs)

Method: two scratch worktrees, removed afterwards. *Before*: `main` at bcb0a229, its
`research/data/bars` and `adj` made of per-file links into the held copy (first folder wins, the
order of `held_dir`; p0-held-copy-1 checked the held files equal the lanes' originals), no
`[p0]` key, so the old code read the old layout; the older downloads linked from the lane
worktrees that have them. *After*: this branch, no `research/data/`, `[p0] held_dir` as in
p0-held-copy-1, `[research_data] held_dir` pointing at the same lane folders. Both under
`unshare -rn` (no network), BLAS threads 2.

Loader outputs (sha256 of the pickled return; identical before and after, first 16 hex):

| Loader | sha256 |
|---|---|
| `eu1_check.closes` | `168ac24d17a6e309` |
| `eu2_data.check(stdout)` | `559196a74d1e27c0` |
| `fastcap_stocks1.load_etf` | `e600cf9cb12c11b5` |
| `lstrend2_run.gspc_prices` | `6803f58cadb22fc4` |
| `pooled1.load_etfs` | `76079a8633dae8a5` |
| `rulecspeed1.load_close` | `49f1fd031a1be2b2` |
| `wide8_turn.series(forward)` | `3098bb8acda5f1ed` |
| `wide8_turn.series(train)` | `c11ca158962cc572` |
| `idea_survey4_carry.build` | `5319f7c50aa357c7` |
| `idea_survey4_carry.bill` | `79bd668a037d2749` |
| `cash_interest.bill_yield` | `39c70b9204d59c8b` |
| `eu8._irx` | `39c70b9204d59c8b` |
| `idea_month_end_liquidity.calendar` | `1d2b4bd099880b9c` |
| `wide1.calendar` | `5402101b18685d7c` |
| `fastcap1.six` | `76e45e10987a7871` |

Module re-runs (stdout and every rewritten file compared; "files" = result files that differ
from the committed ones, in either worktree):

| Module (args) | Before = after | Exit | Files |
|---|---|---:|---|
| `eu1_check` | SAME | 0 | 0 |
| `eu2_data check` | SAME | 0 | 0 |
| `cash_interest` | SAME | 0 | 1 (`results/cash-interest.md`: main's file is older than the code; identical before and after) |
| `idea_month_end_liquidity` | SAME | 0 | its result, a register returns file and its tries rows (this older driver logs on every run); identical before and after |
| `idea_survey4_carry` (ts-carry) | SAME | 0 | as above |
| `idea_wide3_attention_peak` | SAME | 0 | as above |
| `wide8_turn` (DRY=1, and SCORE=1) | SAME | 0 | 0 |
| `lstrend2_run <cache> B` | SAME | 0 | 0 |
| `fastcap1` | SAME | 0 | 0 |
| `fastcap_stocks1` | SAME | 0 | 0 |
| `pooled1 --random`, `pooled1` | SAME | 0 | 0 |
| `rulecspeed1 --draws 20 --workers 2` | SAME | 0 | 2 (fewer draws than the committed run, so its result files differ from main by design; identical before and after) |
| `wide8_geomag`, `wide8_catclaims`, `wide9_enso`, `wide10_fedflow`, `wide10_mint` | SAME | 0 | 0 |

"0" means each result file the module rewrote is byte-identical to the one on `main`, and
nothing else changed. Not re-run: `eu8` (its plumbing step reads the quarantined euro reference
rate; its moved loader `_irx` is in the loader table) and `wide1` (an idea library with no
driver of its own; `calendar` is in the loader table). The modules ran in sequence in the
same two scratch worktrees, so the older drivers' files accumulate down the list; the lists
match before and after at every step. `eu1_check` first failed under `python -I` on the branch
(it now imports the harness, and isolated mode leaves the script's folder off `sys.path`); fixed
in the branch the way the other libs do it, then re-run as above.

## P0 folders outside the held copy (task 2)

p0-held-copy-1 left eleven cache folders with raw responses of the old price host outside
`p0-held/manifest.jsonl` and said a later lane may add their sha256 lines. Done: one line per
file (path relative to the cache root, bytes, sha256, mtime, origin P0, version "in-place",
status "held in place (not copied), frozen, reproduction only", folder label). The paths stay in
the cache manifest; the public labels:

| Folder | Files | Bytes | sha256 of the folder's sorted "sha256  path" list |
|---|---:|---:|---|
| daily snapshot folder | 40 | 34,552,295 | `fc88befe5f2ac550418f2bc6cc88ff65bb9ba188c9d1997147e59e0e3b235732` |
| hourly snapshot folder | 16 | 8,954,205 | `0830477833bf4bc1d0b9a4d5ba68ebee27384141313800a51d128c6bdb4389c9` |
| weather-1 raw download | 1 | 496,986 | `be60db272315426b477c35822582bbcddbeebd8c9b40657c9e985db31085cea0` |
| data-long-3 raw download | 6 | 3,130,696 | `4423cdff3320589b6e66abbea7795ace6a2ddb78a45b9e115b7404a67c892cc6` |
| eu-1 raw download | 20 | 8,865,296 | `66a09dae44334c65f86fab41cc578952a4b11db8dd528aed7c9f5b94fddeee97` |
| eu-2 raw download | 4 | 1,519,436 | `d200304c40072e481acb404f96123894249f41b88db2075f3a349d43bfdb7da5` |
| insure-2 raw download | 24 | 19,758,877 | `d9649f98a3b5476fc9747d54d939bd2ccb884649850bfc7f00d652f54ab74c25` |
| insure-3 raw download | 1 | 927,693 | `ef981747b50aa58a06e7d1d33bd66f7c716ce218d3825ee54cbf08f720fa2e99` |
| survey-5 raw download | 19 | 6,207,966 | `33fe5fb801b39aee717baa1eb6a89e3551c90af13a316b593d22f64f408a84d4` |
| survey-6 raw download | 66 | 40,812,338 | `4274f1c96332e6368b0c16f2237343a7d50fbe25fe28883dc83bb374ec95d320` |
| ls-trend-1 raw download | 35 | 20,934,559 | `0b978846e7981b784d5235601306030676484ca5f4b414a49e6b26ca2f6c4be8` |
| **Total** | **232** | **146,160,347** | |

None of the 232 files has the same sha256 as a file in the held copy (raw responses, not the
converted bars). A quarantined folder of a later lane (2026-12-08, named for an alternatives
search) was not counted: it is outside the eleven and not this host's bars.

## Files the lead must act on: older downloads only in old lane worktrees

Downloaded, open sources (not P0), read by the six modules above; each exists only in the
gitignored `research/data/` of the named lane worktree (paths relative to the lane folder).
Nothing was copied. To make the readers independent of those worktrees, copy them (originals
untouched, sha256 checked) to e.g. `<cache root>/research-data-held/2026-12-09/<sub>/` and set
`[research_data] held_dir = ["research-data-held/2026-12-09"]`.

| Lane worktree | File | Bytes | sha256 |
|---|---|---:|---|
| wide8 | `kp/Kp_ap_Ap_SN_F107_since_1932.txt` | 5,513,737 | `163ce23306109976f98ff7cfee512715a6b07cf3f47a0408c45c448c2a7e9f60` |
| wide8 | `hurdat/hurdat2-1851-2025-092326.txt` | 7,071,568 | `75202780ce56c8458f16fbef5fb8a026b99b00878dbb95c458211b3e6ef125b4` |
| wide9 | `oni/oni.ascii.txt` | 23,050 | `118c563331335c8649cdc2677e6be7ae89d1259d901345fcddbc2857af280f7f` |
| wide10 | `oni/oni.ascii.txt` | 23,050 | `118c563331335c8649cdc2677e6be7ae89d1259d901345fcddbc2857af280f7f` |
| gatepower | `oni/oni.ascii.txt` | 23,050 | `118c563331335c8649cdc2677e6be7ae89d1259d901345fcddbc2857af280f7f` |
| wide10 | `stablecoins/all.json` | 1,357,414 | `665ad708c215ab5b3721ea6246040375b0231c607b037ce88506096a496d399a` |
| wide3 | `pageviews/Bitcoin_Cash.csv` | 46,002 | `500281993339451a1d54af5cc28b4b312e9a5b351464349c6c004f0888b35a87` |
| wide3 | `pageviews/Bitcoin.csv` | 62,043 | `54efbf43170b434def96f86c2128cf315b3edf1d7aa8b2ddd2af292a4f05a0b9` |
| wide3 | `pageviews/Dash_(cryptocurrency).csv` | 55,479 | `d9639450af68901c9a9a054cf0e8b5229b41e54453b5f348b10ab7d534434650` |
| wide3 | `pageviews/Ethereum_Classic.csv` | 49,438 | `e12ead781887cee5f778252fbb816007d1de80157c8db2a79d86b167d1674360` |
| wide3 | `pageviews/Ethereum.csv` | 60,368 | `f14294534277f20335b0d39cc2f7d2c94f1c57ca9e9d81a9c94e1619716486a9` |
| wide3 | `pageviews/Litecoin.csv` | 57,453 | `7dd0e5294b1a29fac7abd848a26e2ef4a9c2bbb2b10b1918d88461dbe05d748c` |
| wide3 | `pageviews/Ripple_(payment_protocol).csv` | 57,398 | `13effb0902fe669c3c696d10061dceb1b3b042bf324830caee256257b1bad472` |
| wide3 | `pageviews/Stellar_(payment_network).csv` | 55,821 | `83f2cdb4020c3619515b1663c53bbcb5900eb1c31141556399ce0215b8f9c6f0` |
| wide3 | `pageviews/XRP_Ledger.csv` | 18,359 | `b7b5e59832b504018ead3b4c1cf5fcac326d0850d3cc6b28944a012d25a9533f` |

ONI: the three copies are identical (one file to copy). Total 86 files, 29,188,600 bytes (15 outside `nyfed/`; ONI counted three times).

NY Fed operation files, all in the wide10 lane worktree, `nyfed/` (71 files, 14,714,370 bytes; sha256, bytes, file):

```
d97e4fc64f1fc28a9712daa30f8f71fe4d6bc3179506edc60900bd16d8dc29ba     148490  nyfed/details-2009q1.json
c318c8f1539fc4007a5cde697b3aba959939e59213cddd96760e4e62a40725a4     274160  nyfed/details-2009q2.json
e4d257c6bacf5199e723d58a6ebcb4bcc32b0e4058398a3813a3a637acac92e3     222587  nyfed/details-2009q3.json
9a47b67b8ae1848d2f5d7af94761d42d911ea90aa10f842f776927ab09a96996     126115  nyfed/details-2009q4.json
96c3d58ab23c71ccec506f91eeba26886ae86fd127609399e02f3998bd49669f      87772  nyfed/details-2010q1.json
cc3791be2f2a14a4ece4a78ab38c236f864f137077dd85341629beecc638d6bc         35  nyfed/details-2010q2.json
646898e6d5eb07202fbfbe4af3312abeeab72f48cb5f0aa672e4406399533599     121868  nyfed/details-2010q3.json
7dd23579634bf017ffd68fdba363873f69d90b27d725505b881c54d396eebde5     278274  nyfed/details-2010q4.json
d4628c71ab1c1cc5a061baa7bcb884dc3c562b7e5fd3fca927b1e9678e88a904     374285  nyfed/details-2011q1.json
c28c897a5fc3405bff764c74d377ada68ae96049c0d94ae004a94135a0e48ae8     374008  nyfed/details-2011q2.json
df5ccdc6958cae1e879ba4c0f25942f1ab794b1bf4d5f740c29bf2ad571ba06b     158364  nyfed/details-2011q3.json
6cea1cd67b280a807f229b9e53ce4a55f076350c295b27dbb382a46916e42d61     272682  nyfed/details-2011q4.json
aa69a214dece6c53faf11d0288d0f98d7eff9ebfbc507ca016176a2a5d544180     287498  nyfed/details-2012q1.json
82c60abf87426d7206a068f3dc4079f180c42d3d207b27980aa9b18ce836d306     292018  nyfed/details-2012q2.json
d88f9764c47ae0631b20a9721a3ee367749186a934a4f9245f38d64711080fce     286601  nyfed/details-2012q3.json
89c22d3de871a67c65d3f4eb9bcaef8e6361b9e6aaa9faae62f83c1d7f5ec8f1     280810  nyfed/details-2012q4.json
987765ab91266d15892b0d28778ed926dc0ac2849a14c37fd9a0e0d6da96e5b6     299646  nyfed/details-2013q1.json
aa22989f497255e70d7dee1e87a909610d2dd467989738a11ba1792b0e7ce0c3     306828  nyfed/details-2013q2.json
25d8811690611b4372606a7f01c14e98f1cbe144d603db5ac45a90d7702caed5     308443  nyfed/details-2013q3.json
d275c7939ce2f4663258c9579e98aadfb12150f47b4d74693c4fd1908e9551b5     293161  nyfed/details-2013q4.json
d964faab3761ad80ee968c4e7f4bb84554334b4412cfcc7dc7c3ff603cc158fe     302322  nyfed/details-2014q1.json
c4d7b1f98f8f8103b8173acc5a5d0437482b080387ff6ca4dff188124b565cd2     282660  nyfed/details-2014q2.json
00a39f40af36565a0e9b26fc53980cb4549c91648943b66eb972531b5f20f687     189578  nyfed/details-2014q3.json
025c98a5bbbb8e2fafbc5a74a245dfa668bd1cdddde7bd56084c491906182ab8      55473  nyfed/details-2014q4.json
cc3791be2f2a14a4ece4a78ab38c236f864f137077dd85341629beecc638d6bc         35  nyfed/details-2015q1.json
cc3791be2f2a14a4ece4a78ab38c236f864f137077dd85341629beecc638d6bc         35  nyfed/details-2015q2.json
cc3791be2f2a14a4ece4a78ab38c236f864f137077dd85341629beecc638d6bc         35  nyfed/details-2015q3.json
cc3791be2f2a14a4ece4a78ab38c236f864f137077dd85341629beecc638d6bc         35  nyfed/details-2015q4.json
addbab2f498ff7725de6022a83dc2295c9fd35ad6c2b16cb7832ecb399d4345e       3414  nyfed/details-2016q1.json
f67de3deb8f0ea86dbbe0f9e0a3a65cda47aba00cf95cb7adc1c299ec8f7e8b7       5810  nyfed/details-2016q2.json
264c96c0c744c4cae3c667b9e37f9926d82b03761c9cb41de9babe3872103181       5258  nyfed/details-2016q3.json
0f51272214625129bf5bb0bf68f20568ff1892197c4fbaeeb0ab9ffceb9e56ea       2847  nyfed/details-2016q4.json
92b6d08bf9429c6d9e1a3e3fb5c5ee0b81459183cb9a01295c614cf185b0d38a       7885  nyfed/details-2017q1.json
a35c1fa5896f17408162998c361f8b12aaa1b8fea2666c04ecc4276868881205       4908  nyfed/details-2017q2.json
8adb562a52812d376bfdca2466605700e38a3f2c6c166bd5f9a222726b87328d       4477  nyfed/details-2017q3.json
d4955e9c78e926d1d00721420ce44ea2a5bb25b4740f3a840847a874fb1181f6       8519  nyfed/details-2017q4.json
fd9854b84273c2cc01cd78c962b173dd21074544acd0b752f315739309f5362c       8998  nyfed/details-2018q1.json
5180f3b4040ddfb3cfbaf8e51d5a72183def556e5079b2245819f47a077c2cc7       5064  nyfed/details-2018q2.json
d4dc1640f10873fc7838f8cc10ba002f28b8bb53e03e1c250e26e7b898ccd151       2844  nyfed/details-2018q3.json
0a685734ec268950c850abafe2d2302918e34bebb9d3909bfc9e8a9012213428        997  nyfed/details-2018q4.json
cc3791be2f2a14a4ece4a78ab38c236f864f137077dd85341629beecc638d6bc         35  nyfed/details-2019q1.json
08a635c359d9bfdc3cb3aedfd6151f25489e988b3301abb5e52d82ac690d56c6       2422  nyfed/details-2019q2.json
8d9bdeffc047b052cb91cd612445d685b59c91da064e5394877f1c3ac72474c8     168475  nyfed/details-2019q3.json
b9e7a9fc6ec4c4f08b64aa7f496881aab946fce88eaff3fb6f2c8cba129afb09     441003  nyfed/details-2019q4.json
e6341970dd2769b1e3da2ec19f8bc0739bc8af5fec3917c98058acbb2a40ebea    1657933  nyfed/details-2020q1.json
b117e2c54ed57af6e7e0e81e759863910fd286e7ded69e661ed85b5ff38b1e46    1741978  nyfed/details-2020q2.json
274ce23af42fe018f76d6dbb741305972ecd92258a286e941b03b1ae05f87507     611194  nyfed/details-2020q3.json
89b246921f358a9ebef4613c4f9f238b4125aa8d2818b371918fe8f76e04ef80     624335  nyfed/details-2020q4.json
e7e828ff24dc8082be0a64a5437ef451aefe7f89c679342e0a84c64003352f89     654704  nyfed/details-2021q1.json
513e54b95c662430b378961c1d5537bed2306f32b6367ad6573917616a9ca9e6     599073  nyfed/details-2021q2.json
cf14f435cb00eb57010d968fe13d5ce290d3e83391a89a2d193dfc7a2093ec2b     611932  nyfed/details-2021q3.json
53c1c6874cb8693771ab6abba3d3b0e440bddfdfa36afe6b9a81393994f5fb85     569907  nyfed/details-2021q4.json
bf1b020cddfd6a7abc2a6b76ca410345ff354c83dbdaf9fb7fc2ee152b0a6819     304412  nyfed/details-2022q1.json
a57d75babeac4a8e75a68b9a425b38b7b1bf739b043b22ff455183119ecdbf96       7696  nyfed/details-2022q2.json
cc3791be2f2a14a4ece4a78ab38c236f864f137077dd85341629beecc638d6bc         35  nyfed/details-2022q3.json
46d54510f44ed9a4771d4a920ce754be60e1604ede45492b985f778036e32c49      56261  nyfed/details-2022q4.json
5eba2bdfca902d93812201747ed58cc02ea43af1fd3286ca55d3f08425c910ab      49073  nyfed/details-2023q1.json
9ae65692e200ac0f56f0d4edf1eae770667540c746eece1fd7922dd3dce5db81      42262  nyfed/details-2023q2.json
4515c3965367abc7503f62a782f9f818924543ad7f627c2a1551ec01594e0a4e      38468  nyfed/details-2023q3.json
68c3ca1fe900bec27e1a995bea5336502eb545b0087fd94b2276fc1c48028ea7      57477  nyfed/details-2023q4.json
5416bc90d671ba2ccaca28291ae6d37b72ef53ed4cfe652c9d1238dbfa3b28bb      57379  nyfed/details-2024q1.json
59ed8b6520d30362e973174d59ba8866cab161f36c9f0fbe76ae62cd83f246d7      36557  nyfed/details-2024q2.json
b404895e4a5346751b42ffec77cc7ac092977f5c61d0498f4b424ba3ab025bf5      38592  nyfed/details-2024q3.json
bc45d805b6cb1056db51b36c5151246f6117c653c5fc52f2be561f072772ec5f      54849  nyfed/details-2024q4.json
b88900db4071c288395fd3f4234c0541c39fabfacf20e2662534ddf359111d24      47932  nyfed/details-2025q1.json
13d2d816f354988887bf8468cd005ce5112000252397524cf285d4267b3e4e3c      39775  nyfed/details-2025q2.json
ab56244799210080a237634ccd16bdc01070df128c1dcdd6fb58a0447f92c3dc      37527  nyfed/details-2025q3.json
46c3de6025765156b2f98901005426896bad9371f736c567f3cd732568b3b02e      34655  nyfed/details-2025q4.json
8d504b62d6dfde112cb89c7a3f9a63629e60636b92a6781bfd776617b5707155      40191  nyfed/s2000.json
6f71d5a2c2167537dce6b5736cf6763ad8bdbfa375ee188d32c6ad24d9ed8ba8      29114  nyfed/s2009.json
d4628c71ab1c1cc5a061baa7bcb884dc3c562b7e5fd3fca927b1e9678e88a904     374285  nyfed/t2011.json
```

## Tests and checks

- `tests/test_no_research_data_reads.py`: scans the code (comments and docstrings blanked) of
  every file under `research/lib` and `scripts` for a path built into `research/data/`
  (`RESEARCH / "data"`, `parents[1] / "data"`, `"research" / "data"`, a `"research/data/..."`
  string, `harness.DATA` and the builders' `DATA`, a bare `DATA` imported from the harness or
  bound to research/data, `data.load(RESEARCH, ...)`); the counts of the files above are frozen,
  a new file or a higher count fails. A second test checks the detector on each form and on
  harmless look-alikes.
- `tests/test_p0held.py`: `bar_path`, `find_bar`, `load_raw` and `held_data` (first folder wins,
  fallback, the missing case).
- Full suite in four shards under `unshare -rn`: 2,758 passed, 4 xfailed, 1 failed:
  `test_marketdata.py::test_credentials_are_not_carried_onto_a_redirect` needs a loopback
  `localhost`, which the empty network namespace does not have; it passes outside it (18/18 in
  that file). ruff, ruff format, mypy clean.

## Review (2026-12-09)

Fresh review of #511 at 1257ed18 (`origin/main` already merged).

- `src/grimstrade`: no change. Three moved loaders re-fingerprinted offline against `main`'s code
  (main's `research/lib` reading a `research/data/` of per-file links into the held copy, first
  folder wins): `pooled1.load_etfs` `76079a8633dae8a5`, `rulecspeed1.load_close("SPY")`
  `cd421769e7daac31`, `lstrend2_run.gspc_prices` `6803f58cadb22fc4`: identical before and after.
- P0 manifest: no byte copy of the 243-line file was kept, so its prefix was checked line by line:
  each of the first 243 lines parses, names a file under `p0-held/` whose bytes and sha256 match,
  and the 243 paths are exactly the held files on disk; the 232 lines after them all carry
  `added_by: data-paths-2`, and the script appends (`open("a")`). sha256 of the first 243 lines now:
  `34b803666ab0eea40a0d9ab4da2d8354ef08126a8fd8cf5c04201f701c0f2e29` (for later checks).
- Guard test: now also catches single quotes, `parent.parent / "data"`, `RESEARCH.joinpath("data")`
  and `os.path.join(RESEARCH, "data")`. It stays a text check: an alias (`import harness as h;
  h.DATA`) or a computed string still passes it; review remains the backstop.
- The 86 listed files are now copied (`cp -n --preserve=timestamps`; originals left in place) to
  `<cache root>/research-data-held/2026-12-09/<same path as under research/data/>`: 84 files (ONI
  once), 29,142,500 bytes; every source and every copy matched the sha256 list above. A `NOTE.md`
  there holds the manifest. The main clone's local config has `[research_data] held_dir` pointing
  there (absolute: that clone has no `[cache] root`, and a relative `held_dir` would resolve against
  the working directory); `wide9_enso.ONI` and the other readers' files resolve to the held folder
  with it.

## Follow-ups

- Done in the review: the 86 files are held (see Review). Lane worktrees then need the same
  `[research_data] held_dir` in their own local config to use them.
- `harness._held_dirs` resolves a relative `held_dir` against the working directory when the
  config has no `[cache] root`; a clone without it should use absolute paths (as the main clone
  now does) or gain a `[cache] root`.
- The private registry still has no P0 entry (p0-held-copy-1's follow-up; CoS).
- Optional: point `gatenull2_rescore_a`'s `GATENULL2_DATA` at `[p0] held_dir` instead of
  `harness.DATA`; reword the old docstrings that say "research/data" for the bars.
