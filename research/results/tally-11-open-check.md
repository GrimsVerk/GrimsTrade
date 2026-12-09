# tally-11-open: checks before any rate

## Open designs of the pair (no W53-W55 loader called)

| Gate | rows | own fit rows | recorded t | own fit t | design t (vectorised DK) | gap design / own | gap / record | ok |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| W56 | 2,615 | 2,615 | -2.238 | -2.237796 | -2.237796 | 0.0e+00 | 2.0e-04 | yes |
| W59 | 3,030 | 3,030 | -0.229 | -0.229419 | -0.229419 | 3.3e-16 | 4.2e-04 | yes |

Union calendar of the pair: offsets [35, 0], 196 quarters, 18 markets.

## Dependence kept (pooled dose correlation W56-W59, real against the mean of the first 200 draws; abs diff <= 0.10)

| Construction | real | draws mean | 5-95% | ok |
|---|---:|---:|---|---|
| J | +0.033 | +0.018 | -0.02 to +0.05 | yes |
| J3 | +0.033 | +0.017 | -0.02 to +0.06 | yes |

All pass: **yes**.


## Trace of every draw set read (before any rate)

| Gate set | draw files (cache folder / glob) | files | sha256 of the sorted per-file sha256 list | design built by | input folders its loader opened (cache root) | P8 path refused? |
|---|---|---:|---|---|---|---|
| W56, W59 (rebuilt) | tally-11-open/q2-W5[69]-J-[0-9][0-9][0-9].npz; tally-11-open/q2-W5[69]-J3-[0-9][0-9][0-9].npz | 160 | `5024f02c8d15d4de...` | tally11open.open_designs (houseval1, wide34, hhcredit1.load_rets) | data-long-4/french, french/2026-11-12, house-value-1/raw | none |
| W38 | tally-1/W38-PS-[0-9][0-9][0-9].npz; tally-joint-1/W38-J3-[0-9][0-9][0-9].npz; tally-5/A-W38.npz | 81 | `ed5facb42f39d7c0...` | tally1.load (dksmallt1, panelsnull2) | data-long-4/jst | none |
| W39 | panel-power-1/W39-PS-[0-9][0-9][0-9].npz; tally-joint-1/W39-J3-[0-9][0-9][0-9].npz; tally-5/A-W39.npz | 81 | `5dcbb420b38093ee...` | panelpower1.load (dksmallt1, panelsnull2) | data-long-4/jst | none |
| W57 | tally-1/W57-PS-[0-9][0-9][0-9].npz; tally-5/A-W57.npz | 41 | `34726ae86f2aa0e0...` | tally1.load -> paneldksize1.load_gate W57 branch (wide33, patentgate1.load_rets) | data-long-4/french, wide-33/wb | none |
| W41 | tally-6/W41-PS-[0-9][0-9][0-9].npz; tally-5/A-W41.npz | 41 | `a95d070c3ab6a02e...` | tally3.load (panelsnull2) | data-long-4/french, wide-25/parlgov | none |
| W41n | tally-6/W41n-PS-[0-9][0-9][0-9].npz; tally-6/W41n-J3-[0-9][0-9][0-9].npz; tally-5/A-W41n.npz | 81 | `3299cf7e86390829...` | tally3.load (panelsnull2) | data-long-4/jst, wide-25/parlgov | none |
| W115 | tally-calendar-adapters/W115-[0-9][0-9][0-9].npz; tally-calendar-adapters/A-W115.npz | 41 | `7d60868cf0bb8578...` | tallycaladapt.build_w115 (lendstd1) | data-wide-3/jkp, french/2026-11-12, lending-standards-1/2026-12-08 | none |
| W115 (k = 0 draws, decomposition only) | tally-7/W115-[0-9][0-9][0-9].npz; tally-7/A-W115.npz | 41 | `f08bde519c6d96f0...` | tally7.load_w115 (lendstd1) | data-wide-3/jkp, french/2026-11-12, lending-standards-1/2026-12-08 | none |
| R106b | tally-7/R106b-[0-9][0-9][0-9].npz; tally-7/A-R106b.npz | 41 | `5acddc7f1977b22b...` | tally7.load_r106b | data-long-4/jst, inputs-wide-1/2026-12-08 | none |
| R106 | tally-8/R106-[0-9][0-9][0-9].npz; tally-8/A-R106.npz; tally-8/dose-R106.json | 42 | `b1c68492bc99be5a...` | tally8.load_new R106 | data-long-4/jst | none |
| R111 | tally-8/R111-[0-9][0-9][0-9].npz; tally-8/A-R111.npz; tally-8/dose-R111.json | 42 | `7af1f710a232b055...` | tally8.load_new R111 | data-wide-3/jkp, r111-1/2026-12-08 | none |
| R117 | tally-calendar-adapters/R117-[0-9][0-9][0-9].npz; tally-calendar-adapters/A-R117.npz; tally-8/dose-R117.json | 42 | `499973b4125f1cc6...` | tallycaladapt.build_r117 (ecindustryrep1, sentimenteu1) | data-wide-3/jkp, inputs-wide-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08 | none |
| R117 (k = 0 draws, decomposition only) | tally-8/R117-[0-9][0-9][0-9].npz; tally-8/A-R117.npz | 41 | `4dea11d6312f2a2a...` | tally8.load_new R117 | data-wide-3/jkp, inputs-wide-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08 | none |
| R114 | tally-r114/R114-[0-9][0-9][0-9].npz; tally-r114/A-R114.npz; tally-8/dose-R114.json | 42 | `31e8650aeaac5bba...` | tallyr114.build | data-wide-3/jkp, inputs-wide-1/2026-12-08, sentiment-eu-1/2026-12-08, sentiment-eu-rep-1/2026-12-08 | none |
| W121 | tally-8/W121-[0-9][0-9][0-9].npz; tally-8/A-W121.npz; tally-8/dose-W121.json | 42 | `86bcee9dd218237e...` | tally8.load_new W121 | data-long-4/french, wide-25/parlgov | none |
| W125 | tally-9/W125-[0-9][0-9][0-9].npz; tally-9/A-W125.npz; tally-9/dose-W125.json | 42 | `8256215f8414c480...` | tally9.load_w125 (investratexc1) | data-long-4/jst | none |
| R53 | tally-5/R53-[0-9][0-9][0-9].npz; tally-5/A-R53.npz | 41 | `b517e696d836f0d5...` | tally5.src_r53 | data-long-4/jst | none |
| W64 | tally-5/W64-[0-9][0-9][0-9].npz; tally-5/A-W64.npz | 41 | `57d1c86dd980cdc9...` | tally5.src_w64 | data-long-4/jst | none |
| R64 | tally-5/R64-[0-9][0-9][0-9].npz; tally-5/A-R64.npz | 41 | `7ac0a9d204f0c819...` | tally5.src_r64 | insure-2/raw-2026-11-18, reversal-3rd-1/bis | none |
| shared | tally-8/check-ok.json; tally-5/check-ok.json; tally-9/hmap.json | 3 | `b94f96e904cadc98...` | - | - | none |
