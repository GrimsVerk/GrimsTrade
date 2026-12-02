# Wide 41: W68 `credit-boom-breadth` (share of countries in a credit boom as a world crash dose)

Research run wide-41, 2026-12-02 (WIDER lane, from about 22:00 UTC). Branch `wide-41` (from
`main` a8bbfcc), PR #295 into `main`. Research only: fake money, cached keyless data (JST R6, new
downloads 0 bytes), no change to the gym, the daily runner or the live strategies.

Card [`cards/wide-41.md`](cards/wide-41.md) pushed before any value of the dose or the outcome
(e887c1f); code `research/lib/wide41.py` and seven offline tests `tests/test_wide41.py` pushed
before the first run (5e7429a; the first dry-run attempt was stopped for speed, and the
HP trend switched to a banded solve, same trend to 1e-12, c86d150, before any output).

## Step 1. The F1 dispute, settled for this card

(Full text on the card.) survey-8 marked `credit-boom-leverage` F1 **contested**: low returns
after credit booms are either a premium that is low when risk appetite is high (Davis-Taylor:
F1 (b) passes) or neglected crash risk in a published statistic (Baron-Xiong: a forecast from
public data, fails F1 as wide-21 S11 ruled). The card does not pick a side. It (1) gates only the
sign both readings share (b < 0) in a kill-only gate, so a fail closes the idea under both; (2)
puts the gate on 1889-1938, when neither the dose (no official GDP for most countries, no
cross-country credit series, no credit-gap concept) nor its meaning was public, so F1's worry (the
market prices a published dose) could not operate; (3) leaves the dividend yield out of the gate
(it would absorb the premium reading) and shows it as the cell that separates the readings; (4)
says a pass would not lift F1 for a strategy today. If a reviewer rejects (2), the number is
descriptive and the card is a written F1 negative.

## Step 2. Dry run (2026-12-02 22:12 UTC; counts, screen, acf, regime lines; no b or t)

- 37 gate rows: dose years 1889-1909 and 1919-1934 (outcome windows inside 1891-1913 and
  1921-1938). 8-12 countries with a flag per gate year. Bridged years used: 0; country-years lost
  to restarts after a missing year (1880-2017): AUS 9, DEU 18, JPN 9, NOR 9.
- B on 1889-1934: mean 0.481, SD 0.221, **lag-1 acf 0.69 (< 0.8): by the acf rule the
  outcome-forward shifted calendars gate alone; IAAFT is shown.** |end - start| / SD 0.56.
  Shifted placebos keep 26-35 rows (the true fit 37).
- Smoothing screen (unbridged): `smoothed` before 1950 in AUS (1871-1913, 1914-1949), CHE, DEU,
  USA (1914-1949), DNK, SWE (1871-1913); mostly flag 1c only, acf1 +0.26 to +0.57. Shown cell 9
  drops these six. Table in [`results/credit-boom-breadth.md`](results/credit-boom-breadth.md).
- Regime line (`gatenull6.dry_run_line`, cut 2009): **n/a** (no gate row after 1938).
- **Warning (descriptive, cut 1914, 12 rows a side): FLAG (easy side).** B is 1.22 SD higher
  after 1914 and the outcome 0.38 SD lower, so the pre-war / interwar level shift alone favours
  the predicted sign b < 0. Written down before the real run: a negative gate t must be read
  against shown cells 7a and 7b (each era alone).

## Step 3. Result (one real run, 2026-12-02 22:12:37 UTC): fails. Dead; R68 not run.

**b -0.102 log points a year per unit of B (-2.25% a year per SD of 0.221), NW t -1.16, 37 rows
(predicted b < 0); rank of t 10 of 41 outcome-forward earlier-dose calendars (gating). Fails
t <= -2 and the rank.** Shown: rank 7 of 41 IAAFT surrogates (shown by the acf rule, acf1 0.69),
8 of 41 phase surrogates. Kill-only, so the fail closes the idea. R68 (1950-2016) not run: no
dose year after 1934 was fitted; the forward placebos' outcomes reach 1980 (carded).

| Cell (log points a year per unit of B) | b | t | Rows |
|---|---:|---:|---:|
| **Gate** | **-0.102** | **-1.16** | **37** |
| 1. With the mean dividend yield (separates premium from neglect) | -0.102 | -1.16 | 37 |
| 2. No controls | -0.029 | -0.37 | 39 |
| 3. One-year outcome Y(t+2) | -0.098 | -1.52 | 39 |
| 4. Outcome: world equity over bills | -0.063 | -0.82 | 37 |
| 5. Dose: breadth of 5-year credit change (Schularick-Taylor form) | -0.011 | -0.12 | 37 |
| 6. All JST countries with a flag (up to 16 in gate years) | -0.097 | -1.07 | 37 |
| 7a. Pre-war dose years 1889-1909 | +0.020 | +0.74 | 21 |
| 7b. Interwar dose years 1919-1934 | -0.164 | -1.44 | 16 |
| 8. Without outcome windows touching 1929-1932 | +0.047 | +2.30 | 31 |
| 9. Without the six pre-1950 screen-smoothed countries | -0.155 | -1.78 | 27 |

