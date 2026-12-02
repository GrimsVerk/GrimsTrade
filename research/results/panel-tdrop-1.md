# panel-tdrop-1, run 2026-12-02 22:08 UTC

Card: `research/cards/panel-tdrop-1.md`. Dropping a market drops its outcome rows only; the dose and the other markets' relative outcomes stay as built. A drop halves the true t when s x t_drop <= |t_true| / 2 (s = sign of the true t; covers a sign cross).

## W38 (gate, 14 markets: AUS, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, SWE, USA)

Reproduction of the record (t -1.88, rows 355): **yes** (b -0.0236, t -1.88, rows 355; load 0 s).

FWL split of the true b (-0.0236; shares of b, sum 100%): SWE +51%, NOR +29%, GBR +17%, DNK +14%, FRA +12%, FIN +8%, JPN +5%, CHE +5%, NLD +2%, AUS -4%, DEU -4%, ESP -9%, USA -9%, ITA -15%. Largest single share SWE +51%, top two +80%.

Halving line: s x t <= 0.94 (s = sign of the true t, -1.88).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 14 | 14 | 0.0% | 0.0% | -2.64 / -1.77 / -1.24 | -0.97 (SWE) | -2.67 (ITA) |
| 2 | 91 | 91 | 8.8% | 0.0% | -3.01 / -1.73 / -0.84 | -0.33 (NOR + SWE) | -3.71 (ITA + USA) |
| 3 | 364 | 364 | 12.1% | 0.5% | -3.18 / -1.80 / -0.62 | +0.04 (GBR + NOR + SWE) | -4.59 (ESP + ITA + USA) |

- Halving 1-drops: none.
- Halving 2-drops (8): NOR + SWE -0.33, GBR + SWE -0.66, DNK + SWE -0.71, FRA + SWE -0.73, FIN + SWE -0.80, CHE + SWE -0.88, JPN + SWE -0.93, DEU + SWE -0.94.
  Top 8 markets in halving pairs (share of halving pairs; base rate 14%): SWE 100%, NOR 12%, GBR 12%, DNK 12%, FRA 12%, FIN 12%, CHE 12%, JPN 12%.
- Halving 3-drops: 44 of 364; top 8 markets in them (share of halving triples; base rate 21%): SWE 95%, NOR 32%, GBR 25%, DNK 23%, FRA 20%, FIN 18%, CHE 18%, JPN 18%.

Summary: **true t rests on <= 2 markets** (NOR + SWE, GBR + SWE, DNK + SWE, FRA + SWE, FIN + SWE, CHE + SWE, JPN + SWE, DEU + SWE).

Run time 1 s.

## W39 (gate, 16 markets: AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE, USA)

Reproduction of the record (t +0.17, rows 1,285): **yes** (b +0.0023, t +0.17, rows 1,285; load 0 s).

FWL split of the true b (+0.0023; shares of b, sum 100%): NOR +209%, NLD +148%, USA +85%, PRT +58%, DEU +47%, DNK +24%, GBR +23%, SWE +13%, JPN -0%, FRA -28%, AUS -44%, CHE -49%, ESP -54%, FIN -70%, BEL -129%, ITA -132%. Largest single share NOR +209%, top two +357%.

Halving line: s x t <= 0.09 (s = sign of the true t, +0.17).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 16 | 16 | 25.0% | 12.5% | -0.11 / +0.17 / +0.44 | -0.18 (NOR) | +0.49 (BEL) |
| 2 | 120 | 120 | 34.2% | 22.5% | -0.22 / +0.18 / +0.57 | -0.47 (NLD + NOR) | +0.81 (BEL + ITA) |
| 3 | 560 | 560 | 37.3% | 27.9% | -0.31 / +0.18 / +0.68 | -0.71 (NLD + NOR + USA) | +1.06 (BEL + FIN + ITA) |

- Halving 1-drops (4): NOR -0.18, NLD -0.09, USA +0.03, PRT +0.07.
- Halving 2-drops (41): NLD + NOR -0.47, NOR + USA -0.37, NOR + PRT -0.29, NLD + USA -0.27, DEU + NOR -0.27, GBR + NOR -0.24, NOR + SWE -0.22, DNK + NOR -0.21, NLD + PRT -0.20, JPN + NOR -0.19 (and 31 more).
  Top 8 markets in halving pairs (share of halving pairs; base rate 12%): NOR 37%, NLD 32%, USA 20%, PRT 20%, DEU 17%, GBR 12%, SWE 12%, DNK 12%.
