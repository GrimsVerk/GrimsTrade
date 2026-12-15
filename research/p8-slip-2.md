# p8-slip-2: P8-origin reads after p8-exit-1 withdrawn; W56 shown clean and restored; a read gate in code

**Verdict:**
- What lanes computed by reading P8-origin **files** after PR #406 (merged 2026-12-08 10:21 UTC) is withdrawn: per-market-ir-1's results (#527), the check-E cells pairing a gate with W50, W53, W54 or W55 (tally-7, tally-9), those gates' rebuilt real t (tally-joint-2), and #529 (closed).
- The five tallies' headline readings (tally-7, -8, -9, -joint-2, -r114) were computed before 08:55 UTC 2026-12-09 from cached null draws built from P8-origin designs. They stay as recorded, marked provisional. The bond readings are marked provisional too (W63, re-sourcing pending).
- **W56 is clean.** Its dose and its own per-gate draws come from the open Dallas Fed IHPD series and French returns only. Its cells are restored. Its joint draws with W53-W55 stay refused.
- `snaps.p8_guard` refuses every P8-origin read unless `GRIMSTRADE_P8_REPRODUCE` names the gate being re-run.

Meta lane `p8-slip-2`, 2026-12-09 (UTC), PR #542. Rulings: CoS 08:49, 08:55 and 13:27 UTC. Full rules in `docs/DECISIONS.md` 2026-12-09 (p8-slip-2). No statistic computed, nothing re-scored, no count change, no download.

## What was withdrawn, what stays