Nulls (t): shifted SD 1.50, 18% past |2|, median +0.45, 5/95% -1.90/+2.47, extremes -2.32/+3.51
(k 25; the negative tail at k 4-7, 31-32 and 39-41); IAAFT SD 1.09, 2%, median +0.12; phase SD
0.97, 0%. Channel check (dose years 1889-1935): corr of B(t) with the number of the 12 with a JST
crisis start in t+1..t+3 **+0.08**. Cell 1 is not a copy of the gate: the dividend-yield slope
is small (t +0.91) and b moves only from -0.1019 to -0.1015 (checked after the run, scratch
script, because the two rows printed alike).

**Reading (no rule).** Nothing to keep. The sign is the predicted one but small (about -2% a year
per SD of breadth over three years) and the t of -1.16 sits mid-null: nine outcome-forward
calendars go past it, and the shifted null itself leans the other way (median +0.45). All the
lean sits in one episode: without the outcome windows that touch 1929-1932, the slope turns
positive (t +2.30; carded shown cell 8, not gating; not a finding); the pre-war rows give +0.74, the interwar
-1.44. The dry run's 1914 regime flag (B higher and returns lower after 1914) favoured the
predicted sign, and even with that help the gate stayed far from -2. The first link of the
mechanism is weak in this sample: top-tercile breadth hardly moves with crisis clusters
(corr +0.08), unlike wide-38's post hoc boom-phase pointer (+0.30 on 1910-2015). Because the
gate fails, the F1 question does not need an answer: the card's point 1 applies (a fail closes
the idea under both readings), and the cell that would separate them (dividend yield) says
nothing when there is no effect to separate. Survey-8's parked `credit-boom-leverage` is closed
in its world-breadth form; its country form died on the panel (W53/R53, W54).

**Count after this run** (W68 counted under W51's mechanism, as W53: credit expansion foretells
lower equity returns; a new dose, the world breadth): on `main` after W66 (#291), **126
mechanisms, 29 tested by a strategy, none passed; 65 gates, four kill-only passes (W32, W36,
W45, W53), each killed by its replication; family bar p < 0.10 / 126 = 0.0008.** W67 is unused
(wide-40 ran no gate), as W42 and W52 are (lead's call at review: W68 kept).

Do not redo: the share of JST countries whose credit-to-GDP gap (one-sided HP, or the 5-year
change) is in the top tercile of its own past, as a world equity-minus-bond or equity-over-bill
dose at one- to three-year horizons, on 1889-1938, with other thresholds, filters or country
sets. Do not run R68 now: on a failed kill-only gate it would be a post hoc look at the years
where the pointer was seen. No dose year after 1934 was fitted; the forward placebos' outcomes
reach 1980 (carded). The `tries.md` row's period (1891-1938) covers the gate's outcome years
only.

**Card slips, resolved in code (noted at review; card unchanged).** Shown cell 9 screens the
period 1871-1913 (the card's diagnostics list), not "1881-1913"; cell 6 has up to 18 JST
countries with credit data (the card said 17; at most 16 have a flag in gate years); cell 9 keeps
6 countries, so its breadth needs at least 6 flags, not 8 (`min_n = min(8, countries left)`).

## Limits

- JST credit and GDP are today's reconstructions, not vintages; "as-known" means past-only
  filters and a one-year publication lag, not real-time data.
- The outcome-forward shifted calendars use outcome years to 1980 (they cross WWII and the
  post-war era), because no dose exists before the gate; their null is wide (SD 1.50) and leans
  positive. The IAAFT family (inside the gate years) is narrower and centred; the true t ranks
  mid-null in both.
- No bank-equity index in JST; Baron and Xiong's outcome (bank equity) could not be used.
- 37 annual rows with about four crisis clusters: the gate could only kill.

## Follow-ups (not run)

- DEEPER (methods): the outcome-forward earlier-dose calendar used here for a gate whose dose
  starts with the sample. Simulate its size and power against the ordinary earlier-dose calendar
  and IAAFT on JST-like annual nulls (37 rows, war gaps, era shifts), to decide whether pre-1939
  JST gates may use it; this run's forward null was wide (SD 1.50) and off-centre (+0.45).
- WIDER: public-debt breadth: the share of JST countries whose `debtgdp` is in the top tercile
  of its own past, as a world government-bond-minus-bill dose (fiscal crowding-out; a different
  asset and channel from W68), gated on 1880-1938 with 1950-2020 as replication, card first.