- Halving 3-drops: 209 of 560; top 8 markets in them (share of halving triples; base rate 19%): NOR 45%, NLD 38%, USA 27%, PRT 24%, DEU 24%, GBR 19%, SWE 18%, DNK 18%.

Summary: **true t rests on <= 2 markets** (NOR, NLD, USA, PRT, NLD + NOR, NOR + USA, NOR + PRT, NLD + USA, DEU + NOR, GBR + NOR and 35 more) (**weak t**: |t_true| < 1).

Run time 1 s.

## W41 (gate, 18 markets: AUS, AUT, BEL, CAN, CHE, DEU, DNK, ESP, FIN, FRA, GBR, IRL, ITA, JPN, NLD, NOR, NZL, SWE)

Reproduction of the record (t -1.74, rows 9,300): **yes** (b -1.6627, t -1.74, rows 9,300; load 0 s).

FWL split of the true b (-1.6627; shares of b, sum 100%): JPN +34%, NZL +32%, GBR +18%, BEL +13%, ITA +9%, NLD +8%, IRL +7%, CHE +6%, AUT +6%, DNK +5%, CAN +4%, SWE +2%, DEU -1%, NOR -2%, AUS -4%, FRA -7%, ESP -12%, FIN -19%. Largest single share JPN +34%, top two +66%.

Halving line: s x t <= 0.87 (s = sign of the true t, -1.74).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 18 | 18 | 0.0% | 0.0% | -2.07 / -1.69 / -1.35 | -1.17 (JPN) | -2.14 (FIN) |
| 2 | 153 | 153 | 0.7% | 0.0% | -2.17 / -1.66 / -1.09 | -0.69 (JPN + NZL) | -2.50 (ESP + FIN) |
| 3 | 816 | 816 | 3.3% | 0.0% | -2.25 / -1.62 / -0.96 | -0.34 (GBR + JPN + NZL) | -2.76 (ESP + FIN + FRA) |

- Halving 1-drops: none.
- Halving 2-drops (1): JPN + NZL -0.69.
  Top 8 markets in halving pairs (share of halving pairs; base rate 11%): JPN 100%, NZL 100%.
- Halving 3-drops: 27 of 816; top 8 markets in them (share of halving triples; base rate 17%): JPN 96%, NZL 52%, GBR 37%, BEL 30%, NLD 11%, CHE 11%, IRL 11%, DNK 11%.

Summary: **true t rests on <= 2 markets** (JPN + NZL).

Run time 4 s.

## W41n (gate, 13 markets: AUS, BEL, CHE, DEU, DNK, FIN, FRA, GBR, ITA, JPN, NLD, NOR, SWE)

Reproduction of the record (t -1.27, rows 305): **yes** (b -2.8947, t -1.27, rows 305; load 0 s).

FWL split of the true b (-2.8947; shares of b, sum 100%): SWE +34%, FRA +29%, DEU +21%, GBR +17%, NLD +10%, JPN +7%, CHE +7%, DNK +6%, FIN +1%, BEL +0%, ITA -2%, AUS -3%, NOR -28%. Largest single share SWE +34%, top two +63%.

Halving line: s x t <= 0.64 (s = sign of the true t, -1.27).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 13 | 13 | 0.0% | 0.0% | -1.75 / -1.25 / -0.89 | -0.82 (FRA) | -1.86 (FIN) |
| 2 | 78 | 78 | 5.1% | 0.0% | -1.97 / -1.21 / -0.65 | -0.47 (FRA + SWE) | -2.52 (FIN + NOR) |
| 3 | 286 | 286 | 11.2% | 0.0% | -2.21 / -1.19 / -0.54 | -0.20 (DEU + FRA + SWE) | -3.59 (BEL + FIN + NOR) |

- Halving 1-drops: none.
- Halving 2-drops (4): FRA + SWE -0.47, DEU + FRA -0.58, FRA + GBR -0.58, GBR + SWE -0.64.
  Top 8 markets in halving pairs (share of halving pairs; base rate 15%): FRA 75%, SWE 50%, GBR 50%, DEU 25%.
- Halving 3-drops: 32 of 286; top 8 markets in them (share of halving triples; base rate 23%): FRA 69%, SWE 56%, GBR 47%, DEU 41%, NLD 19%, JPN 16%, CHE 16%, DNK 12%.