| Lane | What it read after #406 | Treatment |
|---|---|---|
| per-market-ir-1 (#527) | W50, W53-W56 designs rebuilt; tally-9's cached draws | results withdrawn (stub record; results, code and tests removed) |
| tally-7 (#490) | W53-W55 designs rebuilt for check E | W115 cells with W53-W55 withdrawn; W115-W56 stands; headline provisional |
| tally-9 (#519) | W50, W53-W55 designs rebuilt for check E | cells with W50, W53-W55 withdrawn; W56 cells stand; headline provisional |
| tally-joint-2 (#457) | W50, W53-W55 designs rebuilt for its side check | their loaded real t withdrawn (record t's stand); W56's stands; J3s8 readings provisional |
| tally-r114 (#528) | W50, W53-W55 designs for check E (n = 0) | nothing withdrawn; readings provisional |
| tally-8 (#505) | cached draws only (no P8-origin file read) | cells stay; readings provisional |
| tally-10-joint (#529, closed) | joint draws of the P8-built designs | numbers withdrawn (none on main; PR comment) |

The withdrawn figures are kept only in a private note ("one-off, not to be repeated").

## W56: evidence that its dose and own draws use the open series alone

**Code path.** In `panelcycle1.load_gates`:
- W56's dose is `hc.demean(hv.doses(hv.load_releases()))`.
- `houseval1.load_releases` reads `house-value-1/raw/hp????.xlsx`, the Dallas Fed International House Price Database releases.
- Its rows are `hc.base_rows(p["P18"], dose, hc.Spec(d0=hv.ROW_FIRST))`, with `p["P18"] = excess(hv.restrict(rets))` and `rets` from `hhcredit1.load_rets(0)` (French files).
- No P8-origin value enters W56's dose or rows.
- P8 enters house-value-1 only through its two control cells (W55's and W53's doses as controls). Those cells stay withdrawn; they belong to p8-resource-2 (#541).

**Files.** `research/lib/p8slip2_audit.py` runs exactly those two loaders under an audit hook. It opened 61 cached files and none is P8-origin (`snaps.p8_origin` None for each):
- 59 IHPD releases, hp1102 .. hp2504, aggregate sha256 `3b65f4cf559e91f29d350c1bc27ee8e216231f1e649113ae43def93e032a6cdb`;
- `data-long-4/french/2026-11-24/F-F_International_Countries.zip` (sha256 `6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091`);
- `french/2026-11-12/F-F_Research_Data_Factors_CSV.zip` (sha256 `b03d39e4bb253dda0f14893db3b78e64b40b8d6549a0fc0fd4111dae84c98618`).

The per-file hashes are listed at the end.

**Draws.**
- **Clean, values from W56's design and fixed seeds only:**
  - panel-dk-size-1 `W56-S/SI/F/F0/Fs/F0s/Y` (2026-12-02);
  - panel-power-1 `W56-PS/PI/PB` (2026-12-07).
  - Both go through `paneldksize1.load_gate("W56")`, which also loads W53-W55 in the same `panelcycle1.load_gates` call. That was before the rule, and none of their values enter W56's design.
  - These caches pass the gate.
- **Refused (P8-built):**
  - tally-2 `W56-J*` and tally-joint-1 `W56-J3*`. `tally2.joint_phase` puts W56's columns on the common calendar set by the W53-W55 designs (FFT length and offsets), and variant J2 fills the stack from their real correlations.
  - tally-5 `A-W56`, built on those joint batches.
  - gate-power-2's `W56-*` draws (built 2026-12-08 22:10-22:36 UTC). They were captured by running house-value-1's script, whose control cells read P8-origin files after #406. Their values come from W56's own fit call, but the run read P8 files, so they stay refused.
- **The W56 cells this lane withdrew are restored.** They rest on W56's dose and its own design only: tally-7 W115-W56; tally-9 R111-, R117- and W121-W56; tally-joint-2's W56 loaded t.

## Code gate

`snaps.p8_guard(path, gate=None)` raises `P8QuarantineError` for:
- a raw P8-origin path (`<P8>` / `<P8V>` folders);
- a cached file named after W50, W53, W54 or W55;
- W56's P8-built caches (above).

It lets the read through when `GRIMSTRADE_P8_REPRODUCE` names the gate being re-run. Generic readers that serve no single gate need some gate id in the flag. Where it is called and which tests cover it: DECISIONS 2026-12-09; `tests/test_p8guard.py`.

## Follow-ups

- **Re-tally** of the equity family without W50 and W53-W55: pending (a separate lane).
- **Re-sourcing** of W63 for the bond family: pending (a separate lane).
- **gate-power-2 (merged)** rebuilt W50 and W53-W56 designs on 2026-12-08 evening, after #406 (cache times 22:10-22:36 UTC). It is not in this lane's list; the lead decides.
- A rebuild of W56's joint draws from the open series alone is allowed, in a later lane. `panelcycle1.load_gates` now raises at W53 without the flag, so such a lane needs a W56-only loader.
- Gate the built panels derived from P8 copies (data-long-3 and data-long-4 `long_x` outputs) by path.

## Rows in `tries.md`

Note rows only: the per-market-ir-1 withdrawal and this lane. No gate, no count change.

## W56 input files (sha256, path under the cache root)

```text
6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091  data-long-4/french/2026-11-24/F-F_International_Countries.zip
b03d39e4bb253dda0f14893db3b78e64b40b8d6549a0fc0fd4111dae84c98618  french/2026-11-12/F-F_Research_Data_Factors_CSV.zip
3a03b06b765a178bd911ae47909d8fd42b69defb2e8b8c8bb9853c1146abc065  house-value-1/raw/hp1102.xlsx
b037f68c17d56973fe24de6ce630e4f86cdf9c546fa0e0f376071223cf1f06e9  house-value-1/raw/hp1103.xlsx
d7c8c76546c99852f76ecfe5394dfeb41ec5674231b30c76d9abee8db3791849  house-value-1/raw/hp1104.xlsx
2095be8e26b6074b3f854009c958cad7e703176b14542122fa1d7ca7b87f1e40  house-value-1/raw/hp1201.xlsx
ad73d5343018592329506f02aa2925e29889af2cc8f630c82918cedd777e3cc5  house-value-1/raw/hp1202.xlsx
d7763ba190f4b847ab187fcd15c88acd3f37fddc01c15bc240eff4a0fd94d36f  house-value-1/raw/hp1203.xlsx
756f853906c6151b85b90a0b9dc4104d7986c0a5e32e11a46fd8ad170ac67b3a  house-value-1/raw/hp1204.xlsx
75a5990c0c5828d3780ecd84732fe915cb741568c52e9f471db623254cbe2cd1  house-value-1/raw/hp1301.xlsx
524818472010f6a1c2492591924e51fa481752a9fa28084bbf95a856b7b28aad  house-value-1/raw/hp1302.xlsx
5a9518fec2396c6efa1d2459cf3539d6e1e9e4b5b2adfaa749430d7026869259  house-value-1/raw/hp1303.xlsx
51d5ad81a2a344a5bf4e843e45d0e911e7b9dfc156e595f492b37ec7c1dc5240  house-value-1/raw/hp1304.xlsx
67c66e486584a5ba86a5782a5d7eb386c77c2b3539b465e6f044a14f55059046  house-value-1/raw/hp1401.xlsx
3ddb735321407fcb8fee357aa3403f81c10afbb4f63ee853dccc851ebc7eacbd  house-value-1/raw/hp1402.xlsx
82991f53aa0af2eb8b73a6be00a528e3cfbb080494c51c6defd8a98a0eb406b6  house-value-1/raw/hp1403.xlsx
6cf81cee52a3d27773549fd6a25c840bb8dffae20e5ea9554b5bab335b8ea807  house-value-1/raw/hp1404.xlsx
30fcfd7298a1e3da2148081d98c2b670f78d9613009e63f316544f44cc69bea1  house-value-1/raw/hp1501.xlsx
ec9016563d6926e50d881d915365661f96a8e1367c99e7b939288615fcf7745c  house-value-1/raw/hp1502.xlsx
2b3ce9438c1e819617f30a39c1b36172f10e1406df48a553ecadfbfd44474fca  house-value-1/raw/hp1503.xlsx
586dfd3e372cb52d56396958d4ce0c528cf2ebd4a2730757b666b14c2c4aa63f  house-value-1/raw/hp1504.xlsx
4dce6da554029f7c7ad24d39447dc3b8b96137b10b6df5a70d7cc8c4caf8b6b6  house-value-1/raw/hp1601.xlsx
5853cea2a366fd952887970e122d76b991b5a8054903215e009ddcbc84c35bde  house-value-1/raw/hp1602.xlsx
4fd640146d26d96a618d34f4829e1fec4b454b2d369d9d8a70bcab2c6efe7156  house-value-1/raw/hp1603.xlsx
5998aceab2ac5417305e707c17f6304f0a82b15271b1032d02815db3fd0f6a1d  house-value-1/raw/hp1604.xlsx
08d2bec0aafb04efba8533aecc6adab7f746e23b4e599d194f6db84de36cbb8e  house-value-1/raw/hp1701.xlsx
730aa4e960e9b458c879282ed568be75625c0f725b117ee4c104f3bb4222dcae  house-value-1/raw/hp1702.xlsx
561dffa011719e8e4b134ebf03e7fcef5dfd891e9482ddc56e6cb71738f972d1  house-value-1/raw/hp1703.xlsx
2ed9bdc54f51f90fbce4f5043fe9a2ff1d251205bac7dcbc67100cc25e77058e  house-value-1/raw/hp1704.xlsx
61585543c4abc5601af383beed80f5c0e0dc697ba300df872239e598c4023e8c  house-value-1/raw/hp1801.xlsx
1055551a8ecca25b2779b71a8c6b80dfe69982d604879e7c701ff166c734752f  house-value-1/raw/hp1802.xlsx
eb8df5196c62efabd5710a49b7e535b18c46fb362949e2538a73df52abd1815f  house-value-1/raw/hp1803.xlsx
bd8161d870006179287192abc9cdb5493c160e55d537f3f844cbc7fbce978ce6  house-value-1/raw/hp1804.xlsx
99d0db51a18d1c4fde5743f99efd53b3aba41844ec2ccd9fede43ea69749e585  house-value-1/raw/hp1901.xlsx
9f88e1b33e1bf9b625f894983adfebd1fbb8ff96aedc7399d68d26fc67523f5a  house-value-1/raw/hp1902.xlsx
ff9df25da18fdccf1f2f26671f5eb79f0e16d453e9677e518fabd1e96d40a6f4  house-value-1/raw/hp1903.xlsx
4bf2ed168586fd0e3d019b2d66285de97bb4b9b2f4439e2effe1b1e94ad55740  house-value-1/raw/hp1904.xlsx
a98cc71f3c28966f48e08802a7000462307bb6e112bc7ff314f7077bef4b243f  house-value-1/raw/hp2001.xlsx
75767db689f0e469769d734ded7178f8466f5f2344aeacaa890fc3e9303da0df  house-value-1/raw/hp2002.xlsx
ba3ffbfe147659984bc1b594a97a90bb88ef2d4bea44ff6361bd9001447118c2  house-value-1/raw/hp2003.xlsx
afc776316618e1c54907ea9c312cddfa2e2fef55e9a208f69290f67b06902447  house-value-1/raw/hp2004.xlsx
4be6a7efb71333a6859d408da29a78642171d0d7c5186296c9ef753ec5f4529c  house-value-1/raw/hp2101.xlsx
7825f46e4aef4c447785d855d89c5fab69028c4a220c04434f4c4720e8808d07  house-value-1/raw/hp2102.xlsx
282c8b0f959f0722ce3d2ca94745d2ebe4e093f05867826285ed291a6e81f696  house-value-1/raw/hp2103.xlsx
129d2145dbcd3c05b9c9fe54d0bac6a91db92e346387ee1a5ec4107359adaab0  house-value-1/raw/hp2104.xlsx
0002d7622b56408d64d7fd8488201c0b4ebdbdac6127b16c23f5d5e8a404940b  house-value-1/raw/hp2201.xlsx
119cad9e812d4ad31e12d7490f65672e33754377d5228bb1f30fe8910056dc3c  house-value-1/raw/hp2202.xlsx
c58998bc5fc50e16d0c83101d5dadfdec8228021efdcece51a370d8b05edcfc6  house-value-1/raw/hp2203.xlsx
87f9cca807bd2be44051721877e7dae7bcb5d6e5ab93a455c444864e2882b82e  house-value-1/raw/hp2204.xlsx
5cda36db1fdfc925529e675e54ed304d314a08d9eefa8e91e3c8fa7fe0bfceb0  house-value-1/raw/hp2301.xlsx
739b6c2cf633af363b993633dd1362c3c932aa664e5ca0688d295eb59254cbcb  house-value-1/raw/hp2302.xlsx
833353b93b851423dad8737074c2adc71f61321b46deb9d9efac6846da210ac5  house-value-1/raw/hp2303.xlsx
627c8fe597902c50416d96101a99d8d1d447df95c56e9b2d76d0ad928d9d0d35  house-value-1/raw/hp2304.xlsx
cef659eaa88c52bdc5dc01ce9d49e7b2770e23deb7805cc34dd5946163d2aa14  house-value-1/raw/hp2401.xlsx
f91d379afc11efe98da5307fd0579503e2afd165b6b5f336fd7f83d149b61458  house-value-1/raw/hp2402.xlsx
e511d2ae0680c3188b661b2bc64e99a71183ca2a4d3f6b07b9f2b4c8354b325f  house-value-1/raw/hp2403.xlsx
eb63f9ad37ad73e346ec87b901572d77bfec251da1c6ba32a74da4bf8bbc70ab  house-value-1/raw/hp2404.xlsx
06fc96bb123ad55b8d321b23446dc6f740de675dc421e1029e3afea1be91b83c  house-value-1/raw/hp2501.xlsx
97c34917bb04addabebada33b682a181d69e711a2bfe2ff89c35b4795463d891  house-value-1/raw/hp2502.xlsx
043183fded436f39628998ef8dd458680d252dee011dfeda531046c384825768  house-value-1/raw/hp2503.xlsx
4b4f7bfcaa11672fb3780894d78bb0d7a5b26e34f8bf62e2f4bf3f3707e98d7f  house-value-1/raw/hp2504.xlsx
```
