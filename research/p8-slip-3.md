# p8-slip-3: gate-power-2's W50 and W53-W55 power figures withdrawn, W56's kept; the bond draws gated; raw P8 readers limited to the gates they serve

**Verdict:**
- gate-power-2 (#489) re-ran W50 and W53-W55 on P8-origin files after p8-exit-1 (#406). Their
  power figures are withdrawn from the public text and replaced by "withdrawn (P8-origin,
  p8-exit-1)". The originals are kept only in a private note ("one-off, not to be repeated").
- **W56's figures stay.** Its power draws used no P8 value (evidence below).
- The bond family's cached draws (W63, W66, W70, W76, W78, R76) now pass `snaps.p8_guard` only
  with `GRIMSTRADE_P8_REPRODUCE` naming that gate. W74's own draws are clean and pass, but
  gate-power-2's W74 draws are refused, as W56's are.
- Before this lane, a raw-P8 reader that serves no single gate passed on any gate id. It now
  passes only on a gate from its own small set (`snaps.P8_READERS`), and a raw read that names
  neither a gate nor a reader is always refused.

Meta lane `p8-slip-3`, 2026-12-09 (UTC), PR #547. Ruling: CoS 13:59 UTC. No statistic computed,
nothing re-scored, no count change, no download.

## 1. gate-power-2's W50 and W53-W55

**Times.** The captures of `patentgate1`, `hhcredit1`, `corpcredit1` and `houseprice1` were
written 2026-12-08 22:01 UTC; the W50 and W53-W55 draws 22:10-22:44 UTC. That is after #406
(2026-12-08 10:21 UTC).