Summary: **true t rests on <= 2 markets** (FRA + SWE, DEU + FRA, FRA + GBR, GBR + SWE).

Run time 0 s.

## W50 (gate, 20 markets: AT, AU, BE, CA, CH, DE, DK, ES, FI, FR, GB, HK, IE, IT, JP, NL, NO, NZ, SE, SG)

Reproduction of the record (t +0.39, rows 534): **yes** (b +2.4373, t +0.39, rows 534; load 0 s).

FWL split of the true b (+2.4373; shares of b, sum 100%): AT +199%, IE +126%, AU +89%, BE +80%, CH +58%, DK +33%, IT +19%, NL +15%, SE +11%, CA +0%, NO -14%, GB -26%, DE -30%, FI -30%, JP -36%, FR -42%, ES -51%, NZ -77%, SG -110%, HK -113%. Largest single share AT +199%, top two +325%.

Halving line: s x t <= 0.20 (s = sign of the true t, +0.39).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 20 | 20 | 25.0% | 10.0% | -0.13 / +0.41 / +0.87 | -0.35 (AT) | +0.92 (HK) |
| 2 | 190 | 190 | 32.1% | 17.9% | -0.38 / +0.40 / +1.04 | -0.90 (AT + IE) | +1.47 (HK + SG) |
| 3 | 1140 | 1140 | 36.2% | 24.5% | -0.55 / +0.38 / +1.21 | -1.42 (AT + AU + IE) | +1.99 (HK + NZ + SG) |

- Halving 1-drops (5): AT -0.35, IE -0.12, AU +0.05, BE +0.08, CH +0.16.
- Halving 2-drops (61): AT + IE -0.90, AT + AU -0.75, AT + BE -0.71, AT + CH -0.55, AU + IE -0.53, BE + IE -0.51, AT + IT -0.47, AT + DK -0.46, AT + SE -0.40, CH + IE -0.38 (and 51 more).
  Top 8 markets in halving pairs (share of halving pairs; base rate 10%): AT 31%, IE 26%, AU 23%, BE 18%, CH 15%, DK 11%, IT 10%, NL 10%.
- Halving 3-drops: 413 of 1140; top 8 markets in them (share of halving triples; base rate 15%): AT 39%, IE 30%, AU 25%, BE 24%, CH 20%, DK 18%, NL 16%, IT 15%.

Summary: **true t rests on <= 2 markets** (AT, IE, AU, BE, CH, AT + IE, AT + AU, AT + BE, AT + CH, AU + IE and 56 more) (**weak t**: |t_true| < 1).

Run time 0 s.

## W53 (gate, 21 markets: AT, AU, BE, CA, CH, DE, DK, ES, FI, FR, GB, HK, IE, IT, JP, NL, NO, NZ, SE, SG, US)

Reproduction of the record (t -2.71, rows 3,114): **yes** (b -0.2601, t -2.71, rows 3,114; load 0 s).

FWL split of the true b (-0.2601; shares of b, sum 100%): IE +21%, SG +20%, HK +15%, FI +14%, NZ +12%, US +9%, IT +6%, DE +6%, BE +5%, NL +5%, FR +3%, SE +3%, GB +2%, CH +2%, DK +0%, AT -1%, ES -2%, CA -3%, JP -4%, AU -4%, NO -7%. Largest single share IE +21%, top two +41%.

Halving line: s x t <= 1.36 (s = sign of the true t, -2.71).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 21 | 21 | 0.0% | 0.0% | -2.94 / -2.67 / -2.39 | -2.36 (SG) | -2.97 (JP) |
| 2 | 210 | 210 | 0.0% | 0.0% | -3.09 / -2.64 / -2.22 | -2.03 (SG + US) | -3.36 (IE + JP) |
| 3 | 1330 | 1330 | 0.0% | 0.0% | -3.18 / -2.59 / -2.07 | -1.68 (FI + NZ + SG) | -3.79 (DK + IE + JP) |

- Halving 1-drops: none.
- Halving 2-drops: none.
- Halving 3-drops: none.

Summary: **not halved by any 1- or 2-market drop**; 0.0% of 3-drops halve it.

Run time 3 s.

## W54 (gate, 21 markets: AT, AU, BE, CA, CH, DE, DK, ES, FI, FR, GB, HK, IE, IT, JP, NL, NO, NZ, SE, SG, US)

