# dose-rebuild-1: W81, W90, W100 doses from their publishers

Card `research/cards/dose-rebuild-1.md`; code `research/lib/doserebuild1.py`; record `research/dose-rebuild-1.md`. Statistics only.

## W100 `noncore-funding`

- H.8 B1072NCBAM (input series): P8-based 646 months (1973-01 .. 2026-10), publisher 646 (1973-01 .. 2026-10); in both 646, P8-based only 0, publisher only 0; corr 1.000000, max abs diff 0 (1973-01), mean abs diff 0, months differing (> 1e-9) 0
- H.8 B1058NCBAM (input series): P8-based 646 months (1973-01 .. 2026-10), publisher 646 (1973-01 .. 2026-10); in both 646, P8-based only 0, publisher only 0; corr 1.000000, max abs diff 0 (1973-01), mean abs diff 0, months differing (> 1e-9) 0
- H.8 B3094NCBAM (input series): P8-based 646 months (1973-01 .. 2026-10), publisher 646 (1973-01 .. 2026-10); in both 646, P8-based only 0, publisher only 0; corr 1.000000, max abs diff 0 (1973-01), mean abs diff 0, months differing (> 1e-9) 0
- W100 dose (all months): P8-based 512 months (1983-01 .. 2025-08), publisher 512 (1983-01 .. 2025-08); in both 512, P8-based only 0, publisher only 0; corr 1.000000, max abs diff 0 (1983-01), mean abs diff 0, months differing (> 1e-9) 0
- W100 dose (gate rows): P8-based 409 months (1991-08 .. 2025-08), publisher 409 (1991-08 .. 2025-08); in both 409, P8-based only 0, publisher only 0; corr 1.000000, max abs diff 0 (1991-08), mean abs diff 0, months differing (> 1e-9) 0
- re-run, P8-based dose: W100: b -1.47985, NW t -1.44, n 409; rank among 41 shifted 16, among 41 iaaft surrogates 5 (gating True), phase 8 (shown); predicted sign -; pass False
- re-run, publisher dose: W100: b -1.47985, NW t -1.44, n 409; rank among 41 shifted 16, among 41 iaaft surrogates 5 (gating True), phase 8 (shown); predicted sign -; pass False

## W90 `hoard-cost`

- RTDS CPI vintages 337 (1998-11 .. 2026-11); first vintage history 1948-01 .. 1998-10; vintage month minus newest observation: {1: 336, 2: 1}
- CPI y/y as known (P8 vintages vs RTDS vintages): P8-based 644 months (1972-01 .. 2025-08), publisher 711 (1966-06 .. 2025-08); in both 644, P8-based only 0, publisher only 67; corr 0.999676, max abs diff 0.5281 (1978-06), mean abs diff 0.03735, months differing (> 1e-9) 285
- W90 dose (all months): P8-based 644 months (1972-01 .. 2025-08), publisher 711 (1966-06 .. 2025-08); in both 644, P8-based only 0, publisher only 67; corr 0.999639, max abs diff 0.5281 (1978-06), mean abs diff 0.03735, months differing (> 1e-9) 285
- W90 dose (gate rows): P8-based 608 months (1975-01 .. 2025-08), publisher 608 (1975-01 .. 2025-08); in both 608, P8-based only 0, publisher only 0; corr 0.999677, max abs diff 0.5281 (1978-06), mean abs diff 0.03336, months differing (> 1e-9) 249
- CPI y/y rows 1975-01 .. 1999-12: months differing by more than 0.05 pp 166 of 300
- CPI y/y rows 1975-01 .. 2025-08: months differing by more than 0.05 pp 167 of 608
- re-run, P8-based dose: W90: b -0.00045, NW t -0.61, n 608; rank among 41 shifted 6, among 41 phase surrogates 34 (gating True), iaaft 28 (shown); predicted sign +; pass False
- re-run, publisher dose: W90: b -0.00043, NW t -0.58, n 608; rank among 41 shifted 6, among 41 phase surrogates 31 (gating True), iaaft 29 (shown); predicted sign +; pass False

## W81 `capacity-drop`

- RTDS capacity-utilisation vintages 568 (1979-08 .. 2026-11)
- gap rows 1958-01 .. 2024-09: 801; dose series 1970-12 .. 2024-09: 646; hinge mean 1.137, SD 1.370, acf1 0.958 (published: 801 gap rows 1958-01 .. 2024-09; dose 1970-12 .. 2024-09: 646; mean 1.137, SD 1.370, acf1 0.958)
- re-run (French fresh 2026-12-08): gate rows 543 (1979-07 .. 2024-09), H > 0 in 0.61; b_H +1.686, NW t +1.00, n 543; rank of -t 28 of 41 shifted, 27 of 41 phase surrogates; pass False (published b_H +1.686, t +1.00, 543 rows, ranks 28 and 27, pass False)
-   cell 9. today's manufacturing utilisation (G.17 CAPUTL.B00004.S): b +0.083, t +0.06, rows 543 (published, P8 copy: b +0.083, t +0.06, 543)
-   cell 10. today's total-industry utilisation (G.17 CAPUTL.B50001.S): b +0.333, t +0.22, rows 543 (published, P8 copy: b +0.333, t +0.22, 543)
- re-run (French pin 2026-11-12): gate rows 543 (1979-07 .. 2024-09), H > 0 in 0.61; b_H +1.686, NW t +1.00, n 543; rank of -t 28 of 41 shifted, 27 of 41 phase surrogates; pass False (published b_H +1.686, t +1.00, 543 rows, ranks 28 and 27, pass False)
-   cell 9. today's manufacturing utilisation (G.17 CAPUTL.B00004.S): b +0.083, t +0.06, rows 543 (published, P8 copy: b +0.083, t +0.06, 543)
-   cell 10. today's total-industry utilisation (G.17 CAPUTL.B50001.S): b +0.333, t +0.22, rows 543 (published, P8 copy: b +0.333, t +0.22, 543)