**Where the figures were removed** (each replaced by "withdrawn (P8-origin, p8-exit-1)"):
- `research/results/gate-power.md`: the four table rows, their entries in the "Realistic (39)"
  list, and their check-2 rows (the tally lanes' column stays).
- `research/results/gate-power.json`: the four gate entries now hold only gid, lane, `ok: false`
  and the phrase.
- `research/gate-power-2.md`: W53's size, the realistic-class list, check 2, rules (c), and the
  demeaned-dose diagnostic (two of its three gates are W54 and W55).

One slip sentence was added at the top of the record.

**Checked and unchanged:** SUMMARY, INDEX, gate-power-3, ideas-hunt-4/-5/-6, ideas-triage-3,
top-share-xc-1-step1, invest-rate-xc-1 and its card, trilemma-shock-xc-1, power-map-1, the
layman's guide, DECISIONS and `tries.md`. None of them quotes a W50 or W53-W55 power figure from
gate-power-2. They quote only the aggregates (next section). W53's kill-only pass is a recorded
result and stays.

### Aggregates that still include the withdrawn rows (left as recorded, for the lead)

- **gate-power-2's own aggregates:**
  - title and record: "83 gates", median rule (b) power 46.3% at r 1% (47.6% without W39);
  - size "23 of 83 above 6%";
  - classes 39 / 11 / 33 (all four withdrawn rows were "realistic");
  - expected passes 4.1 / 27.0 / 38.6 / 52.6 / 64.4;
  - rule (d) median 32% at r 1% (81 gates);
  - the IR table (median about 20% at IR 0.15, "1 of 83", "11 of 75", "46 of 61").
- **Quoted in** SUMMARY (lines 316-320, 710-723), INDEX (the gate-power-2 row) and the layman's
  guide.
- **gate-power-3's combined figures:** "all 103 rows 42%" and the expected passes with
  gate-power-2's rows (5.6 / 33.3 / 47.0 / 63.9 / 79.0), quoted in SUMMARY (lines 320, 638).
- No card cites a W50 or W53-W55 row for the re-test rule's power threshold.

## 2. W56: its power draws used no P8 value

gate-power-2 ran house-value-1's `main()` to capture W56's fits. That run also read P8 copies for
two shown cells (W55's and W53's doses as controls). The question is whether any P8 value reached
W56's **power draws**. From the code path:

1. **The true fit.** `gatepower2.find_true` keeps the captured calls whose t is within 0.0051 of
   the record t (-2.24). It puts first those that open a new outcome vector. The first `dk_fit`
   call of `houseval1.main` is the gate fit itself, `h.fit(rows, dose, spec)`. Its design is:
   - the IHPD dose;
   - trailing French excess returns c12 and c36 as controls (`hhcredit1.base_rows` / `fit`);
   - market dummies;
   - the French outcome.

   No P8 value enters it (p8-slip-2 lists the files).
2. **The control cells are a different design.** They come from `cc.fit_extra` and have one more
   column, the P8 dose. Their t's are -0.06 and -1.60 for value D, and -1.96 and -1.39 for the
   control doses (`results/house-value.md`). Their row counts are 1,964 and 2,417. None matches
   -2.24 or 2,615 rows.
3. **The adapter used the gate fit.** gate-power-2's `check.json` for W56 gives:
   - captured t -2.23780, rows 2,615, 18 markets, 151 periods, lags 6;
   - no "several fits match" note, so the first candidate was used.

   `build` admits as placebos only calls with the same column count, dose column, lags and
   outcome rows. The P8 control cells (one more column) are excluded. The 40 recovered shifts are
   `hhcredit1.SHIFTS` (k 13-52), the gate's own shifted-dose fits.
4. **The draws.** They are `panelpower1`'s shared-phase surrogates of that dose grid (IHPD only),
   with the real outcome (French) as noise and fixed seeds [4417, crc32("W56")].

Nothing from the P8 cells enters the grid, the panel or the draws, so W56's figures stand. The
cached `gate-power-2/*/W56-*` files stay refused by the code gate (CoS 13:27 ruling: the run read
P8 files). That refusal does not touch the public figure. The lead may lift it on this evidence.

## 3. Bond draws (reviewer's note on #542)

The yields and short rates behind W63, W66, W70, W76, W78 and R76 are P8 copies. Their cached
draws are reproduction-only from 2026-12-09 08:55 UTC. They are added to the code gate
(`snaps.P8_BOND_GATES`): every cached file named after one of them, with an optional `A-` or
`dose-` prefix, passes only with the flag naming that gate. On disk this covers:

- tally-3 and tally-6: `<gate>-J-*` and `<gate>-J2-*` for all six;
- tally-5: `A-<gate>` for all six;
- tally-bond-indep-1: `codepath/W70-J2-*` and `indep/W70-J2-*`;
- panel-snull-2: `W63-S`;
- w63-si-1: `W63-t`;
- gate-power-2: `draws-b`, `draws-b-v2` and `draws-d-v2` for W63, W66 and W78.

**W74** (cured by #544, not yet on main):
- Its t path reads no P8 value. #544 reproduces W74's t and rows with every P8 read failing.
  Before #544, `affinetp1.main` called `inflmemxc1.load()`, which reads the P8 yields and short
  rates, but used only its CPI.
- Its own draws therefore hold no P8 value:
  - tally-5 `W74-*` and `A-W74`, written 2026-12-07 20:48-20:50 UTC, before #406. These pass.
  - gate-power-2's `W74-*`, written 2026-12-08 22:xx UTC by a run that loaded the P8 copies after
    #406. These are refused, as W56's are (`_P8_BUILT_DIRS`).
- W74 is not on any joint bond draw: tally-5's check B1 failed, so it got its own draws.

**Loaders guarded in this lane** (the bond and S-null draws were read without the gate before):
- `tallybondindep1.load_dir`;
- the S-file reads in `outcomeswap1`, `siswap2` and `w63si1`;
- `gatepower3.load_draws`;
- `gatepower2.load`, which now refuses the P8 gates before reading a capture.

The tally loaders (`tally2`, `tally3`, `tally5`, `tally6`, `tallyjoint1`) already called the gate.
Tests: the bond loaders refuse without the flag.

**Merged lanes that read bond draws after 08:55 UTC 2026-12-09:** none found. The merges since
08:55 are names-ids-4, ci-speed-1, tally-calendar-adapters (equity only: R117, W115, R114),
p8-resource-2 and p8-slip-2. No bond-named cache file was written after 2026-12-08 22:48 UTC.

**Before 08:55 but after #406, for the CoS (nothing withdrawn):**
- tally-bond-indep-1 wrote `W70-J2` draws on 2026-12-08 around 17 UTC. Its independent path
  (`tallybondindep1_indep`) called `inflmemxc1.load()`, which reads the P8 short rates.
- gate-power-2's W63, W66 and W78 rows were computed by re-running those gates with their P8
  ten-year yields after #406.

## 4. The any-gate-id gap closed

`p8_guard(path, gate=None, reader=None)`:
- A raw P8 path now needs either `gate` (the reader's own gate) or `reader`, a key of
  `snaps.P8_READERS`. A raw read naming neither is refused whatever the flag says.
- A reader passes only when the flag names one of its gates.
- An empty set means the reader serves no gate (data checks, a replication outside the gates,
  backtests, a descriptive lane), so its P8 copies are not read at all.
- Derived files (named after a gate) work as before.

| Reader | Gates it serves |
|---|---|
| `long_x_build` (via `inflmemxc1.load`) | W63, W66, W70, W74, W76, W78, R76 |
| `macro` | W90 |
| `p8sub` (copies not re-sourced) | W60, W61, W96-W100 |
| `parkedgates1` | R32, W33 |
| `wide45` / `wide51` / `wide53` | W73, R73 / W82, W83 / R87 |
| `wide58` / `wide60` (and its post hoc) / `wide61` | W96 / W99, W100 / W101, W102 |
| `long_macro_build`, `usd1`, `invest1`, `jstcreditsmooth1`, `smoothscreen1_run` | none |

Single-gate readers now name their gate:
- `wide22.r36` R36;
- `wide31` W48;
- `wide32` W51;
- `wide33b` W58;
- `wide49` W80;
- `wide50` W81;
- `r99` R99;
- `strike1` W108;
- `doserebuild1.w100` W100.

The sets come from a code search of the callers on main (2026-12-09). A reproduction refused for
a gate that truly reads through a reader adds that gate in a reviewed PR.

Review (2026-12-09): each set holds only the gates whose own inputs come through that reader
(W34, W91 and W123 dropped from `macro`, W32 from `parkedgates1`, W95 from `wide58` and `p8sub`;
`wide53` serves R87, whose replication reads the ten-year yield, not W86 or W87). A module run
that builds several gates (wide-55, wide-58, parked-gates-1) is reproduced with the flag naming
every gate it reaches whose inputs are P8 copies.

Tests (`tests/test_p8guard.py`):
- each reader passes on each of its gates and on nothing else;
- W99 is refused on `macro`;
- a raw read without a gate or reader is refused;
- a static check that every `p8_guard` call on a P8 path names a gate or a known reader.

`tests/test_p8sub.py` now uses W63 for `long_x_build` and checks that W36 is refused.

## 5. `macro` reads nothing at import (lead, 2026-12-09)

`idea_macro` builds `F = macro.features()` at import, and `Features.__init__` read every series, so on a checkout with a local `research/macro.local.json` the import hit a P8 path and `tests/test_live_universe.py` failed (CI has no such file). Each feature is now a `functools.cached_property`, read on first use; values and attribute names are unchanged. Checked: with a dummy local file (and with one pointing at the real cache) the live-universe tests pass; the old `macro.py` fails the same import.

## For the CoS (not acted on)

1. **Headline dependency:** the aggregates in section 1 include the withdrawn rows.
2. **More gate-power rows may have read P8 copies after #406.** Static code search: the gate's
   own module has a guarded raw-P8 read on some path.
   - In gate-power-2: W32, R32, W33, W34, W48, W51, W58, W60, W73, R73, W82, W83, W86, W87, W90,
     W91, W95-W102, R99, W108, and the bond rows W63, W66, W74 (values clean, section 3) and W78.
   - In gate-power-3 (run 2026-12-09 before 05 UTC): R36, W61, W123.

   Whether each read is on the gate's t path at run time was not verified: some ids are
   re-sourced through `p8sub`.
3. **Re-test guard citations:** the guard tables in `top-share-xc-1-step1.md` and the
   invest-rate-xc-1 card cite gate-power-2 rows of W48, W73, R73, W82 and W101, all on that
   candidate list. None cites W50 or W53-W55.
4. **tally-bond-indep-1's independent path** read P8 short rates on 2026-12-08 around 17 UTC
   (section 3).

## Rows in `tries.md`

One note row (no gate, no count change).