Reproduction of the record (t -1.20, rows 3,077): **yes** (b -0.0476, t -1.20, rows 3,077; load 0 s).

FWL split of the true b (-0.0476; shares of b, sum 100%): IE +67%, SG +23%, DK +20%, HK +16%, IT +15%, FI +13%, NZ +10%, DE +7%, AU +3%, SE +2%, BE -1%, NL -1%, FR -1%, CH -2%, GB -4%, US -7%, JP -7%, CA -9%, ES -10%, AT -17%, NO -17%. Largest single share IE +67%, top two +90%.

Halving line: s x t <= 0.60 (s = sign of the true t, -1.20).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 21 | 21 | 4.8% | 0.0% | -1.39 / -1.19 / -0.99 | -0.52 (IE) | -1.40 (NO) |
| 2 | 210 | 210 | 6.7% | 0.0% | -1.47 / -1.18 / -0.54 | -0.15 (IE + SG) | -1.58 (AT + NO) |
| 3 | 1330 | 1330 | 9.2% | 0.6% | -1.52 / -1.16 / -0.39 | +0.18 (DK + IE + SG) | -1.72 (AT + ES + NO) |

- Halving 1-drops (1): IE -0.52.
- Halving 2-drops (14): IE + SG -0.15, DK + IE -0.21, HK + IE -0.28, IE + IT -0.31, IE + NZ -0.36, FI + IE -0.39, DE + IE -0.42, AU + IE -0.47, IE + NL -0.50, IE + SE -0.52 (and 4 more).
  Top 8 markets in halving pairs (share of halving pairs; base rate 10%): IE 100%, SG 7%, DK 7%, HK 7%, IT 7%, NZ 7%, FI 7%, DE 7%.
- Halving 3-drops: 123 of 1330; top 8 markets in them (share of halving triples; base rate 14%): IE 98%, DK 17%, SG 17%, HK 15%, IT 15%, NZ 14%, DE 14%, FI 13%.

Summary: **true t rests on <= 2 markets** (IE, IE + SG, DK + IE, HK + IE, IE + IT, IE + NZ, FI + IE, DE + IE, AU + IE, IE + NL and 5 more).

Run time 3 s.

## W55 (gate, 21 markets: AT, AU, BE, CA, CH, DE, DK, ES, FI, FR, GB, HK, IE, IT, JP, NL, NO, NZ, SE, SG, US)

Reproduction of the record (t -1.37, rows 2,500): **yes** (b -0.0604, t -1.37, rows 2,500; load 0 s).

FWL split of the true b (-0.0604; shares of b, sum 100%): NZ +39%, SE +30%, IT +25%, IE +23%, NL +19%, AT +18%, NO +14%, US +13%, CH +6%, DE +6%, FR +5%, AU +3%, FI +1%, GB -0%, BE -4%, DK -6%, SG -7%, ES -13%, CA -17%, HK -20%, JP -34%. Largest single share NZ +39%, top two +69%.

Halving line: s x t <= 0.68 (s = sign of the true t, -1.37).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 21 | 21 | 0.0% | 0.0% | -1.87 / -1.31 / -0.99 | -0.85 (NZ) | -1.96 (JP) |
| 2 | 210 | 210 | 3.3% | 0.0% | -1.99 / -1.29 / -0.76 | -0.43 (NZ + SE) | -2.54 (CA + JP) |
| 3 | 1330 | 1330 | 8.4% | 0.0% | -2.16 / -1.28 / -0.58 | -0.06 (IT + NZ + SE) | -3.08 (CA + JP + SG) |

- Halving 1-drops: none.
- Halving 2-drops (7): NZ + SE -0.43, IT + NZ -0.50, IE + NZ -0.59, NL + NZ -0.59, AT + NZ -0.61, IT + SE -0.64, NO + NZ -0.67.
  Top 8 markets in halving pairs (share of halving pairs; base rate 10%): NZ 86%, SE 29%, IT 29%, IE 14%, NL 14%, AT 14%, NO 14%.
- Halving 3-drops: 112 of 1330; top 8 markets in them (share of halving triples; base rate 14%): NZ 65%, SE 40%, IT 31%, IE 23%, NL 23%, AT 22%, NO 18%, US 17%.

Summary: **true t rests on <= 2 markets** (NZ + SE, IT + NZ, IE + NZ, NL + NZ, AT + NZ, IT + SE, NO + NZ).

Run time 2 s.

## W56 (gate, 18 markets: AU, BE, CA, CH, DE, DK, ES, FI, FR, GB, IE, IT, JP, NL, NO, NZ, SE, US)

Reproduction of the record (t -2.24, rows 2,615): **yes** (b -0.0841, t -2.24, rows 2,615; load 4 s).

FWL split of the true b (-0.0841; shares of b, sum 100%): FI +28%, NZ +28%, IT +27%, SE +13%, NL +13%, DE +11%, BE +7%, FR +4%, CH +4%, AU +3%, CA +3%, US +0%, GB -3%, JP -4%, DK -5%, IE -9%, NO -9%, ES -13%. Largest single share FI +28%, top two +57%.

Halving line: s x t <= 1.12 (s = sign of the true t, -2.24).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 18 | 18 | 0.0% | 0.0% | -2.73 / -2.14 / -1.73 | -1.72 (IT) | -2.80 (JP) |
| 2 | 153 | 153 | 0.0% | 0.0% | -2.85 / -2.09 / -1.45 | -1.15 (FI + NZ) | -3.74 (ES + JP) |
| 3 | 816 | 816 | 3.1% | 0.0% | -2.96 / -2.00 / -1.22 | -0.45 (FI + IT + NZ) | -4.69 (ES + IE + JP) |

- Halving 1-drops: none.
- Halving 2-drops: none.
- Halving 3-drops: 25 of 816; top 8 markets in them (share of halving triples; base rate 17%): FI 72%, IT 64%, NZ 60%, NL 20%, SE 20%, DE 12%, BE 12%, CH 12%.

Summary: **not halved by any 1- or 2-market drop**; 3.1% of 3-drops halve it.

Run time 5 s.

## W57 (gate, 21 markets: AT, AU, BE, CA, CH, DE, DK, ES, FI, FR, GB, HK, IE, IT, JP, MY, NL, NO, NZ, SE, SG)

Reproduction of the record (t +1.91, rows 710): **yes** (b +0.3846, t +1.91, rows 710; load 0 s).

FWL split of the true b (+0.3846; shares of b, sum 100%): MY +33%, IE +24%, FI +19%, NZ +15%, NL +14%, SE +7%, DE +5%, JP +3%, AT +1%, BE +1%, AU +1%, FR +1%, SG +1%, DK +0%, GB -1%, ES -1%, IT -2%, CA -2%, HK -6%, CH -6%, NO -7%. Largest single share MY +33%, top two +57%.

Halving line: s x t <= 0.96 (s = sign of the true t, +1.91).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 21 | 21 | 0.0% | 0.0% | +1.64 / +1.91 / +2.09 | +1.41 (IE) | +2.16 (NO) |
| 2 | 210 | 210 | 0.0% | 0.0% | +1.40 / +1.88 / +2.17 | +1.11 (IE + NZ) | +2.36 (IT + NO) |
| 3 | 1330 | 1330 | 0.5% | 0.0% | +1.27 / +1.83 / +2.22 | +0.68 (FI + IE + MY) | +2.72 (MY + NO + SG) |

- Halving 1-drops: none.
- Halving 2-drops: none.
- Halving 3-drops: 6 of 1330; top 8 markets in them (share of halving triples; base rate 14%): IE 100%, FI 50%, MY 50%, NZ 50%, NL 50%.

Summary: **not halved by any 1- or 2-market drop**; 0.5% of 3-drops halve it.

Run time 1 s.

## W59 (gate, 18 markets: AU, BE, CA, CH, DE, DK, ES, FI, FR, GB, IE, IT, JP, NL, NO, NZ, SE, US)

Reproduction of the record (t -0.23, rows 3,030): **yes** (b -0.0556, t -0.23, rows 3,030; load 4 s).

FWL split of the true b (-0.0556; shares of b, sum 100%): SE +175%, NZ +171%, US +112%, DK +54%, NL +42%, ES +34%, GB +30%, BE +29%, DE +20%, FR +12%, CH +7%, AU -20%, NO -33%, FI -45%, CA -50%, JP -74%, IE -107%, IT -255%. Largest single share SE +175%, top two +346%.

Halving line: s x t <= 0.11 (s = sign of the true t, -0.23).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 18 | 18 | 22.2% | 16.7% | -0.54 / -0.20 / +0.17 | +0.17 (SE) | -0.84 (IT) |
| 2 | 153 | 153 | 37.3% | 23.5% | -0.85 / -0.22 / +0.26 | +0.60 (NZ + SE) | -1.12 (IE + IT) |
| 3 | 816 | 816 | 41.5% | 30.0% | -0.97 / -0.21 / +0.38 | +0.96 (NZ + SE + US) | -1.35 (CA + IE + IT) |

- Halving 1-drops (4): SE +0.17, NZ +0.17, US +0.03, DK -0.11.
- Halving 2-drops (57): NZ + SE +0.60, SE + US +0.48, NZ + US +0.45, DK + SE +0.31, DK + NZ +0.30, NL + SE +0.29, ES + SE +0.28, NL + NZ +0.27, GB + SE +0.26, BE + SE +0.25 (and 47 more).
  Top 8 markets in halving pairs (share of halving pairs; base rate 11%): NZ 28%, SE 28%, US 25%, DK 18%, NL 14%, ES 12%, GB 12%, BE 12%.
- Halving 3-drops: 339 of 816; top 8 markets in them (share of halving triples; base rate 17%): NZ 34%, SE 34%, US 29%, DK 20%, NL 19%, ES 18%, BE 18%, GB 18%.

Summary: **true t rests on <= 2 markets** (SE, NZ, US, DK, NZ + SE, SE + US, NZ + US, DK + SE, DK + NZ, NL + SE and 51 more) (**weak t**: |t_true| < 1).

Run time 5 s.

## W63 (gate, 7 markets: CA, CH, DE, GB, JP, NO, SE)

Reproduction of the record (t -0.70, rows 2,461): **yes** (b -1.9661, t -0.70, rows 2,461; load 7 s).

FWL split of the true b (-1.9661; shares of b, sum 100%): JP +66%, DE +47%, NO +27%, GB +19%, SE +10%, CH -0%, CA -68%. Largest single share JP +66%, top two +113%.

Halving line: s x t <= 0.35 (s = sign of the true t, -0.70).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 7 | 7 | 14.3% | 0.0% | -1.05 / -0.67 / -0.31 | -0.27 (JP) | -1.20 (CA) |
| 2 | 21 | 21 | 33.3% | 4.8% | -1.32 / -0.56 / -0.07 | +0.15 (DE + JP) | -1.32 (CA + CH) |
| 3 | 35 | 35 | 40.0% | 17.1% | -1.31 / -0.49 / +0.27 | +0.46 (DE + JP + NO) | -1.52 (CA + CH + GB) |

- Halving 1-drops (1): JP -0.27.
- Halving 2-drops (7): DE + JP +0.15, JP + NO -0.07, GB + JP -0.13, DE + NO -0.23, CH + JP -0.25, JP + SE -0.26, DE + GB -0.34.
  Top 8 markets in halving pairs (share of halving pairs; base rate 29%): JP 71%, DE 43%, NO 29%, GB 29%, CH 14%, SE 14%.
- Halving 3-drops: 14 of 35; top 8 markets in them (share of halving triples; base rate 43%): JP 71%, DE 57%, NO 50%, GB 43%, SE 43%, CH 36%.

Summary: **true t rests on <= 2 markets** (JP, DE + JP, JP + NO, GB + JP, DE + NO, CH + JP, JP + SE, DE + GB) (**weak t**: |t_true| < 1).

Run time 8 s.

## W64 (gate, 16 markets: AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, NLD, NOR, PRT, SWE, USA)

Reproduction of the record (t -0.54, rows 1,056): **yes** (b -0.0143, t -0.54, rows 1,056; load 0 s).

FWL split of the true b (-0.0143; shares of b, sum 100%): GBR +57%, ESP +47%, USA +33%, SWE +20%, CHE +19%, ITA +15%, FIN +11%, NLD +6%, JPN +6%, NOR +5%, AUS -5%, DNK -12%, BEL -15%, DEU -15%, FRA -35%, PRT -38%. Largest single share GBR +57%, top two +104%.

Halving line: s x t <= 0.27 (s = sign of the true t, -0.54).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 16 | 16 | 6.2% | 0.0% | -0.76 / -0.54 / -0.28 | -0.23 (GBR) | -0.86 (PRT) |
| 2 | 120 | 120 | 13.3% | 0.8% | -0.94 / -0.52 / -0.15 | +0.03 (ESP + GBR) | -1.03 (FRA + PRT) |
| 3 | 560 | 560 | 20.2% | 3.8% | -0.98 / -0.50 / -0.04 | +0.31 (ESP + GBR + USA) | -1.25 (BEL + FRA + PRT) |

- Halving 1-drops (1): GBR -0.23.
- Halving 2-drops (16): ESP + GBR +0.03, GBR + USA -0.01, ESP + USA -0.08, CHE + GBR -0.10, GBR + SWE -0.11, GBR + ITA -0.13, ESP + SWE -0.15, ESP + ITA -0.18, CHE + ESP -0.19, FIN + GBR -0.19 (and 6 more).
  Top 8 markets in halving pairs (share of halving pairs; base rate 12%): GBR 56%, ESP 44%, USA 19%, SWE 19%, CHE 12%, ITA 12%, NLD 12%, NOR 12%.
- Halving 3-drops: 113 of 560; top 8 markets in them (share of halving triples; base rate 19%): GBR 54%, ESP 44%, USA 34%, SWE 27%, CHE 25%, ITA 24%, FIN 15%, NLD 15%.

Summary: **true t rests on <= 2 markets** (GBR, ESP + GBR, GBR + USA, ESP + USA, CHE + GBR, GBR + SWE, GBR + ITA, ESP + SWE, ESP + ITA, CHE + ESP and 7 more) (**weak t**: |t_true| < 1).

Run time 1 s.

## R53 (replication (shown), 13 markets: AUS, BEL, CHE, DEU, DNK, ESP, FIN, FRA, GBR, ITA, JPN, SWE, USA)

Reproduction of the record (t +0.73, rows 415): **yes** (b +0.2072, t +0.73, rows 415; load 0 s).

FWL split of the true b (+0.2072; shares of b, sum 100%): USA +42%, ITA +26%, ESP +23%, DNK +13%, DEU +9%, JPN +8%, AUS +4%, FRA +4%, CHE +4%, FIN -5%, SWE -7%, BEL -8%, GBR -13%. Largest single share USA +42%, top two +68%.

Halving line: s x t <= 0.36 (s = sign of the true t, +0.73).

| Markets dropped | drops | computable | halve | cross zero | t 5/50/95% | nearest zero (set) | furthest (set) |
|---:|---:|---:|---:|---:|---|---|---|
| 1 | 13 | 13 | 0.0% | 0.0% | +0.50 / +0.70 / +1.02 | +0.44 (USA) | +1.25 (CHE) |
| 2 | 78 | 78 | 2.6% | 0.0% | +0.39 / +0.69 / +1.26 | +0.24 (ITA + USA) | +1.62 (CHE + GBR) |
| 3 | 286 | 286 | 9.1% | 0.0% | +0.30 / +0.66 / +1.32 | +0.06 (ESP + ITA + USA) | +1.98 (CHE + GBR + SWE) |

- Halving 1-drops: none.
- Halving 2-drops (2): ITA + USA +0.24, ESP + USA +0.29.
  Top 8 markets in halving pairs (share of halving pairs; base rate 15%): USA 100%, ITA 50%, ESP 50%.
- Halving 3-drops: 26 of 286; top 8 markets in them (share of halving triples; base rate 23%): USA 92%, ESP 42%, ITA 42%, DNK 27%, DEU 27%, AUS 15%, JPN 15%, FRA 15%.

Summary: **true t rests on <= 2 markets** (ITA + USA, ESP + USA) (**weak t**: |t_true| < 1).

Run time 0 s.

## Summary across gates

| Gate | markets | true t | 1-drops halving | 2-drops halving | 3-drops halving | FWL top three (share of b) | top two | summary |
|---|---:|---:|---:|---:|---:|---|---:|---|
| W38 | 14 | -1.88 | 0 of 14 (0.0%) | 8 of 91 (8.8%) | 44 of 364 (12.1%) | SWE +51%, NOR +29%, GBR +17% | +80% | **true t rests on <= 2 markets** (NOR + SWE, GBR + SWE, DNK + SWE, FRA + SWE, FIN + SWE, CHE + SWE, JPN + SWE, DEU + SWE) |
| W39 | 16 | +0.17 | 4 of 16 (25.0%) | 41 of 120 (34.2%) | 209 of 560 (37.3%) | NOR +209%, NLD +148%, USA +85% | +357% | **true t rests on <= 2 markets** (NOR, NLD, USA, PRT, NLD + NOR, NOR + USA, NOR + PRT, NLD + USA, DEU + NOR, GBR + NOR and 35 more) (**weak t**: |t_true| < 1) |
| W41 | 18 | -1.74 | 0 of 18 (0.0%) | 1 of 153 (0.7%) | 27 of 816 (3.3%) | JPN +34%, NZL +32%, GBR +18% | +66% | **true t rests on <= 2 markets** (JPN + NZL) |
| W41n | 13 | -1.27 | 0 of 13 (0.0%) | 4 of 78 (5.1%) | 32 of 286 (11.2%) | SWE +34%, FRA +29%, DEU +21% | +63% | **true t rests on <= 2 markets** (FRA + SWE, DEU + FRA, FRA + GBR, GBR + SWE) |
| W50 | 20 | +0.39 | 5 of 20 (25.0%) | 61 of 190 (32.1%) | 413 of 1140 (36.2%) | AT +199%, IE +126%, AU +89% | +325% | **true t rests on <= 2 markets** (AT, IE, AU, BE, CH, AT + IE, AT + AU, AT + BE, AT + CH, AU + IE and 56 more) (**weak t**: |t_true| < 1) |
| W53 | 21 | -2.71 | 0 of 21 (0.0%) | 0 of 210 (0.0%) | 0 of 1330 (0.0%) | IE +21%, SG +20%, HK +15% | +41% | **not halved by any 1- or 2-market drop**; 0.0% of 3-drops halve it |
| W54 | 21 | -1.20 | 1 of 21 (4.8%) | 14 of 210 (6.7%) | 123 of 1330 (9.2%) | IE +67%, SG +23%, DK +20% | +90% | **true t rests on <= 2 markets** (IE, IE + SG, DK + IE, HK + IE, IE + IT, IE + NZ, FI + IE, DE + IE, AU + IE, IE + NL and 5 more) |
| W55 | 21 | -1.37 | 0 of 21 (0.0%) | 7 of 210 (3.3%) | 112 of 1330 (8.4%) | NZ +39%, SE +30%, IT +25% | +69% | **true t rests on <= 2 markets** (NZ + SE, IT + NZ, IE + NZ, NL + NZ, AT + NZ, IT + SE, NO + NZ) |
| W56 | 18 | -2.24 | 0 of 18 (0.0%) | 0 of 153 (0.0%) | 25 of 816 (3.1%) | FI +28%, NZ +28%, IT +27% | +57% | **not halved by any 1- or 2-market drop**; 3.1% of 3-drops halve it |
| W57 | 21 | +1.91 | 0 of 21 (0.0%) | 0 of 210 (0.0%) | 6 of 1330 (0.5%) | MY +33%, IE +24%, FI +19% | +57% | **not halved by any 1- or 2-market drop**; 0.5% of 3-drops halve it |
| W59 | 18 | -0.23 | 4 of 18 (22.2%) | 57 of 153 (37.3%) | 339 of 816 (41.5%) | SE +175%, NZ +171%, US +112% | +346% | **true t rests on <= 2 markets** (SE, NZ, US, DK, NZ + SE, SE + US, NZ + US, DK + SE, DK + NZ, NL + SE and 51 more) (**weak t**: |t_true| < 1) |
| W63 | 7 | -0.70 | 1 of 7 (14.3%) | 7 of 21 (33.3%) | 14 of 35 (40.0%) | JP +66%, DE +47%, NO +27% | +113% | **true t rests on <= 2 markets** (JP, DE + JP, JP + NO, GB + JP, DE + NO, CH + JP, JP + SE, DE + GB) (**weak t**: |t_true| < 1) |
| W64 | 16 | -0.54 | 1 of 16 (6.2%) | 16 of 120 (13.3%) | 113 of 560 (20.2%) | GBR +57%, ESP +47%, USA +33% | +104% | **true t rests on <= 2 markets** (GBR, ESP + GBR, GBR + USA, ESP + USA, CHE + GBR, GBR + SWE, GBR + ITA, ESP + SWE, ESP + ITA, CHE + ESP and 7 more) (**weak t**: |t_true| < 1) |
| R53 (R) | 13 | +0.73 | 0 of 13 (0.0%) | 2 of 78 (2.6%) | 26 of 286 (9.1%) | USA +42%, ITA +26%, ESP +23% | +68% | **true t rests on <= 2 markets** (ITA + USA, ESP + USA) (**weak t**: |t_true| < 1) |
